"""Optional browser test. Run with Python Playwright and Chrome installed."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

from playwright.sync_api import sync_playwright


def test_intro(browser, address):
    page = browser.new_page(viewport={'width': 568, 'height': 320},
                            is_mobile=True, has_touch=True)
    # Pause a real presentation frame to check the controller and wordmark
    # without relying on the runner's frame rate.
    page.add_init_script("""document.addEventListener('DOMContentLoaded', () => {
        for (const a of document.getAnimations()) {
            if (a.animationName?.startsWith('td')) {
                a.pause();
                a.currentTime = 1200;
            }
        }
    })""")
    page.goto('http://' + address + '/')
    assert page.locator('#intro').is_visible()
    for width, height in ((568, 320), (915, 412), (390, 844)):
        page.set_viewport_size({'width': width, 'height': height})
        assert page.evaluate("""() => {
            const stage = document.querySelector('#intro .stage');
            return stage.getAnimations({subtree:true}).length > 5 &&
                ['.title', '.shell use'].every(selector => {
                    const r = stage.querySelector(selector).getBoundingClientRect();
                    return r.left > 0 && r.right < innerWidth && r.top > 0 &&
                        r.bottom < innerHeight && r.width > innerWidth * .2 &&
                        Math.abs(r.left + r.right - innerWidth) < 8;
                });
        }"""), (width, height)
    page.set_viewport_size({'width': 840, 'height': 390})
    page.touchscreen.tap(420, 195)
    assert page.locator('#intro').is_hidden()
    assert page.locator('#pair').is_visible()
    assert page.evaluate("document.activeElement.tagName !== 'INPUT'")
    page.emulate_media(reduced_motion='reduce')
    page.reload()
    assert page.locator('#intro').is_hidden()
    assert page.evaluate("!document.getAnimations().some(a => a.animationName?.startsWith('td'))")
    page.close()
    print('PASS Intro fits portrait and landscape, skips on tap and honors reduced motion')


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
    page.wait_for_selector('#intro', state='hidden')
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

    # Hold empty space through the long-press threshold, then drag without lifting.
    start = len(frames)
    touch('Start', dict(x=425, y=165, id=1))
    page.wait_for_timeout(900)
    touch('Move', dict(x=475, y=165, id=1))
    touch('End')
    assert not any(pkt['k'] for pkt in frames[start:]), frames[start:]
    assert sum(pkt['x'] for pkt in frames[start:]) == 67, frames[start:]
    touch('Start', at('Use', 1))
    keys('mouse2')
    touch('End')
    keys()
    print('PASS Chrome long hold, camera drag without a click and explicit right-click')

    def tools():
        page.tap('#beacon')
        page.wait_for_selector('#playBar')
        page.wait_for_timeout(280)

    assert page.locator('#beacon').get_attribute('data-state') == 'Connected'
    assert page.locator('#surface').bounding_box()['height'] >= 370
    # A camera stroke travels left, even through the dot, without opening tools.
    touch('Start', dict(x=429, y=170, id=1))
    touch('Move', dict(x=380, y=10, id=1))
    touch('End')
    assert not page.locator('#playBar').is_visible()
    touch('Start', dict(x=645, y=9, id=1))
    touch('Move', dict(x=428, y=10, id=1))
    touch('End')
    page.wait_for_selector('#playBar')
    page.wait_for_timeout(300)
    touch('Start', dict(x=214, y=95, id=1))
    touch('Move', dict(x=70, y=93, id=1))
    touch('End')
    page.wait_for_selector('#playBar', state='hidden')
    assert not page.locator('#overlay').is_visible()
    print('PASS Top swipe, left drawer, full play area and camera isolation')
    tools()
    page.tap('#edit')
    page.tap('[aria-label="Jump"]')
    page.select_option('#behavior', 'swipe')
    assert page.locator('#swipeHelp').is_visible()
    page.tap('#apply')
    page.tap('#done')
    assert page.locator('.swipeable').count() == 3
    page.reload()
    page.wait_for_selector('#intro', state='hidden')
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

    tools()
    page.tap('#profile')
    page.tap('#quickPad')
    page.wait_for_selector('.panel')
    touch('Start', at('↖', 1))
    keys('w', 'a')
    touch('Start', at('↖', 1), at('PRI', 2))
    keys('w', 'a', 'mouse1')
    touch('Move', at('↗', 1), at('PRI', 2))
    keys('w', 'd', 'mouse1')
    touch('End')
    keys()
    page.tap('[aria-label="More"]')
    assert page.locator('[aria-label="Debug"]').is_visible()
    page.tap('[aria-label="Keys"]')
    page.tap('#closeKeys')
    tools()
    page.tap('#profile')
    sample = b'{"version":3,"mControlDataList":[{"name":"Pair","width":80,"height":62,"x":50,"y":80,"keycodes":[87,65,0,0]}]}'
    page.set_input_files('#file', {'name': 'Test.json', 'mimeType': 'application/json', 'buffer': sample})
    page.wait_for_selector('[aria-label="Pair"]')
    touch('Start', at('Pair', 1))
    keys('w', 'a')
    touch('End')
    keys()
    assert not errors, errors
    print('PASS Mojo pad, simultaneous keys, drawer, keyboard and file import in Chrome')


def main():
    chrome = shutil.which('google-chrome') or shutil.which('chromium')
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chrome, headless=True)
        helper = subprocess.Popen(
            [sys.executable, '-u', str(Path(__file__).with_name('StrafeLink.py')),
             '--demo', '--bind', '127.0.0.1', '--port', '18463'],
            stdout=subprocess.PIPE, text=True)
        try:
            pin = next(s.split()[-1] for s in helper.stdout if 'One-time code' in s)
            test_intro(browser, '127.0.0.1:18463')
            test_controller(browser, '127.0.0.1:18463', pin)
        finally:
            browser.close()
            helper.terminate()
            helper.wait(timeout=10)


if __name__ == '__main__':
    main()
