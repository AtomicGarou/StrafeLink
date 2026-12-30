"""Exercise both adapters without sending inputs to a user's desktop."""
import asyncio
import ctypes as C
import os
import signal
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import StrafeLink as td


class FakeWindows:
    def __init__(self):
        self.win = 193
        self.owner = 12602
        self.java = True
        self.caption = 'minecraft neoforge* 1.21.1'
        self.sent = []
        self.partial = None

    def foreground(self):
        return self.win

    def pid(self, win):
        return self.owner

    def title(self, win):
        return self.caption

    def is_java(self, pid):
        return self.java

    def send(self, events):
        count = len(events) if self.partial is None else self.partial
        self.partial = None
        self.sent.extend(events[:count])
        return count


class InputTests(unittest.TestCase):
    def setUp(self):
        self.api = FakeWindows()
        self.dev = td.WindowsDesktop(False, self.api)
        self.bridge = td.Bridge(self.dev, '127.0.0.1:8765')

    def test_all_controls_mapped(self):
        self.assertEqual(set(td.CODES), set(td.SCAN_CODES))
        self.assertEqual(set(td.BUTTONS), set(td.WIN_MOUSE))
        self.assertEqual(len(set(td.SCAN_CODES.values())), len(td.CODES))
        for k in td.CODES:
            down, up = td.windows_key(k, True), td.windows_key(k, False)
            self.assertEqual((down.type, up.type, down.ki.wVk), (1, 1, 0))
            self.assertEqual(down.ki.wScan, up.ki.wScan)
            self.assertEqual(down.ki.dwFlags, 9 if k in td.EXTENDED else 8)
            self.assertEqual(up.ki.dwFlags, down.ki.dwFlags | 2)
        for k, flags in [('mouse1', (2, 4)), ('mouse2', (8, 16)), ('mouse3', (32, 64))]:
            pair = [td.windows_key(k, state) for state in (True, False)]
            self.assertEqual(tuple(v.mi.dwFlags for v in pair), flags)
            self.assertTrue(all(v.type == 0 for v in pair))

    def test_windows_structure_sizes(self):
        x64 = C.sizeof(C.c_void_p) == 8
        self.assertEqual(C.sizeof(td.MouseInput), 32 if x64 else 24)
        self.assertEqual(C.sizeof(td.KeyboardInput), 24 if x64 else 16)
        self.assertEqual(C.sizeof(td.WinInput), 40 if x64 else 28)
        self.assertEqual(td.WinInput.data.offset, 8 if x64 else 4)

    def test_batches_mouse_keyboard_and_cleanup(self):
        self.assertTrue(self.dev.active())
        self.bridge.apply({'w', 'mouse1', 'ctrl'}, -7, 15)
        self.assertEqual(len(self.api.sent), 4)
        self.assertEqual(self.api.sent[0].ki.wScan, 0x1d)
        self.assertIn(0x11, [a.ki.wScan for a in self.api.sent if a.type == 1])
        motion = self.api.sent[-1]
        self.assertEqual((motion.type, motion.mi.dx, motion.mi.dy, motion.mi.dwFlags), (0, -7, 15, 1))
        self.api.win = 0
        self.assertFalse(self.dev.active())
        self.bridge.disconnect()
        self.assertEqual(len(self.api.sent), 7)
        self.assertFalse(self.dev.pressed)
        self.assertEqual(self.api.sent[-1].ki.dwFlags, 10)

    def test_focus_race_no_action(self):
        self.assertTrue(self.dev.active())
        self.api.owner += 1
        self.bridge.apply({'w', 'mouse1'}, 9, 15)
        self.assertFalse(self.api.sent)

    def test_custom_window_requires_explicit_pick_and_java(self):
        self.api.caption = 'custom title'
        self.assertFalse(self.dev.active())
        pinned = td.WindowsDesktop(True, self.api)
        with mock.patch.object(td.time, 'sleep'):
            pinned.select()
        self.assertTrue(pinned.active())
        self.api.win += 1
        self.assertFalse(pinned.active())
        self.api.java = False
        self.api.caption = 'minecraft wiki'
        self.assertIsNone(pinned.identify(self.api.win))
        self.assertIsNone(self.dev.identify(self.api.win))

    def test_partial_input_is_disarmed(self):
        self.assertTrue(self.dev.active())
        self.api.partial = 1
        self.bridge.apply({'ctrl', 'w'})
        self.assertEqual([a.ki.dwFlags for a in self.api.sent], [8, 10])
        self.assertFalse(self.dev.pressed)
        self.assertFalse(self.dev.active())

    def test_sprint_and_menu_do_not_send_control_escape(self):
        self.assertTrue(self.dev.active())
        self.bridge.apply({'ctrl'})
        self.bridge.apply({'ctrl', 'esc'})
        self.assertEqual([(a.ki.wScan, a.ki.dwFlags) for a in self.api.sent],
                         [(0x1d, 8), (0x1d, 10), (1, 8)])

    def test_platform_routing(self):
        for platform, cls in [('linux', 'X11Desktop'), ('win32', 'WindowsDesktop')]:
            with mock.patch.object(td.sys, 'platform', platform), mock.patch.object(td, cls) as desktop:
                self.assertIsInstance(td.desktop_for(False, True), td.Demo)
                desktop.assert_not_called()
                td.desktop_for(True, False)
                desktop.assert_called_once_with(True)
        with mock.patch.object(td.sys, 'platform', 'darwin'):
            with self.assertRaises(SystemExit):
                td.desktop_for(False, False)

    def test_image_query_closes_handle(self):
        win = td.Win32.__new__(td.Win32)
        win.open_process = mock.Mock(return_value=12)
        win.close_handle = mock.Mock()
        for name, java in [('JavaW.exe', True), ('java.exe', True), ('notjava.exe', False)]:
            def query(handle, flags, buf, size):
                buf.value = 'C:\\Tools\\' + name
                return 1
            win.image = query
            self.assertEqual(win.is_java(203), java)
        win.image = mock.Mock(return_value=0)
        self.assertFalse(win.is_java(203))
        self.assertEqual(win.close_handle.call_count, 4)

    @unittest.skipUnless(sys.platform == 'win32', 'Requires Windows')
    def test_real_win32_bindings_and_launcher(self):
        api = td.Win32()
        self.assertFalse(api.is_java(os.getpid()))
        win = api.foreground()
        if win:
            self.assertIsInstance(api.pid(win), int)
            self.assertIsInstance(api.title(win), str)
        out = subprocess.run(['cmd.exe', '/d', '/c', 'Start-StrafeLink.bat', '--help'],
                             cwd=Path(__file__).parent, capture_output=True, timeout=20,
                             text=True, env=dict(os.environ, CI='true'))
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn('--demo', out.stdout)

    @unittest.skipUnless(sys.platform.startswith('linux') and os.environ.get('DISPLAY')
                         and os.getenv('XDG_SESSION_TYPE') != 'wayland', 'Requires an X11 desktop')
    def test_real_x11_bindings(self):
        adapter = td.X11Desktop(False)
        try:
            self.assertIsInstance(adapter.focus(), int)
            self.assertTrue(adapter.keys['w'])
        finally:
            adapter.close()


class LifecycleTests(unittest.IsolatedAsyncioTestCase):
    async def test_demo_cancellation_restores_signals(self):
        args = SimpleNamespace(port=0, demo=True)
        previous = signal.getsignal(signal.SIGINT)
        started = asyncio.Event()

        async def watch(self):
            started.set()
            await asyncio.Event().wait()

        with mock.patch.object(td.Bridge, 'watch', watch):
            task = asyncio.create_task(td.run(args, '127.0.0.1', td.Demo()))
            await asyncio.wait_for(started.wait(), 3)
            handler = signal.getsignal(signal.SIGINT)
            self.assertIsNot(handler, previous)
            handler(signal.SIGINT, None)
            await asyncio.wait_for(task, 2)
        self.assertIs(signal.getsignal(signal.SIGINT), previous)


if __name__ == '__main__':
    unittest.main()
