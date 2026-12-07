"""Read-only hash and row audit of three measured runtime journals."""
import argparse,json,sqlite3
from pathlib import Path
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require
from probe_graph_serial_seven_successor import ROOT_REPORT,ROOT_TRACES,ROOT_DB,COHORTS
from probe_graph_serial_seven_runtime import SOURCE

def load(p):return json.loads(Path(p).read_text())
def audit(root,measured,source,cohorts):
    report=load(measured/'report.json');evidence=load(measured/'traces.json')['segments'];prior=load(root/'report.json');traces=load(root/'traces.json')
    require(_hash(prior)==ROOT_REPORT and _hash(traces)==ROOT_TRACES and digest(root/'runtime.sqlite')==ROOT_DB and digest(source)==SOURCE,'audit exact source and root')
    require(_hash(load(cohorts))==COHORTS==report['cohorts_sha256'] and _hash(evidence)==report['records_sha256'] and report['technical_pass'] and report['scientific_pass'] and report['full_cold_chain'],'audit exact actual measured evidence')
    journals=[(root/'runtime.sqlite',prior,traces['grant'],traces['records'])]+[(measured/f"segment-{s['ordinal']}.sqlite",s,e['grant'],e['records']) for s,e in zip(report['segments'],evidence)]
    previous=None;total=steps=forwards=0;rows_summary=[];payloads=set()
    for path,s,g,records in journals:
        require(digest(path)==s['journal_sha256'] and _hash(g)==s['grant_sha256'] and _hash(records)==s['records_sha256'],'audit exact journal pins')
        if previous is not None:require(g['previous_file_sha256']==previous['file'] and g['previous_checkpoint_sha256']==previous['checkpoint'] and g['initial_heads_sha256']==previous['heads'],'audit exact successor ancestry')
        db=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
        try:
            require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'audit sqlite integrity')
            rows=db.execute('SELECT ordinal,episode,record,sha FROM seven_episodes_v1 ORDER BY ordinal').fetchall()
            require(len(rows)==len(records)==52 and db.execute('SELECT id,ordinal,sha,heads FROM seven_checkpoint_v1').fetchall()==[(1,52,s['final_checkpoint_sha256'],s['final_heads_sha256'])],'audit exact journal checkpoint')
            prev=None
            for i,(n,ep,raw,pin) in enumerate(rows):
                record=json.loads(raw);require(n==i+1 and record==records[i] and _hash(record)==pin and ep==record['episode'] and (prev is None or record['previous_checkpoint_sha256']==prev),'audit exact row chain')
                require(record['payload_sha256'] not in payloads,'audit unique inputs');payloads.add(record['payload_sha256']);prev=pin
                steps+=int(record['update'] is not None);forwards+=record['actual']['native_forwards']
            require(prev==s['final_checkpoint_sha256'],'audit exact final receipt hash')
            total+=len(rows);previous={'file':digest(path),'checkpoint':prev,'heads':s['final_heads_sha256']};rows_summary.append({'journal':path.name,'records':len(rows),**previous})
        finally:db.close()
    require(total==156 and steps==24 and forwards==1014,'audit measured cumulative counts')
    return {'contract':'dev242-three-journal-readonly-audit-v1','status':'COMPLETED','all_checks_pass':True,'actual_report_sha256':_hash(report),'actual_traces_sha256':_hash(load(measured/'traces.json')),'all_rows':total,'all_unique_payloads':len(payloads),'all_receipt_hashes_recomputed':True,'local_head_updates':steps,'native_forwards_recorded':forwards,'all_journals':rows_summary,'admitted_source_unchanged':digest(source)==SOURCE,'native_forwards_executed':0}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('root','measured','source','cohorts','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();result=audit(a.root,a.measured,a.source,a.cohorts);_write(a.output,result);print(json.dumps(result,indent=2))
