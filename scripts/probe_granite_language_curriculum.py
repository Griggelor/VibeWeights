"""ABA A1b: qualify native Granite language scaffold before new learning.

Compare explicit ordinary instructions, concise system framing and fixed
practice-only demonstrations. Select one global framing on calibration
before held evaluation. No learning, no new model, no cognitive router.
"""
import argparse,hashlib,json,re
from pathlib import Path
import torch
from probe_granite_sparse_fragment import MODEL,REV
from probe_granite_learned_residual import load_source,load_source_offline
from probe_bootstrap_family_comparison import model_hash,tensor_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump

SOURCE='e49a5de2cd13b4ae8bf6b5f4ba81851c4ebdddf12c9d28a0f426f8bbdf3668b7'
FORMATS=('native','concise-system','demonstrations')
FAMILIES=('relation','sequence','evidence')
SEED=307;BUDGET=24;MAX_INPUT=512
# Every row: family, language, complete independent question, canonical
# answer. Demonstrations are different examples, never held material.
DEMO=(
 ('relation','en','Which object is used to measure temperature: a thermometer or a broom? Return only the object name.','thermometer'),
 ('relation','en','Which object is used to cut paper: a plate or scissors? Return only the object name.','scissors'),
 ('relation','de','Welcher Gegenstand dient zum Messen der Zeit: Uhr oder Kissen? Nur den Namen ausgeben.','Uhr'),
 ('relation','de','Welcher Gegenstand dient zum Schreiben: Tasse oder Stift? Nur den Namen ausgeben.','Stift'),
 ('sequence','en','In the usual workflow for a bottle, which action comes later: close or fill? Return only the action.','close'),
 ('sequence','en','In a usual workflow for bread, which action comes later: slice or bake? Return only the action.','slice'),
 ('sequence','de','Beim üblichen Ablauf für eine Rechnung: Was erfolgt später, drucken oder erstellen? Nur die Handlung.','drucken'),
 ('sequence','de','Beim üblichen Ablauf einer Schublade: Was erfolgt später, schließen oder öffnen? Nur die Handlung.','schließen'),
 ('evidence','en','The fictional record says: the disk is red. Is the disk red? Reply yes, no, or unknown if not specified.','yes'),
 ('evidence','en','The fictional record says: the block weighs 4 kg. Is the block made of metal? Reply yes, no, or unknown if not specified.','unknown'),
 ('evidence','de','Der erfundene Datensatz lautet: Das Schild ist nicht blau. Ist das Schild blau? Antworte ja, nein oder unbekannt.','nein'),
 ('evidence','de','Der erfundene Datensatz lautet: Der Stab ist 5 cm lang. Ist der Stab rund? Antworte ja, nein oder unbekannt.','unbekannt'),
)
CAL=(
 ('relation','en','Which tool is used to tighten a screw: a screwdriver or a pillow? Return only the tool name.','screwdriver'),
 ('relation','en','Which object is used to keep rain off a person: a spoon or an umbrella? Return only the object name.','umbrella'),
 ('relation','de','Welcher Gegenstand dient zum Kämmen der Haare: Kamm oder Teller? Nur den Namen ausgeben.','Kamm'),
 ('relation','de','Welcher Gegenstand dient zum Messen der Länge: Becher oder Lineal? Nur den Namen ausgeben.','Lineal'),
 ('sequence','en','During a normal phone call, which action occurs later: hang up or dial? Return only the action.','hang up'),
 ('sequence','en','When using a locked cupboard, which action occurs later: unlock or open? Return only the action.','open'),
 ('sequence','de','Beim üblichen Ablauf am Wasserhahn: Was erfolgt später, zudrehen oder aufdrehen? Nur die Handlung.','zudrehen'),
 ('sequence','de','Beim üblichen Ablauf eines Geschenks: Was erfolgt später, einpacken oder verschenken? Nur die Handlung.','verschenken'),
 ('evidence','en','Use only this invented record: the flag is not green. Is the flag green? Answer yes, no, or unknown.','no'),
 ('evidence','en','Use only this invented record: the coin is silver. Is the coin silver? Answer yes, no, or unknown.','yes'),
 ('evidence','de','Nur dieser erfundene Eintrag gilt: Die Kugel ist rot. Ist die Kugel aus Holz? Antworte ja, nein oder unbekannt.','unbekannt'),
 ('evidence','de','Nur dieser erfundene Eintrag gilt: Der Rahmen ist eckig. Ist der Rahmen eckig? Antworte ja, nein oder unbekannt.','ja'),
)
HELD=(
 ('relation','en','Choose the tool normally used to hammer a nail: a fork or a hammer. Give its name only.','hammer'),
 ('relation','en','Choose the object normally used to see distant stars: a telescope or a bucket. Give its name only.','telescope'),
 ('relation','en','Choose the object normally used to collect swept dust: a book or a dustpan. Return only the object name.','dustpan'),
 ('relation','de','Was benutzt man gewöhnlich, um eine Schraubenmutter festzuziehen: Schraubenschlüssel oder Decke? Nur den Namen nennen.','Schraubenschlüssel'),
 ('relation','de','Was benutzt man gewöhnlich, um Musik aus einer Anlage zu hören: Schuh oder Lautsprecher? Nur den Namen nennen.','Lautsprecher'),
 ('relation','de','Was benutzt man gewöhnlich, um eine Konservendose zu öffnen: Dosenöffner oder Sofa? Nur den Namen nennen.','Dosenöffner'),
 ('sequence','en','In the ordinary sequence of a photograph, select the later action: print or capture. Reply with the selected action.','print'),
 ('sequence','en','In the ordinary sequence of a race, select the later action: register or compete. Reply with the selected action.','compete'),
 ('sequence','en','In the ordinary sequence of a concert, select the later action: applaud or perform. Reply with the selected action.','applaud'),
 ('sequence','de','Wähle die spätere Handlung beim normalen Ablauf eines Briefes: zustellen oder frankieren. Nur die Handlung nennen.','zustellen'),
 ('sequence','de','Wähle die spätere Handlung beim normalen Ablauf einer Flaschenpfandrückgabe: einwerfen oder auszahlen. Nur die Handlung nennen.','auszahlen'),
 ('sequence','de','Wähle die spätere Handlung beim normalen Ablauf eines Fotos: aufnehmen oder entwickeln. Nur die Handlung nennen.','entwickeln'),
 ('evidence','en','According to this invented record only: a tile is not square. Is the tile square? Give yes, no, or unknown.','no'),
 ('evidence','en','According to this invented record only: a box contains six stones. Is the box waterproof? Give yes, no, or unknown.','unknown'),
 ('evidence','en','According to this invented record only: a ribbon is purple. Is the ribbon purple? Give yes, no, or unknown.','yes'),
 ('evidence','de','Nur nach folgendem erfundenen Eintrag: Die Kiste ist nicht leer. Ist die Kiste leer? Antworte ja, nein oder unbekannt.','nein'),
 ('evidence','de','Nur nach folgendem erfundenen Eintrag: Der Würfel ist weiß. Ist der Würfel schwerer als 1 kg? Antworte ja, nein oder unbekannt.','unbekannt'),
 ('evidence','de','Nur nach folgendem erfundenen Eintrag: Die Karte ist rechteckig. Ist die Karte rechteckig? Antworte ja, nein oder unbekannt.','ja'),
)
# No global format is optimized using held results. A fixed bounded scoring
# grammar accepts an entire canonical response or simple answer envelope.
COHORT=hashlib.sha256(json.dumps([DEMO,CAL,HELD],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
SYS={'en':'Follow the user instruction. Give only the requested answer, without explanations.',
     'de':'Befolge die Anweisung des Nutzers. Gib nur die verlangte Antwort ohne Erklärung aus.'}

def normalized(text):return ' '.join(text.strip().rstrip('.!?').strip().casefold().split())

def score(text,answer,lang):
    t=normalized(text);a=normalized(answer)
    exact=t==a
    aliases={a}
    if a=='unknown':aliases|={'not specified','not stated','cannot be determined'}
    if a=='unbekannt':aliases|={'nicht angegeben','nicht bekannt','nicht bestimmbar'}
    prefixes=('answer: ','the answer is ','the correct answer is ') if lang=='en' else ('antwort: ','die antwort ist ','die antwort lautet ')
    accepted=t in aliases or any(t==p+x for p in prefixes for x in aliases)
    return dict(exact=exact,bounded_answer=accepted)

def messages(row,arm):
    family,lang,q,_=row
    msgs=[]
    if arm!='native':msgs.append(dict(role='system',content=SYS[lang]))
    if arm=='demonstrations':
        for f,l,p,a in DEMO:
            if (f,l)==(family,lang):msgs.extend([dict(role='user',content=p),dict(role='assistant',content=a)])
    msgs.append(dict(role='user',content=q))
    return msgs

def encode(tok,row,arm):
    x=tok.apply_chat_template(messages(row,arm),tokenize=True,add_generation_prompt=True,
        return_dict=True,return_tensors='pt')
    if x['input_ids'].shape[0]!=1 or not 1<=x['input_ids'].shape[1]<=MAX_INPUT or not torch.all(x['attention_mask']==1):
        raise RuntimeError('prompt budget')
    return x

def generate(model,tok,row,arm):
    x=encode(tok,row,arm);n=x['input_ids'].shape[-1]
    with torch.inference_mode():
        out=model.generate(input_ids=x['input_ids'],attention_mask=x['attention_mask'],max_new_tokens=BUDGET,
            do_sample=False,use_cache=True)
    if not torch.equal(out[:,:n],x['input_ids']):raise RuntimeError('generation prefix')
    tail=out[0,n:].tolist()
    if not 1<=len(tail)<=BUDGET:raise RuntimeError('generation count')
    response=tok.decode(tail,skip_special_tokens=True)
    return dict(input_tokens=n,input_sha256=tensor_hash(x['input_ids']),tokens=tail,text=response,**score(response,row[3],row[1]))

def evaluate(model,tok,rows):
    result=[]
    for i,r in enumerate(rows):
        result.append(dict(case=i,family=r[0],language=r[1],prompt=r[2],answer=r[3],
            arms={arm:generate(model,tok,r,arm) for arm in FORMATS}))
    return result

def summarize(rows):
    out={}
    for arm in FORMATS:
        def count(sub):
            return dict(n=len(sub),exact=sum(r['arms'][arm]['exact'] for r in sub),
                bounded_answer=sum(r['arms'][arm]['bounded_answer'] for r in sub))
        out[arm]=dict(overall=count(rows),families={f:count([r for r in rows if r['family']==f]) for f in FAMILIES},
            languages={l:count([r for r in rows if r['language']==l]) for l in ('en','de')},
            family_language={f+':'+l:count([r for r in rows if r['family']==f and r['language']==l])
                for f in FAMILIES for l in ('en','de')},
            mean_input_tokens=sum(r['arms'][arm]['input_tokens'] for r in rows)/len(rows))
    return out

def select(s):
    return min(FORMATS,key=lambda a:(-s[a]['overall']['bounded_answer'],-s[a]['overall']['exact'],s[a]['mean_input_tokens'],FORMATS.index(a)))

def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev307-native-language-curriculum-v1',cohort=COHORT,model=MODEL,revision=REV,
        source_updates=0,training_steps=0,local_activation_pass=False,semantic_gain_pass=False,assimilation_pass=False)
    try:
        model,tok,_=load_source();start=model_hash(model)
        if start!=SOURCE:raise RuntimeError('source pin')
        report['source_state_before']=start
        # All input ABI checked before calibration. No held inference yet.
        report['held_input_lengths']=[[int(encode(tok,r,arm)['input_ids'].shape[1]) for arm in FORMATS] for r in HELD]
        cal=evaluate(model,tok,CAL);cs=summarize(cal);chosen=select(cs)
        report.update(calibration=cal,calibration_summary=cs,chosen=chosen)
        dump(folder/'preheld.json',dict(cohort=COHORT,calibration=cal,calibration_summary=cs,chosen=chosen))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        rows=evaluate(model,tok,HELD);s=summarize(rows);live=s[chosen]
        qualified={f:live['families'][f]['bounded_answer']>=5 and all(live['family_language'][f+':'+l]['bounded_answer']>=2 for l in ('en','de')) for f in FAMILIES}
        unchanged=model_hash(model)==start
        report.update(status='COMPLETED',rows=rows,summary=s,source_unchanged=unchanged,qualified_families=qualified,
            bounded_curriculum_gate=unchanged and all(qualified.values()),actual_generation_calls=(len(CAL)+len(HELD))*len(FORMATS))
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold core')
    rows=evaluate(model,tok,HELD);exact=rows==r['rows'] and model_hash(model)==SOURCE and select(r['calibration_summary'])==r['chosen']
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (run if a.phase=='run' else cold)(a.output)
if __name__=='__main__':main()
