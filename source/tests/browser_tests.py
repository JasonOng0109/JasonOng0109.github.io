import sys, subprocess, time, json
from playwright.sync_api import sync_playwright
PORT=8766; BASE=f'http://localhost:{PORT}/'
srv=subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'--directory',str(__import__('pathlib').Path(__file__).resolve().parents[1]/'out')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
AXE=open(__import__('pathlib').Path(__file__).parent/'node_modules/axe-core/axe.min.js').read()
PAGES=['','work/','work/fraud-detection/','work/llm-repeated-evidence/','work/weed-classification/','work/breast-cancer-progression/','work/chest-xray-attribution/','internship/','internship/what-a-camera-sees/','internship/timestamps-not-index/','internship/reading-a-spectrogram/','internship/frame-rate-and-hrv/','internship/heart-rate-right-hrv-wrong/','internship/pooling-datasets/']
fails=[]
def ok(cond,msg):
    print(('PASS ' if cond else 'FAIL ')+msg)
    if not cond: fails.append(msg)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    # 1. accessibility: axe on every page, both themes, desktop and phone
    total=0; viol={}
    for theme in ('light','dark'):
      for w,h in ((1440,900),(390,844)):
        ctx=b.new_context(viewport={'width':w,'height':h},color_scheme=theme,reduced_motion='reduce'); pg=ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        for path in PAGES:
            pg.goto(BASE+path,wait_until='networkidle'); pg.add_script_tag(content=AXE)
            r=pg.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','best-practice']})")
            total+=1
            for v in r['violations']:
                viol.setdefault(v['id'],[]).append(f"{theme} {w} /{path} x{len(v['nodes'])}: {v['nodes'][0]['html'][:90]} | {v['nodes'][0].get('failureSummary','')[:160]}")
            ov=pg.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth')
            if ov>0: fails.append(f'horizontal overflow {ov}px on /{path} at {w}')
            bad=pg.evaluate("[...document.querySelectorAll('p.lead')].filter(e=>getComputedStyle(e).display!=='block').length")
            if bad: fails.append(f'lead paragraph is not a plain block on /{path} at {w}')
        if errs: fails.append(f'console errors {theme} {w}: {errs[:3]}')
        ctx.close()
    print('axe runs',total,'violation types',len(viol))
    for k,v in viol.items(): print('  ',k,len(v)); [print('     ',x) for x in v[:3]]
    ok(not viol,'axe: no WCAG A/AA or best-practice violations on 15 pages x 2 themes x 2 sizes')

    # 2. journey A: recruiter on a phone
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,color_scheme='light'); pg=ctx.new_page()
    pg.goto(BASE,wait_until='networkidle')
    ok(pg.locator('.tabbar').is_visible() and not pg.locator('.nav-links').is_visible(),'phone: tab bar visible, top links hidden')
    box=pg.locator('.tabbar a').nth(2).bounding_box(); ok(box['height']>=44 and box['width']>=44,f"phone: tab target {box['width']:.0f}x{box['height']:.0f}px is at least 44px")
    ok(pg.locator('.tabbar a[aria-current]').inner_text().strip()=='Home','phone: Home tab marked current on the home page')
    pg.locator('.tabbar a',has_text='Projects').tap(); pg.wait_for_url('**/work/'); ok(pg.locator('h1').inner_text()=='All projects','phone: Work tab opens All work')
    pg.locator('a.card',has_text='Real-time payment fraud').tap(); pg.wait_for_url('**/work/fraud-detection/'); ok(pg.locator('.tabbar a[aria-current]').inner_text().strip()=='Projects','phone: Work tab stays current inside a project')
    pg.locator('.pager a.next').tap(); pg.wait_for_url('**/work/llm-repeated-evidence/'); ok(True,'phone: Next project goes to the LLM project')
    pg.locator('.tabbar a',has_text='Internship').tap(); pg.wait_for_url('**/internship/'); pg.locator('a.card').first.tap(); pg.wait_for_url('**/internship/what-a-camera-sees/')
    n=0
    while pg.locator('.pager a.next .label').inner_text().lower().startswith('next note'): pg.locator('.pager a.next').tap(); pg.wait_for_load_state('networkidle'); n+=1
    ok(n==5,'phone: Next note walks through all six notes'); pg.locator('.pager a.next').tap(); pg.wait_for_url('**/work/'); ok(True,'phone: after the last note, Next leads to All work')
    pg.locator('.tabbar a',has_text='About').tap(); pg.wait_for_url('**/#about'); ok(pg.locator('#about-h').is_visible(),'phone: About tab opens the About section of the home page')
    ok(pg.locator('a[download]').count()==0,'phone: no file download links on the home page')
    ctx.close()

    # 3. journey B: desktop, keyboard and theme
    ctx=b.new_context(viewport={'width':1440,'height':900},color_scheme='light'); pg=ctx.new_page(); pg.goto(BASE,wait_until='networkidle')
    order=pg.locator('.nav-links a').all_inner_texts(); heads=pg.locator('main section h2').all_inner_texts()
    ok(order==['About','Projects','Internship'] and [h for h in heads if h in ('About me','Featured projects','Internship')]==['About me','Featured projects','Internship'],f'desktop: nav order {order} matches section order {heads[:3]}')
    pg.keyboard.press('Tab'); ok(pg.evaluate("document.activeElement.className")=='skip','keyboard: first Tab lands on Skip to content')
    ok(pg.evaluate("document.documentElement.dataset.theme")=='light','theme: follows system (light)')
    pg.locator('[data-theme-toggle]').click(); ok(pg.evaluate("document.documentElement.dataset.theme")=='dark','theme: toggle switches to dark')
    pg.locator('.hero a',has_text='See my work').click(); pg.wait_for_url('**/work/'); ok(pg.evaluate("document.documentElement.dataset.theme")=='dark','theme: choice kept on the next page')
    pg.locator('[data-filter="individual"]').click(); vis=pg.locator('[data-kind]:visible').count(); ok(vis==2 and pg.locator('[data-count]').inner_text()=='2 projects',f'work: Individual filter shows {vis} projects')
    pg.locator('[data-filter="all"]').click(); ok(pg.locator('[data-kind]:visible').count()==8,'work: All shows 8 entries')
    pg.locator('a.card',has_text='Breast cancer').click(); pg.wait_for_url('**/breast-cancer-progression/'); pg.locator('.toc a',has_text='What I cannot claim').click(); pg.wait_for_timeout(1600)
    ok(pg.locator('#limits').bounding_box()['y']<200,'project: table of contents scrolls to the section')
    ok(pg.locator('.nav-links a[aria-current]').inner_text()=='Projects','project: Work highlighted in the top bar')
    pg.locator('.crumbs a',has_text='Projects').click(); pg.wait_for_url('**/work/'); pg.locator('.brand').click(); pg.wait_for_url(BASE); ok(True,'breadcrumb and name link lead back')
    ctx.close()
    # 4. without JavaScript and with reduced motion the content is still there
    ctx=b.new_context(viewport={'width':1440,'height':900},java_script_enabled=False); pg=ctx.new_page(); pg.goto(BASE)
    ok(pg.locator('.card').first.evaluate("e=>getComputedStyle(e).opacity")=='1' and pg.locator('h1').is_visible(),'no JavaScript: cards and text are visible'); ctx.close()
    # 5. dark default from system
    ctx=b.new_context(color_scheme='dark'); pg=ctx.new_page(); pg.goto(BASE); ok(pg.evaluate("document.documentElement.dataset.theme")=='dark','theme: follows system (dark)'); ctx.close()
    b.close()
finally:
    srv.terminate()
print('\nFAILED:' if fails else '\nALL PASSED'); [print(' -',f) for f in fails]
