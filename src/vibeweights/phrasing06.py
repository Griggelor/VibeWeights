"""A finite German paraphrase grammar. Extract the world as an explicit slot.

No pronoun resolution, open-ended fuzzy matching, dropped negatives or implied
world. A partial lesson is returned only when the rest is unambiguous.
"""
from dataclasses import dataclass
import re
import unicodedata

from .lesson_de import Lesson
from .link_de import _checked_name, parse as canonical

_WORD = r"[A-Za-zÄÖÜäöüßẞ]+"
_WORLD = re.compile(rf"(?<!\S)in (?:der welt |welt )?({_WORD})(?=[:, ]|$)[:,]?", re.I)
_NEG = set("""
    nicht nichts ohne nie niemals kein keine keiner keinen keines keinem weder noch
    doch sondern statt ausser außer niemand niemanden nirgendwo unklar vielleicht
    oder und sowie beide beides diese dieses diesem diesen dieser solche so hierzu ihnen jener jenem
    jenen jene jenes deins meins unsere ihres deren besagtes derselbe beiden keins
    deines ihres jener einer eines wem dieselbe dasselbe jedermann gleichzeitig eventuell
    ihn ihr ihre ihrer ihres ihren ihrem sein seine seiner seinen seinem dessen
    deren dasselbe dort hier dortige dasjenige andere anderes anderen selber selbst
    es sie er man jemand irgendwas irgendwo etwas alles irgendein irgendwie
    dass das ein einer bitte weg falsch unbekannt abbruch warum welche wo welches
    welt beispiel beispiele beispielsweise circa etwa wohin ob ebenfalls auch wieder weder wohl aus im am
    in zu von als ja nein jaa hilfe stand ende jetzt noch stimmt richtig ok
""".split())
_P = r"(?:das )?paket {k}"
_T = r"(?:das )?tier {k}"
_RULES = []


def clean(text):
    if not isinstance(text, str) or len(text) > 512 or any(
            unicodedata.category(c).startswith("C") for c in text):
        raise ValueError
    return " ".join(unicodedata.normalize("NFC", text).strip().lower().split())


def name(value):
    if value.lower() in _NEG:
        raise ValueError
    return _checked_name(value)


def world_answer(text):
    found = re.fullmatch(rf"(?:(?:in )?(?:der )?welt |in )?({_WORD})[.]?", clean(text))
    if not found:
        raise ValueError
    return name(found[1])


def rule(action, kind, *templates):
    for template in templates:
        pattern = template.replace("{p}", _P).replace("{t}", _T)
        pattern = pattern.replace("{k}", rf"(?P<key>{_WORD})").replace("{v}", rf"(?P<value>{_WORD})")
        _RULES.append((action, kind, re.compile(pattern)))


# Both V2 and verb-first forms are possible after removing the world phrase.
for kind, noun, entity, article, verbs in (
    ("sign", "zeichen", "{p}", "das", r"(?:trägt|hat|zeigt|bekommt)"),
    ("color", "farbe", "{p}", "die", r"(?:hat|trägt|bekommt)"),
    ("food", "futter", "{t}", "das", r"(?:hat|bekommt|erhält|kriegt|frisst)"),
    ("toy", "spielzeug", "{t}", "das", r"(?:hat|bekommt|erhält|kriegt|nutzt)"),
):
    verbs = f"(?:{verbs}|besitzt)"
    attr = rf"(?:{article} )?{noun}"
    for subject in (f"{entity} {verbs}", f"{verbs} {entity}"):
        rule("teach", kind, subject + " " + attr + " {v}", subject + " {v} als " + attr,
             subject + " als " + attr + " {v}")
    rule("teach", kind, attr + " (?:von|für) " + entity + " (?:heißt|ist|lautet) {v}",
         "(?:ist|heißt|lautet) " + attr + " (?:von|für) " + entity + " {v}",
         "als " + attr + " " + verbs + " " + entity + " {v}")
    question = ("welche " if kind == "color" else "welches ") + noun
    rule("ask", kind, question + " " + verbs + " " + entity,
         question + " ist " + attr + " (?:von|für) " + entity,
         "(?:was|wie|welches|welche) (?:ist|heißt|lautet) " + attr + " (?:von|für) " + entity,
         "was " + verbs + " " + entity + " als " + attr,
         question + " " + entity + " " + verbs)
    rule("withdraw", kind, "(?:vergiss|lösche|entferne) " + attr + " (?:von|für) " + entity)

