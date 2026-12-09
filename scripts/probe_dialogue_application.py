"""Actual Application + BootstrapExpert HTTP boundary + cold process audit.
The HTTP peer is deliberately scripted, not an LLM; this is not full DL1.
"""
import argparse,json,os,subprocess,sys,threading,hashlib,sqlite3
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from vibeweights.application import Application
from vibeweights.bootstrap import BootstrapExpert,BootstrapSpec
from vibeweights.dialogue_learning import DialogueLearning,pin
from vibeweights.abi import ContractError

ROOT=Path(__file__).resolve().parents[1]

def cases():
    out=[]
    for i in range(3):
        a,b,c=3*i+1,3*i+2,3*i+3
        out.append({'session':f'case-{i}','nodes':[a,b,c], 'texts':{
            f'Wir setzen voraus: {b} folgt auf {a}.':[a,b],
            f'Ferner liegt {c} zeitlich hinter {b}.':[b,c],
            f'Kann {a} früher als {c} eingeordnet werden?':[a,c],
            f'Änderung: {c} geht nun {b} voraus.':[c,b],
            f'Und geht {a} dem {c} tatsächlich voraus?':[a,c]}})
    return out

def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def open_app(w,port=None):
    teacher=BootstrapExpert(BootstrapSpec('scripted-peer','fixture-not-language-model',port=port,timeout=5)) if port else None
    return Application(ROOT,journal_path=w/'journal.sqlite',dialogue_owner='research-user',dialogue_teacher=teacher,allow_dialogue_text=bool(port))

def adopt(app,session,slot,h,expected=None):
    return app.dialogue('Ich bestätige genau diesen Vorschlag als formale Annahme.',session=session,action='adopt',slot=slot,proposal_id=h['record'],expected=expected)

def learn(w,port):
    results=[]
    with open_app(w,port) as app:
        for case in cases():
            s=case['session']; t=list(case['texts']);a,b,c=case['nodes'];h=app.dialogue(t[0],session=s,slot='p1');assert h['status']=='HYPOTHESIS' and not h['verified']
            missing=app.dialogue('Vor der Annahme noch keine Folgerung.',session=s,action='derive',query=[a,b]);assert missing['record'] is None
            one=adopt(app,s,'a1',h); h2=app.dialogue(t[1],session=s,slot='p2');two=adopt(app,s,'a2',h2)
            result=app.dialogue(t[2],session=s,action='derive');assert result['conditional_verified'] and not result['verified'] and result['query']==[a,c] and result['record'] is not None
            results.append({'session':s,'a1':one,'a2':two,'initial':result})
    write(w/'learn.json',results)

def cold(w,port,after=False):
    def trap(*args,**kw):raise AssertionError('cold recall must not call teacher or recompute proof')
    DialogueLearning._verify=staticmethod(trap);BootstrapExpert.propose=trap
    results=[];initial=read(w/'learn.json')
    with open_app(w) as app:
        for case,prev in zip(cases(),initial):
            a,b,c=case['nodes'];s=case['session'];old=app.dialogue('Abruf gespeicherter Beziehung.',session=s,action='recall',query=[a,c])
            assert (old['record'] is None) if after else (old['record']==prev['initial']['record'] and old['verified'])
            new=app.dialogue('Abruf der korrigierten Beziehung.',session=s,action='recall',query=[c,b]) if after else None
            if after:assert new['record'] is not None and new['verified']
            results.append({'session':s,'old':old,'new':new})
        other=app.dialogue('Andere Sitzung.',session='unrelated',action='recall',query=[1,3]);assert other['record'] is None
    write(w/('after.json' if after else 'before.json'),results)

def correct(w,port):
    results=[]
    with open_app(w,port) as app:
        for case,prev in zip(cases(),read(w/'learn.json')):
            a,b,c=case['nodes'];s=case['session'];t=list(case['texts']);h=app.dialogue(t[3],session=s,slot='correction');corr=adopt(app,s,'a2',h,expected=prev['a2']['record'])
            old=app.dialogue(t[4],session=s,action='derive');assert old['record'] is None
            new=app.dialogue('Speichere die überprüfte neue Beziehung.',session=s,action='derive',query=[c,b]);assert new['conditional_verified'] and new['record'] is not None
            results.append({'session':s,'correction':corr,'old':old,'new':new})
    write(w/'correct.json',results)

