import tempfile
from pathlib import Path
import unittest
from studio11ay import Studio, ROOT


class ScopedStudio(unittest.TestCase):
    def test_external_revoke_invalidates_pending_but_allows_new_task(self):
        with tempfile.TemporaryDirectory() as folder:
            a,b=[Studio(ROOT,Path(folder),questions_only=True) for _ in range(2)]
            def ask(app,text):
                return app.handle(dict(op='chat',text=text,reader='adaptive',revision=app.revision))
            q=ask(a,'Fahrt zeit 3 s')
            old=a.revision
            ask(b,'Widerruf Fahrt')
            with self.assertRaises(ValueError):
                ask(a,{'halt':'Angabe halt 0 s','tempo':'Angabe tempo 0 m/s'}[q['field']])
            self.assertNotEqual(a.revision,old)
            self.assertIsNone(a.adaptive)
            with self.assertRaises(ValueError):
                a.handle(dict(op='chat',text='Widerruf',reader='adaptive',revision=old))
            self.assertEqual(ask(a,'Fahrt zeit 4 s')['updates'],0)
            self.assertEqual(ask(b,'Fahrt zeit 4 s')['updates'],0)

    def test_current_task_in_another_scope_survives(self):
        with tempfile.TemporaryDirectory() as folder:
            app=Studio(ROOT,Path(folder),questions_only=True)
            def ask(text):
                return app.handle(dict(op='chat',reader='adaptive',text=text,revision=app.revision))
            ask('Fahrt zeit 3 s, halt nie')
            self.assertEqual(ask('Widerruf Versand')['cleared_scope'],'versand')
            self.assertEqual(ask('Angabe tempo 2 m/s')['value'],6)

    def test_conflicting_http_commands_cannot_change_scope(self):
        from http.client import HTTPConnection
        from threading import Thread
        from studio11ay import Handler,ThreadingHTTPServer
        with tempfile.TemporaryDirectory() as folder, ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
            server.studio=app=Studio(ROOT,Path(folder),questions_only=True)
            server.host='127.0.0.1:'+str(server.server_port)
            server.token='test'
            worker=Thread(target=server.serve_forever,daemon=True)
            worker.start()
            try:
                def ask(text):
                    return app.handle(dict(op='chat',text=text,reader='adaptive'))
                q=ask('Fahrt zeit 3 s')
                ask({'tempo':'Angabe tempo 0 m/s','halt':'Angabe halt 0 s'}[q['field']])
                revision=app.revision
                for field in ('"text":"Widerruf Versand",','"reader":"practice",','"revision":"obsolete",'):
                    request=('{'+field+'"op":"chat","reader":"adaptive","text":"Widerruf",'
                             '"revision":"'+revision+'"}')
                    conn=HTTPConnection(server.host,timeout=10)
                    try:
                        conn.request('POST','/api',request.encode(),
                                     {'Content-Type':'application/json','X-Studio':server.token})
                        response=conn.getresponse()
                        response.read()
                        self.assertEqual((response.status,app.adaptive.updates),(400,1))
                        self.assertEqual(app.revision,revision)
                    finally:
                        conn.close()
            finally:
                server.shutdown()
                worker.join(timeout=5)
