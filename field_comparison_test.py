"""Compare disposable reports without recording real equipment results."""
import copy, json, os, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

def check(label, condition):
    assert condition, label
    print('PASS', label, flush=True)

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROME'))
    page = browser.new_page()
    page.set_default_timeout(4000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(Path('Windows-Checks.html').resolve().as_uri())
    page.select_option('#target', 'Windows 11 x64')
    page.fill('#setup', 'PRIVATE setup')
    page.get_by_label('W1a result').select_option('Pass')
    page.get_by_label('W1a observations').fill('PRIVATE observation')

    def save(selector):
        with page.expect_download() as download:
            page.click(selector)
        return json.loads(download.value.path().read_text())

    def load(report, selector='#prior'):
        data = report if isinstance(report, bytes) else json.dumps(report).encode()
        page.set_input_files(selector, dict(name='report.json', mimeType='application/json', buffer=data))

    current = save('#save')
    prior = copy.deepcopy(current)
    prior['utc'] = '2025-01-01T00:00:00Z'
    prior['results'][0]['state'] = 'Blocked'
    prior['results'][1].update(state='Pass', note='PRIVATE earlier note')
    load(prior)
    page.locator('#changes').wait_for()
    check('counts gains and lost passes', '2 changed · 1 no longer passing · 1 newly passing' in page.inner_text('#counts'))
    check('lost passes appear first', page.locator('#delta button').first.inner_text().startswith('W1b'))
    check('earlier notes discarded', 'earlier note' not in page.evaluate('JSON.stringify(baseline)'))
    check('comparison leaves current results intact', save('#save')['results'] == current['results'])
    out = save('#exportChanges')
    check('export allowlist', set(out) == {'kind','build','results'} and len(out['results']) == 38
          and all(set(row) == {'id','before','after'} for row in out['results']) and 'PRIVATE' not in str(out))
    check('correct direction', out['results'][0] == dict(id='W1a', before='Blocked', after='Pass'))
    for bad, message in [(dict(prior, target='Windows 10 x64'),'same Windows'),
                         (dict(prior, setup='different'),'same Windows'),
                         (dict(prior, build='other'),'this build'),
                         (dict(prior, utc='bad'),'report date'),
                         (dict(prior, utc='2099-01-01T00:00:00Z'),'newer report first'),
                         (dict(prior, evidence={'windows':{}}),'diagnostic report'),
                         (dict(prior, results=[]),'Incomplete report'),
                         (b'{','readable field'), (b' ' * 200001,'200 KB')]:
        load(bad)
        page.locator('#compareError').get_by_text(message).wait_for()
        check('preserves comparison after '+message, page.evaluate('pairs()') == out['results'])
    check('exports retained comparison after invalid imports', save('#exportChanges') == out)
    page.select_option('#filter','Pass')
    page.locator('#delta button').first.click()
    check('jump reveals filtered case', page.evaluate("document.activeElement.getAttribute('aria-label')")=='W1b result')
    page.get_by_label('W1b result').select_option('Pass')
    check('live recalculation', '1 changed · 0 no longer passing' in page.inner_text('#counts'))
    page.click('#exportChanges')
    check('incomplete observations rejected','W1b' in page.inner_text('#compareError'))
    page.get_by_label('W1b observations').fill('test')
    page.fill('#setup','different')
    check('comparison paused after setup change',page.is_hidden('#changes'))
    page.fill('#setup','PRIVATE setup')
    page.set_viewport_size({'width':360,'height':760})
    check('mobile comparison fits',page.is_visible('#changes') and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    page.click('#forget')
    check('clear preserves edits',page.is_hidden('#changes') and page.get_by_label('W1b observations').input_value()=='test')
    save('#save')
    load(prior)
    page.locator('#changes').wait_for()
    load(current,'#source')
    page.get_by_text('Report loaded.').wait_for()
    check('resume detaches prior comparison',page.is_hidden('#changes') and not errors)
    browser.close()
