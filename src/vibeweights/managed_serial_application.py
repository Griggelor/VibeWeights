"""Managed CPU reference boundary for independently owned contextual serial peers.

No global router, new admission taxonomy, implicit preparation or automatic
exploration. Trusted host stages native material and supplies an independent
qualification cohort and verifier identity. Only the exact contextual
three-owner reference ABI is supported. A cold handle contains descriptors,
not kernels. Weight caps are measured persistent payload, not physical peak.
"""
import json
import math
from collections import Counter
from copy import deepcopy

from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash,_hex
from .native_material_registry import _path,_relative,_root
from .graph_native_core import GraphNativeCore
from .graph_wsp_stitch import Stitch
from .looped_wsp import LoopedParityCore
from .social_learning import SocialPopulation
from .social_serial import CONTEXT_POLICY,FOUR_POLICY,normalize_budget,verify_history,subsets,diagnostic_budget
from .social_serial_context import ContextGraphPeer,ContextWspPeer,ArchivedContextWspPeer,impulse,native_payload
from .social_revisions import history
from .social_selection import residency_snapshot
from .serial_workspace import read_receipt
from .reachability_protocol import decode,structural_signature
from .majority_curriculum import label

CONTRACT="managed-contextual-serial-v1"
QUALIFICATION="managed-contextual-serial-qualification-v1"
CHECKPOINT="managed-contextual-serial-checkpoint-v1"
IMPULSE=_hash(["managed-contextual-leading-symbol-v1",32])
MAX_EPISODES=1024
MAX_HEAD_ROWS=8192
MAX_RECORD=256*1024
TABLE="managed_serial_records_v1"


def require(ok,why):
    if not ok:raise ContractError(why)


def _idle(cooperation):
    require(isinstance(cooperation,Cooperation) and not cooperation.db.in_transaction,"managed serial idle host")


def _schema(cooperation):
    _idle(cooperation)
    cooperation.db.execute("""CREATE TABLE IF NOT EXISTS managed_serial_records_v1(
        session TEXT NOT NULL, sha TEXT NOT NULL, record TEXT NOT NULL,
        PRIMARY KEY(session,sha))""")


def _put(cooperation,session,record):
    _schema(cooperation);db=cooperation.db
    raw=json.dumps(record,sort_keys=True,separators=(",",":"),allow_nan=False);sha=_hash(record)
    require(len(raw.encode())<=MAX_RECORD,"managed serial record bound")
    db.execute("BEGIN IMMEDIATE")
    try:
        db.execute("INSERT OR IGNORE INTO managed_serial_records_v1 VALUES(?,?,?)",(session,sha,raw))
        require(db.execute("SELECT record FROM managed_serial_records_v1 WHERE session=? AND sha=?",(session,sha)).fetchone()==(raw,),
            "managed serial immutable record conflict")
        db.commit()
    except BaseException:db.rollback();raise
    return sha


def _get(cooperation,session,sha):
    _idle(cooperation);identifier(session);_hex(sha)
    db=cooperation.db
    require(db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(TABLE,)).fetchone() is not None,
        "managed serial missing registry")
    row=db.execute("SELECT record FROM managed_serial_records_v1 WHERE session=? AND sha=? AND length(record)<=?",
        (session,sha,MAX_RECORD)).fetchone()
    require(row is not None,"managed serial missing record")
    try:
        rec=json.loads(row[0]);require(_hash(rec)==sha,"managed serial record pin")
    except (ValueError,TypeError) as e:raise ContractError("managed serial record JSON") from e
    return rec


def _weight_cap(value):
    require(type(value) is int and 0<=value<2**63,"managed serial CPU weight cap")
    return value


def _size(peer):
    if type(peer) is ArchivedContextWspPeer:return peer.required_bytes
    if type(peer) is ContextGraphPeer:return peer.core.required_weight_bytes
    require(type(peer) is ContextWspPeer,"managed serial peer kind")
    return peer.receiver.required_weight_bytes+96


def _resident(peer):
    if type(peer) is ArchivedContextWspPeer:return 0
    if type(peer) is ContextGraphPeer:return peer.core.resident_weight_bytes()
    return peer.receiver.parameter_bytes()+sum(t.numel()*t.element_size() for t in peer.bridge.t.values())


