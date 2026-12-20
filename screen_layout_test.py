"""Exercise welcome layout placement, reuse, and actual pointer targets."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready
import json,os,tempfile
def ok(label,result):
 assert result,label
 print('PASS',label,flush=True)
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 errors=[]
 def fresh():
  p=b.new_page(has_touch=True,viewport={'width':1366,'height':900})
  p.set_default_timeout(7000)
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
  return p
 p=fresh()
 def click(k):p.click('#'+k)
 def choose(k,v):p.select_option('#'+k,v)
 def coords():return p.evaluate('positions')
 def drag(which,dx,dy):
  box=p.locator('#brandPreview '+which).bounding_box()
  x,y=box['x']+box['width']/2,box['y']+box['height']/2
  p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+dx,y+dy,steps=9);p.mouse.up()
 def safe(el):
  return p.evaluate("""id=>{
   const box=$(id).getBoundingClientRect(),[a,b]=placementOf($(id)).map(n=>n.getBoundingClientRect())
   return [a,b].every(r=>r.left>=box.left&&r.right<=box.right&&r.top>=box.top&&r.bottom<=box.bottom)&&
   (a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top)
  }""",el)
 p.fill('#eventName','Camotes Nights')
 click('editBrand')
 ok('hidden until welcome enabled',p.is_hidden('#layoutTools'))
 choose('brandIdle','cover')
 ok('original automatic layout',coords() is None)
 drag('b',22,0)
 ok('drag from automatic creates placement',coords() is not None and safe('brandPreview'))
 click('undoPlacement')
 ok('undo restores automatic layout',coords() is None)
 p.fill('#brandName','Camotes Studio')
 p.fill('#screenKicker','ISLAND SOCIAL')
 choose('screenAction','start');choose('screenStyle','lagoon')
 for mode in ['center','corner','split']:
  choose('arrangement',mode)
  ok(mode+' inside preview',safe('brandPreview'))
 old=coords()
 drag('b',55,30)
 ok('title moves independently',coords()[0]>old[0] and coords()[1]>old[1] and coords()[2:]==old[2:])
 title=coords()
 drag('span',-65,-20)
 ok('button moves independently',coords()[:2]==title[:2] and coords()[2]<title[2] and coords()[3]<title[3])
 click('undoPlacement');ok('one undo per complete drag',coords()==title)
 p.locator('#moveX').focus();p.keyboard.press('ArrowLeft')
 ok('keyboard fine adjustment',coords()[2]==99)
 click('resetPlacement');ok('reset to automatic',coords() is None)
 click('undoPlacement');ok('undo reset restores position',coords()[2]==99)
 p.evaluate('()=>changePosition([50,50,50,50])')
 ok('overlap corrected',safe('brandPreview'))
 choose('arrangement','split')
 drag('span',-30,-14)
 final=coords()
 p.screenshot(path='evidence/screen-layout.png')
 with p.expect_download() as dl:click('saveScreen')
 path=Path('Camotes-Lagoon-Screen.json')
 dl.value.save_as(path)
 data=json.loads(path.read_text())
 ok('portable template stores coordinates',data['design']['positions']==final)
 ok('template excludes identity and capture options',not any(v in path.read_text() for v in ['Camotes Studio','Camotes Nights','Action','Timeout','logo','survey']))
 click('cancelBrand');ok('cancel keeps previous setup',p.input_value('#branding')=='{}')
 p.close();p=fresh()
 p.fill('#eventName','Camotes Lagoon');click('editBrand');choose('brandIdle','cover')
 p.fill('#brandName','Island Portraits');choose('screenTimeout','60')
 p.set_input_files('#screenFile',path);ready(p,"$('layoutStatus').textContent.includes('loaded')")
 ok('import restores exact coordinates',coords()==final)
 ok('import leaves timing and action intact',p.input_value('#screenAction')=='preview' and p.input_value('#screenTimeout')=='60')
 ok('import leaves event and host intact',p.input_value('#eventName')=='Camotes Lagoon' and p.input_value('#brandName')=='Island Portraits')
 for bad in [[1,2,3],[-1,0,0,0],[1,101,3,4],[1,2,'3',4],[1,2,3.5,4]]:
  data['design']['positions']=bad
  p.evaluate("$('layoutStatus').textContent=''")
  p.set_input_files('#screenFile',dict(name='bad.json',mimeType='application/json',buffer=json.dumps(data).encode()))
  ready(p,"$('layoutStatus').textContent.includes('Invalid')")
  ok('invalid coordinates refused '+str(bad),coords()==final)
 click('applyBrand');click('prefs');ready(p,"$('msg').textContent==='Settings saved'")
 p.reload();ready(p,"$('eventName').value==='Camotes Lagoon'")
 ok('startup retains coordinates',json.loads(p.input_value('#branding'))['positions']==final)
 click('connect');click('guest');p.fill('#code','2000');p.click('#pinForm .primary');p.locator('#pinForm .primary:disabled').wait_for(state='detached')
 p.wait_for_selector('#welcomeCover')
 for width in [320,375,768,1366]:
  p.set_viewport_size(dict(width=width,height=768))
  p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
  ok('responsive layout '+str(width),safe('welcomeCover'))
 p.screenshot(path='evidence/guest-layout.png')
 p.locator('#welcomeCover b').tap()
 ok('touching the title leaves the booth idle',p.is_visible('#welcomeCover') and not p.evaluate('busy'))
 p.locator('#welcomeCover').click(position={'x':75,'y':300})
 ok('background press ignored',p.is_visible('#welcomeCover') and p.evaluate('!busy&&!shots.length'))
 p.locator('#welcomeCover span').tap()
 ok('visible button opens preview',p.is_visible('#live') and p.evaluate('!busy&&!shots.length'))
 ok('no page errors',not errors)
 b.close()
