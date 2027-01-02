"""Record the new inputs using the existing revision-checked pipeline."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT),str(ROOT.parent/'growth')]
import capture
import followup as panel

if __name__=='__main__':
    capture.questions = panel.questions
    capture.signature = panel.signature
    capture.main(sys.argv[1])
