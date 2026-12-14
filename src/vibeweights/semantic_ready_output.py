"""Opt-in semantic READY/output reference over the existing KnowledgeLedger.

Trusted host supplies a candidate extracted from a real recursion result,
and independent content and rendering verifiers. No implicit truth from
HALT, numerical state, or model output. No automatic knowledge promotion.
This is not a general native latent-to-semantic decoder or production gate.
"""
from dataclasses import asdict
import json
from .environment import identifier
from .knowledge import KnowledgeLedger,Access,integer
from .latent_local_depth import require,pin

CONTRACT='scoped-semantic-ready-v1'

def install(ledger):
    require(type(ledger) is KnowledgeLedger and not ledger.db.in_transaction,'idle existing knowledge ledger')
    ledger.db.executescript("""
    CREATE TABLE IF NOT EXISTS semantic_ready_output_v1(
        session TEXT NOT NULL, scope TEXT NOT NULL, unit TEXT NOT NULL,
        revision INTEGER NOT NULL, receipt TEXT NOT NULL, sha TEXT NOT NULL,
        PRIMARY KEY(session,scope,unit,revision));
    CREATE TRIGGER IF NOT EXISTS semantic_ready_no_update_v1
        BEFORE UPDATE ON semantic_ready_output_v1 BEGIN SELECT RAISE(ABORT,'immutable semantic output'); END;
    CREATE TRIGGER IF NOT EXISTS semantic_ready_no_delete_v1
        BEFORE DELETE ON semantic_ready_output_v1 BEGIN SELECT RAISE(ABORT,'immutable semantic output'); END;
    """)

def sha(v):return type(v) is str and len(v)==64 and all(c in '0123456789abcdef' for c in v)
def text(v,limit):return type(v) is str and 0<len(v.strip()) and len(v)<=limit

def prior(ledger,session,scope,unit):
    row=ledger.db.execute('SELECT revision,receipt,sha FROM semantic_ready_output_v1 WHERE session=? AND scope=? AND unit=? ORDER BY revision DESC LIMIT 1',
        (session,scope,unit)).fetchone()
    if row is None:return 0,None
    rev,raw,digest=row;receipt=json.loads(raw)
    require(pin(receipt)==digest and receipt['candidate']['revision']==rev
        and receipt['candidate']['session']==session and receipt['candidate']['scope']==scope
        and receipt['candidate']['unit']==unit,'exact previous semantic output receipt')
    return rev,digest

def evidence(ledger,access,candidate):
    out=[]
    for rid in candidate['records']:
        v=ledger.current_verified(rid,access)
        require(v.scope in ('global',candidate['scope']),'semantic output cannot widen evidence scope')
        out.append(asdict(v))
    return out

def snapshot(ledger,access,candidate):
    rev,digest=prior(ledger,candidate['session'],candidate['scope'],candidate['unit'])
    require(candidate['revision']==rev+1 and candidate['previous']==digest,'stale semantic output revision')
    return evidence(ledger,access,candidate)

def release(ledger,access,*,candidate,trace,expected_trace_sha256,content_verifier,
            content_verifier_sha256,renderer,renderer_sha256,fidelity_verifier,
            fidelity_verifier_sha256,permit_output=False):
    """Return one checked reference output; no streaming or external send.

    Callbacks run outside the DB lock. Re-check live knowledge and the exact
    predecessor under the final transaction before returning any output.
    Scope permission is trusted host authorization, not a sandbox.
    """
    require(type(access) is Access and permit_output is True and type(candidate) is dict
        and set(candidate)=={'session','scope','unit','revision','previous','group','state_sha256',
            'claim','records','correction','status'} and candidate['status']=='READY'
        and text(candidate['claim'],4096) and type(candidate['correction']) is bool,
        'explicit semantic READY candidate and output permission')
    for k in ('session','scope','unit','group'):identifier(candidate[k])
    require(candidate['scope'] in access.scopes,'authorized semantic output scope')
    integer(candidate['revision'])
    require((candidate['revision']==1 and candidate['previous'] is None and not candidate['correction'])
        or (candidate['revision']>1 and sha(candidate['previous']) and candidate['correction']),
        'explicit semantic correction revision')
    require(type(candidate['records']) is list and 1<=len(candidate['records'])<=64
        and all(type(v) is int and v>0 for v in candidate['records'])
        and len(set(candidate['records']))==len(candidate['records']),'exact semantic evidence revisions')
    require(type(trace) is dict and trace.get('contract')=='aligned-intergroup-consent-v1'
        and trace.get('release_authorized') is False and sha(expected_trace_sha256)
        and pin(trace)==expected_trace_sha256 and type(trace.get('final_state_sha256')) is dict
        and sha(candidate['state_sha256'])
        and trace['final_state_sha256'].get(candidate['group'])==candidate['state_sha256'],
        'READY bound to actual recursion state, not shadow')
    require(all(callable(v) for v in (content_verifier,renderer,fidelity_verifier))
        and all(sha(v) for v in (content_verifier_sha256,renderer_sha256,fidelity_verifier_sha256))
        and renderer_sha256 not in (content_verifier_sha256,fidelity_verifier_sha256),
        'separate explicit semantic and rendering contracts')
    # Canonical copies avoid accidental alias mutation by callbacks.
    c=json.loads(json.dumps(candidate,allow_nan=False))
    install(ledger)
    with ledger.db:
        ledger.db.execute('BEGIN')
        before=snapshot(ledger,access,c)
    unit=dict(contract=CONTRACT,candidate=c,trace_sha256=expected_trace_sha256,
        evidence_sha256=pin(before),epistemic_status='VERIFIED_IN_SCOPE')
    def copy(v):return json.loads(json.dumps(v,allow_nan=False))
    require(content_verifier(copy(unit),copy(before)) is True,'independent semantic content review refused')
    # The renderer receives only the checked semantic unit, not the original
    # question, private state, oracle, or additional knowledge lookup.
    rendered=renderer(copy(unit))
    require(text(rendered,8192),'bounded semantic rendering')
    require(fidelity_verifier(copy(unit),rendered) is True,'independent semantic rendering fidelity refused')
    receipt=dict(contract=CONTRACT,candidate=c,unit_sha256=pin(unit),trace_sha256=expected_trace_sha256,
        evidence_sha256=unit['evidence_sha256'],content_verifier_sha256=content_verifier_sha256,
        renderer_sha256=renderer_sha256,fidelity_verifier_sha256=fidelity_verifier_sha256,
        output=rendered,output_sha256=pin(rendered),status='CHECKED_REFERENCE_OUTPUT',
        correction=c['correction'],production_release_authorized=False,
        semantic_decoder_generalization_proven=False)
    digest=pin(receipt)
    require(not ledger.db.in_transaction,'idle output commit boundary')
    with ledger.db:
        ledger.db.execute('BEGIN IMMEDIATE')
        require(snapshot(ledger,access,c)==before,'semantic evidence changed before output commit')
        ledger.db.execute('INSERT INTO semantic_ready_output_v1 VALUES(?,?,?,?,?,?)',
            (c['session'],c['scope'],c['unit'],c['revision'],json.dumps(receipt,sort_keys=True,allow_nan=False),digest))
    return dict(receipt=receipt,sha256=digest)
