# StrafeLink

Use an Android phone as a customizable controller for **Minecraft Java on Windows or Linux**. Watch the game on your PC while you move, look, jump and use items from your phone. The default **Vanilla** layout works with standard Minecraft key bindings. You can add controls for any modpack later.

[Download StrafeLink 1.8 ZIP](https://github.com/AtomicGarou/StrafeLink/raw/refs/heads/main/downloads/StrafeLink-1.8.zip) · [Install the Android preview](https://github.com/AtomicGarou/StrafeLink/raw/refs/heads/main/downloads/StrafeLink.apk) · [Download the PC helper and source](https://github.com/AtomicGarou/StrafeLink/archive/refs/heads/main.zip)

For a quick test, extract the 1.8 ZIP and open **START-HERE.txt**. It includes the signed APK, Windows launcher and Python helper for both desktops. To see the intro without installing anything, open **launch.svg** in a browser and reload to replay.

**New in 1.8** · Renamed from ThumbDeck to StrafeLink (new Android app ID — export saved layouts first). Also includes the touchpad latency fixes and skippable intro. [Preview the startup animation](docs/launch.svg). Two light trails trace the controller and the StrafeLink logo appears. Tap anywhere to skip. The intro lasts 1.86 seconds and stays off when the browser reports reduced motion.

The helper turns touch controls into keyboard and mouse input on the PC. No Minecraft mod, streaming, cloud account or pip packages are needed. You can also use your phone browser.

![Vanilla layout on an Android phone with a joystick, nine hotbar slots and editable action buttons](docs/vanilla.png)

## Find the toolbar

Swipe **right to left** along the very top of the controller, or tap the **dot at the top center**. The toolbar slides in on the left. Swipe left on the panel, tap its arrow, or tap outside to hide it. Opening the toolbar releases game inputs. A swipe starting in the camera area or on a control stays with that control.

![StrafeLink tools on the left side of the controller](docs/toolbar.png)

- **Green** means the phone is paired with the PC. If you see **Focus Minecraft**, switch to your game window to enable input. Demo mode also pairs, but sends no real key presses.
- **Red** means the phone is offline, previewing a layout or reconnecting. Tap the dot to read the status. In preview, choose **Pause → Connect to PC** when ready.

## Try the Mojo pad

On Android, tap **Try layout → center dot → Vanilla → Mojo pad**. The current layout name in the toolbar opens the layout picker. You can try the controls and edit your layout before connecting to a computer.

![StrafeLink Mojo pad with a rectangular eight-way D-pad, primary and secondary mouse buttons and two rows of numbers](docs/mojo-pad.png)

- Slide your left thumb around the D-pad. The top-left corner holds W and A together. Slide to the top-right for W and D. Tap the center square to toggle sneak.
- Hold **PRI** to attack or mine and **SEC** to use or place. Drag on either to aim, or swipe in the open space. Slide across the numbered keys to switch slots.
- Tap **More** for extra actions, **Keys** for the touch keyboard, **GUI** to hide or show controls and **Mouse** for slower, more precise aiming. These view changes release held inputs.
- Tap **Edit** and drag any button. Tap it to set width, height, appearance and press mode. Under **Extra keys and touch options**, choose up to four simultaneous bindings in total, enable aiming during a hold, or put the button inside the drawer. Tap **Apply → Save**.

### Bring your own layout

Open the toolbar, tap the current layout name, choose **Import JSON**, then select a StrafeLink profile or a **Mojo v3 button layout**. The app reads it locally and adds a new profile. Exported files use StrafeLink's format. You can switch back to your previous profile at any time.

Mojo import supports up to 45 buttons in a file of up to 256 KiB. It maps supported keyboard and mouse bindings, toggle and swipe modes, labels and opacity. Buttons may move to fit the phone without overlap. The launcher mouse switch becomes a precision toggle. Launcher-only actions, unsupported key codes, nested drawers and joystick definitions cannot be imported. Add StrafeLink's own drawer or joystick in **Edit → Add**.

## 1. Start the PC helper

Extract the ZIP. Use Python 3.9 or later. Keep the terminal open while playing.

- **Windows 10 or 11.** Install [Python 3](https://www.python.org/downloads/windows/) if needed. Double-click **Start-StrafeLink.bat** in the extracted folder, next to StrafeLink.py. Run both Minecraft and StrafeLink as your normal user. If prompted for network access, allow only your trusted private network.
- **Linux Mint and other X11 desktops.** In the extracted folder, open a terminal and run `python3 StrafeLink.py`. The helper uses X11 and XTest. Native Wayland and macOS sessions are unsupported.

## 2. Choose a connection

**Wi-Fi** is the simplest option if both devices share a trusted home network. Start the helper normally.

**USB tethering** works with a data cable and needs no developer options. Connect your phone, search Android settings for **USB tethering**, switch it on, then start the helper normally. Use the **PC's USB adapter IPv4 address** in the app. If the helper shows your Wi-Fi address, use `ipconfig` on Windows or `ip -4 addr` on Linux to find the USB adapter. Restart the helper with `--bind` and that address. Tethering may route your PC's internet traffic through mobile data. A charge-only cable cannot carry the controls.

In the app, **Use direct USB** is only for the debugging option below. With tethering, type the PC address.

**Direct USB** is an alternative for people who already use Android debugging. Install [Android SDK Platform Tools](https://developer.android.com/tools/releases/platform-tools), put `adb` on PATH and authorize only your own PC for USB debugging. Connect one phone by data cable. Run the matching command in the extracted folder.

| System | Direct USB | USB tethering or Wi-Fi on a specific adapter |
| --- | --- | --- |
| Windows PowerShell | `.\Start-StrafeLink.bat --usb` | `py -3 StrafeLink.py --bind 192.168.42.10` |
| Linux terminal | `python3 StrafeLink.py --usb` | `python3 StrafeLink.py --bind 192.168.42.10` |

Replace the sample IP with your PC's address. Direct USB uses `adb reverse` and listens only on PC loopback. The helper removes its port mapping on normal shutdown. Turn off USB debugging when finished if you no longer need it.

## 3. Pair and play

1. Install **StrafeLink.apk** on Android 8 or newer with an up-to-date Android System WebView. Open it in landscape. Tap **Try layout** to edit offline, then **center dot → Pause → Connect to PC** to return.
2. For Wi-Fi or USB tethering, enter the **Android app address** printed by the helper. For `--usb` only, tap **Use direct USB**. If you chose a custom port, enter `127.0.0.1:PORT` manually. Enter the six-digit code and tap **Connect controller**.
3. Open Minecraft Java, focus its window and look for the green dot. Open the toolbar to check for **Live**. Test in a local world first. The phone's pause button releases held controls while the game continues.
4. Press **Ctrl+C** in the PC terminal to stop. Restart the helper for a new code when switching phones, apps or tabs.

**Browser alternative.** Open the full browser URL printed by the PC helper in a recent phone browser. Enter the code and keep the tab open. Browser layouts are saved separately for each address and port. You can move them into the APK with **Export JSON** and **Import JSON**.

**Preview updates.** Each automated APK build has a temporary signing key. Export each custom layout to Downloads before removing the old preview. StrafeLink 1.8 uses a new package ID and signing key, separate from older ThumbDeck previews. Check your exported files before uninstalling the previous preview, which clears its storage. Install 1.8, then choose **Try layout → center dot → layout name → Import JSON**. You can also use the 1.8 PC helper in a browser without replacing the APK.

## Vanilla layout

| Control | Default input |
| --- | --- |
| Joystick | W, A, S, D including diagonals |
| Empty space | Swipe to look or tap for left click |
| Attack / Use | Hold left / right mouse button. Drag while holding to aim |
| Jump / Sprint / Sneak | Space / Left Ctrl / Left Shift |
| Inventory / Swap / Menu | E / F / Esc |
| Hotbar | 1 through 9. Slide across the slots to change selection |

A hotbar highlight records the last slot you touched on the phone. StrafeLink does not read inventory, game state or screen contents. It sends keyboard and mouse input. Check the multiplayer server's rules on input tools.

## Touchpad and feedback

Swipe in empty space to look around. StrafeLink sends the first movement as soon as it has a whole pixel to send, combines rapid updates and sends any remaining movement when you lift your finger. You can turn off **Tap to click** in Settings to use the pad for aiming only.

Holding the pad sends no click. Use **Use** on Vanilla or **SEC** on the Mojo pad for right-click. You can still hold those buttons while aiming. The Android app suppresses long-press feedback. To keep a brief vibration only when you release a quick button tap, enable **Vibrate on short button taps** in Settings.

## Swipe between buttons

With a new **Vanilla** layout, hold the joystick forward with one thumb. With the other, press **Sprint** and slide to **Sneak** without lifting. The PC releases Ctrl before pressing Shift. Slide back to sprint. Moving into a gap or lifting your finger releases the key. The joystick stays active.

To customize a saved layout, choose **Edit**, tap a button, set **Press mode → Swipeable** and tap **Apply**. Repeat for the other buttons in the group and tap **Save**. Swipeable buttons have a short underline. You can try this in the Android app under **Try layout**.

A swipe starts only on a swipeable button. Starting in empty space still turns the camera. Keep **Attack** and **Use** on **Hold** to aim while pressing. Set **Sneak** to **Hold** if you want to keep crouching when your thumb slides off the button. Previously saved layouts keep their original modes.

## Make it yours

- Tap **Edit**, then drag any control. Tap a button to change its label, key, symbol, shape, size, color, opacity and press mode. Tap **Apply**, then **Save**. Cancel discards draft edits.
- Use **Add** to create more buttons, joysticks or hotbars. The list icon reaches controls that overlap. Tap any control in the editor to remove it. Each layout supports up to 45 controls.
- Edit a joystick to remap each direction. Edit the hotbar to change each slot. Bindings use a fixed list of game keys and mouse buttons. There are no command strings or macros.
- Tap the center dot and then the layout name to manage layouts, duplicate a profile or create a new Vanilla, Mojo pad or blank layout. Keep up to 25 profiles. Use **Settings** for look sensitivity, invert Y, dead zone, vibration, swipe hint and tap-to-click.
- Use **Export JSON** to back up a profile. **Import JSON** adds a copy. The APK keeps its layouts on your phone even when the PC address changes. Export before clearing app data.

## Connection and input safety

Use a private network you trust. This app uses unencrypted HTTP and WebSockets. Someone in a position to intercept traffic could see or alter inputs and pairing data. Never expose the port to the internet or use shared public Wi-Fi.

The helper listens on one local IPv4 address, checks the host and WebSocket origin, accepts a one-time code, slows repeated wrong guesses and keeps a session key in the paired app or tab. It accepts one active controller at a time. It serves the controller page only. There is no remote file browser, shell, desktop streaming or internet relay.

The helper checks the focused game window before accepting input and sends releases on focus loss, socket closure or a stalled connection. The timeout for a stale hold is approximately 0.65 seconds. Window focus checks are a precaution with limits. Stop the helper before doing anything sensitive. Do not rely on it to prevent all possible input outside the game.

## Troubleshooting

- **Connection fails.** Use the printed address on your phone. Use the matching 1.8 PC helper. Check that both devices can communicate locally and are outside any guest isolation. If your laptop has multiple network adapters, replace the example IP below with its Wi-Fi IPv4 address. Keep your firewall enabled.
- **Focus Minecraft stays on screen**. Run with `--pick` while the game is already open. Switch to its window within six seconds. This selects a Java window by ID, which helps with custom modpack titles. Restart the helper if the selected window is recreated.
- **Camera won't turn**. Check that input is live and Minecraft has captured the cursor. Try switching Raw Input off in Minecraft's mouse settings if available. Increase sensitivity on the phone if needed.
- **Layout preview**. The `--demo` option pairs normally but sends no desktop input. The toolbar displays Demo.
- **Windows input is blocked**. Close StrafeLink and the game, then reopen both as a normal user. Check for a mismatch in administrator privileges. Windows bindings follow physical US keyboard positions. Remap any keys that differ in your layout.
- **Missing Linux desktop libraries**. On Mint the package names are `libx11-6` and `libxtst6`. No pip packages are needed. Run the helper from a graphical X11 session.

Run the relevant command from the extracted folder.

| Purpose | Windows | Linux |
| --- | --- | --- |
| Select network address | `py -3 StrafeLink.py --bind 192.168.1.7` | `python3 StrafeLink.py --bind 192.168.1.7` |
| Pick a custom game window | `py -3 StrafeLink.py --pick` | `python3 StrafeLink.py --pick` |
| Preview the layout | `py -3 StrafeLink.py --demo` | `python3 StrafeLink.py --demo` |

## Development

The desktop server and browser controller live in `StrafeLink.py`. The embedded controller page uses HTML, CSS and JavaScript. The host uses Python's standard library. It selects Windows SendInput or Linux X11/XTest at startup through `ctypes`. The same controller page and profile format work on both platforms.

~~~bash
python -m unittest -v
node test_controls.cjs
~~~

Use `python3` on Linux if needed. The Python tests exercise the local server, Windows input structures, key mappings, focus checks and shutdown. Platform-specific tests load real system APIs only on the corresponding desktop. Automated tests send no input to other applications. The JavaScript tests run the shipped client logic with simulated touches and a lightweight fake DOM under Node 22+. They check movement and aiming together, hotbar selection, layout edits, saving and layout geometry. They do not replace a test on a real touchscreen with Minecraft running.

The optional browser test uses Python Playwright and Chrome. Run `python3 browser_smoke.py` to check intro sizing, skip behavior, reduced motion, simultaneous joystick and swipe gestures, saved edits, reconnection, opening and dismissing the toolbar, D-pad diagonals while holding PRI, the drawer, keyboard and layout import against a local demo helper. The Android emulator checks that holding the pad sends no click, swiping moves the camera, holding Jump presses Space until release, and swiping across Sprint and Sneak sends keys in order.

### Verify the Android preview

Built from `c4ff296` with `bash android/build.sh` (Android SDK 35, v2/v3 signatures verified; [Android CI run](https://github.com/AtomicGarou/StrafeLink/actions/runs/52802760121) queued at publish time). The SHA-256 checksum of the version 1.8 APK is

~~~text
51dfd7e0448ba3dfac578440342fad41112cc65ec83d6a7f50f2e6c100a771c3
~~~

### Build the app

With JDK 17+, Python 3, zip, OpenSSL, Android SDK platform 35 and build tools 35.0.0 installed, set `ANDROID_HOME` and run `bash android/build.sh` on Linux. The output is `android/out/StrafeLink.apk`. The build embeds the controller page, signs the APK and verifies its signature. For locally signed updates use your own private `STRAFELINK_KEYSTORE` with alias `strafelink` and set `STRAFELINK_PASSWORD` in your environment. Never commit signing keys or passwords.

The [Android workflow](https://github.com/AtomicGarou/StrafeLink/actions/workflows/android.yml) builds a preview and runs a smoke test on an Android emulator. The download at the top is a pinned preview. Future workflow runs do not replace it automatically.

StrafeLink is an independent controller project. It has no affiliation with Mojang, Microsoft, or any launcher or modpack developer.
