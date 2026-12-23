from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,shutil
base='http://127.0.0.1:8735/'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=shutil.which('google-chrome'),headless=True,args=['--no-sandbox','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture='+str(Path('data/clips/4.wav').resolve())])
 p=b.new_page(viewport={'width':1400,'height':910})
 p.set_default_timeout(7000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('response',lambda r:print('http',r.status,r.url) if r.status>=400 else None)
 p.goto(base)
 p.wait_for_selector('#who:not(:empty)')
 p.wait_for_timeout(450)
 def shot(n):p.screenshot(path='shots/'+n+'.png')
 def click(n):p.locator('#'+n).click()
 def wait():p.wait_for_function("!document.body.classList.contains('waiting')")
 shot('chat')
 p.get_by_text('Umfang Rechteck 6 9',exact=True).click()
 wait();print('chat',p.locator('#thread').inner_text(),flush=True)
 assert p.locator('.msg strong').inner_text()=='30'
 click('nav-lab');click('ride');p.wait_for_timeout(1450)
 print(p.locator('#meters').inner_text());shot('lab')
 assert '12 m' in p.locator('#meters').inner_text()
 p.locator('#upload').set_input_files('data/clips/4.wav')
 p.wait_for_selector('#heard:not(:empty)');print('WAV',p.locator('#heard').inner_text())
 p.locator('#heard').evaluate('e=>e.textContent=""');click('record');p.wait_for_timeout(3100);wait();print('Mic',p.locator('#heard').inner_text(),p.locator('#toast').inner_text())
 assert p.locator('#heard').inner_text()
 p.locator('#ink').scroll_into_view_if_needed()
 a=p.locator('#ink').bounding_box();p.mouse.move(a['x']+85,a['y']+34);p.mouse.down();p.mouse.move(a['x']+86,a['y']+148,steps=24);p.mouse.up()
 click('read');wait();print('draw',p.locator('#digit').inner_text())
 click('nav-learn');click('train');wait();print('train',p.locator('#steps').inner_text())
 p.locator('#phrase').fill('Mein Gartenzaun')
 p.locator('#filter').fill('Umfang Rechteck')
 p.locator('#teach button').click();wait()
 click('nav-chat');p.locator('#question').fill('Mein Gartenzaun 6 9');click('go');wait()
 print('alias',p.locator('#thread').inner_text());assert p.locator('.msg strong').last.inner_text()=='30'
 click('save');p.locator('#name').fill('Erster Versuch');p.locator('#copy button').last.click();wait()
 click('nav-states');print(p.locator('#catalog').inner_text()[:250]);assert 'Erster Versuch' in p.locator('#catalog').inner_text()
 p.locator('#catalog .entry').filter(has_text='Frei · 8192').first.locator('button').click();wait()
 assert p.locator('#steps').inner_text()=='8.192'
 click('nav-engine');click('bench');wait();print(p.locator('#times').inner_text())
 click('nav-chat')
 p.set_viewport_size({'width':390,'height':850});shot('mobile');print('mobile width',p.evaluate('document.documentElement.scrollWidth'))
 assert p.evaluate('document.documentElement.scrollWidth')<=390
 print('errors',errors)
 assert not errors
 b.close()
