"""Controlled PT11AH scenes and deterministic, explicitly invoked scoring."""
import argparse
import json
import math
import random
from PIL import Image, ImageDraw
from vibeweights import diagram11ah as reader
from vibeweights.graph11ag import read_graph as old_read, follow as old_follow


def draw_glyph(draw, x, y, char, broken=False):
    rows = reader.FONT[char] if not broken else ('10101','01010','10101','01010','10101','01010','10101')
    for dy, row in enumerate(rows):
        for dx, bit in enumerate(row):
            if bit == '1':
                draw.rectangle((x+2*dx, y+2*dy, x+2*dx+1, y+2*dy+1), fill=reader.INK)


def scene(seed, fault=None):
    rng = random.Random(seed)
    labels = rng.sample('ABCDEFGH', 6)
    # Two real branches; their lengths and optional merging change by case.
    links = [(0,1,'0'), (0,2,'1')]
    if seed % 2:
        links += [(1,3,None), (2,4,None)]
        ends = (3,4)
    else:
        links += [(1,3,None)]
        ends = (3,2)
    if seed % 3:
        links += [(ends[0],5,None), (ends[1],5,None)]
    used = sorted({i for a,b,_ in links for i in (a,b)})
    positions = [(60,120), (180,50), (180,190), (310,50), (310,190), (440,120)]
    if seed & 4:
        positions = [(500-x,y) for x,y in positions]
    if seed & 8:
        positions = [(x,240-y) for x,y in positions]
    im = Image.new('RGB',(500,240),'white')
    d = ImageDraw.Draw(im)
    segments = []
    for a,b,c in links:
        x,y = positions[a]; X,Y = positions[b]
        # Distinct ports prevent separate edges from touching at branches/merges.
        side = 1 if X > x else -1
        p = (x+side*22, y+(8 if Y>y else -8 if Y<y else 0))
        q = (X-side*22, Y+(-8 if Y>y else 8 if Y<y else 0))
        d.line((p,q), fill=reader.LINE, width=2)
        segments.append((p,q,c))
    for p,q,c in segments:
        dx,dy=q[0]-p[0],q[1]-p[1]; length=math.hypot(dx,dy)
        nx,ny=-dy/length,dx/length
        ax,ay=p[0]+.76*dx+nx*7,p[1]+.76*dy+ny*7
        ux,uy=dx/length,dy/length
        d.polygon([(ax+ux*5,ay+uy*5), (ax-ux*4+nx*4,ay-uy*4+ny*4), (ax-ux*4-nx*4,ay-uy*4-ny*4)],fill=reader.ARROW)
        if c is not None:
            mx,my=p[0]+.48*dx-nx*17,p[1]+.48*dy-ny*17
            x,y=round(mx)-8,round(my)-10
            d.rectangle((x,y,x+16,y+19),fill=reader.LABEL)
            draw_glyph(d,x+3,y+3,c, fault == 'condition' and c == '0')
    for i in used:
        x,y=positions[i]
        d.rectangle((x-22,y-15,x+22,y+15),fill=reader.NODE)
        draw_glyph(d,x-5,y-7,labels[i],fault == 'node' and i == 0)
    return im, labels, links, used


def evaluate(seeds, faults=()):
    result = {name: {'total': 0, 'nodes': 0, 'edges': 0, 'next': 0, 'path': 0, 'abstain': 0, 'wrong_active': 0}
              for name in ('new','old')}
    controls = {name: {'total': 0, 'abstain': 0, 'active': 0} for name in ('new','old')}
    for seed in seeds:
        image, labels, links, used = scene(seed)
        choice = str(seed % 2)
        path = [0]
        while True:
            outs = [b for a,b,c in links if a == path[-1] and (c is None or c == choice)]
            if not outs: break
            path.append(outs[0])
        expected = [labels[i] for i in path]
        expected_edges = {(labels[a],labels[b],c) for a,b,c in links}
        for name, read, follow in (('new',reader.read_graph,reader.follow), ('old',old_read,old_follow)):
            graph = read(image)
            answer = follow(image,labels[0],{labels[0]:choice})
            row=result[name]; row['total']+=1
            row['nodes'] += set(graph.get('nodes',[])) == {labels[i] for i in used}
            row['edges'] += {(e['source'],e['target'],e['condition']) for e in graph.get('edges',[])} == expected_edges
            row['next'] += answer.get('next') == expected[1]
            row['path'] += answer.get('path') == expected
            row['abstain'] += answer['status'] == 'abstain'
            row['wrong_active'] += answer['status'] == 'ok' and answer.get('path') != expected
    for seed, fault in faults:
        image, labels, _, _ = scene(seed, fault)
        for name, follow in (('new',reader.follow),('old',old_follow)):
            answer = follow(image,labels[0],{labels[0]:str(seed%2)})
            row=controls[name]; row['total']+=1
            row['abstain'] += answer['status'] == 'abstain'
            row['active'] += answer['status'] == 'ok'
    return {'scenes':result,'unreadable_controls':controls}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--measure',action='store_true',help='run held-out measurement only after approval')
    args=parser.parse_args()
    if args.measure:
        rng=random.Random(110211)
        seeds=rng.sample(range(100000,10000000),72)
        result=evaluate(seeds[:48], [(s,'node' if i%2==0 else 'condition') for i,s in enumerate(seeds[48:])])
        result['panel']='heldout'; result['seed']=110211
    else:
        result=evaluate(range(101,109), [(201,'node'),(202,'condition')])
        result['panel']='development'
    print(json.dumps(result,sort_keys=True))

if __name__ == '__main__': main()
