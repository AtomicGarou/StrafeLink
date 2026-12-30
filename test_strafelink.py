"""Run with python3 -m unittest -v on an isolated loopback server. No X server required."""
import asyncio
import base64
import json
import secrets
import struct
import unittest
from unittest import mock

import StrafeLink as td


class Recorder(td.Demo):
    def __init__(self):
        self.events = []
        self.focus = True

    def active(self):
        return self.focus

    def key(self, name, pressed):
        self.events.append((name, pressed))

    def move(self, dx, dy):
        self.events.append(('move', dx, dy))


class USBTests(unittest.TestCase):
    def test_missing_adb(self):
        with mock.patch.object(td.shutil, "which", return_value=None):
            with self.assertRaisesRegex(SystemExit, "USB tethering"):
                td.USB(8765)

    def test_tunnel_lifetime(self):
        with mock.patch.object(td.shutil, "which", return_value="adb"), \
                mock.patch.object(td.subprocess, "run") as run:
            tunnel = td.USB(8766)
            tunnel.start()
            tunnel.stop()
        self.assertEqual([c.args[0] for c in run.call_args_list], [
            ["adb", "-d", "reverse", "--no-rebind", "tcp:8766", "tcp:8766"],
            ["adb", "-d", "reverse", "--remove", "tcp:8766"]])

    def test_usb_loopback_cleanup_after_bind_error(self):
        with mock.patch.object(td.sys, 'argv', ['StrafeLink.py', '--usb', '--demo']), \
                mock.patch.object(td, "USB") as usb, \
                mock.patch.object(td.asyncio, "start_server", side_effect=OSError("in use")) as bind:
            with self.assertRaisesRegex(SystemExit, "in use"):
                td.main()
        usb.return_value.start.assert_called_once_with()
        self.assertEqual(bind.call_args.args[1:3], ('127.0.0.1', 8765))
        usb.return_value.stop.assert_called_once_with()


class BridgeTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.dev = Recorder()
        self.b = td.Bridge(self.dev, '')
        self.server = await asyncio.start_server(self.b.handle, '127.0.0.1', 0, limit=8192)
        self.port = self.server.sockets[0].getsockname()[1]
        self.b.host = '127.0.0.1:%d' % self.port
        self.auth = dict(pin=self.b.pin, session=secrets.token_hex(24))
        self.writers = []
        self.watch = asyncio.create_task(self.b.watch())

    async def asyncTearDown(self):
        self.b.disconnect()
        self.watch.cancel()
        await asyncio.gather(self.watch, return_exceptions=True)
        for w in self.writers:
            w.close()
            await w.wait_closed()
        self.server.close()
        await self.server.wait_closed()

    async def request(self, path='/pad', origin=None):
        self.r, self.w = await asyncio.open_connection('127.0.0.1', self.port)
        self.writers.append(self.w)
        req = ('GET %s HTTP/1.1\r\nHost: %s\r\n' % (path, self.b.host))
        if path in ('/pad', '/android'):
            req += ('Origin: %s\r\nConnection: Upgrade\r\nUpgrade: websocket\r\n'
                    'Sec-WebSocket-Version: 13\r\nSec-WebSocket-Key: %s\r\n' %
                    (origin or ('http://' + self.b.host), base64.b64encode(secrets.token_bytes(16)).decode()))
        self.w.write((req + '\r\n').encode())
        await self.w.drain()
        return await asyncio.wait_for(self.r.readuntil(b'\r\n\r\n'), 2)

    async def write(self, data):
        raw = json.dumps(data).encode()
        mask = secrets.token_bytes(4)
        header = bytes([129, len(raw) | 128]) if len(raw) < 126 else b'\x81\xfe'+struct.pack('!H', len(raw))
        self.w.write(header + mask + bytes(c ^ mask[i % 4] for i, c in enumerate(raw)))
        await self.w.drain()

    async def read(self):
        header = await asyncio.wait_for(self.r.readexactly(2), 2)
        self.assertEqual(header[0], 129)
        self.assertLess(header[1], 126)
        return json.loads(await self.r.readexactly(header[1]))

    async def pair(self, auth=None):
        self.assertIn(b'101 Switching', await self.request())
        await self.write(self.auth if auth is None else auth)
        msg = await self.read()
        self.e = msg.get('epoch')
        return msg

    async def state(self, keys, dx=0, dy=0):
        await self.write(dict(k=keys, e=self.e, x=dx, y=dy))
        await asyncio.sleep(.03)

    async def test_page_is_self_contained_and_pin_private(self):
        headers = await self.request('/')
        page = await self.r.read()
        self.assertIn(b'Content-Security-Policy', headers)
        self.assertEqual(page, td.PAGE.encode())
        self.assertNotIn(b'<script src=', page)
        self.assertIn(b'404 Not Found', await self.request('/StrafeLink.py'))
        self.assertIn(b'404 Not Found', await self.request(origin='http://unrelated.test'))

    async def test_pair_wrong_code_lock_and_reconnect(self):
        wrong = str((int(self.b.pin) + 1) % 1000000).zfill(6)
        self.assertEqual((await self.pair(dict(self.auth, pin=wrong)))['error'], 'wrong')
        self.assertEqual((await self.pair())['state'], 'live')
        self.assertIsNone(self.b.pin)
        second = dict(self.auth, session=secrets.token_hex(24))
        self.assertEqual((await self.pair(second))['error'], 'taken')
        self.assertEqual((await self.pair({'session': self.auth['session']}))['state'], 'live')

    async def test_android_origin_and_pairing(self):
        for origin in ['http://unrelated.test', 'http://127.0.0.1:8766']:
            self.assertIn(b'404 Not Found', await self.request('/android', origin))
        self.assertIn(b'101 Switching', await self.request('/android', 'http://127.0.0.1:8765'))
        self.assertEqual(self.dev.events, [])
        await self.write(self.auth)
        msg = await self.read()
        self.assertEqual(msg['state'], 'live')
        self.e = msg['epoch']
        await self.state(['w', 'space'])
        self.assertIn(('space', True), self.dev.events)
        self.assertIn(('w', True), self.dev.events)
        await self.state([])
        self.assertEqual(self.b.held, set())

    async def test_rate_limit(self):
        for _ in range(5):
            msg = await self.pair(dict(self.auth, pin='bad'))
        self.assertEqual(msg['error'], 'slow')
        self.assertEqual((await self.pair())['error'], 'slow')

    async def test_simultaneous_hold_motion_release(self):
        await self.pair()
        keys = ['w', 'd', 'ctrl', 'mouse1', 'space']
        await self.state(keys, 31, -7)
        await self.state(keys)
        await self.state([])
        self.assertEqual(self.dev.events[0], ('ctrl', True))
        self.assertEqual(self.dev.events[-1], ('ctrl', False))
        self.assertIn(('move', 31, -7), self.dev.events)
        for k in keys:
            self.assertEqual(self.dev.events.count((k, True)), 1)
            self.assertEqual(self.dev.events.count((k, False)), 1)

    async def test_focus_and_obsolete_input(self):
        self.dev.focus = False
        self.assertEqual((await self.pair())['state'], 'wait')
        await self.state(['w'])
        self.assertFalse(self.dev.events)
        self.dev.focus = True
        self.e = (await self.read())['epoch']
        await self.state(['mouse2'])
        self.dev.focus = False
        self.assertEqual((await self.read())['state'], 'wait')
        self.assertIn(('mouse2', False), self.dev.events)
        self.dev.focus = True
        fresh = (await self.read())['epoch']
        await self.state(['a'])
        self.assertNotIn(('a', True), self.dev.events)
        self.e = fresh
        await self.state(['d'])
        self.assertIn(('d', True), self.dev.events)

    async def test_watchdog_drops_stale_hold(self):
        await self.pair()
        await self.state(['w', 'shift'])
        await asyncio.sleep(.75)
        self.assertEqual(self.b.held, set())
        self.assertIn(('shift', False), self.dev.events)
        await self.state(['w'])
        self.assertEqual(self.b.held, set())

    async def test_socket_closed_releases_inputs(self):
        await self.pair()
        await self.state(['mouse1'])
        self.w.close()
        await asyncio.sleep(.06)
        self.assertEqual(self.dev.events[-1], ('mouse1', False))

    async def test_bad_input_disarms(self):
        for keys, dx in [(['Super_L'], 0), (['w'], 888), (['a', 9], 0)]:
            await self.pair()
            await self.state(['w'])
            await self.state(keys, dx)
            self.assertIsNone(self.b.peer)
            self.assertEqual(self.b.held, set())

    async def test_reject_unmasked_frames(self):
        await self.pair()
        self.w.write(b'\x81\x02{}')
        await self.w.drain()
        self.assertEqual(await asyncio.wait_for(self.r.read(), 1), b'')

    async def test_motion_burst_focus_throttle_nodelay_and_unmask(self):
        import socket
        calls = 0
        original = self.dev.active
        def count_active():
            nonlocal calls
            calls += 1
            return original()
        self.dev.active = count_active
        await self.pair()
        sock = self.b.peer.get_extra_info('socket')
        self.assertEqual(sock.getsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY), 1)
        calls = 0
        for dx in (3, 4, 5, 6, 7):
            await self.write(dict(k=[], e=self.e, x=dx, y=0))
        await asyncio.sleep(.025)
        self.assertEqual([e for e in self.dev.events if e[0] == 'move'],
                         [('move', dx, 0) for dx in (3, 4, 5, 6, 7)])
        self.assertLessEqual(calls, 2)
        await self.write(dict(k=['w'], e=self.e, x=0, y=0))
        await asyncio.sleep(.02)
        self.assertIn(('w', True), self.dev.events)
        # Verify unmasking for empty, short (<126), and extended (126-1024) payloads.
        for payload in (b'', b'hello', b'x' * 200):
            mask = b'\x13\x37\xab\xcd'
            hdr = bytes([129, len(payload) | 128]) if len(payload) < 126 else b'\x81\xfe' + struct.pack('!H', len(payload))
            masked = hdr + mask + bytes(c ^ mask[i % 4] for i, c in enumerate(payload))
            sr = asyncio.StreamReader()
            sr.feed_data(masked)
            sr.feed_eof()
            op, out = await td.frame(sr)
            self.assertEqual((op, out), (1, payload))


if __name__ == '__main__':
    unittest.main()
