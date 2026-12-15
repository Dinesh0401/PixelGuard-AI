"""Conservative evidence fusion; scores are not calibrated probabilities."""
from dataclasses import dataclass
from PIL import Image
from .geometry import Box, Element, Finding, inspect, regressions
from .vision import Region, change_mask, regions


@dataclass(frozen=True)
class Report:
    status: str
    changed_fraction: float
    regions: list[Region]
    findings: list[Finding]
    reason: str


def analyze(before: Image.Image, after: Image.Image,
            prior_elements: list[Element] | None = None,
            current_elements: list[Element] | None = None,
            threshold: int = 24, min_pixels: int = 12) -> Report:
    mask = change_mask(before, after, threshold)
    changed = float(mask.mean())
    localized = regions(mask, min_pixels)
    if not prior_elements or not current_elements:
        return Report("review", changed, localized, [], "Missing comparable geometry")
    viewport = Box(0, 0, *after.size)
    findings = regressions(inspect(prior_elements, viewport),
                           inspect(current_elements, viewport))
    if {(e.key,e.group,e.allow_overlap) for e in prior_elements} != {(e.key,e.group,e.allow_overlap) for e in current_elements}:
        return Report("review", changed, localized, findings, "Element identity or inspection policy changed")
    changed_boxes = [Box(r.x,r.y,r.width,r.height) for r in localized]
    supported = [f for f in findings if any(b.intersection(c)>0
                 for b in f.boxes for c in changed_boxes)]
    if supported:
        return Report("suspected_defect", changed, localized, supported,
                      "New or worsened geometry violation intersects visual change")
    if findings or changed > 0:
        return Report("review", changed, localized, findings,
                      "Uncorroborated geometry or visual change")
    return Report("no_detected_regression", changed, [], [],
                  "No qualifying changes or geometry regressions")
