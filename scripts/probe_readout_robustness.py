"""dev57: isolate real fragment readout generalization, independent of social heads."""
import argparse
import gc
import json
from pathlib import Path
from time import perf_counter
import torch
from safetensors.torch import load_file
from vibeweights.qwen3_fragments import MODEL_ID, REVISION, extract, FragmentStore, _write
from vibeweights.fragment_adapters import FrozenPrefix, FragmentCompetence, fit_experiment, _evaluate
from vibeweights.factory import digest
from probe_real_fragment_social import ARMS, SENT_USAGE, FORM_USAGE
from probe_latent_global_impulse import HELD_SENT, HELD_FORM, DEPTH_HELD_SENT, DEPTH_HELD_FORM, REPLAY_HELD_SENT, REPLAY_HELD_FORM
from latent_growth_trial import GROWTH_TEXTS
from latent_peer_credit_trial import CREDIT_TEXTS
from probe_latent_rank import FINAL_TEXTS as RANK_TEXTS
from probe_nonlinear_heads import FINAL_TEXTS as NONLINEAR_TEXTS
from peer_credit_replication_fixtures import REPLICATION_TEXTS
import probe_inner_learning as prior

# Equal-count novel expansion sets: ordinary vs syntactically diverse/challenging.
ORDINARY=[
 [('The basket of peaches was delicious.',1),('The basket of peaches was rotten.',0),
  ('The scenery along the canal was spectacular.',1),('The scenery along the canal was dreary.',0),
  ('The curator gave an inspiring lecture.',1),('The curator gave a tedious lecture.',0),
  ('The bicycle repair was excellent.',1),('The bicycle repair was disgraceful.',0),
  ('The wool blanket is wonderfully soft.',1),('The wool blanket is scratchy and unpleasant.',0),
  ('The exhibition exceeded my hopes.',1),('The exhibition was a terrible letdown.',0),
  ('The baker greeted us cheerfully.',1),('The baker was rude and hostile.',0),
  ('The new kettle works perfectly.',1),('The new kettle is a useless waste of money.',0)],
 [('When does the workshop begin?',1),('The workshop begins at nine.',0),
  ('Where is the laundry room?',1),('The laundry room is downstairs.',0),
  ('Who collected the painted signs?',1),('The volunteer collected the painted signs.',0),
  ('Can we take the tram?',1),('We took the tram.',0),
  ('Did you fill the watering can?',1),('I filled the watering can.',0),
  ('Has the clock stopped?',1),('The clock has stopped.',0),
  ('Is the courtyard open?',1),('The courtyard is open.',0),
  ('Which pen belongs to you?',1),('The black pen belongs to me.',0)]]
DIVERSE=[
 [('I expected to dislike the concert but thoroughly enjoyed it.',1),
  ('I expected to enjoy the concert but absolutely hated it.',0),
  ('The meal was not bad at all; I would gladly return.',1),
  ('The meal was not good at all; I would never return.',0),
  ('Despite the long queue, the visit was well worth it.',1),
  ('Despite the cheerful decor, the visit was a complete waste.',0),
  ('The replacement is far better than the broken original.',1),
  ('The replacement is even worse than the broken original.',0),
  ('No complaints from me: everything went smoothly.',1),
  ('Nothing went smoothly; I regret choosing this service.',0),
  ('The room was small, yet I loved staying there.',1),
  ('The room was spacious, yet I hated staying there.',0),
  ('A genuine bargain, even without the discount.',1),
  ('A dreadful purchase, even with the discount.',0),
  ('I cannot praise the helpful crew enough.',1),
  ('I cannot recommend the unhelpful crew to anyone.',0)],
 [('Where are the spare towels',1),('The spare towels are in the cupboard',0),
  ('Can the ferry carry bicycles',1),('The ferry can carry bicycles',0),
  ('Have the painters arrived',1),('The painters have arrived',0),
  ('Which route should we follow',1),('We should follow the coastal route',0),
  ('Why did the power go out',1),('I know why the power went out.',0),
  ('Who repaired the stove',1),('I know who repaired the stove.',0),
  ('Do you remember where the old well is',1),('I remember where the old well is.',0),
  ('Would a smaller cabinet fit',1),('A smaller cabinet would fit',0)]]
