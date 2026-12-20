"""Extra video compatibility probes on the candidate without modifying the saved suite logs."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
from browser_wait import ready

def ok(label, condition):
    if not condition:
        raise AssertionError(label)
    print('PASS',label,flush=True)

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    page=browser.new_page()
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(Path('Cove.html').resolve().as_uri())
    ready(page,'!!db')
    page.click('#connect')
    ready(page,"!!stream&&!busy&&$('live').readyState>=2")
    page.evaluate("""()=>{
      $('movieFrame').value='square'
      $('live').requestVideoFrameCallback=()=>123
      $('live').cancelVideoFrameCallback=id=>{window.cancelID=id}
    }""")
    page.click('#record')
    ready(page,"!busy&&$('msg').textContent.includes('No fresh camera frame')")
    ok('stalled frame cancels startup and leaves the camera available',page.evaluate("window.cancelID===123&&!recording&&!clipBlob&&stream.active"))
    page.evaluate("""()=>{$('live').requestVideoFrameCallback=undefined}""")
    page.click('#record')
    ready(page,'!!recording')
    page.wait_for_timeout(1100)
    page.click('#record')
    ready(page,"!busy&&!!clipBlob&&$('clip').readyState>=2")
    ok('fallback records a playable clip without the frame callback API',page.evaluate('clipBlob.size>1000'))
    page.evaluate("""()=>{window.originalClip=clipBlob;delete $('live').requestVideoFrameCallback}""")
    page.click('#retakeVideo')
    ready(page,'!!recording')
    page.wait_for_timeout(1100)
    page.click('#record')
    ready(page,"!busy&&$('clip').readyState>=2")
    ok('normal retake after fallback preserves the original take',page.evaluate('priorTake===originalClip&&clipBlob!==originalClip'))
    ok('no unexpected browser exceptions',not errors)
    browser.close()
