"""Deterministic PT11AH synthetic scenes and JSON measurement CLI."""
import argparse
import json
import random

from PIL import Image, ImageDraw

from vibeweights.region11ah import fit, iou, match_score, propose, proposals

SEED = 110208
SIZE = (192, 128)
INK = (35, 177, 190)
MARK = (14, 33, 40)
BG = (242, 242, 238)


def item(motif, angle=0, scale=1, unknown=False):
    im = Image.new('RGB', (40, 40), BG)
    d = ImageDraw.Draw(im)
    if unknown:
        d.polygon([(20, 2), (38, 15), (33, 37), (7, 37), (2, 15)], fill=INK)
    else:
        d.ellipse((2, 2, 37, 37), fill=INK)
    # Motifs identify individuals while the common body makes distractors similar.
    if motif == 'target':
        d.line((11, 20, 29, 20), fill=MARK, width=3)
        d.ellipse((17, 8, 23, 14), fill=MARK)
    elif motif == 'near':
        d.line((10, 20, 30, 20), fill=MARK, width=3)
        d.ellipse((16, 8, 22, 14), fill=MARK)
        d.ellipse((25, 27, 29, 31), fill=MARK)
    elif motif == 'dots':
        for x, y in ((12, 12), (28, 12), (12, 28), (28, 28)):
            d.ellipse((x-2, y-2, x+2, y+2), fill=MARK)
    elif motif == 'bar':
        d.rectangle((10, 17, 30, 23), fill=MARK)
    else:
        d.line((10, 10, 30, 30), fill=MARK, width=4)
        d.line((30, 10, 10, 30), fill=MARK, width=4)
    im = im.rotate(angle, resample=Image.Resampling.BICUBIC, fillcolor=BG)
    if scale != 1:
        side = max(20, round(40 * scale))
        im = im.resize((side, side), Image.Resampling.BILINEAR)
    return im


def scene(seed, kind):
    """Return image, target box (known) or None (foreign), and object boxes."""
    rng = random.Random(seed)
    im = Image.new('RGB', SIZE, BG)
    n = 2 + rng.randrange(3)
    slots = [(10, 12), (74, 12), (138, 12), (42, 72), (106, 72)]
    rng.shuffle(slots)
    boxes = []
    target_box = None
    for j in range(n):
        x, y = slots[j]
        if kind == 'known':
            motif = 'target' if j == 0 else rng.choice(['near', 'dots', 'bar', 'cross'])
            angle = rng.choice([45, 90, 135, 180, 270]) if j == 0 else rng.randrange(360)
            obj = item(motif, angle, rng.choice([.85, 1, 1.1]))
            if j == 0:
                target_box = (x, y, x + obj.width - 1, y + obj.height - 1)
        else:
            obj = item(rng.choice(['dots', 'bar', 'cross']), rng.randrange(360), rng.choice([.85, 1, 1.1]), unknown=True)
        im.paste(obj, (x, y))
        boxes.append((x, y, x + obj.width - 1, y + obj.height - 1))
    return im, target_box, boxes


def historical(step):
    """Reproduce the two observed 96+32 historical runs at fixed threshold .24."""
    dev = [scene(5000 + i, 'known') for i in range(12)]
    image, box, _ = dev[0]
    model = fit(image, box)
    known_ok = false = 0
    for i in range(96):
        image, truth, _ = scene(SEED + i, 'known')
        pred = propose(image, model, threshold=.24, step=step)
        known_ok += bool(pred and iou(pred[0]['box'], truth) >= .5)
    for i in range(32):
        image, _, _ = scene(SEED + 1000 + i, 'foreign')
        false += bool(propose(image, model, threshold=.24, step=step))
    return {'mode': 'historical_quarter_turn' if step == 90 else 'historical_15_degree',
            'source': 'deterministic_replay',
            'threshold': .24, 'rotation_step_degrees': step, 'known': {'hits': known_ok, 'total': 96},
            'foreign': {'false_assumptions': false, 'total': 32}}


def new_sets():
    dev = [('known', scene(5000 + i, 'known')) for i in range(12)]
    dev += [('foreign', scene(6000 + i, 'foreign')) for i in range(12)]
    heldout = [('known', scene(888103 + i, 'known')) for i in range(192)]
    heldout += [('foreign', scene(889103 + i, 'foreign')) for i in range(64)]
    return dev, heldout


def calibrate(dev, model):
    """Select the loosest threshold meeting dev controls; ties favor recall."""
    positives, negatives = [], []
    for kind, (image, truth, boxes) in dev[1:]:
        ranked = proposals(image, model, step=15)
        if kind == 'known':
            positives.append(min((p['score'] for p in ranked if iou(p['box'], truth) >= .5), default=1.0))
        else:
            negatives.append(min((p['score'] for p in ranked), default=1.0))
    choices = [i / 1000 for i in range(20, 301, 5)]
    valid = [t for t in choices if sum(s <= t for s in negatives) / max(1, len(negatives)) <= .10]
    threshold = max(valid) if valid else min(choices)
    return threshold, {'known_development': len(positives), 'foreign_development': len(negatives),
                       'known_recall': sum(s <= threshold for s in positives) / max(1, len(positives)),
                       'foreign_false_rate': sum(s <= threshold for s in negatives) / max(1, len(negatives))}


def evaluate_new():
    dev, heldout = new_sets()
    image, box, _ = dev[0][1]
    model = fit(image, box)
    threshold, dev_result = calibrate(dev, model)
    results = {}
    for arm in ('given_rectangles', 'pixel_proposals'):
        hits = foreign = 0
        for kind, (image, truth, boxes) in heldout:
            if arm == 'given_rectangles':
                scored = [(b, match_score(image, b, model, 15)) for b in boxes]
                best_box, best_score = min(scored, key=lambda x: x[1])
                if kind == 'known':
                    hits += best_score <= threshold and iou(best_box, truth) >= .5
                else:
                    foreign += best_score <= threshold
            else:
                ranked = proposals(image, model, step=15)
                accepted = [p for p in ranked if p['score'] <= threshold]
                if kind == 'known':
                    hits += bool(accepted and iou(accepted[0]['box'], truth) >= .5)
                else:
                    foreign += bool(accepted)
        results[arm] = {'known': {'hits': hits, 'total': 192, 'rate': hits / 192},
                        'foreign': {'false_assumptions': foreign, 'total': 64, 'rate': foreign / 64},
                        'targets_met': hits / 192 >= .80 and foreign / 64 <= .10}
    return {'seed_known': 888103, 'seed_foreign': 889103, 'development_scenes': len(dev),
            'heldout_scenes': len(heldout), 'threshold': threshold, 'development_calibration': dev_result,
            'arms': results}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=('history-quarter', 'history-15deg', 'new'), default='new')
    args = parser.parse_args()
    if args.mode == 'history-quarter':
        out = historical(90)
    elif args.mode == 'history-15deg':
        out = historical(15)
    else:
        out = evaluate_new()
    print(json.dumps(out, sort_keys=True, separators=(',', ':')))


if __name__ == '__main__':
    main()
