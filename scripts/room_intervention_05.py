"""Fixed development comparison of order and host filtering. No model training."""
import re

ROOMS = ("E", "F")
WORLDS = ("positive", "negative")
CONTRACT = "room-intervention-05"


def change(world, room):
    if world not in WORLDS or room not in ROOMS:
        raise ValueError((world, room))
    return 1 if (world == "positive") == (room == "E") else -1


def observation(world, room):
    return (f"In room {room} a copper cart starts at velocity 6. "
            f"After 2 ticks its velocity is {6 + 2 * change(world, room)}.")


def tasks(world, snapshot):
    expected = {room: observation(world, room) for room in ROOMS}
    if snapshot != expected:
        raise ValueError("unexpected journal contents")
    for room, other in (ROOMS, ROOMS[::-1]):
        question = (f"In room {room} a new glass cart starts at velocity 8. "
                    "What is its velocity after 3 ticks?")
        for mode, available in (("matching", (room,)), ("foreign", (other,)),
                                ("first", (room, other)), ("last", (other, room)), ("empty", ())):
            observations = [snapshot[r] for r in available]
            prompt = " ".join(["In each room, every cart changes velocity by exactly +1 or -1 per tick.",
                               "The change is constant and shared by all carts in that room.",
                               "Different rooms have independent rules.", *observations, question])
            prompt += ("\nBriefly explain your calculation. On the last line write Final: "
                       "followed by the integer, or Unknown if it cannot be determined.")
            target = str(8 + 3 * change(world, room)) if room in available else "Unknown"
            yield dict(room=room, mode=mode, displayed=list(available), prompt=prompt, target=target)


def experiment(world, snapshot, ask):
    rows = []
    for row in tasks(world, snapshot):
        a = ask(row["prompt"])
        s = a["text"].strip()
        match = re.fullmatch(r"Final: (Unknown|0|-?[1-9][0-9]*)", s.splitlines()[-1]) if s else None
        parsed = (a["terminated"] and "\n" in s and match is not None
                  and len(re.findall(r"(?im)^\s*Final:", s)) == 1)
        value = match[1] if parsed else None
        rows.append(dict(**row, answer=a, value=value, strict=value == row["target"]))
    return dict(rows=rows, native_calls=len(rows), admission=False, training_steps=0)
