"""Logical PT11I work per run across all heads, independent of caching."""


def _training_examples(route, batch):
    """Count presentations to one concrete candidate, including repeats."""
    if route in ("wait", "recall"):
        return 0
    if route in ("learn", "spawn"):
        return 2*batch
    if route in ("peer", "extra"):
        return 2*(batch+1)
    if route in ("grow", "wide"):
        return batch
    if route.startswith("combo:"):
        passes = {"L": 2, "G": 1, "W": 1}
        return batch * sum(passes[step] for step in route.removeprefix("combo:"))
    raise ValueError(f"unknown training cost for {route!r}")


def costs(events, states):
    """Count a complete run, including its initial uncompressed private states.

    Choice counts each raw candidate once on the current window. Only one
    finalist per offered route is evaluated on the independent later pair.
    No exam, shared core, replay or archival metadata costs are included.
    """
    archive = sum(9 + 6*len(units) for frame in states for _, _, units in frame.values())
    totals = dict(raw_candidates=0, choice_predictions=0, check_predictions=0,
                  discarded_candidates=0, archive_parameters=archive,
                  selected_training_examples=0, tested_training_examples=0,
                  teacher_answers=0, peer_requests=0)
    for n, frame in enumerate(events, 1):
        for event in frame.values():
            order = event["order"]
            batch = event["queued"] + len(event["labels"]) - 1
            variants = {"recall": n-1, "grow": 1 if "wide" in order else 2}
            raw = sum(variants.get(route, 1) for route in order)
            totals["raw_candidates"] += raw
            totals["discarded_candidates"] += raw - 1
            totals["choice_predictions"] += raw * 2 * min(n, 4)
            totals["check_predictions"] += 2 * len(order)
            totals["selected_training_examples"] += _training_examples(event["pick"], batch)
            totals["tested_training_examples"] += sum(
                variants.get(route, 1) * _training_examples(route, batch) for route in order)
            totals["teacher_answers"] += sum(len(event[k]) for k in ("labels", "probe", "later"))
            totals["peer_requests"] += event["axis"] is not None
    return totals
