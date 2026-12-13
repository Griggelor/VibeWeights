"""Actual native Granite-backed loopback language adapter through Application.

No scripted responses or target answers in the model's recall payload.
Host explicitly adopts correct fictional assertions; no truth/weight claims.
"""
import argparse,json,threading,hashlib
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from vibeweights.application import Application
from vibeweights.bootstrap import BootstrapExpert,BootstrapSpec
from vibeweights.abi import ContractError
from probe_native_bootstrap_comparison import load_candidate,model_hash,require
from probe_conversational_fact_offspring import contains,dump
ROOT=Path(__file__).resolve().parents[1]
WORLD='native-fictional-harbor'
SEED=475
ITEMS=(
 dict(id='lantern',text='In our fictional harbor at Velmora, the emergency lantern hangs above the eastern stairwell.',
      value=('eastern stairwell','east stairwell'),subject=('lantern','emergency light'),
      question='A sailor needs the emergency light in Velmora. Where should they look?'),
 dict(id='archive',text='In the fictional town of Neralis, Mira Talven is the custodian of the town archive.',
      value=('mira talven',),subject=('archive',),question='Who should a visitor approach to consult the archive in Neralis?'),
)
CORRECTION='Correction: the emergency lantern at Velmora harbor now hangs inside the western boathouse instead of above the eastern stairwell.'
NEW=('western boathouse','west boathouse')
UNKNOWN='What material is used for the roof of the fictional Neralis archive?'
def verify_proposal(result,item):
    f=result.get('statement',{});return (result['status']=='HYPOTHESIS' and
        contains(f.get('subject',''),item['subject']) and contains(f.get('value',''),item['value']) and
        not contains(f.get('subject','')+' '+f.get('relation',''),item['value']))
def run(output):
    import torch
    output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(SEED)
    m,t,info=load_candidate('granite',offline=True);before=model_hash(m);calls=[]
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            try:
                raw=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                require(self.path=='/v1/chat/completions' and raw['model']=='pinned-granite' and raw['stream'] is False
                        and raw['temperature']==0 and raw['max_tokens']==112 and len(raw['messages'])==1,'exact local adapter request')
                message=raw['messages'][0];obj=json.loads(message['content'])
                require(obj['mode'] in ('propose','recall'),'linguistic mode')
                if obj['mode']=='recall':
                    require(all(set(c)=={'record','subject','relation'} for c in obj['candidates']),'no stored value field')
                    for item in ITEMS:require(not any(contains(c['subject']+' '+c['relation'],item['value']) for c in obj['candidates']),'no original target value in key')
                    require(not any(contains(c['subject']+' '+c['relation'],NEW) for c in obj['candidates']),'no corrected value in key')
                x=t.apply_chat_template([message],tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
                n=x['input_ids'].shape[1];require(0<n<=1024,'actual prompt budget')
                with torch.inference_mode():
                    y=m.generate(input_ids=x['input_ids'],attention_mask=x['attention_mask'],max_new_tokens=112,do_sample=False,
                                 num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
                tail=y[0,n:].tolist();text=t.decode(tail,skip_special_tokens=True)
                calls.append(dict(request=obj,tokens=tail,response=text,terminated=tail[-1] in info['eos']))
                body=json.dumps({'choices':[{'message':{'content':text}}]}).encode()
                self.send_response(200);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
            except Exception as e:
                calls.append(dict(server_error=str(e)))
                self.send_error(500)
        def log_message(self,*args):pass
    report=dict(contract='dev475-native-semantic-dialogue-bridge-v1',status='IN_PROGRESS',source=info,
                records=[],recalls=[],correction=None,actual_native_model=True,source_unchanged=False,
                weight_updates=0,admission=False,social_population_evaluated=False,empirical_truth_promoted=False)
    path=output/'journal.sqlite'
    def persist():report['model_calls']=list(calls);dump(output/'report.json',report)
    persist()
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        server.daemon_threads=True
        th=threading.Thread(target=server.serve_forever,daemon=True);th.start()
        teacher=BootstrapExpert(BootstrapSpec('native-language','pinned-granite',port=server.server_port,max_tokens=112,timeout=300))
        def app():return Application(ROOT,journal_path=path,dialogue_owner='fiction-test',dialogue_teacher=teacher,allow_dialogue_text=True)
        def safe(a,text,**kw):
            try:return a.semantic_fact(text,world=WORLD,**kw)
            except ContractError as e:return dict(status='REJECTED',error=str(e),record=None)
        adopted={}
        try:
            with app() as a:
                for item in ITEMS:
                    p=safe(a,item['text'],session='original-conversation',action='propose',interpret_text=True)
                    approved=verify_proposal(p,item)
                    result=None
                    if approved:
                        result=safe(a,'I explicitly adopt the exact proposed fictional-world assertion.',session='original-conversation',action='adopt',proposal_id=p['record'])
                        if result['status']=='SCOPED_ASSUMPTION':adopted[item['id']]=result
                    report['records'].append(dict(item=item['id'],proposal=p,host_anchor_check=approved,adopted=result));persist()
            # Fresh Application/SQLite connection, no original conversation in model prompt.
            with app() as a:
                for item in ITEMS:
                    q=safe(a,item['question'],session='cold-new-conversation',action='recall',interpret_text=True)
                    report['recalls'].append(dict(item=item['id'],result=q,match=item['id'] in adopted and q.get('record')==adopted[item['id']]['record']))
                    persist()
                q=safe(a,UNKNOWN,session='cold-new-conversation',action='recall',interpret_text=True)
                report['unknown']=dict(result=q,abstained=q['status']=='UNKNOWN');persist()
                if 'lantern' in adopted:
                    old=adopted['lantern'];p=safe(a,CORRECTION,session='correction',action='propose',expected=old['record'],interpret_text=True)
                    approved=verify_proposal(p,dict(subject=('lantern','emergency light'),value=NEW))
                    report['correction']=dict(proposal=p,host_anchor_check=approved,adopted=None)
                    if approved:
                        b=safe(a,'I explicitly adopt this corrected fictional statement.',session='correction',action='adopt',
                               proposal_id=p['record'],expected=old['record'])
                        report['correction']['adopted']=b
                    persist()
            if report['correction'] and report['correction']['adopted'] and report['correction']['adopted']['status']=='SCOPED_ASSUMPTION':
                with app() as a:
                    q=safe(a,ITEMS[0]['question'],session='after-correction-cold',action='recall',interpret_text=True)
                    report['correction']['cold_recall']=q
                    report['correction']['match']=q.get('record')==report['correction']['adopted']['record']
                persist()
        finally:server.shutdown();th.join()
    import sqlite3
    with sqlite3.connect(path) as db:require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'journal integrity')
    report.update(status='COMPLETED',source_unchanged=model_hash(m)==before,model_calls=list(calls),
                  adopted_count=len(adopted),cold_recall_count=sum(x['match'] for x in report['recalls']),
                  limited_reference_gate=len(adopted)==2 and all(x['match'] for x in report['recalls']) and report['unknown']['abstained']
                  and bool(report['correction'] and report['correction'].get('match')),
                  independent_semantic_review_complete=False,full_DL1=False)
    require(report['source_unchanged'],'source immutability');persist()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','run'),required=True);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        import torch
        torch.set_num_threads(2);load_candidate('granite')
    else:run(a.output)
