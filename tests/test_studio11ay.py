import io
import unittest
import wave
import numpy as np
from types import SimpleNamespace
from vibeweights.ear11ay import features,waveform,remember,recall
from vibeweights.motion11ay import trajectory,film
from vibeweights.dialog11ay import parse,compute,required,tree
from vibeweights.campus11au import basis


class StudioTests(unittest.TestCase):
    def test_motion_needs_two_frames(self):
        for v in range(1,10):
            right=trajectory(film(v,1,1))
            left=trajectory(film(v,1,-1))
            self.assertAlmostEqual(right[-1],v/10,places=4)
            self.assertTrue(np.allclose(right,left))
        self.assertTrue(np.allclose(trajectory(np.repeat(film(8)[:1],11,axis=0)),0))

    def test_silence_rejected(self):
        with self.assertRaises(ValueError):
            features(np.zeros(8000))
        with self.assertRaises(ValueError):
            features(np.array([np.nan]*500))

    def test_bad_audio(self):
        with self.assertRaises((wave.Error,EOFError)):
            waveform(io.BytesIO(b'invalid'))
        b=io.BytesIO()
        with wave.open(b,'wb') as f:
            f.setparams((1,1,8000,0,'NONE',''))
        b.seek(0)
        with self.assertRaises(ValueError):
            waveform(b)

    def test_personal_overrides(self):
        model=SimpleNamespace(data=SimpleNamespace(audio=np.eye(2)),contests={},
                              ear=SimpleNamespace(scores=lambda x:np.tile([1.,0.],(len(x),1))))
        example=np.array([.7,.7])
        remember(model,example,1)
        p,mask,_=recall(model,np.array([[.7,.72],[1.,0.]]))
        self.assertEqual(p.tolist(),[1,0])
        self.assertEqual(mask.tolist(),[True,False])
        remember(model,example,0)
        self.assertEqual(len(model.contests['voice']),1)

    def test_chat_inputs(self):
        self.assertEqual(parse('Wie viel ist 2 plus 3?'),parse('2+3'))
        self.assertEqual(parse('8 geteilt durch 4'),parse('8/4'))
        self.assertEqual(parse('Umfang Rechteck 4,5 9'),('Umfang Rechteck',[4.5,9.]))
        with self.assertRaises(ValueError):
            parse('Summe 2 3 4 5 6')

    def test_zero_on_inactive_columns(self):
        w=np.zeros((1,basis(np.ones((1,4))).shape[1]))
        w[0,1:3]=1
        self.assertEqual(compute(w,0,np.array([[4.,0.,1.,1.]]))[0],4.)
        self.assertEqual(required(w,0),2)
        self.assertEqual(tree(['times',0,1]),'(a × b)')
