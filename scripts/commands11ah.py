"""Apply a spoken instruction to unseen motion; optional plan from a local raster file."""
from pathlib import Path
import argparse
import re
import zipfile
import json
import numpy as np
from PIL import Image
from apply11ah import routing
from episodes11ah import capture
from video11ah import visible, targets, DATA
from vibeweights.action11ah import Motion, feature
from vibeweights.diagram11ah import follow
from diagram11ah import scene


class ClipReader:
    def fit(self, examples, codes):
        y, future = targets(examples)
        self.codes = codes
        self.motion = Motion().fit(visible(examples), np.eye(len(codes))[y], future)
        self.reader, _, _ = routing()
        return self

    def apply(self, prompt, frames, plan=None, start=None, other=None):
        channels = set()
        if frames is not None:
            channels.add('film')
        if plan is not None and start is not None:
            channels.add('plan')
        choice = self.reader.choose(prompt, channels)
        if choice is None:
            return None
        scores, _, forecast, _ = self.motion.predict([feature(frames)])
        code = self.codes[scores[0].argmax()]
        if other is not None:
            second = self.motion.predict([feature(other)])[0]
            if code != self.codes[second[0].argmax()]:
                return None
        if choice == ('film','forecast'):
            return float(forecast[0])
        if choice == ('film','name'):
            return int(code)
        if choice == ('film','path'):
            bit = str(int(code in (3,4,7,9,10,12)))
            return follow(plan, start, {start:bit}).get('path')
        return None


def evaluate(model, rows):
    exam = rows['test']
    guesses, forecasts = [], []
    missing = 0
    for _, _, _, sequence in exam:
        clip = sequence[4:24]
        guesses.append(model.apply('Im Video bitte die Handlung benennen, erkenne sie.', clip))
        forecasts.append(model.apply('Bitte schätze die Position im Film.', clip))
        missing += model.apply('Bitte erkenne die Bewegung.', None) is None
    codes, future = targets(exam)
    if None in forecasts:
        raise ValueError('missing forecast')
    hits = sum(g == model.codes[y] for g,y in zip(guesses,codes))
    # A limited visible alphabet. Each test gets a different arrangement.
    correct = 0
    for i, (y,_,_,sequence) in enumerate(exam):
        image, letters, links, _ = scene(736301+i)
        reply = model.apply('Bitte folge dem Plan zum Film.',sequence[4:24],image,letters[0])
        branch = str(int(model.codes[y] in (3,4,7,9,10,12)))
        p = [0]
        while True:
            out = [b for a,b,c in links if a == p[-1] and c in (None,branch)]
            if not out:
                break
            p.append(out[0])
        correct += reply == [letters[j] for j in p]
    return dict(total=len(exam), named=hits, absent=missing, path=correct,
                forecast_error=round(float(np.abs(np.asarray(forecasts)-future).mean()),6))


def local_prefix(path):
    import av
    frames = []
    with Path(path).resolve(strict=True).open('rb') as f, av.open(f) as stream:
        for frame in stream.decode(video=0):
            frames.append(frame.reformat(width=64,height=48,format='gray').to_ndarray())
            if len(frames) == 20:
                return np.stack(frames)
    raise ValueError('need twenty frames')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('archive')
    p.add_argument('--clip')
    p.add_argument('--prompt')
    p.add_argument('--plan')
    p.add_argument('--start')
    args = p.parse_args()
    rows,_,codes = capture(args.archive)
    reader = ClipReader().fit(rows['train'],codes)
    if args.clip:
        im = None
        if args.plan:
            with Image.open(args.plan) as raw:
                im = raw.convert('RGB')
        result = reader.apply(args.prompt or 'Bitte erkenne die Bewegung.', local_prefix(args.clip),
                              im,args.start)
        if type(result) is int:
            with zipfile.ZipFile(args.archive) as z:
                pattern = rf'_(?:0?{result})_(.+?)_cam[0-9]+_frames_'
                names = {m.group(1) for path in z.namelist() if (m := re.search(pattern,path))}
            result = dict(code=result, labels=sorted(names))
        print(json.dumps(result))
    else:
        result = evaluate(reader, rows)
        print('PT11AH COMMANDS '+json.dumps(result,sort_keys=True))
        ref = DATA/'commands.json'
        if ref.exists() and result != json.loads(ref.read_text()):
            raise ValueError('command drift')
