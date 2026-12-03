"""Regression: bounded rejected body must not enter the application."""
import http.client
import json
import threading
from vibeweights.local_api import make_server,MAX_BODY

def test_denied_post_body_is_discarded_not_dispatched():
    class Spy:
        def __init__(self):self.calls=[]
        def ask(self,**kw):self.calls.append(kw);return {"verified":True}
    app=Spy()
    with make_server(app,0) as server:
        server.timeout=.1;stop=threading.Event()
        def worker():
            while not stop.is_set():server.handle_request()
        thread=threading.Thread(target=worker,daemon=True);thread.start()
        try:
            def post(body,headers):
                c=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=5)
                try:
                    c.request("POST","/v1/ask",body=body,headers={"Content-Type":"application/json",**headers})
                    r=c.getresponse();data=json.loads(r.read());return r.status,data
                finally:c.close()
            # Each request uses a new TCP connection, as does urllib's
            # original test. Preserve the actual 403 requirement.
            for i in range(20):
                body=b'{"text":"forbidden"}' if i%2==0 else b"x"*MAX_BODY
                assert post(body,{"Origin":"https://example.com"})[0]==403
            assert post(b'{"text":"forbidden"}',{"Host":"example.com"})[0]==403
            assert app.calls==[]
            assert post(b'{"text":"allowed"}',{})==(200,{"verified":True})
            assert app.calls==[{"text":"allowed"}]
        finally:
            stop.set();thread.join(timeout=5)
        assert not thread.is_alive()