def capture_material(root,cores,*,receiver_count=2):
    """Measure and pin independently staged resident material; no new load."""
    root=_root(root);rows=[];cores=list(cores)
    require(type(receiver_count) is int and receiver_count in (2,3) and
        Counter(type(p) for p in cores)==Counter({ContextGraphPeer:1,ContextWspPeer:receiver_count}),"managed serial capture topology")
    for p in sorted(cores,key=lambda p:p.id):
        p.ready();require(_resident(p)==_size(p),"managed serial capture residency")
        row={"id":p.id,"artifact_sha256":p.artifact_sha256,"bytes":_size(p)}
        if type(p) is ContextGraphPeer:
            row.update(kind="graph",root=_relative(root,p.core.root),material_sha256=p.core.material_sha256,
                count=p.core.output_width)
        else:
            require(type(p) is ContextWspPeer,"managed serial capture peer")
            row.update(kind="receiver",root=_relative(root,p.receiver._root),bridge_root=_relative(root,p.bridge.root),
                bridge_sha256=p.bridge.sha,receiver_provenance=p.receiver.provenance)
        rows.append(row)
    validate_material(root,rows,receiver_count=receiver_count)
    return rows


def validate_material(root,rows,*,receiver_count=2):
    require(type(receiver_count) is int and receiver_count in (2,3) and type(rows) is list and
        len(rows)==receiver_count+1 and all(type(r) is dict for r in rows),"managed serial material schema")
    require(Counter(r.get("kind") for r in rows)==Counter({"graph":1,"receiver":receiver_count}),"managed serial material topology")
    require(all(type(r.get("id")) is str for r in rows) and [r["id"] for r in rows]==sorted({r["id"] for r in rows}),"managed serial owner order")
    for r in rows:
        identifier(r["id"]);_hex(r["artifact_sha256"])
        require(type(r["bytes"]) is int and 0<r["bytes"]<2**30,"managed serial material byte pin")
        common={"id","artifact_sha256","bytes","kind","root"}
        _path(root,r["root"])
        if r["kind"]=="graph":
            require(set(r)==common|{"material_sha256","count"} and type(r["count"]) is int and 3<=r["count"]<=8,
                "managed serial graph descriptor")
            _hex(r["material_sha256"])
        else:
            require(set(r)==common|{"bridge_root","bridge_sha256","receiver_provenance"} and
                type(r["receiver_provenance"]) is dict,"managed serial receiver descriptor")
            _path(root,r["bridge_root"]);_hex(r["bridge_sha256"]);_hex(r["receiver_provenance"]["weights_sha256"])
    return sum(r["bytes"] for r in rows)


def _spec(rows):
    return {"contract":"social-episodes-v1","width":32,"output_width":1,
        "cores":{r["id"]:r["artifact_sha256"] for r in rows},"credit_policy":CONTEXT_POLICY,"impulse_source_sha256":IMPULSE}


def _construct(root,rows,cap,*,receiver_count=2):
    root=_root(root)
    require(validate_material(root,rows,receiver_count=receiver_count)<=_weight_cap(cap),"managed serial weight budget exceeded")
    peers=[]
    try:
        for r in rows:
            if r["kind"]=="graph":
                g=GraphNativeCore(_path(root,r["root"]),expected_sha256=r["material_sha256"],count=r["count"])
                p=ContextGraphPeer(r["id"],g)
                require(_size(p)==r["bytes"] and p.artifact_sha256==r["artifact_sha256"],"managed serial graph identity")
                g.assert_live()
            else:
                w=LoopedParityCore(_path(root,r["root"]),device="cpu")
                require(w.provenance==r["receiver_provenance"] and w.required_weight_bytes+96==r["bytes"],
                    "managed serial receiver identity")
                b=Stitch(_path(root,r["bridge_root"]),expected_sha256=r["bridge_sha256"],receiver=w)
                p=ContextWspPeer(r["id"],w,b)
            require(p.artifact_sha256==r["artifact_sha256"] and _resident(p)==_size(p)==r["bytes"],
                "managed serial reconstructed owner")
            peers.append(p)
        return peers
    except BaseException:
        _release(peers);raise