rule("teach", "sign", "{p} ist mit (?:dem zeichen )?{v} (?:markiert|gekennzeichnet)",
     "ist {p} mit (?:dem zeichen )?{v} (?:markiert|gekennzeichnet)")
_COLORS = "(?P<value>rot|blau|gelb|grün|weiß|schwarz|lila|orange|grau|braun|rosa|violett|türkis)"
rule("teach", "color", "{p} ist " + _COLORS, "ist {p} " + _COLORS)
rule("ask", "color", "(?:wie|in welcher farbe) ist {p} (?:gefärbt|farblich markiert)")
rule("teach", "food", "{t} (?:frisst|isst) {v}", "(?:frisst|isst) {t} {v}")
rule("ask", "food", "was (?:frisst|isst) {t}", "womit wird {t} gefüttert")
rule("teach", "toy", "{t} spielt mit (?:dem spielzeug )?{v}", "spielt {t} mit (?:dem spielzeug )?{v}")
rule("ask", "toy", "womit spielt {t}", "mit welchem spielzeug spielt {t}")

for kind, mode in (("standard", "standardversand"), ("express", "expressversand"),
                   ("morning", "morgen"), ("evening", "abend")):
    ship = kind in ("standard", "express")
    when = "(?:im|per) " + mode if ship else "(?:am " + mode + "|" + mode + "s)"
    verb = "(?:führt|geht|führt der weg von|kommt|führt der versand von)"
    key = "(?:(?:das zeichen|die farbe) )?{k}" if ship else "(?:(?:das futter|das spielzeug) )?{k}"
    dest = " nach {v}" if ship else " zu {v}"
    rule("teach", kind, f"{key} {verb} {when}" + dest, f"{verb} {key} {when}" + dest,
         f"{when} {verb} {key}" + dest, f"{key} {verb}" + dest + " " + when,
         f"{verb} {key}" + dest + " " + when)
    if ship:
        rule("teach", kind, "pakete mit " + key + " gehen " + when + dest,
             "gehen pakete mit " + key + " " + when + dest,
             when + " gehen pakete mit " + key + dest)
        rule("withdraw", kind, "(?:vergiss|lösche|entferne) (?:den )?" + mode + " für {k}")
    else:
        rule("withdraw", kind, "(?:vergiss|lösche|entferne) das ziel (?:von|für) {k} " + when)
    interrogative = "wohin" if ship else "(?:wohin|zu wem)"
    rule("ask", kind, f"{interrogative} {verb} {key} {when}",
         f"{interrogative} {verb} {when} {key}",
         "was ist das ziel für " + key + " " + when)

rule("example", "journey", "{p} (?:geht|kommt|reist|soll) nach {v}",
     "(?:geht|kommt|reist|soll) {p} nach {v}",
     "{p} wird nach {v} (?:geschickt|versandt|geliefert)",
     "wird {p} nach {v} (?:geschickt|versandt|geliefert)",
     "(?:das )?ziel (?:von|für) {p} ist {v}",
     "nach {v} (?:geht|kommt|reist|soll) {p}",
     "nach {v} wird {p} (?:geschickt|versandt|geliefert)")
rule("example", "care", "{v} (?:betreut|versorgt|pflegt) {t}",
     "(?:betreut|versorgt|pflegt) {v} {t}",
     "{t} wird von {v} (?:betreut|versorgt|gepflegt)",
     "wird {t} von {v} (?:betreut|versorgt|gepflegt)",
     "{v} kümmert sich um {t}", "kümmert sich {v} um {t}")
