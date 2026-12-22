"""Pixel-only region proposals for the controlled PT11AH raster grammar."""
from collections import deque

import numpy as np
from PIL import Image


def components(mask):
    """Return 8-connected pixel coordinates from a two-dimensional mask."""
    mask = np.asarray(mask, dtype=bool)
    if mask.ndim != 2:
        raise ValueError('mask must be two dimensional')
    seen = np.zeros(mask.shape, bool)
    out = []
    h, w = mask.shape
    for y, x in zip(*np.where(mask)):
        if seen[y, x]:
            continue
        seen[y, x] = True
        q = deque([(int(y), int(x))])
        pts = []
        while q:
            yy, xx = q.popleft()
            pts.append((yy, xx))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = yy + dy, xx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
        out.append(np.asarray(pts, dtype=np.int32))
    return out


def _norm_patch(rgb, box, size=32):
    x0, y0, x1, y1 = box
    crop = Image.fromarray(rgb[y0:y1 + 1, x0:x1 + 1], 'RGB')
    return np.asarray(crop.resize((size, size), Image.Resampling.BILINEAR), dtype=np.float32) / 255


def fit(image, box, label='known'):
    """Create a tiny color-template model from one annotated example region."""
    rgb = np.asarray(image.convert('RGB') if hasattr(image, 'convert') else image, dtype=np.uint8)
    if rgb.ndim != 3 or rgb.shape[2] != 3:
        raise ValueError('image must be RGB')
    return {'label': str(label), 'template': _norm_patch(rgb, tuple(map(int, box))).tolist()}


def propose(image, model, threshold=.24, step=15):
    """Propose candidate boxes from foreground colors and match the learned view.

    Returns only a confident best match; an empty list is an explicit abstention.
    Rectangle endpoints are inclusive: [x0, y0, x1, y1].
    """
    rgb = np.asarray(image.convert('RGB') if hasattr(image, 'convert') else image, dtype=np.uint8)
    if rgb.ndim != 3 or rgb.shape[2] != 3:
        return []
    template = np.asarray(model['template'], dtype=np.float32)
    if template.shape != (32, 32, 3):
        return []
    candidates = proposals(image, model, step=step)
    eligible = [p for p in candidates if p['score'] <= threshold]
    return [min(eligible, key=lambda p: p['score'])] if eligible else []


def match_score(image, box, model, step=15):
    """Score one supplied rectangle against a model (for the reference arm)."""
    rgb = np.asarray(image.convert('RGB') if hasattr(image, 'convert') else image, dtype=np.uint8)
    if rgb.ndim != 3 or rgb.shape[2] != 3:
        return float('inf')
    template = np.asarray(model['template'], dtype=np.float32)
    x0, y0, x1, y1 = map(int, box)
    patch_im = Image.fromarray(rgb[y0:y1 + 1, x0:x1 + 1], 'RGB').resize((32, 32), Image.Resampling.BILINEAR)
    return _score(patch_im, template, step)


def _score(patch_im, template, step):
    if step == 90:
        patch = np.asarray(patch_im, dtype=np.float32) / 255
        return min(float(np.mean(np.abs(np.rot90(patch, k, axes=(0, 1)) - template))) for k in range(4))
    return min(float(np.mean(np.abs(np.asarray(patch_im.rotate(a, resample=Image.Resampling.BILINEAR,
                                                               fillcolor=(242, 242, 238)), dtype=np.float32) / 255 - template)))
               for a in range(0, 360, step))


def proposals(image, model, step=15):
    """Return every pixel-derived candidate with its match score."""
    rgb = np.asarray(image.convert('RGB') if hasattr(image, 'convert') else image, dtype=np.uint8)
    if rgb.ndim != 3 or rgb.shape[2] != 3:
        return []
    template = np.asarray(model['template'], dtype=np.float32)
    if template.shape != (32, 32, 3) or step < 1:
        return []
    candidates = []
    # Foreground pixels are proposed from color regions, not annotation geometry.
    foreground = (rgb[:, :, 0] < 100) & (rgb[:, :, 1] > 100) & (rgb[:, :, 2] > 100)
    for pts in components(foreground):
        if len(pts) < 70:
            continue
        y0, x0 = pts.min(axis=0)
        y1, x1 = pts.max(axis=0)
        if x1 - x0 < 9 or y1 - y0 < 9:
            continue
        # Recover a small blank margin around the silhouette in the crop.
        pad = max(1, round(max(x1-x0+1, y1-y0+1) * .05))
        x0, y0 = max(0, x0-pad), max(0, y0-pad)
        x1, y1 = min(rgb.shape[1]-1, x1+pad), min(rgb.shape[0]-1, y1+pad)
        box = (int(x0), int(y0), int(x1), int(y1))
        patch_im = Image.fromarray(rgb[y0:y1 + 1, x0:x1 + 1], 'RGB').resize((32, 32), Image.Resampling.BILINEAR)
        candidates.append({'label': model['label'], 'box': box, 'score': _score(patch_im, template, step)})
    return sorted(candidates, key=lambda p: p['score'])


def iou(a, b):
    """Intersection over union for inclusive pixel rectangles."""
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    iw = max(0, min(ax1, bx1) - max(ax0, bx0) + 1)
    ih = max(0, min(ay1, by1) - max(ay0, by0) + 1)
    inter = iw * ih
    area_a = (ax1-ax0+1) * (ay1-ay0+1)
    area_b = (bx1-bx0+1) * (by1-by0+1)
    return inter / max(1, area_a + area_b - inter)