def _release(peers):
    for p in peers:
        if type(p) is ArchivedContextWspPeer:continue
        if type(p) is ContextGraphPeer:p.core.release_weights()
        else:
            p.receiver.release_weights()
            # Stitch has no independent lazy loader. The exclusive managed
            # handle drops its tensors and recreates the exact pinned bridge.
            p.bridge.t.clear()


def _episode(db,session,episode,spec):
    row=db.execute("SELECT spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",
        (session,episode)).fetchone()
    require(row is not None,"managed serial missing episode")
    try:
        r=json.loads(row[1]);require(_hash(r)==row[2] and r["spec_sha256"]==row[0] and
            r["session"]==session and r["episode"]==episode and r["contract"]=="social-episodes-v1",
            "managed serial episode pin")
        require(r["verified"] is (r["released"] is not None),"managed serial release integrity")
        policy=spec.get("credit_policy")
        require(policy in (CONTEXT_POLICY,FOUR_POLICY),"managed serial episode policy")
        verify_history(db,r,policy,population_spec=spec)
        serial=r["serial_causal"];attempts=serial["attempts"]
        require([tuple(a["members"]) for a in attempts]==list(subsets(r["members"],limit=4 if policy==FOUR_POLICY else 3)),
            "managed serial complete interventions")
        for i,a in enumerate(attempts):
            w=read_receipt(db,a["scope"],expected_sha256=a["workspace_sha256"]);s=w["spec"]
            require(s["owners"]==spec["cores"] and s["population_sha256"]==_hash(spec) and
                s["payload_sha256"]==_hash(r["payload"]) and s["attempt"]==
                f"{i}-{_hash([r['spec_sha256'],serial['initial_heads_sha256'],tuple(a['members'])])}",
                "managed serial workspace population/attempt binding")
        require(r["candidate"]==attempts[-1]["candidate"] and r["verified"] is attempts[-1]["assessment"]["verified"] and
            (not r["verified"] or r["released"]==r["candidate"]),"managed serial full intervention binding")
        return r,row[2]
    except ContractError:raise
    except (ValueError,TypeError,KeyError,IndexError) as e:raise ContractError("managed serial episode schema") from e


def _boundary(db,session,spec):
    """Hash all bounded episode/activation receipts and all head revisions.

    No native objects or forwards are needed. Checkpoint restore therefore
    can validate the actual journal before allocating any model weights.
    """
    chain=history(db,session)
    require(chain==[(spec,_hash(spec))] and residency_snapshot(db,session,chain) is None,
        "managed serial bound population/no selection transitions")
    rows=db.execute("SELECT episode FROM social_episodes_v1 WHERE session=? ORDER BY rowid LIMIT ?",
        (session,MAX_EPISODES+1)).fetchall()
    require(len(rows)<=MAX_EPISODES,"managed serial checkpoint episode bound")
    episodes=[];updates={}
    for (ep,) in rows:
        rec,sha=_episode(db,session,ep,spec);episodes.append([ep,sha])
        for u in rec["updates"]:
            key=(u["owner"],u["peer"],u["revision"])
            require(key not in updates,"managed serial repeated head update")
            updates[key]=(ep,u["sha256"])
    rows=db.execute("SELECT owner,peer,revision,episode,previous,weights,sha FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision LIMIT ?",
        (session,MAX_HEAD_ROWS+1)).fetchall()
    require(len(rows)<=MAX_HEAD_ROWS,"managed serial checkpoint head bound")
    heads=[];latest={}
    for o,p,rev,ep,prior,raw,sha in rows:
        require(o in spec["cores"] and (not p or p in spec["cores"] and p!=o),"managed serial head owner")
        v=json.loads(raw);old_rev,old_sha=latest.get((o,p),(0,""))
        require(rev==old_rev+1 and prior==old_sha and type(v) is list and len(v)==spec["width"] and
            all(type(x) in (float,int) and math.isfinite(x) for x in v) and _hash([session,o,p,rev,ep,prior,v])==sha
            and updates.pop((o,p,rev),None)==(ep,sha),"managed serial head ancestry/episode binding")
        latest[o,p]=(rev,sha);heads.append([o,p,rev,sha])
    require(not updates,"managed serial unbound head updates")
    return {"population_sha256":_hash(spec),"episodes":len(episodes),"episode_chain_sha256":_hash(episodes),
        "head_revisions":len(heads),"head_chain_sha256":_hash(heads)}


