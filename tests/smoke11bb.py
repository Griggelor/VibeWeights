from tempfile import TemporaryDirectory
from pathlib import Path
from studio11ay import Studio,ROOT


with TemporaryDirectory() as work:
    s=Studio(ROOT,Path(work))
    initial=s.state()
    assert initial['lab']
    def ask(t,confirm=None):
        return s.handle(dict(op='chat',text=t,reader='lab',confirm=confirm))
    assert abs(ask('CHSH 45 Grad 1')['value']-2**1.5)<.0001
    assert abs(ask('Reinheit nach Dephasierung 0,5 0')['value']-.625)<.001
    assert ask('Messnotiz X Plus 10 % | 1 0 0')['value']==.9
    assert ask('Messnotiz X Y Plus 10 % | 1 0 0')['kind']=='missing'
    assert ask('Filmszene 6 2')['kind']=='missing'
    assert abs(ask('Filmszene 6 2 | 6')['value']-37.361)<.001
    assert ask('Filmszene 1 2')['value']==-19.442
    q='CHSH Wert 0,25 1'
    r=ask(q)
    assert r['kind']=='missing' and r['confirm']==45
    assert ask(q,0)['kind']=='missing' and ask(q,r['confirm'])['kind']=='result'
    assert ask('7 mal 8')['value']==56 and s.state()==initial and s.adapter is None
    assert not s.handle(dict(op='learn',steps=16,current=s.current))['lab']
    print('PT11BB passed',initial['engine'])
