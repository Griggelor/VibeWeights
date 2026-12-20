from dataclasses import asdict, replace

import pytest

from vibeweights.lesson_de import Lesson
from vibeweights.link_weights import Links
from vibeweights.pages08 import Pages


def item(i, kind="sign"):
    suffix = chr(97 + i // 26) + chr(97 + i % 26)
    q = Lesson("teach", "Gebiet" + suffix, kind, "Paketname" + suffix, "Wert" + suffix)
    return dict(type="local", fact=asdict(q))


def question(event):
    return replace(Lesson(**event["fact"]), action="ask", value=None)


def test_lookup_requires_weights_and_separates_relations():
    sign, color = item(0), item(0, "color")
    color["fact"]["value"] = "Silber"
    pages = Pages([sign, color])
    q = question(sign)
    assert pages.answer(q) == "Wertaa"
    assert pages.answer(question(color)) == "Silber"
    pages.blocks["sign", 0] = Links()
    with pytest.raises(ValueError, match="missing local weights"):
        pages.answer(q)
    assert pages.answer(question(color)) == "Silber"


def test_repeated_addresses_page_shift_and_no_stale_cache():
    rows = [item(i) for i in range(66)]
    pages = Pages(rows)
    extra = item(65)
    extra["fact"]["value"] = "Jade"
    revised = Pages(rows + [extra], pages)
    assert revised.blocks["sign", 0] is pages.blocks["sign", 0]
    assert revised.blocks["sign", 1] is not pages.blocks["sign", 1]
    assert revised.answer(question(extra)) == "Jade"
    restored = Pages(rows, revised)
    assert restored.answer(question(extra)) == rows[-1]["fact"]["value"]
    removed = Pages(rows + [dict(type="withdraw", target=1)], restored)
    assert removed.answer(question(rows[0])) is None
    for row in rows[1:]:
        assert removed.answer(question(row)) == row["fact"]["value"]
    assert removed.answer(question(item(66))) is None


def test_reject_derived_or_invalid_entries():
    with pytest.raises(ValueError):
        Pages([item(0, "journey")])
    with pytest.raises(ValueError):
        Pages([dict(type="withdraw", target=1)])
    with pytest.raises(ValueError):
        Pages([]).answer(Lesson("ask", "Nord", "care", "Mira"))
