from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_size_reconstruction as p


class SizeTest(unittest.TestCase):
    def test_exact_pins(self):
        a,b=p.specification('200M'),p.specification('3B')
        self.assertNotEqual(a['revision'],b['revision'])
        self.assertEqual(b['config'],{'d_model':3072,'num_layers':14})
        self.assertEqual(b['files']['model/model.safetensors']['bytes'],13069345312)
        for n in a['files']:
            if n.startswith('preprocessing/'):self.assertEqual(a['files'][n],b['files'][n])
        with self.assertRaises(ValueError):p.specification('1B')


if __name__=='__main__':unittest.main()
