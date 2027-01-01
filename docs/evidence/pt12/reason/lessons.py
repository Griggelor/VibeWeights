"""Only prompts and fixed demonstration examples. No scoring function."""
from hashlib import sha256
from itertools import product

PREFIX = {
    'A': ('2 + 3 + 0 = 5\n8 + 4 + 1 = 13\n6 + 2 + 1 = 9\n',
          '12 + 23 = 35\n81 + 49 = 130\n94 + 21 = 115\n'),
    'B': ('3 * 2 + 3 + 0 = 9\n3 * 8 + 4 + 1 = 29\n3 * 6 + 2 + 1 = 21\n',
          '3 * 12 + 23 = 59\n3 * 81 + 49 = 292\n3 * 94 + 21 = 303\n'),
}


def rank(x):
    return sha256(('PT12I/'+str(x)).encode('ascii')).digest()


def lessons():
    for op in ('A','B'):
        mul = '3 * ' if op=='B' else ''
        local,whole = PREFIX[op]
        triples = sorted(product(range(10),range(10),range(4 if op=='B' else 2)),key=rank)
        triples = [x for x in triples if x not in ((2,3,0),(8,4,1),(6,2,1))]
        for i,(a,b,c) in enumerate(triples[:120]):
            key = f'{"audit" if i<24 else "step"}/{a}/{b}/{c}'
            yield op,key,local+f'{mul}{a} + {b} + {c} ='
        pairs = sorted(product(range(20,80),range(10,100)),key=rank)
        for a,b in pairs[:96]:
            yield op,f'whole/{a}/{b}',whole+f'{mul}{a} + {b} ='
        for i in range(24):
            a = 80+i%20 if i<12 else 1800+137*i
            b = 14+(17*i)%80 if i<12 else 3750+91*i
            yield op,f'compare/{a}/{b}',whole+f'{mul}{a} + {b} ='
