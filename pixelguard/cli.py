"""Local file inputs only; no network or arbitrary URL capture."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
from PIL import Image
from .decision import analyze
from .geometry import Box, Element


def load_elements(path):
    if path is None:
        return None
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Element(key=e["key"],box=Box(**e["box"]),
                    group=e.get("group","default"),
                    allow_overlap=e.get("allow_overlap",False)) for e in data]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--before-elements")
    parser.add_argument("--after-elements")
    parser.add_argument("--threshold",type=int,default=24)
    parser.add_argument("--min-pixels",type=int,default=12)
    args = parser.parse_args()
    with Image.open(args.before) as before, Image.open(args.after) as after:
        report = analyze(before,after,load_elements(args.before_elements),
                         load_elements(args.after_elements),args.threshold,args.min_pixels)
    print(json.dumps(asdict(report),indent=2))


if __name__ == "__main__":
    main()
