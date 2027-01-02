"""The teacher sees two demonstrations. The student never does."""
from hashlib import sha256
import panel

NUM = [(str(a),str(b)) for a,b in [(2,2),(4,7),(9,2),(3,5),(8,4),(1,6),(6,3),(7,8),(5,1),(3,9)]]
WORD = [('bus','sun'),('cold','green'),('black','red'),('cow','road'),('hare','ant'),
        ('bay','water'),('book','pen'),('ice','tree'),('gold','hen'),('man','owl')]
CHECK_N = [('13','8'),('2','11'),('15','4'),('5','12')]
CHECK_W = [('raven','oak'),('fog','beam'),('tulip','ink'),('axe','river')]


def pool(i):
    return NUM if panel.is_num(i) else WORD


def checks(i):
    return CHECK_N if panel.is_num(i) else CHECK_W


def prompts():
    for i,labels in enumerate(panel.TEXT):
        demos = [('3','4'),('6','2')] if panel.is_num(i) else [('red','bird'),('table','top')]
        items = demos+pool(i)+checks(i)+panel.exam(i)
        if len(set(items))!=len(items):
            raise ValueError(f'overlap {i}')
        examples = ''.join(','.join(x)+' -> '+panel.answer(i,x)+'\n' for x in demos)
        for x in pool(i):
            yield labels[0]+' Answer only.\n'+examples+','.join(x)+' ->'


def signature():
    return sha256('\n'.join(prompts()).encode()).hexdigest()
