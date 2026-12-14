"""Opt-in matched comparison of working world hypotheses, on the same ledger.

All semantic verdicts and observation provenance are trusted host annotations.
No model vote, truth promotion, neural selection or inference from scores.
"""
from .dialogue_learning import pin,require
from .knowledge import integer
from .environment import identifier
from .semantic_dialogue import phrase,head
from .world_belief import object,append,active_target

SHAPES={
    'contest-open':{'expected','predictions'},
    'contest-observe':{'contest','observation','source_group'},
    'contest-assess':{'contest','observation','verdicts','reviewer'},
    'contest-select':{'expected'},
    'contest-reopen':{'expected','rationale'},
    'contest-history-assess':{'expected','verdicts','reviewer'},
}
MAX_CANDIDATES=8
MAX_ROUNDS=8
MAX_GENERATIONS=3
MAX_HISTORICAL_OBSERVATIONS=48

def prefix(d,root):
    return d.prefix+':contest:'+str(root)+':'

def ids(d,p,limit):
    rows=d.db.execute('SELECT id FROM knowledge_heads_v1 WHERE scope=? AND key LIKE ? ORDER BY id LIMIT ?',
                      (d.scope,p+'%',limit+1)).fetchall()
    require(len(rows)<=limit,'world comparison history bound')
    return [x[0] for x in rows]

def rounds(d,root,world):
    out=[]
    for rid in ids(d,prefix(d,root),MAX_ROUNDS):
        rec,m=object(d,rid,world,'contest')
        require(m['base']==root,'contest base')
        out.append((rec,m))
    return out

def has_rounds(d,root):
    return bool(ids(d,prefix(d,root),MAX_ROUNDS))

def candidate_set(d,world,slot,root):
    out=[]
    for rid in ids(d,d.prefix+':candidate:',512):
        rec,m=d.object(rid)
        if m.get('world')!=world or m.get('slot')!=slot or m.get('base')!=root:continue
        active_target(d,world,slot,rid)
        out.append(rid)
    require(2<=len(out)<=MAX_CANDIDATES,'two to eight current competing candidates required')
    return out

def prior_conflict(d,world,slot,target):
    # Include any explicit adverse legacy assessment, not just favorable
    # receipts submitted to selection. Conservative finite audit.
    for rid in ids(d,d.prefix+':assessment:',512):
        _,m=d.object(rid)
        if m.get('world')==world and m.get('slot')==slot and m.get('target')==target:
            object(d,rid,world,'assessment')
            if m['verdict']=='conflict':return True
    return False


def history_key(d,root):
    return d.prefix+':contest-history:'+str(root)

def historical_rounds(d,root,m,world,slot):
    """Previous closed rounds, verified against their own immutable root."""
    generation=m.get('comparison_generation',0)
    require(type(generation) is int and 0<=generation<MAX_GENERATIONS,'bounded conflict generation')
    pins=m.get('prior_comparison_rounds',[])
    require(type(pins) is list and len(pins)<=generation*MAX_ROUNDS,'bounded historical comparison lineage')
    if not generation:
        require(not pins,'initial comparison has no prior rounds')
        return []
    previous,pm=object(d,m['previous_conflict'],world,'model')
    require(root.previous==previous.id and previous.status=='CONFLICTED'
            and pm['slot']==slot and pm.get('comparison_generation',0)==generation-1
            and m['original_model']==pm['original_model'] and m['conflict']==pm['conflict']
            and m['conflict_sha256']==pm['conflict_sha256'],'exact preceding conflict generation')
    inherited=historical_rounds(d,previous,pm,world,slot)
    expected=[x[0].id for x in inherited]+[x[0].id for x in rounds(d,previous.id,world)]
    require([x['contest'] for x in pins]==expected and len(expected)==len(set(expected)),
            'all prior comparison rounds retained')
    out=[]
    for p in pins:
        cr,cm=object(d,p['contest'],world,'contest')
        o,ob=object(d,p['observation'],world,'contest-observation')
        a,ab=object(d,p['assessment'],world,'contest-assessment')
        old,om=object(d,cm['base'],world,'model')
        require(cr.id<o.id<a.id<root.id and old.status=='CONFLICTED' and om['slot']==slot
                and all(v['slot']==slot and v['base']==old.id and v['base_sha256']==pin(om) for v in (cm,ob,ab))
                and ob['contest']==cr.id and ob['contest_sha256']==pin(cm)
                and ab['contest']==cr.id and ab['observation']==o.id and ab['observation_sha256']==pin(ob)
                and [v['target'] for v in ab['verdicts']]==cm['targets']
                and p==dict(contest=cr.id,observation=o.id,assessment=a.id,
                            contest_sha256=pin(cm),observation_sha256=pin(ob),assessment_sha256=pin(ab)),
                'exact historical matched comparison')
        out.append((cr,cm,o,ob,a,ab))
    return out

