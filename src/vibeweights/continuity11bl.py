"""Session-local qualification of a fully replayable Studio continuation."""
import hashlib
import json
import math
import time

from .campus11au import read, seal
from .life11ay import Life
from .child11ba import Child
from .compiler11bb import verify_child
from .dialog11bb import lab
from .questions11bc import read_policy

BASE = '16521-free-8192'
ROOT_TOKEN = '9eb62076e6e38ccb33887dea26d745eb81d47ed5acb82ac57473d3ba32814df6'
PARENT = '9b035169e96a8b6bba981fe9b298c2c7f6d7a9ee2004064ce5a73e14460695c5'
LESSON = '1a242fbe849179f945c1697fcdaafa618a35f15ffe98e59f70a91958fa98e065'


def checked(path, expected):
    data = path.read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('Abweichender Lernstand im Messlabor.')
    return data


def materials(parent_path, lesson_path):
    raw = checked(parent_path, PARENT)
    child = Child(json.loads(raw))
    lesson = verify_child(json.loads(checked(lesson_path, LESSON)), child, raw)
    if child.parent != ROOT_TOKEN:
        raise ValueError('Falscher Laborursprung.')
    return child, lesson


def check_row(row, state):
    if (type(row.get('step')) is not int or row['step'] != state.plan.t
            or type(row.get('seed')) is not int or row['seed'] != state.seed
            or row.get('mode') != state.plan.mode or row.get('token') != seal(*state.export())):
        raise ValueError('Katalog und geladener Zustand stimmen nicht überein.')


def eligible(key, row):
    return bool(key and key.startswith('s-') and row['seed'] == 16521
                and row['mode'] == 'free' and row['step'] > 8192)


def qualify(app, seconds=30.):
    """Do not use the untrusted catalogue parent pointer as proof of descent."""
    if not eligible(app.current, app.row):
        raise ValueError('Eine frei weitergelernte Kopie von 16521 laden.')
    start = time.monotonic()
    child, lesson = materials(app.child_file, app.extension_file)
    read_policy(app.policy, LESSON)
    check_row(app.row, app.model)
    check_row(app.catalogue()[app.current], app.model)
    read(app.local / (app.current+'.npz'), app.row['token'])
    base = Life.restore(app.data, *read(app.root/'data/states'/(BASE+'.npz'), ROOT_TOKEN))
    check_row(app.rows[BASE], base)
    count = app.model.plan.t - base.plan.t
    for _ in range(count):
        if time.monotonic() - start > seconds:
            raise TimeoutError('Zeit für die unabhängige Wiederholung überschritten.')
        base.step()
    if seal(*base.export()) != app.row['token']:
        raise ValueError('Keine identische freie Fortsetzung. Labor bleibt getrennt.')
    # These are end-to-end canaries on the active state, including AY and BB routes.
    probes = [('Umfang Rechteck 6 9', 30), ('CHSH 45 Grad 1', 2*math.sqrt(2)),
              ('Reinheit nach Dephasierung 0,5 0', .625), ('Filmszene 1 2', -19.442),
              ('Messnotiz X Plus 10 % | 1 0 0', .9), ('Messnotiz Y Minus 20 % | 0 1 0', .2)]
    for text, expected in probes:
        r = lab(app.model, child, lesson, text)
        if r['kind'] != 'result' or not math.isclose(r['value'], expected, abs_tol=.00002):
            raise ValueError('Kontrollrechnung fehlgeschlagen.')
    for text in ('CHSH Wert 0,25 1', 'Messnotiz X Y Plus 10 % | 1 0 0'):
        if lab(app.model, child, lesson, text)['kind'] != 'missing':
            raise ValueError('Unsichere Auswahl ohne Rückfrage.')
    check_row(app.row, app.model)
    return dict(key=app.current, token=app.row['token'], replayed=count,
                controls=len(probes)+2, anchor=ROOT_TOKEN)
