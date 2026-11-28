from pathlib import Path
from playwright.sync_api import sync_playwright
import json
p=Path(__file__).resolve().parent;checks=[]
def ck(n,v):
 assert v,n
 checks.append(n);print('PASS',n,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1600,'height':1200});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content((p/'index.html').read_text(),wait_until='load')
 ck('English default',page.locator('html').get_attribute('lang')=='en' and page.locator('h1').inner_text()=='Action Potential Simulator')
 page.evaluate('()=>{t=14.1;render();window.refR=r;window.refState=JSON.stringify([t,seek(r,t),r.peaks,$("speed").value,$("view").value,$("display").value,pending,playing]);}')
 page.locator('#languageSelect').select_option('es')
 ck('Spanish static UI',page.locator('h1').inner_text()=='Simulador del potencial de acción' and page.locator('#run').inner_text()=='Simular' and page.locator('#baselineNoise').evaluate('e=>e.parentElement.textContent.includes("Fluctuaciones del potencial basal")'))
 ck('Recording and cursor preserved',page.evaluate('()=>r===window.refR&&window.refState===JSON.stringify([t,seek(r,t),r.peaks,$("speed").value,$("view").value,$("display").value,pending,playing])'))
 ck('Spanish live readouts', 'cerrados' in page.locator('#navCounts').text_content() and 'Registro' in page.locator('#lessonResult').inner_text() and 'Corriente neta de la bomba' in page.locator('#currents').text_content())
 ck('Spanish technical assumptions', 'Ornstein–Uhlenbeck' in page.locator('.nav-explainer').text_content() and 'fracciones poblacionales' in page.locator('.nav-explainer').text_content())
 page.screenshot(path=str(p/'bilingual_es.png'),full_page=True)
 counts={}
 for key in ['rest','sub','single','train']:
  page.locator('[data-lesson='+key+']').click();counts[key]=page.evaluate('()=>r.peaks.length');ck('Spanish experiment '+key, page.locator('#lessonTitle').text_content()=='Observa' and 'Registro listo' in page.locator('#lessonResult').inner_text())
 ck('Expected spike counts in Spanish',list(counts.values())==[0,0,1,13])
 page.locator('[data-lesson=single]').click();page.locator('#inspectFirst').click();ck('Spanish AP inspection',page.evaluate('()=>t===r.t[r.peaks[0]]&&$("view").value==="focus"'))
 page.locator('#amp').evaluate('e=>{e.value=300;e.dispatchEvent(new Event("input",{bubbles:true}))}');ck('Spanish pending state', 'Parámetros modificados' in page.locator('#status').inner_text() and page.locator('#play').is_disabled())
 page.locator('#languageSelect').select_option('en');ck('English restored while pending',page.locator('#status').inner_text().startswith('Settings ready') and page.locator('#play').is_disabled() and page.locator('#lessonTitle').text_content()=='Free exploration')
 page.locator('[data-lesson=single]').click();page.locator('#play').click();page.locator('#languageSelect').select_option('es');ck('Language change preserves running playback',page.evaluate('()=>playing') and page.locator('#play').inner_text()=='Ⅱ Pausa');page.locator('#play').click()
 for w in [1600,1200,800,390,320]:
  page.set_viewport_size({'width':w,'height':1100});page.wait_for_timeout(75)
  ck('Spanish no page overflow '+str(w),page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+2'))
  vals=page.evaluate('''()=>[0,10,13,14.05,14.35,14.8,15,30,80].map(v=>{t=v;render();return document.querySelector('.molecular').getBoundingClientRect().height})''');ck('Spanish stable molecular height '+str(w),max(vals)-min(vals)<.1)
  if w==390:page.screenshot(path=str(p/'bilingual_es_mobile.png'),full_page=True)
 page.set_viewport_size({'width':1600,'height':1200});page.locator('#languageSelect').select_option('en');page.locator('[data-lesson=single]').click();page.screenshot(path=str(p/'bilingual_en.png'),full_page=True)
 ck('No runtime errors',not errors);b.close()
(p/'bilingual_test_results.json').write_text(json.dumps({'checks':checks,'counts':counts,'errors':errors},indent=2))
