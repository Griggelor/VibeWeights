"""Usage-derived inner-span adapter, independent split and frozen controls."""
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.fragment_adapters import FrozenPrefix
from vibeweights.qwen3_fragments import FragmentStore,_hash
from vibeweights.social_learning import SocialPopulation
from vibeweights.fragment_social_ports import pack_tokens,unpack_tokens
from vibeweights.usage_adapters import collect_usage
from vibeweights.inner_span_task import InnerSpan,fit_inner_experiment,InnerSpanCompetence
from test_qwen3_a0 import snapshot,build


class TokenCore:
    def __init__(self,port):
        self.port=port;self.id=f'peer-{port}';self.output_width=2
        self.artifact_sha256=_hash({'synthetic-inner-source':port})
    def contribute(self,payload):
        sign=1. if unpack_tokens(payload)[self.port][0]==9 else -1.
        return (sign,0.) if self.port==0 else (0.,.25*sign)


def test_usage_inner_adapter_and_fixed_input_control(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root)
    source=FrozenPrefix(FragmentStore(root),1)
    core=InnerSpan(source,2,4)
    db=Cooperation()
    try:
        p=SocialPopulation(db,[TokenCore(0),TokenCore(1)],width=3,credit_policy='isolated-activation-v2')
        ids=[]
        for i,(tokens,label) in enumerate([([7],0),([7,7],0),([9],1),([9,9],1)]):
            ep=f'usage-{i}';ids.append(ep);sign=2*label-1;target=(float(sign),.25*sign)
            def oracle(v):return v==target,max(-1.,1.-sum(abs(a-b) for a,b in zip(v,target))/2)
            assert p.run('s',ep,[0.,0.,1.],pack_tokens(tokens,tokens),oracle,
                oracle_id='source',all_active=True,learn=False)['verified']
        train,proof=collect_usage(db,'s',ids,port=0,oracle_id='source')
        held=[([7]*3,0),([7]*4,0),([9]*3,1),([9]*4,1)]
        with pytest.raises(ContractError,match='independent holdout'):
            fit_inner_experiment(core,db,proof,train,holdout_oracle='fresh',output=tmp_path/'bad',rank=4,epochs=1)
        before=[v.detach().clone() for layer in core.span.layers for v in layer.parameters()]
        fixed=fit_inner_experiment(core,db,proof,held,holdout_oracle='fresh',
            output=tmp_path/'fixed',rank=4,epochs=1,adapt_input=False)
        assert not fixed['report']['admitted'] and fixed['report']['input_update_norm']==0
        out=tmp_path/'learned'
        m=fit_inner_experiment(core,db,proof,held,holdout_oracle='fresh',output=out,rank=4,epochs=1)
        assert m['usage_evidence']==proof and m['report']['steps']==4
        assert m['report']['original_receiver_frozen']
        assert m['parameters']==32*10+1
        assert m['trainable_parameters']==m['parameters'] and fixed['trainable_parameters']==33
        assert m['report']['input_update_norm']>0
        assert all(torch.equal(a,b) and b.grad is None for a,b in zip(before,[v for layer in core.span.layers for v in layer.parameters()]))
        if m['report']['admitted']:
            e=InnerSpanCompetence(core,out,evidence_store=db)
            assert [e.predict(x) for x,_ in held]==[y for _,y in held]
            with db.db:db.db.execute("UPDATE social_episodes_v1 SET receipt_sha='bad' WHERE episode='usage-0'")
            with pytest.raises(ContractError,match='receipt integrity'):e.predict(held[0][0])
        else:
            with pytest.raises(ContractError,match='not admitted'):InnerSpanCompetence(core,out,evidence_store=db)
    finally:db.close()
