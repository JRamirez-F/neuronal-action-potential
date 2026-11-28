from pathlib import Path
from playwright.sync_api import sync_playwright
import json
p=Path(__file__).resolve().parent; checks=[]
def ck(n,v):
 assert v,n
 checks.append(n); print('PASS',n,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':1600,'height':1200}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content((p/'index.html').read_text(),wait_until='load')
 for lang in ('en','es'):
  page.locator('#languageSelect').select_option(lang)
  ck('Removed technical caption '+lang,not any(x in page.locator('body').inner_text() for x in ('Live RK4 solver','Cálculo RK4 en tiempo real')))
  svg=page.locator('svg.membrane').text_content()
  ck('Removed schematic caption '+lang,not any(x in svg for x in ('Illustrative · not to scale','Esquema · no a escala')))
  ck('Removed representative count suffixes '+lang,not any(x in svg for x in ('· 6 representative channels','· 6 canales representativos','· 4','· 2')))
  ck('Kept channel headings '+lang,all(x in svg for x in (('Naᵥ','Kᵥ delayed rectifier','M-type Kᵥ','K⁺ leak') if lang=='en' else ('Naᵥ','Kᵥ rectificador tardío','Kᵥ tipo M','Fuga de K⁺'))))
 page.locator('#dashboard summary').click(); p1=page.locator('#play');p2=page.locator('#dashboardPlay')
 ck('Dashboard control visible and accessible',p2.is_visible() and p2.get_attribute('aria-label')=='Reproducir registro en el panel científico')
 page.locator('#speed').select_option('4000');page.evaluate('()=>{window.refR=r;window.refT=t}')
 p2.focus();page.keyboard.press('Space');page.wait_for_timeout(180)
 ck('Keyboard starts same recording',page.evaluate('()=>playing&&r===window.refR&&t>window.refT'))
 ck('Both buttons show Spanish pause',p1.inner_text()==p2.inner_text()=='Ⅱ Pausa')
 page.locator('#languageSelect').select_option('en');ck('Language switch while playing',page.evaluate('()=>playing') and p2.inner_text()==p1.inner_text()=='Ⅱ Pause' and p2.get_attribute('aria-label')=='Pause recording in scientific dashboard')
 p1.click();ck('Main control pauses both',not page.evaluate('()=>playing') and p2.inner_text()==p1.inner_text()=='▶ Play')
 p2.click();p2.click();ck('Dashboard toggles both',not page.evaluate('()=>playing') and p2.inner_text()==p1.inner_text()=='▶ Play')
 page.evaluate('()=>{t=windowRange()[1]-.0001;playState(true);render()}');page.wait_for_timeout(150);ck('Automatic end synchronizes',not page.evaluate('()=>playing') and p2.inner_text()=='▶ Play')
 page.locator('#amp').evaluate('e=>{e.value=300;e.dispatchEvent(new Event("input",{bubbles:true}))}');ck('Pending disables both',p1.is_disabled() and p2.is_disabled())
 page.locator('#run').click();ck('Run enables both',p1.is_enabled() and p2.is_enabled() and p2.inner_text()==p1.inner_text())
 page.locator('[data-lesson=single]').click();page.locator('#languageSelect').select_option('es');page.locator('#dashboard').evaluate('e=>e.open=true');page.screenshot(path=str(p/'final_dashboard_es.png'),full_page=True)
 page.set_viewport_size({'width':390,'height':1000});page.wait_for_timeout(100);ck('Mobile dashboard no overflow',page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+2') and p2.is_visible());page.screenshot(path=str(p/'final_dashboard_es_mobile.png'),full_page=True)
 ck('No runtime errors',not errors);b.close()
(p/'final_ui_test_results.json').write_text(json.dumps({'checks':checks,'errors':errors},indent=2))
