"""Read-only private evidence for a selected reopened world hypothesis.

Separate from v1 training-material contract: historical evaluations are
retrospective host annotations, not prospective independent experiments.
Never authorizes weight updates or population admission.
"""
from dataclasses import asdict
from .dialogue_learning import DialogueLearning,pin,canonical,require
from .world_belief import NAMESPACE,current,object as world_object
from .world_competition import (rounds,historical_rounds,historical_observations,history_review,
                                prior_conflict,ids,MAX_ROUNDS,MAX_GENERATIONS)
from .semantic_dialogue import head
from .world_learning_material import WorldMaterialGrant

CONTRACT='world-generation-evidence-v1'
MAX_RECORDS=512

def collect(mode,grant,*,permit_private_export=False):
    require(type(grant) is WorldMaterialGrant and permit_private_export is True
            and mode.scope=='private:'+grant.owner and mode.access.expert==grant.owner,'private world generation evidence permission')
    d=DialogueLearning(mode.ledger,mode.access,scope=mode.scope,session=NAMESPACE)
    w,slot=grant.world,grant.slot
    def bound(rid,kind):
        r,m=world_object(d,rid,w,kind)
        require(m.get('slot')==slot,'exact world slot')
        return r,m
    def pair(r,m):
        return dict(record=r.id,record_sha256=pin(asdict(r)),metadata_sha256=pin(m),status=r.status)
    with d._transaction(write=False):
        root,m=current(d,w,slot)
        require(root is not None and root.id==grant.revision and root.status=='HYPOTHESIS'
                and m.get('meaning')=='comparatively-supported-working-hypothesis'
                and 0<m.get('comparison_generation',0)<MAX_GENERATIONS,'current reopened selected hypothesis required')
        old,om=bound(m['prior_conflict'],'model')
        c,cm=bound(m['candidate'],'candidate')
        require(root.previous==old.id and old.status=='CONFLICTED'
                and om['comparison_generation']==m['comparison_generation']
                and cm['base']==old.id and cm['base_sha256']==pin(om)
                and m['rule']==cm['rule'] and m['conditions']==cm['conditions']
                and root.parents==(old.id,c.id,*m['comparison_assessments'],m['historical_assessment'],m['source_turn']),
                'exact generation selection lineage')
        history=historical_rounds(d,old,om,w,slot)
        obs=historical_observations(d,old,om,w,slot)
        rr=rounds(d,old.id,w)
        require(2<=len(rr)==len(m['comparison_assessments'])<=MAX_ROUNDS,'all current comparisons required')
        targets=rr[0][1]['targets']
        require(2<=len(targets)<=8 and len(set(targets))==len(targets) and c.id in targets,
                'complete candidate cohort')
        h,hm=history_review(d,old,om,w,slot,targets)
        require(h is not None and h.id==m['historical_assessment']
                and all(v['verdict']=='support' for v in hm['verdicts'] if v['target']==c.id),
                'winner must account for every historical observation')
        groups={ob['source_group'] for _,ob in obs}
        scenarios={cm['scenario'] for _,cm,_,_,_,_ in history}
        for _,ob in obs:
            if ob['type']=='observation':
                _,pm=bound(ob['prediction'],'prediction');scenarios.add(pm['scenario'])
        comparisons=[];verdicts={t:[] for t in targets}
        for (r,rm),aid in zip(rr,m['comparison_assessments'],strict=True):
            a,am=bound(aid,'contest-assessment');o,ob=bound(am['observation'],'contest-observation')
            require(rm['base']==old.id and rm['base_sha256']==pin(om) and rm['targets']==targets
                    and am['base']==old.id and am['base_sha256']==pin(om) and am['contest']==r.id
                    and am['observation_sha256']==pin(ob) and ob['base']==old.id and ob['base_sha256']==pin(om)
                    and ob['contest']==r.id and ob['contest_sha256']==pin(rm)
                    and r.id<o.id<a.id<root.id and ob['source_group'] not in groups and rm['scenario'] not in scenarios
                    and [v['target'] for v in am['verdicts']]==targets
                    and [v['target'] for v in rm['predictions']]==targets,
                    'exact fresh complete prospective comparison')
            groups.add(ob['source_group']);scenarios.add(rm['scenario'])
            for e,v in zip(rm['predictions'],am['verdicts'],strict=True):
                ca,cb=bound(e['target'],'candidate');p,pb=bound(e['prediction'],'prediction')
                require(cb['base']==old.id and cb['base_sha256']==pin(om)
                        and pb['target']==ca.id and pb['target_sha256']==pin(cb)
                        and pin(pb)==e['prediction_sha256'] and pb['scenario']==rm['scenario']
                        and ca.id<p.id<r.id,'exact registered candidate expectation')
                verdicts[ca.id].append(v['verdict'])
            comparisons.append(dict(contest=pair(r,rm),observation=pair(o,ob),assessment=pair(a,am)))
        require(all(v=='support' for v in verdicts[c.id])
                and all('conflict' in vv for t,vv in verdicts.items() if t!=c.id)
                and not prior_conflict(d,w,slot,c.id),'exact noncontradicted selection')
        # Include every relevant standalone observation of the final candidate
        # cohort too, and any recorded assessment (including inconclusive).
        seeds={root.id,*[o.id for o,_ in obs]}
        for rid in ids(d,d.prefix+':observation:',512):
            _,ob=d.object(rid)
            if ob.get('world')!=w or ob.get('slot')!=slot:continue
            _,pb=bound(ob['prediction'],'prediction')
            if pb['target'] in targets:seeds.add(rid)
        for rid in ids(d,d.prefix+':assessment:',512):
            _,ab=d.object(rid)
            if ab.get('world')==w and ab.get('slot')==slot and ab.get('observation') in seeds:
                seeds.add(rid)
        # Preserve the exact append-only ancestor closure, including all
        # prior conflict roots, old candidate assessments, turns and pins.
        records={};pending=sorted(seeds)
        while pending:
            rid=pending.pop()
            if rid in records:continue
            require(len(records)<MAX_RECORDS,'bounded full generation provenance')
            r,meta=d.object(rid)
            require(r.id<=root.id,'no future evaluation or new observations')
            if meta.get('type')=='turn':
                require(meta['actor'] in ('user','assistant'),'recorded turn only')
            else:
                r,meta=bound(rid,meta['type'])
            records[rid]=dict(record=asdict(r),metadata=meta,record_sha256=pin(asdict(r)),metadata_sha256=pin(meta))
            pending.extend(r.parents)
            if r.previous is not None:pending.append(r.previous)
        payload=dict(contract=CONTRACT,grant=asdict(grant),scope=mode.scope,
            generation=m['comparison_generation'],selected={**pair(root,m),'rule':m['rule'],'conditions':m['conditions'],'candidate':c.id},
            original_conflict=om['conflict'],historical_observations=[pair(o,ob) for o,ob in obs],
            historical_comparisons=[dict(contest=pair(r,rm),observation=pair(o,ob),assessment=pair(a,am)) for r,rm,o,ob,a,am in history],
            retrospective_assessment=pair(h,hm),prospective_comparisons=comparisons,
            records=[records[k] for k in sorted(records)],historical_annotations_are_not_new_experiments=True,
            empirically_verified=False,training_authorized=False,global_sharing=False,admission=False,
            actual_parent_material_verified=False,future_evaluation_material_accepted=False)
    return dict(payload=payload,sha256=pin(payload))

def validate(mode,grant,bundle,*,permit_private_export=False):
    require(type(bundle) is dict and set(bundle)=={'payload','sha256'}
            and pin(bundle['payload'])==bundle['sha256'],'exact generation evidence digest')
    fresh=collect(mode,grant,permit_private_export=permit_private_export)
    require(canonical(bundle)==canonical(fresh),'world generation evidence stale or modified')
    return fresh['sha256']
