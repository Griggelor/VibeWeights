import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from challenge11bm import parameters
from studio11ay import Studio, ROOT
from vibeweights.durable11bm import Durable,restore


class AdaptiveStudio(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path=Path(folder.name)
        self.session=Studio(ROOT,self.path,questions_only=True)

    def call(self,text,reader='adaptive',**kw):
        return self.session.handle(dict(op='chat',reader=reader,text=text,**kw))

    def test_revision_and_isolation(self):
        a=self.call('Fahrt zeit 4 s')
        old=self.session.revision
        b=self.call('Versand Warenwert 10 €, Porto 4 €','questions')
        self.assertEqual(b['field'],'freigrenze')
        with self.assertRaises(ValueError):
            self.call('Widerruf',revision=old)
        self.call('Fahrt zeit 10 s','practice')
        self.assertEqual(self.call('Angabe freigrenze 11 €','questions')['value'],4)
        cmd={'halt':'Angabe halt 0 s','tempo':'Angabe tempo 0 m/s'}[a['field']]
        self.assertEqual(self.call(cmd)['updates'],1)
        self.call('Widerruf','practice')
        self.assertEqual(self.call('Fahrt zeit 5 s')['updates'],1)
        self.session.disconnect()
        self.assertIsNone(self.session.adaptive)
        self.assertEqual(self.call('Fahrt zeit 5 s')['updates'],1)
        self.call('Widerruf')
        self.assertEqual(self.call('Fahrt zeit 3 s')['updates'],0)

    def test_ignored_sqlite_write_cannot_report_success(self):
        k=self.call('Fahrt zeit 4 s')['field']
        self.call({'halt':'Angabe halt 0 s','tempo':'Angabe tempo 0 m/s'}[k])
        db=sqlite3.connect(self.path/'fragen11bm.sqlite3')
        self.addCleanup(db.close)
        db.execute('CREATE TRIGGER stop BEFORE INSERT ON progress BEGIN SELECT RAISE(IGNORE); END')
        revision=self.session.revision
        with self.assertRaises(ValueError):
            self.call('Widerruf')
        self.assertEqual(self.session.revision,revision)
        self.assertEqual(self.session.adaptive.updates,1)
        self.assertEqual(Durable(*parameters(),path=self.path/'fragen11bm.sqlite3').updates,1)

    def test_rng_and_state_restore(self):
        for i in [3,11,1,13,2,18]:
            k=self.call(f'Fahrt zeit {i} s')['field']
            self.call({'halt':'Angabe halt 0 s','tempo':'Angabe tempo 0 m/s'}[k])
        candidate=self.session.adaptive
        z=candidate.policy.export()
        self.assertEqual(restore(z).export(),z)
        for modification in [lambda d:d.update(version=True),
                             lambda d:d['banks'][0][1].update(n=4),
                             lambda d:d['banks'][0][1]['experts'][3].__setitem__(1,'unknown'),
                             lambda d:d['banks'][0][1].update(last={'zeit':1000})]:
            data=json.loads(json.dumps(z))
            modification(data)
            with self.assertRaises(ValueError):
                restore(data)
        a=Durable(*parameters(),path=self.path/'fragen11bm.sqlite3')
        for i in range(20):
            text=f'Fahrt zeit {i+1} s'
            self.assertEqual(candidate.execute(text),a.execute(text))

    def test_cli_restart(self):
        def run(*messages):
            r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/studio11ay.py'),
                              '--adaptive','--personal',str(self.path)],cwd=ROOT,
                              input=''.join(json.dumps(s)+'\n' for s in messages),
                              capture_output=True,text=True,check=True,timeout=25)
            return [json.loads(row) for row in r.stdout.splitlines()]
        q,x,y=run('Fahrt zeit 4 s','Angabe halt 0 s','Angabe tempo 0 m/s')
        self.assertEqual(q['updates'],0)
        self.assertEqual(sorted([x['kind'],y['kind']]),['error','result'])
        r,deleted=run('Fahrt zeit 3 s','Widerruf')
        self.assertEqual((r['updates'],deleted['updates']),(1,0))
        self.assertEqual(run('Fahrt zeit 3 s')[0]['updates'],0)
