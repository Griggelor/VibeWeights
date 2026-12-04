"""Experimental scoped numerical transport between independently owned peers.

The workspace validates transport, not competence, trust or truth. A producer
and receiver explicitly consent to a transfer; it never chooses a partner.
Trusted local host supplies owner identities (not an authentication sandbox).
No inference, routing, or credit learning lives here. Only metadata and value
hashes persist, not activation values. Logical caps are not physical peaks.
"""
from copy import deepcopy
from dataclasses import asdict, dataclass
import json

import torch

from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash, _hex

CONTRACT = "typed-serial-workspace-v1"
VALIDITIES = ("VALID", "UNKNOWN", "INVALID")


def require(ok, why):
    if not ok:
        raise ContractError(why)


@dataclass(frozen=True)
class WorkspaceLimits:
    offers: int = 8
    requests: int = 8
    events: int = 32
    width: int = 4096
    published_bytes: int = 65536

    def __post_init__(self):
        for v, ceiling in ((self.offers,32),(self.requests,32),(self.events,256),
                           (self.width,4096),(self.published_bytes,1048576)):
            require(type(v) is int and 1<=v<=ceiling,"serial workspace limit")


class SerialWorkspace:
    def __init__(self, *, session, episode, attempt, population_sha256, payload_sha256,
                 owners, eligible, limits=WorkspaceLimits()):
        for v in (session,episode,attempt):
            identifier(v)
        _hex(population_sha256);_hex(payload_sha256)
        require(type(owners) is dict and 1<=len(owners)<=32,"serial owners")
        for k,v in owners.items():
            identifier(k);_hex(v)
        require(type(eligible) in (tuple,list) and all(type(k) is str and k in owners for k in eligible)
            and list(eligible)==sorted(set(eligible)),"serial eligibility")
        require(type(limits) is WorkspaceLimits,"serial limits type")
        self._spec={"contract":CONTRACT,"session":session,"episode":episode,"attempt":attempt,
            "population_sha256":population_sha256,"payload_sha256":payload_sha256,
            "owners":dict(sorted(owners.items())),"eligible":list(eligible),"limits":asdict(limits)}
        self.scope=_hash(self._spec)
        self._limits=limits;self._eligible=frozenset(eligible)
        self._offers={};self._requests={};self._values={};self._latest={}
        self._grants={};self._matched={};self._consumed=set();self._events=[]
        self._published=0;self._resident=0;self._peak=0;self._closed=None

    def _actor(self, actor):
        require(self._closed is None and actor in self._eligible,"serial actor/scope closed")

    def _room(self):
        require(len(self._events)<self._limits.events,"serial event budget")

    def _record(self, action, actor, **fields):
        self._events.append({"sequence":len(self._events)+1,"action":action,"actor":actor,**fields})

    def _type(self, port, space, revision, width):
        identifier(port);identifier(space)
        require(type(revision) is int and 1<=revision<=2**31-1 and
            type(width) is int and 1<=width<=self._limits.width,"serial revision/shape")

    def request(self, receiver, *, port, space, revision, width):
        self._actor(receiver);self._type(port,space,revision,width)
        self._room()
        require(len(self._requests)<self._limits.requests,"serial request budget")
        row={"scope":self.scope,"receiver":receiver,"receiver_sha256":self._spec["owners"][receiver],
            "port":port,"space":space,"revision":revision,"shape":[width],"dtype":"float32"}
        rid=_hash(row)
        require(rid not in self._requests,"serial repeated request")
        self._requests[rid]=row
        self._record("REQUEST",receiver,request=rid)
        return rid

    def publish(self, producer, *, port, space, revision, width, validity, value=None):
        self._actor(producer);self._type(port,space,revision,width);self._room()
        require(len(self._offers)<self._limits.offers and validity in VALIDITIES,"serial offer budget/validity")
        key=(producer,port,space)
        previous=self._latest.get(key)
        if previous is not None:
            require(revision>self._offers[previous]["revision"] and previous not in self._values,
                "serial stale or outstanding revision")
        size=4*width if validity=="VALID" else 0
        require(self._published+size<=self._limits.published_bytes,"serial activation byte budget")
        if validity=="VALID":
            require(isinstance(value,torch.Tensor) and value.device.type=="cpu" and value.dtype==torch.float32
                and value.shape==(width,) and bool(torch.isfinite(value).all()),"serial typed activation")
            copied=value.detach().clone()
            value_sha=_hash(copied.tolist())
        else:
            require(value is None,"serial unknown/invalid payload")
            copied=None;value_sha=None
        row={"scope":self.scope,"producer":producer,"producer_sha256":self._spec["owners"][producer],
            "port":port,"space":space,"revision":revision,"shape":[width],"dtype":"float32",
            "validity":validity,"bytes":size,"value_sha256":value_sha}
        oid=_hash(row)
        require(oid not in self._offers,"serial repeated offer")
        self._offers[oid]=row;self._latest[key]=oid
        if copied is not None:
            self._values[oid]=copied
        self._published+=size;self._resident+=size;self._peak=max(self._peak,self._resident)
        self._record("OFFER",producer,offer=oid)
        return oid

    def offers(self, actor):
        self._actor(actor)
        return deepcopy(self._offers)

    def requests(self, actor):
        self._actor(actor)
        return deepcopy(self._requests)

    def _compatible(self, oid, rid):
        if oid not in self._offers or rid not in self._requests:
            return False
        o=self._offers[oid];q=self._requests[rid]
        return (oid in self._values and oid not in self._grants and rid not in self._matched
            and o["validity"]=="VALID" and o["producer"]!=q["receiver"] and
            self._latest[(o["producer"],o["port"],o["space"])]==oid and
            all(o[k]==q[k] for k in ("scope","port","space","revision","shape","dtype")))

    def compatible_requests(self, producer, offer):
        self._actor(producer)
        require(offer in self._offers and self._offers[offer]["producer"]==producer,"serial offer ownership")
        return tuple(sorted(r for r in self._requests if self._compatible(offer,r)))

    def grant(self, producer, offer, request):
        self._actor(producer);self._room()
        require(offer in self._offers and self._offers[offer]["producer"]==producer and
            self._compatible(offer,request),"serial grant incompatibility/ownership")
        self._grants[offer]=request;self._matched[request]=offer
        self._record("GRANT",producer,offer=offer,request=request)

    def granted_offer(self, receiver, request):
        self._actor(receiver)
        require(request in self._requests and self._requests[request]["receiver"]==receiver,"serial request ownership")
        return self._matched.get(request)

    def consume(self, receiver, offer, request):
        self._actor(receiver);self._room()
        require(request in self._requests and self._requests[request]["receiver"]==receiver
            and self._grants.get(offer)==request and offer in self._values and offer not in self._consumed,
            "serial consumption scope/ownership/single use")
        value=self._values[offer]
        require(_hash(value.tolist())==self._offers[offer]["value_sha256"],"serial activation integrity")
        del self._values[offer];self._consumed.add(offer)
        self._resident-=self._offers[offer]["bytes"]
        self._record("CONSUME",receiver,offer=offer,request=request)
        return value

    def finish(self):
        if self._closed is None:
            outstanding=sorted(set(self._offers)-self._consumed)
            unfulfilled=sorted(r for r in self._requests if self._matched.get(r) not in self._consumed)
            self._values.clear();self._resident=0
            self._closed={"spec":deepcopy(self._spec),"scope":self.scope,"events":deepcopy(self._events),
                "offers":deepcopy(self._offers),"requests":deepcopy(self._requests),"grants":dict(self._grants),
                "consumed":sorted(self._consumed),"unconsumed":outstanding,"unfulfilled":unfulfilled,
                "published_bytes":self._published,"peak_resident_bytes":self._peak,"resident_bytes":0}
        return deepcopy(self._closed)


