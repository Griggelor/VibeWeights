"""Append-only population revisions; genesis and historical receipts unchanged."""
import json
import re
from .abi import ContractError
from .qwen3_fragments import _hash
from .environment import identifier


def create_revision_table(db):
    db.execute("""CREATE TABLE IF NOT EXISTS social_population_revisions_v1(
        session TEXT NOT NULL, revision INTEGER NOT NULL, previous_sha TEXT NOT NULL,
        spec TEXT NOT NULL, spec_sha TEXT NOT NULL, PRIMARY KEY(session,revision),
        UNIQUE(session,spec_sha))""")
    db.execute('''CREATE TABLE IF NOT EXISTS social_population_revision_heads_v1(
        session TEXT PRIMARY KEY, revision INTEGER NOT NULL, spec_sha TEXT NOT NULL)''')


def _decode(raw,sha):
    try:
        s=json.loads(raw)
        if (_hash(s)!=sha or s['contract']!='social-episodes-v1'
            or set(s)-{'contract','width','output_width','cores','credit_policy','impulse_source_sha256','head_policy','reference_abi','self_credit_policy','experimental_policy'}
            or ('impulse_source_sha256' in s and (type(s['impulse_source_sha256']) is not str or not re.fullmatch('[0-9a-f]{64}',s['impulse_source_sha256'])))
            or s.get('head_policy','online-sgd-v1') not in ('online-sgd-v1','local-ridge-replay-v2','quadratic-online-sgd-v1','local-stratified-ridge-v1')
            or s.get('credit_policy','leave-one-out-v1') not in ('native-text-social-v1','leave-one-out-v1','isolated-activation-v2','serial-causal-v1','serial-multiport-causal-v1','serial-consent-causal-v1','serial-context-causal-v1','serial-context-four-causal-v1','serial-context-acquired-experiment-v1','serial-context-acquired-persistent-v1','serial-context-six-experiment-v1','serial-context-six-persistent-v1','serial-context-seven-persistent-v1')
            or (s.get('credit_policy')=='native-text-social-v1' and (s['output_width']!=1 or not 1<=len(s['cores'])<=4
                or 'impulse_source_sha256' not in s or any(k in s for k in ('reference_abi','experimental_policy','self_credit_policy'))
                or s.get('head_policy','online-sgd-v1') not in ('online-sgd-v1','local-ridge-replay-v2','local-stratified-ridge-v1')))
            or (s.get('credit_policy')=='serial-causal-v1' and (s['output_width']!=1 or len(s['cores'])!=2
                or any(k in s for k in ('reference_abi','experimental_policy','self_credit_policy','head_policy'))))
            or (s.get('credit_policy')=='serial-multiport-causal-v1' and (s['output_width']!=3 or len(s['cores'])!=3
                or any(k in s for k in ('reference_abi','experimental_policy','self_credit_policy','head_policy'))))
            or (s.get('credit_policy') in ('serial-consent-causal-v1','serial-context-causal-v1') and (s['output_width']!=1 or len(s['cores'])!=3
                or any(k in s for k in ('reference_abi','experimental_policy','self_credit_policy','head_policy'))))
            or (s.get('credit_policy')=='serial-context-four-causal-v1' and (s['output_width']!=1 or len(s['cores'])!=4
                or any(k in s for k in ('reference_abi','experimental_policy','self_credit_policy','head_policy'))))
            or (s.get('credit_policy')=='serial-context-acquired-experiment-v1' and (s['output_width']!=1 or len(s['cores']) not in (4,5)
                or s['width']!=32 or 'impulse_source_sha256' not in s
                or any(k in s for k in ('reference_abi','experimental_policy','self_credit_policy','head_policy'))))
            or (s.get('credit_policy')=='serial-context-acquired-persistent-v1' and (s['output_width']!=1 or len(s['cores'])!=5
                or s['width']!=32 or 'impulse_source_sha256' not in s
                or any(k in s for k in ('reference_abi','experimental_policy','self_credit_policy','head_policy'))))
            or (s.get('credit_policy') in ('serial-context-six-experiment-v1','serial-context-six-persistent-v1') and (s['output_width']!=1 or len(s['cores'])!=6
                or s['width']!=32 or 'impulse_source_sha256' not in s
                or any(k in s for k in ('reference_abi','experimental_policy','self_credit_policy','head_policy'))))
            or (s.get('credit_policy')=='serial-context-seven-persistent-v1' and (s['output_width']!=1 or len(s['cores'])!=7
                or s['width']!=32 or 'impulse_source_sha256' not in s
                or any(k in s for k in ('reference_abi','experimental_policy','self_credit_policy','head_policy'))))
            or ('self_credit_policy' in s and (s['self_credit_policy']!='directional-v1' or s.get('credit_policy')!='isolated-activation-v2'))
            or any(type(s[k]) is not int or not 1<=s[k]<=64 for k in ('width','output_width'))
            or ('reference_abi' in s and (s['reference_abi']!='signed-binary-multiport-v1' or not 3<=s['output_width']<=8 or 'impulse_source_sha256' not in s or s.get('credit_policy')!='isolated-activation-v2'))
            or ('experimental_policy' in s and (s['experimental_policy']!='blind-fragment-v1' or s.get('reference_abi')!='signed-binary-multiport-v1'))
            or type(s['cores']) is not dict or not 1<=len(s['cores'])<=32
            or any(identifier(k)!=k or type(v) is not str or not re.fullmatch('[0-9a-f]{64}',v)
                   for k,v in s['cores'].items())):
            raise ContractError('social population revision integrity')
    except (ValueError,TypeError,KeyError) as e:
        raise ContractError('social population revision integrity') from e
    return s


