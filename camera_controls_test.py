"""Simulated devices with capability and connection faults. No hardware required."""
from pathlib import Path
import os,json,tempfile
from browser_wait import ready
from playwright.sync_api import sync_playwright
def ok(label,value):
 assert value,label
 print('PASS',label,flush=True)
with sync_playwright() as pw,tempfile.TemporaryDirectory() as temp:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page(viewport=dict(width=1366,height=900))
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_default_timeout(7000);p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
 def click(k):p.click('#'+k)
 def choose(k,v):p.select_option('#'+k,v)
 def change(k,v):p.fill('#cam_'+k,str(v))
 def panel():
  if not p.evaluate("$('cameraTools').open"):p.click('#cameraTools summary')
 def connect():click('connect');ready(p,"!busy&&!!stream&&$('live').readyState>=2")
 def apply():click('applyCamera');ready(p,'!busy')
 panel();ok('default automatic mode',p.input_value('#cameraSize')=='auto' and p.is_hidden('#trackPanel'))
 p.fill('#eventName','Device rehearsal');choose('cameraSize','1280');choose('cameraRate','30')
 click('prefs');ready(p,"$('msg').textContent==='Settings saved'")
 p.reload();ready(p,"$('eventName').value==='Device rehearsal'");panel()
 ok('preferred size and rate survive startup',p.input_value('#cameraSize')=='1280' and p.input_value('#cameraRate')=='30')
 for k,v in [('cameraSize','1234'),('cameraRate','120')]:
  ok('invalid '+k+' rejected',p.evaluate("([k,v])=>{try{valid({...settings(),[k]:v});return false}catch{return true}}",[k,v]))
 p.evaluate("""()=>{
  const media=navigator.mediaDevices
  window.flags={};window.names=['alpha','beta'];window.calls=[]
  media.enumerateDevices=async()=>{
   if(flags.noList)throw Error('Private failure')
   return [...names.map(id=>({kind:'videoinput',label:'Test '+id,deviceId:'private-'+id})),{kind:'audioinput',deviceId:'mic'}]
  }
  media.getUserMedia=async request=>{
   calls.push(request)
   if(flags.error)throw new DOMException('Details',flags.error)
   const c=document.createElement('canvas');c.width=640;c.height=480
   const ctx=c.getContext('2d')
   clearInterval(window.paintClock)
   window.paintClock=setInterval(()=>{ctx.fillStyle='#269';ctx.fillRect(0,0,640,480)},40)
   const source=c.captureStream(24),t=source.getVideoTracks()[0]
   window.liveSettings={deviceId:request.video.deviceId?.exact||'private-alpha',width:640,height:480,frameRate:24,focusMode:'continuous',focusDistance:1,brightness:0,exposureCompensation:0,exposureMode:'continuous',exposureTime:2}
   t.getSettings=()=>({...liveSettings})
   t.getCapabilities=()=>{if(flags.noCaps)throw Error('No caps')
    return {brightness:{min:-2,max:2,step:.5},focusMode:['continuous','manual'],focusDistance:{min:0,max:10,step:.5},exposureMode:['manual','continuous'],exposureTime:{min:1,max:100,step:1},exposureCompensation:{min:-3,max:3,step:1},zoom:{min:1,max:1}}}
   t.getConstraints=()=>request.video
   t.applyConstraints=async options=>{
    window.requested=options
    if(flags.reject)throw Error('Device busy')
    if(!flags.ignore)Object.assign(liveSettings,options.advanced[0])
   }
   return source
  }
 }""")
 click('scanCameras');ready(p,"$('devices').options.length===3")
 ok('scan excludes microphones and never opens stream',p.evaluate('calls.length===0&&!stream'))
 choose('devices','private-beta');connect()
 ok('exact camera and preferred format sent without audio',p.evaluate("""calls[0].audio===false&&calls[0].video.deviceId.exact==='private-beta'&&calls[0].video.width.ideal===1280&&calls[0].video.height.ideal===720&&calls[0].video.frameRate.ideal===30"""))
 ok('actual format reported separately','640 × 480' in p.inner_text('#cameraState') and '24 fps' in p.inner_text('#cameraState'))
 ok('preferences locked while connected',p.is_disabled('#cameraRate') and p.is_disabled('#cameraSize'))
 ok('unsupported and fixed controls omitted',p.locator('#cam_zoom,#cam_contrast').count()==0)
 ok('manual controls gated',p.is_disabled('#cam_focusDistance') and p.is_disabled('#cam_exposureTime'))
 choose('cam_focusMode','manual');choose('cam_exposureMode','manual')
 change('focusDistance',3.5);change('brightness',1);change('exposureTime',20);change('exposureCompensation',1)
 apply()
 ok('manual settings confirmed',p.evaluate("liveSettings.focusDistance===3.5&&liveSettings.brightness===1&&liveSettings.exposureTime===20&&liveSettings.exposureCompensation===1") and 'confirmed' in p.inner_text('#trackNote'))
 ok('request kept preferred width',p.evaluate('requested.width.ideal===1280'))
 p.locator('#applyCamera').scroll_into_view_if_needed()
 ok('live preview visible while adjusting controls',p.evaluate("document.getElementById('live').getBoundingClientRect().top>=0&&document.getElementById('live').getBoundingClientRect().bottom<=innerHeight&&document.getElementById('live').getBoundingClientRect().height>0"))
 p.locator('#applyCamera').scroll_into_view_if_needed();p.screenshot(path='evidence/camera-controls.png')
 change('brightness',9);apply();ok('out of range blocked',p.evaluate('liveSettings.brightness===1'))
 p.evaluate('flags.ignore=true');change('brightness',2);apply()
 ok('unconfirmed value reset from device','not confirmed' in p.inner_text('#trackNote') and p.input_value('#cam_brightness')=='1')
 p.evaluate('flags.ignore=false;flags.reject=true');change('brightness',0);apply()
 ok('driver rejection retains live preview','rejected' in p.inner_text('#trackNote') and p.evaluate('stream.active&&!busy'))
 p.set_viewport_size(dict(width=375,height=740))
 ok('camera panel fits phone',p.evaluate("document.documentElement.scrollWidth<=innerWidth"))
 p.set_viewport_size(dict(width=1366,height=900))
 click('checkButton');ready(p,'!!latestCheck')
 report=p.evaluate('JSON.stringify(latestCheck)')
 ok('diagnostic contains actual format without camera identity','640 × 480' in report and 'private-beta' not in report and 'Test beta' not in report)
 click('closeChecks');click('manage');click('newEvent');ready(p,"$('eventStatus').textContent.startsWith('Saved')")
 with p.expect_download() as dl:click('exportEvent')
 data=dl.value.path().read_text();setup=json.loads(data)['setup']
 ok('setup excludes device identity and live values',setup['cameraSize']=='1280' and setup['cameraRate']=='30' and 'private-beta' not in data and 'focusDistance' not in data)
 click('closeEvents')
 p.evaluate("names=['alpha'];navigator.mediaDevices.dispatchEvent(new Event('devicechange'))")
 ready(p,"$('cameraListStatus').textContent.includes('not listed')")
 ok('missing selected camera stays selected',p.input_value('#devices')=='private-beta')
 p.evaluate('cameraLost(stream)');ok('loss clears active controls',p.is_hidden('#trackPanel') and p.is_enabled('#cameraRate'))
 p.evaluate("flags.error='OverconstrainedError'");click('connect');ready(p,'!busy')
 ok('no silent substitution',p.evaluate("!stream&&calls.length===2&&calls[1].video.deviceId.exact==='private-beta'") and 'Refresh cameras' in p.inner_text('#msg'))
 choose('devices','private-alpha');p.evaluate('flags={noList:true,noCaps:true}');connect()
 ok('discovery failure leaves camera running',p.evaluate('stream.active') and 'unavailable' in p.inner_text('#cameraListStatus'))
 ok('capability failure leaves basic preview available',p.is_hidden('#applyCamera') and p.is_enabled('#snap'))
 choose('devices','');ok('device switch stops previous track',p.evaluate('!stream&&!panelTrack'))
 for key,text in [('NotReadableError','Close other'),('NotAllowedError','Allow camera')]:
  p.evaluate('e=>flags.error=e',key);click('connect');ready(p,'!busy')
  ok(key+' recovery guidance',text in p.inner_text('#cameraState'))
 ok('no page exceptions '+str(errors),not errors)
 b.close()
