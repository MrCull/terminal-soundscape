"""Exercise the player and optionally the real Terminal Twin playback modules."""
import argparse
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading

from playwright.sync_api import sync_playwright

from listen.build import build
import twin


def player(page, url):
    page.goto(url+'/?role=gantryAlarm')
    page.wait_for_selector('#takes button')
    for key in twin.read(twin.PACK/'manifest.json')['profiles']:
        page.select_option('#role', key)
        page.locator('#takes button').nth(1).click()
        page.select_option('#pick', index=2)
    page.reload()
    page.wait_for_selector('#takes button')
    assert page.input_value('#pick') == 'Dortmund-warning'
    first = page.locator('#results .row').first
    stars = first.locator('.stars')
    def check_layout():
        play = first.locator('.circle').bounding_box()
        vote = stars.bounding_box()
        assert 0 <= vote['x']-play['x']-play['width'] <= 20
        assert abs(vote['y']+vote['height']/2-play['y']-play['height']/2) < 2
    check_layout()
    first.locator('.circle').click()
    assert stars.count() == 1
    stars.locator('button').nth(3).click()
    assert first.locator('.filled').count() == 4
    assert page.locator('dialog[open]').count() == 0
    assert 'active' in first.get_attribute('class')
    page.reload()
    page.wait_for_selector('#takes button')
    assert stars.locator('.filled').count() == 4
    page.click('#votes [value=voted]')
    assert page.locator('#results .row').count() == 1
    stars.locator('button').nth(3).click()
    assert page.locator('#results .row').count() == 0
    page.click('#votes [value=pending]')
    count = page.locator('#results .row').count()
    stars.locator('button').nth(4).click()
    assert page.locator('#results .row').count() == count - 1
    page.click('#votes [value=voted]')
    assert stars.locator('.filled').count() == 5
    page.click('#busy')
    page.wait_for_function("document.querySelector('#elapsed').textContent !== '0:00'")
    page.locator('.row .name').first.click()
    page.get_by_text('Hear loop join', exact=True).click()
    page.select_option('#my-verdict', 'Replace')
    assert page.input_value('#my-overall') == '5'
    page.fill('#detail textarea', 'Loop test')
    page.keyboard.press('Escape')
    page.set_viewport_size({'width': 375, 'height': 800})
    check_layout()
    stars.last.locator('button').nth(1).click()
    assert stars.last.locator('.filled').count() == 2
    page.click('#desk summary')
    page.fill('#reviewer', 'Automated test')
    page.click('#export')
    page.wait_for_function("document.querySelector('#transfer').value.includes('Loop test')")
    page.evaluate("localStorage.clear()")
    saved = page.input_value('#transfer')
    record = json.loads(saved)['reviews'][first.get_attribute('data-id')]
    assert (record['overall'], record['notes']) == ('2', 'Loop test')
    page.reload()
    page.wait_for_selector('#takes button')
    page.locator('#desk').evaluate('el=>el.open=true')
    page.fill('#transfer', saved)
    page.once('dialog', lambda d: d.accept())
    page.click('#restore')
    assert 'Imported 1' in page.inner_text('#report')
    page.click('#votes [value=voted]')
    assert stars.locator('.filled').count() == 2
    page.click('#filters')
    page.select_option('#verdict', 'Replace')
    assert page.locator('#results .row').count() == 1
    page.set_viewport_size({'width': 375, 'height': 800})
    assert page.evaluate('document.documentElement.scrollWidth') <= 375
    page.click('#reset')
    total = len(twin.read(twin.BANK/'bank.json'))
    assert page.locator('#results .row').count() == total - 1
    page.click('#votes [value=low]')
    assert page.locator('#results .row').count() == 1
    stars.locator('button').nth(2).click()
    assert page.locator('#results .row').count() == 0
    page.click('#votes [value=library]')
    assert page.locator('#results .row').count() == total
    stars.locator('button').first.click()
    assert page.locator('#results .row').count() == total - 1
    page.click('#moves')
    page.select_option('#travel','3')
    page.locator('#parts button').nth(1).click()
    page.wait_for_function("document.querySelector('#phase').textContent.startsWith('Ending')")
    page.select_option('#collection', 'Quiet shifts')
    page.locator('.scene').first.click()
    page.wait_for_function("document.querySelector('#elapsed').textContent !== '0:00' && document.querySelector('#title').textContent==='Morning tide'")


    page.click('.now')
    page.locator('.layer input').first.fill('12')
    page.get_by_text('Play adjusted mix', exact=True).click()
    assert page.locator('.layer output').first.inner_text() == '12%'


def simulator(page, url, root, modules):
    # Compile just the pure mixer and playback adapter into the temporary preview.
    twin.build(root/'assets')
    for name in ('soundMixer', 'positionalSound'):
        js = subprocess.check_output(['node', '--input-type=module', '-e',
            """import {stripTypeScriptTypes} from 'node:module'
            import {readFileSync} from 'node:fs'
            console.log(stripTypeScriptTypes(readFileSync(process.argv[1],'utf8'),{mode:'transform'}))""",
            modules/(name+'.ts')], text=True)
        (root/(name+'.js')).write_text(js.replace("'./soundMixer'", "'./soundMixer.js'")
                                       .replace('../assets/sounds/', './assets/sounds/'))
    page.goto(url)
    page.evaluate((Path(__file__).with_name('twin_check.js')).read_text())


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--modules', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
        root = Path(folder)
        build(root)
        with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=folder)) as http:
            threading.Thread(target=http.serve_forever, daemon=True).start()
            url = f'http://127.0.0.1:{http.server_port}'
            browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
            page = browser.new_page(permissions=['clipboard-read','clipboard-write'])
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.set_default_timeout(10000)
            player(page, url)
            print('Listening room passed')
            if args.modules:
                simulator(page, url, root, args.modules)
                print('Terminal Twin integration passed')
            assert not errors, errors
            browser.close()
            http.shutdown()
