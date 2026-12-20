"""Intervene on real social heads and exchanged questions with two PT06V peers."""
from contextlib import contextmanager

from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import pin
from vibeweights.link_chat import UNKNOWN
from vibeweights.link_de import parse
from vibeweights.link_weights import Links
from vibeweights.peer06m import ClassroomPeer
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.variants06v import VariantApprentice


def ask(world, key, moved=False):
    if moved:
        return f"Im Gebiet {world}, welche Marke trägt die Sendung {key}?"
    return f"Welche Marke trägt die Sendung {key} im Gebiet {world}?"


def fact(world, key, value):
    return parse(f"In {world} trägt Paket {key} das Zeichen {value}.")


LESSONS = (("Nord", "Mira", "Stern"), ("Süd", "Jona", "Mond"))
JOINT = (("Ost", "Jule", "Blatt"), ("West", "Lio", "Welle"))
HELD = (("Tal", "Mara", "Kreis"), ("Berg", "Lutz", "Kreuz"))
BASE = dict(max_members=2, max_native_calls=6, max_output_tokens=192,
            max_total_output_tokens=1152)
EXCHANGE = dict(BASE, exchange_rounds=1, causal_social_credit=1, local_reception=1)


def profiles(language=True, facts=True):
    # Both profiles start from plain PT05 weights. Only one sees the
    # demonstrations. It never has the target facts, even during training.
    teacher = VariantApprentice(Links().revise(fact(*LESSONS[0])).revise(fact(*LESSONS[1])))
    if language:
        for i, (world, key, answer) in enumerate(LESSONS):
            prompt = teacher.reply(f"Beobachtung mit Antwort {answer}: " + ask(world, key, bool(i)))
        assert "Ja/Nein" in prompt and teacher.reply("Ja") == "Gelernt."
        assert len(teacher.grammar.forms) == 2
    table = Links()
    if facts:
        for example in JOINT + HELD:
            table = table.revise(fact(*example))
    return teacher.dumps(), VariantApprentice(table).dumps()


@contextmanager
def population(path, snapshots):
    store = Cooperation(str(path))
    try:
        peers = [ClassroomPeer(name, data) for name, data in
                 zip(("language", "facts"), snapshots, strict=True)]
        yield SocialPopulation(store, peers, width=1, credit_policy=POLICY,
                               impulse_source_sha256=pin(["constant-unit", 1]))
        for peer in peers:
            peer.assert_live()
    finally:
        store.close()


def run(pop, session, episode, row, moved, *, budget=EXCHANGE, learn=False, **options):
    world, key, target = row

    def oracle(outputs):
        answers = [v for v in outputs if v != UNKNOWN and not v.endswith("?")]
        ok = answers == [target]
        return ok, float(ok)

    result = pop.run(session, episode, [1.], ask(world, key, moved), oracle,
                     oracle_id="sole-correct-answer", learn=learn,
                     text_budget=budget, **options)
    assert result["released"] is None
    return result


def test_new_questions_require_learned_recruitment_and_exchange_after_reopen(tmp_path):
    path = tmp_path / "bridge.sqlite"
    snapshots = profiles()
    with population(path, snapshots) as pop:
        for session, learn in (("plastic", True), ("control", False)):
            for i, row in enumerate((LESSONS[0], *JOINT)):
                result = run(pop, session, f"train-{i}", row, bool(i % 2), shots=2, learn=learn)
                assert result["verified"] and result["core_calls"] == 6
                if i:
                    assert not any(v["verified"] for v in result["without"].values())
                    r = result["native_text"]["reception"]
                    assert r["evidence"]["facts"]["target"] == 1.
                    assert bool(r["updates"]) == learn
        assert pop._head("plastic", "language", "facts")[1] == 2
        assert pop._head("control", "language", "facts")[1] == 0

    with population(path, snapshots) as pop:
        for i, row in enumerate(HELD):
            def check(label, *, session="plastic", **args):
                result = run(pop, session, f"{label}-{i}", row, bool(i), **args)
                assert not result["updates"]
                return result

            actual = check("joint")
            print("PT06M bridge", i, actual["scores"], actual["members"],
                  actual["contributions"]["facts"]["text"],
                  "invite", float(pop._head("plastic", "language", "facts")[0][0]),
                  "receive", actual["native_text"]["reception"]["decisions"]["facts"]["score"])
            assert actual["self_activated"] == ["language"]
            assert actual["scores"]["language"] > .35 > actual["scores"]["facts"]
            assert actual["members"] == ["facts", "language"] and not actual["shot_ids"]
            assert actual["verified"] and actual["contributions"]["facts"]["text"] == row[-1]
            assert actual["native_text"]["reception"]["decisions"]["facts"]["receive"]
            assert not any(a["verified"] for a in actual["without"].values())
            assert not check("no-invitations", recall=False)["verified"]
            assert not check("no-exchange", budget=BASE)["verified"]
            assert not check("no-training", session="control")["members"]
            assert check("forced-control", session="control", all_active=True)["verified"]
            assert not check("without-language", selection_intervention=("language", "exclude"))["verified"]
            assert not check("without-facts", selection_intervention=("facts", "exclude"))["verified"]


def test_forced_peers_cannot_restore_missing_language_or_facts(tmp_path):
    for drop in ("language", "facts"):
        with population(tmp_path / f"{drop}.sqlite", profiles(**{drop: False})) as pop:
            for i, row in enumerate(HELD):
                result = run(pop, "forced", f"trial-{i}", row, bool(i), all_active=True)
                assert not result["verified"]


def test_peer_refuses_unrelated_or_nonquestion_relay():
    peer = ClassroomPeer("facts", profiles()[1])
    own = (UNKNOWN, True)
    for question, partner in (
        (ask("Tal", "Mara"), "Welches Zeichen trägt Paket Lutz in Berg?"),
        (ask("Tal", "Mara"), "In Tal trägt Paket Mara das Zeichen Ring."),
        (ask("Tal", "Mara").replace("trägt", "trägt nicht"), "Welches Zeichen trägt Paket Mara in Tal?"),
    ):
        assert peer.refine_text(question, own, ((partner, True),), 192)["text"] == UNKNOWN
    peer.assert_live()
