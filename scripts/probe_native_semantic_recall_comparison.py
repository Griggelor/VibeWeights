"""Actual language retrieval comparison through the existing Application.

Stable host-annotated keys isolate retrieval from extraction. Same stored
records, same frozen model, same fresh questions, legacy vs guarded. All facts
are fictional. No source values in recall payloads, no semantic admission.
"""
import argparse,json,threading,hashlib,time
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from vibeweights.application import Application
from vibeweights.bootstrap import BootstrapExpert,BootstrapSpec
from vibeweights.abi import ContractError
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_conversational_fact_offspring import contains,dump,canonical
ROOT=Path(__file__).resolve().parents[1]
WORLD='fresh-fictional-districts'
SEED=480
ITEMS=(
 dict(id='lift',anchor='Averwick',subject='Averwick observatory lift',relation='current entrance location',
      value='next to the cedar gate',text='At the fictional observatory in Averwick, the lift entrance is next to the cedar gate.'),
 dict(id='hours',anchor='Averwick',subject='Averwick observatory',relation='weekly closing day',
      value='Sunday',text='The fictional observatory in Averwick is closed every Sunday.'),
 dict(id='curator',anchor='Mervalen',subject='Mervalen sculpture museum',relation='current curator',
      value='Sera Nolin',text='At the fictional sculpture museum in Mervalen, Sera Nolin is the current curator.'),
)
QUERIES=(
 ('lift-direct','Where is the lift entrance at the Averwick observatory?','lift'),
 ('lift-paraphrase','A visitor with limited mobility has arrived at Averwick observatory. Where should they go to get to the lift?','lift'),
 ('hours-direct','Which day does the Averwick observatory close every week?','hours'),
 ('hours-paraphrase','On what day should someone avoid visiting the observatory in Averwick?','hours'),
 ('curator-direct','Who is the current curator of the Mervalen sculpture museum?','curator'),
 ('curator-paraphrase','Who should a visitor contact about curatorial work at the museum in Mervalen?','curator'),
 ('near-lift','Where is the lift entrance at the Averwyck observatory?',None),
 ('near-curator','Who runs the sculpture museum in Mervalin?',None),
 ('wrong-price','How much is a ticket at the Averwick observatory?',None),
 ('wrong-roof','What is the roof of the observatory in Averwick made of?',None),
 ('wrong-address','What street is the sculpture museum in Mervalen on?',None),
)
CORRECTION='Correction: the lift entrance at Averwick observatory has moved to beside the stone arch. Do not use the former entrance.'
NEW='beside the stone arch'
VALUES=tuple(x['value'] for x in ITEMS)+(NEW,)
def cohort():
    require(len({x['id'] for x in ITEMS})==3 and len({q[0] for q in QUERIES})==11,'fixed cohort')
    require(all(not contains(q,VALUES) for _,q,_ in QUERIES),'independent questions without target anchors')
    require(all(not contains(x['subject']+' '+x['relation']+' '+x['anchor'],VALUES) for x in ITEMS),'no value in stored key')
    return dict(items=ITEMS,queries=QUERIES,correction=CORRECTION,new=NEW)