_WHERE = "(?:wohin|nach welchem ort|an welchen ort|zu welchem ziel|in welche stadt)"
rule("ask", "journey", _WHERE + " (?:geht|kommt|reist|soll) {p}",
     _WHERE + " {p} (?:geht|kommt|reist|soll)",
     "wohin wird {p} (?:geschickt|versandt|geliefert)",
     "(?:was|welches) ist das ziel (?:von|für) {p}", "welches ziel hat {p}",
     "wohin geht die reise (?:von|für) {p}")
rule("ask", "care", "wer (?:betreut|versorgt|pflegt) {t}",
     "wer kümmert sich um {t}", "von wem wird {t} (?:betreut|versorgt|gepflegt)",
     "wer ist für {t} zuständig", "wer {t} (?:betreut|versorgt|pflegt)",
     "wer sich um {t} kümmert", "von wem {t} (?:betreut|versorgt|gepflegt) wird")
for kind, entity in (("journey", "{p}"), ("care", "{t}")):
    rule("withdraw", kind, "(?:vergiss|lösche|entferne) (?:das )?beispiel für " + entity)


@dataclass(frozen=True)
class Request:
    item: Lesson
    why: bool = False

    def complete(self, world):
        q = self.item
        return Lesson(q.action, world, q.kind, q.key, q.value)


def parse(text):
    line = clean(text)
    why = line.startswith("erkläre: ")
    if why:
        line = line[9:]
    # Keep canonical forms but reject reserved placeholder names in PT06.
    try:
        q = canonical(line)
    except ValueError:
        pass
    else:
        if why and q.action != "ask":
            raise ValueError
        for word in (q.world, q.key, q.value):
            if word:
                name(word)
        return Request(q, why)

    correction = line.startswith("korrektur: ")
    if correction:
        line = line[len("korrektur: "):]
    # Separate the speech act from its slots. An indirect question must
    # never turn into a teaching proposal, even when it ends in a period.
    line = re.sub(r"^bitte[:,]? ", "", line)
    indirect = re.match(r"(?:(?:sag|sage|verrate|erzähl|erzähle) mir(?: bitte)?|"
                        r"kannst du mir(?: bitte)? sagen|weißt du)[:,]? ", line)
    if indirect:
        line = line[indirect.end():]
    example = re.match(r"(?:(?:lerne|lern|merke dir) )?(?:(?:ein |als |zum |lehr)?beispiel[:,]? )", line)
    if example:
        line = line[example.end():]

    line = re.sub(r",? bitte(?=[.?]?$)", "", line)
    mark = line[-1:] if line.endswith((".", "?")) else ""
    if mark:
        line = line[:-1]
    if indirect:
        mark = "?"
    # Interrogative "in welche Stadt" does not name a world.
    line = re.sub(r"^in welche stadt ", "wohin ", line)
    line = re.sub(r"^in welcher farbe ", "wie ", line)
    marker = re.search(r"(?<!\S)(?:beispielsweise|als beispiel|zum beispiel)(?!\S)", line)
    if marker and not example:
        example = marker
        line = " ".join((line[:marker.start()] + line[marker.end():]).split())
    matches = list(_WORLD.finditer(line))
    if len(matches) > 1:
        raise ValueError
    world = ""
    if matches:
        world = name(matches[0][1])
        line = " ".join(_WORLD.sub("", line).split())
    found = set()
    for action, kind, pattern in _RULES:
        if (bool(example) != (action == "example") or ((why or indirect) and action != "ask")
                or (correction and action not in ("teach", "example"))
                or (mark and mark != ("?" if action == "ask" else "."))):
            continue
        match = pattern.fullmatch(line)
        if match:
            value = match.groupdict().get("value")
            found.add(Lesson(action, world, kind, name(match["key"]), name(value) if value else None))
    if len(found) != 1:
        raise ValueError
    return Request(found.pop(), why)
