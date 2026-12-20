"""Offline guest export, QR handoff and multi-tab consent checks."""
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
 ctx=b.new_context(viewport={'width':1366,'height':900})
 errors=[];requests=[]
 ctx.on('request',lambda req:requests.append(req.url) if req.url.startswith('http') else None)
 def new():
  t=ctx.new_page();t.on('pageerror',lambda e:errors.append(str(e)))
  t.on('dialog',lambda dia:dia.accept());t.set_default_timeout(6500)
  t.goto(Path('Cove.html').resolve().as_uri());ready(t,'!!db')
  return t
 p=new()
 def click(k):p.click('#'+k)
 def grab(k,name):
  with p.expect_download() as r:click(k)
  r.value.save_as(d/name)
 def gallery(t):
  t.click('#library');t.locator('#cards article').first.wait_for()
 def openprint(t):
  t.locator('#cards article').first.get_by_text('Deliver',exact=True).click()
  ready(t,"!!deliveryPrint&&!deliveryBusy")
 def rows():return p.evaluate("tx('options','readonly',s=>s.getAll(IDBKeyRange.bound('delivery/','delivery/\\uffff')))")
 def settled():ready(p,'!deliveryBusy')
 def queue():
  p.check('#deliveryConsent');click('enqueue');settled()
 def state(expected):return len(rows())==1 and rows()[0]['state']==expected
 def close():
  click('closeQueue');ready(p,'!deliveryPrint')
 p.fill('#eventName','Private fixture <Test>')
 Image.new('RGB',(800,800),'teal').save(d/'image.png')
 p.set_input_files('#files',d/'image.png');ready(p,'shots.length===1')
 grab('jpeg','source.jpg');click('save');ready(p,'!busy&&!dirty')
 gallery(p);openprint(p)
 ok('consent starts unchecked',p.is_disabled('#enqueue') and not p.is_checked('#deliveryConsent') and not rows())
 ok('no tools before permission',p.is_hidden('#deliveryTools'))
 queue()
 ok('one queued record',state('queued') and p.is_disabled('#confirmDelivery'))
 ok('metadata excludes image and contact fields',set(rows()[0])=={'id','date','name','consent','changed','revision','history','state'} and 'data:image' not in str(rows()))
 first=rows()[0]
 close();ok('cleared preview and checkbox',p.evaluate("!$('deliveryPreview').hasAttribute('src')&&!$('deliveryConsent').checked"))
 p.reload();ready(p,'!!db');gallery(p);click('outbox');p.locator('#deliveryList button').click();settled()
 ok('survives restart without duplicate',state('queued') and rows()[0]==first)
 p.set_viewport_size(dict(width=375,height=740))
 ok('queue fits phone',p.evaluate("$('delivery').scrollWidth<=$('delivery').clientWidth"))
 p.set_viewport_size(dict(width=1366,height=900))
 click('deliverQR');p.fill('#shareLink','http://example.org/');click('makeQR')
 ok('invalid QR leaves record queued',state('queued') and p.is_hidden('#qrView'))
 click('closeSharing');ready(p,"!$('sharing').open")
 ok('cancel does not record delivery',state('queued') and p.is_disabled('#confirmDelivery'))
 grab('guestPage','photo.html');settled()
 ok('page request awaits receipt',state('prepared'))
 html=(d/'photo.html').read_text()
 ok('no event metadata or scripts in guest page','Private fixture' not in html and first['id'] not in html and '<script' not in html and 'Content-Security-Policy' in html)
 guest=ctx.new_page();guest.set_viewport_size(dict(width=375,height=740))
 guest.goto((d/'photo.html').as_uri());ready(guest,"document.images[0].naturalWidth===1200")
 ok('single guest photo fits phone',guest.evaluate('document.images.length===1&&document.documentElement.scrollWidth<=innerWidth'))
 guest.screenshot(path='evidence/guest-download.png')
 with guest.expect_download() as dl:guest.get_by_text('Download photo').click()
 ok('guest download byte exact',dl.value.path().read_bytes()==(d/'source.jpg').read_bytes())
 guest.close()
 click('deliveryFailed');settled()
 ok('failed record blocks handoff',state('failed') and p.is_disabled('#guestPage') and p.is_disabled('#confirmDelivery'))
 click('retryDelivery');settled()
 ok('retry preserves consent and identity',state('queued') and first['consent']==rows()[0]['consent'] and first['id']==rows()[0]['id'])
 grab('deliverJpg','queue.jpg');settled()
 ok('queued JPEG identical',(d/'source.jpg').read_bytes()==(d/'queue.jpg').read_bytes())
 click('deliverQR');p.wait_for_selector('#sharing')
 ok('hosted link tool has no attached photos',p.is_hidden('#sharePhoto') and not p.input_value('#shareLink'))
 uri='https://example.org/guest/one?key=test'
 p.fill('#shareLink',uri);click('makeQR');grab('saveQR','qr.png')
 im=Image.open(d/'qr.png').convert('RGBA')
 script="const qr=require('jsqr');process.stdout.write(qr(require('fs').readFileSync(0),"+str(im.width)+","+str(im.height)+").data)"
 ok('QR decodes to exact supplied URL',subprocess.check_output(['node','-e',script],input=im.tobytes()).decode()==uri)
 click('closeSharing');ready(p,"!$('shareLink').value")
 ok('QR never confirms receipt or saves address',state('prepared') and 'example.org' not in str(rows()))
 p.click('#deliveryTools summary');p.screenshot(path='evidence/delivery-queue.png')
 click('confirmDelivery');settled()
 ok('manual confirmation closes handoff',state('received') and p.is_hidden('#handoffTools') and not p.locator('#deliveryList button').count())
 p.select_option('#deliveryFilter','received');settled();p.locator('#deliveryList button').click();settled()
 ok('history records manual steps',len(rows()[0]['history'])==7)
 click('removeDelivery');settled()
 ok('consent removal keeps gallery original',not rows() and p.evaluate("tx('prints','readonly',s=>s.count())") == 1)
 close();openprint(p);queue()
 other=new();gallery(other);openprint(other)
 click('deliverQR');p.fill('#shareLink',uri)
 other.click('#removeDelivery');ready(other,'!deliveryBusy')
 click('makeQR');ready(p,"!deliveryBusy&&$('shareNote').textContent.includes('another tab')")
 ok('withdrawal while QR dialog open blocks code',p.is_hidden('#qrView'))
 click('closeSharing');ready(p,"!$('sharing').open")
 click('guestPage');settled()
 ok('stale tab cannot export after withdrawal',not rows() and 'another tab' in p.inner_text('#deliveryNote'))
 close();openprint(p);queue()
 p.evaluate("()=>{window.oldDownload=download;download=()=>{throw Error('Simulated failure')}}")
 click('deliverJpg');settled()
 ok('export exception marks failed',state('failed'))
 p.evaluate('()=>{download=oldDownload}')
 close();p.locator('#cards article').first.get_by_text('Delete',exact=True).click();ready(p,"!$('cards').childElementCount")
 ok('deleting print clears delivery metadata',not rows())
 ok('no HTTP requests',not requests)
 ok('no page exceptions '+str(errors),not errors)
 b.close()
