"""Causal full-weight mutation check against a matched, unchanged clone.

Run in the upstream repository at the ref documented in PT06M_MUTATION.md.
"""
import torch
import pytest
from test_qwen3_a0 import snapshot, build

from vibeweights.blind_fragment import BlindFragmentCore, BlindNativePool, stage_blind
from vibeweights.coalition import Cooperation
from vibeweights.fragment_multiport import pack_ports
from vibeweights.full_expert_mutation import FullExpertCore, stage_full_expert
from vibeweights.qwen3_fragments import FragmentStore, _hash
from vibeweights.social_learning import SocialPopulation


def test_full_mutation_vs_clone_preserves_parent_and_extends_population(snapshot, tmp_path):
    fragments = tmp_path / "fragments"
    build(snapshot, fragments)
    pool = BlindNativePool(FragmentStore(fragments, max_tokens=128), separator=1)
    plan = [[0, 2], [2, 4]]
    stage_blind(pool, tmp_path / "parent", id="parent", count=3, plan=plan, seed=7)
    parent = BlindFragmentCore(pool, tmp_path / "parent")
    db = Cooperation(tmp_path / "cooperation.sqlite")
    try:
        pop = SocialPopulation(db, [parent], width=1, credit_policy="isolated-activation-v2",
                               impulse_source_sha256="1" * 64,
                               reference_abi="signed-binary-multiport-v1",
                               experimental_policy="blind-fragment-v1")
        payload = pack_ports([[1], [2], [3]])
        oracle = lambda v: (v == (1., 0., 0.),
                            max(-1., 1. - sum(abs(x-y) for x, y in zip(v, (1., 0., 0.))) / 2))
        pop.run("s", "genesis", [1.], payload, oracle, oracle_id="test", all_active=True)
        before_features = pool.features(plan, payload, 3).clone()
        before_adapter = {k: v.clone() for k, v in parent.t.items()}
        before_heads = db.db.execute("SELECT * FROM social_heads_v1").fetchall()
        before_identity = parent.artifact_sha256

        clone_manifest = stage_full_expert(pop, "s", tmp_path / "clone", id="clone", seed=19, rate=0.)
        mutant_manifest = stage_full_expert(pop, "s", tmp_path / "mutant", id="mutant", seed=19, rate=.05)
        clone = FullExpertCore(tmp_path / "clone", evidence_store=db)
        mutant = FullExpertCore(tmp_path / "mutant", evidence_store=db)
        assert clone_manifest["parents"][0]["owner"] == mutant_manifest["parents"][0]["owner"] == "parent"
        assert set(clone_manifest["metrics"]) == set(mutant_manifest["metrics"])
        assert all(m["changed"] == 0 for m in clone_manifest["metrics"].values())
        assert all(m["relative_delta"] == pytest.approx(.05, abs=1e-6)
                   for m in mutant_manifest["metrics"].values())
        print("PT06M mutation", len(mutant_manifest["metrics"]), "tensors",
              sum(m["changed"] for m in mutant_manifest["metrics"].values()), "changed elements",
              "clone", sum(m["changed"] for m in clone_manifest["metrics"].values()))
        assert torch.equal(clone.pool.features(plan, payload, 3), before_features)
        assert not torch.equal(mutant.pool.features(plan, payload, 3), before_features)
        assert clone.pool.embedding.data_ptr() != pool.embedding.data_ptr()
        assert mutant.pool.embedding.data_ptr() != pool.embedding.data_ptr()
        assert all(torch.equal(parent.t[k], v) for k, v in before_adapter.items())
        assert torch.equal(pool.features(plan, payload, 3), before_features)

        extended = pop.extend("s", [mutant], expected_sha=_hash(pop.spec))
        assert set(extended.cores) == {"parent", "mutant"}
        assert extended.identities["parent"] == before_identity
        assert extended.identities["mutant"] == mutant.artifact_sha256
        assert db.db.execute("SELECT * FROM social_heads_v1").fetchall() == before_heads
    finally:
        db.close()
