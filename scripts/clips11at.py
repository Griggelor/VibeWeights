"""Additional tracking clips from a fixed OpenCV testing revision."""
import json
from pathlib import Path
import urllib.request
import hashlib

REV = 'ebb4b9942af3e7ba064cc0b357e40baf9cc9ec37'


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


if __name__ == '__main__':
    Path('extra').mkdir(exist_ok=True)
    tree = json.loads(fetch(f'https://api.github.com/repos/opencv/opencv_extra/git/trees/{REV}?recursive=1'))
    candidates = [row for row in tree['tree'] if row['path'].startswith('testdata/cv/tracking/')
                  and row['path'].lower().endswith(('.avi', '.webm', '.mp4'))
                  and 100000 <= row['size'] <= 20000000]
    for i, row in enumerate(sorted(candidates, key=lambda r:r['path'])[:3]):
        path = row['path']
        data = fetch(f'https://raw.githubusercontent.com/opencv/opencv_extra/{REV}/'+urllib.parse.quote(path))
        if len(data) != row['size']:
            raise ValueError('incomplete clip')
        name = f'clip{i}'
        print('PT11AT EXTRA', json.dumps([name, path, hashlib.sha256(data).hexdigest()]))
        Path('extra', name).write_bytes(data)
