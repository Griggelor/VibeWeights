"""Vorab festgelegte PT05-Gegenprobe über frische CLI-Prozesse."""
from __future__ import annotations
import json
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
UNKNOWN = 'Unbekannt.'
DOMAINS = {
    'Paket': dict(teacher='Mira', test='Lena', mids=('Stern', 'Rot', 'Mond', 'Blau'),
                  targets=('Berlin', 'Köln', 'Bonn', 'Mainz'), probe=('Kiel', 'Dresden', 'Bremen', 'Essen'),
                  question='Wohin geht Paket Lena in Nord?',
                  example='Beispiel: In Nord geht Paket Mira nach {}.',
                  forget='Vergiss das Beispiel für Paket Mira in Nord.'),
    'Tier': dict(teacher='Fina', test='Lotta', mids=('Heu', 'Ball', 'Klee', 'Seil'),
                 targets=('Anna', 'Erik', 'Clara', 'David'), probe=('Eva', 'Gerd', 'Hanna', 'Ida'),
                 question='Wer betreut Tier Lotta in Nord?',
                 example='Beispiel: In Nord betreut {} das Tier Fina.',
                 forget='Vergiss das Beispiel für Tier Fina in Nord.')}

def facts(domain, ambiguous=False, incomplete=False):
    d = DOMAINS[domain]
    a, b, c, e = d['mids']
    t = list(d['targets'])
    if ambiguous: t[1] = t[0]
    if domain == 'Paket':
        rows = [f'In Nord trägt Paket Mira das Zeichen {a}.', f'In Nord hat Paket Mira die Farbe {b}.',
                f'In Nord trägt Paket Lena das Zeichen {c}.', f'In Nord hat Paket Lena die Farbe {e}.']
        for x in (a,b):
            rows += [f'In Nord führt {x} im Standardversand nach {t[0 if x == a else 2]}.',
                     f'In Nord führt {x} im Expressversand nach {t[1 if x == a else 3]}.']
        for x, i in ((c,0),(e,2)):
            rows += [f'In Nord führt {x} im Standardversand nach {d["probe"][i]}.',
                     f'In Nord führt {x} im Expressversand nach {d["probe"][i+1]}.']
    else:
        rows = [f'In Nord hat Tier Fina das Futter {a}.', f'In Nord hat Tier Fina das Spielzeug {b}.',
                f'In Nord hat Tier Lotta das Futter {c}.', f'In Nord hat Tier Lotta das Spielzeug {e}.']
        for x in (a,b):
            rows += [f'In Nord führt {x} am Morgen zu {t[0 if x == a else 2]}.',
                     f'In Nord führt {x} am Abend zu {t[1 if x == a else 3]}.']
        for x, i in ((c,0),(e,2)):
            rows += [f'In Nord führt {x} am Morgen zu {d["probe"][i]}.',
                     f'In Nord führt {x} am Abend zu {d["probe"][i+1]}.']
    if incomplete: rows.pop(8)  # test object's first second-stage relation
    return rows

def turns(rows):
    result=[]
    for row in rows: result.extend([(row, 'vorschlag'), ('Ja', 'Gelernt.')])
    return result

def invoke(module, args, items):
    env = os.environ.copy()
    env['PYTHONPATH'] = str(ROOT / 'src')
    env['PYTHONIOENCODING'] = 'utf-8'
    try:
        p = subprocess.run([sys.executable, '-m', 'vibeweights.' + module, *map(str,args)],
                           input=''.join(x + '\n' for x,_ in items) + 'Ende\n',
                           capture_output=True, encoding='utf-8', env=env, timeout=30)
        lines = p.stdout.splitlines()
        checks=[]
        for i,(prompt, expected) in enumerate(items):
            actual=lines[i] if i < len(lines) else None
            ok = bool(actual and actual.strip() and actual.endswith('Ja/Nein')) if expected == 'vorschlag' else actual == expected
            checks.append({'eingabe':prompt,'soll':expected,'ist':actual,'ok':ok})
        return {'status':p.returncode, 'stderr':p.stderr[:500], 'zeilen':len(lines),
                'erwartete_zeilen':len(items), 'dialog':checks,
                'ok':p.returncode == 0 and len(lines) == len(items) and all(c['ok'] for c in checks)}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'status':None,'fehler':str(exc),'ok':False,'dialog':[]}

