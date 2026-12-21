from itertools import product
from pathlib import Path
import sys
import unittest

from vibeweights.mechanism10 import CASES, Hardware, read_sources, wirings
from vibeweights.sensor10 import diagnose, intermediate

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import trial_sensor10 as lab
finally:
    sys.path.pop(0)


class SensorTests(unittest.TestCase):
    def test_all_valid_intermediate_bits(self):
        for w,case in product(wirings(),CASES):
            h = Hardware("w",1,w.k,w.inner,w.outer)
            self.assertEqual(intermediate(w,case),lab.internal_probe(h,case))

    def test_single_fault_exhaustive(self):
        for w,target in product(wirings(),CASES):
            h = Hardware("w",1,w.k,w.inner,w.outer)
            self.assertEqual(len(set(lab.faults(h))),7)
            for field,value in lab.faults(h):
                result = lab.session(h,target,field,value,True)
                self.assertIn(result["status"],("unidentifiable","supported"))
                self.assertIn(result["answer"],(None,h.output(target)))
                keys = [(e["kind"],e.get("case",e.get("component"))) for e in result["trace"]]
                self.assertEqual(len(set(keys)),len(keys))
                self.assertTrue(all(x!=target for _,x in keys))

    def test_sensor_needed_and_failure_is_not_a_zero(self):
        h = Hardware("w",1,2,"OR","AND")
        target = (1,1,1)
        self.assertIsNone(lab.session(h,target,"inner","AND",False)["answer"])
        self.assertEqual(lab.session(h,target,"inner","AND",True)["answer"],1)
        def faulty(component):
            return tuple(dict(report,value="AND") if component=="inner" else report
                         for report in read_sources(h,component))
        for value,status in ((None,"missing"), (2,"conflict"), (True,"conflict")):
            r = diagnose(target,h.output,faulty,"w",1,lambda _:value)
            self.assertEqual((r["answer"],r["status"]),(None,status))

    def test_unobservable_last_gate(self):
        h = Hardware("w",1,2,"AND","OR")
        twin = Hardware("w",1,2,"AND","XOR")
        target = (1,1,1)
        for x in CASES:
            if x!=target:
                self.assertEqual(h.output(x),twin.output(x))
                self.assertEqual(lab.internal_probe(h,x),lab.internal_probe(twin,x))
        self.assertNotEqual(h.output(target),twin.output(target))
        self.assertIsNone(lab.session(h,target,"clean",None,True)["answer"])
        self.assertIsNone(lab.session(twin,target,"outer","OR",True)["answer"])

    def test_cannot_relax_invalid_provenance(self):
        h = Hardware("w",1,2,"OR","AND")
        for revision in (2,1.0,True):
            def stale(component):
                return [dict(r,revision=revision) for r in read_sources(h,component)]
            result = diagnose((1,1,1),h.output,stale,"w",1,self.fail)
            self.assertEqual(result["status"],"conflict")
            self.assertIsNone(result["answer"])
