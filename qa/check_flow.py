from pathlib import Path
from playwright.sync_api import sync_playwright
import json
p=Path(__file__).resolve().parent.parent; html=(p/'preview.html').read_text(); results={}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'],headless=True)
 for w,h,touch in [(1440,900,False),(390,844,True),(320,740,True),(768,1024,True),(1024,768,False)]:
  page=b.new_page(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(html,wait_until='load',timeout=25000);page.locator('.opening-skip').click(timeout=7000);page.wait_for_timeout(1050)
  page.evaluate("document.documentElement.style.scrollBehavior='auto';document.querySelector('.chapter-stage').scrollIntoView({block:'center',behavior:'instant'})");page.mouse.move(1,1);page.wait_for_timeout(300)
  initial=page.locator('#chapterNo').inner_text(); y=page.evaluate('scrollY')
  if w in (1440,390):
   page.wait_for_timeout(5400);assert page.locator('#chapterNo').inner_text()!=initial,(w,initial,page.locator('#chapterNo').inner_text());assert abs(page.evaluate('scrollY')-y)<3,(w,y,page.evaluate('scrollY'))
   if w==1440:page.locator('[data-chapter="2"]').hover();assert page.locator('#chapterNo').inner_text()=='03 / 04';page.mouse.move(1,1)
   else:page.locator('[data-chapter="2"]').tap();assert page.locator('#chapterNo').inner_text()=='03 / 04'
   page.locator('#chapterAuto').click();before=page.locator('#chapterNo').inner_text();page.wait_for_timeout(4900);assert page.locator('#chapterNo').inner_text()==before;page.locator('#chapterAuto').click()
  reached=[]
  for i in range(page.locator('main section').count()):
   el=page.locator('main section').nth(i);el.evaluate("e=>e.scrollIntoView({block:'start',behavior:'instant'})");page.wait_for_timeout(60)
   assert el.evaluate('e=>{const r=e.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight&&getComputedStyle(e).visibility!=="hidden"&&getComputedStyle(e).display!=="none"}'),(w,i);reached.append(el.get_attribute('id') or el.get_attribute('class'))
  page.evaluate('window.scrollTo(0,document.documentElement.scrollHeight)');page.wait_for_timeout(150);assert page.locator('footer').evaluate('e=>e.getBoundingClientRect().bottom<=innerHeight+3'),w
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),w
  assert page.evaluate("getComputedStyle(document.body).overflowY!=='hidden' && !document.querySelector('main').inert"),w
  page.locator('#canvasReset').click();page.locator('#canvasRange').fill('60');assert page.locator('#canvasPercent').inner_text()=='60%'
  page.locator('[data-study="1"]').click();assert page.locator('#seeingName').inner_text()=='The poetry of form.'
  page.locator('.art-card').first.click();assert page.locator('#galleryDialog').evaluate('e=>e.open');page.keyboard.press('Escape');page.wait_for_timeout(80);assert not page.locator('#galleryDialog').evaluate('e=>e.open');assert page.evaluate("getComputedStyle(document.body).overflowY!=='hidden'")
  assert not errors,errors
  results[w]={'all_sections_reached':reached,'autoplay_and_pause':'passed' if w in (1440,390) else 'not timed','footer_reached':True,'canvas_gallery_lighting':True,'overflow':False,'errors':errors};print(w,results[w],flush=True);page.close();(p/'qa'/'flow-checks.json').write_text(json.dumps(results,indent=2))
 b.close()
