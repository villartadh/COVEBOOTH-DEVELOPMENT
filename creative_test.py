"""End-to-end mask, crop, transfer and silent video tests using synthetic sources."""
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
 def render():
  p.set_input_files('#files',d/'source.png');ready(p,'shots.length===1')
  grab('jpeg','result.jpg')
  return Image.open(d/'result.jpg').convert('RGB')
 def white(c):return min(c)>235
 def blue(c):return c[2]>225 and c[0]<25
 im=Image.new('RGB',(1200,800),'red');g=ImageDraw.Draw(im)
 g.rectangle((600,0,1199,799),fill='blue');im.save(d/'source.png')
 p.fill('#eventName','Island')
 click('design')
 ok('default photo controls',p.input_value('#shape')=='rect' and p.input_value('#zoom')=='100')
 p.select_option('#shape','oval');change('zoom',200);change('panX',100)
 change('panY',101)
 ok('invalid crop rejected',p.input_value('#panY')=='50')
 click('undo');ok('undo crop',p.input_value('#panX')=='50')
 click('redo');ok('redo crop',p.input_value('#panX')=='100')
 click('copySlot');p.select_option('#shape','diamond')
 ok('duplicate keeps independent crop',p.evaluate("draft.slots[0][5].shape==='oval'&&draft.slots[1][5].shape==='diamond'&&draft.slots[1][5].zoom===200"))
 click('removeSlot');click('rotate')
 ok('rotation retains crop',p.evaluate("draft.slots[0][5].panX===100&&draft.w===1800"))
 click('undo');p.screenshot(path='evidence/mask-editor.png');click('applyDesign')
 grab('export','layout.xml');xml=(d/'layout.xml').read_text()
 ok('extended XML',all(t in xml for t in ['CoveShape="oval"','CoveZoom="200"','CovePanX="100"']))
 click('prefs');p.get_by_text('Settings saved',exact=True).wait_for()
 click('manage');click('newEvent');p.get_by_text('Saved Island',exact=False).wait_for()
 grab('exportEvent','setup.json');click('closeEvents')
 out=render()
 ok('oval paper corners',white(out.getpixel((40,40))) and white(out.getpixel((1160,1760))))
 ok('right crop and full-width center',all(blue(out.getpixel((x,900))) for x in [60,600,1140]))
 first=(d/'result.jpg').read_bytes()
 grab('pdf','result.pdf')
 with fitz.open(d/'result.pdf') as pdf:
  pix=pdf[0].get_pixmap()
  ok('masked PDF output',white(pix.pixel(10,10)) and blue(pix.pixel(144,216)))
 click('print')
 grab('nativeJob','result.coveprint')
 raw=(d/'result.coveprint').read_bytes()
 def pixel(x,y):
  k=64+3*(1200*y+x);return raw[k:k+3][::-1]
 ok('masked Windows job pixels',white(pixel(40,40)) and blue(pixel(600,900)))
 click('closeDesk');click('clear');p.reload();ready(p,"!!db&&!busy&&$('layout').value==='custom'")
 render();ok('startup pixel equality',first==(d/'result.jpg').read_bytes())
 click('clear');p.close();p=fresh()
 click('manage');p.set_input_files('#setupFile',d/'setup.json')
 p.get_by_text('Saved Island',exact=False).wait_for();click('openEvent')
 render();ok('clean profile transfer',first==(d/'result.jpg').read_bytes())
 click('clear')
 for shape in ['diamond','round','rect']:
  click('design');p.select_option('#shape',shape);click('applyDesign');out=render()
  ok('corner and center '+shape,blue(out.getpixel((600,900))) and (blue if shape=='rect' else white)(out.getpixel((10,10))))
  click('clear')
 for old,new in [('oval','unknown'),('200" CovePanX','500" CovePanX')]:
  bad=xml.replace(old,new)
  ok('invalid XML '+new,p.evaluate("s=>{try{parseLayout(s);return false}catch{return true}}",bad))
 p.close()
 p=fresh()
 p.click('#videoTools summary');p.select_option('#movieFrame','square');p.select_option('#movieLength','3')
 p.select_option('#look','grayscale(1)');p.fill('#caption','COVE STUDIO')
 click('prefs');p.get_by_text('Settings saved',exact=True).wait_for()
 p.reload();ready(p,"!!db&&$('movieFrame').value==='square'")
 ok('video preferences persist',p.input_value('#movieLength')=='3')
 p.evaluate("""()=>{
 const c=document.createElement('canvas');c.width=960;c.height=540
 const ctx=c.getContext('2d')
 function paint(){
  ctx.fillStyle='#ff0000';ctx.fillRect(0,0,960,540)
  ctx.fillStyle='blue';ctx.fillRect(0,0,130,540);ctx.fillRect(830,0,130,540)
  ctx.fillStyle='white';ctx.fillRect((performance.now()/10)%900,5,10,20)
 }
 paint();window.testTimer=setInterval(paint,40)
 navigator.mediaDevices.getUserMedia=async()=>c.captureStream(24)
 }""")
 click('connect');ready(p,"!!stream&&!busy&&$('live').readyState>=2")
 for mode,w,h in [('square',720,720),('tall',720,1280),('wide',1280,720),('raw',960,540)]:
  p.evaluate("m=>{$('movieFrame').value=m}",mode)
  if mode=='raw':p.evaluate("$('movieLength').value='15'")
  start=time.monotonic();click('record')
  ready(p,'!!recording')
  ok('settings locked and silent '+mode,p.is_disabled('#movieFrame') and p.evaluate('recording.stream.getAudioTracks().length===0'))
  if mode=='square':p.screenshot(path='evidence/video.png')
  if mode in ['tall','wide']:
   p.wait_for_timeout(1150);click('record')
  ready(p,"!recording&&!!clipURL&&$('clip').readyState>=2",22)
  elapsed=time.monotonic()-start
  if mode in ['square','raw']:
   target=3 if mode=='square' else 15
   ok('automatic stop '+mode,target-.3<=elapsed<target+4)
  p.evaluate("""async()=>{const v=$('clip');v.muted=true;await v.play()}""")
  ready(p,"$('clip').currentTime>=0.25")
  data=p.evaluate("""()=>{$('clip').pause()
   const v=$('clip'),c=document.createElement('canvas')
   c.width=v.videoWidth;c.height=v.videoHeight
   const g=c.getContext('2d');g.drawImage(v,0,0)
   const color=[...g.getImageData(15,c.height/2,1,1).data]
   const strip=g.getImageData(0,c.height-80,c.width,80).data
   return [c.width,c.height,color,strip.some((x,i)=>i%4===0&&x>215&&strip[i+1]>215&&strip[i+2]>215)]
  }""")
  print(mode,data,flush=True)
  ok('decoded dimensions '+mode,data[:2]==[w,h])
  if mode!='raw':
   r,g,bl,_=data[2]
   ok('encoded grayscale and footer '+mode,max(r,g,bl)-min(r,g,bl)<10 and 12<r<90 and data[3])
   ok('canvas released '+mode,p.evaluate("$('movie').hidden&&$('movie').width===1&&stream.active"))
  else:ok('original camera bypasses effects',data[2][2]>210 and not data[3])
  grab('downloadVideo',mode+'.webm')
  ok('WebM bytes '+mode,(d/(mode+'.webm')).read_bytes().startswith(bytes.fromhex('1a45dfa3')))
  click('discardVideo')
 click('connect');p.evaluate('clearInterval(testTimer)')
 ok('camera released and no browser errors',not errors and p.evaluate('!stream&&!clipURL&&!recording'))
 b.close()
