"""Independent confirmation in the actual Conversation, without teaching or network."""
import json
import tempfile
from pathlib import Path
from study11bc import ROOT, OUT, parent
from vibeweights.questions11bc import Conversation, read_policy, parse_task
from vibeweights.reading11bl import prose
from vibeweights.reading11bc import prose as previous

REQUESTS = {
    'achse': ('nutzer', 'Welche Achse (X, Y oder Z)?'),
    'ausgang': ('nutzer', 'Welcher Ausgang (Plus oder Minus)?'),
    'tempo': ('nutzer', 'Wie schnell fährt der Wagen in m/s?'),
    'zeit': ('nutzer', 'Wie viele Sekunden betrachte ich?'),
    'porto': ('fachregel', 'Wie hoch ist das normale Porto in Euro?'),
    'warenwert': ('nutzer', 'Wie hoch ist dein Warenwert in Euro?')
}


def check(gold, reply, rendered):
    if reply['kind'] != gold['expect']:
        return False
    if reply['kind'] == 'missing':
        field = gold['field']
        source, text = REQUESTS[field]
        return (field == reply.get('field') and source == reply.get('to') and
                isinstance(rendered, str) and rendered.startswith(text + ' Beispiel „Angabe ' + field + ' '))
    if reply['kind'] == 'result':
        return (type(reply.get('value')) in (int,float) and type(rendered) in (int,float)
                and abs(reply['value'] - gold['value']) <= 1e-8 and rendered == reply['value'])
    return 'value' not in reply and rendered == 'Keine eindeutige bekannte Aufgabe.'


def run():
    data = json.loads((ROOT/'tests/independent11bl.json').read_bytes())
    # Cross-check the supplied measurement labels using the actual selected component.
    checks = [(12, .6, .10), (13, .8, .25), (14, -.5, .40), (15, -1., 0.)]
    for i, signed_component, error in checks:
        p = (1 + signed_component) / 2
        if abs(data[i]['value'] - (p*(1-error) + (1-p)*error)) > 1e-8:
            raise ValueError('Inconsistent measurement target')
    if len(data) != 24:
        raise ValueError('Author file')
    _, lesson, anchor = parent()
    outcome = {}
    with tempfile.TemporaryDirectory() as d:
        for name, parser in [('original', parse_task), ('bc', previous), ('bl', prose)]:
            chat = Conversation(Path(d)/'unused', anchor, lesson['reader'],
                                read_policy(OUT/'policy.json',anchor), parser=parser)
            rows = []
            for n, case in enumerate(data, 1):
                gold = case
                reply = chat.execute('Antworte als JSON. '+case['text'])
                rendered = json.loads(reply['reply'])['answer']
                rows.append(dict(id=n, expected=gold['expect'], actual=reply['kind'],
                                 field=reply.get('field'), value=reply.get('value'),
                                 ok=check(gold,reply,rendered)))
            good = sum(r['ok'] for r in rows[:18])
            wrong = sum(r['actual']=='result' and not r['ok'] for r in rows)
            reject = sum(r['ok'] for r in rows[18:])
            outcome[name] = dict(correct=good, rejected=reject, wrong_direct=wrong,
                                 meets=good>=15 and wrong==0 and reject==6, trials=rows)
    return dict(results=outcome)


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False))
