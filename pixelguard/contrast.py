"""Contrast math for opaque sRGB text/background samples only."""
from math import isfinite


def linear_channel(value):
    if not isfinite(value) or not 0 <= value <= 255:
        raise ValueError("sRGB channel outside [0,255]")
    v=value/255
    return v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4


def luminance(rgb):
    if len(rgb)!=3:
        raise ValueError("expected three sRGB channels")
    r,g,b=map(linear_channel,rgb)
    return 0.2126*r+0.7152*g+0.0722*b


def contrast_ratio(foreground,background):
    a,b=sorted((luminance(foreground),luminance(background)))
    return (b+0.05)/(a+0.05)


def parse_rgb(value):
    """Support computed opaque rgb() values only; abstain on other syntax."""
    import re
    match=re.fullmatch(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)",value)
    if not match:
        return None
    rgb=tuple(map(int,match.groups()))
    return rgb if max(rgb)<=255 else None