CLEAN=[
 [('The flute recital was extraordinarily beautiful.',1),('The flute recital was unbearably awful.',0),
  ('The accommodation was wonderfully comfortable.',1),('The accommodation was filthy and uncomfortable.',0),
  ('The apricot tart was superb.',1),('The apricot tart was disgusting.',0),
  ('The calligraphy lesson was deeply rewarding.',1),('The calligraphy lesson was utterly frustrating.',0),
  ('The tailor welcomed me with exceptional kindness.',1),('The tailor treated me with shocking disrespect.',0),
  ('The evening river walk was a delight.',1),('The evening river walk was a dreadful experience.',0)],
 [('Where did the tram stop?',1),('The tram stopped by the bridge.',0),
  ('Who painted the wooden bench?',1),('The gardener painted the wooden bench.',0),
  ('Can we use the side entrance?',1),('We can use the side entrance.',0),
  ('Has the postman delivered the parcel?',1),('The postman delivered the parcel.',0),
  ('Which path reaches the lighthouse?',1),('The eastern path reaches the lighthouse.',0),
  ('Is the sewing machine plugged in?',1),('The sewing machine is plugged in.',0)]]
CHALLENGE=[
 [('The first few minutes were dull, but I loved the rest.',1),
  ('The first few minutes were enjoyable, but I hated the rest.',0),
  ('I had feared a disaster; instead the result was excellent.',1),
  ('I had hoped for excellence; instead the result was disastrous.',0),
  ('Not a single thing went wrong on this wonderful trip.',1),
  ('Not a single thing went right on this dreadful trip.',0),
  ('Although the ticket was costly, the show was worth every penny.',1),
  ('Although the ticket was cheap, the show was a waste of money.',0),
  ('I would gladly choose this modest guesthouse again.',1),
  ('I would never choose this luxurious guesthouse again.',0),
  ('My only regret is that the delightful holiday ended so soon.',1),
  ('My only relief is that the miserable holiday ended so soon.',0)],
 [('Where did the gardener leave the spade',1),('The gardener left the spade by the shed',0),
  ('Could we reserve a corner table',1),('We could reserve a corner table',0),
  ('Has the locksmith cut the new key',1),('The locksmith has cut the new key',0),
  ('Which of these notebooks belongs to Ada',1),('I know which of these notebooks belongs to Ada.',0),
  ('Who made the ceramic jug',1),('She told me who made the ceramic jug.',0),
  ('Do you know when the bakery closes',1),('I know when the bakery closes.',0)]]
ARMS_READOUT=(
 ('original','pretrained','original'),('ordinary-expanded','pretrained','ordinary'),
 ('diverse-expanded','pretrained','diverse'),('diverse-random','random','diverse'),
 ('diverse-embedding','embedding-only','diverse'))


