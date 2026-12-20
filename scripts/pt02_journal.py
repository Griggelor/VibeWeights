"""Reopen an isolated scoped journal at each PT02 lifecycle state."""
from pathlib import Path
from tempfile import TemporaryDirectory

from persistence_lab_01 import open_app, propose_adopt
from vibeweights.knowledge06 import current_rule


def snapshots(family, worlds, rules, corrected, foreign):
    """Return exact adopted rules before correction, after correction, and withdrawal."""
    first, second = worlds
    key = dict(subject=family, relation="rule")
    other_key = dict(subject=family + "-other", relation="rule")
    other_relation = dict(subject=family, relation="other")
    decoy = "Unrelated identity and relation."
    names = (first, second, foreign)

    def read(app):
        return {world: current_rule(app, world=world, **key) for world in names}

    with TemporaryDirectory(prefix="pt02-journal-") as tmp:
        directory = Path(tmp)
        with open_app(directory) as app:
            ids = {w: propose_adopt(app, w, dict(**key, value=rules[w])) for w in worlds}
            propose_adopt(app, first, dict(**other_key, value=decoy))
            propose_adopt(app, first, dict(**other_relation, value=decoy))
            pending = app.semantic_fact(
                "Unconfirmed conflicting rule.", action="propose", world=first,
                fact=dict(**key, value=rules[first] + " (unconfirmed)"),
                expected=ids[first], session="pending",
            )
            if pending["status"] != "HYPOTHESIS" or pending["verified"]:
                raise RuntimeError("conflicting proposal was not pending")
        with open_app(directory) as app:
            initial = read(app)
            if initial != {first: rules[first], second: rules[second], foreign: None}:
                raise RuntimeError("initial scoped journal mismatch")
            new_id = propose_adopt(app, first, dict(**key, value=corrected), expected=ids[first])
        with open_app(directory) as app:
            revised = read(app)
            if revised != {first: corrected, second: rules[second], foreign: None}:
                raise RuntimeError("corrected scoped journal mismatch")
            result = app.semantic_fact(
                "Withdraw this assumption.", action="withdraw", world=first,
                query=key, expected=new_id, session="withdraw",
            )
            if result["status"] != "WITHDRAWN":
                raise RuntimeError("withdrawal failed")
        with open_app(directory) as app:
            withdrawn = read(app)
            if withdrawn != {first: None, second: rules[second], foreign: None}:
                raise RuntimeError("withdrawn scoped journal mismatch")
            if (current_rule(app, world=first, **other_key) != decoy or
                    current_rule(app, world=first, **other_relation) != decoy):
                raise RuntimeError("withdrawal affected another identity")
    return {"initial": initial, "corrected": revised, "withdrawn": withdrawn}
