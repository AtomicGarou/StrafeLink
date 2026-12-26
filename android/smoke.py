"""Check the signed app in a disposable Android emulator in CI. No physical devices."""
import os
from pathlib import Path
import re
import subprocess
import sys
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
        xml = shell("uiautomator", "dump", "/sdcard/deck-view.xml")
        if "dumped" not in xml:
            continue
        tree = ET.fromstring(shell("cat", "/sdcard/deck-view.xml"))
        texts = []
        for obj in tree.iter("node"):
            title = obj.get("content-desc") or obj.get("text")
            if not title:
                continue
            texts.append(title)
            if title.strip().lower() in names:
                bounds = [int(n) for n in re.findall(r'\d+', obj.get("bounds"))]
                if len(bounds) == 4:
                    x1, y1, x2, y2 = bounds
                    return (x1 + x2) // 2, (y1 + y2) // 2
    raise AssertionError("Cannot find %s. Displayed labels: %s" % (label, texts[:30]))

def tap(label):
    shell("input", "tap", *wait_for(label))
    time.sleep(0.6)

Path("screens").mkdir(exist_ok=True)
assert shell("getprop", "ro.kernel.qemu") == "1"
print(adb("install", "-r", "android/out/ThumbDeck.apk").decode())
helper = subprocess.Popen([sys.executable, "-u", "ThumbDeck.py", "--demo", "--bind", "127.0.0.1"],
                          stdout=subprocess.PIPE, text=True)
try:
    pin = next(line for line in helper.stdout if "One-time code" in line).split()[-1]
    adb("reverse", "tcp:8765", "tcp:8765")
    shell("input", "keyevent", "82")
    print(shell("am", "start", "-W", "-n", "io.github.atomicgarou.thumbdeck/.MainActivity"))
    time.sleep(4)
    # Android displays a system instructions bubble on first immersive launch.
    try:
        shell("input", "tap", *wait_for("Got it", timeout=5))
        time.sleep(1)
    except AssertionError:
        pass
    capture("01-connect")
    tap("Try layout")
    wait_for("Vanilla")
    capture("02-vanilla")
    tap("Edit layout")
    wait_for("Save")
    capture("03-editor")
    tap("Cancel")
    tap("Pause controller")
    tap("Connect to PC")
    tap("Use direct USB")
    shell("input", "text", pin)
    shell("input", "keyevent", "66")
    time.sleep(2)
    if "mInputShown=true" in shell("dumpsys", "input_method"):
        shell("input", "keyevent", "4")
    capture("04-submitted")
    try:
        wait_for("Demo", timeout=4)
    except AssertionError:
        tap("Connect controller")
        wait_for("Demo")
    capture("05-paired")
    print("PASS Android app installed, previewed Vanilla, opened the editor and paired over adb reverse.")
finally:
    capture("last")
    helper.terminate()
    helper.wait(timeout=5)
    adb("reverse", "--remove", "tcp:8765", check=False)
