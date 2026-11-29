"""dev52: matched additive-growth trial using native latent instruction impulses.

No final holdout is used for learning or choosing admitted candidates. The
counterfactual arm copies the committed SQLite history before either arm runs.
"""
from vibeweights.coalition import Cooperation
from vibeweights.fragment_social_ports import OfflineMemo
from vibeweights.inner_span_task import InnerSpanCompetence
from vibeweights.inner_span_social import InnerSpanPortCore
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_revisions import history
from vibeweights.usage_adapters import validate_usage
from probe_real_fragment_social import Distractor, task

GROWTH_INSTRUCTIONS=[
 ['Evaluate the emotional judgment communicated by the initial account.',
  'Find whether the first writer describes a satisfying or disappointing outcome.',
  'Identify the evaluative polarity conveyed by the opening statement.',
  'Interpret the first passage as an expression of delight or dissatisfaction.'],
 ['Identify if the closing utterance is seeking information rather than conveying it.',
  'Does the latter utterance solicit a response or assert a fact?',
  'Determine if the final passage has interrogative grammatical force.',
  'Decide whether the second speaker is making an inquiry.'],
 ['Evaluate the first account for satisfaction and the closing utterance for interrogative force.',
  'Identify the evaluative polarity of the opening statement and whether the latter asks for a reply.',
  'Distinguish delight from dissatisfaction in the initial text and assertion from inquiry in the final text.',
  'Judge the opening writer’s approval and whether the second speaker solicits information.']]
GROWTH_TEXTS=[
 [('The violin repair restored its magnificent sound.',1),('The violin repair left it sounding dreadful.',0),
  ('The observatory tour was exceptionally rewarding.',1),('The observatory tour was a miserable waste of time.',0),
  ('The bakery delivered a wonderfully fresh loaf.',1),('The bakery delivered a stale and moldy loaf.',0),
  ('The diving instructor was reassuring and professional.',1),('The diving instructor was careless and hostile.',0)],
 [('Who packed the blue sleeping bag?',1),('The blue sleeping bag is packed.',0),
  ('Did the greenhouse survive the hail?',1),('The greenhouse survived the hail.',0),
  ('Where is the spare violin bow stored?',1),('The spare violin bow is stored upstairs.',0),
  ('Can we borrow the folding telescope?',1),('We borrowed the folding telescope.',0)]]
POLICY='learned-deference-v2'


def assess(pop,prefix,data,vectors,*,oracle_id,new_ids=(),learn=False):
    rows=[]
    for goal in range(3):
        for i,(a,b) in enumerate(zip(*data)):
            _,payload,oracle,_=task(goal,a,b)
            r=pop.run('source',f'{prefix}-{goal}-{i}',vectors[goal][i%len(vectors[goal])],
                payload,oracle,oracle_id=oracle_id,learn=learn,shots=int(learn),
                shot_recall=learn,seed=i,proposal_policy=POLICY)
            rows.append({'goal':goal,'case':i,'verified':r['verified'],
                'members':r['members'],'evaluated':r['evaluated_members'],
                'core_calls':r['core_calls'],'oracle_calls':r['oracle_calls'],
                'events':r['events'],'candidate':r['candidate'],'released':r['released'],
                'conflict':bool(r['proposal_coordination']['conflicts']),
                'yielded':r['peer_deference']['yielded']})
    def count_new(key):return sum(c in row[key] for row in rows for c in new_ids)
    return {'cases':len(rows),'passed':sum(r['verified'] for r in rows),
        'by_goal':{str(g):sum(r['verified'] for r in rows if r['goal']==g) for g in range(3)},
        'core_calls':sum(r['core_calls'] for r in rows),
        'oracle_calls':sum(r['oracle_calls'] for r in rows),
        'new_contributions':count_new('members'),'new_evaluations':count_new('evaluated'),
        'new_by_id':{c:sum(c in r['members'] for r in rows) for c in new_ids},
        'conflicts':sum(r['conflict'] for r in rows),
        'saved_calls':sum(len(set(r['yielded'])-set(r['evaluated'])) for r in rows),
        'rows':rows}


