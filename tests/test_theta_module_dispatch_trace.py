import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_module_dispatch_trace as p

class ModuleDispatchTraceTest(unittest.TestCase):
    def test_trace_boundary(self):
        import torch
        m=torch.nn.Sequential(torch.nn.Linear(4,4),torch.nn.ReLU())
        events=[];handles=p.attach(m,events)
        try:
            with torch.no_grad():m(torch.ones(1,4))
        finally:
            for h in handles:h.remove()
        self.assertEqual(len(events),4)
        self.assertEqual(events[0]['phase'],'input')
        self.assertEqual(events[1]['phase'],'output')
        self.assertTrue(p.compare_events(events,events)['exact'])
        other=[dict(e) for e in events];other[1]['output']={'kind':'changed'}
        self.assertEqual(p.compare_events(events,other)['first_difference']['index'],1)
        self.assertFalse(p.compare_events(events,events[:-1])['exact'])
if __name__=='__main__':unittest.main()
