"""Small, transparent text interface to the learner. No remote model or arbitrary eval."""
import re
import numpy as np
from .life11ay import basis
from .search11ax import evaluate

OPS={'+':'Anzahl insgesamt','-':'Zweite Zahl abziehen','*':'Produkt zweier Zahlen','×':'Produkt zweier Zahlen',
     '/':'Tempo aus Strecke und Zeit',':':'Tempo aus Strecke und Zeit'}
NUMBER=r'[-+]?\d+(?:[.,]\d+)?'


def parse(text):
    text=text.strip()
    # Treat explicit arithmetic operators and their common spoken forms as UI input.
    plain=re.fullmatch(fr'(?:(?:wie viel ist|wieviel ist|was ist|rechne) +)?({NUMBER}) *(plus|minus|mal|geteilt durch|[+*/:×-]) *({NUMBER}) *[?=]?',text.casefold())
    if plain:
        sym={'plus':'+','minus':'-','mal':'*','geteilt durch':'/'}.get(plain[2],plain[2])
        text=plain[1]+sym+plain[3]
    m=re.fullmatch(fr'({NUMBER})\s*([+*/:×-])\s*({NUMBER})\s*[?=]?',text)
    if m:
        cue=OPS[m[2]]
        values=[m[1],m[3]]
    else:
        values=re.findall(NUMBER,text)
        cue=' '.join(re.sub(NUMBER,' ',text).strip(' ?!.,;:=\t').split())
    if not cue or len(values)>4:
        raise ValueError('Bitte eine Aufgabe mit bis zu vier Zahlen eingeben.')
    data=[float(t.replace(',','.')) for t in values]
    if any(abs(v)>1.e9 for v in data):
        raise ValueError('Bitte kleinere Eingabewerte wählen.')
    return cue,data


def tree(expr):
    if isinstance(expr,int):
        return 'abcd'[expr]
    op,*args=expr
    parts=[tree(i) for i in args]
    if op in ['times','plus','minus']:
        return '('+parts[0]+{'times':' × ','plus':' + ','minus':' − '}[op]+parts[1]+')'
    return op+'('+', '.join(parts)+')'


def compute(w,op,x):
    if isinstance(op,list):
        return evaluate(op,x)
    active=w[op]!=0
    with np.errstate(divide='ignore',invalid='ignore'):
        return basis(x)[:,active]@w[op,active]


def required(w,op):
    x=np.array([[2.,5.,7.,11.],[13.,3.,5.,2.],[7.,9.,2.,4.]])
    origin=compute(w,op,x)
    needed=0
    for i in range(4):
        for v in (1,29):
            alt=x.copy()
            alt[:,i]=v
            if not np.allclose(origin,compute(w,op,alt),rtol=1.e-10,atol=1.e-9):
                needed=i+1
    return needed


def answer(s,text,legacy=False,propose=None):
    if not isinstance(text,str) or not 1<=len(text.strip())<=500:
        raise ValueError('Bitte eine kurze Frage stellen.')
    cue,values=parse(text)
    lower=cue.casefold()
    known=s.work.known
    if not values and lower in ('hallo','hi','hey','hilfe','was kannst du','wie geht es dir'):
        return dict(kind='info',reply='Ich kann gelernte Rechenaufgaben lösen. Versuch „Umfang Rechteck 6 9“. Im Physiklabor höre ich eine englische Ziffer und beobachte den Wagen.')
    if not values and lower in ('was hast du gelernt','was lernst du','wie weit bist du'):
        return dict(kind='info',reply=f'Ich kenne {len(known)} Einträge. In dieser Runde habe ich {s.plan.t} Entscheidungen getroffen. Zuletzt habe ich {s.plan.record[-1][0] if s.plan.record else "noch nichts"} geübt.')
    canonical=lambda t:' '.join(re.findall('[a-zäöüß]+',t.casefold()))
    candidates=list(s.original) if legacy else list(known)
    match=next((k for k in candidates if canonical(k)==canonical(cue)),None)
    if not legacy and canonical(cue) in s.user:
        match=s.user[canonical(cue)]
    suggested=None
    if not legacy and not match and values and propose is not None:
        suggested=propose(cue+('?' if text.rstrip().endswith('?') else ''))
        if suggested not in known:
            return dict(kind='unknown',reply='Dieser Rechenweg fehlt im geladenen Lernstand.',cue=cue)
    op,source,share,sim=s.routes([match or suggested or cue],legacy)[0]
    if not suggested and not match and (sim<.31 or share<.16 or not values):
        return dict(kind='unknown',reply='Dafür finde ich keine sichere Zuordnung. Wähle im Lernbereich einen bekannten Begriff oder zeige mir, was du meinst.',cue=cue)
    n=required(s.work.w,op)
    info=dict(cue=cue,source=source,similarity=round(sim,4),needed=n,inputs=values,
              method=tree(op) if isinstance(op,list) else f'Rechenweg {op+1}',
              kind='result',direct=bool(match))
    if suggested:
        info.update(proposed=True,similarity=None)
    if n!=len(values):
        return dict(info,kind='missing',reply=f'Für „{source}“ brauche ich {n} Zahlen. Du hast {len(values)} angegeben.')
    val=float(compute(s.work.w,op,np.array([values+[1.]*(4-n)]))[0])
    if not np.isfinite(val):
        return dict(info,kind='missing',reply='Diese Eingabe ergibt keinen endlichen Wert. Prüfe bitte mögliche Divisionen durch null.')
    return dict(info,value=val,reply=f'{val:.10g}'.replace('.',','))


def teach(s,phrase,source):
    if source not in s.work.known or not isinstance(phrase,str) or not 2<=len(phrase.strip())<=140:
        raise ValueError('Bitte eine kurze Formulierung und eine bekannte Bedeutung wählen.')
    cue,data=parse(phrase)
    key=' '.join(re.findall('[a-zäöüß]+',cue.casefold()))
    if data or len(key)<2:
        raise ValueError('Bitte nur die Formulierung ohne Zahlen eingeben.')
    s.user[key]=source
    return key
