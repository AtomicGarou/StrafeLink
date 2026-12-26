# ThumbDeck

Use your Android phone as a customizable touch controller for Minecraft Java on **Windows or Linux**. Watch the game on your computer and use the phone for movement, aiming, hotbar slots and modded skills. The phone shows controls only. No Android app, video stream, Minecraft mod or extra Python packages are needed.

## Get started

[Download the project ZIP](https://github.com/AtomicGarou/ThumbDeck/archive/refs/heads/main.zip) and extract it. Connect both devices to the same trusted Wi-Fi. Start Minecraft Java in your usual launcher.

### Windows 10 and 11

1. Install [Python 3 for Windows](https://www.python.org/downloads/windows/) if needed. Use Python 3.9 or newer.
2. Open the extracted folder and double-click **Start-ThumbDeck.bat**. Keep it next to `ThumbDeck.py`. Both programs should run as your normal desktop user.
3. If Windows asks about network access, use only your trusted private network. Keep your firewall enabled.

You can also open PowerShell in that folder and run the app directly.

~~~powershell
py -3 .\ThumbDeck.py
~~~

If the Python launcher is unavailable, try `python .\ThumbDeck.py`.

### Linux Mint and other X11 desktops

Open a terminal in the extracted folder. Use Python 3.9 or newer with X11 and XTest installed.

~~~bash
python3 ThumbDeck.py
~~~

For a single-file installation, save [ThumbDeck.py](ThumbDeck.py) to Downloads and run `python3 ~/Downloads/ThumbDeck.py`. Native Wayland and macOS sessions are unsupported.

### Pair your phone

1. Open the full local address shown in the terminal in a recent Android browser. Include the `http://` prefix and port. Enter the six-digit code. Keep this tab and the terminal open.
2. Rotate your phone sideways. The expand icon requests fullscreen. Click inside the Minecraft window on the computer. Wait for **Live** on the phone and test in a local world first.
3. If you dual-boot, use **Export JSON** on the phone before switching systems. Import it if the new address opens the default layouts.

**Stop** by pressing Ctrl+C in the terminal. To connect a different phone or a new tab, stop and restart ThumbDeck to get a fresh code. The pause button on the phone releases the controls while leaving the game running.

## First layout

| Control | Default input |
| --- | --- |
| Joystick | W, A, S, D including diagonals |
| Empty space | Swipe to look or tap for left click |
| Attack / Use | Hold left / right mouse button. Drag while holding to aim |
| Jump / Sprint / Sneak | Space / Left Ctrl / Left Shift |
| Bag / Swap / Menu | E / F / Esc |
| Hotbar | 1 through 9. Slide across the slots to change selection |
| Tensura skills 1–4 | Z, X, C, V. Change these to match your own key binds |

A hotbar highlight records the last slot you touched on the phone. ThumbDeck does not read inventory, skills, game state or screen contents. It sends keyboard and mouse input. Check the multiplayer server's rules on input tools.

## Make it yours

- Tap **Edit**, then drag any control. Tap a button to change its label, key, symbol, shape, size, color, opacity and hold or toggle behavior. Tap **Apply**, then **Save**. Cancel discards draft edits.
- Use **Add** to create more buttons, joysticks or hotbars. The list icon reaches controls that overlap. Tap any control in the editor to remove it. Each layout supports up to 45 controls.
- Edit a joystick to remap each direction. Edit the hotbar to change each slot. Bindings use a fixed list of game keys and mouse buttons. There are no command strings or macros.
- Tap **Tensura** at the top to switch to Classic, duplicate a layout or start from a blank one. Keep up to 25 profiles. Use the sliders icon for look sensitivity, invert Y, dead zone, vibration, swipe hint and tap-to-click.
- Use **Export JSON** to back up a profile. **Import JSON** adds a copy. Layouts are kept in the phone browser under the laptop address and port. Export before the address changes, switching browsers or clearing browser data.

## Connection and input safety

Use a private network you trust. This app uses unencrypted HTTP and WebSockets. Someone in a position to intercept traffic could see or alter inputs and pairing data. Never expose the port to the internet or use shared public Wi-Fi.

The helper listens on one local IPv4 address, checks the host and WebSocket origin, accepts a one-time code, slows repeated wrong guesses and keeps a session key in the paired tab. It accepts one active controller at a time. It serves the controller page only. There is no remote file browser, shell, desktop streaming or internet relay.

The helper checks the focused game window before accepting input and sends releases on focus loss, socket closure or a stalled connection. The timeout for a stale hold is approximately 0.65 seconds. Window focus checks are a precaution with limits. Stop the helper before doing anything sensitive. Do not rely on it to prevent all possible input outside the game.

## Troubleshooting

- **Page will not open**. Use the printed address on your phone. Check that both devices can communicate locally and are outside any guest isolation. If your laptop has multiple network adapters, replace the example IP below with its Wi-Fi IPv4 address. Keep your firewall enabled.
- **Focus Minecraft stays on screen**. Run with `--pick` while the game is already open. Switch to its window within six seconds. This selects a Java window by ID, which helps with custom modpack titles. Restart the helper if the selected window is recreated.
- **Camera won't turn**. Check that input is live and Minecraft has captured the cursor. Try switching Raw Input off in Minecraft's mouse settings if available. Increase sensitivity on the phone if needed.
- **Layout preview**. The `--demo` option pairs normally but sends no desktop input. The phone displays Demo.
- **Windows input is blocked**. Close ThumbDeck and the game, then reopen both as a normal user. Check for a mismatch in administrator privileges. Windows bindings follow physical US keyboard positions. Remap any keys that differ in your layout.
- **Missing Linux desktop libraries**. On Mint the package names are `libx11-6` and `libxtst6`. No pip packages are needed. Run the helper from a graphical X11 session.

Run the relevant command from the extracted folder.

| Purpose | Windows | Linux |
| --- | --- | --- |
| Select network address | `py -3 ThumbDeck.py --bind 192.168.1.7` | `python3 ThumbDeck.py --bind 192.168.1.7` |
| Pick a custom game window | `py -3 ThumbDeck.py --pick` | `python3 ThumbDeck.py --pick` |
| Preview the layout | `py -3 ThumbDeck.py --demo` | `python3 ThumbDeck.py --demo` |

## Development

Everything needed at runtime is in `ThumbDeck.py`. The embedded controller page uses HTML, CSS and JavaScript. The host uses Python's standard library. It selects Windows SendInput or Linux X11/XTest at startup through `ctypes`. The same controller page and profile format work on both platforms.

~~~bash
python -m unittest -v
node test_controls.cjs
~~~

Use `python3` on Linux if needed. The Python tests exercise the local server, Windows input structures, key mappings, focus checks and shutdown. Platform-specific tests load real system APIs only on the corresponding desktop. Automated tests send no input to other applications. The JavaScript tests run the shipped client logic with simulated touches and a lightweight fake DOM under Node 22+. They check movement and aiming together, hotbar selection, layout edits, saving and layout geometry. They do not replace a test on a real touchscreen with Minecraft running.

ThumbDeck is an independent controller project. It has no affiliation with Mojang, Microsoft, or any launcher or modpack developer.
