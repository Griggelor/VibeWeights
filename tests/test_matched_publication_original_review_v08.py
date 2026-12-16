import sys,json,zipfile
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.abi import ContractError
from audit_matched_publication_intervention import review_world,summarize_pair,sha
from cohort_matched_publication_intervention import WORLDS
from test_matched_publication_intervention_v08 import fixture_cores
from probe_native_matched_publication_intervention import run_study,cold_study
from probe_native_private_observation_reception import PARENT

def test_full_original_fixture_review(tmp_path):
    worlds={}
    for pattern in WORLDS:
        out=tmp_path/pattern
        run_study(pattern,out,{'state_sha256':PARENT,'fixture':True},fixture_cores)
        cold_study(pattern,out,fixture_cores)
        p=tmp_path/(pattern+'.zip')
        with zipfile.ZipFile(p,'w') as z:
            for f in out.iterdir():z.write(f,f.name)
        digest=sha(p.read_bytes())
        worlds[pattern]=review_world(p,digest,pattern)
        with pytest.raises(ContractError,match='exact original ZIP digest'):
            review_world(p,'0'*64,pattern)
    totals=summarize_pair(worlds)
    assert totals['all']['episodes']==8
    assert totals['all']['receiver_unexposed_control']==0
    with pytest.raises(ContractError,match='both completed original worlds'):
        summarize_pair({WORLDS[0]:worlds[WORLDS[0]]})
