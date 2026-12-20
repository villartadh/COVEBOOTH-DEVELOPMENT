"""Real print packet, portable C serializer, simulated Windows job IDs, real browser storage."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready
from PIL import Image
import os,subprocess as sp,tempfile,json,csv

def ok(label,cond):
 assert cond,label
 print('PASS',label,flush=True)
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 d=Path(td);probe=d/'probe'
 sp.check_call(['gcc','-O2','-Wall','-Werror','native/probe.c','-o',probe])
 imports=sp.check_output(['objdump','-p','CovePrint.exe'],text=True)
 ok('receipt file APIs imported',all(x in imports for x in ['CreateFileW','FlushFileBuffers','WriteFile','EndDoc']))
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 ctx=b.new_context(viewport={'width':1366,'height':900});p=ctx.new_page()
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_default_timeout(6000);url=Path('Cove.html').resolve().as_uri()
 p.goto(url);ready(p,'!!db')
 def click(k):p.click('#'+k)
 def note(text):p.locator('#deskNote').get_by_text(text,exact=False).wait_for()
 def jobs():return p.evaluate("getLedger('Fiesta').then(r=>r.jobs)")
 def grab(k,file):
  with p.expect_download() as r:click(k)
  r.value.save_as(file)
 def ticket(n,queue):
  p.fill('#copies',str(n));packet=d/'photo.coveprint';grab('nativeJob',packet)
  raw=sp.check_output([probe,packet,str(queue)])
  return json.loads(raw)
 def link(items,expect):
  files=[]
  for i,item in enumerate(items):
   f=d/f'{i}.covequeue'
   f.write_text(item if isinstance(item,str) else json.dumps(item))
   files.append(f)
  p.evaluate("$('deskNote').textContent=''")
  p.set_input_files('#receipts',files);note(expect)
  ready(p,'!linking')
 photo=d/'a.png';Image.new('RGB',(600,900),'teal').save(photo)
 p.fill('#eventName','Fiesta');p.set_input_files('#files',photo);ready(p,'shots.length===1')
 click('print');a=ticket(2,7881);c=ticket(1,7882)
 ok('C receipt matches actual browser reservation',a['id']==jobs()[0]['id'] and a['sheets']==2 and a['queue']==7881)
 ok('zero queue ID rejected by C',sp.run([probe,d/'photo.coveprint','0']).returncode==3)
 before=jobs()
 for item,msg,label in [('', 'Empty or oversized','interrupted marker'),('broken','Unreadable','incomplete JSON'),({**a,'queue':0},'Invalid Windows','queue zero'),({**a,'submitted':'bad'},'Invalid Windows','bad date'),({**a,'sheets':1},'Sheet count mismatch','sheet mismatch')]:
  link([item],msg);ok('reject '+label,jobs()==before)
 link([a,{**c,'id':'01111111-1111-4111-8111-111111111111'}],'No matching')
 ok('atomic rollback on unmatched ID',jobs()==before)
 link([a,c],'2 linked')
 ok('linked, never settled automatically',all(j['actual'] is None for j in jobs()) and p.evaluate("getLedger('Fiesta').then(r=>counted(r))")==3)
 ok('no private fields in receipt',set(a)=={'id','sheets','queue','format','submitted'})
 link([a,a],'0 linked');ok('duplicate receipt idempotent',len(jobs())==2)
 link([{**a,'queue':8999}],'Conflicting');ok('conflict retains original queue',jobs()[0]['queue']==7881)
 click('closeDesk');click('save');ready(p,'!dirty')
 p.reload();ready(p,'!!db');p.fill('#eventName','Fiesta');click('deskButton');p.wait_for_selector('#deskPrint')
 ok('receipts persist on restart','Queue 7881' in p.inner_text('#jobList'))
 p.select_option('#requestState','pending');p.fill('#findRequest','7881');p.press('#findRequest','Enter')
 ok('search isolates request and focuses quantity',p.locator('.job:visible').count()==1 and p.evaluate("document.activeElement.matches('.job input')"))
 ok('controls reference accessible group',p.evaluate("""Array.from(document.querySelectorAll('.job input,.job button')).every(el=>document.getElementById(el.getAttribute('aria-describedby'))?.textContent.includes('Windows'))"""))
 p.locator('.job:visible input').fill('1');p.keyboard.press('Tab');p.keyboard.press('Enter');note('Recorded 1')
 ok('keyboard settlement releases one sheet',p.evaluate("getLedger('Fiesta').then(r=>counted(r))")==2)
 ok('focus returns to search',p.evaluate("document.activeElement===$('findRequest')"))
 p.fill('#findRequest','');p.select_option('#requestState','linked')
 p.screenshot(path='evidence/queue.png')
 grab('queueCsv',d/'queue.csv')
 rows=list(csv.DictReader((d/'queue.csv').read_text().splitlines()))
 ok('queue CSV distinguishes actual and pending',rows[0]['Actual']=='1' and rows[1]['Status']=='pending' and rows[0]['QueueID']=='7881')
 click('closeDesk');click('library');ready(p,'records.length===1');p.click('#transfer summary')
 grab('packEvent',d/'copy.json')
 q=b.new_page();q.goto(url);ready(q,'!!db');q.click('#library');q.click('#transfer summary')
 q.set_input_files('#eventFile',d/'copy.json');q.click('#commitEvent');q.get_by_text('Restored event Fiesta',exact=False).wait_for()
 ok('queue survives event recovery',q.evaluate("getLedger('Fiesta').then(r=>r.jobs)") ==jobs())
 peer=ctx.new_page();peer.goto(url);ready(peer,'!!db')
 uid=p.evaluate("reserve('Fiesta',crypto.randomUUID(),2,'windows')")
 conflict={**a,'id':uid}
 peer.evaluate('r=>linkReceipts("Fiesta",[r])',conflict)
 try:p.evaluate('r=>linkReceipts("Fiesta",[r])',{**conflict,'queue':7884})
 except Exception as exc:ok('cross-tab conflict fails safely','Conflicting receipt' in str(exc) and jobs()[-1]['queue']==7881)
 else:raise AssertionError('cross-tab overwrite')
 ok('no page errors',not errors)
 b.close()
