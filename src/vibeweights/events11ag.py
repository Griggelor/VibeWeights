"""Kleiner austauschbarer Bildfolgenleser mit gelerntem Prognoseausgang."""
import numpy as np


def farborte(bilder):
    """Mittelpunkte roter und grüner Bildbereiche, je Bild relativ zur Bildgröße.

    Für anders gestaltete Videos kann ein anderer Bildencoder übergeben werden.
    Die grüne Marke dient hier als beobachtbarer Bezug für Kamerabewegungen.
    """
    a = np.asarray(bilder, dtype=float)
    if a.ndim != 4 or a.shape[-1] != 3 or len(a) < 1 or min(a.shape[1:3]) < 2:
        raise ValueError('nichtleere RGB-Bildfolge erwartet')
    if not np.isfinite(a).all() or a.min() < 0 or a.max() > 1:
        raise ValueError('RGB-Werte müssen endlich und zwischen null und eins sein')
    h, w = a.shape[1:3]
    yy, xx = np.indices((h, w))
    result = []
    for bild in a:
        punkt = []
        for c, d in ((0, 1), (1, 0)):
            maske = (bild[..., c] > .65) & (bild[..., d] < .35) & (bild[..., 2] < .35)
            if not maske.any():
                raise ValueError('Farbmarke nicht sichtbar')
            punkt.extend((xx[maske].mean() / w, yy[maske].mean() / h))
        result.append((punkt[0] - punkt[2], punkt[1] - punkt[3]))
    return np.asarray(result)


def zeitmerkmale(bilder, zeiten, encoder=farborte, stuetzstellen=17):
    """Zeitnormalisiert interpolierte Merkmale für eine variable Folgenlänge.

    Der Encoder gibt pro Bild einen Vektor zurück. Die erste Beobachtung wird
    abgezogen, damit absolute Positionen die Bewegungsmerkmale nicht bestimmen.
    Ein Einzelbild erhält eine Nullbewegung.
    """
    z = np.asarray(encoder(bilder), dtype=float)
    t = np.asarray(zeiten, dtype=float)
    if z.ndim != 2 or not len(z) or not z.shape[1] or len(z) != len(bilder):
        raise ValueError('Encoder muss je Bild einen Vektor liefern')
    if t.ndim != 1 or len(t) != len(z) or not np.isfinite(t).all() or not np.isfinite(z).all():
        raise ValueError('ungültige Zeitstempel oder Merkmale')
    if len(t) > 1 and np.any(np.diff(t) <= 0):
        raise ValueError('Zeitstempel müssen streng steigen')
    if stuetzstellen < 2:
        raise ValueError('mindestens zwei Stützstellen erforderlich')
    if len(t) == 1:
        return np.zeros(stuetzstellen * z.shape[1])
    t = (t - t[0]) / (t[-1] - t[0])
    raster = np.linspace(0, 1, stuetzstellen)
    return np.stack([np.interp(raster, t, z[:, k] - z[0, k])
                     for k in range(z.shape[1])], axis=1).ravel()


class Ablaufprognose:
    """Ridge-Regression für einen vom Unterricht vorgegebenen Folgevektor."""
    def __init__(self, encoder=farborte, ridge=.001):
        if not np.isfinite(ridge) or ridge <= 0:
            raise ValueError('Ridge muss positiv und endlich sein')
        self.encoder, self.ridge, self.gewichte = encoder, ridge, None

    def lernen(self, folgen, ziele):
        x = np.stack([zeitmerkmale(b, t, self.encoder) for b, t in folgen])
        y = np.asarray(ziele, dtype=float)
        if y.ndim != 2 or len(y) != len(x) or not y.shape[1] or not np.isfinite(y).all():
            raise ValueError('endliche Zielvektoren je Folge erwartet')
        x = np.column_stack((x, np.ones(len(x))))
        self.gewichte = np.linalg.solve(x.T @ x + self.ridge * np.eye(x.shape[1]), x.T @ y)
        return self

    def vorhersagen(self, bilder, zeiten):
        if self.gewichte is None:
            raise ValueError('zuerst lernen')
        x = zeitmerkmale(bilder, zeiten, self.encoder)
        if len(x) + 1 != len(self.gewichte):
            raise ValueError('Encoderdimension geändert')
        return np.r_[x, 1] @ self.gewichte
