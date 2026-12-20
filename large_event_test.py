"""Binary snapshot round trip using only synthetic fixtures in empty Chromium profiles."""
from pathlib import Path
import hashlib,json,os,tempfile,base64,struct,shutil
from playwright.sync_api import sync_playwright
from browser_wait import ready

def ok(label,flag):
 assert flag,label
 print('PASS',label,flush=True)
def sha(data):return hashlib.sha256(data).hexdigest()

with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
 d=Path(temp);path=d/'event.coveevent'
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 errors=[]
 def fresh():
  p=b.new_page();p.set_default_timeout(90000)
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
  return p
 def gallery():
  p.click('#library');ready(p,"$('page').textContent.includes('Page')",30)
  p.click('#transfer summary')
 def msg(s):p.locator('#msg').get_by_text(s,exact=False).wait_for()
 def totals():return p.evaluate("Promise.all(['prints','options'].map(k=>tx(k,'readonly',s=>s.count())))")
 p=fresh()
 setup=json.loads(Path('Camotes-Demo.json').read_text())['setup']
 row=json.loads(Path('Sample.json').read_text())['prints'][0]
 name=setup['eventName']
 p.evaluate("""async ([setup,r])=>{
 const name=setup.eventName
 await tx('options','readwrite',s=>s.add(setup,eventKey(name)))
 for(let n=0;n<13;n++)await archiveTransaction('readwrite',(s,o)=>{
  for(let i=0;i<100;i++)insertPrint(s,o,{...r,id:crypto.randomUUID(),prefs:{...r.prefs,eventName:name}})
 })
 await archiveTransaction('readwrite',(s,o)=>insertPrint(s,o,r))
 await reserve(name,r.id,2,'windows')
 }""",[setup,row])
 gallery();p.select_option('#archiveName',name)
 p.click('#packEvent');msg('Try Large event backup')
 ok('legacy limit guidance',totals()==[1301,1303])
 p.click('#packLarge');p.click('#cancelArchive');msg('Operation cancelled')
 ok('cancel backup retains all source records',totals()==[1301,1303] and p.is_enabled('#packLarge'))
 with p.expect_download(timeout=180000) as dl:p.click('#packLarge')
 dl.value.save_as(path)
 print('Binary archive bytes',path.stat().st_size,flush=True)
 ok('single large file above 60 MB',path.stat().st_size>60000000 and dl.value.suggested_filename.endswith('.coveevent'))
 jpeg=base64.b64decode(row['image'].split(',')[1])
 with path.open('rb') as f:
  sig,length,digest=struct.unpack('<8sI64s',f.read(76))
  raw=f.read(length);header=json.loads(raw)
  ok('independent manifest checksum',sig==b'COVEARC2' and sha(raw)==digest.decode())
  ok('setup and pending ledger intact',header['setup']==setup and header['ledger']['jobs'][0]['actual'] is None)
  entries=header['entries']
  ok('all and only matching records',len(entries)==1300 and all(e['record']['prefs']['eventName']==name for e in entries))
  ok('independent byte and digest verification',all(f.read(e['size'])==jpeg and sha(jpeg)==e['sha256'] for e in entries) and not f.read(1))
 p.close();p=fresh();gallery()
 bad=d/'bad.coveevent'
 def reject(label,phrase):
  p.set_input_files('#eventFile',bad);msg(phrase)
  ok(label,totals()==[0,0] and not p.is_visible('#eventReview'))
 bad.write_bytes(b'COVEARC2');reject('short prefix','Incomplete archive')
 bad.write_bytes(b'COVEARC2'+struct.pack('<I',0xffffffff)+b'0'*64)
 reject('invalid manifest length','Invalid or incomplete')
 shutil.copyfile(path,bad)
 with bad.open('r+b') as f:f.seek(76);f.write(b'X')
 reject('damaged header','Header checksum')
 shutil.copyfile(path,bad)
 with bad.open('r+b') as f:f.seek(76+length);f.write(b'X')
 reject('changed photo','Photo 1 checksum')
 with bad.open('ab') as f:f.write(b'x')
 reject('extra bytes','incomplete or contains extra')
 with bad.open('r+b') as f:f.truncate(path.stat().st_size-1)
 reject('missing final byte','incomplete or contains extra')
 p.set_input_files('#eventFile',path);p.click('#cancelArchive');msg('Operation cancelled')
 ok('cancel verification writes nothing',totals()==[0,0])
 p.set_input_files('#eventFile',path);p.wait_for_selector('#eventReview',timeout=180000)
 ok('review before write','1300 saved prints' in p.inner_text('#eventDetails') and totals()==[0,0])
 p.screenshot(path='evidence/large-event.png')
 p.click('#commitEvent');msg('Restored event')
 ok('atomic restore with summaries',totals()==[1300,1302])
 p.reload();ready(p,'!!db');gallery()
 ok('gallery reload and 163 pages',p.inner_text('#page')=='Page 1 of 163')
 ok('saved JPEG and job allowance after reload',p.evaluate("async ([name,r])=>counted(await getLedger(name))===2&&(await getPrint(records[0].id)).image===r.image",[name,row]))
 ok('no uncaught archive errors',not errors)
 b.close()
