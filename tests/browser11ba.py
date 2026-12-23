import shutil
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('google-chrome'),headless=True,args=['--no-sandbox'])
    p=browser.new_page(viewport={'width':1360,'height':860})
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto('http://127.0.0.1:8735/')
    p.wait_for_selector('#who:not(:empty)')
    p.wait_for_timeout(650)
    p.select_option('#reader','child')
    p.fill('#question','CHSH 0,25 1')
    p.press('#question','Enter')
    reply=p.locator('.msg strong').inner_text()
    print(p.locator('#thread').inner_text(),flush=True)
    assert p.locator('.msg.mine').inner_text()=='CHSH 0,25 1'
    assert reply.startswith('2,8284')
    p.screenshot(path='shots/assimilated.png')
    assert not errors
    browser.close()
