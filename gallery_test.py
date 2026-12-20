"""Gallery navigation, metadata recovery and a ZIP read by an independent decoder."""
import os,base64,tempfile,json,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready

def ok(label,result):
 assert result,label
 print('PASS',label,flush=True)

with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 d=Path(tmp)
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 p=b.new_page(timezone_id='Asia/Manila',viewport={'width':1366,'height':900})
 p.set_default_timeout(6000)
 errors=[];dialogs=[];downloads=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 def respond(dlg):
  dialogs.append(dlg.message)
  if len(dialogs)==1:dlg.dismiss()
  else:dlg.accept()
 p.on('dialog',respond);p.on('download',lambda down:downloads.append(down))
 p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
 sample=json.loads(Path('Sample.json').read_text())['prints']
 rows=[]
 for i in range(12):
  original=sample[i%3]
  name='Beach Party' if i==11 else 'Market' if i==10 else 'Beach'
  rows.append({**original,'prefs':{**original['prefs'],'eventName':name},
    'date':f'2026-01-01T{10+i:02}:00:00.000Z','id':f'10101010-1010-4010-8010-{i:012d}'})
 path=d/'legacy.json';path.write_text(json.dumps(dict(version=1,prints=rows)))
 def count(n):ready(p,f"document.querySelectorAll('#cards article').length==={n}")
 def msg(s):p.locator('#msg').get_by_text(s,exact=False).wait_for()
 def cards():return p.evaluate("tx('options','readonly',s=>s.getAll(IDBKeyRange.bound('card/','card/z')))")
 p.click('#library');p.set_input_files('#archive',path);msg('Restored 12')
 ok('legacy import creates only compact cards',len(cards())==12 and all(set(c)=={'id','prefs','date','session'} and c['session']==next(r.get('session') for r in rows if r['id']==c['id']) and set(c['prefs'])=={'eventName','layout'} for c in cards()))
 p.fill('#search','beach');msg('11 saved')
 p.click('#jpegZip');msg('Choose one event')
 ok('mixed-event export blocked',not downloads and not dialogs)
 p.select_option('#matchEvent','exact');msg('10 saved')
 p.select_option('#gallerySort','old')
 ready(p,"document.querySelector('#cards article img')?.src===undefined?false:document.querySelectorAll('#cards article').length===8")
 ok('oldest first',p.locator('#cards article img').first.get_attribute('src')==rows[0]['image'])
 p.screenshot(path='evidence/gallery.png')
 p.click('#jpegZip')
 ok('cancel exports nothing',not downloads and '10 finished' in dialogs[0])
 with p.expect_download() as download:p.click('#jpegZip')
 download.value.save_as(d/'photos.zip')
 with zipfile.ZipFile(d/'photos.zip') as z:
  ok('ZIP CRC and numbered names',z.testzip() is None and z.namelist()==[f'Cove-{i:04d}.jpg' for i in range(1,11)])
  ok('exact photos and order across pages',all(z.read(n)==base64.b64decode(rows[i]['image'].split(',')[1]) for i,n in enumerate(z.namelist())))
 p.fill('#takenOn','2026-01-02');msg('4 saved');count(4)
 ok('local midnight boundary',p.locator('#cards article img').first.get_attribute('src')==rows[6]['image'])
 p.click('#resetFilters');msg('12 saved')
 ok('clear resets filter and order',p.input_value('#gallerySort')=='new' and p.input_value('#matchEvent')=='part' and not p.input_value('#takenOn'))
 p.select_option('#gallerySort','name');count(8)
 ok('event order',p.inner_text('article:first-child h2')=='Beach')
 p.locator('article button').get_by_text('Delete',exact=True).first.click();msg('11 saved')
 ok('delete removes summary and photo',len(cards())==11 and p.evaluate("tx('prints','readonly',s=>s.count())")==11)
 p.evaluate("""async()=>{const c=records[0];await tx('options','readwrite',s=>s.put({...c,prefs:{...c.prefs,eventName:'AAAA'}},catalogKey(c.id)))}""")
 p.click('#library');msg('Gallery changed')
 ok('stale card blocks display',p.locator('#cards article').count()==0)
 p.click('#rebuild');msg('11 saved')
 ok('rebuild repairs stale metadata',not any(c['prefs']['eventName']=='AAAA' for c in cards()))
 p.evaluate("""async()=>{await tx('prints','readwrite',s=>s.delete(records[0].id));await gallery()}""")
 ok('older-build deletion reconciled',len(cards())==10)
 for w in [390,768,1366]:
  p.set_viewport_size({'width':w,'height':800})
  ok('gallery fits '+str(w),p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
 ok('no gallery page errors',not errors)
 b.close()