def _cases(cases):
    require(type(cases) is list and 32<=len(cases)<=64,"managed serial qualification cohort")
    seen=set();counts=Counter();out=[]
    for p in cases:
        require(type(p) is list and 2<=len(p)<=128 and p[0] in (21,22),"managed serial qualification context")
        raw=native_payload(p);n,e,_,_=decode(raw);sig=structural_signature(n,e)
        require(n%2==1 and sig not in seen,"managed serial qualification distinct odd graphs");seen.add(sig)
        _,k=label(raw);y=float(2*((k if p[0]==21 else n-k)%2)-1)
        counts[p[0],y]+=1;out.append({"payload":p,"structure":sig,"expected":y})
    require(all(counts[t,y]>=4 for t in (21,22) for y in (-1.,1.)),"managed serial qualification class coverage")
    return out


def _qualification_check(cooperation,session,root,rows,sha):
    rec=_get(cooperation,session,sha)
    require(type(rec) is dict and set(rec)=={"contract","session","materials_sha256","cohort","dataset_sha256",
        "qualification_session","boundary","qualified","receivers"} and rec["contract"]==QUALIFICATION and rec["session"]==session
        and rec["materials_sha256"]==_hash(rows),"managed serial qualification binding")
    cohort=_cases([x["payload"] for x in rec["cohort"]])
    require(cohort==rec["cohort"] and _hash(cohort)==rec["dataset_sha256"],"managed serial qualification dataset")
    qs=rec["qualification_session"];identifier(qs);spec=_spec(rows);db=cooperation.db
    require(qs!=session and _boundary(db,qs,spec)==rec["boundary"] and rec["boundary"]["episodes"]==len(cohort)
        and rec["boundary"]["head_revisions"]==0,"managed serial qualification journal")
    producer=next(r["id"] for r in rows if r["kind"]=="graph")
    receivers=sorted(r["id"] for r in rows if r["kind"]=="receiver")
    scores={t:{p:0 for p in receivers} for t in (21,22)};totals=Counter()
    for i,c in enumerate(cohort):
        r,_=_episode(db,qs,f"qual-{i}",spec)
        require(r["payload"]==c["payload"] and r["impulse"]==impulse(c["payload"],"histogram") and
            r["oracle_id"]=="serial-qualification" and not r["updates"] and r["members"]==sorted(spec["cores"]),
            "managed serial qualification actual population")
        tag=c["payload"][0];totals[tag]+=1
        for p in receivers:
            pair=next(a for a in r["serial_causal"]["attempts"] if a["members"]==sorted([producer,p]))
            correct=pair["candidate"]==[c["expected"]]
            require(pair["assessment"]["verified"] is correct,"managed serial qualification independent result")
            scores[tag][p]+=correct
    mapping={str(t):[p for p in receivers if scores[t][p]==totals[t]] for t in (21,22)}
    good=all(len(v)==1 for v in mapping.values()) and mapping["21"]!=mapping["22"] and all(
        scores[t][p] in (0,totals[t]) for t in (21,22) for p in receivers)
    require(rec["qualified"] is good and rec["receivers"]==mapping and good,"managed serial qualification rejected")
    return rec


