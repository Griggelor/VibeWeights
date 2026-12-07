"""Offline full application binding of exact dev235/dev236 evidence.

All 41 original archive digests are validated; no acquisition or network
operation. Requires a full installed repository checkout.
"""
import argparse,json,os,subprocess,sys
from pathlib import Path
from run_dev234_full_readback import ROOT,prepare,digest

EXTRA={
"dev235-evidence-zip":("VibeWeights_dev235_SEVEN_OWNER_EVIDENCE.zip","0fbb38d42e9aa77312065c43363187d0879e4ddc184cca7b67585e2ee7c7eb88"),
"dev236-staging-zip":("VibeWeights_dev236_ADMISSION_STAGING_EVIDENCE.zip","dba5a0c0acec0e17f3e384438e727fdd4a92033d19e3485acf5b442061430e37")}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--artifacts",type=Path,required=True)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--prepare-only",action="store_true")
    a=p.parse_args();root=a.artifacts.resolve();work=a.work.resolve();extra=[]
    for name,(filename,pin) in EXTRA.items():
        path=root/filename
        if not path.is_file() or digest(path)!=pin:raise ValueError("missing or wrong original evidence: "+filename)
        extra+=["--"+name,str(path)]
    m=prepare(root,work)
    print("All 41 original ZIP digests accepted.",flush=True)
    if a.prepare_only:return
    env={**os.environ,"OMP_NUM_THREADS":"2","MKL_NUM_THREADS":"2"}
    subprocess.run([sys.executable,str(ROOT/"scripts/compare_graph_serial_six_plasticity.py"),*m["compare_arguments"]],
                   cwd=work,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/"scripts/probe_graph_serial_seven_full_binding.py"),*m["readback_arguments"],*extra],
                   cwd=work,env=env,check=True)
    report=json.loads((work/"measured/report.json").read_text())
    if not (report["contract"]=="dev236-full-application-material-binding-v1" and report["measurement_pass"]
            and report["source_unchanged"] and report["cold_released"]
            and report["full_application_readback"] and report["actual_experiment_episodes"]==512
            and report["actual_population_episodes"]==0 and not report["admission_authorized"]
            and report["binding_pass"]==all(report["gates"].values())):
        raise ValueError("incomplete or inconsistent full binding result")
    # Retain exact negative parity results. Never infer admission authority.
    print(json.dumps(report,indent=2))

if __name__=="__main__":main()
