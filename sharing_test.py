from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready
from PIL import Image
import tempfile,os,subprocess,json
def ok(name,test):
 assert test,name
 print('PASS',name,flush=True)
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 d=Path(tmp);b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 p=b.new_page();requests=[];errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda req:requests.append(req.url) if req.url.startswith('http') else None)
 p.set_default_timeout(4500);p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
 def click(id):p.click('#'+id)
 def grab(id,name):
  with p.expect_download() as r:click(id)
  r.value.save_as(d/name)
 click('openQR')
 ok('standalone QR omits photo tools',p.is_hidden('#sharePhoto'))
 for i,value in enumerate(['http://example.org','https://test:sample@example.org','https://example.org/'+'a'*605,'file:///example']):
  p.fill('#shareLink',value);click('makeQR')
  ok('reject invalid link '+str(i+1),p.is_hidden('#qrView') and 'HTTPS' in p.inner_text('#shareNote'))
 uri='https://example.org/album/Camotes%20Island?event=5&photo=16'
 p.fill('#shareLink',uri);click('makeQR');grab('saveQR','qr.png')
 im=Image.open(d/'qr.png').convert('RGBA')
 script="const qr=require('jsqr');const d=require('fs').readFileSync(0);process.stdout.write(qr(new Uint8ClampedArray(d),"+str(im.width)+","+str(im.height)+").data)"
 decoded=subprocess.check_output(['node','-e',script],input=im.tobytes()).decode()
 ok('independent QR decode matches URL',decoded==uri)
 p.fill('#shareLink','https://example.org/next');ok('editing hides stale code',p.is_hidden('#qrView'))
 click('closeSharing');ready(p,"!document.querySelector('#shareLink').value")
 p.evaluate("()=>{Object.defineProperty(navigator,'share',{configurable:true,value:undefined})}")
 Image.new('RGB',(800,800),'navy').save(d/'test.jpg')
 p.set_input_files('#files',d/'test.jpg');ready(p,'shots.length===1')
 click('shareDraft');ok('unsupported sharing offers download',p.is_hidden('#sendPhoto') and p.is_visible('#noShare'))
 grab('saveSharePhoto','shared.jpg')
 ok('share file is rendered JPG',Image.open(d/'shared.jpg').size==(1200,1800))
 click('closeSharing');ready(p,'!shareFile')
 p.evaluate("""()=>{Object.defineProperty(navigator,'canShare',{configurable:true,value:o=>o.files.length===1})
 Object.defineProperty(navigator,'share',{configurable:true,value:async o=>{window.passedFile=o.files[0].type;throw new DOMException('Cancelled','AbortError')}})}""")
 click('shareDraft');ok('no automatic share',p.evaluate('!window.passedFile'))
 click('sendPhoto');p.get_by_text('Sharing cancelled.').wait_for()
 ok('cancelled simulated file share',p.evaluate("passedFile==='image/jpeg'"))
 ok('no HTTP requests',not requests)
 ok('no JS errors',not errors)
 b.close()
