"""Exercise the actual desktop packet reader on a non-Windows host."""
from pathlib import Path
import os, subprocess as sp, tempfile
from playwright.sync_api import sync_playwright
from browser_wait import ready
from PIL import Image

def ok(label,result):
 assert result,label
 print('PASS',label,flush=True)

for exe,imports in [('CovePrint.exe',['PrintDlgW','StartDocW','StretchDIBits','EndDoc']),('CoveCamera.exe',['CommandLineToArgvW','GetCommandLineW','CoCreateInstance','MoveFileW','SHBrowseForFolderW'])]:
 meta=sp.check_output(['objdump','-p',exe],text=True)
 ok(exe+' PE GUI imports',all(k in meta for k in ['pei-x86-64','Windows GUI']+imports))

with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 d=Path(tmp);probe=d/'probe';job=d/'job'
 sp.check_call(['gcc','-Wall','-Werror','-O2','native/probe.c','-o',probe])
 ok('page fit, non-square DPI, paper rejection',sp.run([probe]).returncode==0)
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 p=b.new_page();p.set_default_timeout(6000)
 p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
 photo=d/'photo.png';Image.new('RGB',(600,900),'red').save(photo)
 p.fill('#eventName','Beach');p.set_input_files('#files',photo);ready(p,'shots.length===1')
 p.click('#print');p.fill('#eventMax','2');p.click('#limits')
 p.get_by_text('Limits saved',exact=False).wait_for()
 def export(n):
  p.fill('#copies',str(n))
  with p.expect_download() as r:p.click('#nativeJob')
  r.value.save_as(job)
  row=p.evaluate("getLedger('Beach').then(r=>r.jobs.at(-1))")
  uid,copies,*pixels=sp.check_output([probe,job],text=True).split()
  ok('ticket matches log and copies '+str(n),r.value.suggested_filename=='Cove-'+uid+'.coveprint' and uid==row['id'] and int(copies)==row['requested']==n and row['route']=='windows')
  return list(map(int,pixels))
 px=export(2)
 ok('portrait BGR red',px[2]>245 and max(px[:2])<10)
 p.fill('#copies','1');p.click('#submitPrint');p.get_by_text('Event limit reached',exact=False).wait_for()
 ok('browser honors native reservations',p.evaluate("getLedger('Beach').then(r=>r.jobs.length===1)"))
 p.reload();ready(p,'!!db');p.fill('#eventName','Beach');p.click('#deskButton');p.wait_for_selector('#deskPrint')
 ok('pending Windows ticket survives reload','Windows' in p.inner_text('#jobList') and 'Pending' in p.inner_text('#jobList'))
 p.get_by_text('None printed',exact=True).click();p.get_by_text('Recorded 0',exact=False).wait_for()
 p.click('#closeDesk');ready(p,'deskTarget===null')
 im=Image.new('RGB',(1800,1200),'lime');im.paste('blue',(900,0,1800,1200));im.save(photo);p.select_option('#layout','wide')
 p.set_input_files('#files',photo);ready(p,'shots.length===1');p.click('#print')
 px=export(1)
 ok('landscape rotates clockwise after release',px[1]>245 and px[3]>245 and max(px[0],px[2],px[4],px[5])<10)
 b.close()
 data=job.read_bytes()
 for label,idx,val in [('magic',0,0),('zero copies',8,0),('excess copies',8,11),('identifier',9,33),('reserved',49,1),('checksum',45,data[45]^1),('pixel',99,data[99]^1)]:
  buf=bytearray(data);buf[idx]=val;job.write_bytes(buf)
  ok('reject '+label,sp.run([probe,job]).returncode==1)
 for label,buf in [('truncated',data[:-1]),('trailing',data+b'x')]:
  job.write_bytes(buf);ok('reject '+label,sp.run([probe,job]).returncode==1)
