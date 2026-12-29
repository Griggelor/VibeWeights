"""Fresh evidence after a withdrawn complaint, scoped to one frozen FA answer.

The trusted host declares the source graph, evidence IDs and observation clock.
Only the head in the host database is authoritative. Snapshots can be copied
or discarded without rolling back that head. All answers remain in the council.
"""
from collections import Counter
from contextlib import closing
from dataclasses import astuple, dataclass, replace
from math import fsum, log
from pathlib import Path
import os
import sqlite3
from tempfile import NamedTemporaryFile

from .assess11fa import Case, encode, pin, validate
from .corroborate11dn import _name
from .origins11es import ancestry
from .tensor11cn import parse_json


@dataclass(frozen=True, slots=True)
class Event:
    source: str
    evidence: str
    observed: int
    agrees: bool | None
    withdraws: str | None = None

    def __post_init__(self):
        _name(self.source)
        _name(self.evidence)
        if type(self.observed) is not int or self.observed<0:
            raise ValueError('invalid observation time')
        if self.agrees is None:
            _name(self.withdraws)
        elif type(self.agrees) is not bool or self.withdraws is not None:
            raise ValueError('invalid evidence')


@dataclass(frozen=True, slots=True)
class Timeline:
    parent: str
    case: Case
    complaint: str
    origin: str
    closed: int
    paths: tuple
    events: tuple = ()

    @classmethod
    def open(cls, parent, case, complaint, origin, closed, parents):
        raw = pin(parent.pack())
        validate(parent,raw,(case,),('keep',),0)
        if type(parents) is not dict:
            raise ValueError('missing provenance')
        paths = ancestry(parents,tuple(parents))
        return cls(raw,case,complaint,origin,closed,tuple(sorted(paths.items())))

    def __post_init__(self):
        if (type(self.parent) is not str or len(self.parent)!=64
                or type(self.case) is not Case or self.case.status!='withdrawn'
                or type(self.closed) is not int or self.closed<0 or type(self.events) is not tuple
                or type(self.paths) is not tuple or _name(self.origin) not in dict(self.paths)):
            raise ValueError('expected closed notice')
        _name(self.complaint)
        # A caller cannot drop source identities from their own path. The
        # transitive closure must form the same acyclic ancestry on replay.
        if any(type(roots) is not tuple or name not in roots for name,roots in self.paths):
            raise ValueError('missing source identity')
        parents = {s:tuple(x for x in roots if x!=s) for s,roots in self.paths}
        if tuple(sorted(ancestry(parents,tuple(parents)).items()))!=self.paths:
            raise ValueError('incomplete ancestry')
        self.active()

    def active(self):
        live, used = {}, {self.complaint}
        paths = {k:frozenset(v) for k,v in self.paths}
        last = {}
        floor = self.closed
        for event in self.events:
            if (type(event) is not Event or event.source not in paths or event.observed<=floor
                    or event.evidence in used or paths[self.origin] & paths[event.source]):
                raise ValueError('old, repeated or dependent observation')
            if any(last.get(root,self.closed)>=event.observed for root in paths[event.source]):
                raise ValueError('stale source observation')
            if event.agrees is None:
                if event.source not in live or live[event.source].evidence!=event.withdraws:
                    raise ValueError('not the current observation')
                del live[event.source]
            else:
                for other in live:
                    if other!=event.source and paths[other] & paths[event.source]:
                        raise ValueError('overlapping witnesses')
                # A source can revise a finding but never counts twice.
                live[event.source] = event
            used.add(event.evidence)
            last.update(dict.fromkeys(paths[event.source],event.observed))
            if not live:
                # The last release fences all older observations. During
                # an open review independent sources may arrive out of order.
                floor = max(last.values())
        return tuple(live.values())

    @property
    def revision(self):
        return len(self.events)

    def pack(self):
        return encode(dict(schema='vw-fg-1',parent=self.parent,case=astuple(self.case),
                           complaint=self.complaint,origin=self.origin,closed=self.closed,
                           paths=self.paths,events=[astuple(e) for e in self.events]))

    def advance(self, revision, event):
        if type(revision) is not int or revision!=self.revision:
            raise ValueError('stale assessment')
        return replace(self,events=self.events+(event,))

    def restore(self, raw, expected):
        if self.events or type(raw) is not bytes or pin(raw)!=expected:
            raise ValueError('wrong timeline anchor')
        data = parse_json(raw)
        if (type(data.get('events')) is not list
                or any(type(e) is not list or len(e)!=5 for e in data['events'])):
            raise ValueError('invalid event stream')
        result = replace(self,events=tuple(Event(*e) for e in data['events']))
        if result.pack()!=raw:
            raise ValueError('different timeline basis')
        return result

    def ask(self, parent, policy, scope, text, cue):
        if pin(parent.pack())!=self.parent:
            raise ValueError('different council')
        result = parent.ask(scope,text,cue,*parent.school.terms)
        if (result.answer is not None and (result.world,cue)==self.case.key
                and policy.hold(self)):
            return replace(result,answer=None,reason='new-evidence')
        return result


