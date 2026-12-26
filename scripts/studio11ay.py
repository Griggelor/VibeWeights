"""VibeWeights Studio. One local session, immutable snapshots, no external traffic."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
import argparse,base64,io,json,platform,re,secrets,socket,sys,threading,time,wave,webbrowser
import shutil,tempfile
from datetime import datetime
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import numpy as np
from vibeweights.campus11au import seal,write,read
from vibeweights.life11ay import Materials,Life,CUE
from vibeweights.dialog11ay import answer,teach,parse
from vibeweights.child11ba import Child
from vibeweights.compiler11bb import verify_child
from vibeweights.dialog11bb import lab
from vibeweights.language11az import Adapter,options
from vibeweights.ear11ay import features,waveform,remember,recall
from vibeweights.motion11ay import film,trajectory
ROOT=Path(__file__).resolve().parents[1]
SEEDS=[16521,16522,17521,17522]


def save_json(path,obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf-8')
    tmp.replace(path)


class Studio:
    def __init__(self,root,personal=None,*,questions_only=False):
        self.root=root
        self.local=personal or root/'eigene'
        self.local.mkdir(exist_ok=True,parents=True)
        self.questions_only=questions_only
        self.dialog=None
        if not questions_only:
            self.data=Materials(root/'data')
            self.rows=json.loads((root/'data/catalog.json').read_text(encoding='utf-8'))
        self.lock=threading.Lock()
        self.adapter=None
        path=root/'data/protected.json'
        if not path.exists():
            path=root/'docs/evidence/pt11/assimilation11ba/protected.json'
        self.child=Child.load(path) if path.is_file() else None
        self.extension=None
        extension=root/'data/extension.json'
        if not extension.exists():
            extension=root/'docs/evidence/pt11/compiler11bb/extension.json'
        if self.child and extension.is_file():
            self.extension=verify_child(json.loads(extension.read_bytes()),self.child,path.read_bytes())
        self.policy=root/'docs/evidence/pt11/questions11bc/policy.json'
        self.extension_file=extension
        self.current=None
        if not questions_only:
            self.load('16521-free-8192')

    def questions(self,d):
        if not self.extension or (not self.questions_only and self.child.parent!=self.row['token']):
            raise ValueError('Für Rückfragen bitte das BB-Messlabor laden.')
        if self.dialog is None:
            from hashlib import sha256
            from vibeweights.questions11bc import Conversation,read_policy
            digest=sha256(self.extension_file.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
            if json.loads(self.extension_file.read_bytes())!=self.extension:
                raise ValueError('Messlabor wurde geändert. Bitte neu starten.')
            weights=read_policy(self.policy,digest)
            self.dialog=Conversation(self.local/'notiz11bc.json',digest,self.extension['reader'],weights)
        return self.dialog.execute(d['text'])

    def catalogue(self):
        items=dict(self.rows)
        for file in sorted(self.local.glob('s-*.json'),reverse=True):
            if re.fullmatch('s-[0-9a-f]{24}',file.stem):
                try:
                    row=json.loads(file.read_text(encoding='utf-8'))
                    if all(k in row for k in ['token','seed','mode','step','label','date']):
                        items[file.stem]=row
                except (OSError,ValueError,TypeError):
                    continue
        return items

    def load(self,key):
        row=self.catalogue().get(key)
        if not row:
            raise ValueError('Unbekannter Speicherstand.')
        folder=self.root/'data/states' if key in self.rows else self.local
        m,a=read(folder/(key+'.npz'),row['token'])
        candidate=Life.restore(self.data,m,a)
        if seal(*candidate.export())!=row['token'] or candidate.seed!=row['seed']:
            raise ValueError('Der Stand stimmt nicht mit seiner Prüfsumme überein.')
        self.dialog=None
        self.model,self.current=candidate,key
        self.row=row
        return self.state()

    def save(self,label):
        if not isinstance(label,str) or not 1<=len(label.strip())<=80:
            raise ValueError('Bitte einen Namen mit höchstens 80 Zeichen angeben.')
        key='s-'+secrets.token_hex(12)
        s=self.model
        p=self.local/(key+'.npz')
        # Publish the catalogue entry only after a verified exclusive write.
        # A failed attempt must not remove an existing snapshot with the same key.
        meta=p.with_suffix('.json')
        if meta.exists():
            raise FileExistsError(meta)
        with tempfile.TemporaryDirectory(dir=self.local) as folder:
            temp=Path(folder)/p.name
            token=write(temp,*s.export())
            row=dict(label=label.strip(),step=s.plan.t,seed=s.seed,mode=s.plan.mode,
                     date=datetime.now().strftime('%d.%m.%Y %H:%M'),token=token,parent=self.current)
            target=p.open('xb')
            try:
                with target,temp.open('rb') as src:
                    shutil.copyfileobj(src,target)
                read(p,token)
                save_json(temp.with_suffix('.json'),row)
                temp.with_suffix('.json').replace(meta)
            except BaseException:
                if not meta.exists():
                    p.unlink(missing_ok=True)
                raise
        self.row,self.current=row,key
        return self.state()

    def state(self):
        s=self.model
        return dict(questions=self.policy.is_file(),lab=bool(self.extension and self.child.parent==self.row['token']),assimilated=bool(self.child and self.child.parent==self.row['token']),
          language=options(self.root),current=self.current,row=self.row,rows=self.catalogue(),visits={k:v[0] for k,v in s.plan.stats.items()},
          latest=s.plan.record[-8:],words=list(s.work.known),aliases=s.user,
          voice_count=len(s.contests.get('voice',[])),attempts=sum(s.costs.values()),corrections=sorted(s.costs.items(),key=lambda x:-x[1])[:6],
          engine=f'{platform.system()} {platform.machine()} · Python {platform.python_version()} · NumPy {np.__version__}')

    def audio(self,d):
        if 'sample' in d:
            k=int(d['sample'])
            if k not in range(1,10):
                raise ValueError('Unbekannte Aufnahme.')
            b=(self.root/f'data/clips/{k}.wav').read_bytes()
        else:
            b=base64.b64decode(d['wav'],validate=True)
        x=features(waveform(io.BytesIO(b)))
        guess,used,p=recall(self.model,x[None,:])
        return dict(digit=int(guess[0]),personal=bool(used[0]),scores=p[0].tolist()),x

    def handle(self,d):
        op=d['op']
        if op=='chat' and d.get('reader')=='questions' and not d.get('legacy',False):
            return self.questions(d)
        if self.questions_only:
            raise ValueError('Nur der Rückfragemodus ist geladen.')
        s=self.model
        if op=='state':
            return self.state()
        if op=='load':
            return self.load(d['key'])
        if op=='save':
            return self.save(d['label'])
        if op=='chat':
            mode=d.get('reader','local')
            if mode=='lab' and not d.get('legacy',False):
                if not self.extension or self.child.parent!=self.row['token']:
                    raise ValueError('Bitte 16521 frei mit 8192 Schritten laden.')
                return lab(s,self.child,self.extension,d['text'],d.get('confirm'))
            if mode=='child' and not d.get('legacy',False):
                child=self.child
                if not child or child.parent!=self.row['token']:
                    raise ValueError('Bitte 16521 frei mit 8192 Schritten laden.')
                prior=answer(s,d['text'])
                if prior.get('direct') or prior['kind']=='info':
                    return prior
                cue,values=parse(d['text'])
                slot=child.choose(cue)
                if slot<0:
                    return dict(kind='unknown',reply='Keine bekannten Merkmale.')
                source=child.names[slot]
                if source in s.work.known:
                    result=answer(s,d['text'],propose=lambda _:source)
                    if result.get('proposed'):
                        result['reader']='child'
                    return result
                info=dict(source=source,method='Normierte Eingaben a und b von −1 bis 1',
                          reader='child',proposed=True,needed=2,inputs=values)
                if str(slot) not in child.skills:
                    return dict(info,kind='unknown',reply='Diesen Rechenweg habe ich nicht übernommen.')
                if len(values)!=2:
                    return dict(info,kind='missing',reply='Bitte zwei normierte Eingaben angeben.')
                value=child.calculate(slot,*values)
                return dict(info,kind='result',value=value,reply=f'{value:.6g}'.replace('.',','))
            def propose(cue):
                if mode not in ('compact','full') or not options(self.root)[mode]:
                    raise ValueError('Sprachmodul nicht eingerichtet.')
                if self.adapter is None:
                    self.adapter=Adapter(self.root)
                return self.adapter.choose(cue,mode)
            reply=answer(s,d['text'],d.get('legacy',False),None if mode=='local' else propose)
            if reply.get('proposed'):
                reply['reader']=mode
            return reply
        if op=='listen':
            return self.audio(d)[0]
        if op=='experiment':
            v=int(d['speed'])
            if not 1<=v<=9:
                raise ValueError('Tempo zwischen 1 und 9 wählen.')
            frames=film(v,8,1,4)
            measured=int(s.eye.scores(trajectory(frames)[None,:]).argmax())+1
            reply,_=self.audio(d)
            ans=float(s.distance([measured],[reply['digit']])[0])
            return dict(reply,speed=measured,meters=ans if np.isfinite(ans) else None,
                        frames=base64.b64encode(frames.tobytes()).decode())
        if op=='draw':
            x=np.asarray(d['pixels'],float)
            if x.shape!=(196,) or not np.isfinite(x).all() or x.max()>1 or x.min()<0 or x.max()<.05:
                raise ValueError('Bitte eine Ziffer in das Feld schreiben.')
            return dict(digit=int(s.work.hand.read(x[None,:])[0]))
        if op in ['learn','alias','adapt']:
            if d.get('current')!=self.current:
                raise ValueError('Der Stand wurde gewechselt. Bitte neu laden.')
            original=self.current
            try:
                if op=='learn':
                    n=int(d['steps'])
                    if not 1<=n<=8192:
                        raise ValueError('Pro Aufruf 1 bis 8192 Entscheidungen.')
                    s.plan.mode=s.questions.mode=s.work.plan.mode='free'
                    for _ in range(n):
                        s.step()
                    return self.save(f'Freier Lauf · {s.plan.t}')
                if op=='alias':
                    key=teach(s,d['text'],d['source'])
                    return self.save('Erklärung · '+key[:54])
                _,x=self.audio(d)
                digit=int(d['digit'])
                if not 0<=digit<=9:
                    raise ValueError('Ungültige Ziffer')
                remember(s,x,digit)
                return self.save('Hörübung · '+str(digit))
            except Exception:
                self.load(original)
                raise
        if op=='benchmark':
            def ms(f,n):
                f()
                start=time.perf_counter()
                for _ in range(n):
                    f()
                return round((time.perf_counter()-start)*1000/n,3)
            clone=Life.restore(self.data,*read((self.root/'data/states' if self.current in self.rows else self.local)/
                    (self.current+'.npz'),self.row['token']))
            return dict(chat=ms(lambda:answer(s,'Umfang Rechteck 5 7'),12),
                        audio=ms(lambda:self.audio({'sample':4}),40),
                        step=ms(clone.step,64),cpu=platform.processor() or platform.machine())
        raise ValueError('Unbekannter Befehl.')


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def output(self,status,data,mime='application/json'):
        if not isinstance(data,bytes):
            data=json.dumps(data,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; media-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; object-src 'none'")
        self.end_headers()
        self.wfile.write(data)

    def valid(self):
        return self.headers.get('Host')==self.server.host and self.headers.get('Origin') in (None,'http://'+self.server.host)

    def do_GET(self):
        if not self.valid():
            return self.output(403,{})
        root=self.server.studio.root
        assets={'/':('studio/index.html','text/html; charset=utf-8'),'/ui.js':('studio/ui.js','text/javascript; charset=utf-8'),
                '/style.css':('studio/style.css','text/css; charset=utf-8'),'/film':('data/Fahrstrecke.mp4','video/mp4')}
        if re.fullmatch('/clip/[1-9]',self.path):
            assets[self.path]=(f'data/clips/{self.path[-1]}.wav','audio/wav')
        if self.path not in assets:
            return self.output(404,{})
        path,mime=assets[self.path]
        b=(root/path).read_bytes()
        if self.path=='/':
            b=b.replace(b'__STUDIO_TOKEN__',self.server.token.encode())
        self.output(200,b,mime)

    def do_POST(self):
        if not (self.path=='/api' and self.valid() and self.headers.get('X-Studio')==self.server.token
                and self.headers.get_content_type()=='application/json'):
            return self.output(403,{})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=5000000:
                return self.output(413,dict(error='Datei zu groß. Bitte eine kurze Aufnahme wählen.'))
            d=json.loads(self.rfile.read(n))
            with self.server.studio.lock:
                result=self.server.studio.handle(d)
            self.output(200,result)
        except (BrokenPipeError,ConnectionResetError):
            return
        except (ValueError,TypeError,KeyError,IndexError,OverflowError,wave.Error,EOFError,OSError) as exc:
            self.output(400,dict(error=str(exc)[:240] or 'Datei oder Eingabe nicht lesbar.'))
        except Exception:
            self.output(500,dict(error='Der Vorgang ist fehlgeschlagen. Den letzten Stand neu laden.'))


def serve(root=ROOT,port=0,browser=True):
    session=Studio(root)
    with ThreadingHTTPServer(('127.0.0.1',port),Handler) as server:
        server.studio=session
        server.token=secrets.token_hex(24)
        server.host='127.0.0.1:'+str(server.server_port)
        url='http://'+server.host+'/'
        print('VibeWeights Studio',url,'  Beenden mit Strg+C',flush=True)
        if browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--port',type=int,default=0)
    a.add_argument('--no-browser',action='store_true')
    a.add_argument('--root',type=Path,default=ROOT)
    a.add_argument('--questions',action='store_true',help='Lokaler Rückfragedialog über JSON-Zeilen')
    a.add_argument('--personal',type=Path,help='Ablage für --questions')
    p=a.parse_args()
    if p.questions:
        studio=Studio(p.root,p.personal,questions_only=True)
        for line in sys.stdin:
            try:
                reply=studio.handle(dict(op='chat',reader='questions',text=json.loads(line)))
            except (ValueError,TypeError,KeyError,OSError) as exc:
                reply=dict(kind='error',reply=str(exc))
            print(json.dumps(reply,allow_nan=False),flush=True)
    else:
        serve(p.root,p.port,not p.no_browser)
