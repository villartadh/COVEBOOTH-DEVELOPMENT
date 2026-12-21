"""Test browser file replacement on a disposable profile with previous release."""
from pathlib import Path
from ci_fixture import fixture
from browser_wait import ready
from playwright.sync_api import sync_playwright
import os,tempfile
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 path=Path(tmp)/'Cove.html'
 old=fixture('v0.41.0-eng.1')
 new=Path('Cove.html').read_bytes()
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page()
 p.on('dialog',lambda d:d.accept())
 def open_build(source):
  p.goto('about:blank')
  path.write_bytes(source);p.goto(path.as_uri());ready(p,'!!db')
 def rows():
  return p.evaluate("tx('prints','readonly',s=>s.getAll())")
 open_build(old)
 p.fill('#eventName','Upgrade demo');p.select_option('#delay','0')
 p.click('#prefs');p.get_by_text('Settings saved').wait_for()
 p.click('#library');p.set_input_files('#archive',Path('Sample.json'))
 p.get_by_text('Restored 3',exact=False).wait_for()
 original=rows()
 assert len(original)==3
 open_build(new)
 ready(p,"document.querySelector('#eventName').value==='Upgrade demo'")
 assert rows()==original
 print('PASS same-path upgrade retains exact saved rows and settings',flush=True)
 open_build(old)
 assert rows()==original
 print('PASS same-path rollback retains exact rows',flush=True)
 open_build(new)
 p.click('#connect');p.get_by_text('Camera ready',exact=False).wait_for()
 p.click('#guest');p.fill('#code','1234');p.click('#pinForm button.primary');p.locator('#pinForm .primary:disabled').wait_for(state='detached')
 p.click('#snap');p.get_by_text('Your photos are ready',exact=False).wait_for()
 p.locator('#finish').wait_for(state='hidden',timeout=68000)
 assert rows()==original and p.evaluate('guest&&!dirty&&!shots.length')
 print('PASS 60-second guest timeout clears draft without saving')
 b.close()