def historical_observations(d,root,m,world,slot):
    conflict,cm=object(d,m['conflict'],world,'assessment')
    o,ob=object(d,cm['observation'],world,'observation')
    require(pin(cm)==m['conflict_sha256'] and cm['slot']==slot and cm['verdict']=='conflict'
            and cm['target']==m['original_model'] and cm['observation_sha256']==pin(ob),
            'exact original adverse observation')
    rr=historical_rounds(d,root,m,world,slot)
    matched=[(r[2],r[3]) for r in rr]
    # Include standalone observations of the initial model and all previous
    # candidate sets, even if an old individual observation was not assessed.
    # Those targets are no longer active, so their evidence set is closed.
    targets={m['original_model'],*(t for _,c,_,_,_,_ in rr for t in c['targets'])}
    legacy=[]
    for rid in ids(d,d.prefix+':observation:',512):
        rec,meta=d.object(rid)
        if meta.get('world')!=world or meta.get('slot')!=slot:continue
        pr,pm=object(d,meta['prediction'],world,'prediction')
        if pm['target'] not in targets:continue
        rec,meta=object(d,rid,world,'observation')
        require(pm['slot']==slot and meta['prediction_sha256']==pin(pm)
                and rec.parents==(pr.id,meta['source_turn']) and pr.id<rec.id<root.id,
                'exact historical standalone observation')
        if rec.id!=o.id:legacy.append((rec,meta))
    result=[(o,ob),*matched,*legacy]
    require(len(result)<=MAX_HISTORICAL_OBSERVATIONS and len({r.id for r,_ in result})==len(result),
            'bounded distinct historical observations')
    return result

def history_review(d,root,m,world,slot,targets):
    rid=head(d,history_key(d,root.id))
    if rid is None:return None,None
    r,h=object(d,rid,world,'contest-history-assessment')
    obs=historical_observations(d,root,m,world,slot)
    expected=[(o.id,t) for o,_ in obs for t in targets]
    require(h['slot']==slot and h['base']==root.id and h['base_sha256']==pin(m)
            and h['targets']==targets and [(v['observation'],v['target']) for v in h['verdicts']]==expected
            and h['observations']==[dict(record=o.id,sha256=pin(ob)) for o,ob in obs]
            and r.parents==(root.id,*[o.id for o,_ in obs],*targets,h['source_turn']),
            'exact complete historical assessment')
    return r,h

def prior_rule_keys(d,root,m,world,slot):
    out=set()
    for _,cm,_,_,_,_ in historical_rounds(d,root,m,world,slot):
        for rid in cm['targets']:
            _,c=object(d,rid,world,'candidate')
            out.add(rule_key(c['rule'],c['conditions']))
    return out

def rule_key(rule,conditions):
    return tuple(' '.join(x.casefold().split()) for x in (rule,conditions))

