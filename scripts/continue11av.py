"""Follow-up. Learn a reusable rule from pictures and scalar feedback alone."""
import argparse
import json
from pathlib import Path
from time import monotonic
import numpy as np
from ground11av import (Student, Material, HERE, SEEDS, BLOCK, STEPS, good, basis, from_images,
                        hits, summary, final, read, write, seal, require, Agenda, Hand, Tools)
EXTEND=8192
# Prompts and targets belong to the environment. The routing API only accepts text.
MORE={
    'quader':(['Oberfläche eines Quaders','Alle sechs Flächen der Kiste','Quaderoberfläche bestimmen'],
              ['Wie groß ist die Oberfläche der Kiste','Gib die gesamte Quaderoberfläche an'],
              lambda a,b,c,d:2*(a*b+a*c+b*c)),
    'streuung':(['Summe aller vier Quadrate','Quadratsumme von vier Messwerten','Alle Messwerte quadrieren und summieren'],
               ['Berechne die Quadratsumme der Messwerte','Welchen Gesamtwert liefern die vier Quadrate'],
               lambda a,b,c,d:a*a+b*b+c*c+d*d),
    'kasse':(['Kaufpreis mal Menge plus Pfand minus Rabatt','Rechnungsbetrag mit Pfand und Rabatt','Kassenbon nach Pfand und Preisnachlass'],
             ['Wie hoch ist der Rechnungsbetrag nach Rabatt und Pfand','Bestimme den Endbetrag auf dem Kassenbon'],
             lambda a,b,c,d:a*b+c-d),
    'streifen':(['Breiten addieren mal Länge plus Verschnitt','Stoffmenge zweier Streifen mit Verschnitt','Zwei Stoffstreifen plus Reservefläche'],
                ['Wie groß ist die Stoffmenge einschließlich Verschnitt','Wie viel Stoff für zwei Streifen samt Reservefläche'],
                lambda a,b,c,d:(a+b)*c+d)
}


def offer(data,key,rng):
    # The environment never passes x into learn_blind.
    x,images=data.board(rng,0,BLOCK)
    desc,_,fn=MORE[key]
    return str(rng.choice(desc)),images,fn(*x.T)


class Extension(Student):
    def begin(self,kind,parent):
        self.kind=kind
        self.parent=parent
        self.track=np.random.default_rng([self.data.seed,718])
        self.redirect=False
        self.count=0
        self.errors=[0,0,0]
        self.books={}
        for i,k in enumerate(MORE):
            self.plan.add('av/'+k)
            self.order[k]=np.random.default_rng([self.data.seed,942,i])
            self.books[k]=dict(x=[],y=[],phrases=[],candidate=None,op=None,tries=0)

    def feedback(self,op,x,pred,y):
        wrong=~good(pred,y)
        with_clean=good(self.ops.solve(op,x),y)
        useful=int((wrong & with_clean).sum())
        self.errors[0]+=int(wrong.sum())
        self.errors[1]+=useful
        self.errors[2]+=len(y)
        draw=self.track.random()
        self.redirect=bool(self.kind=='credit' and draw<useful/len(y))

    def learn_blind(self,book,cue,images,y):
        obs=self.read(images)
        pred=self.ops.solve(self.ops.infer(cue),obs)
        error=1.-float(good(pred,y).mean())
        if cue not in book['phrases']:
            book['phrases'].append(cue)
        if book['candidate'] is not None:
            # One future block, scored before any fitting on it.
            w=np.asarray(book['candidate'])
            if good(basis(obs)@w,y).mean()>.5:
                book['op']=len(self.ops.w)
                self.ops.w=np.vstack((self.ops.w,w))
            book['candidate']=None
        if book['op'] is None:
            book['x'].extend(obs.tolist())
            book['y'].extend(y.tolist())
            if len(book['y'])>=256:
                w=from_images(np.asarray(book['x']),np.asarray(book['y']))
                if w is not None:
                    book['candidate']=w.tolist()
                book['x'],book['y']=[],[]
                book['tries']+=1
        else:
            for text in book['phrases']:
                self.ops.cues[text]=book['op']
        return error

    def step(self):
        if self.redirect:
            self.redirect=False
            self.count+=1
            name='hands'
        else:
            name=self.choose()
        if name in MORE:
            example=offer(self.data,name,self.order[name])
            error=self.learn_blind(self.books[name],*example)
            self.plan.observe('av/'+name,error)
        else:
            self.regular(name)

    def export(self):
        m,a=super().export()
        m.update(kind=self.kind,parent=self.parent,track=self.track.bit_generator.state,
                 redirect=self.redirect,count=self.count,errors=self.errors,books=self.books)
        return m,a

    @classmethod
    def load(cls,data,path,token):
        m,a=read(path,token)
        require(m['seed']==data.seed and m['source']==data.source and m['origin']==data.origin
                and m['lineage']==data.lineage and m['version']==1,'different lineage')
        p=cls(data,'free')
        p.begin(m['kind'],m['parent'])
        p.plan=Agenda.load(m['agenda'])
        p.start=m['start']
        p.ops=Tools(a['formula'])
        p.ops.cues=dict(m['cues'])
        p.hand=Hand.load(m['hand'],a)
        p.context.errors=a['errors']
        p.context.memory=dict(m['scenes'])
        p.clips=a['clips']
        for k,r in p.order.items():
            r.bit_generator.state=m['rng'][k]
        p.track.bit_generator.state=m['track']
        p.count,p.redirect,p.errors,p.books=m['count'],m['redirect'],m['errors'],m['books']
        require(seal(*p.export())==token,'resume mismatch')
        return p


