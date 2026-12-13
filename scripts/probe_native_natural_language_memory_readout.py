"""Fresh native natural language readout from current ledger statements.
Host-annotated fictional records; free native proposals only, never verified.
"""
import argparse,json,threading,hashlib,time
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from vibeweights.application import Application
from vibeweights.bootstrap import BootstrapExpert,BootstrapSpec
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_conversational_fact_offspring import canonical,dump,contains
from probe_native_conversation_comprehension import grade
ROOT=Path(__file__).resolve().parents[1]
WORLD='fictional-readout-484'
FACTS=(
 dict(id='bridge',anchor='Ostervale',subject='The pedestrian bridge in Ostervale',relation='is currently closed on',old='Mondays',value='Thursdays',
      questions=('On which day can walkers not use the Ostervale pedestrian bridge?','A walker plans a trip to Ostervale. Which weekday should they avoid crossing the pedestrian bridge?')),
 dict(id='keeper',anchor='Ostervale',subject='The keys to the Ostervale clock tower',relation='are held by',old='Tarin Mesk',value='Lena Rovin',
      questions=('Who has the keys to the clock tower in Ostervale?','Who should a visitor in Ostervale ask to unlock the clock tower?')),
 dict(id='packing',anchor='Nembaris',subject='The packing material for pottery at Nembaris market',relation='is',old='dry straw',value='cork shavings',
      questions=('What material is used for packing pottery at Nembaris market?','What protects pottery before it is transported from Nembaris market?')),
)
UNKNOWN=('Which day is the pedestrian bridge in Ostervall closed?','What is the height of the Ostervale clock tower?',
         'What does pottery cost at Nembaris market?','Who holds the keys to the Nembaris clock tower?')
def cohort():
    rows=[]
    for f in FACTS:
        for i,q in enumerate(f['questions']):
            rows.append(dict(id=f["id"]+'-'+str(i),question=q,kind='known',wanted='value',
                             anchors=[f['value']],forbidden=[f['old']]))
    for i,q in enumerate(UNKNOWN):
        rows.append(dict(id='unknown-'+str(i),question=q,kind='unknown',wanted='unknown',anchors=[]))
    require(len(rows)==10 and all(not contains(r['question'],tuple(f['value'] for f in FACTS)) for r in rows),'fresh questions')
    return rows