def growth_trial(db,root,cores,inner,admitted,source_sha,held_vectors,explore_vectors,held,usage,*,oracle_id):
    """Same genesis, inputs, policy, task draws, and shot budget; no forced participation."""
    width=len(held_vectors[0][0])
    def base(store):
        return SocialPopulation(store,[*[OfflineMemo(c) for c in cores],Distractor()],
            width=width,credit_policy='isolated-activation-v2',impulse_source_sha256=source_sha)
    def candidates(store):
        return [InnerSpanPortCore(f'latent-inner-p{port}',
                    InnerSpanCompetence(inner,path,evidence_store=store)) for port,path in admitted]
    def heads(store):
        return store.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
    def check_proofs(store,added):
        for c in added:validate_usage(store,c._expert.m['usage_evidence'])
    p=base(db);genesis=history(db.db,'source')[-1][1]
    control_path=root/'growth-control.sqlite'
    if control_path.exists():raise RuntimeError('control already exists')
    control=Cooperation(control_path)
    try:
        db.db.backup(control.db)
        q=base(control)
        if history(control.db,'source')[-1][1]!=genesis or heads(control)!=heads(db):
            raise RuntimeError('control genesis mismatch')
        before=assess(p,'growth-before',held,held_vectors,oracle_id=oracle_id)
        control_before=assess(q,'growth-before',held,held_vectors,oracle_id=oracle_id)
        if before!=control_before:raise RuntimeError('matched baseline mismatch')
        added=candidates(db);new_ids=tuple(c.id for c in added)
        old_heads=heads(db)
        grown=p.extend('source',added,expected_sha=genesis)
        if heads(db)!=old_heads:raise RuntimeError('old head rows changed at admission')
        check_proofs(db,added)
        neutral=assess(grown,'growth-neutral',held,held_vectors,oracle_id=oracle_id,new_ids=new_ids)
        control_neutral=assess(q,'growth-neutral',held,held_vectors,oracle_id=oracle_id)
        if any(c in row['evaluated'] for row in neutral['rows'] for c in new_ids):
            raise RuntimeError('neutral expert executed without experience')
        if any(neutral[k]!=control_neutral[k] for k in ('passed','by_goal','core_calls')):
            raise RuntimeError('neutral admission changed baseline')
        exploration=assess(grown,'growth-explore',usage,explore_vectors,oracle_id=oracle_id,new_ids=new_ids,learn=True)
        control_explore=assess(q,'growth-explore',usage,explore_vectors,oracle_id=oracle_id,learn=True)
        check_proofs(db,added)
        revision=history(db.db,'source')[-1][1]
        # Reconstruct both handles from persisted histories, including new
        # adapter manifests and live evidence, with no inherited memo cache.
        del grown,p,q,added
        reopened=Cooperation(root/'usage.sqlite')
        control_reopen=Cooperation(control_path)
        try:
            added=candidates(reopened);check_proofs(reopened,added)
            grown=SocialPopulation(reopened,[*base(reopened).cores.values(),*added],width=width,
                credit_policy='isolated-activation-v2',impulse_source_sha256=source_sha)
            if history(reopened.db,'source')[-1][1]!=revision:raise RuntimeError('growth revision lost')
            after=assess(grown,'growth-after',held,held_vectors,oracle_id=oracle_id,new_ids=new_ids)
            control_after=assess(base(control_reopen),'growth-after',held,held_vectors,oracle_id=oracle_id)
            check_proofs(reopened,added)
        finally:
            reopened.close();control_reopen.close()
        return {'status':'COMPLETED','genesis_sha':genesis,'revision_sha':revision,'added':list(new_ids),
            'old_head_rows_unchanged_at_admission':True,'restart_verified':True,
            'control':{'before':control_before,'neutral':control_neutral,'exploration':control_explore,'after':control_after},
            'grown':{'before':before,'neutral':neutral,'exploration':exploration,'after':after}}
    finally:control.close()
