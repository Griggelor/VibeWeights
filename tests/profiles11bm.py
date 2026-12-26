"""Launch the actual CLI and HTTP server, never using a real user's storage."""
import http.client
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def session(root, folder, action):
    with subprocess.Popen([sys.executable, '-B', str(ROOT/'scripts/studio11ay.py'),
                           '--no-browser','--root',str(root),'--personal',str(folder)],
                          stdout=subprocess.PIPE, text=True) as server:
        try:
            host = server.stdout.readline().split('http://')[1].split('/')[0]
            def request(data=None):
                connection = http.client.HTTPConnection(host, timeout=15)
                try:
                    if data is None:
                        connection.request('GET','/')
                    else:
                        connection.request('POST','/api',json.dumps(data),
                                           {'Content-Type':'application/json','X-Studio':token})
                    r = connection.getresponse()
                    assert r.status==200, (r.status,r.read()[:200])
                    return r.read()
                finally:
                    connection.close()
            token = re.search(rb'name="studio" content="([a-f0-9]+)"',request())[1].decode()
            current = json.loads(request(dict(op='state')))
            def ask(message):
                reply = json.loads(request(dict(op='chat',text=message,reader='adaptive',
                                                current=current['current'],revision=current['revision'])))
                current['revision'] = reply['revision']
                return reply
            q = ask('Fahrt zeit 4 s')
            if action=='learn':
                assert ask({'halt':'Angabe halt 0 s','tempo':'Angabe tempo 0 m/s'}[q['field']])['updates']==1
            if action=='revoke':
                assert ask('Widerruf')['updates']==0
            return q['updates']
        finally:
            server.terminate()
            server.wait(timeout=15)


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for directory in ('data','docs','studio'):
            if sys.platform=='win32':
                shutil.copytree(ROOT/directory,root/directory)
            else:
                (root/directory).symlink_to(ROOT/directory,target_is_directory=True)
        a,b = root/'Profil A #1',root/'Profil B %'
        result = [session(root,folder,action) for folder,action in
                  [(a,'learn'),(b,'revoke'),(a,'read'),(b,'read')]]
        assert result==[0,0,1,0], result
        assert all((p/'fragen11bm.sqlite3').exists() for p in (a,b))
        assert not (root/'eigene').exists()
        print('HTTP local profiles A/B before learning, B revoke, A/B restart',result)
