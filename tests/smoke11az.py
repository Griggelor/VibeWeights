"""Portable Studio with no installed donor."""
from studio11ay import Studio,ROOT
from tempfile import TemporaryDirectory
from pathlib import Path

with TemporaryDirectory() as tmp:
    studio=Studio(ROOT,Path(tmp))
    state=studio.state()
    assert state['language']==dict(compact=True,full=False)
    def ask(t,mode='compact',**kw):
        return studio.handle(dict(op='chat',text=t,reader=mode,**kw))
    text='How much remains after subtraction 19 7?'
    assert ask(text)['value']==12 and ask(text)['reader']=='compact'
    assert ask('7 mal 8')['value']==56 and not ask('7 mal 8').get('reader')
    assert not ask(text,legacy=True).get('reader')
    assert studio.adapter.q is None
    try:
        ask(text,'full')
        raise AssertionError('missing files ignored')
    except ValueError:
        pass
    assert studio.state()==state
    print('PT11AZ Studio OK',state['engine'])
