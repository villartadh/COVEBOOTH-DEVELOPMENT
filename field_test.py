"""Test the manual recording tool only. No Windows test results are generated."""
from pathlib import Path
import tempfile,os,json
from playwright.sync_api import sync_playwright

def ok(label,v):
 assert v,label
 print('PASS',label,flush=True)
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 d=Path(td);b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 p=b.new_page(viewport={'width':1366,'height':900})
 p.set_default_timeout(4000)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(Path('Windows-Checks.html').resolve().as_uri())
 ok('all manual cases start pending','Pending 38' in p.inner_text('#summary') and p.locator('article').count()==38)
 ok('25 unique scaling checks',p.evaluate("new Set(controls.filter(c=>c.id.startsWith('W3-')).map(c=>c.id)).size===25"))
 p.screenshot(path='evidence/windows-checks.png')
 p.click('#save');ok('target and setup required','Select Windows' in p.inner_text('#feedback'))
 p.select_option('#target','Windows 11 x64');p.fill('#setup','Synthetic test only')
 p.get_by_label('H2b result').select_option('Blocked')
 p.click('#save');ok('nonpending observation required','H2b' in p.inner_text('#feedback'))
 p.get_by_label('H2b observations').fill('Synthetic fixture only')
 p.select_option('#filter','Blocked')
 ok('status filtering',p.locator('article:visible').count()==1)
 with p.expect_download() as down:p.click('#save')
 path=d/'progress.json';down.value.save_as(path)
 data=json.loads(path.read_text())
 ok('no automated acceptance',all(row['state'] in ['Pending','Blocked'] for row in data['results']))
 p.reload();p.set_input_files('#source',path);p.get_by_text('Report loaded.').wait_for()
 ok('resume notes and state',p.get_by_label('H2b observations').input_value()=='Synthetic fixture only' and 'Blocked 1' in p.inner_text('#summary'))
 data['results'][-1]['id']='wrong';bad=d/'bad.json';bad.write_text(json.dumps(data))
 p.set_input_files('#source',bad);p.get_by_text('Invalid report row.').wait_for()
 ok('invalid import preserves prior results','Blocked 1' in p.inner_text('#summary'))
 p.set_viewport_size({'width':390,'height':844})
 ok('narrow screen and no uncaught errors',not errors and p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
 b.close()
