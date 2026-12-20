"""Custom polygon validation, editing, recovery and output geometry."""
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
 xml='<Template Width="1200" Height="1800" BackgroundColor="#FFFFFFFF"><Elements>'+''.join(f'<Photo PhotoNumber="{i}" Left="{x}" Top="{y}" Width="{w}" Height="700"/>' for i,x,y,w in [(1,50,50,500),(1,650,50,500),(2,50,850,1100)])+'</Elements></Template>'
 p.set_input_files('#template',dict(name='twins.xml',mimeType='text/xml',buffer=xml.encode()))
 ready(p,"$('layout').value==='custom'")
 p.fill('#eventName','Camotes Cutouts');click('design')
 before=p.evaluate('snapshot()')
 click('editMask');click('splitEdge');click('cancelMask')
 ok('cancel leaves original draft',p.evaluate('snapshot()')==before)
 click('editMask');click('splitEdge')
 ok('point inserted after selection',p.evaluate('vertices.length===7&&vertex===1'))
 click('dropVertex');click('originalMask')
 for i in range(6):
  p.select_option('#maskIndex',str(i*2));click('splitEdge')
 ok('12 point maximum accepted',p.is_disabled('#splitEdge') and p.is_enabled('#applyMask'))
 click('originalMask')
 for i in range(3):click('dropVertex')
 ok('three point minimum accepted',p.is_disabled('#dropVertex') and p.is_enabled('#applyMask'))
 ok('concave outline accepted',p.evaluate("polygonPoints('poly:0,0 100,0 50,50 100,100 0,100').length===5"))
 click('originalMask')
 change('maskX',101);ok('reject position beyond frame',p.input_value('#maskX')=='15')
 change('maskX',85);ok('coincident vertices blocked',p.is_disabled('#applyMask'))
 click('originalMask')
 r=p.locator('#maskBoard').bounding_box()
 def at(x,y):return [r['x']+24+(r['width']-48)*x/100,r['y']+24+(r['height']-48)*y/100]
 p.mouse.move(*at(15,0));p.mouse.down();p.mouse.move(*at(30,5),steps=5);p.mouse.up()
 ok('drag uses frame coordinates',p.evaluate('vertices[0].join()==="30,5"'))
 p.select_option('#maskIndex','1');change('maskX',70);change('maskY',5)
 ok('numeric position',p.evaluate('vertices[1].join()==="70,5"'))
 p.screenshot(path='evidence/polygon.png')
 p.set_viewport_size(dict(width=375,height=740))
 ok('no horizontal overflow on phone',p.evaluate("$('maskEditor').scrollWidth<=$('maskEditor').clientWidth"))
 p.set_viewport_size(dict(width=1440,height=980))
 click('applyMask')
 shape=p.evaluate('draft.slots[0][5].shape')
 ok('polygon created',shape.startswith('poly:30,5 70,5') and p.input_value('#shape')=='polygon')
 ok('designer uses polygon',p.evaluate("$('board').firstElementChild.style.getPropertyValue('--shape').includes('30% 5%')"))
 click('undo');ok('undo mask in one step',p.evaluate('snapshot()')==before)
 click('redo');change('zoom',200);change('panX',100);change('panY',25)
 click('resetCrop');ok('reset centers crop without changing shape',p.input_value('#zoom')=='100' and p.input_value('#panX')=='50' and p.input_value('#shape')=='polygon')
 click('undo')
 prior=p.evaluate('snapshot()')
 click('matchPose')
 ok('copy to repeated pose only',p.evaluate('draft.slots[0][5]!==draft.slots[1][5]&&JSON.stringify(draft.slots[0][5])===JSON.stringify(draft.slots[1][5])&&!draft.slots[2][5]'))
 click('undo');ok('undo synchronized change',p.evaluate('snapshot()')==prior)
 click('redo');p.select_option('#slotList','2')
 ok('unique pose cannot copy',p.is_disabled('#matchPose'))
 p.select_option('#slotList','1');click('editMask');click('originalMask')
 ok('start over restores applied points',p.evaluate('maskString()')==shape)
 p.keyboard.press('Escape');click('applyDesign')
 grab('export','cutouts.xml')
 source=(d/'cutouts.xml').read_text()
 ok('XML retains both masks',source.count(shape)==2)
 for label,bad in [('crossing','0,0 100,100 0,100 80,0'),('negative','0,0 -5,0 50,50'),('oversize','0,0 101,0 50,50'),('tiny','0,0 2,0 0,2'),('too few','0,0 100,100'),('too many',' '.join(f'{x},0' for x in range(13))),('duplicate','0,0 100,0 0,100 0,0')]:
  ok('refuse '+label+' in template',p.evaluate("s=>{try{parseLayout(s);return false}catch{return true}}",source.replace(shape,'poly:'+bad)))
 click('prefs');ready(p,"$('msg').textContent==='Settings saved'")
 p.reload();ready(p,"$('eventName').value==='Camotes Cutouts'")
 click('design');ok('startup restores crop and mask',p.input_value('#shape')=='polygon' and p.input_value('#zoom')=='200')
 p.select_option('#shape','oval');click('cancelDesign')
 click('manage');click('newEvent');ready(p,"$('eventStatus').textContent.startsWith('Saved')")
 grab('exportEvent','Camotes-Cutouts.json')
 ok('cancel design preserves source',json.loads((d/'Camotes-Cutouts.json').read_text())['setup']['custom']==source)
 p.close();p=fresh();click('manage');p.set_input_files('#setupFile',d/'Camotes-Cutouts.json')
 ready(p,"$('eventStatus').textContent.startsWith('Saved')");click('openEvent');ready(p,"!$('events').open")
 ok('clean profile restores geometry',p.evaluate("layout()[2][1][5].shape")==shape)
 a=Image.new('RGB',(1200,800),'red');ImageDraw.Draw(a).rectangle((600,0,1199,799),fill='blue');a.save(d/'one.png')
 Image.new('RGB',(800,800),'green').save(d/'two.png')
 p.set_input_files('#files',[d/'one.png',d/'two.png']);ready(p,'shots.length===2')
 click('adjustPhotos');ready(p,"$('tuneAfter').width===400")
 samples=[(80,80,0),(300,400,1),(680,80,0),(900,400,1),(110,900,2),(300,130,1),(500,130,0)]
 def colors(read):
  for x,y,k in samples:
   rgb=read(x,y)
   if max(abs(i-j) for i,j in zip(rgb,[(255,255,255),(0,0,255),(0,128,0)][k]))>12:return False
  return True
 def pixels(key,factor):
  return colors(lambda x,y:p.evaluate("([k,x,y])=>Array.from($(k).getContext('2d').getImageData(x,y,1,1).data)",[key,x//factor,y//factor]))
 ok('reduced preview samples',pixels('tuneAfter',3));click('cancelTone')
 ok('full print canvas samples',pixels('sheet',1))
 grab('jpeg','print.jpg');grab('pdf','print.pdf')
 with Image.open(d/'print.jpg') as image:
  ok('JPEG size and repeated crop samples',image.size==(1200,1800) and colors(lambda x,y:image.getpixel((x,y))))
 with fitz.open(d/'print.pdf') as pdf:
  pix=pdf[0].get_pixmap()
  ok('PDF physical size and repeated crop samples',(pix.width,pix.height)==(288,432) and colors(lambda x,y:pix.pixel(round(x*.24),round(y*.24))))
 ok('no page exceptions '+str(errors),not errors)
 Path('Camotes-Cutouts.json').write_bytes((d/'Camotes-Cutouts.json').read_bytes())
 b.close()
