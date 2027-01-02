"""Use the existing pinned capture pipeline on the independently prepared prompts."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT),str(ROOT.parent/'growth')]
import capture
if sys.argv[2:]==["confirm"]:
    import confirm as fresh
elif len(sys.argv)==2:
    import fresh
else:
    raise ValueError("unknown set")

if __name__=='__main__':
    capture.questions = fresh.questions
    capture.signature = fresh.signature
    capture.main(sys.argv[1])
