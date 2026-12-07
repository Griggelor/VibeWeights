"""Verify the complete source ZIP for the fixed dev237 Git commit before extraction."""
import argparse,hashlib,json,stat,zipfile
from pathlib import Path,PurePosixPath

COMMIT="0892968c332a27cc5a920bc474d54113eaf7d94c"
FILES=1407
INVENTORY="22a08c1ff9129492e317cf9a3a665535a24abb35a333d64199c8430dce3e7914"
MAX_BYTES=128*1024*1024

def inspect(z):
    files={};roots=set();size=0;names=set()
    for i in z.infolist():
        n=i.filename;parts=n.rstrip('/').split('/')
        if not n or '\\' in n or any(not p or p in ('.','..') or ':' in p for p in parts) or any(ord(c)<32 or ord(c)>126 for c in n):
            raise ValueError('unsafe source path')
        if n in names or stat.S_ISLNK(i.external_attr>>16):raise ValueError('duplicate or symbolic source entry')
        names.add(n);roots.add(parts[0])
        if i.is_dir():continue
        if len(parts)<2 or '.git' in parts:raise ValueError('expected one archive root, without .git')
        p='/'.join(parts[1:]);size+=i.file_size
        if p in files or size>MAX_BYTES or len(files)>=FILES:raise ValueError('source archive bounds')
        data=z.read(i)
        if len(data)!=i.file_size:raise ValueError('source size mismatch')
        sha=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        files[p]=(i,sha)
    if len(roots)!=1:raise ValueError('expected exactly one archive root')
    rows=[[p,files[p][1]] for p in sorted(files)]
    pin=hashlib.sha256(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode()).hexdigest()
    return files,pin,size

def verify(source,output=None):
    with zipfile.ZipFile(source) as z:
        files,pin,size=inspect(z)
        if len(files)!=FILES or pin!=INVENTORY:raise ValueError('source does not exactly match pinned Git blob inventory')
        if output is not None:
            output=output.resolve();output.mkdir(parents=True,exist_ok=False)
            for p,(i,h) in sorted(files.items()):
                target=output.joinpath(*PurePosixPath(p).parts)
                if not target.resolve().is_relative_to(output):raise ValueError('unsafe extraction target')
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(z.read(i))
    return {'commit':COMMIT,'tracked_files':len(files),'source_inventory_sha256':pin,'uncompressed_bytes':size,'source_verified':True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--output',type=Path)
    a=p.parse_args();print(json.dumps(verify(a.source,a.output),indent=2))

if __name__=='__main__':main()
