"""Causal control for the experimental local text-reception runtime."""
from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import pin
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY, TextPeer


class Peer(TextPeer):
    def __init__(self, owner):
        self.id = owner
        self.artifact_sha256 = pin(['pt06m-reception-fixture', owner])

    def assert_live(self):
        pass

    def response(self, text, prefix):
        return dict(text=text, tokens=[1], terminated=True,
                    prefix_sha256=pin(prefix), prefix_tokens=1)

    def propose_text(self, question, limit):
        return self.response('correct' if self.id == 'a' else 'misleading', question)

    def refine_text(self, question, own, peers, limit):
        text = ('false' if peers else 'correct') if self.id == 'a' else 'neutral'
        return self.response(text, [question, own, peers])


def oracle(values):
    ok = 'correct' in values and not any(v in ('false', 'misleading') for v in values)
    return ok, 1. if ok else -1. if 'false' in values else 0.


def test_reception_learning_changes_later_decision_against_frozen_control():
    store = Cooperation()
    try:
        pop = SocialPopulation(store, [Peer('a'), Peer('b')], width=1,
                               credit_policy=POLICY, impulse_source_sha256='a' * 64)
        budget = dict(max_members=2, max_native_calls=6, max_output_tokens=16,
                      max_total_output_tokens=96, exchange_rounds=1,
                      causal_social_credit=1, local_reception=1)

        def run(session, episode, learn):
            return pop.run(session, episode, [1.], 'Which result?', oracle,
                           oracle_id='fixture', all_active=True, learn=learn,
                           text_budget=budget)

        learned = run('learned', 'training', True)
        frozen = run('frozen', 'training', False)
        assert learned['candidate'] == frozen['candidate'] == ['false', 'neutral']
        assert not learned['verified'] and not frozen['verified']
        lr = learned['native_text']['reception']
        fr = frozen['native_text']['reception']
        assert lr['evidence']['a']['target'] == -1.
        assert lr['evidence']['a']['assessments']['without']['verified']
        assert not lr['evidence']['a']['assessments']['with']['verified']
        assert [u['owner'] for u in lr['updates']] == ['a']
        assert not fr['updates']

        after = run('learned', 'probe', False)
        control = run('frozen', 'probe', False)
        assert not after['native_text']['reception']['decisions']['a']['receive']
        assert control['native_text']['reception']['decisions']['a']['receive']
        assert after['candidate'] == ['correct', 'neutral'] and after['verified']
        assert control['candidate'] == ['false', 'neutral'] and not control['verified']
        assert not after['updates'] and not after['native_text']['reception']['updates']
        assert after['released'] is None
    finally:
        store.close()
