"""Preserve original ABA CI archive bytes, including negative/preliminary evidence.

No extraction, execution, model loading or recompression. A verified archive
is not a scientific pass. Historical pins come from prior snapshot indexes.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import zipfile

LIMIT=512*1024**2
PINNED_MEMBER_LIMIT=1024**3
CHUNK=1024**2
MAX_MEMBERS=2048


def require(ok,message):
    if not ok:
        raise ValueError(message)


def sha(path):
    h=hashlib.sha256();n=0
    with path.open('rb') as f:
        while block:=f.read(CHUNK):
            n+=len(block)
            require(n<=LIMIT,'archive size bound')
            h.update(block)
    return n,h.hexdigest()


def safe(name):
    require(type(name) is str and '\\' not in name and ':' not in name
            and all(part not in ('','.','..') for part in name.split('/')),'unsafe member')


def verify(path,pin):
    n,digest=sha(path)
    require(n>0 and digest==pin['sha256'] and ('bytes' not in pin or n==pin['bytes']),
            'outer digest or size mismatch: '+path.name)
    with zipfile.ZipFile(path) as z:
        info=z.infolist()
        declared=pin.get('member_bytes')
        member_limit=LIMIT
        if declared is not None:
            require(type(declared) is dict and type(pin.get('member_sha256')) is dict
                    and set(declared)==set(pin['member_sha256'])
                    and type(pin.get('bytes')) is int and pin['bytes']==n
                    and all(type(v) is int and 0<=v<=PINNED_MEMBER_LIMIT for v in declared.values())
                    and sum(declared.values())<=PINNED_MEMBER_LIMIT,
                    'exact bounded large member pins')
            member_limit=sum(declared.values())
        require(0<len(info)<=MAX_MEMBERS and sum(m.file_size for m in info)<=member_limit,
                'member bounds')
        names=set();files={}
        for m in info:
            name=m.filename.rstrip('/') if m.is_dir() else m.filename
            safe(name)
            require(name not in names and not stat.S_ISLNK(m.external_attr>>16),'duplicate or symlink')
            names.add(name)
            if not m.is_dir():
                if declared is not None:
                    require(name in declared and m.file_size==declared[name],'pinned member length')
                h=hashlib.sha256();read=0
                with z.open(m) as f:
                    while block:=f.read(CHUNK):
                        read+=len(block)
                        require(read<=m.file_size,'streamed member length bound')
                        h.update(block)
                require(read==m.file_size,'streamed member length mismatch')
                files[name]={'bytes':m.file_size,'sha256':h.hexdigest()}
        if declared is not None:
            require(set(declared)==set(files),'pinned member length set')
        if 'member_sha256' in pin:
            require(type(pin['member_sha256']) is dict and set(pin['member_sha256'])==set(files),
                    'pinned member set')
            require(all(files[name]['sha256']==digest for name,digest in pin['member_sha256'].items()),
                    'pinned member digest')
        if pin.get('transport_cold'):
            require(not pin.get('final_cold') and 'report.json' in files and 'cold.json' in files,
                    'transport cold evidence')
            require(files['report.json']['bytes']<=32*1024**2 and files['cold.json']['bytes']<=32*1024**2,
                    'transport report size bound')
            report=json.loads(z.read('report.json'));cold=json.loads(z.read('cold.json'))
            require(report['status']=='COMPLETED' and report['training_steps']==0
                    and report['admission'] is False and report['source_and_material_unchanged'] is True
                    and cold['cold_exact'] is True and cold['training_steps']==0
                    and cold['result']==report['result'],'transport exact cold contract')
            require(set(report['material'])=={'zero','perturbed'}
                    and all(name+'.safetensors' in files and
                            files[name+'.safetensors']['sha256']==material['file_sha256']
                            for name,material in report['material'].items()),'transport material binding')
        if pin.get('final_cold'):
            require('report.json' in files and 'cold.json' in files,'missing final evidence')
            require(files['report.json']['bytes']<=32*1024**2 and files['cold.json']['bytes']<=32*1024**2,
                    'report size bound')
            report=json.loads(z.read('report.json'));cold=json.loads(z.read('cold.json'))
            require(report['status']=='COMPLETED' and cold['cold_exact'] is True
                    and cold['training_steps']==0,'final technical contract')
            # Scientific gate values are deliberately not requirements.
            require('preheld.json' in files and report['preheld_sha256']==files['preheld.json']['sha256'],
                    'preheld hash')
    return {'id':pin['id'],'name':path.name,'bytes':n,'sha256':digest,'members':files}


def verify_group(pins,group,directory):
    require(pins['contract']=='aba-raw-evidence-archive-v1' and pins['draft'] is True,'pin contract')
    require(re.fullmatch('[0-9a-f]{40}',pins['target']) is not None,'target')
    g=pins['groups'][group];assets=g['artifacts']
    require(0<len(assets)<=64 and len({p['id'] for p in assets})==len(assets),'pin set')
    require(re.fullmatch('[a-z0-9-]+',g['tag']) is not None,'tag')
    for p in assets:
        require(type(p['id']) is int and p['id']>0 and re.fullmatch('[0-9a-f]{64}',p['sha256']) is not None
                and re.fullmatch(r'(?:dev[0-9]+-)?artifact-[0-9]+\.zip',p['name']) is not None
                and p['name'].endswith('artifact-'+str(p['id'])+'.zip'),'asset pin')
    names={p['name'] for p in assets}
    require(len(names)==len(assets) and {p.name for p in directory.iterdir()}-{'archive-manifest.json'}==names,
            'archive member set')
    result={'contract':pins['contract'],'group':group,'tag':g['tag'],'target':pins['target'],
            'assets':[verify(directory/p['name'],p) for p in assets]}
    manifest=json.dumps(result,indent=2,sort_keys=True)+'\n'
    dest=directory/'archive-manifest.json'
    if dest.exists():
        require(dest.read_text(encoding='utf-8')==manifest,'manifest mismatch')
    else:
        dest.write_text(manifest,encoding='utf-8',newline='\n')
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pins',type=Path,required=True)
    p.add_argument('--group',choices=('historical','recent'),required=True)
    p.add_argument('--directory',type=Path,required=True)
    a=p.parse_args()
    result=verify_group(json.loads(a.pins.read_text(encoding='utf-8')),a.group,a.directory)
    print(json.dumps({'group':a.group,'assets':len(result['assets']),
                      'bytes':sum(x['bytes'] for x in result['assets'])},sort_keys=True))


if __name__=='__main__':
    main()
