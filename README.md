# ThumbDeck

Turn an Android phone into a customizable touch controller for Minecraft Java on a Linux laptop. Watch the game on the laptop and use the phone for movement, aiming, hotbar slots and modded skills. No video stream, phone installation or Minecraft mod is needed.

**Platform** · Linux Mint XFCE or another Linux X11 desktop with Python 3.9+ and the X11 and XTest libraries. Use a recent Android browser with touch and WebSocket support. This build does not support native Wayland sessions, Windows or macOS.

## Start playing

1. Save [ThumbDeck.py](ThumbDeck.py) in the laptop’s Downloads folder. If using GitHub, open the file and choose **Download raw file**.
2. Put the phone and laptop on the same trusted Wi-Fi. Start Minecraft Java through your usual launcher.
3. Open a terminal on the laptop and run the command below as your desktop user.

~~~bash
python3 ~/Downloads/ThumbDeck.py
~~~

4. On the phone, open the complete local URL printed in the terminal, including the port and the **http://** prefix. Enter the six-digit code. Keep this browser tab and the terminal open.
5. Rotate the phone sideways. The expand icon requests fullscreen. Click inside the Minecraft window on the laptop and wait for **Live** on the phone. Test in a local world before multiplayer.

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

The helper checks the focused X11 window before accepting input and sends releases on focus loss, socket closure or a stalled connection. The timeout for a stale hold is approximately 0.65 seconds. Window focus checks are a precaution with limits. Stop the helper before doing anything sensitive. Do not rely on it to prevent all possible input outside the game.

## Troubleshooting

- **Page will not open**. Use the printed address on your phone. Check that both devices can communicate locally and are outside any guest isolation. If your laptop has multiple network adapters, replace the example IP below with its Wi-Fi IPv4 address. Keep your firewall enabled.
- **Focus Minecraft stays on screen**. Run the second command with the game already open. Switch to its window within six seconds. This selects a Java window by ID, which helps with custom modpack titles. Restart the helper if the selected window is recreated.
- **Camera won't turn**. Check that input is live and Minecraft has captured the cursor. Try switching Raw Input off in Minecraft's mouse settings if available. Increase sensitivity on the phone if needed.
- **Layout preview**. The third command pairs normally but sends no desktop input. The phone displays Demo.
- **Missing desktop libraries**. On Mint the package names are `libx11-6` and `libxtst6`. No pip packages are needed. Run the helper from a graphical X11 session.

~~~bash
python3 ~/Downloads/ThumbDeck.py --bind 192.168.1.7
python3 ~/Downloads/ThumbDeck.py --pick
python3 ~/Downloads/ThumbDeck.py --demo
~~~

## Development

Everything needed at runtime is in `ThumbDeck.py`. The embedded controller page uses HTML, CSS and JavaScript. The host uses Python's standard library and accesses local desktop libraries through `ctypes`.

~~~bash
python3 -m unittest -v test_thumbdeck
node test_controls.cjs
~~~

The Python tests exercise a loopback HTTP and WebSocket server with a recording input device. The JavaScript tests run the shipped client logic with simulated touches and a lightweight fake DOM under Node 22+. They check movement and aiming together, hotbar selection, layout edits, saving and layout geometry. They do not replace a test on a real touchscreen and Linux gaming desktop.

ThumbDeck is an independent controller project. It has no affiliation with Mojang, Microsoft, or any launcher or modpack developer.
