"""Exercise multipart gallery delivery with synthetic photos only."""
import base64, json, os, zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready

def check(label, result):
    assert result, label
    print('PASS', label, flush=True)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv('CHROME'))
    p = b.new_page()
    errors, downloads = [], []
    p.on('pageerror', lambda exc: errors.append(str(exc)))
    p.on('download', lambda dl: downloads.append(dl))
    p.goto(Path('Cove.html').resolve().as_uri())
    ready(p, '!!db')
    rows = json.loads(Path('Sample.json').read_text())['prints']
    images = [base64.b64decode(r['image'].split(',')[1]) for r in rows]
    p.evaluate("""async rows=>{
      for(let n=0;n<1002;n+=50)await archiveTransaction('readwrite',(s,o)=>{
       for(let i=n;i<Math.min(n+50,1002);i++){
        const r=rows[i%rows.length]
        insertPrint(s,o,{...r,id:crypto.randomUUID(),date:new Date(1700000000000+i*1000).toISOString(),
                         prefs:{...r.prefs,eventName:i===1001?'Other':'Island'}})
       }
      })
    }""", rows)
    p.click('#library')
    ready(p,'records.length===1002')
    p.click('#jpegParts')
    check('mixed events refused', not p.is_visible('#parts') and 'Choose one event' in p.inner_text('#msg'))
    p.fill('#search','Island')
    p.select_option('#gallerySort','old')
    p.click('#jpegZip')
    check('large event directed to parts','Split JPEGs' in p.inner_text('#msg'))
    check('accounts for ZIP overhead',p.evaluate("""()=>{
     const a={name:'a',size:24999911}
     return splitJpegs([a,a])[0].size===50000000&&splitJpegs([a,{...a,size:a.size+1}]).length===2
    }"""))
    p.click('#jpegParts')
    p.keyboard.press('Escape')
    check('cancel plan',p.evaluate('!exporting&&!partSession') and not downloads)
    p.click('#jpegParts')
    ready(p,"$('partList').children.length===11",60)
    check('1001 records in 11 parts','1001–1001' in p.inner_text('#partList'))
    def fetch(index):
        with p.expect_download() as dl:
            p.get_by_role('button',name='Download part '+str(index),exact=True).click()
        return dl.value
    for index in (1,11):
        dl = fetch(index)
        with zipfile.ZipFile(dl.path()) as z:
            ids = range(1,101) if index==1 else [1001]
            names = [f'Cove-{i:04d}.jpg' for i in ids]
            check('ZIP order and integrity '+str(index),z.testzip() is None and z.namelist()==names)
            check('byte exact '+str(index),all(z.read(name)==images[(i-1)%len(images)] for i,name in zip(ids,names)))
    check('repeat last part',fetch(11).path().read_bytes()==dl.path().read_bytes() and '2 of 11' in p.inner_text('#partStatus'))
    p.evaluate("""async image=>{
     const r=await getPrint(filtered()[0].id)
     await tx('prints','readwrite',s=>s.put({...r,image}))
    }""",rows[1]['image'])
    p.get_by_role('button',name='Download part 1',exact=True).click()
    ready(p,"$('partStatus').textContent.includes('Photo changed')")
    check('stale JPEG refused',len(downloads)==3)
    p.set_viewport_size({'width':375,'height':720})
    check('phone width fits',p.evaluate("$('parts').scrollWidth<=$('parts').clientWidth"))
    p.click('#closeParts')
    check('session released without errors',not errors and p.evaluate("!partSession&&!exporting&&!$('partList').children.length"))
    b.close()
