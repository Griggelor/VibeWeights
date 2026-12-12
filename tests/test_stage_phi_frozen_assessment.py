import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import stage_phi_frozen_assessment as p

class StagingTest(unittest.TestCase):
    def build(self,folder):
        folder.mkdir()
        for split in p.core.SPLITS:
            for i in p.core.SHARDS:
                name=p.PREFIX+f'{split}-{i}'
                pre=folder/(name+'-pre-cold');fin=folder/name
                pre.mkdir();fin.mkdir()
                r=dict(split=split,shard=i)
                p.core.dump(pre/'report.json',r);p.core.dump(fin/'report.json',r)
                p.core.dump(fin/'cold.json',dict(cold_exact=True,report_sha256=p.core.sha(fin/'report.json'),training_steps=0,actual=r))
    def test_exact_pre_cold_and_missing(self):
        for mutation in ('none','changed','missing'):
            with tempfile.TemporaryDirectory() as d:
                f=Path(d)/'shards';o=Path(d)/'out';self.build(f)
                if mutation=='changed':(f/(p.PREFIX+'held-0-pre-cold')/'report.json').write_text('{}')
                if mutation=='missing':(f/(p.PREFIX+'held-0-pre-cold')/'report.json').unlink()
                if mutation=='none':
                    p.bind_shards(f,o);self.assertEqual(len(list(o.iterdir())),8)
                else:
                    with self.assertRaises(RuntimeError):p.bind_shards(f,o)
                    self.assertFalse(o.exists())

    def test_bearer_syntax_and_config_injection(self):
        for value in ('ghs_abc123','abc.def.ghi','a-B_c.9~+/=='):
            self.assertTrue(p.valid_bearer(value))
        for value in ('','abc\nheader = "bad"','abc"def','abc\\def','abc def','a=b=c'):
            self.assertFalse(p.valid_bearer(value))
