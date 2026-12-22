"""Deterministic controlled graph demonstration and held-out measurement."""
import json
import random
import sys
import math
from PIL import Image, ImageDraw, ImageFont
from vibeweights.graph11ag import BLUE, RED, YELLOW, PINK, follow


def scene(family, labels, scale=1, shift=(0, 0), fault=None):
    # The scene description is used only by this renderer and the scorer.
    positions = [(50, 100), (150, 100), (250, 50), (250, 150), (350, 100), (450, 100)]
    if family == 0:
        links = [(0, 1, None), (1, 4, None), (4, 5, None)]
    elif family == 1:
        links = [(0, 1, None), (1, 2, '0'), (1, 3, '1'), (2, 4, None), (3, 4, None), (4, 5, None)]
    else:
        links = [(0, 1, None), (1, 2, '0'), (1, 3, '1'), (2, 4, None), (3, 5, None)]
    return render(positions, links, labels, scale, shift, fault)


def render(positions, links, labels, scale=1, shift=(0, 0), fault=None):
    used = sorted({i for a, b, _ in links for i in (a, b)})
    image = Image.new('RGB', (510, 210), 'white')
    draw = ImageDraw.Draw(image)
    for a, b, cond in links:
        x, y = positions[a]
        X, Y = positions[b]
        dx, dy = X-x, Y-y
        length = math.hypot(dx, dy)
        ux, uy = dx/length, dy/length
        # Crop line to the node rectangle boundaries.
        t = min(16 / abs(ux) if ux else 1e9, 12 / abs(uy) if uy else 1e9)
        p = (x+ux*t, y+uy*t)
        q = (X-ux*t, Y-uy*t)
        if fault != 'arrow':
            ax, ay = p[0]*.25+q[0]*.75, p[1]*.25+q[1]*.75
            draw.polygon([(ax+ux*7, ay+uy*7), (ax-ux*5-uy*6, ay-uy*5+ux*6), (ax-ux*5+uy*6, ay-uy*5-ux*6)], fill=RED)
        draw.line([p, q], fill=BLUE, width=2)
    for a, b, cond in links:
        if cond is None or fault == 'hint':
            continue
        x, y = positions[a]
        X, Y = positions[b]
        dx, dy = X-x, Y-y
        length = math.hypot(dx, dy)
        # Labels lie to the right of directed edges.
        mx, my = (x+X)/2 - dy/length*16, (y+Y)/2 + dx/length*16
        draw.rectangle((mx-6, my-6, mx+6, my+6), fill=PINK)
        draw.text((mx-3, my-5), '0' if fault == 'conflict' else cond, fill='black', font=ImageFont.load_default())
    for i in used:
        x, y = positions[i]
        draw.rectangle((x-16, y-12, x+16, y+12), fill=YELLOW)
        draw.text((x-3, y-5), labels[i], fill='black', font=ImageFont.load_default())
    if scale != 1:
        image = image.resize((image.width*scale, image.height*scale), Image.Resampling.NEAREST)
    if shift != (0, 0):
        shifted = Image.new('RGB', (image.width+shift[0], image.height+shift[1]), 'white')
        shifted.paste(image, shift)
        image = shifted
    return image, links


def evaluate(cases, legacy=False):
    counts = {'next': 0, 'path': 0, 'total': 0}
    for family, labels, scale, choice, shift in cases:
        image, edges = scene(family, labels, scale=scale, shift=shift)
        truth = [0]
        while True:
            outgoing = [(b, c) for a, b, c in edges if a == truth[-1] and (c is None or c == choice)]
            if not outgoing:
                break
            truth.append(outgoing[0][0])
        expected = [labels[i] for i in truth]
        out = follow(image, labels[0], {labels[1]: choice}, legacy=legacy)
        counts['total'] += 1
        counts['next'] += out.get('next') == expected[1]
        counts['path'] += out.get('path') == expected
    return counts


def run_original():
    # Final panel is evaluated only on explicit CLI invocation.
    cases = [(f, ''.join(chr(65+(j+i*3)%26) for j in (0, 2, 4, 6, 8, 10)), 1+i%2, str(i%2), (9, 13)) for f in range(3) for i in range(8)]
    result = {'heldout': evaluate(cases, legacy=True), 'controls': {}}
    for fault in ('arrow', 'hint', 'conflict'):
        outcomes = []
        for i in range(8):
            labels = ''.join(chr(65+(j+i*3)%26) for j in (0, 2, 4, 6, 8, 10))
            image, _ = scene(1, labels, scale=1+i%2, shift=(9, 13), fault=fault)
            outcomes.append(follow(image, labels[0], {labels[1]: str(i%2)}, legacy=True)['status'])
        result['controls'][fault] = {'abstained': outcomes.count('abstain'), 'activated': outcomes.count('ok'), 'total': 8}
    return result


def run():
    rng = random.Random(110207)
    cases = []
    for family in range(3):
        for i in range(16):
            labels = ''.join(rng.sample('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 6))
            cases.append((family, labels, 1 + i % 3, str(i % 2), (3 + 2*i, 5 + i)))
    result = {'heldout': evaluate(cases), 'controls': {}, 'seed': 110207}
    for fault in ('arrow', 'hint', 'conflict'):
        outcomes = []
        for i in range(16):
            labels = ''.join(rng.sample('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 6))
            image, _ = scene(1, labels, scale=1+i%3, shift=(3+2*i, 5+i), fault=fault)
            outcomes.append(follow(image, labels[0], {labels[1]: str(i%2)})['status'])
        result['controls'][fault] = {'abstained': outcomes.count('abstain'), 'activated': outcomes.count('ok'), 'total': 16}
    return result


if __name__ == '__main__':
    print(json.dumps(run_original() if '--original' in sys.argv else run(), sort_keys=True))