def qualify(cooperation,session,*,material_root,cores,cases,weight_budget_bytes,serial_budget):
    """Actual independent pair qualification; no learning or forced runtime practice.

    Forced all-active intervention here is an evaluator-only test of the
    complete candidate set. It is not a participant assignment in learning.
    Both receiver capabilities must have disjoint, fully verified odd
    contexts; neither paired nor swapped mode is admitted on a mode name.
    """
    _idle(cooperation);identifier(session);root=_root(material_root);cores=list(cores)
    require(sum(_size(p) for p in cores)<=_weight_cap(weight_budget_bytes),"managed serial qualification weight cap")
    rows=capture_material(root,cores);cohort=_cases(cases);budget=normalize_budget(serial_budget)
    pop=SocialPopulation(cooperation,cores,width=32,credit_policy=CONTEXT_POLICY,impulse_source_sha256=IMPULSE)
    require(pop.spec==_spec(rows),"managed serial qualification spec")
    qs="qual-"+_hash([session,_hash(rows),_hash(cohort)])[:48]
    db=cooperation.db;producer=next(p.id for p in cores if type(p) is ContextGraphPeer)
    receivers=sorted(p.id for p in cores if type(p) is ContextWspPeer)
    scores={t:{p:0 for p in receivers} for t in (21,22)};totals=Counter()
    for i,c in enumerate(cohort):
        y=c["expected"]
        def oracle(v):
            ok=v==(y,);return ok,1. if ok else 0. if v==(0.,) else -1.
        p=c["payload"];tag=p[0];totals[tag]+=1
        r=pop.run(qs,f"qual-{i}",impulse(p,"histogram"),p,oracle,oracle_id="serial-qualification",
            learn=False,recall=False,all_active=True,serial_budget=budget)
        for peer in receivers:
            a=next(a for a in r["serial_causal"]["attempts"] if a["members"]==sorted([producer,peer]))
            scores[tag][peer]+=a["assessment"]["verified"]
    mapping={str(t):[p for p in receivers if scores[t][p]==totals[t]] for t in (21,22)}
    good=all(len(v)==1 for v in mapping.values()) and mapping["21"]!=mapping["22"] and all(
        scores[t][p] in (0,totals[t]) for t in (21,22) for p in receivers)
    rec={"contract":QUALIFICATION,"session":session,"materials_sha256":_hash(rows),"cohort":cohort,
        "dataset_sha256":_hash(cohort),"qualification_session":qs,"boundary":_boundary(db,qs,pop.spec),
        "qualified":good,"receivers":mapping}
    sha=_put(cooperation,session,rec)
    if good:_qualification_check(cooperation,session,root,rows,sha)
    return {"materials":rows,"sha256":sha,"qualified":good,"receivers":mapping}


