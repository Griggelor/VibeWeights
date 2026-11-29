"""dev60: controlled broader fragment competence, independent of social routing."""
import argparse
import gc
import json
from pathlib import Path
from time import perf_counter
from vibeweights.qwen3_fragments import MODEL_ID, REVISION, extract, FragmentStore, _write
from vibeweights.fragment_adapters import FrozenPrefix, fit_experiment
from probe_readout_robustness import assess

# Paired contrasts: same entities/numbers occur equally in both labels.
# Every split has different entities or arithmetic operands. No class words
# ("true"/"false") are appended to the native model input.
RELATIONS=[
 [('The amber cube is above the jade sphere.','The jade sphere is below the amber cube.','The jade sphere is above the amber cube.'),
  ('The cedar box is left of the ivory bowl.','The ivory bowl is right of the cedar box.','The ivory bowl is left of the cedar box.'),
  ('The copper disk is below the silver ring.','The silver ring is above the copper disk.','The silver ring is below the copper disk.'),
  ('The bronze cup is right of the blue vase.','The blue vase is left of the bronze cup.','The blue vase is right of the bronze cup.'),
  ('The maple shelf is above the walnut drawer.','The walnut drawer is below the maple shelf.','The walnut drawer is above the maple shelf.'),
  ('The red kite is left of the green flag.','The green flag is right of the red kite.','The green flag is left of the red kite.'),
  ('The stone arch is below the iron bridge.','The iron bridge is above the stone arch.','The iron bridge is below the stone arch.'),
  ('The yellow lamp is right of the purple chair.','The purple chair is left of the yellow lamp.','The purple chair is right of the yellow lamp.')],
 [('The glass bead is above the clay pot.','The clay pot is below the glass bead.','The clay pot is above the glass bead.'),
  ('The tin plate is left of the oak tray.','The oak tray is right of the tin plate.','The oak tray is left of the tin plate.'),
  ('The silk scarf is below the linen coat.','The linen coat is above the silk scarf.','The linen coat is below the silk scarf.'),
  ('The pine bench is right of the brick wall.','The brick wall is left of the pine bench.','The brick wall is right of the pine bench.'),
  ('The marble tile is above the granite slab.','The granite slab is below the marble tile.','The granite slab is above the marble tile.'),
  ('The paper boat is left of the rubber duck.','The rubber duck is right of the paper boat.','The rubber duck is left of the paper boat.'),
  ('The cotton towel is below the wool blanket.','The wool blanket is above the cotton towel.','The wool blanket is below the cotton towel.'),
  ('The brass bell is right of the steel chain.','The steel chain is left of the brass bell.','The steel chain is right of the brass bell.')],
 [('The porcelain jug is above the leather case.','The leather case is below the porcelain jug.','The leather case is above the porcelain jug.'),
  ('The black telescope is left of the white ladder.','The white ladder is right of the black telescope.','The white ladder is left of the black telescope.'),
  ('The golden crown is below the velvet curtain.','The velvet curtain is above the golden crown.','The velvet curtain is below the golden crown.'),
  ('The wicker basket is right of the folding screen.','The folding screen is left of the wicker basket.','The folding screen is right of the wicker basket.'),
  ('The quartz clock is above the bamboo mat.','The bamboo mat is below the quartz clock.','The bamboo mat is above the quartz clock.'),
  ('The turquoise pendant is left of the coral bracelet.','The coral bracelet is right of the turquoise pendant.','The coral bracelet is left of the turquoise pendant.'),
  ('The pewter spoon is below the ceramic saucer.','The ceramic saucer is above the pewter spoon.','The ceramic saucer is below the pewter spoon.'),
  ('The pink umbrella is right of the gray suitcase.','The gray suitcase is left of the pink umbrella.','The gray suitcase is right of the pink umbrella.')]]
GEOGRAPHY=[
 [('Paris','France'),('Rome','Italy'),('Berlin','Germany'),('Madrid','Spain'),
  ('Tokyo','Japan'),('Oslo','Norway'),('Cairo','Egypt'),('Athens','Greece')],
 [('Lisbon','Portugal'),('Vienna','Austria'),('Dublin','Ireland'),('Helsinki','Finland'),
  ('Seoul','South Korea'),('Warsaw','Poland'),('Bern','Switzerland'),('Prague','Czechia')],
 [('Stockholm','Sweden'),('Brussels','Belgium'),('Copenhagen','Denmark'),('Budapest','Hungary'),
  ('Ottawa','Canada'),('Canberra','Australia'),('Wellington','New Zealand'),('Nairobi','Kenya')]]