def additive(previous,current):
    """No mutation, deletion, ABI change, or replacement of any existing ID."""
    return (previous.get('credit_policy') not in ('serial-causal-v1','serial-multiport-causal-v1','serial-consent-causal-v1','serial-context-causal-v1','serial-context-four-causal-v1','serial-context-acquired-experiment-v1','serial-context-acquired-persistent-v1','serial-context-six-experiment-v1','serial-context-six-persistent-v1','serial-context-seven-persistent-v1') and
            {k:v for k,v in previous.items() if k!='cores'}==
            {k:v for k,v in current.items() if k!='cores'}
            and len(current['cores'])>len(previous['cores'])
            and all(current['cores'].get(k)==v for k,v in previous['cores'].items()))


SERIAL_EXPANSION="serial-three-to-four-revision-v1"
SERIAL_TABLE="social_serial_expansion_v1"
PERSISTENT_TABLE="social_serial_persistent_expansion_v1"
PERSISTENT_POLICY="serial-context-acquired-persistent-v1"
SIX_PERSISTENT_POLICY="serial-context-six-persistent-v1"
SIX_TABLE="social_serial_six_admission_v1"
SEVEN_PERSISTENT_POLICY="serial-context-seven-persistent-v1"
SEVEN_TABLE="social_serial_seven_admission_v1"


def serial_expansion_shape(previous,current):
    """Only the exact managed contextual three -> four ABI upgrade."""
    return (previous.get('credit_policy')=='serial-context-causal-v1'
        and current.get('credit_policy')=='serial-context-four-causal-v1'
        and previous.get('width')==32 and previous.get('output_width')==1
        and 'impulse_source_sha256' in previous
        and {k:v for k,v in previous.items() if k not in ('cores','credit_policy')}==
            {k:v for k,v in current.items() if k not in ('cores','credit_policy')}
        and len(previous['cores'])==3 and len(current['cores'])==4
        and all(current['cores'].get(k)==v for k,v in previous['cores'].items()))


def _serial_event(db,session,previous,current):
    if not serial_expansion_shape(previous,current):return False
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(SERIAL_TABLE,)).fetchone() is None:return False
    row=db.execute("SELECT event,sha FROM social_serial_expansion_v1 WHERE session=?",(session,)).fetchone()
    if row is None:return False
    try:
        event=json.loads(row[0]);new=set(current['cores'])-set(previous['cores'])
        if (_hash(event)!=row[1] or set(event)!={'contract','session','previous','current','owner','proof','parent_source','weight_budget_bytes','serial_budget'}
            or event['contract']!=SERIAL_EXPANSION or event['session']!=session
            or event['previous']!=_hash(previous) or event['current']!=_hash(current) or new!={event['owner']}
            or event['parent_source']['population_sha256']!=event['previous']
            or type(event['weight_budget_bytes']) is not int or not 0<=event['weight_budget_bytes']<2**63):
            raise ContractError('serial expansion revision event integrity')
        from .social_serial import normalize_budget
        normalize_budget(event['serial_budget'])
        if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='managed_serial_records_v1'").fetchone() is None:
            raise ContractError('serial expansion revision proof missing')
        proof_row=db.execute('SELECT record FROM managed_serial_records_v1 WHERE session=? AND sha=? AND length(record)<=?',
            (session,event['proof'],256*1024)).fetchone()
        if proof_row is None:raise ContractError('serial expansion revision proof missing')
        proof=json.loads(proof_row[0])
        if (_hash(proof)!=event['proof'] or proof['contract']!='serial-four-prospective-qualification-v1'
            or proof['session']!=session or proof['qualified'] is not True or proof['candidate']!=event['owner']
            or proof['parent_source']!=event['parent_source'] or proof['prospective_spec']!=current
            or sum(r['bytes'] for r in proof['materials'])>event['weight_budget_bytes']):
            raise ContractError('serial expansion revision proof integrity')
        return True
    except ContractError:raise
    except (ValueError,TypeError,KeyError,IndexError) as e:
        raise ContractError('serial expansion revision event schema') from e


def _persistent_exists(db,session):
    return (db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (PERSISTENT_TABLE,)).fetchone() is not None and
        db.execute("SELECT 1 FROM social_serial_persistent_expansion_v1 WHERE session=?",
        (session,)).fetchone() is not None)


def _six_exists(db,session):
    return (db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(SIX_TABLE,)).fetchone() is not None
            and db.execute("SELECT 1 FROM "+SIX_TABLE+" WHERE session=?",(session,)).fetchone() is not None)