def install_journal(db):
    require(not db.in_transaction,"serial journal initialization requires idle database")
    db.execute("CREATE TABLE IF NOT EXISTS serial_workspace_receipts_v1(scope TEXT PRIMARY KEY, receipt TEXT NOT NULL, sha TEXT NOT NULL)")


def persist(db, workspace):
    require(db.in_transaction and type(workspace) is SerialWorkspace and workspace._closed is not None,
        "serial receipt requires closed workspace and caller transaction")
    receipt=workspace.finish();sha=_hash(receipt)
    prior=db.execute("SELECT receipt,sha FROM serial_workspace_receipts_v1 WHERE scope=?",(workspace.scope,)).fetchone()
    if prior is not None:
        require(prior[1]==sha and json.loads(prior[0])==receipt,"serial receipt conflict")
    else:
        db.execute("INSERT INTO serial_workspace_receipts_v1 VALUES(?,?,?)",
            (workspace.scope,json.dumps(receipt,sort_keys=True,separators=(",",":"),allow_nan=False),sha))
    return sha


def read_receipt(db, scope, *, expected_sha256):
    _hex(scope);_hex(expected_sha256)
    row=db.execute("SELECT receipt,sha FROM serial_workspace_receipts_v1 WHERE scope=?",(scope,)).fetchone()
    require(row is not None and row[1]==expected_sha256,"serial receipt missing/pin")
    try:
        receipt=json.loads(row[0])
        require(_hash(receipt)==expected_sha256 and receipt["scope"]==scope and
            _hash(receipt["spec"])==scope and receipt["spec"]["contract"]==CONTRACT,"serial receipt integrity")
    except (ValueError,TypeError,KeyError) as e:
        raise ContractError("serial receipt schema") from e
    return receipt
