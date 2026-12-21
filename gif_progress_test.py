"""Compare GIF bytes and event-loop activity on deterministic high-entropy frames."""
import os,tempfile
from pathlib import Path
from ci_fixture import fixture
from playwright.sync_api import sync_playwright
from browser_wait import ready
def ok(name,result):
 assert result,name
 print('PASS',name,flush=True)
with tempfile.TemporaryDirectory() as root,sync_playwright() as pw:
 d=Path(root)
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 errors=[]
 def booth(path):
  page=b.new_page(viewport=dict(width=1280,height=800))
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_default_timeout(10000)
  page.goto(path.resolve().as_uri());ready(page,'!!db')
  page.click('#gifTools summary')
  page.select_option('#layout','grid');page.select_option('#gifSize','large');page.select_option('#gifOrder','bounce')
  page.evaluate("""async()=>{
   let seed=23
   for(let i=0;i<4;i++){
    const c=document.createElement('canvas');c.width=960;c.height=720
    const ctx=c.getContext('2d'),image=ctx.createImageData(960,720)
    const pixels=new Uint32Array(image.data.buffer)
    for(let j=0;j<pixels.length;j++){
     seed=(Math.imul(seed,1664525)+1013904223)>>>0
     pixels[j]=0xff000000|(seed>>>8)
    }
    ctx.putImageData(image,0,0);shots.push(await createImageBitmap(c))
   }
   draw();window.nativeWorker=Worker;window.original=shots.slice()
   window.sample=async()=>{
    let pulses=0,start=performance.now()
    const clock=setInterval(()=>pulses++,10)
    const blob=await animation(ordered(shots),60)
    clearInterval(clock)
    const elapsed=Math.round(performance.now()-start)
    download('probe.gif',blob)
    return [elapsed,pulses]
   }
  }""")
  return page
 def probe(label):
  with p.expect_download() as dl:
   elapsed,count=p.evaluate('sample()')
  print(label,elapsed,'ms,',count,'timer callbacks during encoding',flush=True)
  return dl.value.path().read_bytes(),count
 old=d/'previous.html';old.write_bytes(fixture('v0.24.0-eng.1'))
 p=booth(old);baseline,_=probe('0.24.0');p.close()
 p=booth(Path('Cove.html'))
 p.evaluate("""()=>{
  window.posts=0;window.closedWorkers=0
  window.Worker=class extends nativeWorker{
   postMessage(...args){posts++;super.postMessage(...args)}
   terminate(){closedWorkers++;super.terminate()}
  }
 }""")
 current,count=probe('0.47.0 worker')
 ok('identical 960 by 720 return loop',current==baseline)
 ok('event loop runs during export',count>0)
 ok('four unique frames compressed once',p.evaluate('posts===4&&closedWorkers===1'))
 p.evaluate("void (window.Worker=class {postMessage(){} terminate(){closedWorkers++}})")
 downloaded=[];p.on('download',lambda d:downloaded.append(d))
 p.click('#gif')
 ok('progress counts distinct photos',p.evaluate("$('encoding').open&&$('encodeProgress').max===4"))
 p.screenshot(path='evidence/gif-progress.png')
 p.click('#cancelEncoding');ready(p,'!busy&&!encodingJob')
 ok('cancel stops pending job without download',not downloaded and p.evaluate("closedWorkers===2&&!$('encoding').open"))
 ok('cancel retains originals',p.evaluate("dirty&&original.every((x,i)=>shots[i]===x&&x.width===960)"))
 p.click('#previewGif');p.keyboard.press('Escape');ready(p,'!busy&&!encodingJob')
 ok('escape skips preview',p.evaluate("!bounceURL&&!$('loopDialog').open"))
 p.evaluate("void (window.Worker=class {constructor(){throw Error('Unavailable')}})")
 fallback,count=probe('0.47.0 local fallback')
 ok('local encoder yields',count>0)
 ok('local output unchanged',fallback==baseline)
 p.evaluate("void (window.Worker=class {postMessage(){this.onerror(new Event('error'))} terminate(){}})")
 retry,_=probe('0.47.0 worker error')
 ok('failed worker recovers identical bytes',retry==baseline)
 p.evaluate("void (window.Worker=nativeWorker)")
 p.click('#previewGif');ready(p,"$('loopDialog').open&&!busy")
 ok('retry after cancellation',p.evaluate("!!bounceURL&&!encodingJob"))
 p.click('#closeLoop');ready(p,'!bounceURL')
 p.on('dialog',lambda dialog:dialog.accept())
 p.click('#clear');p.click('#connect')
 p.evaluate("void (window.Worker=class {postMessage(){} terminate(){}})")
 p.click('#bounce');p.wait_for_selector('#encoding');p.click('#cancelEncoding');ready(p,'!busy')
 ok('cancel burst compression leaves camera available',p.evaluate("!!stream&&!bounceURL&&!$('loopDialog').open&&!encodingJob"))
 ok('no browser errors '+str(errors),not errors)
 b.close()
