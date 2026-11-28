from pathlib import Path
from playwright.sync_api import sync_playwright
import json
p=Path(__file__).resolve().parent;checks=[]
def ck(n,v):
 assert v,n
 checks.append(n);print('PASS',n,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1600,'height':1200});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content((p/'index.html').read_text(),wait_until='load')
 ck('Initial noise enabled and single AP',page.evaluate('()=>r.noise.sigma===15&&r.peaks.length===1'))
 ck('Pump bottom readout hidden, dashboard retained',page.locator('#mol5').evaluate('e=>getComputedStyle(e.parentElement).display')=='none' and 'Pump net' in page.locator('#currents').text_content() and 'Pump' not in page.locator('.molecular .legend').last.inner_text())
 ck('No warning text in source','Nonzero opening below icon resolution' not in (p/'index.html').read_text())
 page.locator('[data-lesson=rest]').click()
 ck('Rest auto zoom and complete trace',page.evaluate('() => $("baselineZoom").checked&&$("display").value==="review"&&r.peaks.length===0'))
 stats=page.evaluate('''()=>{const vs=r.y.filter((y,i)=>r.t[i]>=10).map(y=>y[0]),mean=vs.reduce((a,b)=>a+b,0)/vs.length;return {min:Math.min(...vs),max:Math.max(...vs),mean,sd:Math.sqrt(vs.reduce((a,b)=>a+(b-mean)**2,0)/vs.length),spikes:r.peaks.length}}''');print(stats,flush=True)
 ck('Noisy baseline has genuine fluctuations',.5<stats['sd']<2)
 page.locator('#plot').screenshot(path=str(p/'baseline_noise_zoom.png'))
 sig=page.evaluate('()=>JSON.stringify(r.y)')
 page.locator('#baselineNoise').uncheck();page.locator('[data-lesson=rest]').click();ck('Noise off restores flat deterministic rest',page.evaluate('()=>!r.noise&&Math.max(...r.y.map(y=>y[0]))-Math.min(...r.y.map(y=>y[0]))<1e-8'))
 page.locator('#baselineNoise').check();page.locator('[data-lesson=rest]').click();ck('Seed repeatability',page.evaluate('()=>JSON.stringify(r.y)')==sig)
 page.locator('#speed').select_option('2000');counts={}
 for key in ['sub','single','train']:
  page.locator('[data-lesson='+key+']').click();counts[key]=page.evaluate('()=>r.peaks.length');ck('Speed preserved '+key,page.locator('#speed').input_value()=='2000');ck('Full voltage range '+key,not page.locator('#baselineZoom').is_checked())
 print('counts',counts,flush=True);ck('Expected spike categories',counts['sub']==0 and counts['single']==1 and counts['train']>1)
 page.locator('[data-lesson=single]').click();page.locator('#inspectFirst').click();ck('AP inspection remains functional',page.evaluate('()=>t===r.t[r.peaks[0]]&&$("view").value==="focus"'))
 for w in [1600,1200,800,390,320]:
  page.set_viewport_size({'width':w,'height':1000});page.wait_for_timeout(50)
  vals=page.evaluate('''()=>[0,10,13,14.05,14.35,14.8,15,30,80].map(v=>{t=v;render();return document.querySelector('.molecular').getBoundingClientRect().height})''');ck('Stable molecular panel '+str(w),max(vals)-min(vals)<.1)
 ck('Warning elements always empty',page.evaluate('()=>["navLowOpen","kdLowOpen","mLowOpen"].every(x=>$(x).textContent==="")'))
 ck('No runtime errors',not errors)
 b.close()
(p/'educational_revision3_test_results.json').write_text(json.dumps({'checks':checks,'noisy_rest':stats,'spike_counts':counts,'errors':errors},indent=2))
