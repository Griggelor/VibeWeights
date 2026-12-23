"""Exercise the real private heads beside four rebuilt, sealed text readers."""
from pathlib import Path
import tempfile
import json
import sys
import numpy as np
from vibeweights.school11ag import School
from vibeweights.autonomy11an import require
from transfer11ar import DEST, questions, evaluate
from exam11ar import answer
from continue11aq import SEEDS


class Head:
    def __init__(self, state):
        self.state = state

    def scores(self, cues):
        return answer(self.state, cues)


def protected(seed,folder):
    from course11ah import prepare_one
    from retention11ag import (reference,sealed,initial,restore,TURNS,panel,text_probe,text,
                               digest as proof_digest,encode as proof_encode,read,COUNT,audit)
    prepare_one((seed,folder))
    ref = reference(seed)
    with sealed(seed,folder,ref['lineage']) as (live,_,_,_,proof):
        t,_,origin = initial(seed,live)
        book = restore(folder/str(seed),TURNS[-1],ref['seals'][-1])
        x,old,labels,*_ = panel(t)
        reader = text_probe(t,book,x,old)
        baseline = {text(t,k):reader(text(t,k)) for k in labels}
        school = School(reader)
        trial = evaluate(json.loads((DEST/'guest.json').read_text()))
        for branch in ('1', '2', '4', '4-corrected', '4-removed'):
            head = Head(trial['states'][branch])
            school.heads[branch] = head
            require(school.query(branch, questions()) == head.scores(questions()), 'routing drift')
        require(school.save() == '[]', 'unexpected evidence on host')
        for cue,answers in baseline.items():
            current = school.query(cue)
            require(all(np.array_equal(current[k],v) for k,v in answers.items()),'text drift')
        require(proof_digest(proof_encode(book))==ref['seals'][-1] and origin==ref['origin'] and
                proof_digest([t.base.state(),t.stock])==ref['frozen'],'frozen state changed')
        source = read(folder/str(seed),[seed,'broad',COUNT,origin],ref['seal'])
        again = audit(t,source['state'],book['state'],source['origins'])
        require(all(again[g]==ref['safety'][str(TURNS[-1])][g] for g in ('rare','dependent')),
                'protected outputs changed')
    require(proof==ref['proof'],'core drift')
    print('PT11AR CORE', json.dumps(dict(seed=seed, protection=proof, text=len(labels)*128)))



if __name__=='__main__':
    root = SEEDS[int(sys.argv[1])]
    with tempfile.TemporaryDirectory() as work:
        protected(root,Path(work))
