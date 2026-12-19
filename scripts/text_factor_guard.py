"""Retrospective controls and fresh lexical stressors. Reuse weights without fitting."""
import json
from pathlib import Path
import sys
from text_factor_trial import dataset, TextFactor
from vibeweights.text_factor import infer_roles, guarded


def audit(folder):
    practice, probes = dataset()
    weights = json.loads((folder / "inference.json").read_bytes())["states"]
    result = {}
    for seed, states in weights.items():
        model = TextFactor(**states["learned"])
        roles = infer_roles(model, practice)
        extra = [
            ("Bordin mit Stern. Welcher Stoff?", "Kupfer"),
            ("Das Zeichen Welle ist in Avero vorhanden. Welches Material?", "Glas"),
            ("Hiru trägt das Symbol Pfeil nicht.", "Unknown"),
            ("Welches Material in Elvo und Cavu?", "Unknown"),
            ("Welche Auswahl gilt bei Sonne und Mond?", "Unknown"),
            ("Hiru hat das Symbol Feder verloren.", "Unknown"),
            ("In Farin sieht man Stern, aber im anderen Gebiet ist es unbekannt. "
             "Welches Material gilt dort?", "Unknown"),
        ]
        rows = [(p["text"], p["target"]) for p in probes] + extra
        result[seed] = [dict(text=q, target=t, raw=model.predict(q),
                             guarded=guarded(model, roles, q)) for q, t in rows]
    return result


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1])), sort_keys=True))
