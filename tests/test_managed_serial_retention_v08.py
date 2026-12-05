import json
from types import SimpleNamespace
import pytest

from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.managed_serial_retention import _signature,_suite
from vibeweights.reachability_protocol import encode


def test_serial_retention_disjoint_structures_and_duplicate_inputs():
    db=Cooperation()
    db.db.execute("CREATE TABLE social_episodes_v1(session,receipt)")
    prior=[21,*encode(5,[(0,1),(1,2)],0,2)]
    renamed=[22,*encode(5,[(4,3),(3,2)],4,2)]
    assert prior!=renamed and _signature(prior)==_signature(renamed)
    calls=[]
    def case(i,p=None):
        def oracle(x):
            calls.append(x)
            return False,0.
        return {"family":"a" if i<4 else "b","payload":[98,i] if p is None else p,"oracle":oracle}
    rows=[case(i) for i in range(8)]
    app=SimpleNamespace(cooperation=db,session="s",_qualified_structures=set())
    try:
        db.db.execute("INSERT INTO social_episodes_v1 VALUES(?,?)",("s",json.dumps({"payload":prior})))
        assert len(_suite(app,rows))==8
        with pytest.raises(ContractError,match="overlap"):
            _suite(app,[case(0,renamed),*rows[1:]])
        with pytest.raises(ContractError,match="overlap"):
            _suite(app,[rows[1],*rows[1:]])
        db.db.execute("DELETE FROM social_episodes_v1")
        app._qualified_structures={_signature(prior)}
        with pytest.raises(ContractError,match="overlap"):
            _suite(app,[case(0,renamed),*rows[1:]])
        assert not calls
    finally:db.close()
