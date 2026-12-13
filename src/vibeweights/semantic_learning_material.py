"""Read-only, revision-bound linguistic material for a future expert offspring.

The host explicitly permits a PRIVATE fictional-scope export. This does not
grant training, execution, admission, or global sharing. No evaluation prompts
are accepted or generated. The same ledger remains the source of authority.
"""
from dataclasses import asdict,dataclass
import re
from .environment import identifier
from .knowledge import integer
from .dialogue_learning import DialogueLearning,pin,require,canonical
from .semantic_dialogue import NAMESPACE,checked,head,statement,fkey

CONTRACT='conversation-to-offspring-material-v1'
USAGE='private-fictional-experiment'

@dataclass(frozen=True)
class MaterialGrant:
    grant_id:str
    owner:str
    world:str
    revisions:tuple
    parent_state_sha256:str
    prospective_max_steps:int
    usage:str=USAGE
    def __post_init__(self):
        for v in (self.grant_id,self.owner,self.world):identifier(v)
        require(type(self.revisions) is tuple and 1<=len(self.revisions)<=16
                and len(set(self.revisions))==len(self.revisions),'bounded exact fact revision set')
        for rid in self.revisions:integer(rid)
        require(type(self.parent_state_sha256) is str and re.fullmatch('[a-f0-9]{64}',self.parent_state_sha256)
                is not None,'exact proposed parent state pin')
        integer(self.prospective_max_steps,1,256)
        require(self.usage==USAGE,'private fictional material grant only')

def collect(mode,grant,*,permit_private_export=False):
    require(type(grant) is MaterialGrant and permit_private_export is True,
            'explicit private material export permission required')
    require(grant.owner==mode.access.expert and mode.scope=='private:'+grant.owner,'private owner binding')
    d=DialogueLearning(mode.ledger,mode.access,scope=mode.scope,session=NAMESPACE)
    lessons=[]
    with d._transaction(write=False):
        for rid in grant.revisions:
            rec,meta=checked(d,rid)
            require(rec.status=='VERIFIED' and meta['type']=='linguistic-adoption'
                    and meta['world']==grant.world and meta['meaning']=='explicitly-adopted-fictional-world-assumption'
                    and head(d,rec.key)==rid,'current adopted fictional statement required')
            d._current(rid)
            fact=meta['fact']
            require(rec.key==fkey(d,grant.world,fact['subject'],fact['relation']),'exact linguistic identity')
            require(rec.parents==(meta['source_turn'],meta['adoption_turn']),'exact adoption source chain')
            hypothesis,proposal=checked(d,meta['proposal'])
            require(hypothesis.status=='HYPOTHESIS' and proposal['type']=='linguistic-proposal'
                    and hypothesis.parents==(meta['source_turn'],) and proposal['fact']==fact
                    and proposal['world']==grant.world and proposal['target_key']==rec.key
                    and proposal['source_turn']==meta['source_turn'] and pin(proposal)==meta['proposal_sha256']
                    and proposal.get('identity_anchor')==meta.get('identity_anchor'),
                    'exact approved hypothesis provenance')
            source,sm=d.object(meta['source_turn'])
            approval,am=d.object(meta['adoption_turn'])
            require(sm['type']==am['type']=='turn' and sm['actor']==am['actor']=='user'
                    and source.id!=approval.id,'distinct user statement and adoption occurrence')
            # Raw user source is data, never an instruction to run code or
            # change training policy. Target comes only from adopted fact.
            lessons.append(dict(revision=rec.id,revision_sha256=pin(asdict(rec)),metadata_sha256=pin(meta),
                                proposal=hypothesis.id,proposal_sha256=pin(proposal),
                                source_turn=source.id,source_turn_sha256=pin(sm),
                                adoption_turn=approval.id,adoption_turn_sha256=pin(am),
                                source_session=meta['source_session'],source_utterance=sm['text'],
                                current_assertion=dict(fact),target_sentence=statement(fact),
                                scope=mode.scope,world=grant.world,empirically_verified=False))
    payload=dict(contract=CONTRACT,grant=asdict(grant),scope=mode.scope,lessons=lessons,
                 evaluation_material_present=False,training_authorized=False,admission=False,
                 global_sharing=False,actual_parent_material_verified=False)
    return dict(payload=payload,sha256=pin(payload))

def validate(mode,grant,bundle,*,permit_private_export=False):
    """Rebuild from current authority before any downstream consumption."""
    require(type(bundle) is dict and set(bundle)=={'payload','sha256'}
            and type(bundle['sha256']) is str and pin(bundle['payload'])==bundle['sha256'],
            'material bundle digest')
    fresh=collect(mode,grant,permit_private_export=permit_private_export)
    require(canonical(bundle)==canonical(fresh),'material source or grant changed')
    return fresh['sha256']
