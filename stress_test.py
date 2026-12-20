"""Synthetic gallery and aborted transaction probes on disposable Chromium profiles."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready
from time import perf_counter
import os,json,base64,tempfile
def ok(name,cond):
 assert cond,name
 print('PASS',name,flush=True)
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 ctx=b.new_context()
 p=ctx.new_page();p.set_default_timeout(20000)
 url=Path('Cove.html').resolve().as_uri()
 p.goto(url);ready(p,'!!db')
 template=json.loads(Path('Sample.json').read_text())['prints'][0]
 photo=Path(td)/'sample.jpg';photo.write_bytes(base64.b64decode(template['image'].split(',')[1]))
 p.fill('#eventName','Interruption');p.set_input_files('#files',photo)
 ready(p,'shots.length===1')
 p.evaluate("""()=>{window.originalAdd=IDBObjectStore.prototype.add
 IDBObjectStore.prototype.add=function(row){
 const req=window.originalAdd.call(this,row)
 if(this.name==='prints')this.transaction.abort()
 return req
 }}""")
 p.click('#save');ready(p,"document.querySelector('#msg').classList.contains('bad')")
 count="tx('prints','readonly',s=>s.count())"
 ok('forced abort leaves no row',p.evaluate(count)==0)
 ok('failed save retains draft and permits retry',p.evaluate('dirty&&shots.length===1') and p.is_enabled('#save'))
 p.evaluate('()=>{IDBObjectStore.prototype.add=window.originalAdd}')
 p.click('#save');ready(p,'!busy&&!dirty')
 ok('retry commits once',p.evaluate(count)==1)
 # Use separate browser tabs sharing a temporary browser profile.
 other=ctx.new_page();other.goto(url);ready(other,'!!db')
 ok('second tab reads committed row',other.evaluate(count)==1)
 t=perf_counter()
 p.evaluate("""async row=>{for(let batch=0;batch<10;batch++){
 await tx('prints','readwrite',s=>{for(let i=0;i<100;i++){
 const id=crypto.randomUUID()
 s.add({...row,id,prefs:{...row.prefs,eventName:'Run '+batch+' / '+i}})
 }})
 }}""",template)
 print('Synthetic insert ms',round((perf_counter()-t)*1000),'JPEG data URL bytes per fixture',len(template['image']))
 t=perf_counter()
 p.click('#library');ready(p,"records.length===1001&&document.querySelectorAll('#cards article').length===8",20)
 print('Gallery open to first 8 cards ms',round((perf_counter()-t)*1000))
 ok('1001 records without full images in summary',p.evaluate('records.every(r=>!r.image)'))
 ok('126 pages',p.inner_text('#page')=='Page 1 of 126')
 p.fill('#search','Run 9 / 97');ready(p,"document.querySelectorAll('#cards article').length===1")
 ok('unique filtered result',p.inner_text('article h2')=='Run 9 / 97')
 ok('other tab reads all writes',other.evaluate(count)==1001)
 b.close()
