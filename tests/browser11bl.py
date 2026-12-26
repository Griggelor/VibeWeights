"""Chrome and HTTP checks on the real fixture with a disposable profile only."""
import http.client
import json
from pathlib import Path
import shutil
import tempfile

from playwright.sync_api import sync_playwright
from browser11bc import launch


def exercise():
    with tempfile.TemporaryDirectory() as td, sync_playwright() as pw, launch(Path(td)) as server:
        browser = pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),
                                     headless=True, args=['--no-sandbox'])
        issues = []
        p = browser.new_page(viewport={'width': 1360, 'height': 850})
        p.set_default_timeout(45000)
        p.on('pageerror', lambda error: issues.append(str(error)))

        def api(expected, **query):
            conn = http.client.HTTPConnection(server.host, timeout=15)
            try:
                conn.request('POST','/api',json.dumps(query),
                             {'Content-Type':'application/json','X-Studio':server.token})
                r = conn.getresponse()
                assert r.status == expected, (query['op'], r.status)
                return json.loads(r.read())
            finally:
                conn.close()

        def press(selector, text=None):
            if text is not None:
                p.fill('#question', text)
            with p.expect_response(lambda r: r.url.endswith('/api')) as res:
                if text is not None:
                    p.press('#question','Enter')
                else:
                    p.click(selector)
            assert res.value.status == 200, res.value.text()
            p.locator('body:not(.waiting)').wait_for()
            return res.value.json()

        try:
            old = api(200, op='state')
            api(400, op='save', label='no revision', current=old['current'])
            with p.expect_response(lambda r: r.url.endswith('/api') and
                                   r.request.post_data_json['op']=='experiment'):
                p.goto('http://' + server.host + '/')
            p.locator('body:not(.waiting)').wait_for()
            p.click('#nav-learn')
            p.select_option('#budget','64')
            snap = press('#train')
            assert snap['row']['step']==8256 and not snap['lab']
            assert p.locator('#reader option[value="practice"]').is_disabled()
            verified = press('#qualify')
            assert verified['qualification']['replayed']==64
            assert '8 Kontrollen' in p.inner_text('#accessnote')
            p.click('#nav-chat')
            p.select_option('#reader','practice')
            first = press(None, 'Fahrt zeit 3 s')
            unit = {'halt':'s','tempo':'m/s'}[first['field']]
            reply = press(None, f"Angabe {first['field']} 0 {unit}")
            assert reply['value']==0 and reply['updates']==1
            p.get_by_text('1 Rückmeldung in dieser Sitzung', exact=True).wait_for()
            api(400, op='detach', current=snap['current'], revision=first['revision'])
            api(400, op='chat', reader='practice', text='Widerruf', current=snap['current'])
            p.select_option('#reader','adaptive')
            q=press(None,'Fahrt zeit 9 s')
            assert q['selection']=='adaptive' and q['updates']==0
            assert p.locator('.dialog-mode').last.inner_text()=='Selbstlernen · lokal gespeichert'
            unit={'tempo':'m/s','halt':'s'}[q['field']]
            learned=press(None,f"Angabe {q['field']} 0 {unit}")
            assert learned['value']==0 and learned['updates']==1
            p.get_by_text('1 Rückmeldung · lokal gespeichert · 0 Bereichsteilungen',exact=True).wait_for()
            api(400, op='chat', reader='adaptive', text='Widerruf', current=snap['current'])
            api(400, op='chat', reader='adaptive', text='Widerruf', current=snap['current'],
                revision=q['revision'])
            p.click('#nav-learn')
            assert not press('#qualify')['lab']
            assert p.locator('#reader option[value="adaptive"]').is_disabled()
            assert press('#qualify')['lab']
            p.click('#nav-chat')
            p.select_option('#reader','adaptive')
            q=press(None,'Fahrt zeit 5 s')
            assert q['updates']==1
            r=press(None,'Widerruf Versand')
            assert r['cleared_scope']=='versand' and r['updates']==1
            unit={'tempo':'m/s','halt':'s'}[q['field']]
            assert press(None,f"Angabe {q['field']} 0 {unit}")['updates']==2
            assert press(None,'Widerruf Fahrt')['updates']==0
            p.get_by_text('Lernwerte für Fahrt gelöscht.',exact=True).wait_for()
            p.get_by_text('0 Rückmeldungen in den übrigen Bereichen.',exact=True).wait_for()
            print('Studio BN: selective revoke, retained pending question, confirmed erasure OK')
            assert press(None,'Widerruf')['updates']==0
            p.get_by_text('Lokale Lernwerte gelöscht.',exact=True).wait_for()
            assert press(None,'Messnotiz Plus | 0 1 0')['field']=='achse'
            assert press(None,'Angabe achse X')['value']==.5
            print('Studio BM: adaptive, storage after requalification, revision, revoke, measurement OK')
            p.select_option('#reader','lab')
            assert abs(press(None, 'CHSH 45 Grad 1')['value']-8**.5) < .00002
            p.click('#nav-learn')
            assert not press('#qualify')['lab']
            assert p.locator('#reader option[value="lab"]').is_disabled()
            assert p.locator('#reader option[value="practice"]').is_disabled()
            assert not issues, issues
            print('Studio BL: 64 steps, 8 controls, practice, stale/absent revisions, lab, detach OK')
        finally:
            browser.close()
            server.shutdown()


if __name__ == '__main__':
    exercise()