ADDITIONS=[
 [(2,3),(4,5),(6,2),(3,7),(5,8),(9,2),(4,8),(7,8)],
 [(11,14),(12,17),(13,19),(15,21),(16,22),(18,24),(20,23),(25,26)],
 [(31,34),(32,37),(33,39),(35,41),(36,42),(38,44),(40,43),(45,46)]]
ARMS=(('p6','pretrained',6),('r6','random',6),('p16','pretrained',16),
      ('r16','random',16),('embedding','embedding-only',16))

def relation_cases(rows):
    return [(f'{premise} {claim}',label) for premise,yes,no in rows for claim,label in ((yes,1),(no,0))]

def geo_cases(rows):
    return [(f'{city} is located in {country}.',label)
        for i,(city,country0) in enumerate(rows)
        for country,label in ((country0,1),(rows[(i+1)%len(rows)][1],0))]

def addition_cases(rows):
    sums=[a+b for a,b in rows]
    if len(set(sums))!=len(sums):raise RuntimeError('arithmetic sums must be distinct')
    return [(f'{a} plus {b} equals {answer}.',label)
        for i,(a,b) in enumerate(rows) for answer,label in ((sums[i],1),(sums[(i+1)%len(sums)],0))]

def datasets():
    return {'relation':[relation_cases(r) for r in RELATIONS],
            'geography':[geo_cases(r) for r in GEOGRAPHY],
            'arithmetic':[addition_cases(r) for r in ADDITIONS]}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    start=perf_counter()
    snapshot=Path(snapshot_download(repo_id=MODEL_ID,revision=REVISION,
        allow_patterns=['config.json','model.safetensors','LICENSE','tokenizer.json',
                        'tokenizer_config.json','vocab.json','merges.txt','special_tokens_map.json']))
    tokenizer=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
    def cases(rows):return [(tuple(tokenizer.encode(t,add_special_tokens=False)),y) for t,y in rows]
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    store=FragmentStore(root/'fragments',device='cpu',max_tokens=63)
    data=datasets()
    report={'source':store.manifest['source'],'fixtures':data,'arms':{},'status':'COMPLETED',
            'scope':'offline binary readout diagnostic, no social role assignment, no teacher or automatic admission'}
    coded={k:[cases(g) for g in groups] for k,groups in data.items()}
    for name,groups in coded.items():
        seen=set()
        for group in groups:
            tokens={x for x,_ in group}
            if len(group)!=16 or len(tokens)!=16 or sum(y for _,y in group)!=8 or tokens&seen:
                raise RuntimeError(f'{name} fixture split')
            seen.update(tokens)
        report['arms'][name]={}
    # Fit all arms and all domains before exposing any final labels.
    for arm,mode,depth in ARMS:
        enc=FrozenPrefix(store,depth,pooling='token-l2-mean-v1',mode=mode)
        for name,(train,admission,held) in coded.items():
            out=root/f'{name}-{arm}'
            spec=fit_experiment(enc,train,admission,topic=name,training_oracle='broader-train-v1',
                holdout_oracle='broader-admission-v1',output=out,conditioning='train-centered-radius-v1')
            report['arms'][name][arm]={'manifest':spec}
        del enc;gc.collect()
    for arm,mode,depth in ARMS:
        enc=FrozenPrefix(store,depth,pooling='token-l2-mean-v1',mode=mode)
        for name,(_,_,held) in coded.items():
            row=report['arms'][name][arm]
            row['final']=assess(enc,root/f'{name}-{arm}',held,row['manifest'])
        del enc;gc.collect()
    # Strong experimental signal requires perfect admission + final and a
    # strictly better final result than both matched random and embedding.
    signals=[]
    for name,arms in report['arms'].items():
        for arm,control in (('p6','r6'),('p16','r16')):
            r=arms[arm]
            if (r['manifest']['report']['admitted'] and r['final']['passed']==16
                and r['final']['reload_verified']
                and r['final']['passed']>max(arms[control]['final']['passed'],arms['embedding']['final']['passed'])):
                signals.append({'domain':name,'arm':arm})
    report['strict_pretrained_signals']=signals
    report['elapsed_seconds']=perf_counter()-start;_write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],
        'strict_pretrained_signals':signals,'arms':{
        name:{arm:{'training':v['manifest']['report']['training']['passed'],
                   'admission':v['manifest']['report']['holdout']['passed'],
                   'admitted':v['manifest']['report']['admitted'],'final':v['final']['passed'],
                   'final_cases':v['final']['cases'],'min_margin':v['final']['min_signed_margin'],
                   'mean_margin':v['final']['mean_signed_margin'],'reload_verified':v['final']['reload_verified']}
              for arm,v in variants.items()} for name,variants in report['arms'].items()}}
    print(json.dumps(summary,indent=2));return 0

if __name__=='__main__':raise SystemExit(main())
