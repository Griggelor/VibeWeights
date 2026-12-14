"""Read-only epistemic experience material from selected working world models.
Private experimental export only; hypothesis is NOT verified truth.
"""
from dataclasses import dataclass,asdict
import re
from .dialogue_learning import DialogueLearning,pin,canonical,require
from .knowledge import integer
from .environment import identifier
from .world_belief import NAMESPACE,current,object as world_object
from .world_competition import rounds

CONTRACT='world-model-experience-v1'

@dataclass(frozen=True)
class WorldMaterialGrant:
    grant_id:str
    owner:str
    world:str
    slot:str
    revision:int
    parent_state_sha256:str
    def __post_init__(self):
        for v in (self.grant_id,self.owner,self.world,self.slot):identifier(v)
        integer(self.revision)
        require(type(self.parent_state_sha256) is str and re.fullmatch('[a-f0-9]{64}',self.parent_state_sha256)
                is not None,'exact prospective parent pin')

def collect(mode,grant,*,permit_private_export=False):
    require(type(grant) is WorldMaterialGrant and permit_private_export is True
            and mode.scope=='private:'+grant.owner and mode.access.expert==grant.owner,'private world material permission')
    d=DialogueLearning(mode.ledger,mode.access,scope=mode.scope,session=NAMESPACE)
    w=grant.world
    def bound(rid,kind):
        r,m=world_object(d,rid,w,kind)
        require(m.get('slot')==grant.slot,'exact world slot')
        return r,m
    def receipt(r,m):
        return dict(record=r.id,record_sha256=pin(asdict(r)),metadata_sha256=pin(m),status=r.status)
    with d._transaction(write=False):
        root,m=current(d,w,grant.slot)
        require(root is not None and root.id==grant.revision and root.status=='HYPOTHESIS'
                and m['meaning']=='comparatively-supported-working-hypothesis','current comparatively supported hypothesis only')
        require(not m.get('comparison_generation',0),'reopened comparisons require a generation-aware material contract')
        old,om=bound(m['prior_conflict'],'model')
        c,cm=bound(m['candidate'],'candidate')
        require(old.status=='CONFLICTED' and root.previous==old.id and cm['base']==old.id and cm['base_sha256']==pin(om)
                and m['rule']==cm['rule'] and m['conditions']==cm['conditions']
                and root.parents==(old.id,c.id,*m['comparison_assessments'],m['source_turn']),
                'exact selection lineage')
        initial,im=bound(om['original_model'],'model')
        a,am=bound(om['conflict'],'assessment')
        require(am['target']==initial.id and am['verdict']=='conflict' and om['conflict_sha256']==pin(am)
                and old.previous==initial.id,'original conflict lineage')
        po,pm=bound(am['prediction'],'prediction')
        ob,obm=bound(am['observation'],'observation')
        require(pm['target']==initial.id and pm['target_sha256']==pin(im)
                and obm['prediction']==po.id and obm['prediction_sha256']==pin(pm)
                and am['observation_sha256']==pin(obm),'initial expectation and observation binding')
        history=dict(initial={**receipt(initial,im),'rule':im['rule'],'conditions':im['conditions']},
                     conflict=receipt(old,om),prediction={**receipt(po,pm),'scenario':pm['scenario'],'expectation':pm['expectation']},
                     observation={**receipt(ob,obm),'text':obm['observation'],'source_group':obm['source_group']},
                     assessment={**receipt(a,am),'verdict':am['verdict'],'rationale':am['rationale']})
        rr=rounds(d,old.id,w)
        require(2<=len(rr)==len(m['comparison_assessments']),'all comparison rounds required')
        comparisons=[];groups={obm['source_group']};targets=None;verdicts={}
        for (cr,crmeta),aid in zip(rr,m['comparison_assessments'],strict=True):
            ass,assm=bound(aid,'contest-assessment')
            o,oo=bound(assm['observation'],'contest-observation')
            require(crmeta['base']==old.id and crmeta['base_sha256']==pin(om)
                    and assm['contest']==cr.id and assm['base']==old.id and assm['observation_sha256']==pin(oo)
                    and oo['contest']==cr.id and oo['contest_sha256']==pin(crmeta)
                    and cr.id<o.id<ass.id<root.id and oo['source_group'] not in groups,
                    'exact prospective comparison lineage')
            groups.add(oo['source_group'])
            if targets is None:targets=crmeta['targets'];verdicts={t:[] for t in targets}
            require(crmeta['targets']==targets and [v['target'] for v in assm['verdicts']]==targets
                    and [p['target'] for p in crmeta['predictions']]==targets,'complete candidate coverage')
            predictions=[]
            for e,v in zip(crmeta['predictions'],assm['verdicts'],strict=True):
                candidate,candidate_m=bound(e['target'],'candidate')
                pr,prm=bound(e['prediction'],'prediction')
                require(candidate_m['base']==old.id and candidate_m['base_sha256']==pin(om)
                        and prm['target']==candidate.id and prm['target_sha256']==pin(candidate_m)
                        and pin(prm)==e['prediction_sha256'] and prm['scenario']==crmeta['scenario']
                        and pr.id<cr.id,'registered candidate prediction lineage')
                verdicts[candidate.id].append(v['verdict'])
                predictions.append(dict(candidate={**receipt(candidate,candidate_m),'rule':candidate_m['rule'],
                    'conditions':candidate_m['conditions']},prediction={**receipt(pr,prm),'expectation':prm['expectation']},
                    verdict=v['verdict'],rationale=v['rationale']))
            comparisons.append(dict(contest=receipt(cr,crmeta),scenario=crmeta['scenario'],
                observation={**receipt(o,oo),'text':oo['observation'],'source_group':oo['source_group']},
                assessment=receipt(ass,assm),predictions=predictions))
        require(c.id in verdicts and all(v=='support' for v in verdicts[c.id])
                and all('conflict' in vv for t,vv in verdicts.items() if t!=c.id),'exact comparative disposition')
        payload=dict(contract=CONTRACT,grant=asdict(grant),scope=mode.scope,
            current_hypothesis={**receipt(root,m),'rule':m['rule'],'conditions':m['conditions'],'candidate':c.id},
            history=history,comparisons=comparisons,empirically_verified=False,training_authorized=False,
            global_sharing=False,admission=False,actual_parent_material_verified=False,
            historical_experiments_present=True,future_evaluation_material_accepted=False)
    return dict(payload=payload,sha256=pin(payload))

def validate(mode,grant,bundle,*,permit_private_export=False):
    require(type(bundle) is dict and set(bundle)=={'payload','sha256'}
            and pin(bundle['payload'])==bundle['sha256'],'exact material digest')
    fresh=collect(mode,grant,permit_private_export=permit_private_export)
    require(canonical(bundle)==canonical(fresh),'world model material stale or modified')
    return fresh['sha256']
