"""Explicit, optional install. The chat server never calls this code."""
from pathlib import Path
from vibeweights.qwen11az import acquire,Qwen

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]/'qwen4b'
    acquire(root)
    model=Qwen(root)
    print(f'{model.count:,} Parameter geprüft. Studio neu starten und Qwen 4B wählen.')
