from pathlib import Path
from playwright.sync_api import sync_playwright
import json
p=Path(__file__).resolve().parent.parent; html=(p/'preview.html').read_text(); results={}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'],headless=True)
 for w,h,touch in [(1440,900,False),(390,844,True),(320,740,True),(768,1024,True),(1024,768,False),(844,390,True)]:
  page=b.new_page(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(html,wait_until='load',timeout=15000);page.locator('.opening-skip').click(timeout=5000);page.wait_for_timeout(1000)
  page.locator('#canvasReset').click();page.wait_for_timeout(100)
  assert page.locator('#brushPalette').is_visible();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),w
  pixels=lambda sel: page.locator(sel).evaluate("c=>{let d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,n=0,r=0,g=0,b=0;for(let i=0;i<d.length;i+=4){n+=d[i+3];r+=d[i]*d[i+3];g+=d[i+1]*d[i+3];b+=d[i+2]*d[i+3]}return [n/(d.length/4)/255,Math.round(r/Math.max(n,1)),Math.round(g/Math.max(n,1)),Math.round(b/Math.max(n,1))]}")
  paint=page.locator('#canvasPicture')
  def dab():
   paint.scroll_into_view_if_needed();page.wait_for_timeout(80)
   if touch:
    if page.locator('#canvasTouch').get_attribute('aria-pressed')!='true':page.locator('#canvasTouch').click()
    paint.tap(position={'x':int(paint.bounding_box()['width']*.55),'y':int(paint.bounding_box()['height']*.5)})
   else:
    box=paint.bounding_box();page.mouse.click(box['x']+box['width']*.55,box['y']+box['height']*.5)
   page.wait_for_timeout(100)
  shapes=[]; colors=[]
  for i in (range(5) if w in [1440,390] else [0,4]):
   page.locator('#canvasReset').click();page.locator('[data-medium=restore]').click();page.locator(f'[data-brush="{i}"]').click();assert page.locator(f'[data-brush="{i}"]').get_attribute('aria-pressed')=='true';dab();a=pixels('#canvasPaint')[0];assert a<.9998,(w,i,a);shapes.append(round(a,5));assert not page.locator('#canvasUndo').is_disabled();page.locator('#canvasUndo').click();page.wait_for_timeout(80);assert pixels('#canvasPaint')[0]>.9999
   page.locator('[data-medium=glaze]').click();dab();gl=pixels('#canvasGlaze');assert gl[0]>.00001,(w,i,gl);colors.append(gl[1:]);page.locator('#canvasReset').click();page.wait_for_timeout(80);assert pixels('#canvasGlaze')[0]==0
  assert len(set(shapes))==len(shapes),(w,shapes);assert len(set(map(tuple,colors)))==len(colors),(w,colors)
  page.locator('#canvasRange').fill('55');page.wait_for_timeout(100);assert .35<pixels('#canvasPaint')[0]<.55
  if w in (1440,390):page.locator('#living-canvas').screenshot(path=str(p/'qa'/f'brush-{w}.png'),timeout=10000)
  page.locator('[data-study="1"]').click();page.wait_for_timeout(400);assert page.locator('#seeingName').inner_text()=='The poetry of form.';assert page.locator('.seeing-main').get_attribute('src')==page.locator('[data-study="1"] img').get_attribute('src')
  page.locator('#seeingMacro').click();assert page.locator('#seeingStage').evaluate("e=>e.classList.contains('is-macro')");page.locator('#seeingX').fill('25');page.locator('#seeingY').fill('65');page.locator('#seeingLight').fill('90');assert page.locator('#seeingStage').evaluate("e=>e.style.getPropertyValue('--lx')")=='25%';assert page.locator('#seeingStage').evaluate("e=>e.style.getPropertyValue('--power')")=='0.9'
  if w in (1440,390):
   page.locator('#art-of-seeing').screenshot(path=str(p/'qa'/f'light-{w}.png'),timeout=10000)
   page.locator('#seeingTour').click();page.wait_for_timeout(3100);assert page.locator('#seeingIndex').inner_text()=='02 / 03';page.locator('#seeingTour').click();assert page.locator('#seeingTour').inner_text()=='▷ Light choreography';page.locator('#seeingReset').click();assert page.locator('#seeingIndex').inner_text()=='01 / 03'
   page.locator('.art-card').first.click();assert page.locator('#galleryDialog').evaluate('e=>e.open');page.keyboard.press('Escape')
  assert not errors,errors
  results[w]={'viewport':[w,h],'brush_mask_alpha':shapes,'glaze_rgb':colors,'undo_reset':True,'light_and_lens':True,'tour_and_gallery':'passed' if w in (1440,390) else 'not tested','no_overflow':True,'errors':errors};print(w,results[w],flush=True);page.close();(p/'qa'/'atelier-checks.json').write_text(json.dumps(results,indent=2))
 page=b.new_page(viewport={'width':390,'height':844},reduced_motion='reduce',has_touch=True,is_mobile=True);page.set_content(html,wait_until='load');assert not page.locator('.opening').count();page.locator('#seeingTour').click();assert page.locator('#seeingMacro').get_attribute('aria-pressed')=='true';page.locator('#canvasPlay').click();assert page.locator('#canvasRange').input_value()=='100';results['reduced_motion']='passed';page.close()
 page=b.new_page(viewport={'width':1440,'height':900},java_script_enabled=False);page.set_content(html,wait_until='load');assert page.locator('#canvasPortrait').is_visible();assert page.locator('.seeing-main').is_visible();assert not page.locator('#brushPalette').is_visible();assert not page.locator('.seeing-controls').is_visible();results['no_js']='passed';page.close();b.close()
(p/'qa'/'atelier-checks.json').write_text(json.dumps(results,indent=2))
