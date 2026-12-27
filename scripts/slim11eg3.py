"""Offline R2 W8 suffix means. No front export, attention or routed experts."""
from hashlib import sha256
from pathlib import Path
import re

import numpy as np

from vibeweights import native11cr as cr


def extract(folder, words):
    """Match extract11ef.inputs using the pinned R2 affine8/64 embedding layout.

    bytes_read counts tensor payload, hashed_bytes the separate full backbone
    scan. The tokenizer is read and hashed once. Header parsing is excluded.
    """
    if (type(words) is not tuple or not words
            or any(type(w) is not str or not re.fullmatch('[a-z]{1,1020}', w) for w in words)
            or any(a >= b for a, b in zip(words, words[1:]))):
        raise ValueError('expected a sorted tuple of unique lowercase ASCII words')

    root = Path(folder)
    tokenizer = root/cr.TOKENIZER
    inputs = np.empty((len(words), 2048), dtype=np.float64)
    pieces = []
    cache = {}
    with cr.donor_files([root/cr.BACKBONE]) as source:
        lexicon = cr.Lexicon(tokenizer, source)
        tokenizer_bytes = tokenizer.stat().st_size
        size = source.shape(cr.EMBED+'.weight')[0]
        for part, kind, width in (('weight', 'U32', 512), ('scales', 'BF16', 32),
                                  ('biases', 'BF16', 32)):
            key = cr.EMBED+'.'+part
            if (source.dtype(key) != kind or source.shape(key) != (size, width)
                    or size < len(lexicon.ranks)):
                raise ValueError('unexpected R2 embedding layout')

        # The ASCII word BPE cannot merge across the article boundary.
        prefix = lexicon.ids('The')
        for i, word in enumerate(words):
            suffix = lexicon.ids(' '+word)
            if not prefix or not suffix or lexicon.ids('The '+word) != prefix + suffix:
                raise ArithmeticError('inconsistent word boundary')
            pieces.append(len(suffix))
            for idx in suffix:
                if idx not in cache:
                    cache[idx] = cr.affine8(source, cr.EMBED, 64, idx)
            inputs[i] = np.mean([cache[idx] for idx in suffix], axis=0, dtype=np.float64)

        trace = dict(revision=cr.R2, prefix='The', pooling='suffix-mean', calls=len(words),
                     pieces=pieces, tokens=len(words)*len(prefix)+sum(pieces),
                     rows=len(cache), bytes_read=source.bytes_read, hashed_bytes=source.hashed_bytes,
                     tokenizer_bytes=tokenizer_bytes, verified_bytes=source.hashed_bytes+tokenizer_bytes,
                     words=sha256('\n'.join(words).encode('ascii')).hexdigest(),
                     inputs=sha256(inputs.astype('<f8', copy=False).tobytes()).hexdigest())
    return inputs, trace