def assess(encoder,root,cases,spec):
    # The unadmitted controls are evaluated offline only, never activated
    # through the admitted runtime. Verify published tensor integrity first.
    path=root/'adapter.safetensors'
    if digest(path)!=spec['adapter_sha256']:raise RuntimeError('readout artifact changed')
    tensors=load_file(str(path))
    x=torch.stack([encoder.features(t) for t,_ in cases])
    y=torch.tensor([v for _,v in cases])
    result=_evaluate(x,y,tensors['w'],tensors['b'])
    signed=[(2*label-1)*score for label,score in zip(result['expected'],result['scores'])]
    result['min_signed_margin']=min(signed)
    result['mean_signed_margin']=sum(signed)/len(signed)
    if spec['report']['admitted']:
        admitted=FragmentCompetence(encoder,root)
        actual=[admitted.predict(spec['topic'],t) for t,_ in cases]
        if actual!=result['predictions']:raise RuntimeError('readout reload parity')
        result['reload_verified']=True
    else:result['reload_verified']=False
    return result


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
    known=[
        SENT_USAGE+prior.NEW_SENT+prior.USAGE_HOLDOUT+prior.FINAL_SENT+prior.GROWTH_SENT+prior.COORD_SENT+prior.DEFERENCE_SENT+prior.SHOT_SENT+prior.HELD+prior.BROAD_HELD+prior.CROSS_HELD+prior.GROWTH_INNER_SENT+prior.ALL_GROWTH_SENT+HELD_SENT+DEPTH_HELD_SENT+REPLAY_HELD_SENT+prior.FINAL_TASK_SENT+prior.LATENT_FINAL_SENT,
        FORM_USAGE+prior.NEW_FORM+prior.FINAL_FORM+prior.GROWTH_FORM+prior.COORD_FORM+prior.DEFERENCE_FORM+prior.SHOT_FORM+prior.CONFLICT_FORM+prior.GROWTH_INNER_FORM+prior.ALL_GROWTH_FORM+HELD_FORM+DEPTH_HELD_FORM+REPLAY_HELD_FORM+prior.FINAL_TASK_FORM+prior.LATENT_FINAL_FORM]
    report={'source':store.manifest['source'],'scope':'offline matched readout robustness; no social heads, no new production admissions',
            'training_expansion':{'ordinary':ORDINARY,'diverse':DIVERSE},'holdout':{'clean':CLEAN,'challenge':CHALLENGE},
            'arms':{},'status':'COMPLETED'}
    for i,(name,depth,pooling,train_text,admission_text) in enumerate(ARMS):
        t,a=cases(train_text),cases(admission_text)
        seen=known[i]+GROWTH_TEXTS[i]+CREDIT_TEXTS[i]+RANK_TEXTS[i]+NONLINEAR_TEXTS[i]+REPLICATION_TEXTS[i]
        novel=[cases(v[i]) for v in (ORDINARY,DIVERSE,CLEAN,CHALLENGE)]
        previous={x for x,_ in t+a+cases(seen)}
        for group in novel:
            tokens={x for x,_ in group}
            if len(tokens)!=len(group) or tokens&previous:raise RuntimeError(f'{name} novel fixture overlap')
            previous.update(tokens)
        ordinary,diverse,clean,challenge=novel
        if len(ordinary)!=len(diverse) or sum(y for _,y in ordinary)!=sum(y for _,y in diverse):
            raise RuntimeError('matched expansion imbalance')
        plans={'original':t,'ordinary':t+ordinary,'diverse':t+diverse}
        report['arms'][name]={}
        # Fit/admit every arm before evaluating either final test suite.
        for arm,mode,plan in ARMS_READOUT:
            enc=FrozenPrefix(store,depth,pooling=pooling,mode=mode)
            out=root/f'{name}-{arm}'
            spec=fit_experiment(enc,plans[plan],a,topic=name,training_oracle='readout-train-v1',
                holdout_oracle='readout-admission-v1',output=out,conditioning='train-centered-radius-v1')
            report['arms'][name][arm]={'manifest':spec}
            del enc;gc.collect()
        for arm,mode,plan in ARMS_READOUT:
            enc=FrozenPrefix(store,depth,pooling=pooling,mode=mode)
            row=report['arms'][name][arm]
            out=root/f'{name}-{arm}'
            row['clean']=assess(enc,out,clean,row['manifest'])
            row['challenge']=assess(enc,out,challenge,row['manifest'])
            del enc;gc.collect()
    report['elapsed_seconds']=perf_counter()-start;_write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],'arms':{
        name:{arm:{'training':v['manifest']['report']['training']['passed'],
                   'training_cases':v['manifest']['report']['training']['cases'],
                   'admission':v['manifest']['report']['holdout']['passed'],
                   'admission_cases':v['manifest']['report']['holdout']['cases'],
                   'admitted':v['manifest']['report']['admitted'],
                   'clean':v['clean']['passed'],'challenge':v['challenge']['passed'],
                   'clean_cases':v['clean']['cases'],'challenge_cases':v['challenge']['cases'],
                   'challenge_min_margin':v['challenge']['min_signed_margin'],
                   'challenge_mean_margin':v['challenge']['mean_signed_margin'],
                   'reload_verified':v['clean']['reload_verified'] and v['challenge']['reload_verified']}
              for arm,v in variants.items()} for name,variants in report['arms'].items()}}
    print(json.dumps(summary,indent=2));return 0


if __name__=='__main__':raise SystemExit(main())
