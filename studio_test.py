"""Operator redesign and simulated guest display matrix. No physical device claims."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready

def ok(label, result):
    assert result, label
    print('PASS', label, flush=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROME'), args=[
        '--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    errors=[]
    def page(scale):
        p=browser.new_page(device_scale_factor=scale,has_touch=True,reduced_motion='reduce')
        p.set_default_timeout(6000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto(Path('Cove.html').resolve().as_uri())
        ready(p,'!!db')
        return p
    p=page(1)
    def click(k):
        p.click('#'+k)
    click('navSettings')
    p.select_option('#appearance','dark')
    click('closeHelp')
    p.reload()
    ready(p,'!!db')
    ok('dark preference survives restart',p.input_value('#appearance')=='dark')
    click('createBooth')
    click('guideNext')
    ok('wizard rejects blank name',p.inner_text('#guideProblem'))
    p.fill('#guideName','Wedding')
    p.fill('#guideDate','2026-12-21')
    p.fill('#guideClient','Test client')
    click('guideNext')
    p.select_option('#guideDelay','0')
    click('guideNext')
    p.select_option('#guideLayout','strips')
    ok('paired strip preview',p.locator('#layoutMini span').count()==6)
    click('guideNext')
    p.select_option('#guideTheme','1')
    click('guideNext')
    click('guideNext')
    click('guideNext')
    p.wait_for_selector('#checkDialog')
    ok('wizard hands off to digital checks',p.input_value('#checkOutput')=='digital' and p.input_value('#layout')=='strips')
    ok('digital only hides paper confirmation',p.is_hidden('#paperLine'))
    click('closeChecks')
    click('navEvents')
    p.wait_for_selector('#setupPreview')
    ok('event thumbnail shows date','2026-12-21' in p.inner_text('#setupMeta'))
    click('archiveSetup')
    ready(p,"$('eventList').disabled")
    p.check('#showArchived')
    ready(p,"!$('eventList').disabled")
    click('archiveSetup')
    ready(p,"$('eventList').disabled")
    p.uncheck('#showArchived')
    ready(p,"!$('eventList').disabled")
    click('openEvent')
    ready(p,"!$('events').open")
    ok('archive and restore preserve details',p.input_value('#clientName')=='Test client' and p.input_value('#eventDate')=='2026-12-21')
    click('navGuest')
    for i in range(12):
        p.select_option('#starter',str(i))
        ok('cover preset '+str(i),p.evaluate("readBrand(JSON.stringify(brandDraft())).idle==='cover'"))
    p.select_option('#arrangement','corner')
    click('undoPlacement')
    click('redoPlacement')
    ok('placement redo',p.input_value('#arrangement')=='corner')
    click('cancelBrand')
    p.select_option('#layout','single')
    click('connect')
    ready(p,"$('live').readyState>=2")
    click('snap')
    p.wait_for_selector('#save')
    click('save')
    ready(p,'!busy&&!dirty')
    ok('client details excluded from saved print',p.evaluate("tx('prints','readonly',s=>s.getAll()).then(rows=>!('clientName' in rows[0].prefs))"))
    click('library')
    p.select_option('#galleryMode','session')
    p.wait_for_selector('#cards > h2')
    ok('session heading','Session 1' in p.inner_text('#cards > h2'))
    p.click('#cards img')
    ok('full photo preview',p.is_visible('#show') and p.get_attribute('#screen','src')==p.get_attribute('#cards img','src'))
    click('closeShow')
    p.select_option('#galleryMode','list')
    p.select_option('#thumbSize','160')
    p.locator('#cards button[aria-pressed]').click()
    p.wait_for_selector('#cards button[aria-pressed=true]')
    click('studio')
    ready(p,"$('nPhotos').textContent==='1'")
    click('library')
    click('onlyStars')
    p.wait_for_selector('#cards button[aria-pressed=true]')
    ok('favorite retained and thumbnail resized',p.locator('#cards img').bounding_box()['height']==160)
    p.close()
    sizes=[(1366,768),(1920,1080),(2560,1440),(3840,2160),(1080,1920),(1280,800),(800,1280)]
    for scale in [1,1.25,1.5]:
        p=page(scale)
        def matrix(stage):
            for w,h in sizes:
                p.set_viewport_size(dict(width=round(w/scale),height=round(h/scale)))
                p.wait_for_timeout(65)
                result=p.evaluate("""() => {
                  const root=document.documentElement
                  if(root.scrollWidth>innerWidth)return 'width '+root.scrollWidth
                  if(!guest)return ''
                  if(root.scrollHeight>innerHeight||document.body.scrollHeight>innerHeight)return 'height'
                  if($('stage').clientHeight<100||$('rail').checkVisibility())return 'stage or controls'
                  for(const b of document.querySelectorAll('header button,footer button,#welcomeCover')){
                    if(!b.checkVisibility())continue
                    const r=b.getBoundingClientRect()
                    if(r.left<0||r.right>innerWidth+1||r.top<0||r.bottom>innerHeight+1)return b.id
                  }
                  return ''
                }""")
                ok(f'{stage} {w}x{h} at {scale} {result}',not result)
        matrix('Studio')
        p.fill('#eventName','Wedding')
        p.select_option('#delay','0')
        click('navGuest')
        p.select_option('#starter','1')
        click('applyBrand')
        click('connect')
        ready(p,"$('live').readyState>=2")
        p.check('#frameLive')
        p.select_option('#redoLimit','1')
        click('quickPractice')
        p.fill('#code','654281')
        p.click('#pinForm .primary')
        p.wait_for_selector('#welcomeCover')
        matrix('Welcome')
        click('welcomeCover')
        matrix('Live')
        click('snap')
        p.wait_for_selector('#finish')
        matrix('Review')
        click('again')
        click('welcomeCover')
        click('snap')
        p.wait_for_selector('#finish')
        ok('one retake enforced '+str(scale),p.is_hidden('#again'))
        click('finish')
        ready(p,'!shots.length')
        ok('rehearsal private '+str(scale),p.evaluate("tx('prints','readonly',s=>s.count())")==0)
        p.close()
    ok('no script errors '+str(errors),not errors)
    browser.close()
