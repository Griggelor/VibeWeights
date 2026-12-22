"""An expandable private namespace for supervised perception and text fallback."""
import json
import numpy as np
from .perception11ag import LocalHead


class School:
    """No implicit writing to a host. Replay always uses just the surviving evidence."""
    def __init__(self, text_reader, saved='[]'):
        self.text_reader = text_reader
        self.log = []
        self.heads = {}
        for record in json.loads(saved):
            self.teach(*record)

    def teach(self, evidence, cue, embeddings, targets):
        if not evidence or not cue or any(r[0] == evidence for r in self.log):
            raise ValueError('missing or duplicate evidence')
        row = [evidence, cue, np.asarray(embeddings, float).tolist(), np.asarray(targets, float).tolist()]
        records = [r for r in self.log if r[1] == cue] + [row]
        if any(len(r[2]) != len(r[3]) or not r[2] for r in records):
            raise ValueError('unpaired lesson')
        model = LocalHead().fit(np.vstack([r[2] for r in records]), np.vstack([r[3] for r in records]))
        self.heads[cue] = model
        self.log.append(row)

    def save(self):
        return json.dumps(self.log, allow_nan=False, separators=(',', ':'))

    def withdraw(self, evidence):
        kept = [row for row in self.log if row[0] != evidence]
        if len(kept) == len(self.log):
            raise KeyError(evidence)
        rebuilt = School(self.text_reader, json.dumps(kept))
        self.heads, self.log = rebuilt.heads, rebuilt.log

    def query(self, cue, features=None):
        if features is None:
            return self.text_reader(cue)
        if cue not in self.heads:
            return None
        return self.heads[cue].scores(features)

