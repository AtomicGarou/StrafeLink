"""Optional browser test. Run with Python Playwright and Chrome installed."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

from playwright.sync_api import sync_playwright


def test_controller(browser, address, pin):
    page = browser.new_page(viewport={'width': 840, 'height': 390},
                            is_mobile=True, has_touch=True)
    page.set_default_timeout(8000)
    frames, errors = [], []

    def record(raw):
        packet = json.loads(raw)
        if 'k' in packet:
            frames.append(packet)

    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('websocket', lambda ws: ws.on('framesent', record))
    page.goto('http://' + address + '/')
    page.fill('#pin', pin)
    page.tap('#connect')
    page.wait_for_selector('#pair', state='hidden')
    cdp = page.context.new_cdp_session(page)

    def touch(phase, *points):
        cdp.send('Input.dispatchTouchEvent', {'type': 'touch' + phase, 'touchPoints': list(points)})
        page.wait_for_timeout(100)

    def at(name, finger, y=0.5):
        box = page.locator('[aria-label="' + name + '"]').bounding_box()
        return dict(x=box['x'] + box['width'] * 0.5,
                    y=box['y'] + box['height'] * y, id=finger)

    def keys(*expected):
        assert frames and set(frames[-1]['k']) == set(expected), (expected, frames[-3:])

    joy, sprint, sneak = at('Joystick', 1, 0.24), at('Sprint', 2), at('Sneak', 2)
    touch('Start', joy)
    keys('w')
    touch('Start', joy, sprint)
    keys('w', 'ctrl')
    touch('Move', joy, sneak)
    keys('w', 'shift')
    touch('Move', joy, at('Inventory', 2))
    keys('w')
    touch('Move', joy, sprint)
    keys('w', 'ctrl')
    touch('End')
    keys()
    print('PASS Multi-touch in Chrome, joystick held while sliding between actions')

    page.tap('#edit')
    page.tap('[aria-label="Jump"]')
    page.select_option('#behavior', 'swipe')
    assert page.locator('#swipeHelp').is_visible()
    page.tap('#apply')
    page.tap('#done')
    assert page.locator('.swipeable').count() == 3
    page.reload()
    page.wait_for_selector('#pair', state='hidden')
    assert page.locator('.swipeable').count() == 3
    touch('Start', at('Sprint', 1))
    keys('ctrl')
    touch('Move', at('Jump', 1))
    keys('space')
    touch('End')
    keys()
    assert not errors, errors
    print('PASS Editor, saved swipe mode, reconnect and key release')


def main():
    chrome = shutil.which('google-chrome') or shutil.which('chromium')
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chrome, headless=True)
        helper = subprocess.Popen(
            [sys.executable, '-u', str(Path(__file__).with_name('ThumbDeck.py')),
             '--demo', '--bind', '127.0.0.1', '--port', '18463'],
            stdout=subprocess.PIPE, text=True)
        try:
            pin = next(s.split()[-1] for s in helper.stdout if 'One-time code' in s)
            test_controller(browser, '127.0.0.1:18463', pin)
        finally:
            browser.close()
            helper.terminate()
            helper.wait(timeout=10)


if __name__ == '__main__':
    main()
