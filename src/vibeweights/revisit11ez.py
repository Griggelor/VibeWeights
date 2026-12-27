"""Reopen reviewed lessons on a disposable branch. The parent stays immutable."""
from dataclasses import dataclass, replace

from .demand11eo import Need, Workshop
from .experts11el import Council
from .value11ev import Offer, Returns, allocate


@dataclass(frozen=True, slots=True)
class Revisit:
    parent: str
    reviews: str
    branch: Workshop
    offers: tuple


def reopen(model, model_pin, journal, review_pin, *, delay, price):
    """EV format: one purchase per distinct row, with the original source.

    Rebuild the chain from the retained prefix. A rejected row is masked by
    omission on a copy, never by recording a revision in a teacher's name.
    """
    if type(delay) is not int or delay < 1 or type(price) is not int or price < 1:
        raise ValueError('invalid review terms')
    parent = Council.unpack(model,model_pin)
    state = Returns.unpack(journal,review_pin)
    history = parent.school.history
    lessons = state.lessons()
    start = len(history) - len(lessons)
    teachers = tuple(s for s in parent.school.sources if s != 'local')
    if (start<0 or state.scope != parent.school.scope or len(teachers)!=2
            or any(t!='local' for _,t,_,_,_ in history[:start])):
        raise ValueError('unbound original')
    base = replace(parent.school,history=history[:start])
    branch = Workshop(Council.from_school(base))
    if branch.council.wiring!=parent.wiring:
        raise ValueError('unexpected wiring')
    seen = {(w,q) for w,_,q,_,_ in base.history}
    withheld = {}
    keep = list(base.history)
    for (trial, owner, channel, mark), row in zip(lessons,history[start:],strict=True):
        w,s,q,v,term = row
        if (trial.before!=branch.pin or (trial.world,owner,trial.cue)!=(w,s,q)
                or s not in teachers or (w,q) in seen or v!=1 or term is None):
            raise ValueError('ambiguous attribution')
        seen.add((w,q))
        branch = branch.revise(trial.before,state.scope,w,s,q,v,term)
        if branch.pin!=trial.after:
            raise ValueError('changed lesson')
        if mark and mark.wrong and state.completed-trial.epoch>=delay:
            other, = (t for t in teachers if t!=s)
            withheld[w,q] = other, channel, mark.wrong
        else:
            keep.append(row)
    if branch.pin!=model_pin:
        raise ValueError('parent mismatch')
    copy = Workshop(Council.from_school(replace(base,history=tuple(keep))))
    offers = tuple(Offer(Need(copy.pin,w,q,n),s,c,price)
                   for (w,q),(s,c,n) in sorted(withheld.items()))
    return Revisit(model_pin,review_pin,copy,offers)


def choose(view, journal, budget, *, random_order=None):
    """Return a plan without invoking any teacher. EV channels are historical."""
    state = Returns.unpack(journal,view.reviews)
    if random_order is not None:
        if type(budget) is not int or budget<0:
            raise ValueError('bad budget')
        pool = list(view.offers)
        random_order.shuffle(pool)
        return tuple(pool[:budget//pool[0].price]) if pool else ()
    # Estimate only the new source's reliability. Past observed use provides
    # the row-specific demand. The experiment has one price per repeat.
    worlds = view.branch.council.school.router.labels
    quality = state.estimate({w:1/len(worlds) for w in worlds}, split=False, memory='shared')
    return allocate(view.offers,budget,lambda item:item.need.count*quality(item),
                    snapshot=view.branch.pin,ratio=True)


def teach(view, plan, budget, answer):
    """Questions are validated together before any external request."""
    if (type(plan) is not tuple or type(budget) is not int or budget<0 or
            any(type(o) is not Offer or o not in view.offers
                or o.need.snapshot!=view.branch.pin for o in plan)
            or len(set(o.key for o in plan))!=len(plan) or sum(o.price for o in plan)>budget):
        raise ValueError('unapproved repeat')
    branch = view.branch
    for offer in plan:
        w,q = offer.key
        term = answer(w,q,offer.source)
        if term not in branch.council.school.terms:
            raise ValueError('invalid answer')
        branch = branch.revise(branch.pin,branch.council.school.scope,w,offer.source,q,1,term)
    return branch
