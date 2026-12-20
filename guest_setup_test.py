"""Supervised guest setup, real countdown intervals, expiry and local diagnostics."""
import tempfile,os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready

def ok(label,condition):
 assert condition,label
 print('PASS',label,flush=True)
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 d=Path(tmp)
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 errors=[]
 def fresh():
  p=b.new_page(viewport={'width':1366,'height':768})
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_default_timeout(7000)
  p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
  return p
 p=fresh()
 def click(id):p.click('#'+id)
 def setval(id,value):p.select_option('#'+id,str(value))
 def grab(id,name):
  with p.expect_download() as r:click(id)
  r.value.save_as(d/name)
 def pin():
  p.fill('#code','6953');p.click('#pinForm .primary');p.locator('#pinForm .primary:disabled').wait_for(state='detached')
 def probe():
  click('checkButton');ready(p,'!!latestCheck')
 def count():return p.evaluate("tx('prints','readonly',s=>s.count())")
 def capture():
  click('snap');ready(p,"!busy&&shots.length===3",10)
 p.fill('#eventName','Private fixture 289')
 p.evaluate("""()=>{window.cameraCalls=0;window.printCalls=0;window.print=()=>printCalls++
 const fn=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices)
 navigator.mediaDevices.getUserMedia=(opts)=>{cameraCalls++;return fn(opts)}}""")
 probe()
 ok('preflight has no camera or printing side effects',p.evaluate('cameraCalls===0&&printCalls===0&&!stream'))
 ok('probe leaves storage empty',count()==0 and p.evaluate("tx('options','readonly',s=>s.count())")==0)
 ok('unconnected camera requires review',p.evaluate("latestCheck.checks.find(r=>r.name==='Camera').status==='Review'"))
 p.evaluate("""()=>{window.originalAdd=IDBObjectStore.prototype.add
 IDBObjectStore.prototype.add=function(...args){const req=originalAdd.apply(this,args)
 if(this.name==='options')this.transaction.abort()
 return req}}""")
 click('runChecks');ready(p,"latestCheck?.checks[0].status==='Review'")
 ok('failed storage test reported',p.is_enabled('#saveChecks'))
 p.evaluate('()=>{IDBObjectStore.prototype.add=originalAdd}')
 click('closeChecks')
 setval('layout','strips');setval('delay',5)
 p.click('#guestTools summary')
 ok('six strip slots have three timing controls',p.locator('.poseRow:visible').count()==3)
 setval('wait1',3);p.fill('#cue1','Test')
 click('resetTiming')
 ok('clear override restores defaults',p.input_value('#wait1')==p.input_value('#cue1')=='')
 for i,seconds in enumerate([1,0,2],1):setval('wait'+str(i),seconds)
 for i,text in enumerate(['Big smile!','Wave hello','Last pose'],1):p.fill('#cue'+str(i),text)
 p.fill('#welcome','Camotes Island • Celebration');p.fill('#startLabel','Take our photos')
 setval('theme','ocean');setval('reviewTime',15)
 click('prefs');p.get_by_text('Settings saved',exact=True).wait_for()
 p.reload();ready(p,"!!db&&!busy&&$('theme').value==='ocean'")
 ok('startup timers restored',p.evaluate("[1,2,3].map(i=>$('wait'+i).value)")==['1','0','2'])
 click('manage');click('newEvent');p.get_by_text('Saved Private',exact=False).wait_for()
 grab('exportEvent','setup.json')
 data=json.loads((d/'setup.json').read_text())
 ok('saved guest setup',data['setup']['cue3']=='Last pose' and data['setup']['reviewTime']=='15')
 p.close();p=fresh();click('manage')
 for key,value in [('wait1','11'),('theme','url(fake)'),('cue1','z'*49),('reviewTime','2')]:
  data2=json.loads((d/'setup.json').read_text());data2['setup'][key]=value
  (d/'bad.json').write_text(json.dumps(data2))
  p.evaluate("$('eventStatus').textContent=''")
  p.set_input_files('#setupFile',d/'bad.json')
  p.locator('#eventStatus').get_by_text('Invalid',exact=False).wait_for()
  ok('invalid '+key+' refused',p.is_disabled('#eventList'))
 p.set_input_files('#setupFile',d/'setup.json');p.get_by_text('Saved Private',exact=False).wait_for()
 click('openEvent');click('connect');ready(p,"!!stream&&!busy&&$('live').readyState>=2")
 probe()
 ok('connected camera and storage reported',p.evaluate("latestCheck.checks.filter(r=>['Storage','Camera','Photo rendering'].includes(r.name)&&r.status==='OK').length===3"))
 p.screenshot(path='evidence/checks.png');grab('saveChecks','check.json')
 report=(d/'check.json').read_text()
 ok('minimal diagnostic export',set(json.loads(report))=={'build','utc','display','checks'} and all(w not in report for w in ['Private fixture','Camotes','data:image','deviceId','fake_device','6953','file:///']))
 click('closeChecks');click('guest');pin()
 ok('custom welcome and theme transferred',p.inner_text('#greeting')=='Camotes Island • Celebration' and p.evaluate("document.body.dataset.theme==='ocean'"))
 ok('custom start and cue',p.inner_text('#snap')=='Take our photos' and p.inner_text('#cueLine')=='Big smile!')
 ok('operator tools hidden',not p.is_visible('#checkButton') and not p.is_visible('#guestTools'))
 p.screenshot(path='evidence/guest-welcome.png')
 p.evaluate("""()=>{window.eventsSeen=[];const fn=window.createImageBitmap
 window.createImageBitmap=(...args)=>{eventsSeen.push([performance.now(),$('cueLine').textContent]);return fn(...args)}
 $('snap').addEventListener('click',()=>window.started=performance.now(),true)}""")
 capture()
 events=p.evaluate('eventsSeen');start=p.evaluate('started')
 delta=[round(events[i][0]-(events[i-1][0] if i else start)) for i in range(3)]
 print('Elapsed milliseconds including inter-pose pauses',delta,flush=True)
 ok('each cue shown at capture',[e[1] for e in events]==['Big smile!','Wave hello','Last pose'])
 ok('one, zero and two second overrides',950<=delta[0]<2500 and 650<=delta[1]<1700 and 2600<=delta[2]<4200)
 ok('review countdown visible',p.inner_text('#reviewClock') in ['15 s','14 s'] and p.is_visible('#discardGuest'))
 click('discardGuest')
 ok('explicit discard clears guest data',count()==0 and p.evaluate("guest&&!dirty&&!shots.length&&$('reviewClock').hidden"))
 capture();ready(p,"!shots.length&&!dirty",19)
 ok('15 second automatic discard',count()==0 and p.is_visible('#snap') and not p.is_visible('#discardGuest'))
 click('leave');pin()
 ok('operator theme and controls restored',p.is_visible('#checkButton') and p.evaluate("!guest&&!document.body.dataset.theme&&!stream"))
 ok('no page errors',not errors)
 b.close()
