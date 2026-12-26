"""Run against the isolated Studio smoke fixture. Never point at a personal store."""
import json
import shutil
import sys
import tempfile
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright
from studio11ay import Studio, ROOT, Handler, ThreadingHTTPServer, secrets


def launch(folder):
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    server.studio = Studio(ROOT, folder)
    server.host = '127.0.0.1:' + str(server.server_port)
    server.token = secrets.token_hex(24)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def exercise():
    with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),
                                     headless=True, args=['--no-sandbox'])
        issues = []
        p = browser.new_page(viewport={'width': 1360, 'height': 850})
        p.set_default_timeout(8000)
        p.on('pageerror', lambda error: issues.append(str(error)))
        def send(q, expected):
            p.fill('#question', q)
            with p.expect_response(lambda r: r.url.endswith('/api') and
                                   r.request.post_data_json['op']=='chat') as res:
                p.press('#question', 'Enter')
            assert res.value.status == 200
            p.locator('body:not(.waiting)').wait_for()
            p.locator('.msg:not(.mine)').last.get_by_text(expected, exact=True).wait_for()
            assert res.value.json()['reply'] == expected
        for phase in range(3):
            with launch(Path(td)) as server:
                try:
                    with p.expect_response(lambda r: r.url.endswith('/api') and
                                           r.request.post_data_json['op']=='experiment'):
                        p.goto('http://' + server.host + '/')
                    p.locator('body:not(.waiting)').wait_for()
                    p.wait_for_selector('#who:not(:empty)')
                    p.select_option('#reader', 'questions')
                    if phase == 0:
                        send('Wie weit fährt der Wagen in 3 Sekunden ohne Halt?',
                             'Wie schnell fährt der Wagen in m/s? Beispiel „Angabe tempo 2 m/s“')
                        send('Angabe tempo 2 m/s', '6')
                        send('Korrektur halt 1 s', '2')
                        send('Merken', 'Aktuellen Fall lokal gespeichert.')
                    elif phase == 1:
                        send('Öffnen', '2')
                        send('Widerruf', 'Notiz und aktueller Fall gelöscht.')
                    else:
                        send('Öffnen', 'Keine Notiz vorhanden.')
                        send('Antworte als JSON. Messnotiz X Plus 10 % | 1 0 0', '{"answer": 0.9}')
                        p.select_option('#reader', 'lab')
                        send('Messnotiz X Plus 10 % | 1 0 0', '0,9')
                        p.set_viewport_size({'width': 390, 'height': 870})
                        assert p.evaluate('document.documentElement.scrollWidth') <= 390
                finally:
                    server.shutdown()
        assert not issues and not list(Path(td).iterdir())
        browser.close()
        print(json.dumps(dict(studio_sessions=3, messages=9, errors=issues, mobile_width=390)))


if __name__ == '__main__':
    exercise()
