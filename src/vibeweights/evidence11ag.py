"""Append-only provenance ledger for visual teaching evidence."""
from __future__ import annotations

import hashlib
import json
import copy
from pathlib import Path


class LedgerError(ValueError):
    """Invalid, conflicting, or corrupted ledger operation."""


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


class EvidenceLedger:
    """Hash-chained local journal with derived state rebuilt on every open."""
    def __init__(self, path):
        self.path = Path(path)
        self.events = []
        self.records = {}
        self.revocations = {}
        self.event_ids = set()
        self._load()

    def _load(self):
        if not self.path.exists():
            return
        prev = '0' * 64
        for line_no, line in enumerate(self.path.read_text(encoding='utf-8').splitlines(), 1):
            try:
                envelope = json.loads(line)
                event, claimed, parent = envelope['event'], envelope['hash'], envelope['parent']
            except Exception as exc:
                raise LedgerError(f'Ungültige Journalszeile {line_no}') from exc
            actual = hashlib.sha256((parent + _canonical(event)).encode('utf-8')).hexdigest()
            if parent != prev or claimed != actual:
                raise LedgerError(f'Prüfsummenfehler in Journalszeile {line_no}')
            self._apply(event, replay=True)
            self.events.append(envelope)
            prev = claimed

    def verify(self):
        # Loading performs the full chain and semantic validation.
        self._load_fresh()
        return True

    def _load_fresh(self):
        self.events, self.records, self.revocations, self.event_ids = [], {}, {}, set()
        self._load()

    def _append(self, event):
        event = dict(event)
        event['event_id'] = f'j{len(self.events) + 1:06d}'
        if event.get('kind') == 'observation':
            self._check_split(event)
        if event.get('kind') == 'revoke' and (event['id'] not in self.records or event['id'] in self.revocations):
            raise LedgerError('Ungültiger oder bereits erfolgter Widerruf')
        parent = self.events[-1]['hash'] if self.events else '0' * 64
        digest = hashlib.sha256((parent + _canonical(event)).encode('utf-8')).hexdigest()
        envelope = {'event': event, 'parent': parent, 'hash': digest}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open('a', encoding='utf-8') as stream:
            stream.write(_canonical(envelope) + '\n')
        self._apply(event)
        self.events.append(envelope)

    def _apply(self, event, replay=False):
        kind, rid = event.get('kind'), event.get('id')
        event_id = event.get('event_id')
        if not event_id or event_id in self.event_ids:
            raise LedgerError('Doppelte oder fehlende Ereigniskennung')
        self.event_ids.add(event_id)
        if kind in ('observation', 'claim', 'hypothesis'):
            if kind == 'observation':
                self._check_split(event)
            if not isinstance(rid, str) or rid in self.records:
                raise LedgerError('Doppelte oder ungültige Kennung')
            self.records[rid] = event
        elif kind == 'revoke':
            if rid not in self.records or rid in self.revocations:
                raise LedgerError('Ungültiger Widerruf')
            self.revocations[rid] = event['reason']
        else:
            raise LedgerError('Unbekannter Ereignistyp')
        if replay:
            self._validate_dependencies()

    def _check_split(self, event):
        by_key = {}
        for old in self.records.values():
            if old['kind'] == 'observation':
                for key in old['group_keys']:
                    by_key.setdefault(key, []).append(old)
        pending = list(event['group_keys'])
        seen_keys, seen_ids, assigned = set(), set(), set()
        while pending:
            key = pending.pop()
            if key in seen_keys:
                continue
            seen_keys.add(key)
            for old in by_key.get(key, ()):
                if old['id'] in seen_ids:
                    continue
                seen_ids.add(old['id'])
                if old['split'] != 'unspecified':
                    assigned.add(old['split'])
                pending.extend(old['group_keys'])
        if event['split'] != 'unspecified':
            assigned.add(event['split'])
        if len(assigned) > 1:
            raise LedgerError('Verwandte Belege dürfen Datengruppen nicht mischen')

    def _validate_dependencies(self):
        for record in self.records.values():
            if record['kind'] == 'claim' and self.records.get(record['observation'], {}).get('kind') != 'observation':
                raise LedgerError('Behauptung ohne Beobachtung')
            if record['kind'] == 'hypothesis' and any(self.records.get(x, {}).get('kind') != 'claim' for x in record['claims']):
                raise LedgerError('Vermutung ohne Behauptungen')

    def add_observation(self, source, usage_right, content, crop='', interval=None,
                        preprocessing='', encoder='', source_family='', scene='', split='train'):
        if not source or not usage_right or not isinstance(content, (bytes, bytearray)):
            raise LedgerError('Quelle, Nutzungsrecht und Bytes sind erforderlich')
        if split not in ('train', 'calibration', 'eval', 'unspecified'):
            raise LedgerError('Unbekannte Datengruppe')
        if interval is not None and (len(interval) != 2 or interval[0] < 0 or interval[1] < interval[0]):
            raise LedgerError('Ungültiger Zeitbereich')
        digest = hashlib.sha256(bytes(content)).hexdigest()
        keys = {'file:' + digest}
        if source_family: keys.add('family:' + source_family)
        if scene: keys.add('scene:' + scene)
        rid = f'e{len(self.records) + 1:06d}'
        self._append(dict(kind='observation', id=rid, source=source, usage_right=usage_right,
                          sha256=digest, crop=str(crop), interval=list(interval) if interval is not None else None,
                          preprocessing=preprocessing, encoder=encoder, source_family=source_family,
                          scene=scene, group_keys=sorted(keys), split=split))
        return rid

    def add_claim(self, observation_id, text):
        if self.records.get(observation_id, {}).get('kind') != 'observation' or not text:
            raise LedgerError('Behauptung braucht eine Beobachtung und Text')
        rid = f'e{len(self.records) + 1:06d}'
        self._append(dict(kind='claim', id=rid, observation=observation_id, text=text))
        return rid

    def add_hypothesis(self, claim_ids, text):
        claim_ids = sorted(set(claim_ids))
        if not claim_ids or not text or any(self.records.get(x, {}).get('kind') != 'claim' for x in claim_ids):
            raise LedgerError('Vermutung braucht Behauptungen und Text')
        rid = f'e{len(self.records) + 1:06d}'
        self._append(dict(kind='hypothesis', id=rid, claims=claim_ids, text=text))
        return rid

    def revoke(self, record_id, reason):
        if record_id not in self.records or record_id in self.revocations or not reason:
            raise LedgerError('Widerruf braucht einen Beleg und Grund')
        event_id = f'j{len(self.events) + 1:06d}'
        self._append(dict(kind='revoke', id=record_id, reason=reason))
        return event_id

    def active_records(self, record_id=None, kind=None, content_sha256=None):
        """Return active observation, claim, and hypothesis records.

        Results can be narrowed by record ID, kind, or observation content hash.
        Claims and hypotheses have no content hash of their own.
        """
        inactive = set(self.revocations)
        changed = True
        while changed:
            changed = False
            for rid, r in self.records.items():
                deps = ([r['observation']] if r['kind'] == 'claim' else r['claims'] if r['kind'] == 'hypothesis' else [])
                if rid not in inactive and any(d in inactive for d in deps):
                    inactive.add(rid); changed = True
        return [copy.deepcopy(r) for rid, r in self.records.items()
                if rid not in inactive and (record_id is None or rid == record_id)
                and (kind is None or r['kind'] == kind)
                and (content_sha256 is None or r.get('sha256') == content_sha256)]

    def split_groups(self):
        return {r['id']: r['split'] for r in self.records.values() if r['kind'] == 'observation'}
