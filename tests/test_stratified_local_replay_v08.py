import json
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_head_replay import POLICY,STRATIFIED_POLICY

@pytest.mark.parametrize("policy,retains",[(POLICY,False),(STRATIFIED_POLICY,True)])
def test_rare_observation_survives_repeated_neutral_exposure(tmp_path,policy,retains):
    db=Cooperation(tmp_path/"p.db")
    try:
        a=AffineSocialCore("a",[[1.]],[0.])
        pop=SocialPopulation(db,[a],width=2,credit_policy="isolated-activation-v2",
            self_credit_policy="directional-v1",head_policy=policy)
        def run(ep,rare,learn=True,all_active=True):
            target=1. if rare else 0.
            return pop.run("s",ep,[1.,0.] if rare else [0.,1.],[target],
                lambda v:(bool(target and v==(target,)),float(v[0]==target)*target),
                oracle_id="test",all_active=all_active,recall=False,learn=learn)
        run("rare",True)
        for i in range(40):last=run(f"neutral-{i}",False)
        w,rev,_=pop._head("s","a","")
        assert rev==41 and (float(w[0])>.35)==retains
        assert abs(float(w[1]))<1e-6
        if retains:
            q=last["updates"][0]["local_replay"]
            assert q["sign_counts"]=={"-1":0,"0":1,"1":1} and q["observations"]==2
            assert q["scanned"]==40 and [s["revision"] for s in q["sources"]]==[1]
        assert run("held-rare",True,learn=False,all_active=False)["verified"]==retains
        assert run("held-neutral",False,learn=False,all_active=False)["members"]==[]
        if retains:
            old=db.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session='s' AND episode='rare'").fetchone()[0]
            modified=json.loads(old);modified["utility"]=0.
            db.db.execute("UPDATE social_episodes_v1 SET receipt=? WHERE session='s' AND episode='rare'",(json.dumps(modified),));db.db.commit()
            with pytest.raises(ContractError,match="stratified replay evidence integrity"):run("corrupt",False)
            assert pop._head("s","a","")[1]==41
    finally:db.close()
