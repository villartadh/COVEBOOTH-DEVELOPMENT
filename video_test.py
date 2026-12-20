"""Framed video, retake isolation, interruption and explicit local recovery."""
from pathlib import Path
import os,tempfile,json,time,fitz
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
from browser_wait import ready

def ok(label,test):
 assert test,label
 print('PASS',label,flush=True)

with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 d=Path(td);b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 errors=[]
 def fresh():
  page=b.new_page(viewport={'width':1440,'height':980})
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('dialog',lambda e:e.accept())
  page.set_default_timeout(6000)
  page.goto(Path('Cove.html').resolve().as_uri());ready(page,'!!db')
  return page
 p=fresh()
 def click(k):p.click('#'+k)
 def change(k,n):
  p.fill('#'+k,str(n));p.press('#'+k,'Tab')
 def grab(k,name):
  with p.expect_download() as r:click(k)
  r.value.save_as(d/name)
 def settings():
  if not p.evaluate("$('videoTools').open"):p.click('#videoTools summary')
 def choose(k,v):p.select_option('#'+k,v)
 def camera():
  p.evaluate("""()=>{
   const c=document.createElement('canvas');c.width=960;c.height=540
   const ctx=c.getContext('2d')
   function paint(){ctx.fillStyle='#c04020';ctx.fillRect(0,0,960,540);ctx.fillStyle='white';ctx.fillRect(200+(performance.now()/8)%500,170,20,40)}
   paint();clearInterval(window.testTimer);window.testTimer=setInterval(paint,40)
   navigator.mediaDevices.getUserMedia=async()=>c.captureStream(24)
  }""")
  click('connect');ready(p,"!!stream&&!busy&&$('live').readyState>=2")
 def record(k='record'):
  previous=p.evaluate('clipURL')
  click(k);ready(p,'!!recording')
  p.wait_for_timeout(1000)
  canvas_rgb=p.evaluate("Array.from($('movie').getContext('2d').getImageData(350,400,1,1).data)")
  # A reused video element can report loaded data before the new frame is presented.
  p.evaluate('''()=>{
   const v=$('clip'),old=clipURL
   window.presentedTake=null
   function presented(_,meta){
    if(v.currentSrc===clipURL && clipURL!==old){
     window.presentedTake={url:v.currentSrc,time:meta.mediaTime}
    }else v.requestVideoFrameCallback(presented)
   }
   v.requestVideoFrameCallback(presented)
  }''')
  click('record')
  ready(p,"!busy&&!!clipURL&&window.presentedTake?.url===clipURL&&$('clip').currentSrc===clipURL&&$('clip').readyState>=2",10)
  ok('new clip decoded after '+k,p.evaluate('clipURL')!=previous)
  print('source RGB',canvas_rgb,'presented time',p.evaluate('presentedTake.time'),flush=True)
 def sample(x,y):
  return p.evaluate("""([x,y])=>{
   const v=$('clip'),c=document.createElement('canvas'),g=c.getContext('2d')
   c.width=v.videoWidth;c.height=v.videoHeight
   g.drawImage(v,0,0);return [...g.getImageData(x,y,1,1).data].slice(0,3)
  }""",[x,y])
 p.fill('#eventName','Camotes Motion');settings()
 ok('raw hides effects',p.is_hidden('#filmPanel'))
 choose('movieFrame','square');choose('movieLength','30')
 ok('extended durations',p.evaluate("['20','30','60'].every(v=>[...$('movieLength').options].some(o=>o.value===v))"))
 choose('filmLook','grayscale(1)');choose('filmLight','125');choose('filmContrast','110')
 p.fill('#filmTitle','CAMOTES');choose('filmBrand','on');p.fill('#caption','Island nights')
 camera();click('record');ready(p,'!busy')
 ok('missing logo prevents recording',not p.evaluate('!!recording') and 'logo' in p.inner_text('#msg'))
 p.evaluate("""()=>{
 const c=document.createElement('canvas');c.width=140;c.height=55
 const g=c.getContext('2d');g.fillStyle='#ffb42a';g.fillRect(0,0,140,55)
 g.fillStyle='#123432';g.font='bold 30px sans-serif';g.fillText('COVE',24,38)
 $('branding').value=JSON.stringify({name:'Cove',idle:'live',color:'#125a50',logo:c.toDataURL()})
 }""")
 click('prefs');ready(p,"$('msg').textContent==='Settings saved'")
 p.reload();ready(p,"$('eventName').value==='Camotes Motion'");settings()
 ok('startup restores video controls',p.input_value('#filmLight')=='125' and p.input_value('#filmTitle')=='CAMOTES')
 for key,value in [('filmLight','160'),('filmContrast','unknown'),('filmLook','url(x)'),('filmCorner','outside'),('filmTitle','x'*43),('filmBrand','other')]:
  ok('invalid '+key+' rejected',p.evaluate("([k,v])=>{const s=settings();s[k]=v;try{valid(s);return false}catch{return true}}",[key,value]))
 click('manage');click('newEvent');ready(p,"$('eventStatus').textContent.startsWith('Saved')")
 grab('exportEvent','Camotes-Motion.json');p.close();p=fresh()
 click('manage');p.set_input_files('#setupFile',d/'Camotes-Motion.json')
 ready(p,"$('eventStatus').textContent.startsWith('Saved')");click('openEvent');ready(p,"!$('events').open")
 settings()
 ok('event import restores overlay',p.input_value('#filmBrand')=='on' and p.input_value('#filmTitle')=='CAMOTES')
 camera()
 p.evaluate("""()=>{const v=$('live');window.frameCalls=0
 const original=v.requestVideoFrameCallback.bind(v)
 v.requestVideoFrameCallback=fn=>original((...args)=>{frameCalls++;fn(...args)})}""")
 record()
 ok('framed capture waits for a presented camera frame',p.evaluate('frameCalls>0'))
 ok('video look independent of print',p.input_value('#look')=='none')
 rgb=sample(350,400);print('center',rgb)
 ok('decoded contrast and brightness after grayscale',max(rgb)-min(rgb)<8 and 104<=rgb[0]<=118)
 logo=sample(48,60);print('logo',logo)
 ok('decoded logo keeps color',logo[0]>210 and logo[1]>135 and logo[2]<95)
 ok('caption strip separate',max(sample(60,702))<70)
 ok('video not stored by default',p.evaluate("async()=>!(await tx('options','readonly',s=>s.get('clip/camotes motion')))"))
 grab('downloadVideo','first.webm');first=(d/'first.webm').read_bytes()
 p.evaluate("window.originalTake=clipBlob");click('retakeVideo');ready(p,'!!recording')
 ok('retake has accessible stop and locked settings',p.is_visible('#record') and p.is_disabled('#filmTitle') and p.is_disabled('#discardVideo'))
 p.evaluate('cameraLost(stream)');ready(p,'!busy')
 ok('interrupted retake retains old clip',p.evaluate("clipBlob===originalTake&&!stream&&!recording&&!priorTake&&$('movie').hidden"))
 grab('downloadVideo','after.webm');ok('interruption preserves exact WebM',(d/'after.webm').read_bytes()==first)
 camera();choose('filmCorner','lowerRight');choose('filmLook','none');choose('filmLight','100');choose('filmContrast','100')
 record('retakeVideo')
 ok('new take retained beside first',p.evaluate('priorTake===originalTake&&clipBlob!==originalTake'))
 rgb=sample(350,400);print('decoded retake RGB',rgb,flush=True)
 ok('retake restores camera color',rgb[0]>170 and rgb[1]<90)
 ok('lower overlay clears caption',sample(680,570)[0]<65 and sample(680,570)[1]>55)
 p.locator('#clipBox').scroll_into_view_if_needed();p.screenshot(path='evidence/video-retake.png')
 click('swapVideo');ready(p,"$('clip').readyState>=2")
 ok('switch recovers original',p.evaluate('clipBlob===originalTake'))
 click('keepVideo');ready(p,"$('msg').textContent.startsWith('Video kept')")
 click('discardVideo');ok('discard releases both previews',p.evaluate('!clipURL&&!clipBlob&&!priorTake'))
 p.reload();ready(p,'!!db');settings()
 p.fill('#eventName','Other');click('loadVideo');ready(p,'!busy')
 ok('event isolation',p.evaluate('!clipBlob') and 'No local video' in p.inner_text('#msg'))
 p.fill('#eventName','CAMOTES MOTION');click('loadVideo');ready(p,"!busy&&$('clip').readyState>=2")
 grab('downloadVideo','saved.webm')
 ok('explicit recovery after reload is byte exact',(d/'saved.webm').read_bytes()==first)
 click('deleteVideo');ready(p,"$('msg').textContent.startsWith('Local video copy cleared')")
 ok('delete leaves preview available',p.evaluate('!!clipURL'))
 click('discardVideo');click('loadVideo');ready(p,'!busy')
 ok('deleted clip unavailable',p.evaluate('!clipURL') and 'No local video' in p.inner_text('#msg'))
 ok('no gallery prints',p.evaluate("tx('prints','readonly',s=>s.count())")==0)
 p.evaluate("tx('options','readwrite',s=>s.put(new Blob(['damaged'],{type:'video/webm'}),'clip/camotes motion'))")
 click('loadVideo');ready(p,'!busy',9)
 ok('corrupt stored media refused',p.evaluate('!clipBlob') and 'decode' in p.inner_text('#msg'))
 click('deleteVideo');ready(p,'!busy')
 camera();choose('movieFrame','square');choose('movieLength','60')
 start=time.monotonic();click('record');ready(p,'!!recording')
 ready(p,"!busy&&$('clip').readyState>=2",75)
 took=time.monotonic()-start
 print('60 second recording wall time',round(took,2),flush=True)
 ok('60 second timed capture',59.7<=took<=70 and p.evaluate('clipBlob.size>1000&&!recording'))
 p.evaluate("""()=>{window.savedPut=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(){throw new DOMException('Full','QuotaExceededError')}}""")
 click('keepVideo');ready(p,"!busy&&$('msg').textContent.includes('Storage full')")
 ok('storage failure preserves clip',p.evaluate("!!clipBlob&&!!clipURL&&!$('downloadVideo').disabled"))
 p.evaluate('()=>{IDBObjectStore.prototype.put=savedPut}')
 grab('downloadVideo','long.webm')
 ok('download survives storage failure',(d/'long.webm').read_bytes()[:4]==bytes.fromhex('1a45dfa3'))
 click('discardVideo');click('connect')
 ok('no page exceptions '+str(errors),not errors)
 Path('Camotes-Motion.json').write_bytes((d/'Camotes-Motion.json').read_bytes())
 b.close()
