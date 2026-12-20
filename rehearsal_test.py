"""Verify that supervised practice leaves the existing event database unchanged."""
import os,json,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready
def ok(name,test):
 assert test,name
 print('PASS',name,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page(viewport=dict(width=1366,height=940),bypass_csp=True)
 errors=[];downloads=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('download',lambda d:downloads.append(d.suggested_filename))
 p.on('dialog',lambda d:d.accept());p.set_default_timeout(9000)
 p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
 def click(k):p.click('#'+k)
 def pin(value='3521'):
  p.fill('#code',value);p.click('#pinForm .primary');ready(p,'!checkingPIN')
 def connect():
  click('connect');ready(p,"!!stream&&!busy&&$('live').readyState>=2")
 def state():
  return p.evaluate("""async()=>{const out=[]
   for(const store of ['prints','options'])out.push(await tx(store,'readonly',s=>s.getAllKeys()),await tx(store,'readonly',s=>s.getAll()))
   return out}""")
 def answer(value):
  click('snap');p.wait_for_selector('#answer')
  p.fill('#answer',value);click('nextAnswer');p.wait_for_selector('#finish')
 def leave():
  click('leave');pin();ready(p,'!guest&&!stream')
 def setup():
  p.fill('#eventName','Camotes');p.select_option('#delay','0')
  p.evaluate("""()=>{
   $('survey').value=JSON.stringify([{title:'Sample word',kind:'short',required:true,options:[]}])
   $('sessionDesign').value=JSON.stringify({Duration:'10',Save:'Keep photo',Note:'Live confirmation'})
  }""")
 setup()
 click('rehearse');ok('camera required',p.is_hidden('#pin'))
 sample=json.loads(Path('Sample.json').read_text())['prints'][0]
 p.evaluate("""async row=>{
  row.prefs.eventName='Camotes'
  await archiveTransaction('readwrite',(s,o)=>{insertPrint(s,o,row);o.put({id:row.id,name:'Camotes',date:row.date,consent:row.date,state:'queued'},deliveryKey(row.id))})
  await reserve('Camotes',crypto.randomUUID(),2)
  window.writes=0;const prior=IDBDatabase.prototype.transaction
  IDBDatabase.prototype.transaction=function(...args){if(rehearsal&&args[1]==='readwrite')writes++;return prior.apply(this,args)}
 }""",sample)
 connect();before=state()
 click('rehearse');ok('PIN explains practice','discarded' in p.inner_text('#codeHelp'))
 click('cancelPin');ok('cancel stays in Studio',p.evaluate('!guest&&!rehearsal'))
 click('rehearse');pin();ready(p,'guest&&!!rehearsal')
 ok('practice clearly marked',p.is_visible('#practiceBar') and 'REHEARSAL' in p.inner_text('#practiceBar'))
 ok('operator controls hidden',all(p.is_hidden('#'+k) for k in ['library','rehearse','deskButton','checkButton','save']))
 click('snap');p.wait_for_selector('#answer')
 ok('survey explains practice','Rehearsal' in p.inner_text('#surveyNotice'))
 click('nextAnswer');ok('required rule retained',p.is_visible('#answer') and p.inner_text('#answerError'))
 p.fill('#answer','practice-only');click('nextAnswer');p.wait_for_selector('#finish')
 ok('practice overrides live save label',p.inner_text('#finish')=='Finish rehearsal round')
 p.screenshot(path='evidence/rehearsal.png')
 axe=subprocess.check_output(['node','-p',"require.resolve('axe-core/axe.min.js')"],text=True).strip()
 p.add_script_tag(path=axe)
 issues=p.evaluate("""async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>[v.id,v.nodes[0].target])""")
 ok('review accessibility '+str(issues),not issues)
 for op in ['savePrint()', "reserve('Camotes',sessionKey,1)","changeDelivery('test','queued')"]:
  ok('guard '+op,p.evaluate("async()=>{try{await "+op+";return false}catch(e){return e.message.includes('rehearsal')}}"))
 click('finish');p.wait_for_selector('#thanksDialog')
 ok('practice confirmation excludes live claim','discarded' in p.inner_text('#thanksDialog') and 'SAVED' not in p.inner_text('#thanksDialog') and 'Live confirmation' not in p.inner_text('#thanksDialog'))
 ok('round clears photos and survey',p.evaluate('!shots.length&&!dirty&&!pendingSurvey&&!document.querySelector("#answer")'))
 ok('all existing records unchanged',state()==before)
 click('nextGuest')
 p.set_viewport_size(dict(width=375,height=760))
 ok('mobile width fits',p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
 p.evaluate('window.scrollTo(0,document.body.scrollHeight)')
 ok('practice banner stays on screen',p.locator('#practiceBar').bounding_box()['y']>=0)
 answer('test');click('again')
 ok('retakes do not increment',p.evaluate('rehearsal.finished===1&&!shots.length'))
 answer('again');click('finish');click('nextGuest')
 ok('second round counted','2 completed' in p.inner_text('#practiceBar'))
 click('leave');pin('0000')
 ok('incorrect exit PIN keeps practice active',p.evaluate("!!rehearsal&&guest&&$('pin').open"))
 pin();ready(p,'!guest&&!stream')
 ok('summary has count only','2 rounds' in p.inner_text('#practiceSummary') and not p.is_visible('#practiceBar'))
 ok('zero practice writes or downloads',p.evaluate('writes===0') and state()==before and not downloads)
 p.set_viewport_size(dict(width=1366,height=940))
 connect();click('guest');pin();ready(p,'guest&&!rehearsal')
 answer('live')
 ok('live labels restored',p.inner_text('#finish')=='Keep photo' and 'Rehearsal' not in p.text_content('#surveyNotice'))
 click('finish');p.wait_for_selector('#thanksDialog')
 ok('live confirmation restored','Live confirmation' in p.inner_text('#thanksDialog'))
 click('nextGuest');leave()
 live=state()
 ok('one real save',len(live[0])==len(before[0])+1 and 'practice-only' not in str(live) and sum(k.startswith('answer/') for k in live[2])==1)
 connect();click('rehearse');pin();answer('unsaved')
 p.reload();p.wait_for_selector('#pin')
 ok('reload protects Studio',p.evaluate('restoring&&!db&&!shots.length&&!rehearsal'))
 pin();ready(p,'!!db&&!restoring')
 ok('interrupted round leaves records intact',state()==live)
 ok('no page errors '+str(errors),not errors)
 b.close()
