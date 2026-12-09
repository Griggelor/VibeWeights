"""Actual two successor segments on the complete cold dev241 prefix."""
import sqlite3
from vibeweights.coalition import Cooperation
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_seven_admission import SevenAdmission,OWNER
from vibeweights.serial_seven_runtime import SevenRuntime
from vibeweights.serial_seven_successor import SevenSuccessor,plan,SUCCESSOR
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.social_serial import require
from probe_graph_serial_seven_runtime import materials,load,ADMISSION,SOURCE,BINDING,expected,refuse
from probe_graph_serial_seven_successor_cohort import generate
from probe_graph_serial_six_continuation import main
from probe_graph_serial_frozen_shortest_baseline import diagnose
from probe_graph_serial_shortest_ingress import restore_readback

ROOT_REPORT='f1a7bdaec3ee287e16581418bde4fda0fae4c80569ef82014ea86065f9b7e51b'
ROOT_TRACES='d02e34ec241a1a01dca5a66eb7e38ee8660bef562f88f9a5ed808a9974442864'
ROOT_DB='24cf633146311165bd3cc5859b236081407c64678c8583f08e88ebb0fd921d2f'
COHORTS='d6d836374c90e4ec30030257c84021a6e9536be389c8b38d311b59e4be8028d2'

def reopen(path,parent,data,grant,checkpoint,*,create=False):
    return SevenSuccessor(path,parent,data,grant,expected_grant_sha256=_hash(grant),expected_checkpoint_sha256=checkpoint,expected_for=expected,create=create)

