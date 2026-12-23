"""Generate apparatus descriptions; the encoder sees ordinary text and a training boundary."""
from pathlib import Path
import numpy as np
import json

D=Path(__file__).resolve().parents[1]/'docs/evidence/pt11/compiler11bb'
TEMPLATES=[
 'Messachse {axis}. Gezählt wird {sign}. Die Anzeige springt in {rate} Prozent der Fälle zum Gegenwert.',
 'Der Detektor zeigt bei {rate} Prozent das falsche Vorzeichen. Gesucht ist {sign} entlang der Achse {axis}.',
 'Zielwert {sign} beim Pauli-Operator {axis}. Die Fehlerrate für beide Ausgänge beträgt {rate} Prozent.',
 'Die symmetrische Verwechslung beträgt {rate} Prozent. Registriere {sign} in Richtung {axis}.',
 'Bei einer Messung entlang {axis} interessiert uns {sign}. Mit {rate} Prozent Wahrscheinlichkeit kehrt die Anzeige das Vorzeichen um.',
 'Am Apparat wird {sign} protokolliert. Der Schalter steht auf {axis}. Bei {rate} von hundert Versuchen wird jeweils der andere Ausgang gemeldet.',
 'Die Anzeige vertauscht beide Ergebnisse in {rate} Prozent der Versuche. Beobachte die Achse {axis} und zähle {sign}.']


def documents():
    rows=[]
    for i,template in enumerate(TEMPLATES):
        split='train' if i<4 else 'cal' if i==4 else 'test'
        for rate in ([0,20,40] if split=='train' else [10,30] if split=='cal' else [5,15,25,35]):
            for axis in 'XYZ':
                for sign in ['Plus','Minus']:
                    rows.append(dict(text=template.format(axis=axis,sign=sign,rate=rate),split=split,
                                    axis=axis,sign=sign,rate=rate,template=i))
    return rows


def project(bands,n):
    # A Gram row against the training set is sufficient to replay kernel ridge.
    out={}
    for key,v in bands.items():
        v=v.astype(float)
        v-=v[:n].mean(0)
        v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1.e-12)
        out[key]=(v@v[:n].T).round(7).tolist()
    return out


if __name__=='__main__':
    from vibeweights.qwen11az import Qwen,acquire,REV,FILES
    from tokenizers import Tokenizer
    root=Path('source')
    acquire(root)
    model=Qwen(root)
    tok=Tokenizer.from_file(str(root/'tokenizer.json'))
    rows=documents()
    ids=[tok.encode(x['text'],add_special_tokens=False).ids+[151645] for x in rows]
    print('tokens',sum(map(len,ids)),flush=True)
    signals=model.forward(ids,trace=True)
    doc=dict(rev=REV,files=FILES,params=model.count,token_count=sum(map(len,ids)),
             train=sum(t['split']=='train' for t in rows),texts=[t['text'] for t in rows])
    doc['gram']=project(signals,doc['train'])
    Path('layers.json').write_text(json.dumps(doc,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
