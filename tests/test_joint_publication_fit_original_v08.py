import sys,zipfile
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_joint_publication_fit_original import review_world,pair_summary
from audit_native_joint_conflict_control import sha
from probe_native_joint_publication_fit_control import run_study,cold
from probe_native_private_observation_reception import PARENT
from cohort_joint_publication_fit_control import WORLDS
from test_joint_publication_fit_control_v08 import fixture_cores

def test_independent_original_audit_fixture(tmp_path):
    worlds={}
    for pattern in WORLDS:
        p=tmp_path/pattern
        run_study(pattern,p,{"state_sha256":PARENT,"fixture":True},fixture_cores)
        cold(pattern,p,fixture_cores)
        z=tmp_path/(pattern+".zip")
        with zipfile.ZipFile(z,"w") as out:
            for f in p.iterdir():
                if f.name in ("report.json","cold.json","sgd.sqlite","stratified.sqlite"):out.write(f,f.name)
        digest=sha(z.read_bytes());worlds[pattern]=review_world(z,digest,pattern)
        with pytest.raises(Exception):review_world(z,"0"*64,pattern)
    q=pair_summary(worlds)
    assert q["native_calls"]>0
    assert set(q["all"])=={"sgd","stratified","paired"}
