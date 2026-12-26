"""Small, explicit envelope grammar. Never feed rendering instructions to BB."""
import json
import math
import re


# Only complete directives at a boundary are metadata. A subject such as
# "JSON parser", quoted examples and interior clauses remain part of the task.
_COMMAND = r"(?:(?:bitte|please)\s+)?(?:antworte|antworten sie|answer|respond|reply)(?:\s+(?:bitte|please))?\s+"
_DIRECTIVE = (
    rf"(?P<json>{_COMMAND}(?:(?:kurz|briefly|nur|only)\s+)?(?:in|als|as)\s+json(?:\s+only)?"
    r"|(?:ausgabeformat|output format|format)\s*:\s*json)"
    rf"|(?P<brief>{_COMMAND}(?:kurz|knapp|briefly|concisely))"
    r"|(?P<check>(?:bitte\s+)?(?:prüfe|kontrolliere)\s+(?:(?:alle|die)\s+)?"
    r"(?:angaben|eingaben|daten)\s+(?:sorgfältig|gründlich)"
    r"|(?:please\s+)?(?:check|verify)\s+(?:(?:all|the)\s+)?"
    r"(?:details|inputs|data)\s+(?:carefully|thoroughly))"
)
_PREFIX = re.compile(rf"(?:(?:frage|question)\s*:|(?:{_DIRECTIVE})\s*(?:[!:;]|\.(?=\s|$)))\s*", re.I)
# After an unpunctuated word require a new sentence's initial capital.
# Otherwise "Do not answer in JSON." would become "Do not".
_SUFFIX = re.compile(
    rf"(?:\s+(?=(?-i:[A-Z]))|(?<=[.?!:%°\d])\s+|\n\s*|(?<=[?!])|;\s*)"
    rf"(?:{_DIRECTIVE})\s*[.!]?\Z", re.I
)


def strip_style(text: str) -> tuple[str, str]:
    """Return a routing copy and a rendering mode. Keep the original with its caller."""
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= 500:
        raise ValueError("Bitte eine kurze Frage stellen.")
    content = text.strip()
    style = "plain"
    while True:
        front = _PREFIX.match(content)
        edge = front or _SUFFIX.search(content)
        if edge is None:
            return content, style
        if edge["json"]:
            style = "json"
        elif edge["brief"] and style == "plain":
            style = "brief"
        content = (content[edge.end():] if front else content[:edge.start()]).strip()
        if not content:
            raise ValueError("Welche Fachfrage ist gemeint?")


def display(value: str | float, style: str) -> str:
    """A single result or question is already brief. Never round or truncate it."""
    if type(value) not in (str, float, int) or (type(value) is float and not math.isfinite(value)):
        raise ValueError("Ungültige Ausgabe.")
    if style == "json":
        return json.dumps({"answer": value}, ensure_ascii=False, allow_nan=False)
    if style in ("plain", "brief"):
        return str(value)
    raise ValueError("Unbekanntes Ausgabeformat.")


def diagnose(*, direct=None, found=None, activated=None, decision=None,
             value=None, rendered=None, style="plain"):
    """Observed correctness per layer, None when unmeasured. No implied successes."""
    layers = dict(direct=direct, found=found, activated=activated, decision=decision)
    if any(v is not None and type(v) is not bool for v in layers.values()):
        raise TypeError("Pro Ebene bool oder None angeben.")
    output = None
    if value is not None and rendered is not None:
        if type(value) not in (str, int, float) or (type(value) is float and not math.isfinite(value)):
            output = False
        elif style == "json":
            try:
                # Reject duplicate fields, type changes and bool == 1.
                pairs = json.loads(rendered, object_pairs_hook=tuple)
                output = (isinstance(rendered, str) and pairs == (("answer", value),)
                          and type(pairs[0][1]) is type(value)
                          and str(pairs[0][1]) == str(value))
            except (TypeError, ValueError, RecursionError):
                output = False
        elif style in ("brief", "plain"):
            output = rendered == str(value)
    return dict(**layers, output=output)
