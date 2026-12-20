"""Synthetic 4x6 stock, calibration PDF, Windows packet and dispatch recovery."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready
import os,tempfile,fitz
def ok(label,value):
 assert value,label
 print('PASS',label,flush=True)
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 d=Path(tmp);b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 p=b.new_page(viewport=dict(width=1366,height=960))
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_default_timeout(6500);p.on('dialog',lambda d:d.accept())
 p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
 def click(k):p.click('#'+k)
 def fill(k,v):p.fill('#'+k,str(v))
 def grab(k,file):
  with p.expect_download() as dl:click(k)
  dl.value.save_as(file)
 def ledger():return p.evaluate("getLedger('Studio').then(row=>row.jobs)")
 def paper(x,y):
  return p.evaluate("([x,y])=>[...$('paper').getContext('2d').getImageData(x,y,1,1).data].slice(0,3)",[x,y])
 def pdf(path):
  with fitz.open(path) as doc:
   ok('4x6 PDF '+path.name,len(doc)==1 and tuple(doc[0].rect)==(0,0,288,432))
   pix=doc[0].get_pixmap(dpi=300)
   ok('300 dpi raster '+path.name,(pix.width,pix.height)==(1200,1800))
   return pix
 fill('eventName','Studio');click('deskButton');click('openCal');p.wait_for_selector('#calibrate')
 ok('test sheet available before capture',p.is_hidden('#useProfile') and p.is_visible('#calPDF'))
 grab('calPDF',d/'neutral.pdf')
 chart=pdf(d/'neutral.pdf')
 ok('color references present',chart.pixel(180,520)[0]>195 and chart.pixel(520,550)[2]>160)
 def ruler(pix,y):
  points=[x for x in range(200,1000) if max(pix.pixel(x,y-10))<100]
  def middle(edge):
   run=[x for x in points if abs(x-edge)<5]
   return (max(run)+min(run))/2
  length=(middle(max(points))-middle(min(points)))*25.4/300
  print('tick center distance',round(length,3),'mm',flush=True)
  return length
 ok('reference line within 0.2 mm',abs(ruler(chart,1379)-50)<.2)
 ok('calibration avoids print ledger',ledger()==[])
 fill('profileName','L121 • Glossy');fill('shiftX',2);click('storeProfile')
 ok('clipped shift refused','Increase inset' in p.inner_text('#calStatus'))
 fill('inset',4);fill('shiftY',-3);fill('gainR',121);click('storeProfile')
 ok('invalid color refused',p.locator('#profileList option').count()==1)
 fill('gainR',110);fill('gainG',90);fill('gainB',80)
 click('storeProfile');ready(p,"$('calStatus').textContent.includes('Saved')")
 ok('saved local profile',p.locator('#profileList option').count()==2)
 ok('desktop chart is legible',p.locator('#calSheet').bounding_box()['width']>=300)
 p.screenshot(path='evidence/print-profile.png')
 grab('calPDF',d/'adjusted.pdf');chart=pdf(d/'adjusted.pdf')
 y=round(1380-480*4*300/25.4/600-3*300/25.4)
 ok('inset does not shrink ruler',abs(ruler(chart,y)-50)<.2)
 p.set_viewport_size(dict(width=375,height=740))
 ok('profile fits narrow screen',p.evaluate("$('calibrate').scrollWidth<=$('calibrate').clientWidth"))
 p.set_viewport_size(dict(width=1366,height=960))
 click('resetProfile');ok('reset to neutral',p.input_value('#gainR')=='100' and p.input_value('#shiftX')=='0')
 click('cancelCal');click('closeDesk');p.reload();ready(p,'!!db')
 p.evaluate("""async()=>{
  const c=document.createElement('canvas');c.width=1200;c.height=1800
  const g=c.getContext('2d');g.fillStyle='rgb(100,150,200)';g.fillRect(0,0,1200,1800)
  window.source=c.toDataURL('image/jpeg',.99)
  window.printCalls=0;window.print=()=>{printCalls++}
  window.openTest=()=>openDesk({name:'Studio',session:'unit',data:source})
  await openTest()
 }""")
 click('openCal');p.wait_for_selector('#calibrate');p.select_option('#profileList',label='L121 • Glossy')
 ok('reload retains profile',p.input_value('#gainG')=='90' and p.input_value('#shiftY')=='-3')
 click('useProfile');ready(p,"!$('calibrate').open")
 ok('proof uses profile',p.evaluate("$('activeProfile').textContent.includes('L121')&&$('proof').src!==source&&deskTarget.data===source"))
 fill('copies',2);click('submitPrint');ready(p,'printCalls===1&&!printing')
 center=paper(600,900)
 ok('RGB correction',all(abs(a-b)<=3 for a,b in zip(center,[110,135,160])))
 ok('white paper margins untouched',paper(30,450)==[255]*3 and paper(620,15)==[255]*3)
 ok('shifted left and top edges',paper(68,450)==[255]*3 and paper(74,450)==center and paper(620,32)==[255]*3 and paper(620,39)==center)
 ok('matched browser copies',p.evaluate("$('stock').children.length===2&&$('stock').lastChild.toDataURL()===$('paper').toDataURL()"))
 grab('nativeJob',d/'job.coveprint');data=(d/'job.coveprint').read_bytes()
 def native(x,y):
  i=64+(1200*y+x)*3
  return list(data[i:i+3][::-1])
 ok('packet and browser pixels agree',all(native(x,y)==paper(x,y) for x,y in [(600,900),(30,450),(68,450),(74,450),(620,32),(620,39)]))
 ok('both reservations present',len(ledger())==2 and all(j['requested']==2 for j in ledger()))
 click('closeDesk');ready(p,'!deskTarget');p.evaluate('openTest()')
 ok('new request opens neutral',p.evaluate("stockProfile===null&&$('proof').src===source"))
 p.evaluate("()=>{window.print=()=>{throw Error('Interrupted')}}")
 click('submitPrint');ready(p,"!printing&&$('deskNote').textContent.includes('uncertain')")
 ok('failed dispatch holds pending reservation',len(ledger())==3 and ledger()[-1]['actual'] is None)
 ok('failed dispatch releases pixel buffer',p.evaluate("$('paper').width===1"))
 p.get_by_text('None printed',exact=True).first.click();ready(p,"$('deskNote').textContent.includes('Recorded 0')")
 ok('operator reconciliation',ledger()[-1]['actual']==0)
 p.evaluate("deskTarget.data='data:image/jpeg;base64,YQ=='");click('submitPrint');ready(p,'!printing')
 ok('bad input creates no reservation',len(ledger())==3)
 click('openCal');p.wait_for_selector('#calibrate');p.select_option('#profileList',label='L121 • Glossy');click('removeProfile');ready(p,"$('calStatus').textContent.includes('deleted')")
 ok('profile deleted',p.locator('#profileList option').count()==1)
 ok('no browser errors '+str(errors),not errors)
 Path('Cove-Calibration-4x6.pdf').write_bytes((d/'neutral.pdf').read_bytes())
 b.close()
