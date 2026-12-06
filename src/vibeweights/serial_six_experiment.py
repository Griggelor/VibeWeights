"""Bounded six-owner experimental assimilation, not a population revision.

Actual source heads are imported as immutable external bases, not fabricated
SGD rows. Only the sixth owner learns on the exact authorized practice
schedule. The ordinary serial engine performs complete causal subsets.
"""
import json
from collections import Counter
import torch
from .qwen3_fragments import _hash,_hex
from .social_learning import SocialPopulation
from .social_serial import SIX_POLICY,require,normalize_budget,verify_history
from .social_serial_context import ContextGraphPeer,ContextWspPeer
from .serial_assimilation import AcquiredReadoutPeer
from .serial_second_peer import SecondSkillPeer,NEW_OWNER,expanded_heads,plan_six_owner
from .serial_persistent_perception_revision import PerceptionRevision,full_guard
from .serial_persistent_runtime import _head_pin
from .serial_perception_migration import encode
from .managed_serial_application import _idle
from . import social_revisions

CONTRACT="serial-six-owner-experiment-v1"
SESSION="assimilation216"
TABLE="serial_six_experiment_v1"
_MARKER=object()
MAX_EPISODES=208


def validate_population(pop):
    require(type(pop) is SixPopulation and pop.width==32 and pop.output_width==1
            and Counter(type(p) for p in pop.cores.values())==Counter({
            ContextGraphPeer:1,ContextWspPeer:3,AcquiredReadoutPeer:1,SecondSkillPeer:1})
            and type(pop.cores.get(NEW_OWNER)) is SecondSkillPeer,
            "six experiment exact qualified population")
    receivers=[p for p in pop.cores.values() if type(p) is ContextWspPeer]
    require(len({id(p.receiver) for p in receivers})==len({id(p.bridge) for p in receivers})==3,
            "six experiment independent receivers")


def locked_owners(pop):
    require(type(pop) is SixPopulation,"six experiment exact runtime")
    return set(pop.cores)-{NEW_OWNER}


def require_prepared(pop,session,episode,impulse,payload,oracle_id,budget,learn,shots,empty_shots,
                     all_active,intervention,exclusions,member_budget,recall,shot_recall,failure_shots,invite_budget,seed):
    g=getattr(pop,"_gate",None)
    require(type(pop) is SixPopulation and g is not None and g["marker"] is _MARKER and g["running"]
            and session==SESSION and episode==g["episode"] and _hash(list(payload))==g["payload_sha256"]
            and oracle_id==pop.record["oracle_id"] and budget==pop.record["budget"]
            and learn is g["learn"] and shots==g["shots"] and seed==g["seed"]
            and not empty_shots and not all_active and intervention is None and exclusions is None
            and member_budget==6 and recall is True and not shot_recall and not failure_shots and invite_budget==128
            and list(impulse)==encode(pop.record["registry"],payload),
            "six experiment explicit scheduled natural execution")


class SixPopulation(SocialPopulation):
    def __init__(self,host,peers,record,bases):
        self.record=record;self.bases=bases;self.pin=_hash(record);self._gate=None
        super().__init__(host,peers,width=32,credit_policy=SIX_POLICY,
                         impulse_source_sha256=record["impulse_sha256"])
        require(self.identities==record["owners"] and _head_pin(bases)==record["projected_heads_sha256"],
                "six experiment exact material and head bases")

    def _bind(self,session):
        require(session==SESSION and self.db.execute("SELECT record,sha FROM "+TABLE).fetchall()==
                [(json.dumps(self.record,sort_keys=True,separators=(",",":")),self.pin)],
                "six experiment exact persisted fork")
        require(not self.db.execute("SELECT 1 FROM social_heads_v1 WHERE session<>? OR owner<>? LIMIT 1",
                                    (SESSION,NEW_OWNER)).fetchone(),"six experiment old heads frozen")
        return super()._bind(session)

    def _head(self,session,owner,peer):
        require(session==SESSION and (owner,peer) in self.bases,"six experiment exact head key")
        if owner==NEW_OWNER:return super()._head(session,owner,peer)
        w,rev,pin,_=self.bases[owner,peer]
        return torch.tensor(w,dtype=torch.float32),rev,pin

    def _update(self,session,episode,owner,peer,x,reward,lr):
        require(owner==NEW_OWNER and self._gate and self._gate["running"] and self._gate["learn"],
                "six experiment only newcomer practice learning")
        return super()._update(session,episode,owner,peer,x,reward,lr)


