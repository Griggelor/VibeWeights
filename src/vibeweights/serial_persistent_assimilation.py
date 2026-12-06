"""Cold proof-bound preflight for a future persistent four-to-five expansion.

No native tensor construction, source write, population revision, or runtime
authorization. The host supplies independently pinned measured evidence and
an independent verifier. The plan retains actual old and learned head ancestry
rather than inventing SGD updates in the source session.
"""
import json
import math
from pathlib import Path

from .abi import ContractError
from .qwen3_fragments import _hash, _hex
from .factory import digest
from .native_material_registry import _root, _path
from .managed_serial_application import _idle, _weight_cap
from .serial_reactivation_restore import _material_preflight
from .serial_local_variation import _context
from .serial_inherited_assimilation import read_inheritance
from .serial_perception_migration import encode
from .serial_assimilation import _evidence, ARMS
from .social_revisions import history
from .social_serial import ASSIMILATION_POLICY, METRICS, normalize_budget, require, verify_history

CONTRACT = "serial-persistent-assimilation-preflight-v1"
TRAINED = ("clone-trained", "mutation-trained")
COMPARE_GATES = {"retention", "colliding_old_context_membership_reduced",
                 "owner_steps_reduced", "no_native_work_regression"}
SCIENCE_GATES = {"old_retention", "novel_correct", "beats_controls",
                 "natural_and_causal", "opaque_abstention",
                 "no_new_owner_on_old_or_opaque", "no_old_owner_on_new"}
TECH_GATES = {"frozen", "resume_refused", "release", "source_immutable",
              "held_count", "inherited_heads_exact", "cold_source_readback"}


def _all_true(row, keys):
    return type(row) is dict and set(row) == keys and all(v is True for v in row.values())


def _measurement(comparison, comparison_sha256, migrated, records, practice, held, source_key, arm):
    _hex(comparison_sha256)
    require(arm in TRAINED and _hash(comparison) == comparison_sha256
            and comparison["contract"] == "serial-perception-runtime-matched-v1"
            and comparison["status"] == "COMPLETED"
            and comparison["measurement_pass"] is True
            and comparison["perception_runtime_pass"] is True
            and comparison["admitted"] is False
            and comparison["migrated_sha256"] == _hash(migrated),
            "persistent assimilation exact positive matched evidence")
    require(migrated["contract"] == "serial-perception-runtime-probe-v1"
            and migrated["status"] == "COMPLETED" and migrated["mode"] == "migrated"
            and migrated["measurement_pass"] is True and migrated["assimilation_pass"] is True
            and migrated["admitted"] is False
            and migrated["sources"] == 4 and migrated["arms"] == 7
            and migrated["practice_cases"] == len(practice) == 152
            and migrated["held_cases"] == len(held) == 56
            and comparison["episodes"] == 2 * migrated["episodes"] == 11648
            and comparison["prior"] == migrated["prior"] == 8010
            and comparison["practice_sha256"] == migrated["practice_sha256"] == _hash(practice)
            and comparison["held_sha256"] == migrated["held_sha256"] == _hash(held)
            and migrated["records_sha256"] == _hash(records),
            "persistent assimilation exact measured cohorts")
    keys = set(migrated["results"])
    require(len(keys) == 4 and keys == set(records) == set(comparison["results"])
            == set(comparison["gates"]) == set(migrated["technical"])
            == set(migrated["source_snapshots"]) == set(migrated["migration_pins"])
            and source_key in keys, "persistent assimilation complete source set")
    for key in keys:
        require(set(migrated["results"][key]["arms"]) == set(ARMS)
                == set(migrated["technical"][key]) == set(records[key])
                and set(migrated["results"][key]["scientific"]) == set(TRAINED)
                == set(comparison["gates"][key]) == set(comparison["results"][key])
                and all(_all_true(g, TECH_GATES) for g in migrated["technical"][key].values())
                and all(len(r) == 56 for r in records[key].values())
                and all(_all_true(g, SCIENCE_GATES) for g in migrated["results"][key]["scientific"].values())
                and all(_all_true(g, COMPARE_GATES) for g in comparison["gates"][key].values()),
                "persistent assimilation all actual controls and gates")
    actual = migrated["results"][source_key]["arms"][arm]
    matched = comparison["results"][source_key][arm]
    require(actual["families"] == matched["migrated"]
            and actual["held_work"] == matched["migrated_held_work"],
            "persistent assimilation exact selected measurement")
    return actual


