import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_qwen8b_preconditioned_reference as p


class FixedPreconditionTest(unittest.TestCase):
    def test_schedule_nonadaptive(self):
        calls=[]
        def forward(key):
            calls.append(key)
            return len(calls)
        warm,scored=p.fixed_sequence(forward)
        self.assertEqual(warm,[1,2])
        self.assertEqual(scored,list(range(3,10)))
        self.assertEqual(calls,[p.producer.REFERENCES[0]]*2+list(p.producer.REFERENCES))

    def test_failure_not_selected_away(self):
        calls=[]
        def forward(key):
            calls.append(key)
            if len(calls)==2:raise ValueError('injected')
        with self.assertRaises(ValueError):p.fixed_sequence(forward)
        self.assertEqual(len(calls),2)


if __name__=='__main__':unittest.main()