def audit(w,calls):
    db=w/'journal.sqlite'; initial=read(w/'learn.json');before=read(w/'before.json');after=read(w/'after.json');correction=read(w/'correct.json')
    with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as conn:
        turns=conn.execute('SELECT session,request,response FROM turns ORDER BY id').fetchall();answers=conn.execute('SELECT id,session,request,result FROM answer_v05').fetchall();indexed={r[0]:r[1:] for r in answers}
        assert len(turns)==len(answers) and all(indexed[json.loads(raw)['answer_id']]==(s,t,raw) for s,t,raw in turns)
        objects=conn.execute('SELECT body,sha FROM dialogue_objects_v1').fetchall();runs=conn.execute('SELECT body,sha FROM dialogue_runs_v1').fetchall()
        assert all(pin(json.loads(body))==sha for body,sha in objects+runs)
        assert conn.execute('PRAGMA quick_check').fetchall()==[('ok',)]
    assert len(calls)==15 and all(len(json.loads(x['messages'][0]['content'])['excerpts'])==1 and x['model']=='fixture-not-language-model' for x in calls)
    assert all(r['new']['record']==c['new']['record'] for r,c in zip(after,correction))
    return {'contract':'dev244-application-dialogue-transport-component-v1','status':'COMPLETED','component_pass':True,'full_dl1_pass':False,'fixture':'scripted HTTP peer; no actual LLM', 'actual_http_calls':len(calls),'actual_llm_calls':0,'weight_updates':0,'sessions':3,'initial_conditional_results':len(initial),'cold_initial_recall_correct':len(before),'old_invalidated_after_correction':sum(r['old']['record'] is None for r in after),'cold_corrected_recall_correct':len(after),'cold_recall_processes':2,'journal_answers':len(answers),'journal_turns':len(turns),'dialogue_object_hashes':len(objects),'derivation_receipt_hashes':len(runs),'all_journal_answer_links_exact':True,'sqlite_integrity':'ok','teacher_calls_during_cold_recall':0,'recomputation_during_cold_recall':False,'plan_sha256':pin(cases()),'db_sha256':hashlib.sha256(db.read_bytes()).hexdigest(),'http_trace_sha256':pin(calls),'evidence_sha256':pin([initial,before,correction,after])}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--phase',choices=('learn','before','correct','after'));p.add_argument('--port',type=int);a=p.parse_args();w=a.output.resolve()
    if a.phase:
        if a.phase=='learn':learn(w,a.port)
        elif a.phase=='correct':correct(w,a.port)
        else:cold(w,a.port,after=a.phase=='after')
        return
    w.mkdir(parents=True,exist_ok=False);write(w/'plan.json',cases());lookup={t:pair for c in cases() for t,pair in c['texts'].items()};calls=[]
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            data=json.loads(self.rfile.read(int(self.headers['Content-Length'])));calls.append(data)
            content=json.loads(data['messages'][0]['content']);assert set(content)=={'instruction','excerpts'} and len(content['excerpts'])==1
            x,y=lookup[content['excerpts'][0]['text']];b=json.dumps({'choices':[{'message':{'content':json.dumps({'a':x,'b':y})}}]}).encode()
            self.send_response(200);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
        def log_message(self,*args):pass
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
        try:
            for phase in ('learn','before','correct','after'):
                subprocess.run([sys.executable,str(Path(__file__).resolve()),'--output',str(w),'--phase',phase,'--port',str(server.server_port)],check=True)
        finally:server.shutdown();t.join()
    write(w/'http.json',calls);report=audit(w,calls);write(w/'report.json',report);print(json.dumps(report,indent=2))
if __name__=='__main__':main()
