"""Synthetic local-day, migration, dashboard and export checks."""
from pathlib import Path
import os,csv,json,io,subprocess
from playwright.sync_api import sync_playwright
from browser_wait import ready
def ok(name,test):
 assert test,name
 print('PASS',name,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'))
 p=b.new_page(timezone_id='Asia/Manila',viewport=dict(width=1366,height=960),bypass_csp=True)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_default_timeout(7000)
 p.goto(Path('Cove.html').resolve().as_uri());ready(p,'!!db')
 def click(k):p.click('#'+k)
 def choose(k,v):p.select_option('#'+k,v)
 def total():return p.evaluate('reportResult.total')
 def refresh():click('refreshReport');ready(p,"!$('reportFilters').inert")
 def export(key='exportReport'):
  with p.expect_download() as dl:click(key)
  return dl.value.path().read_text(encoding='utf-8-sig')
 click('library');click('analytics');ready(p,"!$('reportFilters').inert")
 ok('empty state prevents blank report',p.is_disabled('#exportReport') and 'No activity' in p.inner_text('#reportStatus'))
 sample=json.loads(Path('Sample.json').read_text())['prints'][0]
 p.evaluate("""async original=>{
  const data=[]
  for(let i=1;i<=9;i++)for(let j=0;j<i;j++){
   const date='2026-12-0'+i+'T02:00:00.000Z'
   data.push({...original,id:crypto.randomUUID(),date,session:j===0?'repeat':crypto.randomUUID(),prefs:{...original.prefs,eventName:i===1?' Camotes ':'CAMOTES'}})
  }
  const midnight='2026-12-09T16:00:00.000Z'
  data.push({...original,id:crypto.randomUUID(),date:midnight,session:null,prefs:{...original.prefs,eventName:'=Private, "Test"'}})
  const ledger={name:'Camotes',jobs:[{date:data[0].date,requested:5,actual:3},{date:data[1].date,requested:4,actual:null},{date:data[2].date,requested:2,actual:0}]}
  await archiveTransaction('readwrite',(s,o)=>{
   for(const row of data){s.add(row);const card=cardOf(row);delete card.session;o.put(card,catalogKey(row.id))}
   o.put(ledger,printKey('Camotes'))
   o.put({name:'Print only',jobs:[{date:midnight,requested:1,actual:1}]},printKey('Print only'))
   const states=['received','queued','failed','prepared','received']
   states.forEach((state,i)=>o.put({id:data[i].id,name:'Camotes',consent:data[i].date,state},deliveryKey(data[i].id)))
   o.put({id:'missing',name:'Other',consent:midnight,state:'received'},deliveryKey('missing'))
  })
  window.gets=0;const get=IDBObjectStore.prototype.get
  IDBObjectStore.prototype.get=function(...args){if(this.name==='prints')gets++;return get.apply(this,args)}
 }""",sample)
 refresh()
 ok('legacy summaries enriched on demand',p.evaluate('gets===46'))
 refresh();ok('repeat report avoids full photos',p.evaluate('gets===46'))
 t=total()
 ok('repeat session counted once',t['sessions']==37 and t['photos']==46 and t['unknown']==1)
 ok('partial and cancelled sheets',t['requested']==12 and t['printed']==4 and t['pending']==4 and t['unused']==4)
 ok('delivery breakdown excludes orphan',t['tracked']==5 and t['received']==2 and t['failed']==1 and t['queued']==1 and t['prepared']==1)
 ok('receipt rate denominator','40.0%' in p.inner_text('#reportStats'))
 ok('case variants combined and print-only included',p.locator('#reportEvent option').count()==4)
 ok('Manila midnight uses following day',p.evaluate("reportResult.days[0].day==='2026-12-10'&&reportResult.days[0].photos===1"))
 ok('seven day chart window',p.locator('#activityChart button').count()==7)
 click('olderReport');ok('older days on next page',p.locator('#activityChart button').count()==3 and p.is_disabled('#olderReport'))
 click('newerReport');choose('reportMetric','printed')
 ok('metric redraw',p.locator('#activityChart button b').first.inner_text()=='1')
 p.locator('#activityChart button').first.click()
 ok('day drilldown',total()['printed']==1 and total()['photos']==1 and p.input_value('#reportFrom')==p.input_value('#reportTo'))
 ok('no tracked deliveries has no rate','—' in p.inner_text('#reportStats'))
 click('allReport')
 text=export();rows=list(csv.DictReader(io.StringIO(text)))
 ok('CSV total plus three events and ten days',len(rows)==14 and rows[0]['KnownSessions']=='37' and rows[0]['ReceiptRate']=='40.0%')
 ok('CSV formula and comma protection',any(r['Event']==chr(39)+'=Private, "Test"' for r in rows))
 ok('CSV contains no session, image or print identifiers','repeat' not in text and 'data:image' not in text and sample['id'] not in text)
 daily=list(csv.DictReader(io.StringIO(export('exportDaily'))))
 ok('daily totals reconcile with summary',all(sum(int(d[k]) for d in daily)==int(rows[0][k]) for k in ['SavedPhotos','ConfirmedSheets','PendingSheets','Tracked','Received']))
 ok('daily split separates simultaneous events',len(daily)>10 and all(r['From']==r['Through'] for r in daily))
 ok('daily formula protection',any(r['Event'].startswith(chr(39)+'=') for r in daily))
 choose('reportEvent','event/camotes')
 ok('event filter changes totals',total()['photos']==45 and total()['printed']==3)
 p.screenshot(path='evidence/dashboard.png')
 axe=subprocess.check_output(['node','-p',"require.resolve('axe-core/axe.min.js')"],text=True).strip()
 p.add_script_tag(path=axe)
 violations=p.evaluate("""async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>[v.id,v.nodes.slice(0,3).map(n=>n.target)])""")
 ok('populated dashboard accessibility '+str(violations),not violations)
 p.set_viewport_size(dict(width=375,height=740))
 ok('phone content fits',p.evaluate("$('dashboard').scrollWidth<=$('dashboard').clientWidth"))
 p.fill('#reportFrom','2026-12-02');p.fill('#reportTo','2026-12-03')
 ok('inclusive endpoints',total()['photos']==5 and total()['sessions']==4)
 selected=list(csv.DictReader(io.StringIO(export())))
 ok('filtered CSV',len(selected)==4 and selected[0]['SavedPhotos']=='5' and selected[0]['From']=='2026-12-02')
 filtered=list(csv.DictReader(io.StringIO(export('exportDaily'))))
 ok('daily respects event and dates',len(filtered)==2 and all(r['Event'].lower()=='camotes' for r in filtered) and [r['SavedPhotos'] for r in filtered]==['3','2'])
 p.fill('#reportFrom','2026-12-04')
 ok('invalid date blocks daily export',p.is_disabled('#exportDaily'))
 ok('reversed range clears results',p.is_disabled('#exportReport') and p.is_hidden('#reportContent'))
 click('weekReport');ok('last seven includes today',p.evaluate("""$('reportTo').value===localDay(new Date())&&Date.parse($('reportTo').value)-Date.parse($('reportFrom').value)===6*86400000"""))
 click('todayReport');ok('today equal endpoints',p.input_value('#reportFrom')==p.input_value('#reportTo'))
 click('allReport');choose('reportEvent','event/print only')
 ok('ledger-only event supported',total()['photos']==0 and total()['printed']==1)
 p.evaluate("tx('options','readwrite',s=>s.delete(printKey('Print only')))")
 refresh();ok('removed event never widens selection',p.input_value('#reportEvent')=='event/print only' and p.is_disabled('#exportReport'))
 click('closeReport');ready(p,'!reportRows.length&&!reportResult')
 ok('close clears rows and event labels',p.locator('#reportEvent option').count()==1)
 ok('no page exceptions '+str(errors),not errors)
 b.close()
