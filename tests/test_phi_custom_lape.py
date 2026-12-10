import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_custom_lape as p


class CustomLapeTest(unittest.TestCase):
    def test_exact_schema_and_absence(self):
        with patch.object(p.discovery,'adapter_schema',return_value=p.SCHEMA):
            c=p.adapter_contract(Path('.'),set())
            self.assertEqual(c['total'],7)
            self.assertEqual(c['covered'],0)
            with self.assertRaises(ValueError):p.adapter_contract(Path('.'),{p.discovery.layer_name('instruction',(64,))})
        with patch.object(p.discovery,'adapter_schema',return_value={'wrong':(1,)}):
            with self.assertRaises(ValueError):p.adapter_contract(Path('.'),set())

    def test_reference_recount(self):
        import torch
        raw=torch.zeros(7,4096);raw[:,:7]=torch.eye(7)
        norm=raw[:,:512].clone()
        m={'raw':raw,'normalized':norm,'reference':norm.clone()}
        matrix=(norm.double()@norm.double().T).tolist()
        r={'material_state_sha256':p.state_digest(m),'records':[dict(key=k,raw_sha256=p.vector_digest(v))
            for k,v in zip(p.producer.REFERENCES,raw)],'similarity':matrix,'screen':{'passed':True}}
        self.assertTrue(p.screen_vectors(m,r)['passed'])
        r['similarity'][0][0]=.8
        with self.assertRaises(ValueError):p.screen_vectors(m,r)

if __name__=='__main__':unittest.main()
