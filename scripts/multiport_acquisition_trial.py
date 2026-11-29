"""Real multiport local requests, strict independent admission, matched additive trial."""
import random
from vibeweights.coalition import Cooperation
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence
from vibeweights.fragment_multiport import MultiPortFragmentCore,MultiPortMemo
from vibeweights.social_learning import SocialFragmentCore,SocialPopulation
from vibeweights.social_revisions import history
from vibeweights.multiport_usage import propose_multiport_usage,validate_multiport,ABI
from vibeweights.local_learning import fit_requested_adapter

def trial(root,db,store,cores,source_sha,seed,usage,admission,held,train_vectors,held_vectors,task,summaries,distractor):
    # Work on an independent copy; the dev67 evaluation population is unchanged.
    path=root/f'{seed}-acquisition.sqlite';work=Cooperation(path)
    control_path=root/f'{seed}-acquisition-control.sqlite'
    def heads(d):return d.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
    def population(d,added=()):
        return SocialPopulation(d,[*[MultiPortMemo(c) for c in cores],distractor(),*added],width=17,
            credit_policy='isolated-activation-v2',impulse_source_sha256=source_sha,reference_abi=ABI)
    def use(pop,schedule,prefix,oracle_id):
        rows=[]
        for i,(g,examples,shotseed) in enumerate(schedule):
            payload,oracle=task(g,examples)
            rows.append(pop.run('s',f'{prefix}-{i}',train_vectors[g][i%len(train_vectors[g])],payload,oracle,
                oracle_id=oracle_id,shots=int(i%4==0),empty_shots=int(i%4!=0),shot_recall=True,seed=shotseed,
                proposal_policy='learned-deference-v2',peer_credit_policy='counterfactual-shot-v1'))
        return rows
    def evaluate(pop,prefix,empty=0):
        rows=[]
        for g in range(7):
            for i,examples in enumerate(held):
                payload,oracle=task(g,examples)
                rows.append(pop.run('s',f'{prefix}-{g}-{i}',held_vectors[g][i//2],payload,oracle,
                    oracle_id='three-port-utility-v1',learn=False,empty_shots=empty,shot_recall=bool(empty),
                    seed=seed*1000+i,proposal_policy='learned-deference-v2'))
        return rows
    def snapshot(rows,ids=()):
        return {**summaries(rows),'new_contributions':sum(k in r['members'] for r in rows for k in ids),
            'new_verified_positive':sum(r['verified'] and r['marginal'].get(k,0)>0 for r in rows for k in ids),
            'by_goal':{str(g):summaries(rows[g*8:(g+1)*8]) for g in range(7)} if len(rows)==56 else None}
    def candidates(d,items):
        return [MultiPortFragmentCore(SocialFragmentCore(name,FragmentCompetence(enc,path,evidence_store=d)),port=port,count=3)
                for name,port,enc,path in items]
    try:
        db.db.backup(work.db);pop=population(work);genesis=history(work.db,'s')[-1][1]
        rng=random.Random(seed+10000)
        # New prior use, balanced requests and varied payloads, never forced membership.
        schedule=[(3+i%4,[rng.choice(group) for group in usage],rng.randrange(2**63)) for i in range(192)]
        rows=use(pop,schedule,'acquire','three-port-usage-v1')
        result={'status':'NO_CANDIDATE_ADMITTED','usage':snapshot(rows),'requests':{},'candidates':{},'admitted':[]}
        accepted=[]
        for depth,pooling in ((8,'token-l2-mean-v1'),(16,'last-l2-v1')):
            enc=FrozenPrefix(store,depth,pooling=pooling)
            name=f'candidate-{depth}';requests=propose_multiport_usage(work,enc,'s',oracle_id='three-port-usage-v1')
            result['requests'][name]=requests
            for req in requests:
                if req['status']!='REQUESTED':continue
                port=req['port'];cid=f'{name}-p{port}';out=root/f'{seed}-{cid}'
                spec=fit_requested_adapter(work,enc,req['id'],admission[port],
                    holdout_oracle='multiport-independent-admission-v1',output=out)
                row={'manifest':spec,'request_id':req['id'],'reloaded_passed':None}
                if spec['report']['admitted']:
                    expert=FragmentCompetence(enc,out,evidence_store=work)
                    row['reloaded_passed']=sum(expert.predict('usage-candidate',x)==y for x,y in admission[port])
                    if row['reloaded_passed']==len(admission[port]):accepted.append((cid,port,enc,out))
                result['candidates'][cid]=row
        result['admitted']=[v[0] for v in accepted]
        if not accepted:return result
        ids=tuple(result['admitted']);control=Cooperation(control_path)
        try:
            work.db.backup(control.db)
            q=population(control);before=evaluate(pop,'before');other=evaluate(q,'before')
            if before!=other:raise RuntimeError('acquisition matched genesis')
            old=heads(work);grown=pop.extend('s',candidates(work,accepted),expected_sha=genesis)
            if heads(work)!=old:raise RuntimeError('acquisition mutated prior heads')
            neutral=evaluate(grown,'neutral');control_neutral=evaluate(q,'neutral')
            if snapshot(neutral,ids)['new_contributions'] or snapshot(neutral)['passed']!=snapshot(control_neutral)['passed']:
                raise RuntimeError('acquisition neutral growth')
            # Identical further practice on prior-use corpus, never admission or final inputs.
            schedule=[(i%7,[rng.choice(group) for group in usage],rng.randrange(2**63)) for i in range(96)]
            training=snapshot(use(grown,schedule,'adapt','three-port-adapt-v1'),ids)
            control_training=snapshot(use(q,schedule,'adapt','three-port-adapt-v1'))
            revision=history(work.db,'s')[-1][1]
            del grown,q,pop
        finally:control.close()
        work.close();work=Cooperation(path);control=Cooperation(control_path)
        try:
            extra=candidates(work,accepted)
            for c in extra:validate_multiport(work,c._core._expert.m['usage_evidence'])
            if history(work.db,'s')[-1][1]!=revision:raise RuntimeError('acquisition revision lost')
            grown=population(work,extra);q=population(control);frozen=heads(work);other_frozen=heads(control)
            result.update(status='COMPLETED',revision_sha=revision,restart_verified=True,old_heads_unchanged_at_admission=True,
                grown={'before':snapshot(before),'neutral':snapshot(neutral,ids),'adaptation':training,
                       'after':snapshot(evaluate(grown,'after'),ids),'rescue':snapshot(evaluate(grown,'rescue',1),ids)},
                control={'before':snapshot(other),'neutral':snapshot(control_neutral),'adaptation':control_training,
                         'after':snapshot(evaluate(q,'after')),'rescue':snapshot(evaluate(q,'rescue',1))})
            if heads(work)!=frozen or heads(control)!=other_frozen:raise RuntimeError('acquisition final mutated heads')
        finally:control.close()
        return result
    finally:work.close()