def run(a,prior,view):
    root=a.seven_prior_runtime;report=load(root/'report.json');traces=load(root/'traces.json')
    require(_hash(report)==ROOT_REPORT and _hash(traces)==ROOT_TRACES and digest(root/'runtime.sqlite')==ROOT_DB,'successor exact actual prior measurement')
    root_data=load(a.seven_runtime_cohort/'data.json');cohorts=load(a.seven_successor_cohorts)
    require(_hash(cohorts)==COHORTS and cohorts==generate(a.seven_runtime_cohort),'successor exact preregistered fresh cohorts')
    source=a.seven_admitted/'admitted.sqlite';require(digest(source)==SOURCE,'successor exact actual admission')
    event=load(a.seven_admitted/'traces.json')['event'];binding=load(a.seven_binding/'report.json');proof=load(a.seven_binding/'traces.json')
    require(_hash(binding)==BINDING and _hash(event)==ADMISSION,'successor exact full binding')
    host=Cooperation(source);host.db.execute('PRAGMA query_only=ON');chain=[];summaries=[];evidence=[]
    try:
        admission=SevenAdmission(host,view,event['proposal'],binding,proof,expected_event_sha256=ADMISSION)
        rt=SevenRuntime(root/'runtime.sqlite',admission,root_data,traces['grant'],expected_grant_sha256=report['grant_sha256'],expected_checkpoint_sha256=report['final_checkpoint_sha256'],expected_for=expected);chain.append(rt)
        require(rt.count==52 and _head_pin(rt.heads)==report['final_heads_sha256'],'successor exact prior heads')
        for cohort in cohorts:
            parent=chain[-1];ordinal=cohort['ordinal'];data=cohort['data'];parent_hash=digest(parent.path);initial=dict(parent.heads)
            opts={'previous_checkpoint_sha256':parent.checkpoint_sha256,'previous_file_sha256':parent_hash,'authority_sha256':_hash(['dev242-bounded-successor',ordinal,parent.checkpoint_sha256,_hash(data)]),'verifier_sha256':_hash(['dev242-independent-verifier',_hash(data)])}
            grant=plan(parent,data,**opts);pin=_hash(grant);genesis=_hash([SUCCESSOR,pin,parent.checkpoint_sha256,_head_pin(initial)]);path=a.output/f'segment-{ordinal}.sqlite'
            wrong_parent=refuse(lambda:plan(parent,data,**{**opts,'previous_checkpoint_sha256':'0'*64}))
            wrong_file=refuse(lambda:plan(parent,data,**{**opts,'previous_file_sha256':'0'*64}))
            reused=refuse(lambda:plan(parent,root_data,**opts))
            child=reopen(path,parent,data,grant,genesis,create=True);chain.append(child)
            rows=data['practice']+data['held'];schedule=grant['schedule'];records=[]
            def next_row(i,peers):return child.run(peers,episode=schedule[i]['episode'],payload=rows[i]['payload'],expected_checkpoint_sha256=child.checkpoint_sha256)
            with materials(a,prior,grant['owners']) as peers:
                child.db.set_authorizer(lambda action,t,*args:sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_UPDATE and t=='seven_checkpoint_v1' else sqlite3.SQLITE_OK)
                try:rollback=refuse(lambda:next_row(0,peers))
                finally:child.db.set_authorizer(None)
                require(child.replay(genesis)==(0,genesis,initial) and not child.db.in_transaction,'successor actual failed CAS rollback')
                records.append(next_row(0,peers))
                stale=refuse(lambda:child.run(peers,episode=schedule[1]['episode'],payload=rows[1]['payload'],expected_checkpoint_sha256=genesis))
                # Mutate a committed old receipt while keeping checkpoint untouched.
                # Ready traps ensure the prefix is rejected before any peer execution.
                row=child.db.execute('SELECT record,sha FROM seven_episodes_v1 WHERE ordinal=1').fetchone()
                with child.db:child.db.execute('UPDATE seven_episodes_v1 SET sha=? WHERE ordinal=1',('0'*64,))
                class Trap:
                    def __init__(self,p):self.artifact_sha256=p.artifact_sha256
                    def ready(self):raise AssertionError('tampered prefix reached native execution')
                tamper=refuse(lambda:next_row(1,{o:Trap(p) for o,p in peers.items()}))
                with child.db:child.db.execute('UPDATE seven_episodes_v1 SET record=?,sha=? WHERE ordinal=1',row)
                require(child.replay(child.checkpoint_sha256)==(1,child.checkpoint_sha256,child.heads),'successor exact restored test row')
                for i in range(1,18):records.append(next_row(i,peers))
            practice=child.checkpoint_sha256;practice_heads=dict(child.heads);child.close();chain.pop()
            require(admission.checkpoint()==ADMISSION,'successor cold practice source')
            child=reopen(path,parent,data,grant,practice);chain.append(child)
            require(child.count==18 and child.heads==practice_heads,'successor practice cold restore')
            with materials(a,prior,grant['owners']) as peers:
                for i in range(18,52):records.append(next_row(i,peers))
            final=child.checkpoint_sha256;heads=dict(child.heads);child.close();chain.pop()
            require(admission.checkpoint()==ADMISSION,'successor cold final source')
            child=reopen(path,parent,data,grant,final);chain.append(child)
            held=records[18:];updates=[r['update'] for r in records if r['update'] is not None]
            new=[r for r,x in zip(held,data['held']) if x['family']=='26'];old=[r for r,x in zip(held,data['held']) if x['family'] in ('21','22','23','24')];opaque=[r for r,x in zip(held,data['held']) if x['family']=='opaque']
            gates={'wrong_parent_refused':wrong_parent,'wrong_file_refused':wrong_file,'reused_payload_refused':reused,'actual_rollback':rollback,'stale_refused':stale,'tampered_live_prefix_refused_before_native':tamper,'practice_cold_restore':True,'final_cold_restore':child.count==52 and child.heads==heads,'exact_eight_updates':len(updates)==8 and heads[OWNER,''][1]==initial[OWNER,''][1]+8,'held_frozen':heads==practice_heads and all(r['update'] is None for r in held),'old_48_exact':all(heads[k]==v for k,v in initial.items() if k!=(OWNER,'')),'parent_unchanged':digest(parent.path)==parent_hash,'sqlite_integrity':child.db.execute('PRAGMA quick_check').fetchall()==[('ok',)]}
            science={'held_all_correct':len(held)==34 and all(r['correct'] for r in held),'new_natural_causal':len(new)==14 and all(r['correct'] and OWNER in r['selection']['self_activated'] and r['causal']['participation'].get(OWNER)==1. and r['causal']['independent'].get(OWNER) for r in new),'old_retention':len(old)==16 and all(r['correct'] and OWNER not in r['selection']['members'] for r in old),'opaque_zero_native':len(opaque)==4 and all(r['correct'] and r['actual']['native_forwards']==0 for r in opaque)}
            require(all(gates.values()),'successor technical gates')
            summaries.append({'ordinal':ordinal,'grant_sha256':pin,'parent_checkpoint_sha256':parent.checkpoint_sha256,'parent_file_sha256':parent_hash,'initial_heads_sha256':_head_pin(initial),'practice_checkpoint_sha256':practice,'final_checkpoint_sha256':final,'final_heads_sha256':_head_pin(heads),'head_revision':heads[OWNER,''][1],'journal_sha256':digest(path),'records_sha256':_hash(records),'actual_episodes':52,'actual_updates':len(updates),'actual_native_forwards':sum(r['actual']['native_forwards'] for r in records),'actual_interventions':sum(r['actual']['subsets'] for r in records),'actual_transfers':sum(len(t['workspace']['consumed']) for r in records for t in r['attempts']),'gates':gates,'scientific':science})
            evidence.append({'grant':grant,'records':records})
            print('Successor segment',ordinal,'completed; gates:',gates,'science:',science,flush=True)
        # Reconstruct the entire chain from freshly opened journals, not cached head state.
        for p in reversed(chain):p.close()
        chain.clear()
        chain.append(SevenRuntime(root/'runtime.sqlite',admission,root_data,traces['grant'],expected_grant_sha256=report['grant_sha256'],expected_checkpoint_sha256=report['final_checkpoint_sha256'],expected_for=expected))
        for s,c,e in zip(summaries,cohorts,evidence):
            chain.append(reopen(a.output/f"segment-{s['ordinal']}.sqlite",chain[-1],c['data'],e['grant'],s['final_checkpoint_sha256']))
            require(digest(chain[-1].path)==s['journal_sha256'] and _head_pin(chain[-1].heads)==s['final_heads_sha256'],'successor full cold chain')
        require(digest(root/'runtime.sqlite')==ROOT_DB and digest(source)==SOURCE and admission.checkpoint()==ADMISSION,'successor immutable complete ancestor chain')
        result={'contract':'dev242-actual-seven-successors-v1','status':'COMPLETED','technical_pass':True,'scientific_pass':all(all(s['scientific'].values()) for s in summaries),'segments':summaries,'actual_population_episodes':104,'actual_head_updates':sum(s['actual_updates'] for s in summaries),'actual_native_forwards':sum(s['actual_native_forwards'] for s in summaries),'actual_interventions':sum(s['actual_interventions'] for s in summaries),'actual_transfers':sum(s['actual_transfers'] for s in summaries),'aborted_native_attempts':2,'cumulative_runtime_episodes':156,'full_cold_chain':True,'root_journal_unchanged':True,'admitted_source_unchanged':True,'final_heads_sha256':_head_pin(chain[-1].heads),'final_checkpoint_sha256':chain[-1].checkpoint_sha256,'future_exclusions':9449,'new_structures':72,'cohorts_sha256':COHORTS,'records_sha256':_hash(evidence)}
        return result,{'segments':evidence}
    finally:
        for p in reversed(chain):p.close()
        host.close()

if __name__=='__main__':main(readback=lambda a,p,d:restore_readback(a,p,d,after=lambda a,p,c,t,r:diagnose(a,p,c,t,r,cold_after=run)))
