"""Disposable event transfer, collision, interruption and quota checks."""
import os, json, tempfile, hashlib, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready

def ok(label,result):
 assert result,label
 print('PASS',label,flush=True)

with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 d=Path(td);errors=[]
 def new():
  p=b.new_context(viewport={'width':1366,'height':768}).new_page()
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_default_timeout(6000)
  p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
  return p
 def gallery(p):
  p.click('#library');ready(p,"$('page').textContent.includes('Page')")
  p.click('#transfer summary')
 def state(p):
  return p.evaluate("Promise.all(['prints','options'].map(k=>tx(k,'readonly',s=>s.getAll())))")
 def review(p,file):
  p.set_input_files('#eventFile',file);p.wait_for_selector('#eventReview')
 def msg(p,text):
  p.locator('#msg').get_by_text(text,exact=False).wait_for()
 setup=json.loads(Path('Camotes-Demo.json').read_text())['setup']
 rows=json.loads(Path('Sample.json').read_text())['prints']
 name=setup['eventName']
 for row,n in zip(rows,[name,' '+name.upper()+' ',name+' Extra']):row['prefs']['eventName']=n
 p=new()
 p.evaluate("""async ([rows,setup])=>{
 await tx('prints','readwrite',s=>rows.forEach(r=>s.add(r)))
 const n=setup.eventName
 await tx('options','readwrite',s=>s.add(setup,eventKey(n)))
 await modifyLedger(n,l=>{l.eventMax=5;l.sessionMax=3})
 const id=await reserve(n,rows[0].id,2)
 await settle(n,id,1)
 await reserve(n,rows[1].id,3,'windows')
 }""",[rows,setup])
 gallery(p)
 ok('normalized names grouped',p.locator('#archiveName option').count()==2)
 p.select_option('#archiveName',label=name)
 f=d/'event.json'
 with p.expect_download() as result:p.click('#packEvent')
 result.value.save_as(f)
 a=json.loads(f.read_text());body=a['body']
 ok('event isolation',{r['id'] for r in body['prints']}=={r['id'] for r in rows[:2]})
 ok('artwork and XML included',body['setup']==setup and len(setup['artwork'])>0)
 def digest(body):return hashlib.sha256(json.dumps(body,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
 ok('independent SHA-256',a['sha256']==digest(body))
 ok('snapshot includes limits and pending job',body['ledger']['eventMax']==5 and body['ledger']['jobs'][1]['actual'] is None)
 snapshot=state(p)
 with p.expect_file_chooser() as fc:p.click("#readEvent")
 ok("readEvent opens archive chooser",fc.value.element.get_attribute("id")=="eventFile")
 fc.value.set_files(f);p.wait_for_selector("#eventReview");p.click("#discardEvent")
 ok("discardEvent leaves all stores unchanged",p.is_hidden("#eventReview") and snapshot==state(p))
 before=state(p);review(p,f);p.click('#commitEvent')
 p.locator('#eventError').get_by_text('already exists',exact=False).wait_for()
 ok('existing event protected',state(p)==before)
 p.close()
 p=new();gallery(p)
 def bad(label,code,message,sign=True):
  a=json.loads(f.read_text());code(a['body'])
  if sign:a['sha256']=digest(a['body'])
  test=d/'bad.json';test.write_text(json.dumps(a))
  p.set_input_files('#eventFile',test);msg(p,message)
  ok(label,state(p)==[[],[]] and not p.is_visible('#eventReview'))
 bad('corruption rejected',lambda x:x.update(name='Oops'),'Checksum mismatch',False)
 bad('foreign event rejected',lambda x:x['prints'].append(rows[2]),'unrelated')
 bad('bad ledger rejected',lambda x:x['ledger']['jobs'][0].update(actual=11),'Invalid print outcome')
 bad('artwork missing rejected',lambda x:x['setup'].update(artwork=[]),'missing artwork')
 bad('duplicate row rejected',lambda x:x['prints'].append(x['prints'][0]),'repeated record')
 review(p,f)
 ok('review is read only',state(p)==[[],[]] and '1 pending' in p.inner_text('#eventDetails'))
 p.screenshot(path='evidence/event-archive.png')
 p.keyboard.press('Escape');ready(p,'stagedEvent===null')
 ok('cancel discards staging',state(p)==[[],[]])
 review(p,f)
 p.evaluate("""()=>{window.orig=IDBObjectStore.prototype.add
 IDBObjectStore.prototype.add=function(...args){
 const q=orig.apply(this,args)
 if(this.name==='prints')q.onsuccess=()=>this.transaction.abort()
 return q
 }}""")
 p.click('#commitEvent');p.locator('#eventError').get_by_text('interrupted',exact=False).wait_for()
 ok('abort after first print rolls back both stores',state(p)==[[],[]])
 p.evaluate('()=>{IDBObjectStore.prototype.add=orig}')
 p.click('#commitEvent');msg(p,'Restored event')
 p.reload();ready(p,'!!db')
 prints,opts=state(p)
 ok('byte-identical JPEGs after restart',{r['id']:r['image'] for r in prints}=={r['id']:r['image'] for r in rows[:2]})
 ok('exact setup and ledger after restart',len(opts)==4 and setup in opts and body['ledger'] in opts)
 ok('pending allowance remains held',p.evaluate("async n=>counted(await getLedger(n))",name)==4)
 ok('limits enforced after recovery',p.evaluate("async n=>reserve(n,crypto.randomUUID(),2).then(()=>false,e=>e.message.includes('Event limit'))",name))
 p.close()
 p=new();gallery(p);review(p,f)
 other=p.context.new_page();other.goto(p.url);ready(other,'!!db')
 other.evaluate("r=>tx('prints','readwrite',s=>s.add(r))",{**rows[2],'id':rows[0]['id']})
 before=state(other)
 p.click('#commitEvent');p.locator('#eventError').get_by_text('Print ID',exact=False).wait_for()
 ok('racing unrelated print ID preserved',state(other)==before)
 ok('no browser errors',not errors)
 # Exercise Chromium quota decisions without filling a real disk.
 ctx=b.new_context()
 p=ctx.new_page();p.set_default_timeout(6000)
 origin='https://cove.test'
 p.route('**/*',lambda r:r.fulfill(path='Cove.html',content_type='text/html') if r.request.url==origin+'/' else r.abort())
 p.goto(origin);ready(p,'!!db')
 cdp=ctx.new_cdp_session(p)
 def quota(n):cdp.send('Storage.overrideQuotaForOrigin',{'origin':origin,'quotaSize':n})
 gallery(p);review(p,f)
 quota(1)
 p.click('#commitEvent')
 p.locator('#eventError').get_by_text('Storage full',exact=False).wait_for()
 ok('browser quota blocks complete restore',state(p)==[[],[]])
 quota(30000000)
 p.click('#commitEvent');msg(p,'Restored event')
 ok('retry with space restores both stores',list(map(len,state(p)))==[2,4])
 origin='https://draft.test'
 p.goto(origin);ready(p,'!!db')
 photo=d/'sample.jpg';photo.write_bytes(base64.b64decode(rows[0]['image'].split(',')[1]))
 p.fill('#eventName','Recovery');p.set_input_files('#files',photo);ready(p,'shots.length===1')
 quota(1);p.click('#save');msg(p,'Storage full')
 ok('quota failure retains draft without writing a record',p.evaluate('dirty&&shots.length===1') and len(state(p)[0])==0)
 quota(30000000);p.click('#save');ready(p,'!dirty&&!busy')
 ok('retry after quota increase saves once',len(state(p)[0])==1)
 # Keep a real IDB transaction open after its first successful insert,
 # then close the tab while another tab stays on the same database.
 p=new();gallery(p);review(p,f)
 observer=p.context.new_page();observer.goto(p.url);ready(observer,'!!db')
 p.evaluate("""()=>{
 const add=IDBObjectStore.prototype.add
 IDBObjectStore.prototype.add=function(...args){
  const req=add.apply(this,args)
  if(this.name==='prints')req.onsuccess=()=>{
   window.inserted=true
   const hold=()=>this.count().onsuccess=hold
   hold()
  }
  return req
 }
 }""")
 p.click('#commitEvent');ready(p,'window.inserted')
 p.close()
 ok('closing restoring tab discards uncommitted writes',state(observer)==[[],[]])
 gallery(observer);review(observer,f);observer.click('#commitEvent');msg(observer,'Restored event')
 ok('second tab can restore after interruption',list(map(len,state(observer)))==[2,4])
 b.close()