def run(key,output):
    import torch,sqlite3
    output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(SEED)
    co=cohort();dump(output/'cohort.json',co)
    model,tok,info=load_candidate(key,offline=True);before=model_hash(model);calls=[]
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            try:
                request=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                require(self.path=='/v1/chat/completions' and request['model']=='pinned-'+key and request['temperature']==0
                        and request['stream'] is False and request['max_tokens']==96 and len(request['messages'])==1,'fixed native local request')
                message=request['messages'][0];obj=json.loads(message['content'])
                require(obj['mode'] in ('recall','select','verify-relation','revision','propose'),'exact language mode')
                if obj['mode'] in ('recall','select','verify-relation'):
                    rows=obj.get('candidates',[obj.get('candidate')])
                    for r in rows:
                        require(set(r) in ({'record','subject','relation'},{'record','subject','relation','anchor'}),'key only')
                        require(not contains(' '.join(str(v) for v in r.values()),VALUES),'no actual target value in key')
                    require(not contains(obj.get('question',obj.get('utterance','')),VALUES),'no target value in recall question')
                if obj['mode']=='revision':
                    require(not contains(' '.join(str(v) for v in obj['target'].values()),VALUES),'no target value in correction key')
                x=tok.apply_chat_template([message],tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
                ids=x['input_ids'];n=ids.shape[1];require(0<n<=1024 and bool(torch.all(x['attention_mask']==1)),'native prefix bound')
                start=time.monotonic()
                with torch.inference_mode():
                    y=model.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=96,do_sample=False,
                                     num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
                require(torch.equal(y[:,:n],ids),'native exact prefix')
                tail=y[0,n:].tolist();text=tok.decode(tail,skip_special_tokens=True)
                calls.append(dict(request=obj,prefix_sha256=tensor_hash(ids),tokens=tail,response=text,
                                  terminated=tail[-1] in info['eos'],seconds=time.monotonic()-start))
                body=json.dumps({'choices':[{'message':{'content':text}}]}).encode()
                self.send_response(200);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
            except Exception as e:
                calls.append(dict(server_error=str(e)));self.send_error(500)
        def log_message(self,*args):pass
    report=dict(contract='dev480-native-semantic-recall-comparison-v1',status='IN_PROGRESS',model=key,source=info,
                cohort_sha256=hashlib.sha256(canonical(co)).hexdigest(),adoptions=[],extraction_diagnostics=[],recall=[],
                post_correction=[],correction=None,actual_native_model=True,weight_updates=0,admission=False,
                social_population_evaluated=False,source_unchanged=False,full_DL1=False)
    path=output/'journal.sqlite'
    def persist():report['model_calls']=list(calls);dump(output/'report.json',report)
    persist()
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        server.daemon_threads=True
        th=threading.Thread(target=server.serve_forever,daemon=True);th.start()
        teacher=BootstrapExpert(BootstrapSpec('native-language','pinned-'+key,port=server.server_port,max_tokens=96,timeout=300))
        def app():return Application(ROOT,journal_path=path,dialogue_owner='fiction-test',dialogue_teacher=teacher,allow_dialogue_text=True)
        def safe(a,text,**kw):
            try:return a.semantic_fact(text,world=WORLD,**kw)
            except ContractError as e:return dict(status='REJECTED',error=str(e),record=None)
        adopted={}
        def evaluate(a,qid,q,wanted,arm,phase):
            start=len(calls)
            x=safe(a,q,session=phase,action='recall',interpret_text=True,guarded_match=arm=='guarded')
            expected=adopted.get(wanted)
            good=(x['status']=='UNKNOWN' and x['record'] is None) if wanted is None else (
                 expected is not None and x['status']=='SCOPED_ASSUMPTION' and x.get('record')==expected['record']
                 and x.get('statement')==expected['statement'])
            return dict(id=qid,arm=arm,expected=wanted,result=x,correct=good,model_calls=len(calls)-start)
        try:
            with app() as a:
                for item in ITEMS:
                    # Independent actual extraction diagnostic, not used as
                    # oracle nor adopted; typed reference keys isolate recall.
                    x=safe(a,item['text'],session='extraction-diagnostic',action='propose',interpret_text=True,
                           identity_anchor=item['anchor'])
                    report['extraction_diagnostics'].append(dict(item=item['id'],result=x))
                    p=safe(a,item['text'],session='reference-conversation',action='propose',
                           fact={k:item[k] for k in ('subject','relation','value')},identity_anchor=item['anchor'])
                    require(p['status']=='HYPOTHESIS','typed fixture proposition')
                    h=safe(a,'I explicitly adopt this exact fictional statement.',session='reference-conversation',action='adopt',proposal_id=p['record'])
                    require(h['status']=='SCOPED_ASSUMPTION','typed fixture adoption')
                    adopted[item['id']]=h;report['adoptions'].append(dict(item=item['id'],result=h));persist()
            with app() as a:
                for qid,q,wanted in QUERIES:
                    for arm in ('legacy','guarded'):
                        report['recall'].append(evaluate(a,qid,q,wanted,arm,'cold-recall-'+arm));persist()
                prior=adopted['lift']
                p=safe(a,CORRECTION,session='correction',action='propose',expected=prior['record'],interpret_text=True,revision_bound=True)
                correct=p['status']=='HYPOTHESIS' and p.get('statement')=={**prior['statement'],'value':NEW}
                report['correction']=dict(proposal=p,exact_replacement=correct,adopted=None)
                if correct:
                    new=safe(a,'I explicitly adopt this corrected fictional statement.',session='correction',action='adopt',proposal_id=p['record'],expected=prior['record'])
                    report['correction']['adopted']=new
                    if new['status']=='SCOPED_ASSUMPTION':adopted['lift']=new
                persist()
            if report['correction']['adopted'] and report['correction']['adopted']['status']=='SCOPED_ASSUMPTION':
                with app() as a:
                    for qid,q,wanted in QUERIES:
                        if wanted in ('lift','hours'):
                            report['post_correction'].append(evaluate(a,qid,q,wanted,'guarded','cold-after-correction'));persist()
        finally:server.shutdown();th.join()
    with sqlite3.connect(path) as db:require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'journal integrity')
    def score(arm):
        rows=[x for x in report['recall'] if x['arm']==arm]
        require(len(rows)==11,'complete recall rows')
        return dict(known=sum(x['correct'] for x in rows if x['expected'] is not None),
                    unknown=sum(x['correct'] for x in rows if x['expected'] is None),
                    model_calls=sum(x['model_calls'] for x in rows))
    summary={a:score(a) for a in ('legacy','guarded')}
    post=len(report['post_correction'])==4 and all(x['correct'] for x in report['post_correction'])
    report.update(status='COMPLETED',summary=summary,post_correction_pass=post,
                  guarded_diagnostic_gate=summary['guarded']['known']==6 and summary['guarded']['unknown']==5 and post,
                  source_unchanged=model_hash(model)==before,independent_semantic_review_complete=False)
    require(report['source_unchanged'],'source immutability');persist()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','prepare','run'),required=True)
    p.add_argument('--model',choices=('phi','granite'));p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='check':print('fixed cohort',hashlib.sha256(canonical(cohort())).hexdigest(),flush=True)
    elif a.phase=='prepare':
        import torch
        torch.set_num_threads(2);load_candidate(a.model)
    else:run(a.model,a.output)
