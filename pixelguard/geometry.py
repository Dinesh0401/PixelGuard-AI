"""Geometry evidence for explicitly comparable, visible peer elements."""
from dataclasses import dataclass
from itertools import combinations
from math import isfinite


@dataclass(frozen=True)
class Box:
    x: float
    y: float
    width: float
    height: float

    def __post_init__(self):
        if not all(isfinite(v) for v in (self.x,self.y,self.width,self.height)):
            raise ValueError("box values must be finite")
        if self.width <= 0 or self.height <= 0:
            raise ValueError("box dimensions must be positive")

    @property
    def area(self):
        return self.width * self.height

    def intersection(self, other):
        w = max(0, min(self.x+self.width, other.x+other.width)-max(self.x, other.x))
        h = max(0, min(self.y+self.height, other.y+other.height)-max(self.y, other.y))
        return w*h

    def iou(self, other):
        inter = self.intersection(other)
        return inter / (self.area + other.area - inter)


@dataclass(frozen=True)
class Element:
    key: str
    box: Box
    group: str = "default"
    allow_overlap: bool = False


@dataclass(frozen=True)
class Finding:
    kind: str
    keys: tuple[str, ...]
    score: float
    boxes: tuple[Box, ...]


def inspect(elements: list[Element], viewport: Box, limit: float = 0.10) -> list[Finding]:
    if not 0 < limit <= 1:
        raise ValueError("limit must be in (0,1]")
    if len({e.key for e in elements}) != len(elements):
        raise ValueError("element keys must be unique")
    findings = []
    for e in elements:
        outside = max(0.0, 1-e.box.intersection(viewport)/e.box.area)
        if outside >= limit:
            findings.append(Finding("off_viewport",(e.key,),outside,(e.box,)))
    for a,b in combinations(sorted(elements,key=lambda e:e.key),2):
        if a.group != b.group or a.allow_overlap or b.allow_overlap:
            continue
        overlap = a.box.intersection(b.box)/min(a.box.area,b.box.area)
        if overlap >= limit:
            findings.append(Finding("peer_overlap",(a.key,b.key),overlap,(a.box,b.box)))
    return findings


def regressions(before: list[Finding], after: list[Finding], worsening: float = 0.05):
    if not 0 <= worsening <= 1:
        raise ValueError("worsening must be in [0,1]")
    prior = {(f.kind,f.keys):f.score for f in before}
    return [f for f in after if (f.kind,f.keys) not in prior
            or f.score > prior[(f.kind,f.keys)] + worsening]