class ManagedSerialApplication:
    """Exclusive trusted host handle. No public raw-candidate release."""
    def __init__(self,cooperation,session,*,material_root,materials,qualification_sha256,oracle,oracle_id,
                 verifier_sha256,weight_budget_bytes,serial_budget,empty_shots=2):
        _idle(cooperation);identifier(session);identifier(oracle_id);_hex(verifier_sha256);_hex(qualification_sha256)
        require(callable(oracle) and type(empty_shots) is int and 0<=empty_shots<=2,"managed serial app options")
        self.cooperation=cooperation;self.session=session;self.root=_root(material_root)
        self._materials=deepcopy(materials)
        self._cap=_weight_cap(weight_budget_bytes);self._budget=normalize_budget(serial_budget)
        self._required=validate_material(self.root,self._materials);self._spec=_spec(self._materials)
        require(self._required<=self._cap,"managed serial weight budget exceeded")
        self._qualification=qualification_sha256;self._verifier=verifier_sha256;self._oracle=oracle
        self.oracle_id=oracle_id;self._empty=empty_shots;self._pop=None;self._boundary=None
        proof=_qualification_check(cooperation,session,self.root,self._materials,qualification_sha256)
        self._qualified_structures={c["structure"] for c in proof["cohort"]}
        chain=history(cooperation.db,session)
        require(not chain or chain==[(self._spec,_hash(self._spec))],"managed serial population pin")
        if chain:self._boundary=_boundary(cooperation.db,session,self._spec)

    def resources(self):
        resident=0 if self._pop is None else sum(_resident(p) for p in self._pop.cores.values())
        return {"device":"cpu","required_bytes":self._required,"resident_bytes":resident,
            "owners":{r["id"]:r["bytes"] for r in self._materials},
            "scope":"owned CPU persistent weights/indices/bridges, not physical memory"}

    def prepare(self):
        _idle(self.cooperation);require(self._required<=self._cap,"managed serial weight budget exceeded")
        _qualification_check(self.cooperation,self.session,self.root,self._materials,self._qualification)
        chain=history(self.cooperation.db,self.session)
        if chain and self._pop is None:require(_boundary(self.cooperation.db,self.session,self._spec)==self._boundary,"managed serial stale boundary")
        elif not chain:require(self._boundary is None,"managed serial missing bound population")
        if self._pop is None:
            peers=_construct(self.root,self._materials,self._cap)
            try:
                pop=SocialPopulation(self.cooperation,peers,width=32,credit_policy=CONTEXT_POLICY,impulse_source_sha256=IMPULSE)
                require(pop.spec==self._spec,"managed serial reconstructed population")
                self._pop=pop
            except BaseException:_release(peers);raise
        require(self.resources()["resident_bytes"]==self._required,"managed serial explicit preparation")
        return self.resources()

    def release(self):
        _idle(self.cooperation)
        if self._pop is not None:
            if history(self.cooperation.db,self.session):self._boundary=_boundary(self.cooperation.db,self.session,self._spec)
            _release(self._pop.cores.values());self._pop=None
        return self.resources()

    def run(self,episode,payload,*,learn=False,seed=0):
        _idle(self.cooperation);identifier(episode)
        require(self._pop is not None and self.resources()["resident_bytes"]==self._required,
            "managed serial explicit preparation required")
        require(type(learn) is bool,"managed serial learning flag")
        require(type(payload) in (tuple,list) and 2<=len(payload)<=128,"managed serial payload bound")
        db=self.cooperation.db
        prior=db.execute("SELECT 1 FROM social_episodes_v1 WHERE session=? AND episode=?",(self.session,episode)).fetchone()
        require(prior is not None or db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?",(self.session,)).fetchone()[0]<MAX_EPISODES,
            "managed serial episode budget exhausted")
        p=list(payload);raw=native_payload(p)
        if raw is not None:
            n,e,_,_=decode(raw)
            require(structural_signature(n,e) not in self._qualified_structures,"managed serial qualification overlap")
        rec=self._pop.run(self.session,episode,impulse(p,"histogram"),p,self._oracle,oracle_id=self.oracle_id,
            all_active=False,learn=learn,recall=True,empty_shots=self._empty if learn else 0,seed=seed,
            serial_budget=self._budget)
        persisted,sha=_episode(self.cooperation.db,self.session,episode,self._spec)
        require(persisted=={k:v for k,v in rec.items() if k!="historical"},"managed serial persisted release")
        # Full journal validation is performed at checkpoint/restore/prepare.
        # Keep the exact current boundary when releasing or checkpointing.
        self._boundary=None
        return {"contract":CONTRACT,"episode":episode,"verified":persisted["verified"],
            "output":persisted["released"] if persisted["verified"] else None,"receipt_sha256":sha,
            "historical":rec["historical"]}

    def checkpoint(self):
        _idle(self.cooperation);db=self.cooperation.db
        boundary=_boundary(db,self.session,self._spec)
        require(boundary["episodes"]>0,"managed serial empty checkpoint")
        _qualification_check(self.cooperation,self.session,self.root,self._materials,self._qualification)
        rec={"contract":CHECKPOINT,"session":self.session,"oracle_id":self.oracle_id,"verifier_sha256":self._verifier,
            "materials":self._materials,"qualification_sha256":self._qualification,"population":self._spec,
            "weight_budget_bytes":self._cap,"serial_budget":self._budget,"empty_shots":self._empty,"boundary":boundary}
        self._boundary=boundary
        return _put(self.cooperation,self.session,rec)

    @classmethod
    def restore(cls,cooperation,session,sha,*,material_root,oracle,oracle_id,verifier_sha256):
        rec=_get(cooperation,session,sha)
        require(type(rec) is dict and set(rec)=={"contract","session","oracle_id","verifier_sha256","materials",
            "qualification_sha256","population","weight_budget_bytes","serial_budget","empty_shots","boundary"}
            and rec["contract"]==CHECKPOINT and rec["session"]==session and rec["oracle_id"]==oracle_id
            and rec["verifier_sha256"]==verifier_sha256 and rec["population"]==_spec(rec["materials"]),
            "managed serial checkpoint identity/verifier")
        app=cls(cooperation,session,material_root=material_root,materials=rec["materials"],
            qualification_sha256=rec["qualification_sha256"],oracle=oracle,oracle_id=oracle_id,verifier_sha256=verifier_sha256,
            weight_budget_bytes=rec["weight_budget_bytes"],serial_budget=rec["serial_budget"],empty_shots=rec["empty_shots"])
        require(app._boundary==rec["boundary"],"managed serial stale checkpoint boundary")
        return app
