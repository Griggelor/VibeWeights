"""Reopen the original remaining choices only on current evidence of a shift."""
from .demand11fr import finish


def decide(predictors,window,offers,topics,first,left,plan):
    predicted = finish(offers,topics,predictors[0].estimate(window),first,left)
    current = finish(offers,topics,window.monitor.estimate(),first,left)
    changed = window.since>0
    return dict(gated=predicted if changed else plan,
                simple=current if changed else plan,
                predict=predicted, periods=current, list=plan)
