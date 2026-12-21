"""Verify a read-only trip through 0.14.0 with synthetic 0.46.0 survey data."""
from pathlib import Path
from ci_fixture import fixture
from playwright.sync_api import sync_playwright
from browser_wait import ready
import tempfile, os
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
 path=Path(tmp)/'Cove.html'
 current=Path('Cove.html').read_bytes()
 prior=fixture('v0.14.0-eng.1')
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 context=b.new_context()
 def open_app(data):
  path.write_bytes(data)
  page=context.new_page()
  page.goto(path.as_uri())
  ready(page,'!!db')
  return page
 p=open_app(current)
 p.fill('#eventName','Fixture')
 p.click('#editSurvey')
 p.click('#addQuestion')
 p.fill('#questions .prompt','Test prompt')
 p.click('#applySurvey')
 p.click('#prefs')
 ready(p,"$('msg').textContent==='Settings saved'")
 questions=p.input_value('#survey')
 assert 'Test prompt' in questions
 record=dict(id='sample',date='2026-12-20T00:00:00.000Z',name='Fixture',answers=[dict(title='Test prompt',kind='short',value='Sample answer')])
 p.evaluate("r=>tx('prints','readwrite',s=>s.add({id:r.id,date:r.date,prefs:settings()}))",record)
 p.evaluate("r=>tx('options','readwrite',s=>s.add(r,'answer/sample'))",record)
 p.close()
 p=open_app(prior)
 ready(p,"$('eventName').value==='Fixture'")
 assert not p.locator('#viewResponses').count()
 print('PASS prior version opens startup settings without survey controls')
 p.close()
 p=open_app(current)
 ready(p,"$('eventName').value==='Fixture'")
 assert p.input_value('#survey')==questions
 print('PASS read-only rollback preserves survey definition')
 p.click('#viewResponses')
 p.wait_for_selector('#responseDialog')
 ready(p,"!$('responseCount').textContent.startsWith('Checking')")
 assert 'Sample answer' in p.inner_text('#responseData')
 print('PASS reapplying current build displays the synthetic response')
 p.close()
 p=open_app(fixture('v0.15.0-eng.1'))
 ready(p,"$('eventName').value==='Fixture'")
 p.click('#viewResponses')
 p.wait_for_selector('#responseDialog')
 assert 'Sample answer' in p.inner_text('#responseData')
 print('PASS 0.15.0 viewer can read existing answer after rollback')
 p.once('dialog',lambda d:d.accept())
 p.click('#deleteResponse')
 ready(p,"$('responseCount').textContent.includes('No responses')")
 p.close()
 p=open_app(current)
 ready(p,"$('eventName').value==='Fixture'")
 p.click('#viewResponses')
 ready(p,"$('responseCount').textContent.includes('No responses')")
 assert p.is_disabled('#exportResponses') and p.evaluate("()=>tx('prints','readonly',s=>s.count())")==1
 print('PASS 0.15.0 deletion remains effective after upgrade with print retained')
 b.close()