def _head_readback(db, session, spec, fork, practice, held, held_records, actual, verifier):
    """Revalidate all historical episode/workspace and newcomer head links."""
    old = fork["snapshot"]["owners"]
    owners = spec["cores"]
    keys = [(o, p) for o in sorted(owners) for p in ["", *sorted(set(owners) - {o})]]
    latest = {k: (0, "", "", "", [0.] * 32) for k in keys}
    for r in fork["snapshot"]["heads"]:
        latest[r["owner"], r["peer"]] = (r["revision"], r["sha256"],
                                         r["episode"], r["previous"], r["weights"])
    raw_heads = db.execute("SELECT owner,peer,revision,episode,previous,weights,sha FROM social_heads_v1 "
                           "WHERE session=? ORDER BY owner,peer,revision", (session,)).fetchall()
    require(_hash([(o, p, n, sha) for o, p, n, _, _, _, sha in raw_heads]) == actual["head_sha256"],
            "persistent assimilation actual frozen head pin")
    rows = {(o, p, n): (ep, prev, json.loads(w), sha)
            for o, p, n, ep, prev, w, sha in raw_heads}
    used = set()
    raw = db.execute("SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 "
                     "WHERE session=? ORDER BY rowid", (session,)).fetchall()
    require(len(raw) == len(practice) + len(held), "persistent assimilation complete audit episodes")
    registry = fork["migration"]["registry"]
    episode_pins = []
    held_work = dict.fromkeys(METRICS, 0)
    for i, (row, (ep, spec_sha, receipt, pin)) in enumerate(zip(practice + held, raw)):
        frozen = i >= len(practice)
        index = i - len(practice) if frozen else i
        rr = json.loads(receipt)
        require(ep == (f"held-{index}" if frozen else f"practice-{index}")
                and rr["episode"] == ep and rr["session"] == session
                and rr["spec_sha256"] == spec_sha and _hash(rr) == pin
                and rr["payload"] == row["payload"] and rr["impulse"] == encode(registry, row["payload"])
                and not any(k in rr for k in ("selection_intervention", "selection_exclusions", "residency")),
                "persistent assimilation exact natural audit episode")
        serial = rr["serial_causal"]
        require(serial["initial_heads_sha256"] == _hash([[o, p, *latest[o, p][:2]] for o, p in keys]),
                "persistent assimilation audit head ancestry")
        verify_history(db, rr, ASSIMILATION_POLICY, population_spec=spec)
        total = dict.fromkeys(METRICS, 0)
        for attempt in serial["attempts"]:
            candidate = [math.fsum(v[0] for v in attempt["contributions"].values())]
            require(set(attempt["contributions"]) == set(attempt["members"])
                    and candidate == attempt["candidate"], "persistent assimilation intervention sum")
            if frozen:
                ok, utility = verifier(row, tuple(candidate))
                require(type(ok) is bool and attempt["assessment"] ==
                        {"verified": bool(ok and candidate[0] in (-1., 1.)), "utility": float(utility)},
                        "persistent assimilation independent held assessment")
            for k in METRICS:
                total[k] += attempt["usage"][k]
        require(total == serial["actual"] and all(total[k] <= serial["planned"][k] <= serial["budget"][k] for k in METRICS),
                "persistent assimilation actual resource evidence")
        require(rr["candidate"] == serial["attempts"][-1]["candidate"]
                and rr["verified"] == serial["attempts"][-1]["assessment"]["verified"]
                and rr["released"] == (rr["candidate"] if rr["verified"] else None),
                "persistent assimilation actual release")
        if frozen:
            require(not rr["updates"] and not rr["shot_ids"], "persistent assimilation frozen held episode")
            summary = {"episode": ep, "receipt_sha256": pin, "family": row["family"],
                       "members": rr["members"], "self_activated": rr["self_activated"],
                       "released": rr["released"], "verified": rr["verified"], "actual": total,
                       "learned_independent": serial["independent_competence"].get("learned", False),
                       "learned_causal": serial["participation_credit"].get("learned", 0.)}
            require(summary == held_records[index], "persistent assimilation exact held record")
            if row["expected"] is None:
                require(rr["released"] is None, "persistent assimilation opaque abstention")
            else:
                require(rr["verified"] and rr["released"] == [row["expected"]],
                        "persistent assimilation held competence retention")
            for k in METRICS:
                held_work[k] += total[k]
        for update in rr["updates"]:
            o, p, n = update["owner"], update["peer"], update["revision"]
            require(o == "learned" and (o, p) in latest and n == latest[o, p][0] + 1
                    and (o, p, n) in rows and (o, p, n) not in used,
                    "persistent assimilation actual newcomer update")
            e, prev, weights, sha = rows[o, p, n]
            require(e == ep and prev == latest[o, p][1] and sha == update["sha256"]
                    and len(weights) == 32 and all(type(v) in (float, int) and math.isfinite(v) for v in weights)
                    and _hash([session, o, p, n, e, prev, weights]) == sha,
                    "persistent assimilation exact newcomer head link")
            used.add((o, p, n))
            latest[o, p] = (n, sha, e, prev, weights)
        episode_pins.append([ep, pin])
    require(used == set(rows) and held_work == actual["held_work"],
            "persistent assimilation complete head and work evidence")
    require(set(owners) - set(old) == {"learned"}, "persistent assimilation exact added owner")
    return {"episode_chain_sha256": _hash(episode_pins), "episodes": len(raw),
            "head_chain_sha256": actual["head_sha256"], "head_revisions": len(rows),
            "new_owner_heads": [{"owner": o, "peer": p, "revision": latest[o, p][0],
                                 "sha256": latest[o, p][1], "episode": latest[o, p][2],
                                 "previous": latest[o, p][3], "weights": latest[o, p][4]}
                                for o, p in keys if o == "learned"]}


