"""Independent confirmation with an optional third, tie-breaking question."""
import numpy as np
from .switch11ab import select, vote


def majority(prior, predictions, answers):
    votes = [vote(p, y, prior) for p, y in zip(predictions, answers)]
    a, b = votes.count(prior), votes.count(1-prior)
    return prior if a >= b else 1-prior


def needs_third(prior, predictions, answers):
    votes = [vote(p, y, prior) for p, y in zip(predictions, answers)]
    # Any lack of two matching, conclusive votes leaves the result unresolved.
    return len(votes) < 2 or votes[0] is None or votes[1] is None or votes[0] != votes[1]


def plan(prior, fresh, familiar, fresh_answers, familiar_answers, corruption=None,
         policy='adaptive', random_index=0, omit_first=False, checkpoint=None):
    """Plan sequentially from available inputs and responses, never error position.

    Omission removes the original first question and its response; all later
    selections are then recomputed from the remaining unlabeled candidates.
    """
    used_fresh, used_familiar = [], []
    predictions, answers, journal = [], [], []
    unavailable = [select(fresh, prior)] if omit_first else []
    def ask(pool, idx):
        p = fresh[idx] if pool == 'fresh' else familiar[idx]
        truth = fresh_answers[idx] if pool == 'fresh' else familiar_answers[idx]
        position = len(journal)
        y = int(truth) ^ int(corruption == position and not omit_first)
        (used_fresh if pool == 'fresh' else used_familiar).append(idx)
        predictions.append(p); answers.append(y); journal.append([pool, int(idx), y])
    if checkpoint is None:
        first = select(fresh, prior, unavailable)
        ask('fresh', first)
    else:
        pool, idx, y = checkpoint
        if pool != 'fresh' or idx in unavailable:
            raise ValueError('invalid checkpoint')
        used_fresh.append(idx)
        predictions.append(fresh[idx]); answers.append(y); journal.append([pool, idx, y])
    if vote(predictions[0], answers[0], prior) == 1-prior:
        ask('familiar', select(familiar, prior))
    else:
        ask('fresh', select(fresh, prior, unavailable + used_fresh))
    if policy == 'always' or needs_third(prior, predictions, answers):
        excluded = unavailable + used_fresh
        if policy == 'random':
            available = [i for i in range(len(fresh)) if i not in excluded]
            index = available[random_index % len(available)]
        else:
            index = select(fresh, prior, excluded)
        ask('fresh', index)
    return dict(journal=journal, choice=majority(prior, predictions, answers),
                predictions=np.asarray(predictions).tolist(), answers=answers)
