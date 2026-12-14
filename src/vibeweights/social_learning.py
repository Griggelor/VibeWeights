"""Experiential local social heads, using the existing Cooperation database.

Bounded additive numeric reference, not a general latent ABI. No competence
labels, routing targets or peer IDs in head inputs. The oracle assesses actual
group outputs and leave-one-out counterfactuals; only local observations train.
"""
import json
import math
import random
import re
import torch
from .abi import ContractError
from .coalition import Cooperation, Op
from .environment import identifier
from .qwen3_fragments import _hash
from . import social_revisions
from . import social_proposals
from . import social_composite
from . import social_deference
from . import social_conflicts
from . import social_head_replay
from . import social_quadratic
from . import social_peer_credit

CONTRACT='social-episodes-v1'
SELF_THRESHOLD=.35
INVITE_THRESHOLD=.2
ACCEPT_THRESHOLD=-.1
LOCAL_PROBE_REVISION_LIMIT=32
CREDIT_POLICIES=('native-text-social-v1','leave-one-out-v1','isolated-activation-v2','serial-causal-v1','serial-multiport-causal-v1','serial-consent-causal-v1','serial-context-causal-v1','serial-context-four-causal-v1','serial-context-acquired-experiment-v1','serial-context-acquired-persistent-v1','serial-context-six-experiment-v1','serial-context-six-persistent-v1')


def _activation_target(delta,policy):
    if policy=='directional-v1':
        # Preserve neutral evidence and the sign of measured solo utility.
        return float(delta>1e-12)-float(delta< -1e-12)
    return max(-1.,min(1.,delta))


def _vector(x,*,limit=128):
    if type(x) not in (tuple,list) or not 1<=len(x)<=limit or any(
        type(v) not in (int,float) or not math.isfinite(v) or abs(v)>1e6 for v in x):
        raise ContractError('social numeric vector')
    return tuple(x)


class AffineSocialCore:
    """Immutable analytic reference core; its coefficients are never head inputs."""
    def __init__(self,id,matrix,bias):
        self.id=identifier(id)
        w=torch.tensor(matrix,dtype=torch.float32);b=torch.tensor(bias,dtype=torch.float32)
        if w.ndim!=2 or b.shape!=(w.shape[0],) or not 1<=w.shape[0]<=64 or not 1<=w.shape[1]<=128 or not torch.isfinite(w).all() or not torch.isfinite(b).all():
            raise ContractError('social core shape')
        self._w=w.clone();self._b=b.clone()
        self.output_width=w.shape[0]
        self.artifact_sha256=_hash({'op':'affine','w':w.tolist(),'b':b.tolist()})

    def logical_workload(self,payload):
        if len(payload)!=self._w.shape[1]:raise ContractError('social affine input width')
        return {'source':None,'segments':[],'blocks':0,'readout_macs':self._w.numel()}

    @torch.inference_mode()
    def contribute(self,payload):
        if _hash({'op':'affine','w':self._w.tolist(),'b':self._b.tolist()})!=self.artifact_sha256:
            raise ContractError('social core changed')
        if len(payload)!=self._w.shape[1]:raise ContractError('social affine input width')
        return tuple((self._w@torch.tensor(payload,dtype=torch.float32)+self._b).tolist())


class SocialFragmentCore:
    """Bridge the admitted A1 readout to social participation, without topic gate.

    Only previously admitted experimental fragments qualify; the old metadata
    head is not consulted. The new social head has no topic label as a feature.
    Binary prediction is a one-dimensional additive reference contribution.
    """
    def __init__(self,id,competence):
        from .fragment_adapters import FragmentCompetence
        if not isinstance(competence,FragmentCompetence):raise ContractError('admitted fragment required')
        self.id=identifier(id);self._expert=competence
        self.output_width=1
        self.artifact_sha256=_hash(competence.m)
        self._tensor_sha=_hash({k:v.tolist() for k,v in sorted(competence.t.items())})

    def assert_live(self):
        e=self._expert
        if (_hash(e.m)!=self.artifact_sha256 or
            _hash({k:v.tolist() for k,v in sorted(e.t.items())})!=self._tensor_sha):
            raise ContractError('social fragment adapter changed')
        e.assert_usage_live()

    @torch.inference_mode()
    def contribute(self,payload):
        self.assert_live()
        e=self._expert
        if any(type(x) is not int for x in payload):raise ContractError('fragment token input')
        x=e.encoder.features(payload)
        return (float((e.t['w']@x+e.t['b']).item()>0),)


