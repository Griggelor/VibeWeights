"""Reproduzierbarer künstlicher Videoversuch ohne fremde Medien."""
import json
import numpy as np
from vibeweights.events11ag import Ablaufprognose, farborte


def szene(seed, tempo=1., verdeckung=False, kamera=False):
    """Vier Gegenwelten mit gemeinsamer Szene und gleichen Endbildern."""
    rng = np.random.default_rng(seed)
    h = w = 40
    hintergrund = rng.uniform(.02, .20, (h, w, 3))
    x, y = int(rng.integers(16, 24)), int(rng.integers(15, 25))
    gx, gy = 6, 6
    amplitude = int(rng.integers(4, 7))
    n = int(rng.choice([13, 17, 21]))
    phasen = np.linspace(0, 1, n)
    zeiten = phasen * tempo + 5.0
    # Eine feste Verdeckungsmaske pro Zeitpunkt gilt für alle Gegenwelten.
    masken = rng.random((n, 3, 3)) < .30 if verdeckung else np.zeros((n, 3, 3), bool)
    masken[:, 1, 1] = False
    masken[0] = masken[-1] = False
    clips = []
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        frames = []
        for i, p in enumerate(phasen):
            abstand = (a if p <= .5 else b) * amplitude * np.sin(2 * np.pi * p if p <= .5 else 2 * np.pi * (p - .5))
            dx = int(round(2 * p)) if kamera else 0
            dy = int(round(p)) if kamera else 0
            bild = np.roll(hintergrund, (dy, dx), axis=(0, 1)).copy()
            bild[gy+dy-1:gy+dy+2, gx+dx-1:gx+dx+2] = [.1, .9, .1]
            ox = x + dx + int(round(abstand))
            region = bild[y+dy-1:y+dy+2, ox-1:ox+2]
            region[~masken[i]] = [.9, .1, .1]
            frames.append(bild)
        clips.append(np.stack(frames))
    return clips, zeiten


def fortsetzung(label):
    """Erst nach der Prognose freigegebene Verschiebung in Bildbreiten."""
    return np.array([(-1, -1, 1, 1)[label], (-1, 1, -1, 1)[label]], float) * (3 / 40)


def fortsetzungsbild(letztes_bild, label):
    """Nach der Prognose das nächste RGB-Bild der kontrollierten Welt zeichnen."""
    bild = letztes_bild.copy()
    rot = (bild[..., 0] > .65) & (bild[..., 1] < .35) & (bild[..., 2] < .35)
    yy, xx = np.where(rot)
    if len(xx) != 9:
        raise ValueError('Endbild muss eine vollständige rote Marke enthalten')
    bild[rot] = [.2, .2, .2]
    bewegung = np.rint(fortsetzung(label) * bild.shape[1]).astype(int)
    bild[yy + bewegung[1], xx + bewegung[0]] = [.9, .1, .1]
    return bild


def unterricht(anzahl=96, seed=1000):
    folgen, ziele = [], []
    for s in range(seed, seed + anzahl):
        clips, t = szene(s)
        for label, clip in enumerate(clips):
            folgen.append((clip, t))
            ziele.append(fortsetzung(label))
    return Ablaufprognose().lernen(folgen, ziele)


def pruefen(modell, seed, anzahl, variante='normal'):
    richtig, fehler, endpunkte = 0, [], True
    for s in range(seed, seed + anzahl):
        clips, t = szene(s, tempo=2.5 if variante == 'tempo' else 1.,
                         verdeckung=variante == 'verdeckung', kamera=variante == 'kamera')
        endpunkte &= all(np.array_equal(clips[0][j], c[j]) for c in clips[1:] for j in (0, -1))
        rng = np.random.default_rng(s + 900000)
        permutation = rng.permutation(len(t))
        for label, clip in enumerate(clips):
            eingabe, uhr = clip, t
            if variante == 'einzelbild':
                eingabe, uhr = clip[-1:], t[-1:]
            elif variante == 'umgekehrt':
                eingabe = clip[::-1]
            elif variante == 'gemischt':
                eingabe = clip[permutation]
            # Die Funktion erhält ausschließlich die beobachtete Folge und Zeitstempel.
            prognose = modell.vorhersagen(eingabe, uhr)
            # Erst jetzt wird die verborgene Fortsetzung aufgedeckt.
            naechstes_bild = fortsetzungsbild(clip[-1], label)
            wahr = farborte(naechstes_bild[None])[0] - farborte(clip[-1:])[0]
            richtig += int(np.array_equal(prognose >= 0, wahr >= 0))
            # Fehler des nächsten relativen Orts ist gleich dem Verschiebungsfehler.
            fehler.append(float(np.linalg.norm(prognose - wahr)))
    gesamt = 4 * anzahl
    return {'richtig': richtig, 'gesamt': gesamt, 'quote': richtig / gesamt,
            'ortsfehler_bildbreiten': float(np.mean(fehler)), 'gleiche_endbilder': bool(endpunkte)}


def run():
    modell = unterricht()
    namen = ('normal', 'einzelbild', 'umgekehrt', 'gemischt', 'tempo', 'verdeckung', 'kamera')
    werte = {name: pruefen(modell, 30000, 64, name) for name in namen}
    n = werte['normal']
    bestanden = (n['quote'] >= .85 and n['ortsfehler_bildbreiten'] <= .15
                  and all(werte[k]['quote'] >= .75 and werte[k]['ortsfehler_bildbreiten'] <= .20
                          for k in ('tempo', 'verdeckung', 'kamera'))
                  and werte['einzelbild']['quote'] <= .35
                  and n['quote'] - werte['umgekehrt']['quote'] >= .30
                  and n['quote'] - werte['gemischt']['quote'] >= .20
                  and all(v['gleiche_endbilder'] for v in werte.values()))
    return {'trainingsszenen': 96, 'pruefszenen_je_panel': 64, 'ergebnisse': werte,
            'vorabkriterien_erfuellt': bool(bestanden)}


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True, ensure_ascii=False))
