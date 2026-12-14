"""Optional material inheritance of a local reception head.

Atomic with existing additive SocialPopulation.extend; no transferred
observations, fabricated episode, changed parent or production admission.
The source is a social-head material donor, not inferred core genealogy.
"""
import json,math
import torch
from .dialogue_learning import require,pin
from .social_revisions import history

CONTRACT='native-reception-seed-v1'
MAX_DELTA_NORM=.25  # bounded experimental operator, not a global birth rule

def install(db):
    db.execute("""CREATE TABLE IF NOT EXISTS social_reception_seeds_v1(
        session TEXT NOT NULL, owner TEXT NOT NULL, record TEXT NOT NULL,
        sha TEXT NOT NULL, PRIMARY KEY(session,owner))""")
    db.execute("""CREATE TABLE IF NOT EXISTS social_reception_seed_anchors_v1(
        session TEXT NOT NULL, owner TEXT NOT NULL, birth_sha TEXT NOT NULL,
        seed_sha TEXT NOT NULL, PRIMARY KEY(session,owner))""")

def tensor(values,width):
    require(type(values) is list and len(values)==width and
            all(type(v) in (float,int) and math.isfinite(v) for v in values),'bounded reception seed vector')
    v=torch.tensor(values,dtype=torch.float32)
    require(bool(torch.isfinite(v).all()),'finite reception seed vector')
    return v

def derive(source,delta,width):
    d=tensor(delta,width)
    require(float(d.norm())<=MAX_DELTA_NORM,'experimental reception seed delta budget')
    w=source+d
    require(bool(torch.isfinite(w).all()),'finite derived reception seed')
    return w

def read_seed(db,session,owner,width):
    install(db)
    row=db.execute('SELECT record,sha FROM social_reception_seeds_v1 WHERE session=? AND owner=?',(session,owner)).fetchone()
    anchor=db.execute('SELECT birth_sha,seed_sha FROM social_reception_seed_anchors_v1 WHERE session=? AND owner=?',(session,owner)).fetchone()
    require((row is None)==(anchor is None),'reception seed anchor missing')
    if row is None:return torch.zeros(width,dtype=torch.float32),''
    try:v=json.loads(row[0])
    except (ValueError,TypeError):require(False,'reception seed integrity')
    require(type(v) is dict and set(v)=={'contract','session','child','parent','previous_population','birth_population',
        'parent_artifact','child_artifact','parent_revision','parent_head_sha','delta','weights'} and
        pin(v)==row[1] and anchor==(v['birth_population'],row[1]) and v['contract']==CONTRACT and
        v['session']==session and v['child']==owner and v['parent']!=owner and
        type(v['parent_revision']) is int and v['parent_revision']>0,'reception seed integrity')
    chain=history(db,session)
    index=next((i for i,(_,sha) in enumerate(chain) if sha==v['birth_population']),-1)
    require(index>0 and chain[index-1][1]==v['previous_population'],'exact reception birth population')
    before,after=chain[index-1][0],chain[index][0]
    require(owner not in before['cores'] and after['cores'].get(owner)==v['child_artifact'] and
        before['cores'].get(v['parent'])==after['cores'].get(v['parent'])==v['parent_artifact'] and
        v['parent'] in before['cores'] and width==2*(before['width']+66),'exact reception birth identities')
    # Parent must already exist before the child birth. Recursive source
    # reconstruction therefore moves strictly backward through population
    # revisions; later parent learning does not change this frozen prefix.
    from .social_native_reception import head
    source,rev,digest=head(db,session,v['parent'],width,upto=v['parent_revision'])
    require(rev==v['parent_revision'] and digest==v['parent_head_sha'],'exact reception parent material')
    w=derive(source,v['delta'],width)
    require(w.tolist()==v['weights'],'exact reconstructed reception seed')
    return w,row[1]

def create_seeds(db,session,previous,birth,before,after,requests):
    require(db.in_transaction,'atomic reception birth transaction')
    install(db)
    from .social_native_reception import head,install as install_heads
    install_heads(db)
    width=2*(before['width']+66)
    for child,request in sorted(requests.items()):
        require(type(request) is dict and set(request)=={'parent','expected_parent_head_sha','delta'} and
                type(request['parent']) is str and request['parent'] in before['cores'] and
                child in after['cores'] and child not in before['cores'],'explicit reception birth source')
        parent=request['parent']
        require(not db.execute('SELECT 1 FROM social_reception_seeds_v1 WHERE session=? AND owner=?',(session,child)).fetchone()
                and not db.execute('SELECT 1 FROM social_reception_seed_anchors_v1 WHERE session=? AND owner=?',(session,child)).fetchone()
                and not db.execute('SELECT 1 FROM social_reception_heads_v1 WHERE session=? AND owner=?',(session,child)).fetchone(),
                'new reception identity has no history')
        source,rev,digest=head(db,session,parent,width)
        require(rev>0 and digest==request['expected_parent_head_sha'],'stale or unlearned reception birth source')
        delta=tensor(request['delta'],width).tolist()
        w=derive(source,delta,width)
        record=dict(contract=CONTRACT,session=session,child=child,parent=parent,previous_population=previous,
            birth_population=birth,parent_artifact=before['cores'][parent],child_artifact=after['cores'][child],
            parent_revision=rev,parent_head_sha=digest,delta=delta,weights=w.tolist())
        digest=pin(record)
        db.execute('INSERT INTO social_reception_seeds_v1 VALUES(?,?,?,?)',(session,child,json.dumps(record,separators=(',',':'),sort_keys=True),digest))
        db.execute('INSERT INTO social_reception_seed_anchors_v1 VALUES(?,?,?,?)',(session,child,birth,digest))
        restored,restored_sha=read_seed(db,session,child,width)
        require(restored_sha==digest and torch.equal(restored,w),'exact independent reception birth')
