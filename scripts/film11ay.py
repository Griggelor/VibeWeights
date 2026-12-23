"""Generate and then independently decode the illustrated German lesson."""
from pathlib import Path
import argparse,subprocess,json,wave
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from vibeweights.motion11ay import film,trajectory
from vibeweights.ear11ay import features
from vibeweights.campus11au import read
from vibeweights.life11ay import Life,Materials

RATE=30
LENGTH=6
SPEEDS=[3,6,2,7,9,5,4,8,1]
DURATIONS=[4,2,7,5,1,6,9,3,8]
MINT='#75f5c2'
WHITE='#f6faf8'
MUTE='#a7c0d0'
NAVY='#0d1924'


@lru_cache(maxsize=32)
def face(size,bold=True):
    try:
        return ImageFont.truetype('/usr/share/fonts/truetype/artifacts/space-grotesk/SpaceGrotesk_'+
                                  ('700Bold' if bold else '400Regular')+'.ttf',size)
    except OSError:
        return ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',size)


def draw(i,k,frames):
    v,t=SPEEDS[i],DURATIONS[i]
    img=Image.new('RGB',(1280,720),NAVY)
    d=ImageDraw.Draw(img)
    def label(x,y,text,size=23,color=WHITE,b=True,anchor='lm'):
        d.text((x,y),text,font=face(size,b),fill=color,anchor=anchor)
    label(64,46,'VIBEWEIGHTS   /   PHYSIKLABOR',20,MINT)
    label(1216,46,f'GLEICHFÖRMIGE BEWEGUNG      {i+1:02} / 09',20,MUTE,True,'rm')
    label(64,111,'Wie weit fährt der Wagen?',49)
    label(1216,116,'1 Teilstrich = 1 Meter',25,WHITE,False,'rm')
    j=max(0,min(30,k-18))
    a=frames[j]
    rgb=np.stack([a*.62,a*.97,a*1.23],-1).clip(0,255).astype('uint8')
    rgb[a==225]=[117,245,194]
    rgb[a==185]=[189,240,246]
    img.paste(Image.fromarray(rgb).resize((1152,324),Image.Resampling.NEAREST),(64,161))
    d.rounded_rectangle((85,178,327,219),radius=10,fill=NAVY)
    label(100,198,'Messzeit     '+f'{j/30:.2f}'.replace('.',',')+' s',21,MINT)
    if j>0:
        u=64+9*(12+8*(i%2)+.5)
        z=u+72*v*j/30
        d.line((u,256,z,256),MINT,3)
        for x in (u,z):
            d.line((x,247,x,264),MINT,3)
    solved=k>=96
    label(65,532,'01   TEMPO',20,MUTE)
    label(65,582,f'{v} m in 1 s' if k>=49 else 'Beobachte den Weg',30)
    label(479,532,'02   FAHRZEIT',20,MUTE)
    label(479,582,f'{t} Sekunden' if solved else 'Hör auf die Zahl',30,MINT if 55<=k<95 else WHITE)
    label(880,532,'03   STRECKE',20,MUTE)
    label(880,582,f'{v} × {t} = {v*t} m' if solved else 'Tempo × Zeit',33,MINT)
    tips=['In jeder Sekunde fährt der Wagen gleich weit.','Doppeltes Tempo bedeutet bei gleicher Zeit den doppelten Weg.',
          'Die englische Zahl gibt die gesamte Fahrzeit in Sekunden an.','Für den Weg multiplizierst du Meter pro Sekunde mit Sekunden.',
          'Bei einer Sekunde ist der Zahlenwert für den Weg gleich dem für das Tempo.',
          'Die Messzeit bleibt eine Sekunde, die Fahrzeit hörst du.','Auch bei gleichem Weg können Tempo und Zeit verschieden sein.',
          'Vergleiche das Ergebnis mit dem ersten Versuch.','Bei einem Meter pro Sekunde entspricht der Weg in Metern der Fahrzeit in Sekunden.']
    label(65,659,tips[i],22,MUTE,False)
    d.rectangle((0,711,1279,719),'#263749')
    d.rectangle((0,711,int(1280*(i+k/180)/9),719),MINT)
    return img


def make(recordings,out):
    audio=np.zeros(9*LENGTH*8000,dtype='<i2')
    for i,t in enumerate(DURATIONS):
        with wave.open(str(recordings/f'{t}_yweweler_1.wav'),'rb') as f:
            a=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)
        j=8000*(LENGTH*i+2)
        audio[j:j+len(a)]=(a*(22000/max(abs(a)))).astype('<i2')
    with wave.open(str(out/'time.wav'),'wb') as f:
        f.setparams((1,2,8000,0,'NONE',''))
        f.writeframes(audio.tobytes())
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720',
      '-r','30','-i','-','-i',str(out/'time.wav'),'-c:v','libx264','-preset','veryfast','-threads','4',
      '-crf','15','-pix_fmt','yuv420p','-c:a','aac','-ar','24000','-b:a','64k','-movflags','+faststart',
      str(out/'Fahrstrecke.mp4')],stdin=subprocess.PIPE)
    for i,speed in enumerate(SPEEDS):
        frames=film(speed,8*(i%2),1,3+i%3,count=31)
        for k in range(RATE*LENGTH):
            img=draw(i,k,frames)
            if i==0 and k==113:
                img.resize((768,432)).save(out/'check.png')
            proc.stdin.write(img.tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError('video encoder')


def decode(folder,states,root):
    def ff(*args):
        return subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(folder/'Fahrstrecke.mp4'),*args,'-'])
    frames=np.frombuffer(ff('-an','-vf',r"select=between(mod(n\,180)\,18\,48)*not(mod(n\,3)),crop=1152:324:64:161,scale=128:36:flags=area,format=gray",
                            '-fps_mode','passthrough','-f','rawvideo'),np.uint8).reshape(9,11,36,128)
    audio=np.frombuffer(ff('-vn','-ar','8000','-ac','1','-f','s16le'),'<i2')
    x=np.stack([features(audio[8000*(i*6+2):8000*(i*6+3)]) for i in range(9)])
    z=np.stack([trajectory(f) for f in frames])
    data=Materials(root)
    result={'speed':SPEEDS,'time':DURATIONS,'expected':(np.array(SPEEDS)*DURATIONS).tolist(),'students':{}}
    for path in sorted(states.glob('*-free.json')):
        meta=json.loads(path.read_text())
        r=meta['stages'][-1]
        s=Life.restore(data,*read(states/r['file'],r['token']))
        v=s.eye.scores(z).argmax(1)+1
        t=s.ear.scores(x).argmax(1)
        result['students'][meta['seed']]=dict(speed=v.tolist(),time=t.tolist(),answer=s.distance(v,t).tolist())
    print(result,flush=True)
    (folder/'movie.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('folder','states','root'):
        a.add_argument(arg,type=Path)
    a.add_argument('--recordings',type=Path)
    p=a.parse_args()
    if p.recordings:
        make(p.recordings,p.folder)
    decode(p.folder,p.states,p.root)
