"""Recompute the counterexperiment and its paired control independently."""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
hy = runpy.run_path(str(HERE/'verify_hy.py'))

if __name__=='__main__':
    expected = hy['wire'](hy['reconstruct'](mixed=True))+b'\n'
    if (HERE/'ij.json').read_bytes()!=expected:
        raise ValueError('different paid IJ experiment')
    print('IJ verified 128 training and 512 paired test courses')
