"""Screen overrides and a simulated OS share picker. Does not send anything."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready
import os

def ok(name,value):
    assert value,name
    print('PASS',name,flush=True)

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    p=browser.new_page(has_touch=True)
    p.set_default_timeout(8000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.add_init_script("""window.sent=[];Object.defineProperties(navigator,{
      canShare:{value:({files})=>files.length===1},
      share:{value:async data=>{window.sent.push(data);if(window.cancelShare)throw new DOMException('test','AbortError')}}
    })""")
    p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
    def tap(k):p.tap('#'+k)
    def pin():
        p.fill('#code','185246');p.tap('#pinForm .primary');ready(p,'!checkingPIN')
    def enter(mode):
        tap('connect');ready(p,"$('live').readyState>=2")
        tap(mode);pin()
    p.fill('#eventName','Test gathering')
    p.select_option('#delay','0')
    p.select_option('#offerInk','on')
    p.select_option('#offerMovie','on')
    tap('editFlow')
    for stage in ['choices','tuning','ink','redo','motion','motionReview','sharing','pause']:
        p.tap('[data-step='+stage+']')
        p.fill('#flowHeading','Custom '+stage)
        p.select_option('#flowTint','custom')
        p.fill('#flowColor','#672283')
        ok(stage+' live preview',p.inner_text('#flowHeadline')=='Custom '+stage)
    tap('applyFlow')
    ok('operator opted out by default',not p.is_checked('#offerSend'))
    p.click('#sharePermission summary')
    p.check('#offerSend')
    tap('prefs');ready(p,"$('msg').textContent==='Settings saved'")
    p.reload();ready(p,"$('eventName').value==='Test gathering'")
    ok('sharing permission resets independently',not p.is_checked('#offerSend'))
    p.click('#sharePermission summary');p.check('#offerSend')
    enter('rehearse');tap('snap');p.wait_for_selector('#finish')
    ok('rehearsal cannot export photo',p.is_hidden('#guestSendOpen'))
    tap('finish');tap('leave');pin()
    enter('guest');tap('chooseMovie')
    ok('custom motion title',p.inner_text('#movieHeading')=='Custom motion')
    tap('filmCancel');tap('snap');p.wait_for_selector('#finish')
    tap('decorate')
    ok('custom ink title',p.inner_text('#inkTitle')=='Custom ink')
    tap('inkCancel');tap('guestSendOpen')
    ok('custom sharing title',p.inner_text('#guestSendTitle')=='Custom sharing')
    tap('sendBack')
    ok('no file before consent',p.evaluate('!sent.length'))
    tap('guestSendOpen');tap('sendNow')
    ok('one generic JPEG only',p.evaluate("""sent.length===1&&Object.keys(sent[0]).join()==='files'&&sent[0].files.length===1&&sent[0].files[0].name==='Photo.jpg'&&sent[0].files[0].type==='image/jpeg'&&sent[0].files[0].size>1000"""))
    ok('no assumed receipt','unverified' in p.inner_text('#msg'))
    p.evaluate("window.cancelShare=true")
    tap('guestSendOpen');tap('sendNow')
    ok('OS cancellation retains review','canceled' in p.inner_text('#msg') and p.is_visible('#finish'))
    tap('discardGuest')
    ok('no saved photo after discard',p.evaluate("tx('prints','readonly',s=>s.count())")==0)
    ok('no page errors '+str(errors),not errors)
    browser.close()
