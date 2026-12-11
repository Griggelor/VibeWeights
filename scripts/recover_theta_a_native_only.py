"""dev396: independent native-only continuation of dev393's qualified A decoder pair."""
import argparse
from pathlib import Path
import probe_theta_avx2_all_arm_portability as original
from probe_native_bootstrap_comparison import read,require,sha_file

ARM='a'
AGGREGATE='7388214ef20895f9fc19b9a53b63648020212538f4423bd5801031fee64c51f1'
REPORT='a80e5802053aff2d3a904223f3ce65c3c357852ea86c42b68bab392480d679a2'
STATE='a83f806082c6c6a9e3c32208faeb39154106c38755c62b49c150a6736f2df373'

def validate(restored,aggregate_dir):
    p=aggregate_dir/'report.json'
    require(set(x.name for x in aggregate_dir.iterdir())=={'report.json'}
        and sha_file(p)==AGGREGATE,'exact independently audited A aggregate')
    a=read(p)
    require(a['contract']==original.CONTRACT and a['arm']==ARM and a['status']=='COMPLETED'
        and a['profile']==original.profile.PROFILE and a['exact'] and a['distinct_cpu_models']
        and a['cross_cpu_profile_pass'] and a['relative_l2']==0.
        and a['report_sha256']=={'one':REPORT,'two':REPORT}
        and a['states']=={'one':STATE,'two':STATE}
        and not any(a['historical_exact'].values()) and not a['historical_gate_waived']
        and not a['admission'] and a['training_steps']==0,'individual A decoder qualification')
    r,b,s=original.load_result(restored,ARM)
    require(sha_file(restored/'report.json')==REPORT and r['restored_state_sha256']==STATE
        and b==a['backends']['one'] and b['replica']=='one',
        'exact qualified first A replica')
    return a

def main():
    p=argparse.ArgumentParser()
    for k in ('restored','aggregate','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    validate(a.restored,a.aggregate)
    original.native_only(a.restored,a.aggregate,a.output,ARM)

if __name__=='__main__':main()
