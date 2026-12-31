"""Re-run a selected study from its original entry point. Never replace the archive."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[3]
TASKS={'jc':'judge11jc','jd':'share11jd','je':'online11je','je_summary':'summarize11je',
       'jf_displacement':'displacement11jf','jf_reliability':'reliability11jf',
       'jg':'experts11jg','jh':'stack11jh'}
IMAGES=('jc','jd','jg','jh')


def run(name,archive):
    key=name if archive is None else name+'_mnist'
    command=[sys.executable,'-B','-W','error',str(REPO/'scripts'/(TASKS[name]+'.py'))]
    if archive is not None:
        command.append(str(archive.resolve()))
    env=dict(os.environ,PYTHONPATH=os.pathsep.join(('src','scripts','tests')),
             OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONUTF8='1')
    start=monotonic()
    raw=subprocess.check_output(command,env=env,cwd=REPO,timeout=1800)
    if raw!=(HERE/(key+'.json')).read_bytes():
        raise ValueError(f'{key} output differs, sha256 {sha256(raw).hexdigest()}')
    print(key,len(raw),round(monotonic()-start,3),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mnist',type=Path)
    parser.add_argument('tasks',nargs='*')
    args=parser.parse_args()
    valid=IMAGES if args.mnist is not None else TASKS
    if len(set(args.tasks))!=len(args.tasks) or any(t not in valid for t in args.tasks):
        parser.error('specify unique entries from '+', '.join(valid))
    for name in args.tasks or valid:
        run(name,args.mnist)