def _seven_exists(db,session):
    return (db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(SEVEN_TABLE,)).fetchone() is not None
            and db.execute("SELECT 1 FROM "+SEVEN_TABLE+" WHERE session=?",(session,)).fetchone() is not None)


def history(db,session):
    """Genesis plus fully validated chain, at most 31 additive transitions."""
    identifier(session)
    row=db.execute('SELECT contract,spec_sha FROM social_population_v1 WHERE session=?',(session,)).fetchone()
    if row is None:
        if _persistent_exists(db,session) or _six_exists(db,session) or _seven_exists(db,session):raise ContractError("persistent serial orphan revision event")
        return []
    first=_decode(*row)
    if first.get("credit_policy") in (PERSISTENT_POLICY,SIX_PERSISTENT_POLICY,SEVEN_PERSISTENT_POLICY):raise ContractError("persistent serial revision cannot be genesis")
    result=[(first,row[1])]
    # Legacy databases need no migration of their immutable genesis.
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='social_population_revisions_v1'").fetchone() is None:
        if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(SERIAL_TABLE,)).fetchone() and db.execute(
            "SELECT 1 FROM social_serial_expansion_v1 WHERE session=?",(session,)).fetchone():
            raise ContractError('serial expansion orphan revision event')
        if _persistent_exists(db,session) or _six_exists(db,session) or _seven_exists(db,session):raise ContractError("persistent serial orphan revision event")
        return result
    rows=db.execute('SELECT revision,previous_sha,spec,spec_sha FROM social_population_revisions_v1 '
                    'WHERE session=? ORDER BY revision LIMIT 32',(session,)).fetchall()
    if len(rows)>31:raise ContractError('social population revision bound')
    for n,(rev,parent,raw,sha) in enumerate(rows,1):
        spec=_decode(raw,sha)
        allowed=additive(result[-1][0],spec) or (n==1 and _serial_event(db,session,result[-1][0],spec))
        if n==2 and not allowed and spec.get('credit_policy')==PERSISTENT_POLICY:
            from .serial_persistent_revision import validate_event
            allowed=validate_event(db,session,result[-1][0],spec)
        if n==3 and not allowed and spec.get('credit_policy')==SIX_PERSISTENT_POLICY:
            from .serial_six_admission import validate_event
            allowed=validate_event(db,session,result[-1][0],spec)
        if n==4 and not allowed and spec.get('credit_policy')==SEVEN_PERSISTENT_POLICY:
            from .serial_seven_admission import validate_event
            allowed=validate_event(db,session,result[-1][0],spec)
        if rev!=n or parent!=result[-1][1] or not allowed:
            raise ContractError('social population revision ancestry')
        result.append((spec,sha))
    # A missing/truncated tail must not silently resurrect an old population.
    head=db.execute('SELECT revision,spec_sha FROM social_population_revision_heads_v1 WHERE session=?',(session,)).fetchone()
    if (len(result)>1 and head!=(len(result)-1,result[-1][1])) or (len(result)==1 and head is not None):
        raise ContractError('social population revision head integrity')
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(SERIAL_TABLE,)).fetchone():
        exists=db.execute("SELECT 1 FROM social_serial_expansion_v1 WHERE session=?",(session,)).fetchone() is not None
        if exists != (len(result)>=2 and serial_expansion_shape(result[0][0],result[1][0])):
            raise ContractError('serial expansion orphan revision event')
    if _persistent_exists(db,session) != (len(result)>=3 and result[2][0].get('credit_policy')==PERSISTENT_POLICY):
        raise ContractError('persistent serial orphan revision event')
    if _six_exists(db,session) != (len(result)>=4 and result[3][0].get("credit_policy")==SIX_PERSISTENT_POLICY):
        raise ContractError("six admission orphan revision event")
    if _seven_exists(db,session) != (len(result)==5 and result[4][0].get("credit_policy")==SEVEN_PERSISTENT_POLICY):
        raise ContractError("seven admission orphan revision event")
    return result


def historical(chain,receipt):
    """Legacy receipts predate growth; bind those to immutable genesis."""
    if not chain:raise ContractError('social source population missing')
    sha=receipt.get('population_sha256',chain[0][1])
    for spec,digest in chain:
        if sha==digest:return spec,digest
    raise ContractError('social receipt population revision missing')


def append(db,session,expected_sha,current):
    """Caller owns BEGIN IMMEDIATE; compare-and-swap latest revision."""
    chain=history(db,session)
    if not chain or chain[-1][1]!=expected_sha:
        raise ContractError('social population stale revision')
    sha=_hash(current);raw=json.dumps(current,sort_keys=True,separators=(',',':'))
    _decode(raw,sha)
    if not additive(chain[-1][0],current):
        raise ContractError('social population growth must be additive')
    create_revision_table(db)
    db.execute('INSERT INTO social_population_revisions_v1 VALUES(?,?,?,?,?)',
               (session,len(chain),expected_sha,raw,sha))
    db.execute('INSERT INTO social_population_revision_heads_v1 VALUES(?,?,?) ON CONFLICT(session) DO UPDATE SET revision=excluded.revision,spec_sha=excluded.spec_sha',(session,len(chain),sha))
    return sha
