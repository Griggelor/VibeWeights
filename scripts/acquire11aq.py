"""Retry partial transfers of the public UCI source. Accept only the prior digest."""
from pathlib import Path
import hashlib
import subprocess
import time
from material11am import HASH

URL = 'https://archive.ics.uci.edu/static/public/256/daily+and+sports+activities.zip'


def verified(path):
    if not path.is_file():
        return False
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()==HASH


def fetch():
    out = Path('activities.zip')
    if verified(out):
        return
    if out.exists():
        raise ValueError('existing file differs from source')
    part = Path('activities.zip.partial')
    for n in range(6):
        resume = ['--continue-at','-'] if part.exists() and part.stat().st_size else []
        result = subprocess.run(['curl','-fsSL','--connect-timeout','20','--max-time','260',
                                 *resume,'-o',str(part),URL],check=False)
        if verified(part):
            part.replace(out)
            return
        if result.returncode in (0,33,36) and part.exists():
            part.unlink()
        time.sleep(2+n)
    raise RuntimeError('no verified copy of activities.zip')


if __name__=='__main__':
    fetch()
