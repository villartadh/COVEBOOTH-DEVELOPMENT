"""Build the reusable Camotes guest setup and reopen its export in a new profile."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
from browser_wait import ready
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 def new():
  p=b.new_page()
  p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
  return p
 p=new()
 p.fill('#eventName','Camotes Celebration')
 p.select_option('#layout','strips')
 p.click('#guestTools summary')
 for k,value in [('theme','ocean'),('reviewTime','30'),('wait1','5'),('wait2','3'),('wait3','3')]:
  p.select_option('#'+k,value)
 for k,value in [('welcome','Camotes Island • Celebration'),('startLabel','Take our photos'),('cue1','Big smile!'),('cue2','Wave hello'),('cue3','One last pose!')]:
  p.fill('#'+k,value)
 p.click('#manage');p.click('#newEvent')
 p.get_by_text('Saved Camotes Celebration',exact=True).wait_for()
 with p.expect_download() as r:p.click('#exportEvent')
 path=Path('Camotes-Guest.json');r.value.save_as(path)
 p.close();p=new();p.click('#manage');p.set_input_files('#setupFile',path)
 p.get_by_text('Saved Camotes Celebration',exact=True).wait_for()
 p.click('#openEvent');ready(p,"!$('events').open")
 assert p.evaluate("poses()===3&&$('layout').value==='strips'&&$('theme').value==='ocean'&&$('reviewTime').value==='30'&&$('cue3').value==='One last pose!'&&[1,2,3].map(i=>$('wait'+i).value).join(',')==='5,3,3'")
 print('PASS Camotes guest demo clean-profile transfer')
 b.close()
