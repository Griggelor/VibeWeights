"""Content-addressed, append-only research value material in the existing Catalog.

Only frozen ordinary FP32 CPU value banks are accepted. Host-provided
practice and backbone digests are provenance bindings, not truth evidence.
No row is inserted into the active expert population.
"""
import hashlib
import json
import math
import uuid
import torch
from safetensors import safe_open
from safetensors.torch import save_file
from .abi import ContractError
from .factory import Catalog,digest
from .native_value_bank import NativeValueBank
from .native_value_extension import value_bank_digest,_digest

CONTRACT='native-value-material-v1'
TABLE='native_value_materials_v1'
MAX_BYTES=2*1024*1024
FIELDS={'contract','backbone_sha256','target_layer','practice_sha256','parent',
        'dim','slots','max_fraction','file_sha256','bytes','state_sha256','status'}

def _json(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)

def _sha(obj):
    return hashlib.sha256(_json(obj).encode()).hexdigest()

def _hex(value):
    if type(value) is not str or len(value)!=64 or any(c not in '0123456789abcdef' for c in value):
        raise ContractError('value material pin')
    return value

def _layer(value):
    if type(value) is not int or not 0<=value<4096:raise ContractError('value material target layer')
    return value

def _cap(value):
    if type(value) not in (int,float) or not math.isfinite(value) or not 0<value<=1:
        raise ContractError('value material residual cap')
    return float(value)

class NativeValueMaterials:
    """Immutable staging receipts, separate from Catalog's active experts."""
    def __init__(self,catalog):
        if not isinstance(catalog,Catalog) or catalog.db.in_transaction:
            raise ContractError('value material idle catalog')
        self.catalog=catalog;self.db=catalog.db
        self.db.execute(f'CREATE TABLE IF NOT EXISTS {TABLE}(sha TEXT PRIMARY KEY,record TEXT NOT NULL)')
        self.db.commit()

    def receipt(self,sha):
        _hex(sha)
        row=self.db.execute(f'SELECT record FROM {TABLE} WHERE sha=?',(sha,)).fetchone()
        if row is None:raise ContractError('unknown value material')
        try:r=json.loads(row[0])
        except (ValueError,TypeError) as exc:raise ContractError('value material record') from exc
        if (type(r) is not dict or set(r)!=FIELDS or r['contract']!=CONTRACT
                or r['status']!='STAGED_RESEARCH' or _json(r)!=row[0] or _sha(r)!=sha
                or type(r['dim']) is not int or not 1<=r['dim']<=4096
                or type(r['slots']) is not int or not 2<=r['slots']<=64
                or type(r['bytes']) is not int or not 0<r['bytes']<=MAX_BYTES):
            raise ContractError('value material receipt integrity')
        for k in ('backbone_sha256','practice_sha256','file_sha256','state_sha256'):_hex(r[k])
        if r['parent'] is not None:_hex(r['parent'])
        _layer(r['target_layer']);_cap(r['max_fraction'])
        return r

    def _read_bank(self,r):
        path=self.catalog.root/(_hex(r['file_sha256'])+'.safetensors')
        if (path.is_symlink() or not path.is_file() or path.stat().st_size!=r['bytes']
                or digest(path)!=r['file_sha256']):
            raise ContractError('value material file integrity')
        with safe_open(str(path),framework='pt',device='cpu') as f:
            if f.metadata()!={'contract':CONTRACT} or set(f.keys())!={'values'}:
                raise ContractError('value material tensor ABI')
            v=f.get_tensor('values')
        if v.dtype!=torch.float32 or v.shape!=(r['slots'],r['dim']) or not torch.isfinite(v).all():
            raise ContractError('value material tensor shape')
        bank=NativeValueBank(r['dim'],r['slots'],max_fraction=r['max_fraction'])
        bank.load_state_dict({'values':v},strict=True);bank.eval().requires_grad_(False)
        if value_bank_digest(bank)!=r['state_sha256']:raise ContractError('value material state integrity')
        return bank

    @staticmethod
    def _edge(child,parent,prior):
        if (child['backbone_sha256']!=parent['backbone_sha256']
                or child['target_layer']!=parent['target_layer']
                or child['dim']!=parent['dim'] or child['max_fraction']!=parent['max_fraction']
                or child['slots']<=parent['slots']
                or _digest(prior[:parent['slots']],child['max_fraction'])!=parent['state_sha256']):
            raise ContractError('value material parent prefix')

    def restore(self,sha,*,expected_backbone_sha256,target_layer):
        """Check all ancestors, not merely the immediate parent receipt."""
        _hex(expected_backbone_sha256);_layer(target_layer)
        r=self.receipt(sha)
        if r['backbone_sha256']!=expected_backbone_sha256 or r['target_layer']!=target_layer:
            raise ContractError('value material native binding')
        bank=self._read_bank(r);child=bank;seen={sha}
        while r['parent'] is not None:
            psha=r['parent']
            if psha in seen or len(seen)>=63:raise ContractError('value material ancestry')
            seen.add(psha);p=self.receipt(psha);previous=self._read_bank(p)
            self._edge(r,p,child.values)
            r,child=p,previous
        return bank

    def stage(self,bank,*,backbone_sha256,target_layer,practice_sha256,parent=None):
        """Stage a frozen root or strict append revision; return receipt hash.

        Idempotent for identical material/provenance. A failed stage may
        leave an unreferenced content-addressed file, never an expert row.
        """
        _hex(backbone_sha256);_hex(practice_sha256);_layer(target_layer)
        if (self.db.in_transaction or type(bank) is not NativeValueBank or bank.training
                or any(p.requires_grad or p.device.type!='cpu' for p in bank.parameters())):
            raise ContractError('frozen CPU value bank and idle catalog required')
        cap=_cap(bank.max_fraction);state=value_bank_digest(bank)
        record=dict(contract=CONTRACT,backbone_sha256=backbone_sha256,target_layer=target_layer,
            practice_sha256=practice_sha256,parent=parent,dim=bank.dim,slots=bank.slots,
            max_fraction=cap,state_sha256=state,status='STAGED_RESEARCH')
        # Snapshot before serialization; the trusted host must serialize
        # mutations and use an independently verified backbone binding.
        values=bank.values.detach().contiguous().clone()
        if _digest(values,cap)!=state:raise ContractError('value material snapshot')
        temp=self.catalog.root/(uuid.uuid4().hex+'.tmp')
        try:
            self.db.execute('BEGIN IMMEDIATE')
            if parent is not None:
                self.restore(parent,expected_backbone_sha256=backbone_sha256,target_layer=target_layer)
                self._edge(record,self.receipt(parent),values)
            save_file({'values':values},str(temp),metadata={'contract':CONTRACT})
            file_sha=digest(temp);size=temp.stat().st_size
            if not 0<size<=MAX_BYTES:raise ContractError('value material byte budget')
            path=self.catalog.root/(file_sha+'.safetensors')
            if path.is_symlink():raise ContractError('value material symlink')
            if path.exists():
                if not path.is_file() or digest(path)!=file_sha:raise ContractError('value material collision')
            else:temp.replace(path)
            record.update(file_sha256=file_sha,bytes=size)
            sha=_sha(record);raw=_json(record)
            self.db.execute(f'INSERT OR IGNORE INTO {TABLE} VALUES(?,?)',(sha,raw))
            if self.receipt(sha)!=record:raise ContractError('value material receipt collision')
            self.db.commit()
            return sha
        except BaseException:
            self.db.rollback();raise
        finally:temp.unlink(missing_ok=True)