class SocialPopulation:
    """Local utility heads + learned per-peer invitation heads.

    All see the same unit-bounded numeric impulse. Selection by local scores,
    no central ranking. Additive group execution is a restricted test ABI.
    A shot is an explicit experimental inclusion, not a forced positive reward.
    """
    def __init__(self,cooperation,cores,*,width,credit_policy='leave-one-out-v1',impulse_source_sha256=None,head_policy='online-sgd-v1',reference_abi=None,self_credit_policy='magnitude-v1',experimental_policy=None):
        if not isinstance(cooperation,Cooperation) or type(width) is not int or not 1<=width<=64:
            raise ContractError('social store/width')
        if credit_policy not in CREDIT_POLICIES:raise ContractError('social credit policy')
        if impulse_source_sha256 is not None and (type(impulse_source_sha256) is not str or not re.fullmatch('[0-9a-f]{64}',impulse_source_sha256)):
            raise ContractError('social impulse source identity')
        if self_credit_policy not in ('magnitude-v1','directional-v1') or (self_credit_policy!='magnitude-v1' and credit_policy!='isolated-activation-v2'):
            raise ContractError('social self credit policy')
        self.self_credit_policy=self_credit_policy
        self.impulse_source_sha256=impulse_source_sha256
        if head_policy not in ('online-sgd-v1',social_head_replay.POLICY,social_head_replay.STRATIFIED_POLICY,social_quadratic.POLICY):raise ContractError('social head policy')
        self.head_policy=head_policy
        self.head_width=social_quadratic.feature_width(width) if head_policy==social_quadratic.POLICY else width
        self._cooperation=cooperation;self.db=cooperation.db;self.width=width;self.credit_policy=credit_policy
        cores=tuple(cores)
        if not 1<=len(cores)<=32:raise ContractError('social population bounds')
        self.cores={}
        for c in cores:
            if (identifier(c.id) in self.cores or not isinstance(c.artifact_sha256,str) or
                not re.fullmatch('[0-9a-f]{64}',c.artifact_sha256) or type(c.output_width) is not int or
                not 1<=c.output_width<=64 or not callable(c.contribute)):
                raise ContractError('social core contract')
            self.cores[c.id]=c
        widths={c.output_width for c in cores}
        if len(widths)!=1:raise ContractError('social common output width')
        self.output_width=widths.pop()
        if reference_abi is not None and (reference_abi!='signed-binary-multiport-v1' or not 3<=self.output_width<=8 or impulse_source_sha256 is None or credit_policy!='isolated-activation-v2'):
            raise ContractError('social reference ABI')
        self.reference_abi=reference_abi
        if experimental_policy is not None and (experimental_policy!='blind-fragment-v1' or reference_abi!='signed-binary-multiport-v1'):
            raise ContractError('social experimental population policy')
        from .blind_fragment import BlindFragmentCore
        from .looped_wsp_social import LoopedPortCore
        from .olmicro_social import OlmicroPortCore
        from .graph_native_core import GraphNativeCore
        from .graph_wsp_serial import GraphWspSerialCore
        if any(isinstance(c,(BlindFragmentCore,LoopedPortCore,OlmicroPortCore,GraphNativeCore,GraphWspSerialCore)) for c in cores) and experimental_policy!='blind-fragment-v1':
            raise ContractError('blind fragment requires experimental population' if any(isinstance(c,BlindFragmentCore) for c in cores) else 'constructed core requires experimental population')
        self.experimental_policy=experimental_policy
        from . import social_serial,social_native_text
        if credit_policy==social_native_text.POLICY:social_native_text.validate_population(self)
        elif any(isinstance(c,social_native_text.TextPeer) for c in cores):raise ContractError('text peer requires native text policy')
        serial=credit_policy in social_serial.POLICIES
        if serial:
            if reference_abi is not None or experimental_policy is not None or head_policy!='online-sgd-v1':
                raise ContractError('serial reference population policy')
            social_serial.validate_population(self)
            social_serial.install_journal(self.db)
        elif any(isinstance(c,social_serial.SerialPeer) for c in cores):
            raise ContractError('serial peer requires serial causal policy')
        self.identities={k:c.artifact_sha256 for k,c in sorted(self.cores.items())}
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS social_episodes_v1(
          session TEXT NOT NULL, episode TEXT NOT NULL, spec_sha TEXT NOT NULL,
          receipt TEXT NOT NULL, receipt_sha TEXT NOT NULL, PRIMARY KEY(session,episode));
        CREATE TABLE IF NOT EXISTS social_population_v1(
          session TEXT PRIMARY KEY, contract TEXT NOT NULL, spec_sha TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS social_heads_v1(
          session TEXT NOT NULL, owner TEXT NOT NULL, peer TEXT NOT NULL,
          revision INTEGER NOT NULL, episode TEXT NOT NULL, previous TEXT NOT NULL,
          weights TEXT NOT NULL, sha TEXT NOT NULL,
          PRIMARY KEY(session,owner,peer,revision));
        ''')
        self.spec={'contract':CONTRACT,'width':width,'output_width':self.output_width,'cores':self.identities}
        # Preserve default v1 session identity and historical receipts.
        if credit_policy!='leave-one-out-v1':self.spec['credit_policy']=credit_policy
        if impulse_source_sha256 is not None:self.spec['impulse_source_sha256']=impulse_source_sha256
        if head_policy!='online-sgd-v1':self.spec['head_policy']=head_policy
        if reference_abi is not None:self.spec['reference_abi']=reference_abi
        if self_credit_policy!='magnitude-v1':self.spec['self_credit_policy']=self_credit_policy
        if experimental_policy is not None:self.spec['experimental_policy']=experimental_policy

    def _bind(self,session):
        spec=json.dumps(self.spec,sort_keys=True,separators=(',',':'));sha=_hash(self.spec)
        chain=social_revisions.history(self.db,session)
        if not chain:
            if self.experimental_policy is not None:
                from .blind_fragment import BlindFragmentCore
                from .looped_wsp_social import LoopedPortCore
                from .olmicro_social import OlmicroPortCore
                from .graph_native_core import GraphNativeCore
                from .graph_wsp_serial import GraphWspSerialCore
                for core in self.cores.values():
                    if isinstance(core,(BlindFragmentCore,LoopedPortCore,OlmicroPortCore,GraphNativeCore,GraphWspSerialCore)):core.assert_admission(self._cooperation,session,self.output_width)
            self.db.execute('INSERT INTO social_population_v1 VALUES(?,?,?)',(session,spec,sha))
            return [(self.spec,sha)]
        if chain[-1]!=(self.spec,sha):raise ContractError('social session population changed')
        return chain

    def extend(self,session,new_cores,*,expected_sha,allow_reference=False,reception_births=None):
        """Explicit authorized additive revision, returning a new runtime handle.

        Existing head rows are not copied or modified. An admitted usage
        fragment must have live source evidence in the same Cooperation DB
        and matching output port. Analytic reference cores are opt-in only.
        Old runtime handles fail closed after the revision. No implicit
        removal or global routing, and no implicit head inheritance. Optional
        experimental reception-head birth is an explicit new material seed,
        never a copy of the parent's observations.
        """
        if self.credit_policy in ('serial-causal-v1','serial-multiport-causal-v1','serial-consent-causal-v1','serial-context-causal-v1','serial-context-four-causal-v1','serial-context-acquired-experiment-v1','serial-context-acquired-persistent-v1','serial-context-six-experiment-v1','serial-context-six-persistent-v1'):
            raise ContractError('serial population growth not yet supported')
        from .fragment_social_ports import FragmentPortCore
        from .inner_span_social import InnerSpanPortCore
        from .fragment_multiport import MultiPortFragmentCore
        from .blind_fragment import BlindFragmentCore
        from .looped_wsp_social import LoopedPortCore
        from .olmicro_social import OlmicroPortCore
        from .graph_native_core import GraphNativeCore
        from .graph_wsp_serial import GraphWspSerialCore
        identifier(session)
        if type(allow_reference) is not bool:raise ContractError('social growth reference flag')
        if self.db.in_transaction:raise ContractError('social growth requires idle store')
        new_cores=tuple(new_cores)
        if not new_cores or len(self.cores)+len(new_cores)>32:raise ContractError('social growth bounds')
        if reception_births is not None and (self.credit_policy!='native-text-social-v1' or not allow_reference or
                type(reception_births) is not dict or not reception_births or not set(reception_births)<={c.id for c in new_cores}):
            raise ContractError('explicit experimental reception births')
        if any(c.id in self.cores for c in new_cores):raise ContractError('social growth cannot replace expert')
        if _hash(self.spec)!=expected_sha:raise ContractError('social population stale revision')
        if {k:c.artifact_sha256 for k,c in sorted(self.cores.items())}!=self.identities:
            raise ContractError('social core identity changed')
        # Construct and validate the candidate handle before opening the
        # transaction: __init__ performs idempotent SQLite schema setup.
        # Reuse the same store wrapper, without executing any core.
        grown=SocialPopulation(self._cooperation,[*self.cores.values(),*new_cores],
                               width=self.width,credit_policy=self.credit_policy,impulse_source_sha256=self.impulse_source_sha256,head_policy=self.head_policy,reference_abi=self.reference_abi,self_credit_policy=self.self_credit_policy,experimental_policy=self.experimental_policy)
        self.db.execute('BEGIN IMMEDIATE')
        try:
            chain=social_revisions.history(self.db,session)
            if not chain or chain[-1]!=(self.spec,expected_sha):
                raise ContractError('social population stale revision')
            for core in new_cores:
                if isinstance(core,FragmentPortCore):
                    expert=core._core._expert
                    proof=expert.m.get('usage_evidence')
                    if (not proof or expert._evidence_store is not self._cooperation
                        or proof['port']!=core.port or core.scale!=(1.,.25)[core.port]
                        or expert.m['report'].get('admitted') is not True):
                        raise ContractError('social growth requires admitted usage readout')
                    core.assert_live()
                elif isinstance(core,MultiPortFragmentCore):
                    if self.reference_abi!='signed-binary-multiport-v1':raise ContractError('social growth multiport ABI')
                    core.assert_admission(self._cooperation,session,chain[0][1])
                elif isinstance(core,BlindFragmentCore):
                    if self.experimental_policy!='blind-fragment-v1':raise ContractError('blind fragment requires experimental population')
                    core.assert_admission(self._cooperation,session,self.output_width)
                elif isinstance(core,(LoopedPortCore,OlmicroPortCore,GraphNativeCore,GraphWspSerialCore)):
                    if self.experimental_policy!='blind-fragment-v1':raise ContractError('constructed core requires experimental population')
                    core.assert_admission(self._cooperation,session,self.output_width)
                elif isinstance(core,InnerSpanPortCore):
                    core.assert_admission(self._cooperation)
                elif self.credit_policy=='native-text-social-v1':
                    from .social_native_text import TextPeer
                    if not allow_reference or not isinstance(core,TextPeer):raise ContractError('experimental text growth requires explicit reference permission')
                    core.assert_live()
                elif not (allow_reference and isinstance(core,AffineSocialCore)):
                    raise ContractError('social growth requires admitted usage readout')
                if self.db.execute('SELECT 1 FROM social_heads_v1 WHERE session=? AND (owner=? OR peer=?) LIMIT 1',
                                   (session,core.id,core.id)).fetchone():
                    raise ContractError('social growth new identity already has history')
            birth_sha=social_revisions.append(self.db,session,expected_sha,grown.spec)
            if reception_births is not None:
                from .social_reception_lineage import create_seeds
                create_seeds(self.db,session,expected_sha,birth_sha,self.spec,grown.spec,reception_births)
            self.db.commit()
            return grown
        except BaseException:
            self.db.rollback();raise

    def _head(self,session,owner,peer):
        row=self.db.execute('SELECT revision,episode,previous,weights,sha FROM social_heads_v1 WHERE session=? AND owner=? AND peer=? ORDER BY revision DESC LIMIT 1',(session,owner,peer)).fetchone()
        if row is None:return torch.zeros(self.head_width,dtype=torch.float32),0,''
        rev,episode,previous,raw,sha=row
        v=json.loads(raw)
        if _hash([session,owner,peer,rev,episode,previous,v])!=sha or len(v)!=self.head_width:
            raise ContractError('social head integrity')
        if rev>1:
            prior=self.db.execute('SELECT sha FROM social_heads_v1 WHERE session=? AND owner=? AND peer=? AND revision=?',(session,owner,peer,rev-1)).fetchone()
            if prior!=(previous,):raise ContractError('social head ancestry')
        elif previous:raise ContractError('social head ancestry')
        w=torch.tensor(v,dtype=torch.float32)
        if not torch.isfinite(w).all():raise ContractError('social nonfinite head')
        return w,rev,sha

    def _update(self,session,episode,owner,peer,x,reward,lr):
        w,rev,prior=self._head(session,owner,peer)
        # One local squared-error SGD step on observed marginal utility.
        score=float(w@x)
        observations=None
        if self.head_policy==social_head_replay.POLICY:
            w,observations=social_head_replay.fit(self.db,session,owner,peer,rev,x,reward)
        elif self.head_policy==social_head_replay.STRATIFIED_POLICY:
            w,observations=social_head_replay.fit_stratified(self.db,session,owner,peer,rev,x,reward)
        else:w=w+lr*(reward-score)*x
        if not torch.isfinite(w).all():raise ContractError('social nonfinite update')
        v=w.tolist();sha=_hash([session,owner,peer,rev+1,episode,prior,v])
        self.db.execute('INSERT INTO social_heads_v1 VALUES(?,?,?,?,?,?,?,?)',
            (session,owner,peer,rev+1,episode,prior,json.dumps(v,separators=(',',':')),sha))
        result={'owner':owner,'peer':peer,'revision':rev+1,'sha256':sha,'reward':reward,'before':score,'after':float(w@x)}
        if observations is not None:result['local_replay']=observations
        return result

    def run(self,session,episode,impulse,payload,oracle,*,oracle_id,shots=0,seed=0,
            learn=True,recall=True,all_active=False,member_budget=32,invite_budget=128,
            proposal_policy='additive-v1',shot_recall=False,peer_credit_policy='legacy-v1',empty_shots=0,local_probe=False,local_probe_pair=False,selection_intervention=None,cold_shots=False,selection_exclusions=None,native_work_budget=None,native_buffer_budget=None,serial_budget=None,failure_shots=0,text_budget=None):
        """One atomic evidence/learning episode; trusted independent oracle.

        Oracle returns (exact_verified: bool, utility: float in [-1,1]).
        It receives only the additive group value. No oracle calls before
        participation is fixed. It cannot provide an ideal member assignment.
        """
        from . import native_buffer_budget as buffers
        from . import social_serial,social_native_text
        text_mode=self.credit_policy==social_native_text.POLICY
        if text_mode:
            if (native_work_budget is not None or native_buffer_budget is not None or serial_budget is not None or
                proposal_policy!='additive-v1' or peer_credit_policy!='legacy-v1' or local_probe or local_probe_pair or
                cold_shots or failure_shots or shot_recall):raise ContractError('incompatible experimental text policy')
            text_budget=social_native_text.normalize_budget(text_budget)
        elif text_budget is not None:raise ContractError('text budget requires native text policy')
        serial=self.credit_policy in social_serial.POLICIES
        if self.credit_policy==social_serial.ASSIMILATION_POLICY:
            from .serial_assimilation import require_prepared
            require_prepared(self,session,oracle_id,serial_budget,learn,shots,empty_shots,all_active,selection_intervention,selection_exclusions)
            from .serial_perception_runtime import episode_impulse
            if list(impulse)!=episode_impulse(self,payload):raise ContractError("assimilation exact perceptual impulse")
        if self.credit_policy==social_serial.SIX_PERSISTENT_POLICY:
            from .serial_six_runtime import require_prepared
            require_prepared(self,session,episode,impulse,payload,oracle_id,serial_budget,learn,shots,empty_shots,
                all_active,selection_intervention,selection_exclusions,member_budget,recall,shot_recall,failure_shots,invite_budget,seed)
        if self.credit_policy==social_serial.SIX_POLICY:
            from .serial_six_experiment import require_prepared
            require_prepared(self,session,episode,impulse,payload,oracle_id,serial_budget,learn,shots,empty_shots,
                all_active,selection_intervention,selection_exclusions,member_budget,recall,shot_recall,failure_shots,invite_budget,seed)
        if self.credit_policy==social_serial.PERSISTENT_POLICY:
            from .serial_persistent_runtime import require_prepared
            require_prepared(self,session,episode,impulse,payload,oracle_id,serial_budget,learn,shots,empty_shots,
                all_active,selection_intervention,selection_exclusions,member_budget,recall,shot_recall,failure_shots)
        if serial:
            if (native_work_budget is not None or native_buffer_budget is not None or
                proposal_policy!='additive-v1' or peer_credit_policy!='legacy-v1' or
                local_probe or local_probe_pair or cold_shots):
                raise ContractError('serial causal incompatible episode policy')
            serial_budget=social_serial.normalize_budget(serial_budget)
        elif serial_budget is not None:
            raise ContractError('serial budget requires serial causal policy')
        if type(failure_shots) is not int or failure_shots not in (0,1) or (failure_shots and (
            self.credit_policy!=social_serial.CONTEXT_POLICY or learn is not True or all_active or shots
            or type(empty_shots) is not int or not 0<=empty_shots<=2 or shot_recall
            or selection_intervention is not None or selection_exclusions is not None)):
            raise ContractError('serial local failure exploration policy')
        if native_buffer_budget is not None:
            native_buffer_budget=buffers.normalize(native_buffer_budget)
        if native_work_budget is not None:
            from .native_work_budget import normalize,check
            native_work_budget=normalize(native_work_budget)
        if selection_exclusions is not None:
            if (type(selection_exclusions) not in (tuple,list) or not 1<=len(selection_exclusions)<=8
                or any(type(k) is not str or k not in self.cores for k in selection_exclusions)
                or list(selection_exclusions)!=sorted(set(selection_exclusions))
                or selection_intervention is not None or learn is not False or shots or empty_shots
                or all_active or local_probe or local_probe_pair or cold_shots):
                raise ContractError('social frozen selection exclusions')
        from .cold_exposure import POLICY as LEGACY_COLD, HETEROGENEOUS_POLICY
        if (type(cold_shots) is not bool and (type(cold_shots) is not str or cold_shots!=HETEROGENEOUS_POLICY)) or (cold_shots and (learn is not True or all_active or selection_intervention is not None or self.experimental_policy!='blind-fragment-v1')):
            raise ContractError('social cold shot policy')
        if selection_intervention is not None:
            if (type(selection_intervention) not in (tuple,list) or len(selection_intervention)!=2
                or selection_intervention[0] not in self.cores or selection_intervention[1] not in ('exclude','include')
                or learn is not False or shots or empty_shots or all_active or local_probe or local_probe_pair):
                raise ContractError('social frozen selection intervention')
        if type(local_probe_pair) is not bool or (local_probe_pair and local_probe is not True):
            raise ContractError('social local pair probe policy')
        if type(local_probe) is not bool or (local_probe and (learn is not True or self.credit_policy!='isolated-activation-v2')):
            raise ContractError('social local probe policy')
        if type(empty_shots) is not int or not 0<=empty_shots<=32 or (empty_shots and shots):
            raise ContractError('social empty workspace shot budget')
        if peer_credit_policy not in ('legacy-v1','counterfactual-shot-v1','verified-redundant-neutral-v1','verified-redundant-cost-v1',social_peer_credit.POLICY):
            raise ContractError('social peer credit policy')
        if peer_credit_policy!='legacy-v1' and self.credit_policy!='isolated-activation-v2':
            raise ContractError('counterfactual peer credit requires isolated activation credit')
        if peer_credit_policy==social_peer_credit.POLICY and (proposal_policy!=social_proposals.POLICY or local_probe or local_probe_pair):
            raise ContractError('coordinated peer credit requires exact alternatives without local probes')
        if proposal_policy not in ('additive-v1',social_proposals.POLICY,social_deference.POLICY,social_conflicts.POLICY,social_composite.POLICY):
            raise ContractError('social proposal policy')
        if proposal_policy!= 'additive-v1' and self.credit_policy!='isolated-activation-v2':
            raise ContractError('proposal coordination requires isolated activation credit')
        for v in (session,episode,oracle_id):identifier(v)
        z=_vector(impulse,limit=64);payload=social_native_text.question(payload) if text_mode else _vector(payload)
        if self.reference_abi is not None:
            from .fragment_multiport import unpack_ports
            unpack_ports(payload,self.output_width)
        if len(z)!=self.width:raise ContractError('social impulse width')
        x=torch.tensor(z,dtype=torch.float32)
        if not 0<float(x.norm())<=1.000001:raise ContractError('social unit impulse')
        if self.head_policy==social_quadratic.POLICY:x=social_quadratic.features(x)
        if (type(shots) is not int or not 0<=shots<=32 or type(seed) is not int or not 0<=seed<2**63 or
            type(member_budget) is not int or not 1<=member_budget<=32 or type(invite_budget) is not int or not 0<=invite_budget<=1024 or
            any(type(v) is not bool for v in (learn,recall,all_active,shot_recall)) or not callable(oracle)):
            raise ContractError('social episode budget')
        if {k:c.artifact_sha256 for k,c in sorted(self.cores.items())}!=self.identities:
            raise ContractError('social core identity changed')
        spec={'population':self.spec,'impulse':list(z),'payload':payload if text_mode else list(payload),'oracle':oracle_id,
              'shots':shots,'seed':seed,'learn':learn,'recall':recall,'all_active':all_active,
              'member_budget':member_budget,'invite_budget':invite_budget}
        if proposal_policy!='additive-v1':spec['proposal_policy']=proposal_policy
        if shot_recall:spec['shot_recall']=True
        if peer_credit_policy!='legacy-v1':spec['peer_credit_policy']=peer_credit_policy
        if empty_shots:spec['empty_shots']=empty_shots
        if local_probe:spec['local_probe']='local-shadow-v1'
        if local_probe_pair:spec['local_probe_pair']='verified-shadow-pair-v1'
        if selection_intervention is not None:spec['selection_intervention']=list(selection_intervention)
        cold_policy=LEGACY_COLD if cold_shots is True else cold_shots
        if cold_shots:spec['cold_shots']=cold_policy
        if selection_exclusions is not None:spec['selection_exclusions']=list(selection_exclusions)
        if native_work_budget is not None:spec['native_work_budget']=native_work_budget
        if native_buffer_budget is not None:spec['native_buffer_budget']=native_buffer_budget
        if text_mode:spec['text_budget']=text_budget
        if serial:spec['serial_budget']=serial_budget
        if failure_shots:spec['failure_shots']='local-failed-pair-request-v1'
        self.db.execute('BEGIN IMMEDIATE')
        try:
            # Genesis may execute native admission checks. Those are not
            # episode work; a budgeted episode requires prior explicit admission.
            if (native_work_budget is not None or native_buffer_budget is not None) and not social_revisions.history(self.db,session):
                raise ContractError('native work budget requires bound population')
            chain=self._bind(session)
            from .social_selection import residency_snapshot
            residency=residency_snapshot(self.db,session,chain)
            if self.credit_policy==social_serial.SIX_PERSISTENT_POLICY:
                from .serial_six_runtime import require_residency
                require_residency(self,residency)
            if self.credit_policy==social_serial.PERSISTENT_POLICY:
                from .serial_persistent_runtime import require_residency
                require_residency(self,residency)
            if self.credit_policy==social_serial.FOUR_POLICY:
                from .social_serial_context import ArchivedContextWspPeer
                cold={k for k,p in self.cores.items() if type(p) is ArchivedContextWspPeer}
                if cold and cold!=set((residency or {}).get('archived',[])):
                    raise ContractError('serial archived descriptor requires exact archive state')
                if residency is not None:
                    if residency['revision']==1:
                        from .serial_archive import require_archive_prepared
                        require_archive_prepared(self,residency)
                    else:
                        from .serial_reactivation import require_reactivation_prepared
                        authority=require_reactivation_prepared(self,session,residency)
                        if oracle_id!=authority['oracle_id'] or serial_budget!=authority['episode_budget']:
                            raise ContractError('serial reactivation verifier/budget binding')
            prior=self.db.execute('SELECT spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?',(session,episode)).fetchone()
            if prior:
                receipt=json.loads(prior[1])
                if _hash(receipt)!=prior[2]:raise ContractError('social episode identity/integrity')
                old,_=social_revisions.historical(chain,receipt)
                if 'residency' in receipt:spec['residency']=receipt['residency']
                if (prior[0]!=_hash({**spec,'population':old}) or receipt.get('spec_sha256')!=prior[0]):
                    raise ContractError('social episode identity/integrity')
                if serial:
                    old_policy=old.get('credit_policy',self.credit_policy)
                    if old_policy!=self.credit_policy:
                        # Only the proof-bound managed three-to-four revision
                        # is legal. Verify old complete workspace provenance.
                        if not social_revisions.serial_expansion_shape(old,self.spec):
                            raise ContractError('serial historical policy transition')
                        from .managed_serial_application import _episode
                        _episode(self.db,session,episode,old)
                    social_serial.verify_history(self.db,receipt,old_policy,population_spec=old)
                self.db.commit()
                return {**receipt,'historical':True}
            if self.credit_policy==social_serial.FOUR_POLICY and residency is not None:
                if learn or shots or empty_shots or all_active or selection_intervention is not None or selection_exclusions is not None or failure_shots:
                    raise ContractError('serial archived population frozen natural execution only')
            if text_mode and residency is not None:raise ContractError('experimental text residency not yet supported')
            if residency is not None:spec['residency']=residency
            spec_sha=_hash(spec)
            eligible=set(self.cores)-set((residency or {}).get('archived',[]))
            if selection_intervention is not None:
                owner,mode=selection_intervention
                if mode=='exclude':eligible.discard(owner)
                else:eligible.add(owner)
            if selection_exclusions is not None:eligible.difference_update(selection_exclusions)
            local_heads={k:self._head(session,k,'') for k in sorted(eligible)}
            scores={k:float(v[0]@x) for k,v in local_heads.items()}
            members=set(k for k,v in scores.items() if all_active or v>SELF_THRESHOLD)
            initial=sorted(members);events=[];attempted=set()
            def emit(op,owner=None,peer=None):
                events.append({'kind':op.name,'owner':owner,'peer':peer})
            for k in initial:emit(Op.JOIN,k)
            if len(members)>member_budget:raise ContractError('social member budget')
            # Only owners already participating may invite from their own
            # learned peer heads. Recipients independently accept or abstain.
            def recruit(owners=None,blocked=()):
                # Normal recall preserves v1 behavior. Shot recall uses only
                # its own newly reached participants and the shared budgets.
                exploratory=owners is not None
                reached=set(owners or ())
                while len(attempted)<invite_budget:
                    before=set(members)
                    for owner in sorted(reached if exploratory else before):
                        if self.credit_policy in (social_serial.SIX_POLICY,social_serial.SIX_PERSISTENT_POLICY):
                            # Read inherited local invitation heads without manufacturing historical SGD rows.
                            candidates=[(p,) for p in sorted(eligible-{owner})]
                        else:
                            candidates=self.db.execute('SELECT DISTINCT peer FROM social_heads_v1 WHERE session=? AND owner=? AND peer<>? ORDER BY peer',(session,owner,'')).fetchall()
                        for (peer,) in candidates:
                            if peer not in eligible or peer in members or peer in blocked or (owner,peer) in attempted:continue
                            if float(self._head(session,owner,peer)[0]@x)<=INVITE_THRESHOLD:continue
                            if len(attempted)>=invite_budget:break
                            attempted.add((owner,peer));emit(Op.INVITE,owner,peer)
                            if scores[peer]>=ACCEPT_THRESHOLD:
                                if len(members)>=member_budget:
                                    if exploratory:
                                        events.append({'kind':'SHOT_RECALL_BUDGET','owner':owner,'peer':peer})
                                        return reached
                                    raise ContractError('social member budget')
                                members.add(peer);emit(Op.JOIN,peer,owner)
                                if exploratory:reached.add(peer)
                    if before==members:break
                return reached
            if recall:recruit()
            deference=None
            if proposal_policy in (social_deference.POLICY,social_conflicts.POLICY,social_composite.POLICY):
                members,deference=social_deference.negotiate(self.db,chain,session,episode,z,members,
                    seed=seed,oracle_id=oracle_id,all_active=all_active)
                events.extend(deference['events'])
            # Random exploration, independent of competence scores; only
            # inactive candidates, no repeat, and bounded by remaining budget.
            empty_trigger=bool(empty_shots and not members)
            shot_count=empty_shots if empty_trigger else shots
            available=sorted(eligible-members)
            failure_record=None
            if failure_shots:
                from .social_failure_exploration import requests
                local=requests(self.db,session,list(z),initial)
                triggered=bool(members and available and local and len(members)<member_budget)
                if triggered:shot_count=1
                failure_record={'contract':'local-failed-pair-request-v1','requests':local,'triggered':triggered,
                    'available':available,'seed':seed,'member_budget':member_budget}
            n=min(shot_count,len(available),member_budget-len(members))
            cold_record=None
            if cold_shots:
                from .cold_exposure import choose_cold
                cold_record=choose_cold(self,session,chain,available,payload,seed,episode,n,policy=cold_policy)
            selected=cold_record['selected'] if cold_record is not None else None
            if selected is None:shot_ids=random.Random(seed).sample(available,n)
            else:
                shot_ids=[selected]+random.Random(seed).sample([k for k in available if k!=selected],n-1)
            if failure_record is not None:failure_record['selected']=shot_ids if failure_record['triggered'] else []
            for peer in shot_ids:
                emit(Op.SHOT,peer);members.add(peer)
            exploration_members=set(shot_ids)
            if shot_recall and recall and shot_ids:
                # A deferred peer can re-enter as a direct random shot, not
                # by accidentally undoing a prior local yield via invitation.
                blocked=set(deference['yielded'])-set(shot_ids) if deference is not None else set()
                exploration_members=recruit(shot_ids,blocked)
            # Independently requested practice for underexposed local heads.
            # Uniform technical arbitration; no ranking by competence or task.
            # A probe never enters the current group, invitation chain or release.
            probe_requests=[];probe_owner=None;probe_value=None
            if local_probe:
                probe_requests=[{'owner':k,'self_revision':local_heads[k][1]}
                    for k in sorted(eligible-members) if local_heads[k][1]<LOCAL_PROBE_REVISION_LIMIT]
                if probe_requests and len(members)<member_budget:
                    probe_owner=random.Random(_hash(['local-shadow-v1',seed,session,episode])).choice(probe_requests)['owner']
            if text_mode:
                receipt=social_native_text.execute(self,session,episode,x,z,payload,oracle,oracle_id,spec_sha,eligible,members,initial,scores,events,
                    shot_ids,exploration_members,learn,text_budget,chain,selection_intervention=selection_intervention,selection_exclusions=selection_exclusions)
                self.db.commit()
                return {**receipt,'historical':False}
            if serial:
                receipt=social_serial.execute(self,session,episode,x,z,payload,oracle,oracle_id,
                    spec_sha,eligible,members,initial,scores,events,shot_ids,exploration_members,
                    learn,serial_budget,residency,chain,selection_intervention,selection_exclusions,
                    shot_recall,empty_shots,empty_trigger,attempted,failure_record=failure_record)
                if self.credit_policy==social_serial.SIX_PERSISTENT_POLICY:
                    from .serial_six_runtime import before_commit
                    before_commit(self,receipt)
                if self.credit_policy==social_serial.PERSISTENT_POLICY and self._runtime.get("continuation") is not None:
                    from .serial_persistent_continuation import before_commit
                    before_commit(self,receipt)
                if self.credit_policy==social_serial.PERSISTENT_POLICY and self._runtime.get("learning") is not None:
                    from .serial_persistent_learning import before_commit
                    before_commit(self,receipt)
                self.db.commit()
                return {**receipt,'historical':False}
            work_guard=None
            if native_work_budget is not None:
                # Participation is fixed by the existing local protocol. A
                # resource refusal aborts the whole episode, never picks a subset.
                planned=sorted(members|({probe_owner} if probe_owner is not None else set()))
                work_guard=check(self,payload,planned,native_work_budget)
            buffer_guard=None
            if native_buffer_budget is not None:
                planned=sorted(members|({probe_owner} if probe_owner is not None else set()))
                buffer_guard=buffers.check(self,payload,planned,native_buffer_budget)
            contributions={}
            for owner in sorted(members):
                v=_vector(buffers.contribute(self.cores[owner],payload,buffer_guard),limit=64)
                if len(v)!=self.output_width:raise ContractError('social output width')
                contributions[owner]=list(v);emit(Op.PROBE if owner in exploration_members else Op.PROPOSE,owner)
            evaluated=contributions
            coordination=None;conflict_trace=None;composite_trace=None
            if proposal_policy in (social_proposals.POLICY,social_deference.POLICY,social_conflicts.POLICY,social_composite.POLICY):
                proposals=evaluated
                if proposal_policy==social_composite.POLICY:
                    proposals,composite_trace=social_composite.negotiate(evaluated,exploration_members,
                        seed=seed,session=session,episode=episode)
                    events.extend(composite_trace['events'])
                contributions,coordination=social_proposals.coordinate(proposals,exploration_members,
                    seed=seed,session=session,episode=episode)
                if proposal_policy==social_conflicts.POLICY:
                    contributions,coordination,conflict_trace=social_conflicts.resolve(self.db,chain,session,z,
                        contributions,coordination,oracle_id=oracle_id)
                events.extend(coordination['events'])
                members=set(contributions)
            def value(exclude=None):
                return [math.fsum(v[i] for k,v in contributions.items() if k!=exclude) for i in range(self.output_width)]
            def assess(v):
                ok,u=oracle(tuple(v))
                if type(ok) is not bool or type(u) not in (float,int) or not math.isfinite(u) or not -1<=u<=1:
                    raise ContractError('social oracle contract')
                return {'verified':ok,'utility':float(u)}
            total=value();full=assess(total)
            if coordination is not None and coordination['conflicts']:
                # An exact numerical match cannot resolve a communication conflict.
                full={**full,'verified':False}
            without={k:assess(value(k)) for k in contributions}
            marginal={k:max(-1.,min(1.,full['utility']-v['utility'])) for k,v in without.items()}
            isolated=None;self_credit=marginal
            if self.credit_policy=='isolated-activation-v2':
                # Separate the question 'would my own contribution help an
                # empty workspace?' from 'did this partner help this group?'.
                # Reuse actual contributions; no additional core forwards.
                empty=assess([0.]*self.output_width)
                solo={k:assess(v) for k,v in evaluated.items()}
                deltas={k:v['utility']-empty['utility'] for k,v in solo.items()}
                self_credit={k:_activation_target(v,self.self_credit_policy) for k,v in deltas.items()}
                isolated={'empty':empty,'solo':solo,'credit':self_credit}
                if self.self_credit_policy!='magnitude-v1':
                    isolated.update(policy=self.self_credit_policy,utility_delta=deltas)
            probe_record=None;pair_record=None
            if local_probe:
                probe_record={'policy':'local-shadow-v1','revision_limit':LOCAL_PROBE_REVISION_LIMIT,
                    'requests':probe_requests,'owner':probe_owner,'observation':None}
                if probe_owner is not None:
                    probe_value=_vector(buffers.contribute(self.cores[probe_owner],payload,buffer_guard),limit=64)
                    if len(probe_value)!=self.output_width:raise ContractError('social local probe output width')
                    solo_probe=assess(probe_value)
                    delta=solo_probe['utility']-isolated['empty']['utility']
                    reward=_activation_target(delta,self.self_credit_policy)
                    probe_record['observation']={'value':list(probe_value),'solo':solo_probe,'credit':reward}
                    if self.self_credit_policy!='magnitude-v1':probe_record['observation']['utility_delta']=delta
            if local_probe_pair:
                pair_record={'policy':'verified-shadow-pair-v1','peer':None,'compatible':False,
                    'candidate':None,'assessment':None,'marginal':None,'credited':False}
                if probe_owner is not None and members:
                    # A single blind peer choice, never selected by a verifier
                    # result, competence label, proposal quality or score.
                    peer=random.Random(_hash(['verified-shadow-pair-v1',seed,session,episode,probe_owner])).choice(sorted(members))
                    pair_record['peer']=peer
                    # Conservative disjoint nonzero claims on the numeric ABI;
                    # do not sum overlapping/duplicate claims as a new group.
                    compatible=not any(a!=0 and b!=0 for a,b in zip(probe_value,contributions[peer]))
                    pair_record['compatible']=compatible
                    if compatible:
                        candidate=[math.fsum((a,b)) for a,b in zip(probe_value,contributions[peer])]
                        assessed=assess(candidate)
                        marginal_pair={probe_owner:assessed['utility']-solo[peer]['utility'],
                            peer:assessed['utility']-solo_probe['utility']}
                        pair_record.update(candidate=candidate,assessment=assessed,marginal=marginal_pair,
                            credited=bool(assessed['verified'] and all(v>0 for v in marginal_pair.values())))
                probe_record['pair']=pair_record
            coordinated_credit=None
            if peer_credit_policy==social_peer_credit.POLICY and learn:
                coordinated_credit=social_peer_credit.evaluate(evaluated,exploration_members,contributions,full,total,assess,
                    seed=seed,session=session,episode=episode)
            changes=[]
            if learn:
                for k,r in self_credit.items():
                    changes.append(self._update(session,episode,k,'',x,r,.15))
                if probe_owner is not None:
                    changes.append(self._update(session,episode,probe_owner,'',x,probe_record['observation']['credit'],.15))
                for edge in (coordinated_credit or {}).get('edges',[]):
                    changes.append(self._update(session,episode,edge['owner'],edge['peer'],x,edge['reward'],.2))
                for owner in sorted(members) if coordinated_credit is None else ():
                    for peer in sorted(members-{owner}):
                        # Positive edge needs verified coalition and both
                        # members' actual positive marginal contributions.
                        positive=full['verified'] and marginal[owner]>0 and marginal[peer]>0
                        # Negative edge only for a harmful peer in a normal
                        # coalition, never mere unsuccessful shot co-occurrence.
                        negative=not shot_ids and marginal[peer]<0
                        # An exploratory co-occurrence is not negative evidence
                        # by itself. A strictly verified removal counterfactual
                        # can establish harm even when a shot triggered it.
                        if (peer_credit_policy=='counterfactual-shot-v1' and shot_ids
                            and not full['verified'] and without[peer]['verified']
                            and marginal[peer]<0 and marginal[owner]>0
                            and not (coordination is not None and coordination['conflicts'])):
                            negative=True
                        # Invitation credit only: an exactly removable zero
                        # contribution is not evidence of inferior competence.
                        redundant=(peer_credit_policy in ('verified-redundant-neutral-v1','verified-redundant-cost-v1')
                            and len(members)==2 and proposal_policy=='additive-v1'
                            and not shot_ids and not exploration_members and full['verified']
                            and without[peer]['verified'] and value(peer)==total
                            and marginal[peer]==0. and marginal[owner]>0.)
                        if positive or negative or redundant:
                            reward=1. if positive else -1. if negative or peer_credit_policy=='verified-redundant-cost-v1' else 0.
                            changes.append(self._update(session,episode,owner,peer,x,reward,.2))
                if pair_record is not None and pair_record['credited']:
                    peer=pair_record['peer']
                    # Independently verified alternative from two actual
                    # contributions; neither becomes a released member here.
                    changes.append(self._update(session,episode,probe_owner,peer,x,1.,.2))
                    changes.append(self._update(session,episode,peer,probe_owner,x,1.,.2))
            receipt={'contract':CONTRACT,'session':session,'episode':episode,'spec_sha256':spec_sha,
                     'oracle_id':oracle_id,'impulse':list(z),'payload':list(payload),'scores':scores,
                     'self_activated':initial,'shot_ids':shot_ids,'members':sorted(members),'events':events,
                     'contributions':contributions,'candidate':total,'verified':full['verified'],
                     'released':total if full['verified'] else None,'utility':full['utility'],
                     'without':without,'marginal':marginal,'updates':changes,
                     'core_calls':len(evaluated),'oracle_calls':1+len(without)}
            if work_guard is not None:
                actual=sorted(set(evaluated)|({probe_owner} if probe_owner is not None else set()))
                if actual!=work_guard['owners'] or receipt['core_calls']+int(probe_owner is not None)!=len(actual):
                    raise ContractError('native work budget invocation mismatch')
                receipt['native_work_budget']=work_guard
            if buffer_guard is not None:
                actual=sorted(set(evaluated)|({probe_owner} if probe_owner is not None else set()))
                if actual!=buffer_guard['owners']:raise ContractError('native buffer invocation mismatch')
                receipt['native_buffer_budget']=buffer_guard
            if selection_exclusions is not None:receipt['selection_exclusions']=list(selection_exclusions)
            if cold_shots:receipt['cold_shots']=cold_record
            if residency is not None:receipt['residency']=residency
            if selection_intervention is not None:receipt['selection_intervention']=list(selection_intervention)
            if coordination is not None:
                receipt['proposal_coordination']={**coordination,'evaluated':evaluated}
                receipt['evaluated_members']=sorted(evaluated)
            if local_probe:
                receipt['local_probe']=probe_record
                if probe_owner is not None:
                    receipt['core_calls']+=1;receipt['oracle_calls']+=1
                if pair_record is not None and pair_record['assessment'] is not None:
                    receipt['oracle_calls']+=1
            if empty_shots:receipt['empty_shots']={'budget':empty_shots,'triggered':empty_trigger,'used':len(shot_ids)}
            if coordinated_credit is not None:
                receipt['coordinated_peer_credit']=coordinated_credit
                receipt['oracle_calls']+=coordinated_credit['oracle_calls']
            if peer_credit_policy!='legacy-v1':receipt['peer_credit_policy']=peer_credit_policy
            if shot_recall:
                receipt['shot_recall']={'enabled':True,'roots':shot_ids,
                    'recruited':sorted(exploration_members-set(shot_ids)),
                    'exploratory_members':sorted(exploration_members),
                    'invitation_attempts':len(attempted)}
            if deference is not None:
                receipt['peer_deference']=deference
                receipt['alternative_learning']=learn
            if composite_trace is not None:receipt['composite_negotiation']=composite_trace
            if conflict_trace is not None:
                receipt['conflict_negotiation']=conflict_trace
                receipt['conflict_learning']=learn
            if len(chain)>1:receipt['population_sha256']=chain[-1][1]
            if isolated is not None:
                receipt['isolated_activation']=isolated
                receipt['oracle_calls']+=1+len(evaluated)
            self.db.execute('INSERT INTO social_episodes_v1 VALUES(?,?,?,?,?)',
                (session,episode,spec_sha,json.dumps(receipt,sort_keys=True,separators=(',',':')),_hash(receipt)))
            self.db.commit()
            return {**receipt,'historical':False}
        except BaseException:
            self.db.rollback()
            raise
