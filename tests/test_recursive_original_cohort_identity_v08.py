"""Original cohort identity checks after moving data out of model imports."""
import sys
import hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.dialogue_learning import pin
from cohort_granite_adaptive import TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD
from cohort_native_latent_depth import cohort as private555
from cohort_native_latent_group_depth import cohort as group567
from cohort_native_counterbalanced_depth import cohort as private571
from cohort_native_counterbalanced_group import cohort as group572

def test_exact_original_native_cohort_identity():
    original=hashlib.sha256(json.dumps([TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD],
        ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    assert original=='3bb6d62da3494a14f44a92915731c9759e18396581b44dde827864cd8ec1f39b'
    assert pin(private555())=='1b3a49db87680c8771967ae17b9636d483d294f63f9d7fdf993e779ab1974e17'
    assert pin(group567())=='50d27b0aa9fb1ca544d963e0e7df1684b5b7232e9cce1aea50171ebebc018f2b'
    assert pin(private571())==pin(group572())=='b1afbffcbb9b6539470d7b324c18fb8d57a7c1541d9a57090d2300c088ef0ab6'
