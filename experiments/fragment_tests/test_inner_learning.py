"""Local plan choice, verified calibration only, and final independent execution."""
import json
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import FragmentStore
from vibeweights.fragment_adapters import FrozenPrefix
from vibeweights.fragment_social_ports import pack_tokens
from vibeweights.social_learning import SocialPopulation
from vibeweights.usage_adapters import collect_usage
from vibeweights.inner_span_task import InnerSpan,InnerSpanCompetence,fit_inner_experiment
from vibeweights.inner_learning import propose_inner_learning,fit_inner_request
from test_inner_span_task import TokenCore
from test_qwen3_a0 import snapshot,build


def test_inner_learning_actual_local_plans_and_no_calibration_admission(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root)
    core=InnerSpan(FrozenPrefix(FragmentStore(root),1),2,4)
    path=tmp_path/'social.sqlite';db=Cooperation(path)
    try:
        p=SocialPopulation(db,[TokenCore(0),TokenCore(1)],width=3,credit_policy='isolated-activation-v2')
        def observe(ep,x,y):
            sign=2*y-1;target=(float(sign),.25*sign)
            def oracle(v):return v==target,max(-1.,1.-sum(abs(a-b) for a,b in zip(v,target))/2)
            return p.run('s',ep,[0.,0.,1.],pack_tokens(x,x),oracle,
                oracle_id='source',all_active=True,learn=False)
        observe('initial',[7],0)
        first=propose_inner_learning(db,core,'s',oracle_id='source')
        assert [x['status'] for x in first]==['INSUFFICIENT_EVIDENCE']*2
        for token,y in ((7,0),(9,1)):
            for n in range(1,19):
                assert observe(f'{token}-{n}',[token]*n,y)['verified']
        # The complete calibration artifact can never be loaded as a competence.
        _,proof=collect_usage(db,'s',['7-1','7-2','9-1','9-2'],port=0,oracle_id='source')
        _,cal=collect_usage(db,'s',['7-3','7-4','9-3','9-4'],port=0,oracle_id='source')
        out=tmp_path/'calibration'
        m=fit_inner_experiment(core,db,proof,None,holdout_oracle='source',output=out,
            rank=4,epochs=1,calibration_proof=cal)
        assert m['report']['calibration_only'] and not m['report']['admitted']
        with pytest.raises(ContractError,match='not admitted'):
            InnerSpanCompetence(core,out,evidence_store=db)
        with pytest.raises(ContractError,match='calibration source'):
            fit_inner_experiment(core,db,proof,[([7]*3,0)],holdout_oracle='source',
                output=tmp_path/'bad',rank=4,epochs=1,calibration_proof=cal)
        requests=propose_inner_learning(db,core,'s',oracle_id='source')
        assert len(requests)==2 and all(r['coverage']['recent']['unique']==36 for r in requests)
        for r in requests:
            assert [v['full_cases'] for v in r['plans']]==[32,36]
            assert len(r['calibration']['sources'])==8
            ids={v['episode'] for v in r['calibration']['sources']}
            assert all(not ids&{v['episode'] for v in p['fit_proof']['sources']} for p in r['plans'])
            assert r['status']=='REQUESTED',r
        # Both plans are compared without any final acceptance data.
        assert requests[0]['selected'] in ('recent','expanded')
    finally:db.close()
    db=Cooperation(path)
    try:
        held=[([7]*19,0),([7]*20,0),([9]*19,1),([9]*20,1)]
        with pytest.raises(ContractError,match='abstained'):
            fit_inner_request(db,core,first[0]['id'],held,holdout_oracle='fresh',output=tmp_path/'insufficient')
        out=tmp_path/'final'
        m=fit_inner_request(db,core,requests[0]['id'],held,holdout_oracle='fresh',output=out)
        selected=next(v for v in requests[0]['plans'] if v['name']==requests[0]['selected'])
        assert m['usage_evidence']==selected['full_proof']
        assert 'calibration_only' not in m['report']
        if m['report']['admitted']:
            e=InnerSpanCompetence(core,out,evidence_store=db)
            assert [e.predict(x) for x,_ in held]==[y for _,y in held]
        with db.db:db.db.execute('UPDATE inner_learning_requests_v1 SET sha=? WHERE id=?',('bad',requests[0]['id']))
        with pytest.raises(ContractError,match='request integrity'):
            fit_inner_request(db,core,requests[0]['id'],held,holdout_oracle='fresh',output=tmp_path/'bad-request')
    finally:db.close()
