"""Check the signed app in a disposable Android emulator in CI. No physical devices."""
import os
from pathlib import Path
import re
import subprocess
import sys
from threading import Event, Thread
from queue import Queue
import time
import xml.etree.ElementTree as ET

if os.getenv("GITHUB_ACTIONS") != "true":
    raise SystemExit("Use a disposable GitHub-hosted emulator for this test.")

def adb(*args, check=True):
    return subprocess.run(["adb", "-e", *map(str, args)], stdout=subprocess.PIPE,
                          timeout=25, check=check).stdout

def shell(*args):
    return adb("shell", *args).decode().strip()

def capture(name):
    Path("screens", name + ".png").write_bytes(adb("exec-out", "screencap", "-p"))

def wait_for(label, timeout=20):
    end = time.monotonic() + timeout
    texts = []
    names = {label.lower()}
    if label == "Edit layout":
        names.add("edit")
    while time.monotonic() < end:
        try:
            xml = shell("uiautomator", "dump", "/sdcard/deck-view.xml")
            if "dumped" not in xml:
                time.sleep(1)
                continue
            tree = ET.fromstring(shell("cat", "/sdcard/deck-view.xml"))
        except (subprocess.SubprocessError, ET.ParseError):
            time.sleep(1)
            continue
        texts = []
        for obj in tree.iter("node"):
            title = obj.get("content-desc") or obj.get("text")
            if not title:
                continue
            if "isn't responding" in title or "isn’t responding" in title:
                raise RuntimeError("Android reported an unresponsive application")
            texts.append(title)
            if any(obj.get(a, "").strip().lower() in names for a in ("text", "content-desc")):
                bounds = [int(n) for n in re.findall(r'\d+', obj.get("bounds"))]
                if len(bounds) == 4:
                    x1, y1, x2, y2 = bounds
                    return (x1 + x2) // 2, (y1 + y2) // 2
    raise AssertionError("Cannot find %s. Displayed labels: %s" % (label, texts[:30]))

def tap(label, fallback=None):
    try:
        point = wait_for(label, 8 if fallback else 20)
    except AssertionError:
        if not fallback:
            raise
        # WebView does not always publish its accessibility tree immediately.
        # Only the first screen of this fixed Pixel 5 image has coordinate fallbacks.
        point = fallback
    shell("input", "tap", *point)
    time.sleep(1)

Path("screens").mkdir(exist_ok=True)
assert shell("getprop", "ro.kernel.qemu") == "1"
print(adb("install", "-r", "android/out/ThumbDeck.apk").decode())
# Record synthetic events in the demo backend without injecting desktop input.
record_demo = """
import ThumbDeck as td
class RecordDemo(td.Demo):
    def move(self, dx, dy):
        print("motion", dx, dy, flush=True)
    def key(self, key, down):
        print("control", key, "down" if down else "up", flush=True)
td.Demo = RecordDemo
td.main()
"""
helper = subprocess.Popen([sys.executable, "-u", "-c", record_demo, "--demo", "--bind", "127.0.0.1"],
                          stdout=subprocess.PIPE, text=True)
try:
    pin = next(line for line in helper.stdout if "One-time code" in line).split()[-1]
    paired = Event()
    events = Queue()
    moves = Queue()
    def watch_helper():
        for line in helper.stdout:
            if "Phone paired." in line:
                paired.set()
            elif line.startswith("motion "):
                moves.put(line.strip())
            elif line.startswith("control "):
                events.put(line.strip())
    Thread(target=watch_helper, daemon=True).start()
    adb("reverse", "tcp:8765", "tcp:8765")
    shell("input", "keyevent", "82")
    print(shell("am", "start", "-W", "-n", "io.github.atomicgarou.thumbdeck/.MainActivity"))
    time.sleep(7)
    # Android displays a system instructions bubble on first immersive launch.
    try:
        shell("input", "tap", *wait_for("Got it", timeout=5))
        time.sleep(1)
    except AssertionError:
        pass
    wait_for("Try layout", timeout=30)
    capture("01-connect")
    tap("Use direct USB", (1370, 855))
    shell("input", "text", pin)
    shell("input", "keyevent", "66")
    time.sleep(3)
    if "mInputShown=true" in shell("dumpsys", "input_method"):
        shell("input", "keyevent", "4")
        time.sleep(1)
    if not paired.wait(3):
        tap("Connect controller", (864, 740))
    assert paired.wait(8), "Helper did not confirm the pairing"
    print("PASS Android client paired with the PC helper over adb reverse.", flush=True)
    time.sleep(1)
    cx, cy = wait_for("Open toolbar, connected")
    capture("02-vanilla")
    sprint, sneak = wait_for("Sprint"), wait_for("Sneak")
    shell("input", "swipe", *sprint, *sneak, "950")
    sequence = [events.get(timeout=5) for _ in range(4)]
    assert sequence == ["control ctrl down", "control ctrl up",
                        "control shift down", "control shift up"], sequence
    print("PASS Android swipe across Sprint and Sneak produced ordered press/release events.", flush=True)
    # Keep a stationary touch down well past the Android long-press timeout.
    shell("input", "swipe", cx, 510, cx, 510, 1100)
    time.sleep(.35)
    assert events.empty(), "Holding the touchpad emitted a key or mouse press"
    shell("input", "swipe", cx, 510, cx + 265, 510, 420)
    move = moves.get(timeout=5)
    assert events.empty(), "A camera swipe emitted an unexpected click"
    jump = wait_for("Jump")
    shell("input", "swipe", *jump, *jump, 1000)
    assert [events.get(timeout=5) for _ in range(2)] == ["control space down", "control space up"]
    print("PASS Android hold without clicking, camera motion and sustained Jump.", flush=True)
    shell("input", "swipe", cx, cy, cx - 365, cy, 380)
    wait_for("Edit layout")
    capture("06-tools")
    wait_for("Demo")
    print("PASS Android swipe opens left toolbar on a paired controller.")
    tap("Edit layout")
    capture("03-editor")
    wait_for("Save")
    tap("Cancel")
    tap("Open toolbar, connected")
    tap("Pause controller")
    tap("Disconnect")
    tap("Try layout", (1550, 728))
    wait_for("Open toolbar, disconnected")
    capture("04-preview")
    tap("Open toolbar, disconnected")
    wait_for("Preview")
    tap("Vanilla")
    tap("Mojo pad")
    wait_for("PRI")
    wait_for("SEC")
    capture("05-pad")
    print("PASS Mojo-style pad selected on Android.")
    print("PASS Android Vanilla layout, editor, disconnect and offline preview.")
finally:
    capture("last")
    helper.terminate()
    helper.wait(timeout=5)
    adb("reverse", "--remove", "tcp:8765", check=False)