def run():
    cases=[]
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        def process(label, module, args, items):
            result = invoke(module, args, items)
            result['fall'] = label
            cases.append(result)
            return result
        for domain,d in DOMAINS.items():
            for i,target in enumerate(d['targets']):
                path=root / f'{domain}{i}.json'
                process(f'{domain} Kette {i} Lehre','link_chat',['--save',path],turns(facts(domain)+[d['example'].format(target)]))
                process(f'{domain} Kette {i} Neustart','link_chat',['--model',path],[(d['question'],d['probe'][i])])
            for name,rows,example in [('ohne Beispiel',facts(domain),None),('mehrdeutig',facts(domain,ambiguous=True),d['targets'][0]),('unvollständig',facts(domain,incomplete=True),d['targets'][0])]:
                path=root / f'{domain}-{name}.json'
                process(f'{domain} {name} Lehre','link_chat',['--save',path],turns(rows + ([d['example'].format(example)] if example else [])))
                process(f'{domain} {name} Neustart','link_chat',['--model',path],[(d['question'],UNKNOWN)])
            source = root / f'{domain}0.json'
            changed = root / f'{domain}-korrektur.json'
            process(f'{domain} Korrektur','link_chat',['--resume',source,'--save',changed],turns([d['example'].format(d['targets'][3])]))
            process(f'{domain} Korrektur Neustart','link_chat',['--model',changed],[(d['question'],d['probe'][3])])
            amb=root / f'{domain}-amb-korr.json'
            # First make the former teacher target reachable by two paths; then correct the example.
            duplicate=(f'In Nord führt Stern im Expressversand nach Berlin.' if domain=='Paket' else 'In Nord führt Heu am Abend zu Anna.')
            process(f'{domain} mehrdeutige Korrektur','link_chat',['--resume',changed,'--save',amb],turns([duplicate,d['example'].format(d['targets'][0])]))
            process(f'{domain} mehrdeutige Korrektur Neustart','link_chat',['--model',amb],[(d['question'],UNKNOWN)])
            revoked=root / f'{domain}-widerruf.json'
            process(f'{domain} Beispielwiderruf','link_chat',['--resume',source,'--save',revoked],[(d['forget'],'vorschlag'),('Ja','Widerrufen.')])
            process(f'{domain} Beispielwiderruf Neustart','link_chat',['--model',revoked],[(d['question'],UNKNOWN)])
        # Remove the required first path's test relation, preserving the example.
        removed=root/'relation.json'
        process('Paket Teilregel widerrufen','link_chat',['--resume',root/'Paket0.json','--save',removed], [('Vergiss den Standardversand für Mond in Nord.','vorschlag'),('Ja','Widerrufen.')])
        process('Paket Teilregel Neustart','link_chat',['--model',removed],[(DOMAINS['Paket']['question'],UNKNOWN)])
        removed_tier=root/'tier-relation.json'
        process('Tier Teilregel widerrufen','link_chat',['--resume',root/'Tier0.json','--save',removed_tier], [('Vergiss das Ziel von Klee am Morgen in Nord.','vorschlag'),('Ja','Widerrufen.')])
        process('Tier Teilregel Neustart','link_chat',['--model',removed_tier],[(DOMAINS['Tier']['question'],UNKNOWN)])
        # PT04 kann nur Paketrollen: Tier wird strukturgleich umbenannt.
        p=root/'pt04.json'
        process('PT04 Projektion Lehre','lesson_chat',['--save',p],turns(['In Nord trägt Paket Lena das Zeichen Mond.','In Nord gehen Pakete mit Mond nach Kiel.']))
        control = process('PT04 Projektion Neustart','lesson_chat',['--model',p],[(DOMAINS['Paket']['question'],'Kiel')])
        tier_path=root/'pt04-tier.json'
        process('PT04 Tierprojektion Lehre','lesson_chat',['--save',tier_path],turns(['In Nord trägt Paket Lotta das Zeichen Klee.','In Nord gehen Pakete mit Klee nach Eva.']))
        tier_control = process('PT04 Tierprojektion Neustart','lesson_chat',['--model',tier_path],[('Wohin geht Paket Lotta in Nord?','Eva')])
    controls = {}
    for domain, result in (('Paket', control), ('Tier', tier_control)):
        actual = result['dialog'][0]['ist'] if result['dialog'] else None
        comparisons = [{'kette': i, 'pt05_soll': name, 'pt04_ist': actual,
                        'gleich': actual == name} for i, name in enumerate(DOMAINS[domain]['probe'])]
        controls[domain] = {'vergleiche': comparisons, 'treffer': sum(x['gleich'] for x in comparisons), 'gesamt': 4}
    for case in cases:
        if case['ok'] and all(row['soll'] in ('vorschlag', 'Gelernt.', 'Widerrufen.') for row in case['dialog']):
            canonical = json.dumps(case.pop('dialog'), ensure_ascii=True, sort_keys=True, separators=(',', ':')).encode('utf-8')
            case['dialog_sha256'] = hashlib.sha256(canonical).hexdigest()
            case['zuege'] = case['erwartete_zeilen']
    errors=sum(not c['ok'] for c in cases)
    return {'protokoll':'docs/PT05_PROTOCOL.md','faelle':cases,'fehler':errors,'bestanden':errors == 0,
            'pt04_kontrolle': {'hinweis': 'Feste erste Kette. Tier strukturgleich auf Paketrollen Lotta, Klee und Eva umbenannt.', 'domaenen': controls}}

def main():
    report = run()
    print(json.dumps(report, ensure_ascii=True, separators=(',', ':')))
    return 0 if report['bestanden'] else 1
if __name__ == '__main__': raise SystemExit(main())
