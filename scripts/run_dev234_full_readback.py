"""Run the exact dev234 full application experiment from local archives.

No network, credential handling, workflow editing or acquisition. Obtain
original artifacts through authorized GitHub downloads. Use an installed
full repository checkout, not the extracted local component environment.
"""
import argparse,hashlib,json,os,shutil,stat,subprocess,sys,zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"evidence/dev234-offline-full-readback-inputs.json"

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def extract(source,dest):
    dest.mkdir()
    with zipfile.ZipFile(source) as z:
        for member in z.infolist():
            p=(dest/member.filename).resolve()
            if not p.is_relative_to(dest.resolve()) or stat.S_ISLNK(member.external_attr>>16):
                raise ValueError("archive unsafe member")
        z.extractall(dest)

def prepare(artifacts,work):
    m=json.loads(MANIFEST.read_text())
    if m["contract"]!="dev234-offline-full-readback-inputs-v1" or len(m["github_artifacts"])!=36 or len(m["local_archives"])!=3:
        raise ValueError("exact offline manifest")
    paths={}
    # Prevalidate every original byte digest before creating the work directory.
    for a in m["github_artifacts"]+m["local_archives"]:
        name=a["name"];path=artifacts/a.get("filename",name+".zip")
        if name in paths or not path.is_file() or digest(path)!=a["sha256"]:
            raise ValueError("missing or wrong original archive: "+name)
        paths[name]=path.resolve()
    work.mkdir(parents=True,exist_ok=False)
    for a in m["github_artifacts"]:extract(paths[a["name"]],work/a["name"])
    for a in m["local_archives"]:shutil.copyfile(paths[a["name"]],work/(a["name"]+".zip"))
    return m

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--artifacts",type=Path,required=True)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--prepare-only",action="store_true")
    a=p.parse_args();work=a.work.resolve();m=prepare(a.artifacts.resolve(),work)
    print("All 39 exact archive digests accepted; extracted inputs:",work,flush=True)
    if a.prepare_only:return
    env={**os.environ,"OMP_NUM_THREADS":"2","MKL_NUM_THREADS":"2"}
    subprocess.run([sys.executable,str(ROOT/"scripts/compare_graph_serial_six_plasticity.py"),*m["compare_arguments"]],
                   cwd=work,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/"scripts/probe_graph_serial_seven_social_experiment.py"),*m["readback_arguments"]],
                   cwd=work,env=env,check=True)
    report=json.loads((work/"measured/report.json").read_text())
    if not (report["contract"]=="serial-seven-social-experiment-v1" and report["measurement_pass"]
            and report["source_unchanged"] and report["cold_released"]
            and report["full_application_readback"] and report["actual_experiment_episodes"]==512
            and report["actual_population_episodes"]==0 and not report["admission_authorized"]
            and report["assimilation_pass"]==all(report["scientific"].values())):
        raise ValueError("incomplete or inconsistent full experiment result")
    # Negative scientific results are completed evidence, not silently retried.
    print(json.dumps(report,indent=2))

if __name__=="__main__":main()