def check(p):
    rows={}
    rng=np.random.default_rng(99874)
    for j,(name,(old,new,fn)) in enumerate(MORE.items()):
        x,imgs=p.data.board(rng,1,512)
        y=fn(*x.T)
        obs=p.read(imgs)
        book=p.books[name]
        r=dict(n=len(x),op=book['op'],tries=book['tries'],
               assigned=hits(p.ops.solve(book['op'],obs),y),
               ceiling=hits(p.ops.solve(book['op'],x),y),
               known=hits(p.ops.solve(p.ops.infer(old[0]),obs),y))
        r['new']=r['clean']=r['text_swap']=r['image_swap']=0
        for i,desc in enumerate(new):
            sl=slice(256*i,256*(i+1))
            op=p.ops.infer(desc)
            other=p.ops.infer(MORE[list(MORE)[(j+1)%4]][1][i])
            r['new']+=hits(p.ops.solve(op,obs[sl]),y[sl])
            r['clean']+=hits(p.ops.solve(op,x[sl]),y[sl])
            r['text_swap']+=hits(p.ops.solve(other,obs[sl]),y[sl])
            r['image_swap']+=hits(p.ops.solve(op,np.roll(obs[sl],1,0)),y[sl])
        rows[name]=r
    return dict(**final(p),additional=rows,redirects=p.count,readback=list(p.errors))


def extend(d,root,out,kind,steps=EXTEND,resume=None):
    begin=monotonic()
    base=json.loads((HERE/f'{d.seed}-free-{STEPS}.json').read_text())
    if resume:
        meta=json.loads(resume.read_text())
        p=Extension.load(d,resume.parent/meta['file'],meta['token'])
        require(p.parent==base['token'] and p.kind==kind,'not this branch')
    else:
        p=Student.restore(d,root/'run'/base['file'],base['token'])
        p.__class__=Extension
        p.begin(kind,base['token'])
    start=p.t
    for _ in range(steps):
        p.step()
    out.mkdir(exist_ok=True,parents=True)
    file=out/f'{d.seed}-{kind}-{p.t}.npz'
    token=write(file,*p.export())
    r=check(p)
    q=Extension.load(d,file,token)
    require(check(q)==r,'exam drift')
    require(np.array_equal(p.ops.w[:len(d.w)],d.w),'old weights changed')
    for _ in range(32):
        p.step()
        q.step()
    after=seal(*q.export())
    require(after==seal(*p.export()),'restart drift')
    info=dict(seed=d.seed,mode=kind,source=d.source,parent=base['token'],start=start,
              steps=steps,end=r,token=token,next=after,file=file.name,bytes=file.stat().st_size,
              seconds=round(monotonic()-begin,3))
    file.with_suffix('.json').write_text(json.dumps(info,indent=1)+'\n')
    print(file.name,token,r['redirects'],r['readback'],info['seconds'],flush=True)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('root',type=Path)
    a.add_argument('index',type=int,choices=range(4))
    a.add_argument('kind',choices=('credit','regular'))
    a.add_argument('out',type=Path)
    a.add_argument('--steps',type=int,default=EXTEND)
    a.add_argument('--resume',type=Path)
    opt=a.parse_args()
    require(opt.steps>=16,'short course')
    extend(Material(opt.root,opt.index),opt.root,opt.out,opt.kind,opt.steps,opt.resume)
