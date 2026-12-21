"""End-to-end guest motion, ink on print, and physical PDF/JPEG dimensions."""
import os,io,fitz
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from browser_wait import ready

def ok(label,value):
    assert value,label
    print('PASS',label,flush=True)

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    p=b.new_page(has_touch=True,viewport=dict(width=1366,height=768))
    p.set_default_timeout(9000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
    def tap(k):p.tap('#'+k)
    def pin():
        p.fill('#code','426890');p.tap('#pinForm .primary');ready(p,'!checkingPIN')
    def pick(k,v):p.select_option('#'+k,v)
    p.fill('#eventName','Birthday')
    pick('offerLoop','both');pick('offerInk','on');pick('delay','0')
    tap('connect');ready(p,"$('live').readyState>=2")
    tap('guest');pin()
    ok('animation independent of video',p.is_visible('#chooseGif') and p.is_visible('#chooseBounce') and p.is_hidden('#chooseMovie'))
    for k in ['chooseGif','chooseBounce']:
        tap(k);tap('filmStart');ready(p,"guestTake?.phase==='review'",22)
        ok('decoded '+k,p.evaluate("$('loopReview').naturalWidth===480&&guestTake.blob.type==='image/gif'"))
        tap('filmAccept');ready(p,'!guestTake')
        ok('clear animation after saving '+k,p.evaluate("!$('loopReview').hasAttribute('src')"))
    tap('snap');p.wait_for_selector('#finish')
    tap('decorate')
    p.locator('#inkCanvas').tap()
    tap('inkCancel')
    ok('cancel leaves composition clean',p.evaluate('marks.length===0'))
    tap('decorate')
    rect=p.locator('#inkCanvas').bounding_box()
    x=rect['x']+rect['width']/3;y=rect['y']+rect['height']/4
    p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+80,y+50,steps=8);p.mouse.up()
    pick('inkTool','heart');p.locator('#inkCanvas').tap()
    tap('inkUndo');ok('undo single sticker',p.evaluate('inkDraft.length===1'))
    tap('inkRedo');p.screenshot(path='evidence/decorate.png')
    tap('inkApply')
    ok('full resolution artwork applied',p.evaluate("marks.length===2&&$('sheet').getContext('2d').getImageData(600,900,1,1).data[0]===255"))
    tap('finish');ready(p,'!shots.length')
    ok('marks wiped at guest boundary',p.evaluate("marks.length===0&&!inkDraft.length&&$('inkCanvas').width===1"))
    tap('leave');pin()
    tap('library');tap('openClips')
    p.wait_for_selector('#clipsView:enabled')
    for index,n in [(0,14),(1,4)]:
        p.select_option('#clipsList',index=index)
        tap('clipsView');ready(p,"$('savedLoop').naturalWidth===480")
        with p.expect_download() as d:tap('clipsExport')
        with Image.open(d.value.path()) as image:
            ok('export frames '+str(n),image.n_frames==n and image.format=='GIF')
    tap('clipsClose');tap('studio')
    pick('layout','strips')
    tap('connect');ready(p,"$('live').readyState>=2")
    tap('series');p.wait_for_selector('#outputOpen')
    tap('outputOpen')
    for value,w,h in [('2,6',2,6),('4,6',4,6),('5,7',5,7),('6,8',6,8),('6,6',6,6),('custom',3.5,5)]:
        pick('outputSize',value)
        if value=='custom':
            p.fill('#customW','0')
            ok('invalid size blocked',p.is_disabled('#outputPDF'))
            p.fill('#customW','3.50');p.fill('#customH','5')
        with p.expect_download() as d:tap('outputPDF')
        with fitz.open(d.value.path(),filetype='pdf') as pdf:
            page=pdf[0];info=page.get_images()[0]
            ok('physical page and raster '+value,(page.rect.width,page.rect.height)==(w*72,h*72) and info[2:4]==(w*300,h*300))
        if w==2:ok('single strip selected','First strip' in p.inner_text('#outputNote'))
    pick('outputRotate','swap');pick('outputFit','fill')
    with p.expect_download() as d:tap('outputJPEG')
    with Image.open(d.value.path()) as image:
        ok('landscape JPEG density and crop',image.size==(1500,1050) and image.info['dpi']==(300,300))
    tap('outputClose')
    ok('master print unchanged',p.evaluate("$('sheet').width===1200&&$('sheet').height===1800"))
    ok('no script errors '+str(errors),not errors)
    b.close()
