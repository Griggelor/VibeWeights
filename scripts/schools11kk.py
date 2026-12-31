"""KK disjoint teaching and examination pools. Attribution in PT11KK_PLAN.md."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import sys

import numpy as np
if __package__:
    from . import home11jz as old
else:
    import home11jz as old

jo = old.jo
PARTS = ('cac049036bad5d68d1081f72b65f2cc51e4df82af05e3e22cfa747051cac1af3',
         'f699ecc5aa425c1720c1d02475f1e41815244b680bd75b282eb770d2c76cd84d',
         '467f1e7191af00f2e76cc7f425885c2dc304bea8aff284b10e8c460d22f2e1af')
FILES = {**old.FILES, **{f'goemotions_{i}.csv': h for i,h in enumerate(PARTS,1)}}
LABELS = (0,1,2,3,4,5,6,7,9,10,15,17,18,20,25,26)
ABSENT = ('','[deleted]','[removed]','none','null','nan','deleted','automoderator')


def source(folder, name):
    raw = (Path(folder)/name).read_bytes()
    if jo.digest(raw) != FILES[name]:
        raise ValueError(f'changed source: {name}')
    return raw.decode('utf-8-sig')


def previous(folder):
    source(folder, 'domains.json')
    source(folder, 'categories.json')
    for split in json.loads(source(folder,'data_full.json')).values():
        for text, _ in split:
            yield text
    for name in ('train.csv','test.csv','home.csv'):
        home = name == 'home.csv'
        for row in csv.DictReader(StringIO(source(folder,name),newline=''),
                                  delimiter=';' if home else ','):
            yield row['answer' if home else 'text']


class Exclusion:
    """Hash exact JO vectors and index lexical sets for a 4/5 Jaccard cutoff."""
    def __init__(self):
        self.rows = set()
        self.words = []
        self.postings = defaultdict(list)

    def add(self, tokens, vector):
        self.rows.add(old.fingerprint(vector))
        words = frozenset(tokens)
        for word in words:
            self.postings[word].append(len(self.words))
        self.words.append(words)

    def near(self, tokens):
        words = frozenset(tokens)
        if not words:
            raise ValueError('empty words')
        # A match must share at least ceil(4|words|/5) words, so at most
        # floor(|words|/5) of even the rarest can be missing.
        prefix = sorted(words, key=lambda w:(len(self.postings.get(w,())), w))
        candidates = set()
        for word in prefix[:len(words)//5+1]:
            candidates.update(self.postings.get(word, ()))
        for j in candidates:
            entry = self.words[j]
            if 4*max(len(entry),len(words)) <= 5*min(len(entry),len(words)):
                if 9*len(entry & words) >= 4*(len(entry)+len(words)):
                    return True
        return False


def comments(folder):
    seen = {}
    names = None
    for i in range(1,4):
        rows = csv.DictReader(StringIO(source(folder,f'goemotions_{i}.csv'),newline=''))
        labels = rows.fieldnames[9:]
        if len(labels) != 28 or names is not None and names != labels:
            raise ValueError('inconsistent category columns')
        names = labels
        for row in rows:
            user = row['author'].strip().casefold()
            thread = row['link_id'].strip()
            if user in ABSENT or not thread:
                continue
            uid, rater = row['id'], row['rater_id']
            if not uid or not rater:
                raise ValueError('missing annotation identity')
            values = (user, thread, row['text'])
            old_values, votes = seen.setdefault(uid, (values, {}))
            if old_values != values or rater in votes:
                raise ValueError('inconsistent annotations')
            votes[rater] = tuple(j for j,k in enumerate(names) if row[k] == '1')
    for uid in sorted(seen, key=lambda k:(sha256(('kk/'+k).encode()).digest(),k)):
        values, votes = seen[uid]
        frequency = Counter(j for ballot in votes.values() for j in ballot)
        agreed = [j for j in frequency if frequency[j] >= 2]
        if len(agreed) == 1 and agreed[0] in LABELS:
            yield agreed[0], *values


def allocate(history, candidates):
    blocked, reasons = Exclusion(), Counter()
    for text in history:
        words = jo.tokens(text)
        if words:
            blocked.add(words, jo.encode(words))
    prior = len(blocked.rows)
    authors, threads = set(), set()
    groups = {k:[] for k in LABELS}
    for label, author, thread, text in candidates:
        if len(groups[label]) == 368:
            reasons['full'] += 1
            continue
        if author in authors or thread in threads:
            reasons['source'] += 1
            continue
        words = jo.tokens(text)
        if not words:
            reasons['empty'] += 1
            continue
        x = jo.encode(words).astype('<i2')
        if old.fingerprint(x) in blocked.rows:
            reasons['exact'] += 1
            continue
        if blocked.near(words):
            reasons['similar'] += 1
            continue
        blocked.add(words, x)
        authors.add(author)
        threads.add(thread)
        groups[label].append(x)
    if any(len(g) != 368 for g in groups.values()):
        raise ValueError(f'insufficient examples: {[len(g) for g in groups.values()]}')
    full = np.stack(list(groups.values())).reshape(16,8,46,2048).transpose(1,0,2,3)
    train, exam = full[:,:,:36].copy(), full[:,:,36:].copy()
    record = dict(schema='vw-pools-1',published=0,files=FILES,labels=list(LABELS),
                  previous=prior,authors=len(authors),threads=len(threads),excluded=dict(reasons),
                  train=jo.digest(train.astype('<i2').tobytes()),exam=jo.digest(exam.astype('<i2').tobytes()))
    return record, train, exam


def build(folder):
    return allocate(previous(folder), comments(folder))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: schools11kk.py RAW_DIRECTORY NEW_DIRECTORY')
    result, study, tests = build(sys.argv[1])
    target = Path(sys.argv[2])
    target.mkdir()
    np.savez_compressed(target/'pools.npz', train=study, exam=tests)
    (target/'kk.json').write_bytes(jo.wire(result)+b'\n')
    print(jo.wire(result).decode('ascii'))
