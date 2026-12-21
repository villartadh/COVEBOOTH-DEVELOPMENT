"""Crash only a disposable Chromium profile during and after a photo restore."""
import json, os, tempfile, uuid, subprocess, time, atexit
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready

def check(label, value):
    assert value, label
    print('PASS', label, flush=True)

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    root = Path(tmp)
    app = root / 'Cove.html'
    profile = root / 'profile'
    source = Path('Cove.html').read_text()
    # Widen the crash window in this private test copy only. The transaction
    # has already processed 25 rows when the worker emits this message.
    marker = 'if(i%25===0)postMessage({progress:i})'
    assert source.count(marker)==1
    app.write_text(source.replace(marker, marker + """
      if(i===25){const end=performance.now()+15000;while(performance.now()<end){}}
    """))
    sample = json.loads(Path('Sample.json').read_text())['prints']
    rows = [dict(sample[i%3],id=str(uuid.uuid4())) for i in range(36)]
    path = root / 'private-fixture.json'
    path.write_text(json.dumps(dict(version=1,prints=rows),separators=(',',':')))

    processes=[]
    def cleanup():
        for process in processes:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=10)
    atexit.register(cleanup)

    def launch():
        port_file=profile/'DevToolsActivePort'
        port_file.unlink(missing_ok=True)
        exe=os.getenv('CHROME') or pw.chromium.executable_path
        process=subprocess.Popen([exe,'--headless','--no-sandbox','--disable-dev-shm-usage',
                                  '--no-first-run','--disable-background-networking',
                                  '--remote-debugging-address=127.0.0.1','--remote-debugging-port=0',
                                  '--user-data-dir='+str(profile),'about:blank'],
                                  stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        processes.append(process)
        deadline=time.monotonic()+15
        while time.monotonic()<deadline and process.poll() is None:
            if port_file.exists() and len(port_file.read_text().splitlines())>=2:
                break
            time.sleep(.05)
        port,endpoint=port_file.read_text().splitlines()[:2]
        browser=pw.chromium.connect_over_cdp('ws://127.0.0.1:'+port+endpoint,timeout=10000)
        page=browser.contexts[0].new_page()
        page.goto(app.as_uri())
        ready(page,'!!db')
        return process,page

    def crash(process):
        assert process.poll() is None
        process.kill()
        check('isolated browser process terminated',process.wait(timeout=10)!=0)

    def state(page):
        return page.evaluate("""async()=>({
          prints:await tx('prints','readonly',s=>s.getAll()),
          cards:await tx('options','readonly',s=>s.getAll(IDBKeyRange.bound('card/','card/z'))),
          receipt:await tx('options','readonly',s=>s.get(receiptKey))
        })""")

    ctx,p=launch()
    p.evaluate("r=>archiveTransaction('readwrite',(s,o)=>insertPrint(s,o,r))",sample[0])
    p.click('#library')
    ready(p,"$('page').textContent.includes('Page')")
    check('no initial receipt',p.is_hidden('#restoreReceipt'))
    p.set_input_files('#archive',path)
    ready(p,"$('backupInfo').textContent.includes('25 / 36')",20)
    crash(ctx)
    app.write_text(source)
    ctx,p=launch()
    s=state(p)
    check('original photo unchanged and no partial imports',s['prints']==[sample[0]])
    check('no orphan summaries before opening Gallery',[c['id'] for c in s['cards']]==[sample[0]['id']])
    check('only anonymous attempt metadata persists',set(s['receipt'])=={'id','total','started'} and s['receipt']['total']==36)
    p.click('#library')
    ready(p,"$('restoreReceipt').textContent.includes('No completion recorded')")
    check('recovery advice visible','Check backup' in p.inner_text('#restoreReceipt'))
    p.set_input_files('#checkFile',path)
    ready(p,"$('backupInfo').textContent.includes('add 36')",15)
    check('inspection preserves receipt',state(p)['receipt']==s['receipt'])
    p.set_input_files('#archive',path)
    ready(p,"$('msg').textContent.includes('Restored 36')",15)
    crash(ctx)
    ctx,p=launch()
    final=state(p)
    expected=sorted([sample[0]]+rows,key=lambda r:r['id'])
    check('committed photos survive second crash',final['prints']==expected)
    check('all matching cards persisted',[c['id'] for c in final['cards']]==[r['id'] for r in expected])
    receipt=final['receipt']
    check('completion metadata and counts',set(receipt)=={'id','total','started','finished','added'} and receipt['added']==receipt['total']==36)
    p.click('#library')
    ready(p,"$('restoreReceipt').textContent.includes('36 added, 0 skipped')")
    p.set_input_files('#archive',path)
    ready(p,"$('restoreReceipt').textContent.includes('0 added, 36 skipped')",15)
    check('repeat restore skips every duplicate',state(p)['prints']==expected)
    p.context.browser.close()
    cleanup()
