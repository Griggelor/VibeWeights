"""Adaptive questions, local to an opt-in profile and the verified laboratory lineage."""
from copy import deepcopy
from contextlib import closing
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import random
import sqlite3
import stat

from .access11bc import strip_style
from .adaptive11bm import Adaptive, AdaptivePractice, Bank, Expert, RATES, number
from .questions11bc import DOMAINS, unique_fields


def require(ok):
    if not ok:
        raise ValueError('Ungültiger adaptiver Lernstand.')


def restore(data):
    require(type(data) is dict and set(data)=={'version','prior','banks'} and
            type(data['version']) is int and data['version']==1 and type(data['prior']) is list
            and type(data['banks']) is list)
    model = Adaptive(data['prior'])
    for keys, raw in data['banks']:
        require(type(keys) is list and 2<=len(keys)<=3 and all(type(k) is str for k in keys)
                and sorted(set(keys))==keys and tuple(keys) not in model.banks)
        family = next((f for f,d in DOMAINS.items() if set(keys)<=set(d)),None)
        require(family is not None)
        domain = DOMAINS[family]
        axes = {k:max(v for v in values if type(v) is int)
                for k,values in domain.items() if k not in keys
                and any(type(v) is int for v in values)}
        require(type(raw) is dict and set(raw)=={'n','last','experts'})
        n, last, specs = raw['n'],raw['last'],raw['experts']
        m = len(RATES)
        require(type(n) is int and 1<=n<=2**53 and type(last) is dict and
                all(k in axes and type(v) is int and 0<=v<=axes[k] for k,v in last.items()))
        require(type(specs) is list and m<=len(specs)<=m*(6+int(math.log2(n+1)))
                and len(specs)%m==0)
        bank = Bank(model.prior)
        bank.n,bank.last,bank.experts = n,last.copy(),[]
        thresholds = set()
        for i,(rank,axis,cut,evidence,cells) in enumerate(specs):
            require(type(rank) is int and rank==i%m and type(axis) is str and number(cut)
                    and number(evidence) and abs(evidence)<1.e5 and type(cells) is list)
            if i<m:
                require(axis=='' and cut==0 and (rank!=0 or evidence==0.))
            else:
                require(axis in last and 0<cut<axes[axis] and float(cut*2).is_integer()
                        and (n>1 or not cells))
                if rank==0:
                    require((axis,cut) not in thresholds)
                    thresholds.add((axis,cut))
                else:
                    require((axis,cut)==(bank.experts[-1].axis,bank.experts[-1].cut))
            e=Expert(rank,axis,cut,evidence)
            for s,k,h,t in cells:
                require(type(s) is int and s in ((0,1,2) if axis else (0,))
                        and k in keys and (s,k) not in e.cells
                        and number(h) and number(t) and 0<=h<=t<=n)
                e.cells[s,k]=(h,t)
            total=math.fsum(t for h,t in e.cells.values())
            require(total<=n+1.e-7)
            if i<m:
                rate=RATES[rank]
                expected=n if rate==1 else (1-rate**n)/(1-rate)
                require(math.isclose(total,expected,rel_tol=1.e-9,abs_tol=1.e-10))
            if rank:
                require(e.cells.keys()==bank.experts[-1].cells.keys())
            bank.experts.append(e)
        model.banks[tuple(keys)] = bank
    return model


def encode(obj):
    return json.dumps(obj,sort_keys=True,allow_nan=False,separators=(',',':')).encode()


class ProfileConflict(ValueError):
    """This session no longer owns the stored revision."""


