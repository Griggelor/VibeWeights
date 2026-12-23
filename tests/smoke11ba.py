"""Studio integration with PT11AY states and no PT11AZ donor files."""
from pathlib import Path
from tempfile import TemporaryDirectory
from studio11ay import Studio,ROOT


with TemporaryDirectory() as tmp:
    studio=Studio(ROOT,Path(tmp))
    state=studio.state()
    assert state['assimilated'] and not state['language']['full']
    def ask(t):
        return studio.handle(dict(op='chat',text=t,reader='child'))
    assert abs(ask('CHSH 0,25 1')['value']-2**1.5)<.0001
    assert abs(ask('Singulettkorrelation 0 0')['value']+1)<.0001
    assert ask('Reinheit nach Dephasierung 0 0')['kind']=='unknown'
    assert ask('7 mal 8')['value']==56
    assert ask('CHSH')['kind']=='missing'
    assert studio.state()==state and studio.adapter is None
    studio.handle(dict(op='learn',steps=16,current=studio.current))
    assert not studio.state()['assimilated']
    try:
        ask('CHSH 0 0')
        raise AssertionError('foreign parent')
    except ValueError:
        pass
    studio.load(state['current'])
    assert studio.state()['assimilated']
    print('PT11BA verified',state['engine'])
