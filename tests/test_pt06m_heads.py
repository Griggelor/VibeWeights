"""Causal smoke test of the actual local social-head episode path."""

from vibeweights.coalition import Cooperation
from vibeweights.social_learning import AffineSocialCore, SocialPopulation


def test_local_head_learning_changes_selection_and_exclusion_removes_effect(tmp_path):
    store = Cooperation(str(tmp_path / "heads.sqlite"))
    try:
        core = AffineSocialCore("expert", [[1.0]], [0.0])
        pop = SocialPopulation(store, [core], width=1)

        def oracle(value):
            good = value == (1.0,)
            return good, float(good)

        def run(session, episode, **options):
            return pop.run(session, episode, (1.0,), (1.0,), oracle,
                           oracle_id="one", seed=0, **options)

        # Identical interventions and observed outputs; only learning differs.
        for i in range(3):
            trained = run("plastic", f"training-{i}", shots=1, learn=True)
            frozen = run("frozen", f"training-{i}", shots=1, learn=False)
            assert trained["members"] == frozen["members"] == ["expert"]
            assert trained["verified"] and frozen["verified"]
            assert len(trained["updates"]) == 1
            assert frozen["updates"] == []

        learned = run("plastic", "held", shots=0, learn=False)
        control = run("frozen", "held", shots=0, learn=False)
        excluded = run("plastic", "held-excluded", shots=0, learn=False,
                       selection_intervention=("expert", "exclude"))
        assert learned["scores"]["expert"] > 0.35
        assert learned["self_activated"] == ["expert"]
        assert learned["verified"] and learned["released"] == [1.0]
        assert control["scores"]["expert"] == 0.0
        assert control["members"] == excluded["members"] == []
        assert not control["verified"] and not excluded["verified"]
        assert control["released"] is excluded["released"] is None
        assert pop._head("plastic", "expert", "")[1] == 3
        assert pop._head("frozen", "expert", "")[1] == 0
    finally:
        store.close()
