"""Read PT11D's named switches before resolving the PT11C object history."""
from dataclasses import dataclass

from .ambiguity11c import Story, parse as parse_single
from .readiness10 import Invalid


@dataclass(frozen=True)
class DualStory(Story):
    owners: tuple


def parse(text):
    """Only explicit A or B markers are legal. Preserve their chronological order."""
    if not isinstance(text, str):
        raise Invalid("expected text")
    owners = []
    lines = text.split(". ")
    for i, line in enumerate(lines):
        if line.startswith("Schalter "):
            label, sep, body = line[9:].partition(" ")
            if label not in ("A", "B") or not sep or not body or body[0].isspace():
                raise Invalid("missing or unknown switch owner")
            owners.append(label.lower())
            lines[i] = "Schalter " + body
    if len(owners) != 3 or set(owners) != {"a", "b"}:
        raise Invalid("expected three switches using both heads")
    story = parse_single(". ".join(lines))
    return DualStory(story.initial, story.events, story.signals, story.target,
                     story.other, tuple(owners))
