from pathlib import Path
import json
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parent;checks=[];results=[]
def ck(n,v):
 assert v,n
 checks.append(n);print('PASS',n,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1600,'height':1100});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content((p/'index.html').read_text(),wait_until='load')
 ck('Default single AP',page.evaluate('()=>r.peaks.length===1'))
 page.locator('#speed').select_option('4000');page.locator('[data-lesson=pair]').click()
 ck('Pair controls visible',page.locator('#pairSettings').is_visible() and page.locator('#pairMode').get_attribute('aria-pressed')=='true')
 ck('Default two pulses and playback speed',page.evaluate('()=>JSON.stringify(r.pulses)==="[[10,11,2000],[21,22,2000]]"&&$("speed").value==="4000"&&r.peaks.length===2'))
 ck('Pair summary present',page.locator('#pairResult').is_visible() and 'availability' in page.locator('#pairResult').inner_text())
 page.locator('#baselineNoise').uncheck()
 def run(gap,amp=2000,dur=1):
  page.evaluate('''([gap,amp,dur])=>{for(const [id,v] of [['pairGap',gap],['amp',amp],['dur',dur]]){$(id).value=v;$(id).dispatchEvent(new Event('input',{bubbles:true}))} $('run').click();playState(false);$('display').value='review';render()}''',[gap,amp,dur]);
  result=page.evaluate('()=>({gap:r.pair.gap,a:r.pair.a,d:r.pair.d,peaks:r.peaks.map(i=>[r.t[i],r.y[i][0]]),h:1-seek(r,r.pair.start).states[2]})');results.append(result);print(result,flush=True);return result
 early=run(1.5,4000);mid=run(5,1200);later=run(5,2000);late=run(100,2000);weak=run(100,1200);relative=run(5,1600);recovered=run(100,1600);zero=run(10,0)
 ck('Short gap strong test lacks second peak',len(early['peaks'])==1)
 ck('Intermediate weak fails strong succeeds',len(mid['peaks'])==1 and len(later['peaks'])==2)
 ck('Long gap strong test succeeds',len(late['peaks'])==2)
 ck('Same 1600 pA test fails early and succeeds later',len(relative['peaks'])==1 and len(recovered['peaks'])==2)
 ck('Zero test amplitude yields single AP',len(zero['peaks'])==1)
 ck('Availability recovers',early['h']<later['h']<late['h'])
 run(10)
 page.evaluate('()=>{window.ref=r;window.oldT=t}');page.locator('#languageSelect').select_option('es')
 ck('Spanish pair labels', 'Pulsos pareados' in page.locator('#pairMode').inner_text() and 'Disponibilidad' in page.locator('#pairResult').inner_text())
 ck('Switch language preserves recording and cursor',page.evaluate('()=>r===window.ref&&t===window.oldT'))
 page.locator('#pairGap').evaluate('e=>{e.value=2;e.dispatchEvent(new Event("input",{bubbles:true}))}')
 ck('Pending retains previous gap',page.locator('#play').is_disabled() and page.evaluate('()=>r.pair.gap===10') and '10 ms' in page.locator('#recordedStimulus').inner_text())
 page.locator('#run').click();page.evaluate('()=>{playState(false);$("display").value="review";t=r.pair.start;render()}')
 ck('Regenerate uses new gap',page.evaluate('()=>r.pair.gap===2&&r.pulses[1][0]===13&&!pending'))
 page.locator('[data-lesson=pair]').click();page.evaluate('()=>{playState(false);$("display").value="review";t=r.pair.start;render()}')
 page.screenshot(path=str(p/'paired_pulse_es.png'),full_page=True)
 page.locator('#languageSelect').select_option('en');page.screenshot(path=str(p/'paired_pulse_en.png'),full_page=True)
 for w in [1600,800,390,320]:
  page.set_viewport_size({'width':w,'height':1100});page.wait_for_timeout(60);ck('No page overflow '+str(w),page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+2'))
  if w==390:page.screenshot(path=str(p/'paired_pulse_mobile.png'),full_page=True)
 page.set_viewport_size({'width':1600,'height':1100});page.locator('#dashboard').evaluate('e=>e.open=true');page.locator('#dashboardPlay').click();ck('Scientific playback controls paired recording',page.evaluate('()=>playing'));page.locator('#dashboardPlay').click()
 page.locator('#baselineNoise').check()
 counts=[]
 for key in ['rest','sub','single','train']:
  page.locator('[data-lesson='+key+']').click();counts.append(page.evaluate('()=>r.peaks.length'))
 ck('Original guided experiments unchanged',counts==[0,0,1,13])
 ck('Pair controls hidden when leaving',not page.locator('#pairSettings').is_visible() and not page.locator('#pairResult').is_visible())
 ck('No runtime errors',not errors);b.close()
(p/'paired_pulse_test_results.json').write_text(json.dumps({'checks':checks,'protocols':results,'original_counts':counts,'errors':errors},indent=2))
