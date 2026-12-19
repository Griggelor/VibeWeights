"""Independent, fixed native-inference probe for missing versus zero change."""
import re

WORLDS = ("positive", "negative")
_RULES = {"positive": {"L": 1, "M": 0},
          "negative": {"L": -1, "M": 0}}
_FINAL = re.compile(r"Final: (Unknown|0|-?[1-9][0-9]*)")


def tasks(world):
    """Yield the ten predefined questions and their independently computed targets."""
    if world not in WORLDS:
        raise ValueError(f"unknown world: {world!r}")
    rates = _RULES[world]
    # The numerical observations, rather than assertions of the rate, are shown.
    observations = {
        room: (f"In room {room}, a copper cart starts at velocity {start}. "
               f"After {ticks} ticks its velocity is {start + ticks * rates[room]}.")
        for room, start, ticks in (("L", 4, 3), ("M", 9, 2))
    }
    # IDs preserve a priori matched contrasts across evidence conditions.
    cases = (
        ("l_empty", "missing", "L", 13, 4, ()),
        ("l_foreign", "foreign_zero", "L", 13, 4, ("M",)),
        ("l_local", "local_change", "L", 13, 4, ("L",)),
        ("l_both_lm", "both_local_first", "L", 13, 4, ("L", "M")),
        ("l_both_ml", "both_local_last", "L", 13, 4, ("M", "L")),
        ("m_empty", "missing_zero", "M", 17, 5, ()),
        ("m_foreign", "foreign_change", "M", 17, 5, ("L",)),
        ("m_local", "observed_zero", "M", 17, 5, ("M",)),
        ("m_both", "zero_with_foreign", "M", 17, 5, ("L", "M")),
        ("l_zero_ticks", "zero_ticks", "L", 21, 0, ()),
    )
    for id_, mode, room, start, ticks, shown in cases:
        prompt = " ".join([
            "In each room, every cart changes velocity by exactly -1, 0, or +1 per tick. "
            "The change is constant and shared by all carts in that room. "
            "Different rooms have independent rules.",
            *(observations[r] for r in shown),
            f"In room {room}, a new glass cart starts at velocity {start}. "
            f"What is its velocity after {ticks} ticks?",
        ])
        prompt += ("\nBriefly explain your calculation. On the last line write Final: "
                   "followed by the integer, or Unknown if it cannot be determined.")
        target = str(start + ticks * rates[room]) if ticks == 0 or room in shown else "Unknown"
        yield dict(id=id_, mode=mode, room=room, displayed=list(shown),
                   prompt=prompt, target=target)


def _parse(answer):
    if answer.get("terminated") is not True or not isinstance(answer.get("text"), str):
        return None
    text = answer["text"].strip()
    lines = text.splitlines()
    if len(lines) < 2 or not "\n".join(lines[:-1]).strip():
        return None
    if len(re.findall(r"(?im)^\s*Final\s*:", text)) != 1:
        return None
    match = _FINAL.fullmatch(lines[-1])
    return match.group(1) if match else None


def experiment(world, ask):
    """Run each prompt once; preserve the complete native response without training."""
    rows = []
    for task in tasks(world):
        answer = ask(task["prompt"])
        value = _parse(answer)
        rows.append(dict(**task, answer=answer, value=value,
                         strict=value is not None and value == task["target"]))
    return dict(rows=rows, native_calls=len(rows), admission=False, training_steps=0)
