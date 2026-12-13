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
}
MAX_CANDIDATES=8
MAX_ROUNDS=8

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
    if action=='contest-open':
        require(data['expected']==root.id,'stale comparison conflict')
        existing=rounds(d,root.id,world);require(len(existing)<MAX_ROUNDS,'comparison round budget')
        targets=candidate_set(d,world,slot,root.id);pids=data['predictions']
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
        result=event('contest',dict(targets=targets,scenario=scenario,predictions=entries),'HYPOTHESIS',
                     (root.id,*[e['prediction'] for e in entries],user.id),prefix(d,root.id)+uid)
        return result,{'comparison_status':'PREDICTIONS_REGISTERED'}
    if action=='contest-observe':
        rec,c=checked_round(data['contest'])
        require(read_observation(rec,c)[0] is None,'contest already observed')
        group=data['source_group'];identifier(group)
        _,conflict=object(d,m['conflict'],world,'assessment')
        require(group!=conflict['source_group'],'new observation group required')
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
    require(action=='contest-select' and data['expected']==root.id,'stale selection conflict')
    rr=rounds(d,root.id,world);targets=candidate_set(d,world,slot,root.id)
    def unresolved(reason):
        return root,dict(comparison_status='UNRESOLVED',comparison_reason=reason,comparison_rounds=len(rr))
    if len(rr)<2:return unresolved('at least two distinct scenarios and source groups required')
    assessments=[];groups=set();verdicts={t:[] for t in targets}
    for rec,_ in rr:
        rec,c=checked_round(rec.id);o,ob=read_observation(rec,c)
        if o is None:return unresolved('unobserved contest')
        a,ab=read_assessment(rec,c,o,ob)
        if a is None:return unresolved('unassessed contest')
        require(ob['source_group'] not in groups,'duplicate evidence group')
        groups.add(ob['source_group']);assessments.append(a.id)
        for v in ab['verdicts']:verdicts[v['target']].append(v['verdict'])
    winners=[t for t in targets if all(v=='support' for v in verdicts[t])
             and not prior_conflict(d,world,slot,t)
             and all('conflict' in verdicts[x] for x in targets if x!=t)]
    if len(winners)!=1:return unresolved('no uniquely supported noncontradicted model')
    c,cb=active_target(d,world,slot,winners[0])
    result=append(d,root.key,world,'model',dict(slot=slot,rule=cb['rule'],conditions=cb['conditions'],
                  meaning='comparatively-supported-working-hypothesis',candidate=c.id,
                  prior_conflict=root.id,comparison_assessments=assessments,source_turn=user.id),
                  'HYPOTHESIS',(root.id,c.id,*assessments,user.id),root.id)
    return result,dict(comparison_status='REVISED_HYPOTHESIS',comparison_rounds=len(rr),comparison_winner=c.id)