def run(key,output):
    import torch,sqlite3
    output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(484)
    model,tok,info=load_candidate(key,offline=True);before=model_hash(model);calls=[]
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            try:
                raw=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                require(self.path=='/v1/chat/completions' and raw['model']=='pinned-'+key and raw['max_tokens']==64 and len(raw['messages'])==1,'fixed native local request')
                message=raw['messages'][0];obj=json.loads(message['content'])
                require(set(obj)=={'contract','question','instruction','current_statements'},'context-only prompt')
                require(all(not contains(s,tuple(f['old'] for f in FACTS)) for s in obj['current_statements']),'no stale fact')
                x=tok.apply_chat_template([message],tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
                ids=x['input_ids'];n=ids.shape[1];require(0<n<=1024 and bool(torch.all(x['attention_mask']==1)),'native prefix bound')
                with torch.inference_mode():
                    y=model.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=64,do_sample=False,
                                     num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
                require(torch.equal(y[:,:n],ids),'native exact prefix')
                tail=y[0,n:].tolist();text=tok.decode(tail,skip_special_tokens=True)
                calls.append(dict(request=obj,prefix_sha256=tensor_hash(ids),tokens=tail,response=text,terminated=tail[-1] in info['eos']))
                body=json.dumps({'choices':[{'message':{'content':text}}]}).encode()
                self.send_response(200);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
            except Exception as e:
                calls.append(dict(server_error=str(e)));self.send_error(500)
        def log_message(self,*args):pass
    path=output/'journal.sqlite'
    rows=cohort();dump(output/'cohort.json',dict(facts=FACTS,rows=rows))
    report=dict(contract='dev484-native-natural-language-readout-v1',status='IN_PROGRESS',model=key,source=info,
                rows=[],current_revisions=[],training_steps=0,admission=False,full_DL1=False,source_unchanged=False)
    def persist():report['model_calls']=list(calls);dump(output/'report.json',report)
    persist()
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        server.daemon_threads=True
        th=threading.Thread(target=server.serve_forever,daemon=True);th.start()
        teacher=BootstrapExpert(BootstrapSpec('native-language','pinned-'+key,port=server.server_port,max_tokens=64,timeout=300))
        def app():return Application(ROOT,journal_path=path,dialogue_owner='fiction-test',dialogue_teacher=teacher,allow_dialogue_text=True)
        try:
            with app() as a:
                for f in FACTS:
                    fact=lambda v:dict(subject=f['subject'],relation=f['relation'],value=v)
                    p=a.semantic_fact('Earlier in our fictional setting: '+f['subject']+' '+f['relation']+' '+f['old']+'.',
                        world=WORLD,action='propose',fact=fact(f['old']),identity_anchor=f['anchor'])
                    old=a.semantic_fact('I adopt the earlier fictional statement.',world=WORLD,action='adopt',proposal_id=p['record'])
                    p=a.semantic_fact('Correction: '+f['subject']+' '+f['relation']+' '+f['value']+'.',
                        world=WORLD,action='propose',fact=fact(f['value']),expected=old['record'])
                    new=a.semantic_fact('I adopt the corrected fictional statement.',world=WORLD,action='adopt',
                                        proposal_id=p['record'],expected=old['record'])
                    require(new['status']=='SCOPED_ASSUMPTION','current fictional fact')
                    report['current_revisions'].append(dict(id=f['id'],old=old['record'],current=new['record']))
            with app() as a:
                for row in rows:
                    for arm in ('empty','named'):
                        x=a.semantic_contextual_readout(row['question'],world=WORLD,session='cold-'+arm,
                                                      context_mode=arm,permit_fact_context=True)
                        call=calls[-1];require(x['native_proposal']==call['response'] and x['verified'] is False,'actual native proposal')
                        wanted=row if arm=='named' else {**row,'wanted':'unknown','anchors':[]}
                        report['rows'].append(dict(id=row['id'],arm=arm,result=x,terminated=call['terminated'],
                            diagnostic_correct=grade(wanted,call['response'],call['terminated']),
                            actual_fact_anchor=grade(row,call['response'],call['terminated']) if row['kind']=='known' else False))
                        persist()
        finally:server.shutdown();th.join()
    with sqlite3.connect(path) as db:require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'journal integrity')
    def score(arm):
        rr=[x for x in report['rows'] if x['arm']==arm]
        require(len(rr)==10,'complete cohort')
        ids={r['id'] for r in rows if r['kind']=='known'}
        return dict(known_fact_anchor=sum(x['actual_fact_anchor'] for x in rr if x['id'] in ids),
                    known_diagnostic_correct=sum(x['diagnostic_correct'] for x in rr if x['id'] in ids),
                    unknown_diagnostic_correct=sum(x['diagnostic_correct'] for x in rr if x['id'] not in ids))
    summary={a:score(a) for a in ('empty','named')}
    report.update(status='COMPLETED',summary=summary,source_unchanged=model_hash(model)==before,
                  named_diagnostic_gate=summary['named']['known_fact_anchor']==6 and summary['named']['unknown_diagnostic_correct']==4,
                  independent_semantic_review_complete=False)
    require(report['source_unchanged'],'source immutability');persist()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','prepare','run'),required=True)
    p.add_argument('--model',choices=('phi','granite'));p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='check':print('fixed cohort',hashlib.sha256(canonical(cohort())).hexdigest(),flush=True)
    elif a.phase=='prepare':
        import torch
        torch.set_num_threads(2);load_candidate(a.model)
    else:run(a.model,a.output)
