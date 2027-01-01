"""Fresh classroom. Different words, questions, positions and train / exam split."""
from hashlib import sha256
from random import Random
import sys

NAMES = ('oak','pine','ash','elm','birch','willow')
RULES = ('Is elm dry and pine wet?',
         'Is exactly one of ash and willow wet?',
         'Are at least two of birch, pine and elm wet?',
         'If oak is dry, select pine. Otherwise select elm. Is the selected tree wet?')


def split():
    groups = list(range(32))
    Random(120543).shuffle(groups)
    xs = [f'{v:06b}' for i in groups for v in (i,63-i)]
    return xs[:24],xs[24:32],xs[32:]


def questions():
    rows = []
    for i,rule in enumerate(RULES):
        for x in split()[0]:
            data = ', '.join(n+' '+('wet' if v=='1' else 'dry') for n,v in zip(NAMES,x,strict=True))
            prompt = ("Classify the observation. Choose A for no, B for yes.\n"
                      "Trees: pine wet, oak dry.\nIs pine wet?\nAnswer: B\n"
                      "Trees: pine dry, oak wet.\nIs pine wet?\nAnswer: A\n"
                      f"Trees: {data}.\n{rule}\nAnswer:")
            rows.append(('u'+str(i),x,prompt))
    return rows


def signature():
    return sha256('\n'.join(p for _,_,p in questions()).encode()).hexdigest()


if __name__=='__main__':
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import capture
    capture.questions = questions
    capture.signature = signature
    capture.main(sys.argv[1])
