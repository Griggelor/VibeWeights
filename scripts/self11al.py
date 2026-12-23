"""Functional self-description and counterfactual correction on isolated branches."""
import json
from material11al import material
from vibeweights.self11al import experiment


if __name__ == '__main__':
    train, monitor, _, test, _, manifest = material()
    for seed in (16521,16522,17521,17522):
        for row in experiment(seed,train,monitor,test):
            print('PT11AL SELF '+json.dumps(dict(seed=seed,manifest=manifest,**row),
                                           separators=(',',':'),allow_nan=False),flush=True)
