"""Explicit target-device operator diagnostic; no automatic installation or fallback."""
import argparse
import json
import platform
from pathlib import Path
import torch
from vibeweights.device_preflight import probe


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--device',required=True)
    p.add_argument('--require-windows',action='store_true')
    p.add_argument('--require-strix-halo',action='store_true')
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    try:
        if a.require_windows and platform.system()!='Windows':raise RuntimeError('Windows required')
        report=probe(a.device)
        if a.require_strix_halo and report.get('strix_halo_verified') is not True:
            report['status']='FAIL';report['error']='Windows HIP gfx1151 identity required'
    except Exception as exc:
        report={'contract':'native-operator-preflight-v1','status':'FAIL',
                'requested_device':a.device,'platform':platform.platform(),'torch':str(torch.__version__),
                'hip':torch.version.hip,'cuda':torch.version.cuda,'error':f'{type(exc).__name__}: {exc}'}
    raw=json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n'
    if a.output:a.output.write_text(raw,encoding='utf-8',newline='\n')
    print(raw,end='')
    return 0 if report['status']=='PASS' else 1


if __name__=='__main__':raise SystemExit(main())
