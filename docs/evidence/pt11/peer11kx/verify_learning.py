"""Cross-check released LA, LE, LG and LH aggregates without importing the learners.

Raw data, exact schools' deltas and compressed payloads are absent. Their
individual outcomes or compressed lengths cannot be reconstructed here.
"""
import json
from pathlib import Path
import sys


KL = 'a3ab1942840732b4f5ebcfbce9e9e5472a741069966517821168544f0d9ebc24'
MODES = ('all', 'half', 'none')
ARMS = {
    'direct': 'own mutual project single proposed positive sparse',
    'la': 'own hard self sparse project mutual',
    'le': 'hard self sparse mutual la_hard la_self la_sparse la_mutual',
    'lg': 'hard soft selected early latest partial shifted',
}
SCHEMAS = {'la': 'sparse', 'le': 'cumulative', 'lg': 'moment', 'lh': 'compact'}


def require(condition, what):
    if not condition:
        raise ValueError('learning archive mismatch: ' + what)


def fields(row, names, context):
    require(type(row) is dict and set(row) == set(names.split()), context + ' fields')


def numbers(value, context):
    if type(value) is list:
        for element in value:
            numbers(element, context)
    elif type(value) is dict:
        for key, element in value.items():
            numbers(element, context + '/' + key)
    else:
        require(type(value) is int, context + ' non-integer')


def read(folder, name):
    raw = (folder / (name + '.json')).read_bytes()
    doc = json.loads(raw)
    require(json.dumps(doc, sort_keys=True, separators=(',', ':')).encode('ascii') + b'\n' == raw,
            name + ' noncanonical JSON')
    meta = dict(schema='vw-' + SCHEMAS[name] + '-1', published=0)
    if name != 'lg':
        meta.update(development=True, kl=KL)
        require(doc['development'] is True, name + ' development flag')
    require(type(doc['published']) is int and
            {k: v for k, v in doc.items() if k not in ('kk', 'ks')} == meta, name + ' provenance')
    for key in ('kk', 'ks'):
        numbers(doc[key], name + '/' + key)
    return doc


def check_scores(record, name, phases, schools):
    scores, margins = record['scores'], record['schools']
    keys, comparisons = set(), set()
    for phase, n in phases.items():
        kind = 'direct' if phase == 'direct' else name
        main = 'selected' if kind == 'lg' else 'sparse'
        base = {'lg': 'hard', 'direct': 'own'}.get(kind, 'self')
        for mode in MODES:
            prefix = f'{phase}/{mode}/'
            local = scores[prefix+base]['hits']
            for arm in ARMS[kind].split():
                key = prefix + arm
                keys.add(key)
                row = scores[key]
                fields(row, 'n hits changed repairs harms net four', key)
                r, h, hits = row['repairs'], row['harms'], row['hits']
                require(row['n'] == n and 0 <= hits <= n and 0 <= r <= n-local and 0 <= h <= local
                        and r+h <= row['changed'] <= n-local+h
                        and row['net'] == hits-local == r-h and row['four'] == r-4*h
                        and (arm != base or row['changed'] == 0), name + ' ' + key)
                if arm in ('own', 'hard', 'self', 'la_hard', 'la_self'):
                    require(row == scores[f'{phase}/all/{arm}'], name + ' local paths ' + key)
                if arm != main:
                    comparison = prefix + main + '-' + arm
                    comparisons.add(comparison)
                    m = margins[comparison]
                    fields(m, 'schools wins losses net drop_two', comparison)
                    w, l = m['wins'], m['losses']
                    cap = n // schools
                    best = m['net'] - m['drop_two']
                    require(m['schools'] == schools and min(w, l) >= 0 and w+l <= schools
                            and m['net'] == scores[prefix+main]['hits']-hits
                            and w-l*cap <= m['net'] <= w*cap-l
                            and -2*cap <= best <= min(2, w)*cap
                            and (w < 2 or best >= 2)
                            and schools*best >= 2*m['net'], name + ' ' + comparison)
    require(keys == set(scores) and comparisons == set(margins), name + ' phases')
    for mode in MODES:
        for arm in ARMS[name].split():
            # The first and last lessons are disjoint subsets of later.
            mid = {k: scores[f'later/{mode}/{arm}'][k] - sum(
                scores[f'later{t}/{mode}/{arm}'][k] for t in (2, 11))
                for k in ('changed', 'hits', 'repairs', 'harms')}
            require(0 <= mid['repairs'] <= mid['hits'] <= 2048 - mid['harms']
                    and 0 <= mid['harms'] <= mid['changed']-mid['repairs']
                    and mid['changed'] <= 2048, name + ' middle lessons ' + arm)


