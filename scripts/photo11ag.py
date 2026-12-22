"""Reproducible CPU experiment. Downloads are explicit workflow steps."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile
import tempfile

import numpy as np
from vibeweights.evidence11ag import EvidenceLedger
from vibeweights.perception11ag import Ask, LocalHead, Regions, answer
from vibeweights.vision11af import pooled_rgb

ARCHIVE = '4c54ace7911aaffe13a365c34f650e71dd5bf1be0a58b464e5a7183e3e595d9c'
WEIGHTS = 'f37072fd47e89c5e827621c5baffa7500819f7896bbacec160b1a16c560e07ec'
CLASSES = ('daisy', 'dandelion', 'roses', 'sunflowers', 'tulips')
COUNTS = {'train': 64, 'calibration': 24, 'eval': 48}
ROOT = 'flower_photos/'


def digest(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def key(value):
    return hashlib.sha256(('ag1/' + value).encode()).hexdigest()


def samples(path, ledger, extra_eval=0):
    from PIL import Image
    if digest(path) != ARCHIVE:
        raise ValueError('unexpected archive')
    with tarfile.open(path) as tar:
        credits = tar.extractfile(ROOT + 'LICENSE.txt').read().decode('utf-8', errors='replace')
        buckets = {(s, c): [] for s in COUNTS for c in CLASSES}
        names = set(tar.getnames())
        for line in credits.splitlines():
            m = re.search(r'^(\S+\.jpg) CC-BY by (.+) - (https?://www\.flickr\.com/photos/([^/]+)/(\d+)/?)\s*$', line)
            if not m:
                continue
            name, author, url, owner, scene = m.groups()
            cat = name.split('/')[0]
            if cat not in CLASSES or ROOT + name not in names:
                continue
            owner = owner.casefold()
            bucket = int(key(owner)[:8], 16) % 100
            split = 'train' if bucket < 60 else 'calibration' if bucket < 77 else 'eval'
            buckets[split, cat].append((key(scene), name, url, author, owner, scene))
        chosen = []
        for (split, cat), rows in buckets.items():
            n = COUNTS[split] + (extra_eval if split == "eval" else 0)
            if len(rows) < n:
                raise ValueError((split, cat, len(rows), n))
            for _, name, url, author, owner, scene in sorted(rows)[:n]:
                chosen.append((split, cat, name, url, author, owner, scene))
        # One sequential sweep of the compressed data. No archive member is unpacked.
        selected = {ROOT + row[2] for row in chosen}
        files = {m.name: tar.extractfile(m).read() for m in tar.getmembers()
                 if m.isfile() and m.name in selected}
    seen, groups, manifest = set(), {}, []
    for split, cat, name, url, author, owner, scene in chosen:
        data = files[ROOT + name]
        sha = hashlib.sha256(data).hexdigest()
        if sha in seen or scene in seen:
            raise ValueError('duplicate image')
        seen.update((sha, scene))
        oid = ledger.add_observation(url, 'CC-BY by ' + author, data, crop='whole',
                                     preprocessing='RGB; resize 256; center 224; ImageNet V1',
                                     encoder=WEIGHTS, source_family=owner, scene=scene, split=split)
        if split == 'train':
            ledger.add_claim(oid, cat)
        with Image.open(io.BytesIO(data)) as im:
            groups.setdefault(split, []).append((im.convert('RGB'), CLASSES.index(cat), oid, owner))
        manifest.append((split, sha))
    return groups, key(json.dumps(manifest))


def encoder(path):
    import torch
    from torchvision.models import resnet18, ResNet18_Weights
    if digest(path) != WEIGHTS:
        raise ValueError('unexpected encoder')
    model = resnet18(weights=None)
    model.load_state_dict(torch.load(path, map_location='cpu', weights_only=True))
    model.fc = torch.nn.Identity()
    model.requires_grad_(False).eval()
    transforms = ResNet18_Weights.IMAGENET1K_V1.transforms()

    @torch.inference_mode()
    def encode(images):
        return np.concatenate([model(torch.stack([transforms(im) for im in images[i:i+16]])).numpy()
                               for i in range(0, len(images), 16)])
    return encode


def stress(im, i):
    from PIL import Image, ImageEnhance
    canvas = Image.new('RGB', (288, 288), ((i*11) % 241, (i*23) % 251, (i*37) % 253))
    canvas.paste(ImageEnhance.Brightness(im.resize((216, 216))).enhance(.58),
                 (8 if i % 2 else 64, 64 if i % 3 else 8))
    return canvas


def raster(images):
    return np.stack([pooled_rgb(np.asarray(im.resize((64, 64)))[None] / 255.)[0] for im in images])


def paired(y, high, low, policy, training=False):
    # Every photo appears once per side, both prompts on the same pair.
    rng = np.random.default_rng(411 if training else 912)
    by_class = [rng.permutation(np.flatnonzero(y == k)) for k in range(len(CLASSES))]
    pairs = [(idx, by_class[(k + 1 + j % (len(CLASSES)-1)) % len(CLASSES)][j])
             for k, ids in enumerate(by_class) for j, idx in enumerate(ids)]
    names = ['none', 'language', 'crop', 'random', 'learned']
    contexts, outcomes, actions = [], [], []
    both = image = language = 0
    prompts = ['Welche Blume ist links ?', 'Welche Blume ist rechts ?']
    for a, b in pairs:
        assert y[a] != y[b]
        for target in range(2):
            truth = y[(a, b)[target]]
            cue = prompts[target]
            image += int(high[a].argmax() == truth)
            language += int(truth == 0)
            for prompt in [cue, 'Welche Blume ist gemeint ?']:
                for width, features in [(224, high), (6, low)]:
                    choices = [0, 1, 2, int(rng.integers(3)), policy.choose(prompt, width)]
                    correct = [answer(prompt, features[[a, b]], act, lambda: cue,
                                      lambda i: high[(a, b)[i]]) == truth for act in choices]
                    if prompt == cue and width == 224:
                        both += int(correct[0])
                    contexts.append(policy.context(prompt, width))
                    outcomes.append(correct)
                    actions.append(choices)
    hit = np.asarray(outcomes)
    if training:
        policy.fit(contexts, hit[:, :3])
        return
    results = {}
    for i, name in enumerate(names):
        counts = np.bincount(np.asarray(actions)[:, i], minlength=3).tolist()
        results[name] = dict(correct=int(hit[:, i].sum()), actions=counts,
                             gains=int((~hit[:, 0] & hit[:, i]).sum()),
                             losses=int((hit[:, 0] & ~hit[:, i]).sum()),
                             utility=round(float(hit[:, i].mean() - policy.cost * sum(counts[1:])/len(hit)), 6))
    return dict(pairs=len(pairs), questions=2*len(pairs), together=both, image=image,
                language=language, trials=len(hit), policies=results,
                calibration={str(k): np.round(v, 5).tolist() for k, v in sorted(policy.values.items())})


def run(archive, weights, work, export=None):
    ledger = EvidenceLedger(work / 'observations.jsonl')
    groups, manifest = samples(archive, ledger)
    encode = encoder(weights)
    train = groups['train']
    photos = [r[0] for r in train]
    x = encode(photos)
    targets = np.eye(len(CLASSES))[[r[1] for r in train]]
    model = LocalHead().fit(x, targets)
    baseline = LocalHead().fit(raster(photos), targets)
    policy = Ask()
    for split in ('calibration', 'eval'):
        images, labels, _, _ = zip(*groups[split])
        y = np.asarray(labels)
        full = encode(images)
        high = model.scores(full)
        low = model.scores(encode([im.resize((6, 6)) for im in images]))
        result = paired(y, high, low, policy, training=split == 'calibration')
    changed = model.scores(encode([stress(im, i) for i, im in enumerate(images)]))
    rgb = baseline.scores(raster(images))
    if export:
        np.savez(export, features=x, targets=targets, photos=full, truth=y)
    # A private copy is rebuilt after withdrawing one observation, including its claim.
    claims = ledger.active_records(kind='claim')
    hid = ledger.add_hypothesis([c['id'] for c in claims], 'local flower projection v1')
    ledger.revoke(train[0][2], 'withdraw first example')
    replay = EvidenceLedger(ledger.path)
    remaining = replay.active_records(kind='claim')
    features = {r[2]: row for r, row in zip(train, x)}
    rebuilt = LocalHead().fit([features[c['observation']] for c in remaining],
                              np.eye(len(CLASSES))[[CLASSES.index(c['text']) for c in remaining]])
    clean = LocalHead().fit(x[1:], targets[1:])
    assert not replay.active_records(hid) and len(remaining) == len(train)-1
    assert np.array_equal(rebuilt.head.weights, clean.head.weights)
    assert np.array_equal(rebuilt.scores(full), clean.scores(full))
    assert not np.array_equal(model.head.weights, clean.head.weights)
    correct = int((high.argmax(1) == y).sum())
    grid = int((rgb.argmax(1) == y).sum())
    return dict(archive=ARCHIVE, weights=WEIGHTS, manifest=manifest,
                authors={s: len({r[3] for r in rows}) for s, rows in groups.items()},
                counts={s: len(rows) for s, rows in groups.items()}, total=len(y),
                correct=correct, raster=grid, stress=int((changed.argmax(1) == y).sum()),
                per_class=[int(((high.argmax(1) == y) & (y == i)).sum()) for i in range(len(CLASSES))],
                withdraw_exact=True, claims_after=len(remaining), paired=result,
                passed=bool(correct >= .7*len(y) and correct-grid >= .1*len(y)
                            and result['together']-max(result['image'], result['language']) >= .1*result['questions']))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('archive')
    p.add_argument('weights')
    p.add_argument('--export', help='optional private features for the mixed course')
    p.add_argument('--inspect', help='classify an additional local RGB file after training')
    p.add_argument('--box', nargs=4, type=int, action='append')
    args = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        export = Path(tmp) / 'local.npz' if args.inspect and not args.export else args.export
        print('PT11AG PHOTOS ' + json.dumps(run(args.archive, args.weights, Path(tmp), export), sort_keys=True))
        if args.inspect:
            from PIL import Image
            with Image.open(args.inspect) as file, np.load(export) as data:
                im = file.convert('RGB')
                regions = Regions.read(im, args.box or [(0, 0, *im.size)], encoder(args.weights))
                scores = LocalHead().fit(data['features'], data['targets']).scores(regions.embeddings)
                print(list(zip(regions.boxes, [CLASSES[i] for i in scores.argmax(1)])))
