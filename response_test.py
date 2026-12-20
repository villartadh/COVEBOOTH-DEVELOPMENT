"""Two operator tabs in one disposable profile. Synthetic fixtures only."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready
import tempfile,os
def ok(label,condition):
 assert condition,label
 print('PASS',label,flush=True)
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 ctx=b.new_context()
 errors=[]
 a,c=ctx.new_page(),ctx.new_page()
 for p in [a,c]:
  p.set_default_timeout(5000)
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(Path('Cove.html').resolve().as_uri())
  ready(p,'!!db')
  p.fill('#eventName','Camotes')
 def add(key,name='Camotes',linked=True):
  a.evaluate("""([id,name,linked])=>archiveTransaction('readwrite',(s,o)=>{
   const date='2026-12-20T00:00:0'+id+'.000Z'
   if(linked)s.add({id,date,prefs:{eventName:name}})
   o.add({id,date,name,answers:[{title:'Test',kind:'short',value:'value-'+id}]},responseKey(id))
  })""",[key,name,linked])
 def keys(store='options'):
  return a.evaluate("store=>tx(store,'readonly',s=>s.getAllKeys())",store)
 def loaded(p):
  ready(p,"$('responseCount').textContent.includes(' • ')")
 def export(p):
  with p.expect_download() as d:p.click('#exportResponses')
  path=Path(tmp)/'response.csv'
  d.value.save_as(path)
  return path.read_text()
 add('1');add('2','CAMOTES');add('3','Other');add('4',linked=False)
 for p in [a,c]:
  p.click('#viewResponses');loaded(p)
 ok('only linked rows for normalized event',a.evaluate('responses.length===2&&unlinked.length===1'))
 ok('orphan answer hidden','value-4' not in a.inner_text('#responseDialog'))
 a.once('dialog',lambda d:d.accept())
 a.click('#deleteResponse')
 ready(c,"$('responseData').textContent.includes('value-1')")
 ok('second tab refreshes after deletion','value-2' not in c.inner_text('#responseDialog'))
 ok('deleting an answer keeps print','2' in keys('prints'))
 add('5')
 a.evaluate('notifyResponses()')
 ready(c,'responses.length===2')
 ok('new submission preserves selected row',c.evaluate("responses[responseIndex].id==='1'"))
 a.evaluate("()=>tx('options','readwrite',s=>s.delete('answer/1'))")
 ok('simulate missed notification','value-1' in c.inner_text('#responseDialog'))
 data=export(c)
 ok('export rechecks storage even without notification','value-5' in data and all('value-'+k not in data for k in '1234'))
 c.once('dialog',lambda d:d.dismiss())
 c.click('#clearEventAnswers')
 ok('cancel preserves rows','answer/5' in keys())
 a.evaluate("""()=>tx('options','readwrite',s=>s.put({id:'4',name:'Other',answers:[]},'answer/4'))""")
 c.once('dialog',lambda d:d.accept())
 c.click('#clearEventAnswers')
 ready(c,"$('responseError').textContent.includes('canceled')")
 ok('changed ownership aborts whole deletion','answer/5' in keys() and 'answer/4' in keys())
 add('6',linked=False)
 c.click('#refreshAnswers');ready(c,'unlinked.length===1')
 add('7')
 c.once('dialog',lambda d:d.accept())
 c.click('#clearEventAnswers')
 ready(c,"$('responseData').textContent.includes('value-7')")
 remaining=keys()
 ok('purge removes confirmed rows and unlinked answers','answer/5' not in remaining and 'answer/6' not in remaining)
 ok('newer submission retained','answer/7' in remaining)
 ok('other event retained','answer/3' in remaining and 'answer/4' in remaining)
 ok('all print records retained',keys('prints')==list('12357'))
 a.evaluate("()=>tx('prints','readwrite',s=>s.delete('7'))")
 c.click('#exportResponses')
 ready(c,"$('responseCount').textContent.includes('No responses')")
 ok('legacy deletion prevents stale export',c.is_disabled('#exportResponses') and not c.inner_text('#responseData'))
 c.evaluate("()=>{$('refreshAnswers').click();$('responseDialog').close()}")
 ready(c,'!responses.length&&!unlinked.length')
 ok('closed viewer stays empty',not c.inner_text('#responseData'))
 a.evaluate("""()=>archiveTransaction('readwrite',(s,o)=>{
  for(let i=0;i<2000;i++){
   const id='batch-'+i,name='Batch '+(i%20),date=new Date(1700000000000+i).toISOString()
   s.add({id,date,prefs:{eventName:name}})
   o.add({id,date,name,answers:[{title:'Note',kind:'short',value:'test'}]},responseKey(id))
  }
 })""")
 c.fill('#eventName','Batch 7')
 c.click('#viewResponses');loaded(c)
 ok('2000 rows across 20 events yield 100 matching responses',c.evaluate("responses.length===100&&responses.every(r=>r.name==='Batch 7')"))
 ok('large event CSV contains all matching rows',len(export(c).splitlines())==101)
 c.once('dialog',lambda d:d.accept())
 c.click('#clearEventAnswers')
 ready(c,"$('responseCount').textContent.includes('No responses')")
 ok('bulk deletion retains 1900 unrelated batch rows',len([k for k in keys() if k.startswith('answer/batch-')])==1900)
 ok('no uncaught errors',not errors)
 b.close()
