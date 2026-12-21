"""Compare same-path gallery visits on the same data."""
from pathlib import Path
from ci_fixture import fixture
import os,tempfile,json,statistics
from playwright.sync_api import sync_playwright
from browser_wait import ready

with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 path=Path(tmp)/'Cove.html'
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 p=b.new_page()
 def load(source):
  p.goto('about:blank');path.write_bytes(source);p.goto(path.as_uri());ready(p,'!!db')
  p.evaluate("""()=>{
   const proto=IDBObjectStore.prototype
   const original=proto.get
   proto.get=function(...args){if(this.name==='prints')window.fetches++;return original.apply(this,args)}
   const cur=IDBCursorWithValue.prototype
   const getter=Object.getOwnPropertyDescriptor(cur,'value').get
   Object.defineProperty(cur,'value',{get(){
    const value=getter.call(this)
    if(this.source.name==='prints')window.seen.add(this.primaryKey)
    return value
   }})
  }""")
 def visit():
  return p.evaluate("""async()=>{
   switchView(false);window.fetches=0;window.seen=new Set()
   const start=performance.now()
   await switchView(true)
   return [Math.round(performance.now()-start),seen.size,fetches,records.length,document.querySelectorAll('#cards article').length]
  }""")
 load(fixture('v0.44.0-eng.1'))
 sample=json.loads(Path('Sample.json').read_text())['prints'][0]
 p.evaluate("""async row=>{
  for(let batch=0;batch<11;batch++)await tx('prints','readwrite',s=>{
   for(let i=batch*100;i<Math.min(batch*100+100,1001);i++)
    s.add({...row,id:crypto.randomUUID(),prefs:{...row.prefs,eventName:'Event '+(i%20)}})
  })
 }""",sample)
 before=[visit() for _ in range(6)]
 load(Path('Cove.html').read_bytes())
 first=visit()
 load(Path('Cove.html').read_bytes())
 after=[visit() for _ in range(5)]
 p.evaluate("tx('options','readwrite',s=>s.delete(IDBKeyRange.bound('card/','card/z')))")
 cold=visit()
 print('0.45.0 rebuilding missing summaries',cold)
 assert cold[1:]==[0,1009,1001,8]
 print('PASS all missing records indexed once plus first page')
 print('Chromium',b.version,'1001 rows, 20 event names, JPEG data URL bytes each',len(sample['image']))
 print('Each row = milliseconds to cards in DOM, unique print cursor values, print gets, summary count, card count')
 print('v0.44.0 first and repeat',before)
 print('v0.45.0 first open with existing summaries',first)
 print('v0.45.0 after reload',after)
 print('Median repeat ms',statistics.median(r[0] for r in before[1:]),statistics.median(r[0] for r in after))
 assert all(r[1:]==[0,1009,1001,8] for r in [before[0]])
 print('PASS same legacy data and initial catalog population')
 assert all(r[1:]==[0,8,1001,8] for r in before[1:]+[first]+after)
 print('PASS reopened gallery reads only eight full records each visit')
 b.close()
