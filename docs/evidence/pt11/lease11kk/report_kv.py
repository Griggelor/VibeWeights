"""Cross the choice of strategy, never the questions, heads, or instruction."""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
import runpy
import sys

KS = runpy.run_path(str(Path(__file__).with_name('report_ks.py')))
MODES = KS['MODES'][:3]
SCHOOLS = tuple(KS['SCHOOLS'])


def evaluate(table, policy, price, exchange, shuffle):
    """Integer totals for each reallocation plus two ways to compute the mean."""
    transfers = list(product(range(len(SCHOOLS)) if exchange else (0,),
                             permutations(MODES) if shuffle else (MODES,)))
    by_school = []
    outcomes = [0]*len(transfers)
    for i,seed in enumerate(SCHOOLS):
        reference = 0
        total = 0
        marginal = Fraction(0)
        for t,mode in product(range(12),MODES):
            target = table[seed,t,mode]
            values = [r-price*h for r,h in target['effects']]
            slot = MODES.index(mode)
            reference += values[target['picks'][policy]]
            for j,(step,order) in enumerate(transfers):
                source = table[SCHOOLS[(i+step)%len(SCHOOLS)],t,order[slot]]
                result = values[source['picks'][policy]]
                total += result
                outcomes[j] += result
            # Second route: every admissible school and context exactly once.
            counts = Counter(table[a,t,b]['picks'][policy] for a,b in product(
                SCHOOLS if exchange else (seed,), MODES if shuffle else (mode,)))
            marginal += Fraction(sum(values[k]*v for k,v in counts.items()),sum(counts.values()))
        if marginal*len(transfers) != total:
            raise ArithmeticError('inconsistent exchange expectation')
        by_school.append(reference-marginal)
    if sum(by_school)!=outcomes[0]-Fraction(sum(outcomes),len(outcomes)):
        raise ArithmeticError('inconsistent paired effects')
    if policy%3 and (any(by_school) or len(set(outcomes))!=1):
        raise ArithmeticError('age-only or blind choice depends on offer or school')
    return outcomes,by_school


def report(folder):
    table = KS['read'](folder)
    for policy in range(6):
        price = 1 if policy<3 else 4
        print(KS['SELECTORS'][policy%3], price,
              'actual mean delta W L rest | better tied worse | paired')
        for label,a,b in [('school',True,False),('offer',False,True),('both',True,True)]:
            v,d = evaluate(table,policy,price,a,b)
            print(label,v[0],Fraction(sum(v),len(v)),sum(d),sum(x>0 for x in d),sum(x<0 for x in d),
                  sum(sorted(d)[:-2]),'|',sum(x>v[0] for x in v),v.count(v[0]),
                  sum(x<v[0] for x in v),'|',' '.join(map(str,d)))


if __name__ == '__main__':
    report(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