def run(d,world,slot,root,m,user,uid,action,data):
    require(root is not None and root.status=='CONFLICTED','current conflict required for comparison')
    fields=dict(slot=slot,base=root.id,base_sha256=pin(m),source_turn=user.id)
    def event(kind,meta,status,parents,k):
        return append(d,k,world,kind,{**fields,**meta},status,parents)
    def checked_round(rid):
        rec,c=object(d,rid,world,'contest')
        require(c['slot']==slot and c['base']==root.id and c['base_sha256']==pin(m),
                'exact current contest')
        require(c['targets']==candidate_set(d,world,slot,root.id),'candidate set changed')
        return rec,c
    def read_observation(rec,c):
        oid=head(d,d.prefix+':contest-observation:'+str(rec.id))
        if oid is None:return None,None
        o,ob=object(d,oid,world,'contest-observation')
        require(ob['contest']==rec.id and ob['contest_sha256']==pin(c)
                and ob['base']==root.id and o.id>rec.id,'exact later contest observation')
        return o,ob
    def read_assessment(rec,c,o,ob):
        aid=head(d,d.prefix+':contest-assessment:'+str(rec.id))
        if aid is None:return None,None
        a,ab=object(d,aid,world,'contest-assessment')
        require(ab['contest']==rec.id and ab['observation']==o.id and ab['observation_sha256']==pin(ob)
                and ab['base']==root.id and a.id>o.id,'exact later contest assessment')
        require([v['target'] for v in ab['verdicts']]==c['targets'],'complete comparison verdicts')
        return a,ab
    if action=='contest-history-assess':
        require(data['expected']==root.id and m.get('comparison_generation',0)>0,'current reopened conflict required')
        require(not has_rounds(d,root.id) and head(d,history_key(d,root.id)) is None,'historical review must precede new tests')
        targets=candidate_set(d,world,slot,root.id);obs=historical_observations(d,root,m,world,slot)
        expected=[(o.id,t) for o,_ in obs for t in targets]
        vv=data['verdicts'];identifier(data['reviewer'])
        require(type(vv) is list and len(vv)==len(expected),'all historical observations and candidates required')
        clean=[]
        for v in vv:
            require(type(v) is dict and set(v)=={'observation','target','verdict','rationale'},'exact historical verdict shape')
            integer(v['observation']);integer(v['target']);require(v['verdict'] in ('support','conflict','inconclusive'),'explicit historical verdict')
            clean.append(dict(observation=v['observation'],target=v['target'],verdict=v['verdict'],rationale=phrase(v['rationale'],1500)))
        order={p:i for i,p in enumerate(expected)}
        require(all((v['observation'],v['target']) in order for v in clean),'exact historical coverage')
        clean.sort(key=lambda v:order[(v['observation'],v['target'])])
        require([(v['observation'],v['target']) for v in clean]==expected,'exact historical coverage')
        result=event('contest-history-assessment',dict(targets=targets,verdicts=clean,reviewer=data['reviewer'],
                     observations=[dict(record=o.id,sha256=pin(ob)) for o,ob in obs],
                     meaning='retrospective-host-annotations-not-new-experiments'),'OBSERVED',
                     (root.id,*[o.id for o,_ in obs],*targets,user.id),history_key(d,root.id))
        return result,{'comparison_status':'HISTORY_ASSESSED','comparison_generation':m['comparison_generation']}
    if action=='contest-open':
        require(data['expected']==root.id,'stale comparison conflict')
        existing=rounds(d,root.id,world);require(len(existing)<MAX_ROUNDS,'comparison round budget')
        targets=candidate_set(d,world,slot,root.id);pids=data['predictions']
        if m.get('comparison_generation',0):
            require(history_review(d,root,m,world,slot,targets)[0] is not None,'complete historical review required before new comparison')
        require(type(pids) in (tuple,list) and len(pids)==len(targets) and len(set(pids))==len(pids),
                'one prediction per candidate')
        entries=[]
        for rid in pids:
            integer(rid);p,b=object(d,rid,world,'prediction')
            t,tb=active_target(d,world,slot,b['target'])
            require(b['slot']==slot and p.status=='HYPOTHESIS' and b['target_sha256']==pin(tb)
                    and p.parents==(t.id,b['source_turn']) and p.id<user.id,'exact registered prediction')
            entries.append(dict(target=t.id,prediction=p.id,prediction_sha256=pin(b),scenario=b['scenario']))
        entries.sort(key=lambda e:e['target'])
        require([e['target'] for e in entries]==targets and len({e['scenario'] for e in entries})==1,
                'same scenario and complete candidate coverage')
        scenario=entries[0]['scenario']
        require(all(c['scenario']!=scenario for _,c in existing),'new comparison scenario required')
        if m.get('comparison_generation',0):
            require(all(c['scenario']!=scenario for _,c,_,_,_,_ in historical_rounds(d,root,m,world,slot)),
                    'previous comparison scenario cannot count as new')
            for _,ob in historical_observations(d,root,m,world,slot):
                if ob['type']=='observation':
                    _,prior_prediction=object(d,ob['prediction'],world,'prediction')
                    require(prior_prediction['scenario']!=scenario,'historical standalone scenario cannot count as new')
        result=event('contest',dict(targets=targets,scenario=scenario,predictions=entries),'HYPOTHESIS',
                     (root.id,*[e['prediction'] for e in entries],user.id),prefix(d,root.id)+uid)
        return result,{'comparison_status':'PREDICTIONS_REGISTERED'}
    if action=='contest-observe':
        rec,c=checked_round(data['contest'])
        require(read_observation(rec,c)[0] is None,'contest already observed')
        group=data['source_group'];identifier(group)
        _,conflict=object(d,m['conflict'],world,'assessment')
        require(group!=conflict['source_group'],'new observation group required')
        if m.get('comparison_generation',0):
            require(all(ob['source_group']!=group for _,ob in historical_observations(d,root,m,world,slot)),
                    'historical source group cannot count as new')
        for other,oc in rounds(d,root.id,world):
            _,ob=read_observation(other,oc)
            require(ob is None or ob['source_group']!=group,'observation group already used')
        result=event('contest-observation',dict(contest=rec.id,contest_sha256=pin(c),source_group=group,
                     observation=phrase(data['observation'],1500),meaning='host-reported-observation'),'OBSERVED',
                     (rec.id,user.id),d.prefix+':contest-observation:'+str(rec.id))
        return result,{'comparison_status':'OBSERVED'}
    if action=='contest-assess':
        rec,c=checked_round(data['contest']);o,ob=read_observation(rec,c)
        require(o is not None and data['observation']==o.id,'exact common observation required')
        require(read_assessment(rec,c,o,ob)[0] is None,'contest already assessed')
        vv=data['verdicts'];identifier(data['reviewer'])
        require(type(vv) is list and len(vv)==len(c['targets']),'complete assessment list')
        clean=[]
        for v in vv:
            require(type(v) is dict and set(v)=={'target','verdict','rationale'},'exact verdict shape')
            integer(v['target']);require(v['verdict'] in ('support','conflict','inconclusive'),'explicit verdict')
            clean.append(dict(target=v['target'],verdict=v['verdict'],rationale=phrase(v['rationale'],1500)))
        clean.sort(key=lambda v:v['target'])
        require([v['target'] for v in clean]==c['targets'],'exact candidate verdict coverage')
        result=event('contest-assessment',dict(contest=rec.id,observation=o.id,observation_sha256=pin(ob),
                     verdicts=clean,reviewer=data['reviewer'],meaning='host-annotated-comparison'),'OBSERVED',
                     (rec.id,o.id,user.id),d.prefix+':contest-assessment:'+str(rec.id))
        return result,{'comparison_status':'ASSESSED'}
    require(action in ('contest-select','contest-reopen') and data['expected']==root.id,'stale selection conflict')
    rr=rounds(d,root.id,world);targets=candidate_set(d,world,slot,root.id)
    def unresolved(reason):
        require(action!='contest-reopen','reopen requires complete unresolved comparison')
        return root,dict(comparison_status='UNRESOLVED',comparison_reason=reason,comparison_rounds=len(rr))
    if len(rr)<2:return unresolved('at least two distinct scenarios and source groups required')
    assessments=[];groups=set();verdicts={t:[] for t in targets};closed=[]
    historic_id,historic=history_review(d,root,m,world,slot,targets) if m.get('comparison_generation',0) else (None,None)
    if m.get('comparison_generation',0):require(historic_id is not None,'complete historical review required')
    for rec,_ in rr:
        rec,c=checked_round(rec.id);o,ob=read_observation(rec,c)
        if o is None:return unresolved('unobserved contest')
        a,ab=read_assessment(rec,c,o,ob)
        if a is None:return unresolved('unassessed contest')
        require(ob['source_group'] not in groups,'duplicate evidence group')
        groups.add(ob['source_group']);assessments.append(a.id)
        closed.append(dict(contest=rec.id,observation=o.id,assessment=a.id,contest_sha256=pin(c),
                           observation_sha256=pin(ob),assessment_sha256=pin(ab)))
        for v in ab['verdicts']:verdicts[v['target']].append(v['verdict'])
    winners=[t for t in targets if all(v=='support' for v in verdicts[t])
             and not prior_conflict(d,world,slot,t)
             and all('conflict' in verdicts[x] for x in targets if x!=t)]
    if historic is not None:
        winners=[t for t in winners if all(v['verdict']=='support' for v in historic['verdicts'] if v['target']==t)]
    if action=='contest-reopen':
        require(len(winners)!=1,'supported model must be selected rather than reopened')
        generation=m.get('comparison_generation',0)+1
        require(generation<MAX_GENERATIONS,'conflict generation budget exhausted')
        old_history=m.get('prior_comparison_rounds',[])
        rationale=phrase(data['rationale'],1500)
        result=append(d,root.key,world,'model',dict(slot=slot,rule=m['rule'],conditions=m['conditions'],
            meaning='conflicted-working-hypothesis',conflict=m['conflict'],conflict_sha256=m['conflict_sha256'],
            original_model=m['original_model'],previous_conflict=root.id,comparison_generation=generation,
            prior_comparison_rounds=old_history+closed,reopen_rationale=rationale,
            previous_history_assessment=None if historic_id is None else historic_id.id,source_turn=user.id),
            'CONFLICTED',(root.id,*assessments,*(() if historic_id is None else (historic_id.id,)),user.id),root.id)
        # Validate the resulting bounded history now, not only after the next
        # candidate set is created. Failure rolls back the entire operation.
        _,next_meta=object(d,result.id,world,'model')
        obs=historical_observations(d,result,next_meta,world,slot)
        return result,dict(comparison_status='REOPENED',comparison_generation=generation,
                           historical_comparison_rounds=len(old_history)+len(closed),historical_observations=len(obs))
    if len(winners)!=1:return unresolved('no uniquely supported noncontradicted model')
    c,cb=active_target(d,world,slot,winners[0])
    result=append(d,root.key,world,'model',dict(slot=slot,rule=cb['rule'],conditions=cb['conditions'],
                  meaning='comparatively-supported-working-hypothesis',candidate=c.id,
                  prior_conflict=root.id,comparison_assessments=assessments,source_turn=user.id,
                  **({} if historic_id is None else dict(historical_assessment=historic_id.id,comparison_generation=m['comparison_generation']))),
                  'HYPOTHESIS',(root.id,c.id,*assessments,*(() if historic_id is None else (historic_id.id,)),user.id),root.id)
    return result,dict(comparison_status='REVISED_HYPOTHESIS',comparison_rounds=len(rr),comparison_winner=c.id)
