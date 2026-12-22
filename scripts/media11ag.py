"""Private, replayable lessons from local files. No downloads or automatic core updates."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image

from photo11ag import encoder, WEIGHTS
from vibeweights.evidence11ag import EvidenceLedger
from vibeweights.events11ag import zeitmerkmale
from vibeweights.graph11ag import follow
from vibeweights.school11ag import School
from vibeweights.vision_media import decode, IMAGES

PIPELINE = 'PT11AG RGB96 padded, 8 Hz, mean + four relative phases, v1'


def vector(path, encode, window=None):
    if window is None:
        window = (0, 2000)
    start, stop = window
    frames, info = decode(path, start, stop-start)
    images = [Image.fromarray(np.rint(f*255).astype(np.uint8)) for f in frames]
    z = np.asarray(encode(images), float)
    if z.ndim != 2 or len(z) != len(frames) or not z.shape[1] or not np.isfinite(z).all():
        raise ValueError('invalid encoder output')
    phase = zeitmerkmale(z, np.arange(len(z))/8, encoder=np.asarray, stuetzstellen=5)
    return np.r_[z.mean(0), phase[z.shape[1]:]], info


def observe(folder, item, encode, version, train):
    """Keep receipts and derived features separate. Never load a model from a pickle."""
    path = Path(item['file'])
    cue = item['cue']
    window = item.get('interval_ms')
    if not cue or (window is not None and path.suffix.lower() in IMAGES):
        raise ValueError('expected cue, and time windows only for videos')
    label = item.get('label')
    if train and (not isinstance(label, str) or not label.strip()):
        raise ValueError('missing teaching label')
    if not item['family'] or not item['scene']:
        raise ValueError('source family and scene required')
    features, info = vector(path, encode, window)
    if path.suffix.lower() not in IMAGES:
        window = window or [0, 2000]
    ledger = EvidenceLedger(folder/'journal.jsonl')
    # The ledger hashes the whole recording, including material beyond the selected window.
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != info['sha256']:
        raise ValueError('source changed')
    oid = ledger.add_observation(item['source'], item['rights'], raw, crop='full frame',
                                 interval=window, preprocessing=PIPELINE, encoder=version,
                                 source_family=item['family'], scene=item['scene'],
                                 split='train' if train else 'eval')
    if train:
        cache = folder/(oid+'.npy')
        with cache.open('xb') as f:
            np.save(f, features, allow_pickle=False)
        claim = dict(cue=cue, label=label, feature_hash=hashlib.sha256(cache.read_bytes()).hexdigest())
        ledger.add_claim(oid, json.dumps(claim, ensure_ascii=False))
        return dict(observation=oid, frames=info['frames'])
    return dict(observation=oid, frames=info['frames'], **predict(folder, cue, features, version))


def predict(folder, cue, features, version):
    ledger = EvidenceLedger(folder/'journal.jsonl')
    rows, names = [], []
    for c in ledger.active_records(kind='claim'):
        payload = json.loads(c['text'])
        if payload['cue'] != cue:
            continue
        obs = ledger.records[c['observation']]
        if obs['split'] != 'train' or obs['encoder'] != version or obs['preprocessing'] != PIPELINE:
            raise ValueError('incompatible teaching evidence')
        cache = folder/(obs['id']+'.npy')
        if hashlib.sha256(cache.read_bytes()).hexdigest() != payload['feature_hash']:
            raise ValueError('changed feature cache')
        rows.append(np.load(cache, allow_pickle=False))
        names.append(payload['label'])
    classes = sorted(set(names))
    if len(classes) < 2:
        return dict(label=None, reason='fewer than two active classes')
    school = School(lambda _: None)
    school.teach('active', cue, rows, np.eye(len(classes))[[classes.index(k) for k in names]])
    scores = school.query(cue, features[None])[0]
    return dict(label=classes[scores.argmax()], scores=dict(zip(classes, scores.tolist())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    for name in ('teach', 'ask'):
        cmd = commands.add_parser(name)
        cmd.add_argument('folder', type=Path)
        cmd.add_argument('weights', type=Path)
        cmd.add_argument('manifest', type=Path)
    cmd = commands.add_parser('withdraw')
    cmd.add_argument('folder', type=Path)
    cmd.add_argument('observation')
    cmd.add_argument('reason')
    cmd = commands.add_parser('follow')
    cmd.add_argument('image')
    cmd.add_argument('start')
    cmd.add_argument('choices', type=json.loads)
    args = parser.parse_args()
    if args.action == 'withdraw':
        journal = EvidenceLedger(args.folder/'journal.jsonl')
        print(journal.revoke(args.observation, args.reason))
    elif args.action == 'follow':
        with Image.open(args.image) as image:
            print(json.dumps(follow(image, args.start, args.choices)))
    else:
        network = encoder(args.weights)
        items = json.loads(args.manifest.read_text(encoding='utf-8'))
        for item in items:
            item['file'] = args.manifest.parent/item['file']
            print(json.dumps(observe(args.folder, item, network, WEIGHTS, args.action == 'teach'),
                             ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    main()
