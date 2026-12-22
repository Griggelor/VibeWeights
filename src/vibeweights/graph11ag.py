"""Reader for the controlled raster grammar documented in GRAPH11AG.md."""
from collections import deque
from math import hypot

import numpy as np
from PIL import Image, ImageDraw, ImageFont

YELLOW = (255, 220, 0)
BLUE = (0, 80, 220)
RED = (220, 0, 0)
PINK = (255, 180, 230)


def components(mask):
    seen = np.zeros(mask.shape, bool)
    result = []
    h, w = mask.shape
    for y, x in zip(*np.where(mask)):
        if seen[y, x]:
            continue
        seen[y, x] = True
        q = deque([(int(y), int(x))])
        pts = []
        while q:
            yy, xx = q.popleft()
            pts.append((yy, xx))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = yy + dy, xx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
        result.append(np.asarray(pts))
    return result


def bounds(p):
    return int(p[:, 1].min()), int(p[:, 0].min()), int(p[:, 1].max()), int(p[:, 0].max())


def read_glyph(im, box, alphabet, strict=False):
    x0, y0, x1, y1 = box
    ink = np.max(im[y0:y1 + 1, x0:x1 + 1], axis=2) < 160
    if not ink.any():
        return None
    ys, xs = np.where(ink)
    ink = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    font = ImageFont.load_default()
    scores = []
    for char in alphabet:
        canvas = Image.new('RGB', (32, 32), 'white')
        ImageDraw.Draw(canvas).text((2, 2), char, font=font, fill='black')
        ref = np.max(np.asarray(canvas), axis=2) < 160
        yy, xx = np.where(ref)
        ref = ref[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
        # Require a common integer scale so a narrow I cannot be a squashed T.
        if strict and not any(ink.shape == (ref.shape[0] * k, ref.shape[1] * k) for k in range(1, 5)):
            continue
        # Resize the binary template to the observed glyph size.
        ref = np.asarray(Image.fromarray(ref).resize((ink.shape[1], ink.shape[0]), Image.Resampling.NEAREST), bool)
        scores.append((np.mean(ref != ink), char))
    scores.sort()
    if not scores:
        return None
    if scores[0][0] > .12 or (len(scores) > 1 and scores[1][0] - scores[0][0] < .025):
        return None
    return scores[0][1]


def read_graph(image, legacy=False):
    """Return image-derived nodes and edges, or a reason for abstention."""
    im = np.asarray(image.convert('RGB') if hasattr(image, 'convert') else image, dtype=np.uint8)
    if im.ndim != 3 or im.shape[2] != 3:
        return {'error': 'invalid image'}
    mask = lambda color: np.all(im == color, axis=2)
    nodes = []
    for p in components(mask(YELLOW)):
        box = bounds(p)
        x0, y0, x1, y1 = box
        if len(p) < 30 or x1-x0 < 16 or y1-y0 < 12:
            continue
        glyph = read_glyph(im, box, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', strict=not legacy)
        if glyph is None:
            return {'error': 'unreadable node'}
        nodes.append({'name': glyph, 'center': ((x0 + x1) / 2, (y0 + y1) / 2), 'box': box})
    if len(nodes) < 2 or len({n['name'] for n in nodes}) != len(nodes):
        return {'error': 'missing or duplicate nodes'}
    scale = np.median([n['box'][2] - n['box'][0] + 1 for n in nodes]) / 33
    lines = components(mask(BLUE))
    red = np.argwhere(mask(RED))
    edges = []
    for p in lines:
        if len(p) < 5:
            continue
        # Extremal line pixels are nearest to the two attached node boxes.
        def box_dist(point, box):
            x, y = point
            a, b, c, d = box
            return hypot(max(a-x, 0, x-c), max(b-y, 0, y-d))
        distances = []
        for n in nodes:
            ds = [box_dist((int(x), int(y)), n['box']) for y, x in p]
            distances.append(min(ds))
        near = sorted(range(len(nodes)), key=lambda i: distances[i])[:2]
        if distances[near[1]] > 4 * scale:
            return {'error': 'unattached edge'}
        a, b = [nodes[i] for i in near]
        # Arrow wings sit close to the line and closer to its destination.
        pp = p[::max(1, len(p)//100)]
        wings = []
        for y, x in red:
            if np.min((pp[:, 0]-y)**2 + (pp[:, 1]-x)**2) <= (12 * scale) ** 2:
                wings.append((x, y))
        if not wings:
            return {'error': 'missing arrow'}
        mx, my = np.mean(wings, axis=0)
        da = hypot(mx-a['center'][0], my-a['center'][1])
        db = hypot(mx-b['center'][0], my-b['center'][1])
        if abs(da-db) < 5 * scale:
            return {'error': 'ambiguous arrow'}
        source, target = (a, b) if da > db else (b, a)
        edges.append({'source': source['name'], 'target': target['name'], 'condition': None,
                      'mid': tuple(np.mean(p[:, ::-1], axis=0))})
    if not edges:
        return {'error': 'missing edges'}
    for p in components(mask(PINK)):
        box = bounds(p)
        if len(p) < 10 or (not legacy and (box[2]-box[0] < 8 * scale or box[3]-box[1] < 8 * scale)):
            continue
        label = read_glyph(im, box, '01', strict=not legacy)
        if label is None:
            return {'error': 'unreadable condition'}
        x0, y0, x1, y1 = box
        center = ((x0+x1)/2, (y0+y1)/2)
        ranked = sorted((hypot(center[0]-e['mid'][0], center[1]-e['mid'][1]), i) for i, e in enumerate(edges))
        if ranked[0][0] > 28 * scale or (len(ranked) > 1 and ranked[1][0]-ranked[0][0] < 2 * scale):
            return {'error': 'ambiguous condition'}
        e = edges[ranked[0][1]]
        if e['condition'] is not None:
            return {'error': 'contradictory conditions'}
        e['condition'] = label
    for node in nodes:
        outgoing = [e for e in edges if e['source'] == node['name']]
        conditions = [e['condition'] for e in outgoing]
        if len(outgoing) > 1 and (None in conditions or len(set(conditions)) != len(conditions)):
            return {'error': 'missing or contradictory branch conditions'}
    return {'nodes': [n['name'] for n in nodes],
            'edges': [{k: e[k] for k in ('source', 'target', 'condition')} for e in edges]}


def follow(image, start, choices, legacy=False):
    graph = read_graph(image, legacy=legacy)
    if 'error' in graph:
        return {'status': 'abstain', 'reason': graph['error']}
    if start not in graph['nodes']:
        return {'status': 'abstain', 'reason': 'unknown start'}
    path = [start]
    while True:
        outgoing = [e for e in graph['edges'] if e['source'] == path[-1]]
        if not outgoing:
            return {'status': 'ok', 'next': path[1] if len(path) > 1 else None, 'path': path}
        eligible = [e for e in outgoing if e['condition'] is None or choices.get(path[-1]) == e['condition']]
        if len(eligible) != 1:
            return {'status': 'abstain', 'reason': 'missing or conflicting choice'}
        nxt = eligible[0]['target']
        if nxt in path:
            return {'status': 'abstain', 'reason': 'cycle'}
        path.append(nxt)