def crosscheck(a, e, g, phases):
    # Reference choices differ (LA self, LE self, LG hard), so compare
    # identical predictions' hit counts, not relative repairs and harms.
    for phase in phases:
        for mode in MODES:
            p = f'{phase}/{mode}/'
            def hits(table, arm):
                return table['scores'][p+arm]['hits']
            require(hits(a, 'own') == hits(e, 'hard') == hits(g, 'hard'), p + ' hard JO')
            require(hits(e, 'mutual') == hits(g, 'soft'), p + ' soft mutual')
            for arm in ('self', 'hard', 'sparse', 'mutual'):
                require(hits(a, arm) == hits(e, 'la_'+arm), p + ' LA replay ' + arm)
    for mode in MODES:
        links = g['competition'][mode]
        fields(links, 'selected early shifted latest partial', 'LG links')
        require(0 <= links['selected'] == links['shifted'] <= links['early']
                and all(0 <= v <= 16*8 for v in links.values()), mode + ' LG links')
        c = a['competition'][mode]
        require(min(c.values()) >= 0 and c['projections'] == 16*12
                and c['joint_trials'] == 3072 and c['direct_predictions'] == 3072*7
                and c['rows'] == 16*12*8 and c['dots'] == 16*8*8*sum(range(2, 26, 2))
                and c['drop_trials'] == 16*c['rows'] and c['ablation_predictions'] == 3*c['drop_trials']
                and c['joint_changes'] == a['scores'][f'direct/{mode}/sparse']['changed']
                and c['joint_new_correct']+c['joint_new_harm'] <= c['joint_new_winner'] <= c['joint_changes']
                and c['joint_only_change'] <= c['joint_new_winner']
                and c['active_rows'] + c['both_signs'] == c['positive_edges'] + c['negative_edges']
                <= c['proposed_edges'] <= min(2*c['rows'], c['dense_edges'])
                and c['drop_repairs'] + c['drop_harms'] <= c['drop_changes'] <= c['drop_trials'],
                mode + ' LA competition')
        if 'fixed2' in phases:
            require(c['still_exclusive'] <= c['still_correct'] <= c['initial_repairs']
                    == a['scores'][f'fixed2/{mode}/sparse']['repairs']
                    and c['still_exclusive'] <= a['scores'][f'fixed12/{mode}/sparse']['repairs'],
                    mode + ' LA retention')
    require(set(a['competition']) == set(g['competition']) == set(MODES), 'competition groups')


def costs(a, e, g, h, kk):
    requests = 16*(160 + 160*kk)
    portable = 16*(12*3 + 11*11)
    require(a['cost'] == dict(receivers=16, restarts=16, students=16*11, updates=16*11*10,
            teacher_responses=16*10*32, student_bytes=16*(12+2048*8*4), clean_rebuilds=16*12,
            post_predictions=12*requests, portable_heads=portable,
            portable_predictions=portable*(80 if kk else 16)), 'LA costs')
    require(e['cost'] == dict(receivers=16, restarts=16, students=16*8, updates=16*8*10,
            hard_verified=16*11, soft_verified=16*11*7, teaching_scores=16*7*32,
            audit_teaching_scores=16*7*32*11, audit_predictions=requests,
            cumulative_predictions=8*requests, la_predictions=8*requests), 'LE costs')
    # Uncompressed NPZ overhead includes the 32-byte state binding. LG
    # replaces "moments" with "signed" in both ZIP filename headers.
    require(g['cost'] == dict(checked=16*16*11, clean=16*11, moment_heads=16*16,
            updates=16*16*10, restarts=16, initial_bytes=16*(798+8*2048*(48+16*8))), 'LG costs')
    require({k:v for k,v in h.items() if k != 'storage'} ==
            dict(restarts=16, states=16*11, heads=16*11*8, withdrawals=16*11,
                 round_trips=16*3*2*3), 'LH costs')
    for row, n in zip(e['storage'], range(48, 209, 16), strict=True):
        require(row == dict(examples=n, factor=2048*n*8, moments=2048*64*8,
                portable_head=65548, raw_i16=2048*n*2, single_npz=800+8*2048*(n+8),
                shared_npz=800+8*2048*(n+64)), 'LE storage')
    previous = (0, 0, 0)
    for row, pos in zip(h['storage'], (0, 5, 10), strict=True):
        fields(row, 'examples active minimum maximum width receivers hard shared', 'LH storage')
        old = e['storage'][pos]
        n, active = row['examples'], row['active']
        lo, hi = row['minimum'], row['maximum']
        require(n == old['examples'] and row['width'] == 2048 and row['receivers'] == 16
                and 0 < lo <= hi <= 2048 and 15*lo+hi <= active <= lo+15*hi
                and all(x >= y for x,y in zip((lo, hi, active), previous)), 'LH feature growth')
        previous = (lo, hi, active)
        for key, channels, reference in [('hard', 8, 'single_npz'), ('shared', 64, 'shared_npz')]:
            block = row[key]
            sizes, wins = block['bytes'], block['smaller_than']
            fields(sizes, 'npz compact_npz compressed_npz compact_zip', 'LH bytes')
            fields(wins, 'npz compact_npz compressed_npz', 'LH comparisons')
            require(sizes['npz'] == 16*old[reference] and min(sizes.values()) > 0
                    and sizes['compact_npz'] == 16*1556 + active*8*(n+channels), 'LH NPZ')
            for other, count in wins.items():
                diff = sizes[other]-sizes['compact_zip']
                require(0 <= count <= 16 and (count or diff <= 0)
                        and (count != 16 or diff >= 16), 'LH byte advantage')


def verify(folder: Path):
    docs = {name: read(folder, name) for name in SCHEMAS}
    for group in ('kk', 'ks'):
        a, e, g, h = (docs[name][group] for name in ('la', 'le', 'lg', 'lh'))
        phases = dict(later=2560, later2=256, later11=256)
        if group == 'kk':
            phases.update(fixed2=1280, fixed12=1280)
        for name, record in [('la', a), ('le', e), ('lg', g)]:
            check_scores(record, name, phases | (dict(direct=3072) if name == 'la' else {}),
                         8 if group == 'kk' else 16)
        crosscheck(a, e, g, phases)
        costs(a, e, g, h, group == 'kk')


if __name__ == '__main__':
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
    print('PT11LA/LE/LG/LH archive cross-check OK')
