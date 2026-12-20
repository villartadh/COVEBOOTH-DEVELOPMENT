"""Decode real browser downloads with Pillow, including dictionary resets."""
import os,json,tempfile,random
from pathlib import Path
from PIL import Image,ImageDraw
from browser_wait import ready
from playwright.sync_api import sync_playwright

def ok(name,passed):
 assert passed,name
 print('PASS',name,flush=True)
with tempfile.TemporaryDirectory() as folder,sync_playwright() as pw:
 d=Path(folder)
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page(viewport={'width':1366,'height':900})
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('dialog',lambda dlg:dlg.accept())
 p.set_default_timeout(6000)
 p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
 def click(k):p.click('#'+k)
 def select(k,v):p.select_option('#'+k,v)
 def grab(k,name):
  with p.expect_download() as dl:click(k)
  path=d/name;dl.value.save_as(path)
  return path
 def load(files):
  p.set_input_files('#files',files);p.wait_for_selector('#previewGif')
 def decode(path):
  with Image.open(path) as g:
   frames=[];delays=[]
   for i in range(g.n_frames):
    g.seek(i);frames.append(g.convert('RGB'));delays.append(g.info['duration'])
   return frames,delays,g.info.get('loop')
 p.click('#gifTools summary')
 ok('single pose guidance','multi-pose' in p.inner_text('#gifSummary'))
 select('layout','strips')
 p.fill('#eventName','Camotes Demo')
 prefs=dict(gifSize='square',gifOrder='bounce',gifDelay='300',burstDelay='80')
 for k,v in prefs.items():select(k,v)
 ok('calculated loop lengths',all(s in p.inner_text('#gifSummary') for s in ['4 photo frames','1.20 s','1.12 s']))
 click('prefs');ready(p,"$('msg').textContent.includes('Settings saved')")
 p.reload();ready(p,"$('eventName').value==='Camotes Demo'")
 ok('startup settings roundtrip',all(p.input_value('#'+k)==v for k,v in prefs.items()))
 click('manage');click('newEvent');ready(p,"$('eventStatus').textContent.startsWith('Saved')")
 data=json.loads(grab('exportEvent','event.json').read_text())
 ok('exported animation preferences',all(data['setup'][k]==v for k,v in prefs.items()))
 other=b.new_page()
 other.set_default_timeout(5000)
 other.goto(Path('Cove.html').resolve().as_uri());ready(other,'!!db')
 def transfer(obj):
  other.click('#manage')
  other.set_input_files('#setupFile',dict(name='demo.json',mimeType='application/json',buffer=json.dumps(obj).encode()))
  ready(other,"$('eventStatus').textContent.startsWith('Saved')")
  other.click('#openEvent')
  ready(other,"!$('events').open")
 transfer(data)
 ok('fresh profile imports all animation choices',all(other.input_value('#'+k)==v for k,v in prefs.items()))
 old={**data,'setup':{k:v for k,v in data['setup'].items() if k not in prefs}}
 old['setup']['eventName']='Legacy'
 transfer(old)
 ok('older setups reset animation defaults',all(other.input_value('#'+k)==v for k,v in dict(gifSize='regular',gifOrder='forward',gifDelay='600',burstDelay='120').items()))
 other.close()
 data['setup']['gifDelay']='-1';data['setup']['eventName']='Bad'
 p.set_input_files('#setupFile',dict(name='bad.json',mimeType='application/json',buffer=json.dumps(data).encode()))
 ready(p,"$('eventStatus').textContent.includes('Invalid animation')")
 ok('invalid delay rejected before new setup',p.locator('#eventList option').count()==1)
 click('closeEvents')
 files=[]
 for i,col in enumerate(['red','lime','blue']):
  im=Image.new('RGB',(960,720),'yellow');ImageDraw.Draw(im).rectangle((120,0,839,719),fill=col)
  fn=d/f'{i}.png';im.save(fn);files.append(fn)
 load(files)
 click('previewGif');ready(p,"$('loopImage').naturalWidth===720")
 ok('preview duration and dimensions','720 × 720' in p.inner_text('#loopInfo') and '1.20 s' in p.inner_text('#loopInfo'))
 click('toggleLoop');ok('animation can be hidden',p.is_hidden('#loopImage'))
 click('toggleLoop');ok('animation can be restored',p.is_visible('#loopImage'))
 gif=grab('saveLoop','preview.gif');click('closeLoop');ready(p,'!bounceURL')
 ok('preview URL released',p.get_attribute('#loopImage','src') is None)
 ok('direct download equals preview',gif.read_bytes()==grab('gif','direct.gif').read_bytes())
 frames,delay,repeat=decode(gif)
 ok('square infinite loop',repeat==0 and all(f.size==(720,720) for f in frames))
 ok('per-frame duration and direction',delay==[300]*4 and [f.getpixel((360,360)) for f in frames]==[(255,0,0),(0,255,0),(0,0,255),(0,255,0)])
 ok('square center crop removes outside bands',frames[0].getpixel((1,360))==(255,0,0))
 print('Square bytes',gif.stat().st_size)
 ok('compress repeated pixels',gif.stat().st_size<50000)
 p.click('#gifTools summary')
 p.locator('#gifTools').scroll_into_view_if_needed()
 p.screenshot(path='evidence/animation.png')
 select('gifSize','large');select('gifOrder','forward');select('gifDelay','1500')
 frames,delay,_=decode(grab('gif','large.gif'))
 ok('large forward-only format',len(frames)==3 and frames[0].size==(960,720) and delay==[1500]*3)
 ok('landscape retains lateral bands',frames[0].getpixel((5,360))==(255,255,0))
 click('clear');select('gifSize','regular')
 raw=random.Random(14).randbytes(480*360*3)
 noise=Image.frombytes('RGB',(480,360),raw);noise.save(files[0])
 load(files)
 frames,_,_=decode(grab('gif','complex.gif'))
 rgb=bytes(round((v>>shift)*255/(255>>shift)) for i,v in enumerate(raw) for shift in [6 if i%3==2 else 5])
 ok('all 172800 pixels survive dictionary width changes and resets',frames[0].tobytes()==rgb)
 click('clear');select('gifSize','square');click('connect');click('bounce')
 p.wait_for_selector('#loopDialog')
 frames,delay,_=decode(grab('saveLoop','camera.gif'))
 ok('independent burst timing',delay==[80]*14 and frames[0].size==(720,720))
 ok('burst reverse pixels',all(frames[i].tobytes()==frames[14-i].tobytes() for i in range(1,7)))
 click('closeLoop');ready(p,'!bounceURL')
 ok('no page errors',not errors)
 b.close()
