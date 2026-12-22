"""Experience-selected rehearsal schedules with a fixed update budget."""
import numpy as np

# Five wake and five rehearsal updates in every block. Each character marks an
# update, so both the onset and length of contiguous rehearsal bouts can vary.
POLICIES = {
    'cyclic': ('wdwdwdwdwd', 'cycle'),
    'early': ('dddddwwwww', 'recent'),
    'late': ('wwwwwddddd', 'oldest'),
    'bursts': ('wwdddwwddw', 'hard'),
    'trial_cycle_recent': ('wdwdwdwdwd', 'recent'),
    'trial_cycle_hard': ('wdwdwdwdwd', 'hard'),
    'trial_late_recent': ('wwwwwddddd', 'recent'),
    'trial_late_hard': ('wwwwwddddd', 'hard'),
}


def score(model, xy, paired=False):
    x, y = xy
    ok = ((model.predict(x) >= .5) == y).all(axis=1)
    return int(ok.reshape(-1, 2).all(axis=1).sum() if paired else ok.sum())


def exercise(model, block, history, policy, selection_probe=False):
    """Use five equally sized confirmed wake and five confirmed memory batches."""
    timing, selection = POLICIES[policy] if isinstance(policy, str) else policy
    memories = history or [block['wake']]
    if selection == 'hard':
        chosen = min(memories, key=lambda xy: score(model, xy))
    elif selection == 'recent':
        chosen = memories[-1]
    elif selection == 'oldest':
        chosen = memories[0]
    else:
        chosen = None
    if selection_probe and selection != 'hard':
        # Match the hard selector's inference work while ignoring its result.
        min(memories, key=lambda xy: score(model, xy))
    # Reconstruct the cursor with the archive size at each preceding block.
    n = 0
    if chosen is None:
        for previous_size in range(1, len(history)):
            n = (n+5) % previous_size
    for item in timing:
        if item == 'w':
            x, y = block['wake']
        else:
            x, y = memories[n % len(memories)] if chosen is None else chosen
            n += 1
        model.train(x, y, np.zeros_like(y), lr=.002, pair=0.)
    history.append(block['wake'])


def evolve(scores):
    """Infer independent timing and selection parameters from a 2x2 trial.

    Positive late advantage increases both wake delay and the length of the
    final contiguous dream bout. Each increment replaces an alternating pair
    with one early wake and one final dream, preserving the update budget.
    """
    cycle = scores['trial_cycle_recent'] + scores['trial_cycle_hard']
    late = scores['trial_late_recent'] + scores['trial_late_hard']
    recent = scores['trial_cycle_recent'] + scores['trial_late_recent']
    hard = scores['trial_cycle_hard'] + scores['trial_late_hard']
    delay = max(0, min(5, 2 + round(50 * (late-cycle) / max(1, late+cycle))))
    timing = 'w'*delay + 'dw'*(5-delay) + 'd'*delay
    return timing, 'hard' if hard > recent else 'recent'
