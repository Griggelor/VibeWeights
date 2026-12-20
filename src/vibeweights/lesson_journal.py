"""Private, explicitly confirmed PT04 material on the existing Application journal."""
from collections import defaultdict
from contextlib import contextmanager
from hashlib import sha256

from .application import Application
from .dialogue_learning import DialogueLearning, require
from .lesson_de import parse
from .lesson_weights import Expert, WIDTH
from .paths import project_root
from .semantic_dialogue import NAMESPACE, fkey, head
from .semantic_learning_material import MaterialGrant


def identity(item):
    # Preserve the classroom's ß vs ss distinction across case-folded ledger keys.
    world = "pt04." + sha256(item.world.encode()).hexdigest()
    query = dict(subject=item.key.encode().hex(), relation="pt04." + item.kind)
    return world, query


class Journal:
    def __init__(self, app):
        self.app = app
        self.mode = mode = app.dialogue_mode
        self.dialogue = DialogueLearning(mode.ledger, mode.access, scope=mode.scope, session=NAMESPACE)
        self.revisions = self.child = None

    def _active(self):
        d = self.dialogue
        rows = d.db.execute("""
            SELECT k.id, json_extract(o.body, '$.world')
              FROM knowledge_heads_v1 h JOIN knowledge_v1 k ON k.id=h.id
              JOIN dialogue_objects_v1 o ON o.id=k.id
             WHERE h.scope=? AND k.topic=? AND k.status='VERIFIED'
               AND json_extract(o.body, '$.world') GLOB 'pt04.*'
               AND json_extract(o.body, '$.fact.relation') IN ('pt04.sign','pt04.route')
             ORDER BY k.id LIMIT ?
        """, (d.scope, d.prefix + ":language-facts", WIDTH + 1)).fetchall()
        require(len(rows) <= WIDTH, "Zu viele aktive Lektionen.")
        for rid, _ in rows:
            d._current(rid)
        return tuple(rows)

    def snapshot(self):
        d = self.dialogue
        with d._transaction(write=False):
            rows = self._active()
            if rows == self.revisions:
                return self.child
        child = Expert()
        groups = defaultdict(list)
        for rid, world in rows:
            groups[world].append(rid)
        for world, ids in groups.items():
            for i in range(0, len(ids), 16):
                grant = MaterialGrant("pt04", self.mode.access.expert, world, tuple(ids[i:i+16]),
                                      sha256(child.dumps()).hexdigest(), 16)
                bundle = self.app.semantic_learning_material(grant, permit_private_export=True)
                for lesson in bundle["payload"]["lessons"]:
                    item = parse(lesson["source_utterance"])
                    scope, query = identity(item)
                    require(item.action == "teach" and scope == world and
                            lesson["current_assertion"] == dict(query, value=item.value),
                            "Lektion und Bestätigung passen nicht zusammen.")
                    child = child.revise(item)
        with d._transaction(write=False):
            require(rows == self._active(), "Zwischenzeitliche Änderung. Bitte erneut versuchen.")
            self.revisions, self.child = rows, child
        return child

    def expected(self, item):
        world, query = identity(item)
        d = self.dialogue
        with d._transaction(write=False):
            require(self._active() == self.revisions, "Zwischenzeitliche Änderung.")
            return head(d, fkey(d, world, query["subject"], query["relation"]))

    def apply(self, item, source, expected):
        require(parse(source) == item and self.expected(item) == expected,
                "Zwischenzeitliche Änderung. Bitte neu bestätigen.")
        world, query = identity(item)
        kw = dict(world=world, expected=expected, session="pt04")
        request = self.app.semantic_fact
        if item.action == "withdraw":
            result = request(source, action="withdraw", query=query, **kw)
            require(result["status"] == "WITHDRAWN", "Widerruf fehlgeschlagen.")
        else:
            require(item.action == "teach", "Keine Lektion.")
            fact = dict(query, value=item.value)
            proposal = request(source, action="propose", fact=fact, **kw)
            require(proposal["status"] == "HYPOTHESIS" and proposal["statement"] == fact, "Vorschlag")
            result = request("Ja", action="adopt", proposal_id=proposal["record"], **kw)
            require(result["status"] == "SCOPED_ASSUMPTION" and result["statement"] == fact, "Annahme")


@contextmanager
def open_journal(path, owner):
    with Application(project_root(), journal_path=path, dialogue_owner=owner) as app:
        yield Journal(app)
