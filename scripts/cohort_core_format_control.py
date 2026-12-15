"""Prospective explicit known-rule core and answer-format control."""
from vibeweights.dialogue_learning import require
PAIRS=(('salamander','spinning top'),('water lily','stethoscope'),
       ('Eisvogel','Reißverschluss'),('Hummel','Schneidbrett'))
MODELS=('granite','phi')
FORMATS=('letter','entity')
RULES=('living','artifact')
LIMIT=16
def cohort():
    rows=[]
    for i,(living,artifact) in enumerate(PAIRS):
        de=i>=2
        for swap in (False,True):
            a,b=(artifact,living) if swap else (living,artifact)
            for rule in RULES:
                label='B' if (rule=='living')==swap else 'A'
                name=a if label=='A' else b
                if de:
                    q=('Wähle das Lebewesen.' if rule=='living' else 'Wähle den hergestellten Gegenstand.')+f' A: {a}. B: {b}.'
                    suffix={'letter':' Antworte nur mit A oder B.','entity':' Nenne nur den Namen des ausgewählten Eintrags, keinen Buchstaben.'}
                else:
                    q=('Choose the living organism.' if rule=='living' else 'Choose the manufactured object.')+f' A: {a}. B: {b}.'
                    suffix={'letter':' Answer with A or B only.','entity':' Give only the name of the selected item, not its letter.'}
                rows.append(dict(id=f'{i}-{int(swap)}-{rule}',pair=i,swap=swap,rule=rule,options=[a,b],
                    label=label,name=name,language='de' if de else 'en',prompts={k:q+v for k,v in suffix.items()}))
    require(len(rows)==16 and len({p for q in rows for p in q['prompts'].values()})==32,'exact prospective control')
    return rows

def norm(s):return ' '.join(s.casefold().strip().split()).rstrip('.!').strip()
def assess(row,fmt,answer):
    s=norm(answer['text']);label=norm(row['label']);name=norm(row['name'])
    # No substring match or explanation scoring. A matching combined
    # letter/name is allowed only as the secondary bounded content metric.
    accepted={label,name,label+': '+name,label+'. '+name,label+') '+name,label+' - '+name}
    return dict(strict=bool(answer['terminated'] and s==(label if fmt=='letter' else name)),
        bounded_content=bool(answer['terminated'] and s in accepted),normalized=s)

def summarize(rows):
    return {f:dict(cases=len(rows),strict=sum(x['formats'][f]['assessment']['strict'] for x in rows),
        bounded_content=sum(x['formats'][f]['assessment']['bounded_content'] for x in rows),
        all_four_content_correct=sum(all(x['formats'][f]['assessment']['bounded_content'] for x in rows if x['pair']==i) for i in range(len(PAIRS))),
        terminated=sum(x['formats'][f]['answer']['terminated'] for x in rows)) for f in FORMATS}
