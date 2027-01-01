"""Record frozen Qwen3 outputs and pre-answer activation projections."""
import base64
import json
from pathlib import Path
import sys
from lessons import lessons

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'symbiont'))
import observe


def capture(name):
    if name=='large':
        from huggingface_hub import model_info
        repo = 'Qwen/Qwen3-1.7B'
        pin = Path(__file__).with_name('large.json')
        if pin.exists():
            record = json.loads(pin.read_bytes())
            revision,digest = record['revision'],record['sha256']
        else:
            info = model_info(repo,files_metadata=True)
            revision = info.sha
            digest = {f.rfilename:f.lfs.sha256 for f in info.siblings
                      if f.rfilename.startswith('model-') and f.rfilename.endswith('.safetensors')}
        observe.SOURCES[name] = repo,revision,digest
        print(repo,revision,digest,flush=True)
    data = observe.observe(name,None,lambda t,p:list(lessons()))
    for r in data['rows']:
        # Lossless storage of the two frozen 96-coordinate int8 projections.
        r['features'] = base64.b64encode(bytes(i+127 for i in r['features'])).decode('ascii')
    Path(name+'.json').write_text(json.dumps(data,ensure_ascii=True,allow_nan=False,
                         sort_keys=True,separators=(',',':'))+'\n','utf8')


if __name__=='__main__':
    capture(sys.argv[1])
