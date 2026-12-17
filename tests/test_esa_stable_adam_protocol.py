import pytest
from vibeweights.esa_stable_adam_protocol import *
from vibeweights.esa_fresh_scope_protocol import training_rows
def test_grant_separate_and_selection():
    for task in TASKS:
        p=protocol(task);m=validate(p,task)
        with pytest.raises(ValueError):training_rows(p["prepared_manifest"],task)
        assert not p["grant"]["pool"]
        rows=m["development"]
        def scores(flag):return [dict(id=r["id"],assessment={"verified":flag}) for r in rows]
        assert choose(rows,{"original":scores(True),"reduced":scores(False)})=="original"
        assert choose(rows,{"original":scores(True),"reduced":scores(True)})=="reduced"
        with pytest.raises(ValueError):choose(rows,{"reduced":scores(True)})
        p["grant"]["pool"]=True
        with pytest.raises(ValueError):validate(p,task)
