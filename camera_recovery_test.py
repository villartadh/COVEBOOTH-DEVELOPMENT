"""Track-ended events on a fake camera, including a delayed frame and reconnect."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready
import os
def ok(label,flag):
 assert flag,label
 print('PASS',label,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page();p.set_default_timeout(6000)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
 def click(k):p.click('#'+k)
 def connect(button):
  click(button);ready(p,"!!stream&&!busy&&$('live').readyState>=2")
 def lose():
  p.evaluate("""()=>{const t=stream.getVideoTracks()[0];window.stale=t.onended;t.stop();t.dispatchEvent(new Event('ended'))}""")
 def pin():
  p.fill('#code','1234');p.click('#pinForm button.primary');p.locator('#pinForm .primary:disabled').wait_for(state='detached')
 p.fill('#eventName','Camera test');p.select_option('#layout','strips');p.select_option('#delay','0')
 connect('connect');click('snap');ready(p,'!busy&&shots.length===1')
 lose()
 ok('operator draft retained',p.evaluate('dirty&&shots.length===1&&!stream'))
 connect('connect')
 p.evaluate('()=>stale()')
 ok('obsolete track callback ignored',p.evaluate('stream.active&&shots.length===1'))
 click('retake');click('guest');pin()
 ready(p,'guest&&!busy')
 click('snap');ready(p,'shots.length===1&&busy')
 lose();ready(p,'!busy&&!stream')
 ok('guest partial sequence cleared',p.evaluate("guest&&shots.length===0&&!dirty&&$('count').textContent===''"))
 ok('only guest reconnect available',p.is_visible('#reconnect') and not p.is_visible('#library') and not p.is_visible('#pick'))
 connect('reconnect')
 p.evaluate("""()=>{window.realBitmap=window.createImageBitmap
 window.createImageBitmap=async (...args)=>{
  const frame=await realBitmap(...args)
  window.pending=frame
  return new Promise(resolve=>window.returnFrame=()=>resolve(frame))
 }}""")
 click('snap');ready(p,'!!window.pending')
 lose();p.evaluate('()=>{window.createImageBitmap=realBitmap;returnFrame()}')
 ready(p,'!busy')
 ok('late camera frame closed',p.evaluate('pending.width===0&&!shots.length&&!dirty'))
 connect('reconnect');click('snap');ready(p,'shots.length===3&&!busy',10)
 lose()
 ok('complete guest review retained',p.is_visible('#finish') and p.evaluate('dirty&&shots.length===3&&!stream'))
 click('finish');ready(p,'!busy&&!shots.length')
 ok('completed review saves exactly once',p.evaluate("tx('prints','readonly',s=>s.count())")==1)
 ok('next guest starts empty and disconnected',p.is_visible('#reconnect') and p.evaluate('guest&&!dirty&&!stream'))
 click('leave');pin()
 ok('operator exit after loss',p.is_visible('#library') and not errors)
 b.close()
