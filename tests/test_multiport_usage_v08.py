import json
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.multiport_usage import collect_multiport,validate_multiport,ABI
from vibeweights.usage_adapters import validate_usage
from vibeweights.qwen3_fragments import _hash

def test_multiport_cooperation_proof_and_growth(tmp_path):
    path=tmp_path/'usage.sqlite';db=Cooperation(path)
    a=AffineSocialCore('a',[[0.]*6]*3,[1.,0.,0.])
    # second output +/-1 based on fourth packed value: [1,a,1,b,1,c]
    b=AffineSocialCore('b',[[0.]*6,[0.,0.,0.,2.,0.,0.],[0.]*6],[0.,-1.,0.])
    def pop(store,cores):
        return SocialPopulation(store,cores,width=1,credit_policy='isolated-activation-v2',
            impulse_source_sha256='1'*64,reference_abi=ABI)
    def episode(p,ep,i,oracle_id='oracle',bad=False):
        y=i%2;target=(1.,float(2*y-1),0.)
        return p.run('s',ep,[1.],pack_ports([[i],[y],[i]]),
            lambda v:(v==target and not bad,max(-1.,1.-sum(abs(x-y) for x,y in zip(v,target))/2)),
            oracle_id=oracle_id,all_active=True,learn=False)
    try:
        p=pop(db,[a,b])
        # Distinct training input on port0, but its label is always positive.
        for i in range(4):assert episode(p,f'old-{i}',i)['verified']
        with pytest.raises(ContractError,match='both classes'):collect_multiport(db,'s',[f'old-{i}' for i in range(4)],port=0,oracle_id='oracle')
        with pytest.raises(ContractError,match='duplicate'):collect_multiport(db,'s',[f'old-{i}' for i in range(4)],port=1,oracle_id='oracle')
        with pytest.raises(ContractError,match='active verified'):collect_multiport(db,'s',[f'old-{i}' for i in range(4)],port=2,oracle_id='oracle')
        # A new reference core with unique nonzero third port, and new
        # multiport session uses distinct input IDs and signed relation labels.
        c=AffineSocialCore('c',[[0.]*6,[0.]*6,[0.,0.,0.,0.,0.,2.]],[0.,0.,-3.])
        p=p.extend('s',[c],expected_sha=_hash(p.spec),allow_reference=True)
        assert p.spec['reference_abi']==ABI
        with pytest.raises(ContractError,match='multi-port'):p.run('s','bad',[1.],[1.],lambda v:(False,0.),oracle_id='oracle')
    finally:db.close()

def test_multiport_valid_distinct_proof_and_tamper(tmp_path):
    path=tmp_path/'proof.sqlite';db=Cooperation(path)
    # Four distinct inputs, each sign determined by first token parity
    # through a threshold rather than a label supplied to the learner.
    # For distinct port1 tokens use the actual value -1/+1 at 0/1,
    # and 2/3 with a two-token port instead in a fixed-size 7-value payload.
    aa=AffineSocialCore('a',[[0.]*7]*3,[1.,0.,0.])
    bb=AffineSocialCore('b',[[0.]*7,[0.,0.,0.,2.,0.,0.,0.],[0.]*7],[0.,-1.,0.])
    def make(store):
        return SocialPopulation(store,[aa,bb],width=1,credit_policy='isolated-activation-v2',
            impulse_source_sha256='2'*64,reference_abi=ABI)
    try:
        p=make(db);ids=[]
        for i in range(4):
            ep=f'case-{i}';ids.append(ep);target=(1.,float(2*(i%2)-1),0.)
            r=p.run('s',ep,[1.],pack_ports([[1],[i%2,i],[1]]),
                lambda v,t=target:(v==t,max(-1.,1.-sum(abs(x-y) for x,y in zip(v,t))/2)),
                oracle_id='oracle',all_active=True,learn=False)
            assert r['verified']
        cases,proof=collect_multiport(db,'s',ids,port=1,oracle_id='oracle')
        assert cases==[((i%2,i),i%2) for i in range(4)]
        assert validate_usage(db,proof)==cases
        bad={**proof,'port':2}
        with pytest.raises(ContractError):validate_multiport(db,bad)
    finally:db.close()
    db=Cooperation(path)
    try:
        assert validate_multiport(db,proof)==cases
        raw=db.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session='s' AND episode='case-0'").fetchone()[0]
        r=json.loads(raw);r['marginal']['b']=0.
        db.db.execute("UPDATE social_episodes_v1 SET receipt=?,receipt_sha=? WHERE session='s' AND episode='case-0'",(json.dumps(r),_hash(r)));db.db.commit()
        with pytest.raises(ContractError,match='marginal provenance'):validate_multiport(db,proof)
    finally:db.close()
