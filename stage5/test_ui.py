from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
with sync_playwright() as pw:
    b=pw.chromium.launch(**({'executable_path':sys.argv[1]} if len(sys.argv)>1 else {}))
    p=b.new_page(viewport={'width':1380,'height':1200})
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_default_timeout(8000)
    for url in [Path('Zippto_Dashboard.html').resolve().as_uri(),'http://127.0.0.1:8501']:
        p.goto(url)
        f=p if url.startswith('file:') else p.frame_locator('iframe[title="st.iframe"]')
        try:f.locator('#cards strong').first.wait_for()
        except Exception:
            print(errors,p.locator('body').inner_text()[:500],p.locator('iframe').evaluate_all('(arr)=>arr.map(x=>x.title)'))
            raise
        def cards():return f.locator('#cards strong').all_inner_texts()
        def choose(k,v):f.locator('#'+k).select_option(v)
        print(url,cards())
        assert cards()==['29,343','₹1.39 Cr','₹475.08','−₹21.52','85.72%','80.31%']
        assert '14.855%' in f.locator('#experiment').inner_text()
        p.screenshot(path='/tmp/'+('offline' if f==p else 'online')+'.png',full_page=True)
        choose('band','day')
        assert cards()[0]=='1,44,383' and cards()[3]=='₹97.17'
        choose('band','all');assert cards()[0]=='1,73,726'
        choose('period','full');assert cards()[0]=='3,16,981'
        choose('band','E');choose('period','post')
        assert cards()[0]=='0' and cards()[2:]==['—']*4
        f.locator('#reset').click()
        choose('arm','F');assert cards()[0]=='15,754'
        choose('arm','C');assert cards()[0]=='13,589'
        choose('arm','A')
        f.locator('[data-key=Bengaluru]').click();assert cards()[0]=='10,070'
        f.locator('[data-key=SBEN01]').click();assert cards()[0]=='2,588'
        choose('period','w9');choose('measure','3')
        assert f.locator('#rows tr').count()==1
        with p.expect_download() as save:f.locator('#export').click()
        assert 'SBEN01' in save.value.path().read_text() and 'TOTAL' in save.value.path().read_text()
        f.locator('#up').click();f.locator('#up').click()
        f.locator('#reset').click()
        p.set_viewport_size({'width':390,'height':844})
        assert f.locator('body').evaluate('e=>e.scrollWidth<=innerWidth')
        p.set_viewport_size({'width':1380,'height':1200})
        assert not errors,errors
    b.close()
