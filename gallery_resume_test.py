"""Check interrupted indexing and preview a prints-only backup in an isolated profile."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready

def check(label, value):
    assert value, label
    print('PASS', label, flush=True)

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
    p=b.new_page()
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(Path('Cove.html').resolve().as_uri())
    ready(p,'!!db')
    samples=json.loads(Path('Sample.json').read_text())['prints']
    p.evaluate("""async row=>{
      await tx('prints','readwrite',s=>{
       for(let i=0;i<193;i++)s.add({...row,id:i?crypto.randomUUID():row.id})
      })
      const get=IDBObjectStore.prototype.get
      window.reads=0
      IDBObjectStore.prototype.get=function(...args){
       if(this.name==='prints')reads++
       return get.apply(this,args)
      }
      await catalog(false,false,()=>reads<64)
    }""", samples[0])
    def counts():
        return p.evaluate("""async()=>[await tx('prints','readonly',s=>s.count()),
          await tx('options','readonly',s=>s.count(IDBKeyRange.bound('card/','card/z')))]""")
    check('one committed batch after pause',counts()==[193,64])
    p.reload()
    ready(p,'!!db')
    result=p.evaluate("""async()=>{
      const get=IDBObjectStore.prototype.get
      let reads=0
      IDBObjectStore.prototype.get=function(...args){
       if(this.name==='prints')reads++
       return get.apply(this,args)
      }
      const summary=await catalog()
      return [reads,summary.length,new Set(summary.map(c=>c.id)).size]
    }""")
    check('reload reads only 129 remaining photos',result==[129,193,193] and counts()==[193,193])
    p.evaluate("""async()=>{
      const put=IDBObjectStore.prototype.put
      let n=0
      IDBObjectStore.prototype.put=function(...args){
       if(this.name==='options'&&++n===70)throw new DOMException('Full','QuotaExceededError')
       return put.apply(this,args)
      }
      try{await galleryForTest()}finally{IDBObjectStore.prototype.put=put}
      async function galleryForTest(){
       await switchView(true)
       await gallery(true)
      }
    }""")
    check('quota fallback remains usable','Storage full' in p.inner_text('#msg') and p.locator('#cards article').count()==8)
    check('quota rollback preserves records',counts()==[193,193])
    def inspect(rows, expected):
        data=json.dumps(dict(version=1,prints=rows)).encode()
        p.set_input_files('#checkFile',dict(name='sample.json',mimeType='application/json',buffer=data))
        p.locator('#backupInfo').get_by_text(expected).wait_for(timeout=6000)
        return p.inner_text('#backupInfo')
    check('counts additions and skips','Nothing was imported' in inspect(samples,'add 2 and skip 1'))
    check('changed JPEG detected','1 existing IDs differ' in inspect([dict(samples[0],image=samples[1]['image'])],'IDs differ'))
    inspect([samples[0],samples[0]],'Backup check failed')
    check('previews and rejected duplicates leave data untouched',counts()==[193,193])
    with p.expect_download() as dl:
        p.click('#backup')
    check('complete backup after interruption',len(json.loads(dl.value.path().read_text())['prints'])==193)
    p.evaluate('''async()=>{
      await tx('prints','readwrite',s=>{
       for(let i=0;i<5001;i++)s.add({id:crypto.randomUUID()})
      })
      const open=IDBObjectStore.prototype.openCursor
      window.printScans=0
      IDBObjectStore.prototype.openCursor=function(...args){
       if(this.name==='prints')printScans++
       return open.apply(this,args)
      }
    }''')
    p.click('#backup')
    ready(p,"$('msg').textContent.includes('exceeds the restore limits')")
    check('oversized collection rejected before reading photos',p.evaluate("printScans===0&&!backingUp") and p.is_enabled('#backup'))
    check('no page exceptions',not errors)
    b.close()
