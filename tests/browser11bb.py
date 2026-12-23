from playwright.sync_api import sync_playwright
import shutil
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('google-chrome'),headless=True,args=['--no-sandbox'])
    p=browser.new_page(viewport={'width':1360,'height':860})
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto('http://127.0.0.1:8735/')
    p.wait_for_selector('#who:not(:empty)')
    p.wait_for_timeout(600)
    p.select_option('#reader','lab')
    for i,expected in enumerate(['0,62499','2,8284','0,9','-19,442']):
        p.locator('#starters button').nth(i).click()
        assert p.locator('.msg strong').nth(i).inner_text().startswith(expected)
    p.fill('#question','CHSH Wert 0,25 1')
    p.press('#question','Enter')
    p.get_by_text('Ja, diesen Rechenweg verwenden',exact=True).click()
    assert p.locator('.msg strong').nth(4).inner_text().startswith('2,8284')
    p.screenshot(path='shots/measurement.png')
    p.set_viewport_size({'width':390,'height':870})
    p.wait_for_timeout(250)
    assert p.evaluate('document.documentElement.scrollWidth')<=390
    assert not errors
    browser.close()
