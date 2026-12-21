"""Check the supervised guest guard in one disposable persistent Chromium profile."""
import os, tempfile, json
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import ready

def check(label, condition):
    assert condition, label
    print('PASS', label, flush=True)

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    app=Path(tmp)/'Cove.html'
    app.write_bytes(Path('Cove.html').read_bytes())
    errors=[]
    def launch():
        return pw.chromium.launch_persistent_context(str(Path(tmp)/'profile'),
            executable_path=os.getenv('CHROME'),args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    def tab(locked=False):
        p=ctx.new_page()
        p.set_default_timeout(8000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto(app.as_uri())
        ready(p,'restoring' if locked else '!!db')
        return p
    def pin(p,code='621804'):
        p.fill('#code',code)
        p.click('#pinForm .primary')
        ready(p,'!checkingPIN')
    def start(p):
        p.fill('#eventName','Private fixture')
        p.click('#connect')
        ready(p,'!!stream&&!busy')
        p.click('#guest')
        pin(p)
        ready(p,'guest')
    ctx=launch()
    owner=tab()
    peer=tab()
    peer.fill('#eventName','Preserve this draft')
    owner.bring_to_front()
    start(owner)
    marker=owner.evaluate('localStorage.getItem(guardKey)')
    check('persistent verifier has no names or raw PIN',set(json.loads(marker))=={'hash','salt'} and 'Private fixture' not in marker and '621804' not in marker)
    peer.wait_for_selector('#pin')
    check('existing Studio is covered',peer.is_hidden('#library') and peer.is_hidden('#connect'))
    new=tab(True)
    check('fresh tab defers database and camera',new.evaluate('!db&&!stream') and new.is_hidden('#library'))
    new.keyboard.press('Escape')
    check('escape cannot open Studio',new.is_visible('#pin') and new.is_hidden('#cancelPin'))
    pin(new,'9843')
    check('wrong PIN rejected',new.evaluate('restoring&&!db') and 'Check the PIN' in new.inner_text('#codeError'))
    pin(new)
    check('second tab cannot release active owner',new.evaluate('restoring&&!db') and 'active booth' in new.inner_text('#codeError'))
    owner.bring_to_front()
    new.evaluate("sessionStorage.setItem(guardKey,localStorage.getItem(guardKey))")
    owner.click('#leave')
    pin(owner)
    ready(peer,'!restoring')
    ready(new,'!!db')
    check('inherited marker cleared on authorized exit',new.evaluate('!sessionStorage.getItem(guardKey)&&!restoring'))
    check('authorized exit restores peers and preserves draft',peer.input_value('#eventName')=='Preserve this draft' and peer.is_visible('#connect'))
    start(owner)
    ctx.close()
    ctx=launch()
    recovered=tab(True)
    check('restart needs PIN without session storage',recovered.evaluate('!db&&!stream&&!sessionStorage.getItem(guardKey)'))
    pin(recovered,'1234')
    check('restart rejects wrong PIN',recovered.evaluate('restoring&&!db'))
    pin(recovered)
    ready(recovered,'!!db')
    check('correct PIN recovers Studio and clears marker',recovered.evaluate('!localStorage.getItem(guardKey)&&!guest&&!stream'))
    ctx.close()
    ctx=launch()
    clean=tab()
    check('next restart opens Studio normally',clean.is_hidden('#pin') and clean.is_visible('#library'))
    clean.evaluate("""()=>{
      const set=Storage.prototype.setItem
      Storage.prototype.setItem=function(k,v){
       if(this===localStorage&&k===guardKey)throw Error('denied')
       return set.call(this,k,v)
      }
    }""")
    clean.fill('#eventName','Demo')
    clean.click('#connect')
    ready(clean,'!!stream&&!busy')
    clean.click('#guest')
    pin(clean)
    check('failed persistent write rolls back session marker',clean.evaluate('!guest&&!sessionStorage.getItem(guardKey)&&!localStorage.getItem(guardKey)'))
    check('no page exceptions',not errors)
    ctx.close()
