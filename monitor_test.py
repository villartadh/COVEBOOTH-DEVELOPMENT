"""Authenticated read-only event monitor, timer and cross-tab regression coverage."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready
import os,json,subprocess
def ok(name,test):
 assert test,name
 print('PASS',name,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 ctx=b.new_context(viewport=dict(width=1366,height=900),bypass_csp=True)
 errors=[]
 def tab():
  t=ctx.new_page();t.set_default_timeout(9000)
  t.on('pageerror',lambda e:errors.append(str(e)))
  t.on('dialog',lambda d:d.accept())
  t.goto(Path('Cove.html').resolve().as_uri());ready(t,'!!db')
  return t
 p=tab();other=tab()
 def click(k):p.click('#'+k)
 def pin(code='3737'):
  p.fill('#code',code);p.click('#pinForm .primary');ready(p,'!checkingPIN')
 def start(mode):
  click('connect');ready(p,"!!stream&&!busy&&$('live').readyState>=2")
  click(mode);pin();ready(p,'guest')
 def leave():
  click('leave');pin();ready(p,'!guest&&!stream')
 def loaded():ready(p,"$('liveMonitor').open&&$('monitorStats').childElementCount===4&&!$('refreshMonitor').disabled")
 def view():click('monitorButton');pin();loaded()
 def values():return p.locator('#monitorStats strong').all_text_contents()
 def photos():return p.evaluate("tx('prints','readonly',s=>s.count())")
 p.fill('#eventName','Beach');p.select_option('#delay','0')
 ok('hidden in Studio',p.is_hidden('#monitorButton'))
 start('rehearse');ok('hidden during rehearsal',p.is_hidden('#monitorButton'));leave()
 start('guest');ok('visible during live mode',p.is_visible('#monitorButton'))
 guard=p.evaluate("sessionStorage.getItem(guardKey)")
 click('monitorButton');pin('0000')
 ok('incorrect PIN reveals no data',p.is_visible('#pin') and p.is_hidden('#liveMonitor') and not p.text_content('#monitorStats'))
 click('cancelPin');ok('cancel stays in booth',p.evaluate('guest&&!!stream'))
 view()
 ok('empty event displays zeros',values()==['0']*4)
 ok('valid PIN keeps reload guard',p.evaluate("sessionStorage.getItem(guardKey)")==guard)
 click('resumeGuest')
 ok('return clears private fields',p.evaluate("!$('monitorName').textContent&&!$('monitorStats').childElementCount&&!$('monitorNote').textContent"))
 click('monitorButton');ok('requires PIN again',p.is_visible('#pin') and p.input_value('#code')=='');click('cancelPin')
 p.evaluate("""()=>{window.origVerifier=verifier;verifier=async(...args)=>{const v=await origVerifier(...args);await new Promise(resolve=>window.allowVerify=resolve);return v}}""")
 click('monitorButton');p.fill('#code','3737');p.click('#pinForm .primary');ready(p,'!!window.allowVerify')
 p.evaluate("""()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'));delete document.hidden}""")
 click('leave')
 p.evaluate("()=>{verifier=origVerifier;allowVerify()}");ready(p,'!checkingPIN')
 ok('interrupted PIN cannot authorize a different action',p.evaluate("guest&&$('pin').open&&!$('liveMonitor').open") and p.evaluate('sessionStorage.getItem(guardKey)')==guard)
 click('cancelPin')
 sample=json.loads(Path('Sample.json').read_text())['prints'][0]
 ids=other.evaluate("""async original=>{
  const data=['queued','prepared','failed','received','queued'].map((state,i)=>({
    ...original,id:crypto.randomUUID(),session:i===3?null:'repeat',
    prefs:{...original.prefs,eventName:i===4?'Beach B':' BEACH '},state}))
  await archiveTransaction('readwrite',(s,o)=>{
   for(const row of data){
    insertPrint(s,o,row)
    o.put({id:row.id,name:row.prefs.eventName,consent:row.date,state:row.state},deliveryKey(row.id))
   }
   o.put({id:'orphan',name:'Beach',consent:original.date,state:'queued'},deliveryKey('orphan'))
   o.put({name:'Beach',answers:['private-answer']},responseKey(data[0].id))
  })
  await reserve('Beach B',crypto.randomUUID(),7)
  await reserve('beach',crypto.randomUUID(),3)
  return data.map(r=>r.id)
 }""",sample)
 click('snap');p.wait_for_selector('#finish')
 p.evaluate("""()=>{
  window.writes=0;const prior=IDBDatabase.prototype.transaction
  IDBDatabase.prototype.transaction=function(...args){if(args[1]==='readwrite')writes++;return prior.apply(this,args)}
 }""")
 key=p.evaluate('sessionKey')
 view()
 ok('event filter, deduplication and pending sheets',values()==['1','4','3','3'])
 body=p.inner_text('#liveMonitor')
 ok('status breakdown','1 queued' in body and '1 awaiting receipt' in body and '1 failed' in body)
 ok('unknown sessions counted separately','1 photo without' in body)
 ok('no unrelated names, IDs, survey data or media',not any(v in body for v in ['Beach B','private-answer']+ids) and not p.locator('#liveMonitor img, #liveMonitor canvas').count())
 ok('review timer paused',p.evaluate('reviewRemaining>0&&shots.length===1&&dirty'))
 p.screenshot(path='evidence/monitor.png')
 axe=subprocess.check_output(['node','-p',"require.resolve('axe-core/axe.min.js')"],text=True).strip()
 p.add_script_tag(path=axe)
 issues=p.evaluate("""async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>[v.id,v.nodes[0].target])""")
 ok('monitor accessibility '+str(issues),not issues)
 p.set_viewport_size(dict(width=375,height=720))
 ok('narrow layout fits',p.evaluate("$('liveMonitor').scrollWidth<=$('liveMonitor').clientWidth"))
 job=other.evaluate("reserve('Beach',crypto.randomUUID(),2)")
 p.wait_for_function("document.querySelectorAll('#monitorStats strong')[2]?.textContent==='5'",timeout=9000)
 ok('automatic cross-tab refresh',values()[2]=='5')
 other.evaluate("id=>settle('Beach',id,1)",job)
 click('refreshMonitor');loaded()
 ok('manual refresh after reconciliation',values()[2]=='3' and '1 confirmed' in p.inner_text('#monitorStats'))
 ok('no monitor write transactions',p.evaluate('writes===0'))
 p.keyboard.press('Escape')
 ok('escape resumes same draft and remaining time',p.evaluate("guest&&!!stream&&shots.length===1&&reviewRemaining===null&&reviewEnd>Date.now()") and p.evaluate('sessionKey')==key)
 view()
 p.evaluate("()=>{monitorUntil=Date.now()+150}")
 ready(p,"!$('liveMonitor').open")
 ok('automatic lock clears data',p.is_hidden('#liveMonitor') and not p.text_content('#monitorStats'))
 view()
 p.evaluate("""()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'));delete document.hidden}""")
 ok('hidden tab clears panel',p.is_hidden('#liveMonitor') and not p.text_content('#monitorName'))
 view()
 p.evaluate("""()=>{window.realReport=readReport;readReport=async()=>{throw Error('read error')}}""")
 click('refreshMonitor');ready(p,"$('monitorNote').textContent.includes('Could not read')")
 ok('failed read clears stale counts',not values())
 p.evaluate('()=>{readReport=realReport}')
 click('refreshMonitor');loaded();ok('retry succeeds',values()[1]=='4')
 p.evaluate('()=>{readReport=()=>new Promise(resolve=>window.completeRead=resolve)}')
 click('refreshMonitor');ready(p,'!!window.completeRead');click('resumeGuest')
 p.evaluate('()=>{completeRead([]);readReport=realReport}')
 ok('late result cannot reopen monitor',p.is_hidden('#liveMonitor') and not p.text_content('#monitorStats'))
 click('finish');ready(p,'!busy&&!shots.length')
 ok('exactly one live save after monitor',photos()==6)
 view();ok('new save reflected',values()[:2]==['2','5'])
 p.reload();p.wait_for_selector('#pin')
 ok('reload still requires PIN',p.evaluate("restoring&&!db&&!$('liveMonitor').open&&!$('monitorName').textContent"))
 pin();ready(p,'!!db&&!restoring')
 ok('operator recovery retains saves',photos()==6)
 ok('no page exceptions '+str(errors),not errors)
 b.close()
