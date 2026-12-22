"""Reader for the deliberately restricted PT11AH raster grammar."""
from math import hypot
import numpy as np
from vibeweights.graph11ag import components, bounds

NODE = (104, 190, 160)
LINE = (98, 81, 170)
ARROW = (236, 132, 45)
LABEL = (100, 195, 220)
INK = (20, 30, 40)
# Built-in bitmap alphabet: independent of installed fonts and Pillow versions.
FONT = {
'A': ('01110','10001','10001','11111','10001','10001','10001'),
'B': ('11110','10001','10001','11110','10001','10001','11110'),
'C': ('01111','10000','10000','10000','10000','10000','01111'),
'D': ('11110','10001','10001','10001','10001','10001','11110'),
'E': ('11111','10000','10000','11110','10000','10000','11111'),
'F': ('11111','10000','10000','11110','10000','10000','10000'),
'G': ('01111','10000','10000','10111','10001','10001','01111'),
'H': ('10001','10001','10001','11111','10001','10001','10001'),
'0': ('01110','10001','10011','10101','11001','10001','01110'),
'1': ('00100','01100','00100','00100','00100','00100','01110'),
}


def glyph(im, box, alphabet):
    x0, y0, x1, y1 = box
    ink = np.all(im[y0:y1+1, x0:x1+1] == INK, axis=2)
    if not ink.any():
        return None
    yy, xx = np.where(ink)
    ink = ink[yy.min():yy.max()+1, xx.min():xx.max()+1]
    matches = []
    for char in alphabet:
        ref = np.array([[v == '1' for v in row] for row in FONT[char]])
        ys, xs = np.where(ref)
        ref = ref[ys.min():ys.max()+1, xs.min():xs.max()+1]
        for scale in range(1, 5):
            if np.array_equal(ink, np.repeat(np.repeat(ref, scale, 0), scale, 1)):
                matches.append(char)
    return matches[0] if len(matches) == 1 else None


def read_graph(image):
    im = np.asarray(image.convert('RGB') if hasattr(image, 'convert') else image)
    if im.ndim != 3 or im.shape[2] != 3:
        return {'error': 'invalid image'}
    def regions(color, minimum):
        return [p for p in components(np.all(im == color, axis=2)) if len(p) >= minimum]
    nodes = []
    for p in regions(NODE, 50):
        box = bounds(p)
        name = glyph(im, box, 'ABCDEFGH')
        if name is None:
            return {'error': 'unreadable node'}
        nodes.append({'name': name, 'box': box})
    if len(nodes) < 2 or len(set(n['name'] for n in nodes)) != len(nodes):
        return {'error': 'missing or duplicate nodes'}
    def dist(p, box):
        y, x = p
        a, b, c, d = box
        return hypot(max(a-x, 0, x-c), max(b-y, 0, y-d))
    lines = regions(LINE, 10)
    arrows = regions(ARROW, 5)
    labels = regions(LABEL, 20)
    if not lines or len(arrows) != len(lines):
        return {'error': 'missing lines or arrows'}
    edges = []
    for line in lines:
        distances = [min(dist(p, n['box']) for p in line) for n in nodes]
        near = sorted(range(len(nodes)), key=lambda i: distances[i])[:2]
        if distances[near[1]] > 4:
            return {'error': 'unattached edge'}
        edges.append({'line': line, 'nodes': near, 'condition': None, 'arrow': None})
    def closest(point, line):
        return float(np.sqrt(np.min(np.sum((line-point)**2, axis=1))))
    for arrow in arrows:
        point = np.mean(arrow, axis=0)
        ranked = sorted((closest(point, e['line']), i) for i, e in enumerate(edges))
        if ranked[0][0] > 15 or (len(ranked) > 1 and ranked[1][0]-ranked[0][0] < 2):
            return {'error': 'ambiguous arrow'}
        edge = edges[ranked[0][1]]
        if edge['arrow'] is not None:
            return {'error': 'multiple arrows'}
        edge['arrow'] = point
    for p in labels:
        box = bounds(p)
        condition = glyph(im, box, '01')
        if condition is None:
            return {'error': 'unreadable condition'}
        point = np.mean(p, axis=0)
        ranked = sorted((closest(point, e['line']), i) for i, e in enumerate(edges))
        if ranked[0][0] > 25 or (len(ranked) > 1 and ranked[1][0]-ranked[0][0] < 2):
            return {'error': 'ambiguous condition'}
        e = edges[ranked[0][1]]
        if e['condition'] is not None:
            return {'error': 'multiple conditions'}
        e['condition'] = condition
    result = []
    for e in edges:
        if e['arrow'] is None:
            return {'error': 'missing arrow'}
        a, b = [nodes[i] for i in e['nodes']]
        da, db = dist(e['arrow'], a['box']), dist(e['arrow'], b['box'])
        if abs(da-db) < 5:
            return {'error': 'ambiguous direction'}
        source, target = (a, b) if da > db else (b, a)
        result.append({'source': source['name'], 'target': target['name'], 'condition': e['condition']})
    for n in nodes:
        out = [e['condition'] for e in result if e['source'] == n['name']]
        if len(out) > 1 and (None in out or len(set(out)) != len(out)):
            return {'error': 'invalid branch conditions'}
    return {'nodes': [n['name'] for n in nodes], 'edges': result}


def follow(image, start, choices):
    graph = read_graph(image)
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
