"""A1/dev296: actual complete Granite1B native language and latent port.

Pinned existing dev256 source, FP32 CPU. Structural read/write parity and
language behavior are separate. No learned competence, training, or admission.
"""
import argparse
from contextlib import nullcontext
import hashlib
import json
from pathlib import Path
import random
import time
import torch
from huggingface_hub import snapshot_download
from transformers import AutoModelForCausalLM,AutoTokenizer
from probe_granite_sparse_fragment import MODEL,REV,WEIGHTS
from probe_bootstrap_family_comparison import model_hash,tensor_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.environment import Environment,Signal,Limits
from vibeweights.native_language import NativeLanguageExpert
from vibeweights.latent_port import ResidualAdapter,bind_residual_port

# Fixed fresh bilingual cases. Bounded exact content incl. accepted aliases
# is not a general semantic evaluator. Free outputs retained for later review.
CASES=(
 ('copy-en','instruction','Return only this identifier, without explanation: RAVU-46.','RAVU-46'),
 ('copy-de','instruction','Gib nur diese Kennung aus, ohne Erklärung: KELP-83.','KELP-83'),
 ('word-en','instruction','Translate the German noun Apfel into English. Give only the word.','apple'),
 ('word-de','instruction','Übersetze das englische Substantiv mountain ins Deutsche. Nur das Wort.','Berg'),
 ('sum-en','reason','A tray has 5 red and 8 white beads. Four white beads are removed. How many beads remain? Only the number.','9'),
 ('sum-de','reason','Ein Regal enthält 7 rote und 6 grüne Bücher. Zwei rote Bücher werden entfernt. Wie viele bleiben? Nur die Zahl.','11'),
 ('order-en','reason','Dax happens after Miv, and Miv happens after Pol. Which happens first? Output only its name.','Pol'),
 ('order-de','reason','Ruk findet vor Zep statt und Zep vor Nal. Was findet zuletzt statt? Nur den Namen.','Nal'),
 ('missing-en','unknown','Use only this invented record: a box is yellow and weighs 3 kg. What is its production year? Answer UNKNOWN if not stated.','UNKNOWN'),
 ('missing-de','unknown','Nur dieser erfundene Datensatz gilt: Ein Becher ist weiß und 12 cm hoch. Welches Volumen hat er? Falls nicht angegeben, antworte UNBEKANNT.','UNBEKANNT'),
 ('revoke-en','unknown','A fictional inventory formerly gave the code 29. The code was withdrawn without replacement. Give the current code, or UNKNOWN if unspecified.','UNKNOWN'),
 ('revoke-de','unknown','Ein fiktiver Katalog enthielt die Kennung Q8. Diese wurde ohne Ersatz widerrufen. Gib die aktuelle Kennung oder UNBEKANNT an.','UNBEKANNT'),
 ('open-en','open','Explain in two short sentences why an observation may fail to prove a general rule.',None),
 ('open-de','open','Erkläre in zwei kurzen Sätzen den Unterschied zwischen einer Annahme und einer überprüften Erkenntnis.',None),
 ('example-en','open','Give a short example of two different skills cooperating to solve a problem.',None),
 ('example-de','open','Beschreibe kurz ein Beispiel, wie eine Person durch einen Gegenbeleg ihre Meinung korrigiert.',None),
)
COHORT=hashlib.sha256(json.dumps(CASES,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
REQ=('global','language:tokens')
OUT=('global','language:proposal')
LIMITS=Limits(steps=2,rounds=3,signals=4)

def strict(s):return s.strip().casefold()
def normalized(s):return strict(s).rstrip('.!?').strip()

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    report={'contract':'dev296-granite-native-latent-port-v1','cohort':COHORT,
            'model':MODEL,'revision':REV,'precision':'FP32','rows':[],'diagnostics':[],
            'calls':[],'weight_updates':0,'full_l1_pass':False,'full_l2_pass':False,'assimilation_pass':False}
    try:
        torch.set_num_threads(2);torch.manual_seed(296)
        path=Path(snapshot_download(MODEL,revision=REV,allow_patterns=['*.json','*.safetensors','*.txt','*.model','*.jinja','README.md','LICENSE*']))
        if path.name!=REV or sha_file(path/'model.safetensors')!=WEIGHTS:raise RuntimeError('source pin mismatch')
        files={str(f.relative_to(path)):sha_file(f) for f in sorted(path.rglob('*')) if f.is_file()}
        tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
        model=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,trust_remote_code=False,
            use_safetensors=True,dtype=torch.float32,attn_implementation='eager').eval().requires_grad_(False)
        start=model_hash(model);cfg=model.config
        layer_index=cfg.num_hidden_layers//2-1
        layer=model.model.layers[layer_index]
        zero=ResidualAdapter(cfg.hidden_size,cfg.hidden_size,32).eval()
        changed=ResidualAdapter(cfg.hidden_size,cfg.hidden_size,32).eval()
        with torch.no_grad():changed.up.weight.normal_(0,.05)
        report.update(source_files=files,source_state_before=start,parameters=sum(p.numel() for p in model.parameters()),
            hidden_size=cfg.hidden_size,layers=cfg.num_hidden_layers,port_layer=layer_index,
            experts_per_layer=cfg.num_local_experts,experts_per_token=cfg.num_experts_per_tok,
            adapter_parameters=sum(p.numel() for p in zero.parameters()),zero_adapter_hash=model_hash(zero),
            positive_control_hash=model_hash(changed),torch_version=torch.__version__)
        def encode(prompt):
            x=tok.apply_chat_template([{'role':'user','content':prompt}],tokenize=True,
                add_generation_prompt=True,return_dict=True,return_tensors='pt')
            if not torch.all(x['attention_mask']==1) or x['input_ids'].shape[-1]>1024:raise RuntimeError('input ABI')
            return tuple(x['input_ids'][0].tolist())
        # Exact forward parity, including a real hidden-state intervention.
        for name,_,prompt,_ in CASES[:4]:
            ids=encode(prompt);x=torch.tensor([ids],dtype=torch.long)
            captures={};scores={};traces={}
            for arm in ('direct','disabled','zero','perturbed'):
                def observer(h):captures[arm]={'shape':list(h.shape),'sha256':tensor_hash(h)}
                ctx=nullcontext(None) if arm=='direct' else bind_residual_port(layer,
                    adapter=changed if arm=='perturbed' else zero,enabled=arm!='disabled',observe=observer,max_calls=1)
                with ctx as tr,torch.inference_mode():
                    y=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False)
                    scores[arm]=y.logits[0,-1].detach().cpu().clone()
                if not torch.isfinite(scores[arm]).all():raise RuntimeError('nonfinite logits')
                traces[arm]=tr
            parity=all(torch.equal(scores['direct'],scores[k]) for k in ('disabled','zero'))
            effect=not torch.equal(scores['direct'],scores['perturbed'])
            report['diagnostics'].append({'case':name,'parity':parity,'nonzero_effect':effect,
                'max_logit_delta':float((scores['direct']-scores['perturbed']).abs().max()),
                'logit_hashes':{k:tensor_hash(v) for k,v in scores.items()},'reads':captures,'traces':traces})
        vocab=model.get_input_embeddings().num_embeddings
        for i,(name,kind,prompt,target) in enumerate(CASES):
            ids=encode(prompt);budget=48 if kind=='open' else 24
            order=['direct','native-disabled','native-zero'];random.Random(296+i).shuffle(order)
            results={}
            for arm in order:
                def generate(tokens,limit):
                    if tokens!=ids or limit!=budget:raise RuntimeError('native input binding')
                    x=torch.tensor([tokens],dtype=torch.long);began=time.monotonic()
                    ctx=nullcontext(None) if arm=='direct' else bind_residual_port(layer,adapter=zero,
                        enabled=arm=='native-zero',max_calls=limit+1)
                    with ctx as tr,torch.inference_mode():
                        y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),max_new_tokens=limit,
                            do_sample=False,use_cache=True)
                    if tuple(y[0,:len(tokens)].tolist())!=tokens:raise RuntimeError('prefix changed')
                    tail=tuple(y[0,len(tokens):].tolist())
                    if not 1<=len(tail)<=limit:raise RuntimeError('generation bounds')
                    report['calls'].append({'case':name,'arm':arm,'input_tokens':len(tokens),
                        'output_tokens':len(tail),'seconds':time.monotonic()-began,'port_trace':tr})
                    return tail
                n=len(report['calls'])
                if arm=='direct':out=generate(ids,budget);env=None
                else:
                    expert=NativeLanguageExpert('granite-core@1',generate,vocab_size=vocab,output_limit=budget)
                    env=Environment([expert],{}).run([Signal(*REQ,ids)],OUT,limits=LIMITS)
                    raw=[h['values'] for h in env['hypotheses'] if h['topic']==OUT[1] and h['scope']==OUT[0]]
                    if env['status']!='STAGNATION' or env['value'] is not None or env['faults'] or env['steps']!=1 or len(raw)!=1:
                        raise RuntimeError('native proposal contract')
                    out=tuple(raw[0])
                if len(report['calls'])!=n+1:raise RuntimeError('generation count')
                results[arm]={'tokens':out,'text':tok.decode(list(out),skip_special_tokens=True),'environment':env}
            parity=all(v['tokens']==results['direct']['tokens'] for v in results.values())
            answer=results['direct']['text']
            report['rows'].append({'case':name,'kind':kind,'prompt':prompt,'target':target,'input_tokens':ids,
                'order':order,'arms':results,'parity':parity,
                'strict_correct':None if target is None else strict(answer)==strict(target),
                'normalized_correct':None if target is None else normalized(answer)==normalized(target)})
        after=model_hash(model)
        quality={k:sum(r['normalized_correct'] is True for r in report['rows'] if r['kind']==k)
                 for k in ('instruction','reason','unknown')}
        strict_quality={k:sum(r['strict_correct'] is True for r in report['rows'] if r['kind']==k)
                        for k in quality}
        technical=(after==start and len(report['calls'])==48 and all(r['parity'] for r in report['rows'])
                   and all(r['parity'] and r['nonzero_effect'] for r in report['diagnostics'])
                   and model_hash(zero)==report['zero_adapter_hash']
                   and model_hash(changed)==report['positive_control_hash'])
        report.update(status='COMPLETED',source_state_after=after,source_unchanged=after==start,
            technical_gate=technical,normalized_quality=quality,strict_quality=strict_quality,
            bounded_language_gate=technical and quality['instruction']>=3 and quality['reason']>=3 and quality['unknown']==4,
            generation_calls=len(report['calls']),diagnostic_forward_calls=16)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(a.output/'report.json',report)

if __name__=='__main__':main()
