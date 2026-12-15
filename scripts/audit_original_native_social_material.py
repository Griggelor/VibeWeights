"""Strict material replay of the actual original dev623 independent histories."""
import argparse,json,sqlite3,tempfile,zipfile
from pathlib import Path
from vibeweights.dialogue_learning import require
from vibeweights.social_all_active_replay import audit
from audit_structured_conflict import audit as original_review,ARCHIVE,sha
from cohort_structured_conflict import WORLDS

def review(path):
    original=original_review(path)
    require(original['native_calls']==96,'complete original actual native work')
    results={}
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        report=json.loads(z.read('report.json'))
        for world in WORLDS:
            raw=z.read(world+'.sqlite');p=Path(td)/(world+'.sqlite');p.write_bytes(raw)
            with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as db:
                r=audit(db,'native-structured-conflict-623-'+world)
                require(not r['joint'] and r['episodes']==8 and r['native_calls']==48
                    and r['final_heads']['reception']==report['worlds'][world]['heads_before_held']
                    and r['updates']['publication']==0 and 'publication' not in r['final_heads'],
                    'exact independent original material and no publication head')
            require(p.read_bytes()==raw,'original journal unchanged')
            results[world]=dict(journal_sha256=sha(raw),replay=r)
    return dict(contract='dev635-original-native-social-material-replay-v1',archive=ARCHIVE,
        worlds=results,native_calls=sum(x['replay']['native_calls'] for x in results.values()),
        updates={k:sum(x['replay']['updates'][k] for x in results.values())
            for k in ('activation','invitation','publication','reception')},
        independent_publication_absence_verified=True,original_gate_changed=False,
        native_regeneration=False,learned_membership_tested=False,admission=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=review(a.archive)
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({**result,'worlds':{k:dict(journal_sha256=v['journal_sha256'],updates=v['replay']['updates'],
        head_policy=v['replay']['head_policy'],episodes=v['replay']['episodes']) for k,v in result['worlds'].items()}},sort_keys=True))
