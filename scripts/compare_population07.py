"""Cross-host tolerance only for the two FP32 diagnostics. All decisions exact."""
import json
import math
from pathlib import Path
import sys


def compare(reference, measured, path=()):
    if type(reference) is not type(measured):
        raise ValueError(f"type mismatch {path}")
    if isinstance(reference, dict):
        if reference.keys() != measured.keys():
            raise ValueError(f"fields differ {path}")
        for key in reference:
            compare(reference[key], measured[key], path+(key,))
    elif isinstance(reference, list):
        for i, (left, right) in enumerate(zip(reference, measured, strict=True)):
            compare(left, right, path+(i,))
    elif type(reference) is float and path[:1] == ("summary",) and (
            path[-1] == "mse" or path[-2:-1] == ("movement",)):
        if not math.isclose(reference, measured, abs_tol=0.000002, rel_tol=0):
            raise ValueError(f"FP32 drift {path}: {reference} vs {measured}")
    elif reference != measured:
        raise ValueError(f"value mismatch {path}: {reference} vs {measured}")


if __name__ == "__main__":
    compare(*(json.loads(Path(p).read_bytes()) for p in sys.argv[1:]))
