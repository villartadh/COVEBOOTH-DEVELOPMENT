"""Exercise v1 parsing, cancellation and worker rollback in an isolated profile."""
import json, os, uuid
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready

def check(label, result):
    assert result, label
    print('PASS', label, flush=True)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv('CHROME'))
    p = b.new_page()
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(Path('Cove.html').resolve().as_uri())
    ready(p, '!!db')
    p.click('#library')
    ready(p, "$('page').textContent.includes('Page')")
    samples = json.loads(Path('Sample.json').read_text())['prints']
    rows = [dict(samples[i%3], id=str(uuid.uuid4())) for i in range(10)]
    rows[3]['prefs']['caption'] = 'Island "}", { 🌴 \\ }'
    def encode(items):
        return json.dumps(dict(version=1,prints=items),ensure_ascii=False,separators=(',',':')).encode()
    def count():
        return p.evaluate("""async()=>[await tx('prints','readonly',s=>s.count()),
            await tx('options','readonly',s=>s.count(IDBKeyRange.bound('card/','card/z')))]""")
    def upload(data, expected, target='archive'):
        p.set_input_files('#'+target,dict(name='copy.json',mimeType='application/json',buffer=data))
        ready(p,"!backupReading&&"+json.dumps(expected)+"!==''&&$('"+('msg' if target=='archive' else 'backupInfo')+"').textContent.includes("+json.dumps(expected)+")",15)
    data = encode(rows)
    check('fixture spans multiple chunks',len(data)>524288)
    for bad in [data[:-1],data+b'{}',data[:-2]+b',]}',encode(rows+[rows[0]]),encode(rows+[{}])]:
        p.evaluate("$('msg').textContent=''")
        upload(bad,'Invalid')
        check('malformed tail or duplicate leaves both stores empty',count()==[0,0])
    cancelled=p.evaluate("""async row=>{
      const f=new Blob([JSON.stringify({version:1,prints:Array.from({length:50},()=>({...row,id:crypto.randomUUID()}))})])
      const work=processBackup(f,true)
      $('cancelBackup').click()
      await work
      return !backupReading&&$('cancelBackup').hidden&&!$('restore').disabled&&$('backupInfo').textContent.includes('Cancelled')
    }""",rows[0])
    check('cancel before commit',cancelled and count()==[0,0])
    aborted=p.evaluate("""async row=>{
      const first={id:row.id,blob:new Blob([JSON.stringify(row)])}
      try{await mergeValidated([first,{id:'corrupt',blob:new Blob(['{'])}])}
      catch(e){return e.message.includes('Nothing imported')}
      return false
    }""",rows[0])
    check('worker failure rolls back earlier photo and card',aborted and count()==[0,0])
    p.evaluate("""()=>{
      const text=Blob.prototype.text
      Blob.prototype.text=function(){if(this.size>262144)throw Error('Whole file read');return text.call(this)}
    }""")
    upload(data,'Restore would add 10','checkFile')
    check('chunked inspection is read only',count()==[0,0])
    upload(data,'Restored 10')
    check('commit all photos and cards',count()==[10,10])
    check('escaped braces and Unicode survive',p.evaluate("id=>getPrint(id)",rows[3]['id'])==rows[3])
    upload(data,'Restored 0')
    check('retry keeps original records',count()==[10,10])
    upload(json.dumps(dict(prints=[rows[0]],version=1)).encode(),'skip 1','checkFile')
    check('legacy property order retained',count()==[10,10] and not errors)
    b.close()
