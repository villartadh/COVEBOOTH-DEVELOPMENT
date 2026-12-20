"""M26 inventory and supervised session regression checks on file URLs."""
from pathlib import Path
import csv,os,subprocess
from playwright.sync_api import sync_playwright
from browser_wait import ready
def ok(name,value):
 assert value,name
 print('PASS',name,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 errors=[]
 def openpage():
  page=b.new_page(viewport=dict(width=1366,height=768))
  page.set_default_timeout(6000)
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(Path('Cove.html').resolve().as_uri());ready(page,'!!db')
  return page
 p=openpage()
 def click(k):p.click('#'+k)
 def pin(value='946187'):
  p.fill('#code',value);p.click('#pinForm .primary')
  ready(p,'!checkingPIN')
 def setup():
  click('checkButton');ready(p,'!!latestCheck')
  return p.inner_text('#checkResults')
 rows=p.evaluate("""()=>[...document.querySelectorAll('button,select,input,textarea,summary,a[href]')].map(el=>[
 el.closest('dialog,section,header,footer,aside')?.id||el.closest('dialog,section,header,footer,aside')?.localName||'main',el.localName,el.id,
 (el.getAttribute('aria-label')||el.labels?.[0]?.firstChild?.textContent||el.textContent||el.title||'').trim().replace(/\\s+/g,' ').slice(0,100),
 el.checkVisibility({visibilityProperty:true})?'shown':'hidden'])""")
 with open('evidence/studio-controls.csv','w',newline='') as f:
  writer=csv.writer(f,lineterminator='\n');writer.writerow(['area','element','id','label hint','startup']);writer.writerows(rows)
 print(len(rows),'controls,',p.locator('dialog').count(),'dialogs')
 ok('no duplicate DOM identifiers',p.evaluate("new Set([...document.querySelectorAll('[id]')].map(e=>e.id)).size===document.querySelectorAll('[id]').length"))
 ok('dialogs have a naming reference',p.evaluate("""[...document.querySelectorAll('dialog')].every(d=>d.getAttribute('aria-label')||document.getElementById(d.getAttribute('aria-labelledby')))"""))
 for w,h in [(375,740),(1024,640),(1366,768)]:
  p.set_viewport_size(dict(width=w,height=h))
  ok('Studio fits '+str(w),p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  p.fill('#eventName','')
  report=setup()
  ok('setup reports missing name and camera '+str(w),'Enter an event name' in report and 'Connect a camera' in report)
  ok('setup fits '+str(w),p.evaluate("$('checkDialog').scrollWidth<=$('checkDialog').clientWidth"))
  click('closeChecks')
 p.fill('#eventName','Private rehearsal');p.select_option('#delay','0');click('connect')
 ready(p,"$('live').readyState>=2")
 report=setup()
 ok('basic checks pass independently of optional tools','basic checks passed' in report and 'Other tools' in report)
 ok('no event or device data in report',p.evaluate("!JSON.stringify(latestCheck).includes('Private rehearsal')&&!JSON.stringify(latestCheck).includes('deviceId')"))
 click('closeChecks');click('guest');pin()
 ok('guard activated',p.evaluate('guest&&!!sessionStorage.getItem(guardKey)'))
 ok('only salt and verifier stored',p.evaluate("Object.keys(JSON.parse(sessionStorage.getItem(guardKey))).sort().join(',')==='hash,salt'&&!$('code').value"))
 click('snap');p.wait_for_selector('#finish')
 p.on('dialog',lambda d:d.accept())
 p.reload();p.wait_for_selector('#pin')
 ok('reload hides studio and defers database access',p.is_hidden('#library') and p.is_hidden('#connect') and p.evaluate('restoring&&!db&&!stream&&!shots.length'))
 p.screenshot(path='evidence/reload-guard.png')
 p.keyboard.press('Escape')
 ok('escape and cancel unavailable',p.is_visible('#pin') and p.is_hidden('#cancelPin'))
 pin('1122')
 ok('incorrect PIN keeps session guarded',p.is_visible('#pin') and p.evaluate("!db&&!$('code').value"))
 p.set_viewport_size(dict(width=375,height=740))
 ok('phone recovery fits',p.evaluate("$('pin').scrollWidth<=$('pin').clientWidth"))
 pin();ready(p,'!!db')
 ok('operator recovery clears marker and requires reconnect',p.is_visible('#connect') and p.evaluate('!sessionStorage.getItem(guardKey)&&!stream&&!guest'))
 ok('interrupted session did not save',p.evaluate("tx('prints','readonly',s=>s.count())")==0)
 p.reload();ready(p,'!!db')
 ok('clean reload skips recovery',p.is_hidden('#pin'))
 p.fill('#eventName','Test');click('connect');click('guest');pin();click('leave');pin()
 ok('normal operator exit removes guard',p.evaluate('!guest&&!sessionStorage.getItem(guardKey)'))
 p.evaluate("() => {Storage.prototype.setItem=()=>{throw Error('storage denied')}}")
 ok('storage denial flagged','Allow tab storage' in setup())
 click('closeChecks');click('connect');click('guest');pin()
 ok('storage denial prevents unguarded entry',p.is_visible('#pin') and p.evaluate('!guest'))
 p=openpage();p.evaluate("sessionStorage.setItem(guardKey,'broken')");p.reload();p.wait_for_selector('#pin');pin()
 ok('invalid guard keeps Studio closed',p.is_hidden('#library') and p.evaluate('!db&&restoring'))
 for opener,button,target in [('editBrand','loadScreen','screenFile'),('design','addArt','logoFile'),('manage','importSetup','setupFile'),('deskButton','pickReceipts','receipts')]:
  p=openpage();p.fill('#eventName','Rehearsal');click(opener)
  if opener=='editBrand':p.select_option('#brandIdle','cover')
  with p.expect_file_chooser() as fc:click(button)
  ok(button+' opens correct file chooser',fc.value.element.get_attribute('id')==target)
  fc.value.set_files([]);p.close()
 p=openpage();p.on('dialog',lambda d:d.accept())
 p.fill('#eventName','Rehearsal');p.select_option('#layout','strips');p.select_option('#delay','0')
 click('connect');click('series');ready(p,'!busy&&shots.length===3',10)
 ok('series ends in Studio review',p.is_visible('#save') and p.evaluate('!guest&&dirty'))
 click('clear');click('editChoices');click('allChoices');click('applyChoices')
 click('guest');pin();click('snap');click('abandonChoice')
 ok('leaving picker releases draft',p.evaluate("!$('guestChoices').open&&!shots.length&&guest&&!operatorBase"))
 ok('no page errors '+str(errors),not errors)
 b.close()
