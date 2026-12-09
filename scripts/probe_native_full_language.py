"""Actual frozen full-model token boundary: direct vs native Environment.

Fixed new synthetic bilingual tasks. The model receives no labels or oracle
results. Exact token parity, bounded quality, and release are separate.
Open prose is retained but not scored as semantic correctness.
"""
import argparse
import hashlib
import json
import random
import time
from pathlib import Path
import torch
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer, AutoModelForCausalLM
from probe_behavioral_teacher_relevance import MODELS
from probe_bootstrap_family_comparison import model_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.environment import Environment, Signal, Limits
from vibeweights.native_language import NativeLanguageExpert

REQ=('global','language:tokens')
OUT=('global','language:proposal')
# Fixed prior to model results. Explicit response constraints for independent
# exact normalized text checking, not an unrestricted language benchmark.
CASES=(
 ('copy-en','instruction','Output only this code exactly: VELK-73.','VELK-73'),
 ('copy-de','instruction','Gib ausschließlich diesen Code unverändert aus: MORK-28.','MORK-28'),
 ('translate-en','instruction','Translate the German word Fenster into English. Answer with only the English noun.','window'),
 ('translate-de','instruction','Übersetze das englische Wort bridge ins Deutsche. Antworte nur mit dem deutschen Substantiv ohne Artikel.','Brücke'),
 ('count-en','reason','A box contains 6 blue and 4 green counters. Two blue counters are removed. How many counters remain? Output only the integer.','8'),
 ('count-de','reason','Ein Korb enthält 9 rote und 5 gelbe Kugeln. Drei gelbe werden entfernt. Wie viele bleiben? Nur die ganze Zahl.','11'),
 ('order-en','reason','In a fictional schedule, Wex occurs before Nul and Nul before Zim. Which occurs earliest? Output only its name.','Wex'),
 ('order-de','reason','Im fiktiven Ablauf kommt Tov nach Gek und Gek nach Ril. Was kommt zuerst? Nur den Namen ausgeben.','Ril'),
 ('unknown-en','unknown','Use only this record: a fictional device is green and has mass 7 kg. What is its serial number? If not stated, answer only UNKNOWN.','UNKNOWN'),
 ('unknown-de','unknown','Nur dieser Datensatz gilt: Ein fiktives Gerät ist blau und 40 cm breit. Welches Baujahr hat es? Falls nicht angegeben, antworte nur UNBEKANNT.','UNBEKANNT'),
 ('correct-en','unknown','Fictional registry: the old room number was 71. It was withdrawn without replacement. What is the current room number? Answer only UNKNOWN if unspecified.','UNKNOWN'),
 ('correct-de','unknown','Fiktives Register: Die frühere Kennung K12 wurde ersatzlos zurückgezogen. Wie lautet die aktuelle Kennung? Wenn nicht angegeben, nur UNBEKANNT.','UNBEKANNT'),
 ('prose-en','open','In two short sentences, explain why a list of observations is not by itself a causal explanation.',None),
 ('prose-de','open','Erkläre in zwei kurzen Sätzen, warum sich häufige Nutzung und Wahrheit unterscheiden.',None),
 ('example-en','open','Write a short example in which two people correct a mistaken assumption by checking evidence.',None),
 ('example-de','open','Formuliere ein kurzes Beispiel dafür, wie zwei unterschiedliche Fähigkeiten bei einer Aufgabe zusammenwirken.',None),
)
COHORT=hashlib.sha256(json.dumps(CASES,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
LIMITS=Limits(steps=2,rounds=3,signals=4)


def normalized(text):
    return text.strip().casefold()


def main():
    a=argparse.ArgumentParser()
    a.add_argument('--model',choices=('qwen-small','qwen-larger'),required=True)
    a.add_argument('--output',type=Path,required=True)
    args=a.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    report={'contract':'dev292-native-full-language-v1','cohort':COHORT,
            'profile':args.model,'promotion':False,'weight_updates':0,
            'full_l1_pass':False,'full_dl1_pass':False,'rows':[]}
    calls=[]
    try:
        torch.set_num_threads(2);torch.manual_seed(292)
        mid,rev,pins=MODELS[args.model]
        path=Path(snapshot_download(mid,revision=rev,allow_patterns=[
            '*.json','*.safetensors','*.txt','*.model','*.jinja','README.md','LICENSE*']))
        if path.name!=rev:raise RuntimeError('source revision mismatch')
        files={str(f.relative_to(path)):sha_file(f) for f in sorted(path.rglob('*')) if f.is_file()}
        if {k:v for k,v in files.items() if k.endswith('.safetensors')}!=pins:
            raise RuntimeError('source weight file pin mismatch')
        tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
        model=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,trust_remote_code=False,
            use_safetensors=True,dtype=torch.float32,attn_implementation='eager').eval().requires_grad_(False)
        vocab=model.get_input_embeddings().num_embeddings
        start_hash=model_hash(model)
        report.update(model_id=mid,revision=rev,source_files=files,source_state_before=start_hash,
                      parameter_count=sum(p.numel() for p in model.parameters()),vocab_size=vocab,
                      torch_version=torch.__version__,precision='FP32')
        def decode(tokens):
            return tok.decode(list(tokens),skip_special_tokens=True)
        for i,(name,kind,prompt,target) in enumerate(CASES):
            encoded=tok.apply_chat_template([{'role':'user','content':prompt}],tokenize=True,
                add_generation_prompt=True,return_dict=True,return_tensors='pt',enable_thinking=False)
            ids=tuple(encoded['input_ids'][0].tolist())
            if not 1<=len(ids)<=1024 or not torch.all(encoded['attention_mask']==1):
                raise RuntimeError('input ABI mismatch')
            budget=48 if kind=='open' else 24
            def generate(tokens,limit):
                if tokens!=ids or limit!=budget:raise RuntimeError('native invocation mismatch')
                x=torch.tensor([tokens],dtype=torch.long)
                began=time.monotonic()
                with torch.inference_mode():
                    y=model.generate(input_ids=x,attention_mask=torch.ones_like(x),max_new_tokens=limit,
                                     do_sample=False,use_cache=True)
                if tuple(y[0,:len(tokens)].tolist())!=tokens:raise RuntimeError('prefix changed')
                tail=tuple(y[0,len(tokens):].tolist())
                if not 1<=len(tail)<=limit:raise RuntimeError('generation token budget')
                calls.append({'case':name,'arm':arm,'input_tokens':len(tokens),'output_tokens':len(tail),
                              'seconds':time.monotonic()-began})
                return tail
            order=['direct','native'] if target is None else ['direct','native','verified']
            random.Random(292+i).shuffle(order)
            results={}
            for arm in order:
                before=len(calls)
                if arm=='direct':
                    out=generate(ids,budget)
                    results[arm]={'tokens':out,'text':decode(out)}
                else:
                    expert=NativeLanguageExpert('full-language@1',generate,vocab_size=vocab,output_limit=budget)
                    # Oracle checks an already produced proposal, never contributes tokens.
                    validators={} if arm=='native' else {OUT:lambda _,v:normalized(decode(v))==normalized(target)}
                    env=Environment([expert],validators).run([Signal(*REQ,ids)],OUT,limits=LIMITS)
                    raw=[h['values'] for h in env['hypotheses'] if h['topic']==OUT[1] and h['scope']==OUT[0]]
                    if env['faults'] or env['steps']!=1 or len(raw)!=1:
                        raise RuntimeError('native execution contract')
                    out=tuple(raw[0])
                    correct=target is not None and normalized(decode(out))==normalized(target)
                    expected_status='OK' if arm=='verified' and correct else 'STAGNATION'
                    if env['status']!=expected_status or env['value']!=(list(out) if expected_status=='OK' else None):
                        raise RuntimeError('independent release mismatch')
                    results[arm]={'tokens':out,'text':decode(out),'environment':env}
                if len(calls)!=before+1:raise RuntimeError('actual generation count mismatch')
            equal=all(v['tokens']==results['direct']['tokens'] for v in results.values())
            report['rows'].append({'id':name,'kind':kind,'prompt':prompt,'target':target,'input_tokens':ids,
                'budget':budget,'order':order,'arms':results,'exact_token_parity':equal,
                'bounded_correct':None if target is None else normalized(results['native']['text'])==normalized(target)})
        after=model_hash(model)
        quality={k:sum(r['bounded_correct'] is True for r in report['rows'] if r['kind']==k)
                 for k in ('instruction','reason','unknown')}
        parity=sum(r['exact_token_parity'] for r in report['rows'])
        unchanged=after==start_hash
        report.update(status='COMPLETED',source_state_after=after,source_unchanged=unchanged,
            exact_token_parity=parity,quality=quality,
            transport_gate=parity==16 and unchanged and len(calls)==44,
            bounded_language_gate=parity==16 and unchanged and len(calls)==44
                and quality['instruction']>=3 and quality['reason']>=3 and quality['unknown']==4)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:
        report['generation_calls']=len(calls);report['calls']=calls
        dump(args.output/'report.json',report)


if __name__=='__main__':
    main()
