"""Offline Windows smoke with reconstructed PT11AY weights."""
from pathlib import Path
from tempfile import TemporaryDirectory
from studio11ay import Studio


def main():
    with TemporaryDirectory() as folder:
        root=Path(__file__).resolve().parents[1]
        s=Studio(root,Path(folder))
        state=s.state()
        start=state['current']
        assert s.handle(dict(op='chat',text='Umfang Rechteck 6 9'))['value']==30
        assert s.handle(dict(op='chat',text='7 * 8'))['value']==56
        assert s.handle(dict(op='experiment',sample=4,speed=3))['meters']==12
        z=s.handle(dict(op='learn',current=start,steps=64))
        assert z['row']['step']==8256
        copy=s.handle(dict(op='save',label='Test'))
        assert s.load(start)['row']['step']==8192
        assert s.load(copy['current'])['row']['token']==z['row']['token']
        u=s.handle(dict(op='adapt',digit=6,sample=6,current=s.current))
        s.load(u['current'])
        assert s.handle(dict(op='listen',sample=6))['digit']==6
        assert s.handle(dict(op='chat',text='Wie viel ist 7 mal 8?'))['value']==56
        print('PT11AY studio verified',state['engine'],s.handle(dict(op='benchmark')))


if __name__=='__main__':
    main()