def schedule(data):
    require(set(data)=={"practice","held"} and all(len(data[p])==104 for p in data),
            "six experiment exact cohort size")
    return [{"episode":f"dev216-{phase}-{i}","payload_sha256":_hash(row["payload"]),
             "learn":phase=="practice","shots":2 if phase=="practice" else 0,
             "seed":216400+1000*index+i}
            for index,phase in enumerate(("practice","held")) for i,row in enumerate(data[phase])]


class SixExperiment:
    def __init__(self,host,view,peer,data,*,staging,expected_staging_sha256,
                 expected_cohort_sha256,authority_sha256,expected_checkpoint_sha256=None):
        _idle(host);_hex(authority_sha256);_hex(expected_cohort_sha256);_hex(expected_staging_sha256)
        require(type(view) is PerceptionRevision and type(peer) is SecondSkillPeer and _hash(staging)==expected_staging_sha256
                and staging["staging_pass"] and all(staging["gates"].values()) and len(staging["gates"])==15
                and staging["plan_sha256"]==_hash(staging["plan"]) and _hash(data)==expected_cohort_sha256,
                "six experiment exact actual staging and cohort")
        app=view.app;view._check()
        require(app._pop is not None and host.db is not app.live.db and
                host.db.execute("PRAGMA database_list").fetchone()[2] not in
                {h.db.execute("PRAGMA database_list").fetchone()[2] for h in (view.live,app.live,app.original,app.audit,app.prior.live)},
                "six experiment independent working store")
        plan=staging["plan"];budget=normalize_budget({"contract":"serial-causal-logical-budget-v1",**plan["episode_budget"]})
        for phase in ("practice","held"):
            projected=plan_six_owner(view,peer,[r["payload"] for r in data[phase]],
                        weight_budget_bytes=plan["weight_budget_bytes"],episode_budget=plan["episode_budget"])
            require(all(projected[k]==plan[k] for k in ("owners","old_heads_sha256","projected_heads_sha256",
                    "projected_owned_bytes","perception_revision_sha256","candidate_sha256")),
                    "six experiment actual projected identity")
        bases=expanded_heads(app._current,app._pop.cores)
        record={"contract":CONTRACT,"session":SESSION,"staging_sha256":expected_staging_sha256,
                "staging_plan_sha256":staging["plan_sha256"],"source_checkpoint_sha256":view.event["prior_checkpoint_sha256"],
                "perception_revision_sha256":view.pin,"registry":view.event["registry"],"impulse_sha256":view.event["impulse_sha256"],
                "owners":plan["owners"],"projected_heads_sha256":plan["projected_heads_sha256"],
                "cohort_sha256":expected_cohort_sha256,"authority_sha256":authority_sha256,"oracle_id":"six216",
                "budget":budget,"schedule":schedule(data),"admission_authorized":False}
        self.host=host;self.view=view;self.peer=peer;self.data=data;self.record=record
        self.pop=SixPopulation(host,[*app._pop.cores.values(),peer],record,bases)
        raw=json.dumps(record,sort_keys=True,separators=(",",":"))
        db=host.db
        if expected_checkpoint_sha256 is None:
            require(not db.execute("SELECT 1 FROM sqlite_master WHERE name=?",(TABLE,)).fetchone()
                    and not db.execute("SELECT 1 FROM social_episodes_v1 LIMIT 1").fetchone()
                    and not db.execute("SELECT 1 FROM social_population_v1 LIMIT 1").fetchone()
                    and not db.execute("SELECT 1 FROM social_heads_v1 LIMIT 1").fetchone(),
                    "six experiment fresh store required")
            db.execute("CREATE TABLE "+TABLE+"(record TEXT NOT NULL,sha TEXT NOT NULL)")
            db.execute("INSERT INTO "+TABLE+" VALUES(?,?)",(raw,_hash(record)));db.commit()
        else:_hex(expected_checkpoint_sha256)
        self._checkpoint=self.checkpoint()
        require(expected_checkpoint_sha256 is None or self._checkpoint==expected_checkpoint_sha256,
                "six experiment exact externally pinned cold checkpoint")

    def checkpoint(self):
        db=self.host.db;_idle(self.host);p=self.pop
        require(db.execute("SELECT record,sha FROM "+TABLE).fetchall()==
                [(json.dumps(self.record,sort_keys=True,separators=(",",":")),_hash(self.record))],
                "six experiment exact fork journal")
        rows=db.execute("SELECT session,episode,receipt,receipt_sha FROM social_episodes_v1 ORDER BY rowid").fetchall()
        require(len(rows)<=MAX_EPISODES,"six experiment episode bound")
        chain=social_revisions.history(db,SESSION)
        require(chain==([(p.spec,_hash(p.spec))] if rows else []),"six experiment exact genesis")
        workspaces=set();steps=[];current={}
        for i,(session,ep,raw,pin) in enumerate(rows):
            r=json.loads(raw);s=self.record["schedule"][i]
            require(session==SESSION and ep==s["episode"]==r["episode"] and _hash(r)==pin
                    and _hash(r["payload"])==s["payload_sha256"] and r["impulse"]==encode(self.record["registry"],r["payload"])
                    and r["oracle_id"]==self.record["oracle_id"] and r["serial_causal"]["budget"]==self.record["budget"]
                    and len(r["shot_ids"])<=s["shots"] and (s["learn"] or not r["updates"]),
                    "six experiment exact historical schedule")
            spec={"population":p.spec,"impulse":r["impulse"],"payload":r["payload"],
                  "oracle":self.record["oracle_id"],"shots":s["shots"],"seed":s["seed"],
                  "learn":s["learn"],"recall":True,"all_active":False,"member_budget":6,
                  "invite_budget":128,"serial_budget":self.record["budget"]}
            require(r["spec_sha256"]==_hash(spec),"six experiment exact episode specification")
            def before_head(owner,peer):
                if owner==NEW_OWNER:
                    return current.get((owner,peer),(torch.zeros(32,dtype=torch.float32),0,""))
                w,rev,pin,_=p.bases[owner,peer]
                return torch.tensor(w,dtype=torch.float32),rev,pin
            hpin=_hash([[o,k,*before_head(o,k)[1:]] for o in sorted(p.cores)
                        for k in ["",*sorted(set(p.cores)-{o})]])
            z=torch.tensor(r["impulse"],dtype=torch.float32)
            scores={o:float(before_head(o,"")[0]@z) for o in sorted(p.cores)}
            require(r["serial_causal"]["initial_heads_sha256"]==hpin and r["scores"]==scores
                    and r["self_activated"]==sorted(o for o,v in scores.items() if v>.35),
                    "six experiment actual prior local activation")
            verify_history(db,r,SIX_POLICY,population_spec=p.spec)
            for attempt in r["serial_causal"]["attempts"]:
                require(attempt["scope"] not in workspaces,"six experiment distinct workspace")
                workspaces.add(attempt["scope"])
            x=torch.tensor(r["impulse"],dtype=torch.float32)
            for u in r["updates"]:
                owner,peer=u["owner"],u["peer"]
                require(owner==NEW_OWNER and s["learn"] and (owner,peer) in p.bases,"six experiment actual newcomer step")
                target=(r["serial_causal"]["activation_credit"][owner] if not peer else
                        r["serial_causal"]["partner_credit"][owner][peer])
                require(u["reward"]==target,"six experiment actual causal target")
                w,rev,prev=current.get((owner,peer),(torch.zeros(32,dtype=torch.float32),0,""))
                before=float(w@x);w=w+(.2 if peer else .15)*(target-before)*x
                v=w.tolist();sha=_hash([SESSION,owner,peer,rev+1,ep,prev,v])
                require(u["revision"]==rev+1 and u["sha256"]==sha and u["before"]==before and u["after"]==float(w@x),
                        "six experiment exact FP32 SGD ancestry")
                steps.append((SESSION,owner,peer,rev+1,ep,prev,v,sha))
                current[owner,peer]=(w,rev+1,sha)
        actual=[(*r[:6],json.loads(r[6]),r[7]) for r in db.execute(
            "SELECT session,owner,peer,revision,episode,previous,weights,sha FROM social_heads_v1 ORDER BY rowid")]
        require(actual==steps and {r[0] for r in db.execute("SELECT scope FROM serial_workspace_receipts_v1")}==workspaces,
                "six experiment exact step and workspace coverage")
        self.count=len(rows);self.steps=len(steps)
        return _hash([self.record,full_guard(db),len(rows),len(steps)])

    def run(self,row,oracle):
        require(self.checkpoint()==self._checkpoint and self.count<MAX_EPISODES,
                "six experiment stale or exhausted checkpoint")
        s=self.record["schedule"][self.count]
        require(_hash(row["payload"])==s["payload_sha256"],"six experiment exact next input")
        self.pop._gate={"marker":_MARKER,"running":True,**s}
        try:
            r=self.pop.run(SESSION,s["episode"],encode(self.record["registry"],row["payload"]),row["payload"],oracle,
                    oracle_id=self.record["oracle_id"],seed=s["seed"],learn=s["learn"],shots=s["shots"],
                    recall=True,member_budget=6,serial_budget=self.record["budget"])
        finally:self.pop._gate=None
        require(not r["historical"],"six experiment actual fresh receipt")
        self._checkpoint=self.checkpoint()
        return r
