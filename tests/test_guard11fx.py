"""Recount all 512 training trajectories without FR's generator or posterior."""
from fractions import Fraction
import json
from runpy import run_path
from unittest import TestCase
from unittest.mock import patch

from scripts import reserve11fx as fx


class Guard(TestCase):
    def test_histograms_rank_ties_and_release_excluding_trigger(self):
        reconstructed = run_path(str(fx.FILE.with_name("verify_fx.py")))["reconstructed"]
        self.assertEqual(reconstructed(),json.loads(fx.FILE.read_bytes()))

    def test_upper_bound_for_nonnegative_marginal_gains(self):
        # Holding the early purchase fixed, each possible late bundle earns
        # at most this bucket's factor times the best fixed residual bundle.
        model = json.loads(fx.FILE.read_bytes())
        upper = sum(max(Fraction(t,n) for t,n in zip(row,model['total'],strict=True))
                    for row in model['tails'])
        self.assertLess(upper,1)
        self.assertAlmostEqual(float(upper),.922555948274396)

    def test_traffic_training_receives_no_grades(self):
        def forbidden(*args, **kwargs):
            raise AssertionError('training reached teacher or grades')
        with patch.object(fx.fr.fa,'current',forbidden),patch.object(fx.fr.fa,'request',forbidden), \
             patch.object(fx.fr.ep,'labels',forbidden):
            first = next(fx.closed())
            self.assertEqual(sum(first[0]),640)
            self.assertEqual(sum(map(sum,first[1])),640)

    def test_only_negative_checks_survive_in_both_real_reserves(self):
        fr = fx.fr
        models = fr.fit.load()
        forecast = fx.Forecast.unpack(fx.FILE.read_bytes(),fx.DIGEST)
        for seed,kind,release,key,delta in ((536,'temporary',5,('campus','novaaa'),0),
                                             (555,'abrupt',7,('campus','novaoa'),-4)):
            parent,state,_ = fr.fa.history('collapse',seed)
            cases,options = fr.fk.inputs(seed,'kin',parent,state)
            offers = fr.direct(*models[:2],cases,options)
            trace,rs = [],[]
            _,traffic = fr.stream(seed,14,kind)
            rows,*_ = fr.episode(models,seed,'collapse','kin',parent,state,traffic,trace=trace,
                                 forecast=forecast,reservations=rs)
            steps = [(t,actions) for t,name,actions in trace if name=='learned']
            self.assertEqual([t for t,_ in steps],[0,release])
            first, final = [a for _,a in steps]
            self.assertEqual(rs[0][:2],[6,1])
            self.assertEqual([(o.case.key,b) for a,b,o in zip(first,final,offers,strict=True)
                              if a!=b],[(key,'check')])
            # With one unit left there is no affordable reteaching. No
            # histogram can make any remaining one-unit gain positive.
            checks = [v for a,o in zip(first,offers,strict=True) if a in ('keep','hold')
                      for action,v in o.gains if action=='check']
            self.assertLess(max(checks),0)
            self.assertEqual(rows['learned'][0]-rows['immediate'][0],delta)
            self.assertEqual(rows['learned'][1],rows['immediate'][1])