def plan_expansion(source, audit, source_session, checkpoint, *, authorization_sha256,
                   source_key, arm, audit_session, comparison, comparison_sha256, migrated,
                   records, practice, held, evaluation, execution, material_root, child_root,
                   weight_budget_bytes, episode_budget, verifier):
    """Read-only preflight; explicit independent verifier, no admission grant."""
    try:
        _idle(source)
        _idle(audit)
        a = source.db.execute("PRAGMA database_list").fetchone()[2]
        b = audit.db.execute("PRAGMA database_list").fetchone()[2]
        require(source.db is not audit.db and (not a or not b or Path(a).resolve() != Path(b).resolve()),
                "persistent assimilation independent audit store")
        require(callable(verifier), "persistent assimilation independent verifier")
        actual = _measurement(comparison, comparison_sha256, migrated, records, practice, held, source_key, arm)
        measured = actual["report"]
        require(measured["source_key"] == source_key and measured["arm"] == arm
                and measured["source_checkpoint"] == checkpoint and measured["admitted"] is False,
                "persistent assimilation exact source arm")
        chain, _, boundary, materials = _context(source, source_session, checkpoint, authorization_sha256)
        child = _evidence(evaluation, execution, evaluation["requests"][source_key],
                          evaluation_sha256=measured["evaluation_sha256"],
                          execution_sha256=measured["execution_sha256"], source_key=source_key,
                          arm=arm, checkpoint=checkpoint)
        full = sum(r["bytes"] for r in materials)
        total = full + child["bytes"]
        require(total == actual["owned_weight_bytes"] == measured["owned_weight_bytes"]
                and total <= _weight_cap(weight_budget_bytes), "persistent assimilation projected full weight cap")
        budget = normalize_budget(episode_budget)
        require(all(actual["max_full_group_plan"][k] <= budget[k] for k in METRICS),
                "persistent assimilation projected episode cap")
        fork_pin = measured["head_inheritance"]["sha256"]
        fork = read_inheritance(audit, source, audit_session, expected_fork_sha256=fork_pin)
        snap = fork["snapshot"]
        require(snap["session"] == source_session and snap["checkpoint"] == checkpoint
                and snap["authorization_sha256"] == authorization_sha256 and snap["boundary"] == boundary
                and fork["snapshot_sha256"] == migrated["source_snapshots"][source_key]
                and fork["migration_sha256"] == migrated["migration_pins"][source_key]
                and measured["perception_migration"]["sha256"] == fork["migration_sha256"],
                "persistent assimilation exact source and perception migration")
        spec, spec_pin = history(audit.db, audit_session)[-1]
        require(spec == measured["population"] and spec["credit_policy"] == ASSIMILATION_POLICY
                and spec["cores"] == {**snap["owners"], "learned": _hash(["serial-acquired-readout-peer-v1", "learned", child["sha256"]])}
                and chain[-1][0]["cores"] == snap["owners"]
                and spec["impulse_source_sha256"] == fork["migration"]["new_impulse_sha256"],
                "persistent assimilation exact qualified target identity")
        _material_preflight(_root(material_root), materials, full)
        root = _root(child_root)
        manifest_path = _path(root, "manifest.json")
        weight_path = _path(root, "weights.safetensors")
        require(manifest_path.stat().st_size <= 32768 and weight_path.stat().st_size <= child["bytes"] + 32768,
                "persistent assimilation child file bounds")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        m = manifest["manifest"]
        require(set(manifest) == {"manifest", "sha256"}
                and manifest["sha256"] == _hash(m) == child["sha256"]
                and m["weights_sha256"] == digest(weight_path) == child["weights_sha256"]
                and m["file_bytes"] == weight_path.stat().st_size and m["weight_bytes"] == child["bytes"]
                and m["mode"] == "trained" and m["source_mode"] == arm.split("-")[0],
                "persistent assimilation qualified child disk identity")
        evidence = _head_readback(audit.db, audit_session, spec, fork, practice, held,
                                  records[source_key][arm], actual, verifier)
        require(_context(source, source_session, checkpoint, authorization_sha256)[2] == boundary
                and read_inheritance(audit, source, audit_session, expected_fork_sha256=fork_pin) == fork,
                "persistent assimilation source or fork changed")
        return {"contract": CONTRACT, "source_session": source_session, "source_checkpoint": checkpoint,
                "authorization_sha256": authorization_sha256, "source_boundary": boundary,
                "source_population_sha256": chain[-1][1], "source_snapshot": snap,
                "snapshot_sha256": fork["snapshot_sha256"], "migration": fork["migration"],
                "migration_sha256": fork["migration_sha256"], "comparison_sha256": comparison_sha256,
                "migrated_sha256": _hash(migrated), "audit_session": audit_session, "audit_fork_sha256": fork_pin,
                "source_key": source_key, "arm": arm, "qualification_sha256": measured["evaluation_sha256"],
                "execution_sha256": measured["execution_sha256"], "qualified_population": spec,
                "qualified_population_sha256": spec_pin, "child": child, "source_materials": materials,
                "projected_owned_bytes": total, "weight_budget_bytes": weight_budget_bytes,
                "episode_budget": budget, "audit": evidence, "native_allocations": 0,
                "runtime_changed": False, "admission_authorized": False}
    except ContractError:
        raise
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, OSError) as exc:
        raise ContractError("persistent assimilation preflight schema/material") from exc
