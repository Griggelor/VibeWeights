"""Shared strict explicit CPU/CUDA (including HIP) device resolution."""
import torch


def resolve_device(request):
    d=torch.device(request)
    if d.type not in ('cpu','cuda') or (d.type=='cpu' and d.index is not None):
        raise ValueError('only cpu and explicit cuda/HIP devices supported')
    if d.type=='cuda':
        if not torch.cuda.is_available():raise RuntimeError('requested GPU unavailable; no CPU fallback')
        d=torch.device('cuda',torch.cuda.current_device() if d.index is None else d.index)
        if not 0<=d.index<torch.cuda.device_count():raise ValueError('GPU index out of range')
    return d

