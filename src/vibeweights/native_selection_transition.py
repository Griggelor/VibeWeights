"""Trusted-host budget authorization of an already evidenced native transition.

Companion to evaluate_native_selection. This does not select a candidate,
change the existing evolutionary gates, call a verifier, or load weights.
It checks the projected *production* owned CPU weight payload before
committing the existing logical selection event. Physical preparation
remains explicit and can fail independently (e.g. unavailable material).
Exclusive idle host ownership is required; no physical peak claim.
"""
import json

from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash
from .social_learning import SocialPopulation
from .social_selection import _source,apply_selection,CONTRACT,STATES,ARCHIVED,ACTIVE,IMPORTANT
from .native_selection_budget import _provider
from .native_resources import plan_native_resources
from .native_work_budget import normalize as work_limits,check as check_work
from .native_buffer_budget import normalize as buffer_limits,check as check_buffers
from .graph_native_core import GraphNativeCore,CONTINUAL_KIND


def require(ok,why):
    if not ok:raise ContractError(why)


def authorize_native_transition(pop,session,report_id,*,expected_revision,weight_budget_bytes):
    """Apply one exact bounded selection report, without native allocation.

    The report must come from actual matched, frozen, guarded interventions.
    Recompute guard evidence from the exact evaluated owner sets. For
    reactivation, also revalidate the archived continual qualification.
    The existing apply_selection transaction rechecks the exact source
    and revision. A cap refusal changes neither journal nor residency.
    The returned logical state must be followed by explicit preparation;
    until then resident bytes may differ from the projected requirement.
    """
    identifier(session);identifier(report_id)
    require(type(pop) is SocialPopulation and not pop.db.in_transaction and
        pop.reference_abi=="signed-binary-multiport-v1" and pop.experimental_policy=="blind-fragment-v1" and
        pop.credit_policy=="isolated-activation-v2" and pop.output_width==3,
        "native transition managed additive population")
    require(type(expected_revision) is int and expected_revision>=0 and type(weight_budget_bytes) is int and
        0<=weight_budget_bytes<2**63,"native transition revision/weight cap")
    db=pop.db;source=_source(pop,session)
    require(db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='social_selection_reports_v1'").fetchone()
        is not None,"native transition missing evidence")
    row=db.execute("SELECT report FROM social_selection_reports_v1 WHERE session=? AND id=?",(session,report_id)).fetchone()
    require(row is not None,"native transition missing report")
    try:
        report=json.loads(row[0])
        require(_hash(report)==report_id and report["contract"]==CONTRACT and report["session"]==session and
            report["source"]==source and report["artifact_sha256"]==pop.identities.get(report["owner"]) and
            (source["residency"] or {}).get("revision",0)==expected_revision,"native transition stale evidence")
        require(report["old"] in STATES and report["proposed"] in STATES and report["old"]!=report["proposed"],
            "native transition no transition")
        require("native_budgets" in report and set(report["native_budgets"])=={"work","buffers"},
            "native transition requires guarded evidence")
        work=work_limits(report["native_budgets"]["work"]);buffers=buffer_limits(report["native_budgets"]["buffers"])
        require(type(report["pairs"]) is list and 8<=len(report["pairs"])<=128,"native transition evidence bound")
        owner=report["owner"]
        for pair in report["pairs"]:
            for arm,mode in (("included","include"),("excluded","exclude")):
                evidence=pair[arm];r=evidence["receipt"]
                owners=sorted(r.get("evaluated_members",r["members"]))
                require(evidence["source"]==source and _hash(r)==evidence["sha256"] and r["session"]==session and
                    r["selection_intervention"]==[owner,mode] and not r["updates"] and not r["shot_ids"] and
                    len(owners)==r["core_calls"] and r["native_work_budget"]==check_work(pop,r["payload"],owners,work) and
                    r["native_buffer_budget"]==check_buffers(pop,r["payload"],owners,buffers),
                    "native transition actual guarded evidence")
            a,b=(pair[k]["receipt"] for k in ("included","excluded"))
            require(all(a[k]==b[k] for k in ("episode","impulse","payload","oracle_id")),
                "native transition matched evidence")
    except ContractError:raise
    except (ValueError,TypeError,KeyError,IndexError) as e:raise ContractError("native transition evidence schema") from e

    providers={k:_provider(c) for k,c in pop.cores.items()}
    require(len({id(p[0]) for p in providers.values()})==len(providers) and
        all(str(p[0].device)=="cpu" for p in providers.values()),"native transition independent CPU providers")
    plan=plan_native_resources(pop,session)
    archived=set((source["residency"] or {}).get("archived",[]))
    important=set((source["residency"] or {}).get("important",[]))
    old=ARCHIVED if owner in archived else IMPORTANT if owner in important else ACTIVE
    require(old==report["old"] and not plan["unmanaged"] and set(plan["devices"])=={"cpu"} and plan["source"]==source,
        "native transition source/device")
    resident={k:p[2]() for k,p in providers.items()}
    require(all(resident[k]==(0 if k in archived else p[1]) for k,p in providers.items()),
        "native transition explicit retained preparation")
    after=set(archived)
    if report["proposed"]==ARCHIVED:after.add(owner)
    else:after.discard(owner)
    required=sum(p[1] for k,p in providers.items() if k not in after)
    require(required<=weight_budget_bytes,"native transition projected weight budget exceeded")
    if owner in archived and owner not in after:
        c=pop.cores[owner]
        if type(c) is GraphNativeCore and c.kind==CONTINUAL_KIND:
            from .graph_native_qualification import read_qualification
            read_qualification(pop._cooperation,session,c)
    # No load or trim here. The old logical API remains available for
    # legacy callers; this new bounded authorization is opt-in.
    state=apply_selection(pop,session,report_id,expected_revision=expected_revision)
    require(set(state["archived"])==after and state["revision"]==expected_revision+1,
        "native transition resulting state")
    return {"contract":"bounded-native-selection-transition-v1","report_id":report_id,
        "state":state,"weight_budget_bytes":weight_budget_bytes,"projected_required_bytes":required,
        "resident_before_bytes":sum(resident.values()),"requires_prepare":after!=archived,
        "scope":"logical authorization only; explicit physical preparation still required"}