class Profile:
    """One compare-and-swap revision per local profile, including tombstones."""
    def __init__(self, path, anchor):
        self.path,self.anchor = Path(path),anchor
        self.receipt=None
        try:
            fd=os.open(self.path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        except FileExistsError:
            if self.path.is_symlink() or not self.path.is_file():
                raise ValueError('Ungeeigneter Speicherpfad.')
        else:
            os.close(fd)

    def connection(self):
        meta=self.path.lstat()
        if not stat.S_ISREG(meta.st_mode) or meta.st_nlink!=1:
            raise ValueError('Ungeeigneter Speicherpfad.')
        if os.name=='posix' and (meta.st_mode & 0o077 or meta.st_uid!=os.geteuid()):
            raise ValueError('Die lokale Lerndatei muss dem eigenen Konto allein gehören (0600).')
        db=sqlite3.connect(self.path.absolute().as_uri()+'?mode=rw',uri=True,timeout=2.)
        try:
            require(db.execute('PRAGMA secure_delete=ON').fetchone()==(1,))
            return db
        except BaseException:
            db.close()
            raise

    def load(self):
        with closing(self.connection()) as db,db:
            db.execute('CREATE TABLE IF NOT EXISTS progress (id INTEGER PRIMARY KEY CHECK(id=1),'
                       'rev INTEGER NOT NULL, state BLOB, check_value TEXT)')
            row=db.execute('SELECT rev,state,check_value FROM progress WHERE id=1').fetchone()
        if row is None:
            return 0,None,None
        revision,blob,receipt=row
        self.receipt=receipt
        require(type(revision) is int and revision>0)
        if blob is None:
            require(receipt is None)
            return revision,None,None
        require(type(blob) is bytes and sha256(blob).hexdigest()==receipt)
        try:
            d=json.loads(blob,object_pairs_hook=unique_fields)
            require(type(d) is dict and set(d)=={'anchor','revision','version','policy','random'}
                    and type(d['version']) is int and d['version']==1 and d['anchor']==self.anchor
                    and type(d['revision']) is int and d['revision']==revision)
            model=restore(d['policy'])
            state=d['random']
            require(type(state) is list and len(state)==625 and type(state[-1]) is int and
                    0<=state[-1]<=624 and all(type(i) is int and 0<=i<=4294967295 for i in state))
            rng=random.Random()
            rng.setstate((3,tuple(state),None))
            return revision,model,rng
        except (ValueError,TypeError,KeyError,IndexError,OverflowError,AttributeError,RecursionError) as e:
            raise ValueError('Adaptiver Lernstand nicht lesbar. Keine Änderung.') from e

    def check(self,revision,session=None,*,delete=False):
        with closing(self.connection()) as db,db:
            db.execute('BEGIN IMMEDIATE' if session is not None else 'BEGIN')
            row=db.execute('SELECT rev,state,check_value FROM progress WHERE id=1').fetchone()
            rev,raw,check=row if row else (0,None,None)
            actual=sha256(raw).hexdigest() if type(raw) is bytes else None
            if (rev!=revision or check!=self.receipt or actual!=self.receipt
                    or (raw is not None and type(raw) is not bytes)):
                raise ProfileConflict('Übung in anderer Sitzung geändert. Seite neu laden und Aufgabe erneut stellen.')
            if session is None:
                return revision
            version=revision+1
            blob=receipt=None
            if not delete:
                policy=session.policy.export()
                restore(policy)
                blob=encode(dict(anchor=self.anchor,revision=version,version=1,policy=policy,
                                 random=list(session.rng.getstate()[1])))
                receipt=sha256(blob).hexdigest()
            db.execute('INSERT OR REPLACE INTO progress VALUES (1,?,?,?)',(version,blob,receipt))
            saved=db.execute('SELECT rev,state,check_value FROM progress WHERE id=1').fetchone()
            require(saved==(version,blob,receipt))
        self.receipt=receipt
        return version


class Durable(AdaptivePractice):
    """Counts, split positions and last numerical features persist. No dialogue text."""
    def __init__(self,anchor,reader,weights,*,path,seed=None):
        super().__init__(anchor,reader,weights,seed)
        self.profile=Profile(path,anchor)
        self.revision,model,rng=self.profile.load()
        if model is not None:
            self.policy,self.rng=model,rng
            self.updates=sum(b.n for b in model.banks.values())
        self.route=None

    def choose(self,options):
        # If exactly one legal question can ever resolve this frame in one
        # step, there is nothing to learn about the choice from the answer.
        possible=[k for k,(_,fraction) in options.items() if fraction>0]
        if len(options)>1 and len(possible)==1:
            self.pending_group=()
            self.route='deduced'
            return possible[0]
        self.route='adaptive' if len(options)>1 else 'single'
        return super().choose(options)

    def execute(self,text):
        content,_=strip_style(text)
        command=content.casefold().partition(' ')[0]
        self.profile.check(self.revision)
        candidate=deepcopy(self)
        candidate.route=None
        result=AdaptivePractice.execute(candidate,text)
        deleted=command in ('widerruf','korrektur')
        if deleted:
            candidate.rng=random.Random()
        if deleted or candidate.updates!=self.updates:
            candidate.revision=candidate.profile.check(self.revision,candidate,delete=deleted)
        else:
            self.profile.check(self.revision)
        result['cleared']=deleted
        result['selection']=candidate.route
        result['regions']=sum(len(b.experts)//len(RATES)-1 for b in candidate.policy.banks.values())
        self.__dict__.update(candidate.__dict__)
        return result