@dataclass(frozen=True, slots=True)
class Reliability:
    # Each source row stores exact counts by original correctness and verdict.
    prior: tuple
    sources: tuple

    def __post_init__(self):
        if (type(self.prior) is not tuple or len(self.prior)!=2
                or any(type(n) is not int or n<0 for n in self.prior)
                or not sum(self.prior) or type(self.sources) is not tuple or not self.sources
                or any(type(r) is not tuple or len(r)!=2 or not _name(r[0])
                       or type(r[1]) is not tuple or len(r[1])!=4
                       or any(type(n) is not int or n<0 for n in r[1]) for r in self.sources)
                or len(dict(self.sources))!=len(self.sources)):
            raise ValueError('invalid calibration')

    @classmethod
    def fit(cls, examples):
        prior,counts = Counter(), Counter()
        for correct, observations in examples:
            if type(correct) is not bool:
                raise ValueError('expected resolved correctness')
            prior[correct] += 1
            seen = set()
            for source,agrees in observations:
                if _name(source) in seen or type(agrees) is not bool:
                    raise ValueError('duplicate or invalid observation')
                seen.add(source)
                counts[source,correct,agrees] += 1
        if not prior or not counts:
            raise ValueError('insufficient calibration')
        rows = tuple((s,tuple(counts[s,c,a] for c in (False,True) for a in (False,True)))
                     for s in sorted({k[0] for k in counts}))
        return cls((prior[False],prior[True]),rows)

    def hold(self, timeline):
        live = timeline.active()
        if not live:
            return False
        sources = dict(self.sources)
        wrong,right = self.prior
        odds = [log((right+1)/(wrong+1))]
        for event in live:
            if event.source not in sources:
                raise ValueError('uncalibrated witness')
            row = sources[event.source]
            a = int(event.agrees)
            odds.append(log((row[2+a]+1)/(sum(row[2:])+2)))
            odds.append(-log((row[a]+1)/(sum(row[:2])+2)))
        # Utility of keeping = P(right) - 4*P(wrong).
        return fsum(odds)<log(4.)


class Vault:
    """One host-owned anchor per original complaint. Publish bytes before tip.

    The work directory is for snapshots only. Changing or restoring both the
    trusted host and the working copy is explicitly outside this contract.
    """
    def __init__(self, host, work, basis, policy):
        if type(basis) is not Timeline or basis.events or type(policy) is not Reliability:
            raise ValueError('expected original closure')
        self.host,self.work,self.basis = Path(host), Path(work), basis
        self.policy = policy
        self.host,self.work = self.host.resolve(),self.work.resolve()
        if self.host.is_relative_to(self.work) or self.work.is_relative_to(self.host):
            raise ValueError('separate host and snapshots')
        self.work.mkdir(parents=True,exist_ok=True)
        self.host.mkdir(parents=True,exist_ok=True)
        self.key = pin(basis.pack())

    def _connect(self):
        return sqlite3.connect(self.host/'anchors.sqlite',timeout=5)

    def create(self):
        with closing(self._connect()) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS heads (key TEXT PRIMARY KEY, rev INTEGER, tip TEXT, policy TEXT)')
            self._write(self.basis)
            inserted = db.execute('INSERT INTO heads VALUES(?,0,?,?)',
                                  (self.key,self.key,pin(encode(astuple(self.policy)))))
            if inserted.rowcount != 1 or self._read(db) != self.basis:
                raise ValueError('closure not recorded')
        return self.basis

    def _write(self, timeline):
        raw = timeline.pack()
        tip = pin(raw)
        file = self.work/tip
        # Never leave a partial object under the authoritative name.
        with NamedTemporaryFile(dir=self.work,delete=False) as f:
            stage = Path(f.name)
            try:
                f.write(raw)
                f.flush()
                os.fsync(f.fileno())
            except BaseException:
                f.close()
                stage.unlink(missing_ok=True)
                raise
        try:
            os.link(stage,file)
        except FileExistsError:
            if file.is_symlink() or file.read_bytes()!=raw:
                raise ValueError('damaged object')
        finally:
            stage.unlink(missing_ok=True)
        return tip

    def _read(self, db):
        row = db.execute('SELECT rev,tip,policy FROM heads WHERE key=?',(self.key,)).fetchone()
        if not row:
            raise ValueError('unregistered closure')
        rev,tip,decision = row
        if decision!=pin(encode(astuple(self.policy))):
            raise ValueError('different assessment policy')
        path = self.work/tip
        if path.is_symlink() or not path.is_file():
            raise ValueError('missing object')
        timeline = self.basis.restore(path.read_bytes(),tip)
        if timeline.revision!=rev:
            raise ValueError('different external revision')
        return timeline

    def read(self):
        with closing(self._connect()) as db:
            return self._read(db)

    def ask(self, parent, scope, text, cue):
        """Live queries must re-open the current host anchor before answering."""
        return self.read().ask(parent,self.policy,scope,text,cue)

    def append(self, previous, event):
        with closing(self._connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            current = self._read(db)
            if type(previous) is not Timeline or previous!=current:
                raise ValueError('stale host anchor')
            child = current.advance(current.revision,event)
            self.policy.hold(child)  # Reject uncalibrated voices before publication.
            tip = self._write(child)
            db.execute('UPDATE heads SET rev=?,tip=? WHERE key=?',(child.revision,tip,self.key))
            if self._read(db) != child:
                raise ValueError('observation not recorded')
        return child
