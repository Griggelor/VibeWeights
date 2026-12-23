"""Portable offline reader for a frozen PT11BA child and a PT11BB extension."""
import sys,json,hashlib
from pathlib import Path
if '--worker' in sys.argv:
    sys.path.insert(0,str(Path(__file__).parent))
    from child11ba import Child,features
    from compiler11bb import point,trip,measurement,verify_child,decision,note
else:
    from vibeweights.child11ba import Child
    from vibeweights.compiler11bb import point,trip,measurement,verify_child,decision,note


def worker(folder,requests):
    raw=(folder/'protected.json').read_bytes()
    child=Child(json.loads(raw))
    lesson=verify_child(json.loads((folder/'extension.json').read_bytes()),child,raw)
    labels=[child.choose(t) for t in requests['texts']]
    actions=[decision(child,t,lesson['threshold']) for t in requests['challenge']]
    nums={k:[point(lesson,int(k),a,b,child) for a,b in requests['points']] for k in lesson['conventions']}
    sensor=[[trip(v,t) for t in requests['future']] for v in lesson['motion']]
    notes=[[measurement(w,x) for x in requests['states']] for w in lesson['notes']]
    return dict(labels=labels,nums=nums,sensor=sensor,notes=notes,actions=actions)


if __name__=='__main__':
    if '--worker' in sys.argv:
        folder=Path.cwd()
        allow={str(folder/name) for name in ('protected.json','extension.json')}
        def audit(event,args):
            if event.startswith(('socket.','subprocess.','os.system','ctypes.','import')):
                raise RuntimeError(event)
            if event=='open' and args[0] not in allow:
                raise RuntimeError('unexpected input')
        sys.addaudithook(audit)
        json.dump(worker(folder,json.load(sys.stdin)),sys.stdout,allow_nan=False)
    else:
        folder=Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
        raw=(folder/'assimilation11ba/protected.json').read_bytes()
        child=Child(json.loads(raw))
        lesson=verify_child(json.loads((folder/'compiler11bb/extension.json').read_bytes()),child,raw)
        if sys.argv[1]=='note':
            print(measurement(note(sys.argv[2],lesson['reader']),list(map(float,sys.argv[3:]))))
        elif sys.argv[1]=='film':
            i=int(sys.argv[2])
            if not 1<=i<=len(lesson['motion']):
                raise ValueError('scene')
            print(trip(lesson['motion'][i-1],float(sys.argv[3])))
        else:
            action,i,m=decision(child,sys.argv[1],lesson['threshold'])
            print(action,child.names[i] if i>=0 else '?')
            if action=='answer' and len(sys.argv)==4:
                print(point(lesson,i,float(sys.argv[2]),float(sys.argv[3]),child))
