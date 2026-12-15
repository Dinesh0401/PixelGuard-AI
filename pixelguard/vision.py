"""Interpretable image baseline; no learned model is implied."""
from dataclasses import dataclass
import numpy as np
from PIL import Image


@dataclass(frozen=True)
class Region:
    x: int
    y: int
    width: int
    height: int
    changed_pixels: int


def change_mask(before: Image.Image, after: Image.Image, threshold: int = 24) -> np.ndarray:
    """A pixel changes if any RGB channel differs by more than threshold."""
    if not 0 <= threshold <= 255:
        raise ValueError("threshold must be in [0,255]")
    if before.size != after.size or min(before.size) <= 0:
        raise ValueError("screenshots must have equal nonempty dimensions")
    a = np.asarray(before.convert("RGB"), dtype=np.int16)
    b = np.asarray(after.convert("RGB"), dtype=np.int16)
    return np.max(np.abs(a - b), axis=2) > threshold


def regions(mask: np.ndarray, min_pixels: int = 12) -> list[Region]:
    """Extract four-connected components; coordinates are half-open."""
    if mask.ndim != 2 or min_pixels < 1:
        raise ValueError("expected 2D mask and positive min_pixels")
    seen = np.zeros(mask.shape, dtype=bool)
    h, w = mask.shape
    output = []
    for y, x in zip(*np.nonzero(mask)):
        if seen[y, x]:
            continue
        seen[y, x] = True
        stack = [(int(y), int(x))]
        x0 = x1 = int(x)
        y0 = y1 = int(y)
        count = 0
        while stack:
            cy, cx = stack.pop()
            count += 1
            x0, x1 = min(x0, cx), max(x1, cx)
            y0, y1 = min(y0, cy), max(y1, cy)
            for ny, nx in ((cy-1,cx),(cy+1,cx),(cy,cx-1),(cy,cx+1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny,nx] and not seen[ny,nx]:
                    seen[ny,nx] = True
                    stack.append((ny,nx))
        if count >= min_pixels:
            output.append(Region(x0,y0,x1-x0+1,y1-y0+1,count))
    return sorted(output, key=lambda r: (-r.changed_pixels, r.y, r.x))
