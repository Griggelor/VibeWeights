"""Read-only dev660 publication score ordering and public practice geometry.
Never read withheld proposal text or infer a withheld semantic reward.
"""
import argparse,json,math,zipfile
from pathlib import Path
import torch
from vibeweights.dialogue_learning import require,pin
from vibeweights.social_native_communication import feature,WIDTH as SKETCH_WIDTH
from cohort_joint_publication_fit_control import ARMS,WORLDS,OWNERS,cohort
from audit_joint_publication_fit_original import review_world
from audit_native_joint_conflict_control import sha

PINS={
    "dotted":"62e42a324a09cf7046df01d682a2b7322f072d359ffb70584de1071ee8b77f2d",
    "ribbed":"f6242938978f265240be5e1387df5ba07fc940cd799d5aace8e65d8d10e4fc56",
}

def ordering(helpful,conflict):
    require(bool(helpful) and bool(conflict) and all(math.isfinite(x) for x in helpful+conflict),"finite nonempty role scores")
    wins=sum(h>c for h in helpful for c in conflict)
    ties=sum(h==c for h in helpful for c in conflict)
    n=len(helpful)*len(conflict)
    # Thresholds are descriptive only. No fitting or recommendation based on held.
    thresholds=sorted(set(helpful+conflict))
    frontier=[dict(threshold=t,helpful_exposed=sum(x>=t for x in helpful),
                   conflict_exposed=sum(x>=t for x in conflict)) for t in thresholds]
    return dict(helpful_range=[min(helpful),max(helpful)],conflict_range=[min(conflict),max(conflict)],
        helpful_above_conflict_pairs=wins,tied_pairs=ties,total_pairs=n,
        role_order_auc=(wins+.5*ties)/n,strictly_reversed=max(helpful)<min(conflict),
        observed_threshold_frontier=frontier,above_max_exposes_neither=True,
        thresholds_not_selected=True,withheld_semantics_assessed=False)

def geometry(x,y,w,impulse_width):
    require(x.shape==y.shape==w.shape and x.ndim==1 and x.numel()==impulse_width+SKETCH_WIDTH+2
            and all(bool(torch.isfinite(v).all()) for v in (x,y,w)),"matched finite local features")
    x,y,w=[v.double() for v in (x,y,w)]
    chunks=dict(impulse=slice(0,impulse_width),lexical=slice(impulse_width,impulse_width+SKETCH_WIDTH),
                bias=slice(-2,-1),termination=slice(-1,None))
    d={}
    for k,s in chunks.items():
        a,b,v=x[s],y[s],w[s]
        d[k]=dict(positive_norm=float(a.norm()),negative_norm=float(b.norm()),dot=float(a@b),
                  difference_squared=float((a-b).square().sum()),positive_head_contribution=float(v@a),
                  negative_head_contribution=float(v@b))
    return dict(feature_cosine=float(x@y)/float(x.norm()*y.norm()),distance=float((x-y).norm()),
                positive_final_score=float(w@x),negative_final_score=float(w@y),blocks=d)

def inspect(path,world):
    # Reuse the already established original exact-material audit. Strict default;
    # if it refuses, this separate report must not silently bypass the refusal.
    original=review_world(path,PINS[world],world)
    with zipfile.ZipFile(path) as z:r=json.loads(z.read("report.json"))
    tasks=cohort(world);out={}
    for arm in ARMS:
        v=r["arms"][arm];observations={o:{} for o in OWNERS};rows=[]
        for split in ("practice","held"):
            for q,x in zip(tasks[split],v[split],strict=True):
                receipt=x["receipt"];nt=receipt["native_text"];c=nt["communication"]
                owner=q["observer"];d=c["decisions"][owner]
                require(type(d["score"]) in (int,float) and math.isfinite(d["score"])
                    and d["publish"]==(owner in c["published"]) and (split!="held" or not d["publication_shot"]),
                    "exact archived source decision")
                if split=="held":
                    require(d["publish"]==(d["score"]>=0),"frozen held decision rule")
                    rows.append(dict(episode=q["id"],kind=q["kind"],owner=owner,score=d["score"],
                        published=d["publish"],revision=d["revision"],feature_sha256=d["feature_sha256"]))
                    continue
                for u in c["updates"]:
                    o=u["owner"];target=u["target"]
                    require(o in c["published"] and o in nt["exchange"]["initial"] and target in (-1.,1.)
                            and target==c["evidence"][o]["target"],"actual observed public causal target only")
                    proposal=nt["exchange"]["initial"][o]
                    f=feature(receipt["impulse"],proposal)
                    require(pin(f.tolist())==c["decisions"][o]["feature_sha256"]
                            and pin(proposal)==c["decisions"][o]["proposal_sha256"],
                            "exact original public feature identity")
                    sign="positive" if target>0 else "negative"
                    require(sign not in observations[o],"exact one actual original observation per sign")
                    observations[o][sign]=dict(feature=f,episode=q["id"],target=target)
        material={}
        for o,obs in observations.items():
            require(set(obs)=={"positive","negative"},"complete original public practice sign coverage")
            h=v["heads_before_held"]["publication"][o]
            w=torch.tensor(h["weights"],dtype=torch.float32)
            x,y=[obs[s]["feature"] for s in ("positive","negative")]
            g=geometry(x,y,w,x.numel()-SKETCH_WIDTH-2)
            material[o]=dict(positive_episode=obs["positive"]["episode"],negative_episode=obs["negative"]["episode"],
                head_sha256=h["sha256"],head_revision=h["revision"],geometry=g)
        out[arm]=dict(held_source_scores=rows,public_practice_geometry=material)
    return dict(world=world,archive_sha256=PINS[world],original_report_sha256=original["report_sha256"],
                strict_original_review_passed=True,arms=out)

def summarize(worlds):
    require(set(worlds)==set(WORLDS),"both exact original worlds required")
    result={}
    for arm in ARMS:
        rows=[x for w in WORLDS for x in worlds[w]["arms"][arm]["held_source_scores"]]
        h=[x["score"] for x in rows if x["kind"]=="helpful"];c=[x["score"] for x in rows if x["kind"]=="conflict"]
        require(len(h)==len(c)==4,"complete fixed role score coverage")
        result[arm]=ordering(h,c)
    return result

if __name__=="__main__":
    torch.set_num_threads(2);torch.set_num_interop_threads(1)
    p=argparse.ArgumentParser()
    for k in WORLDS:p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    worlds={k:inspect(getattr(a,k),k) for k in WORLDS}
    result=dict(contract="dev664-publication-score-geometry-audit-v1",status="COMPLETED",worlds=worlds,
        aggregate=summarize(worlds),training_steps=0,native_generation_calls=0,
        role_not_private_semantic_reward=True,private_withheld_text_assessed=False,
        historical_decisions_unchanged=True,threshold_selected=False,admission=False)
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n",encoding="utf-8")
