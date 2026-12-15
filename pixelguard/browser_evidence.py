"""Conservative browser evidence for opt-in marked elements.

Not an accessibility audit. Unsupported color/paint combinations are unknown.
"""
from dataclasses import dataclass
from .contrast import parse_rgb, contrast_ratio


@dataclass(frozen=True)
class Evidence:
    key: str
    kind: str
    value: float


def extract(page):
    raw=page.locator("[data-inspect]").evaluate_all("""nodes => nodes.map(el => {
        const s=getComputedStyle(el);
        const r=el.getBoundingClientRect();
        return {key:el.id, visible:r.width>0 && r.height>0 && s.visibility==='visible' && s.display!=='none',
          clipX:['hidden','clip'].includes(s.overflowX) && el.scrollWidth>el.clientWidth+1,
          clipY:['hidden','clip'].includes(s.overflowY) && el.scrollHeight>el.clientHeight+1,
          image:el instanceof HTMLImageElement,
          broken:el instanceof HTMLImageElement && el.complete && el.naturalWidth===0,
          pending:el instanceof HTMLImageElement && !el.complete,
          text:el.dataset.inspect==='text',
          foreground:s.color, background:s.backgroundColor,
          simplePaint:s.backgroundImage==='none' && Number(s.opacity)===1 &&
             s.filter==='none' && s.mixBlendMode==='normal',
          fontSize:parseFloat(s.fontSize),weight:parseInt(s.fontWeight,10)
        };
    })""")
    results=[]
    unknown=[]
    keys=set()
    for row in raw:
        key=row["key"]
        if not key or key in keys:
            raise ValueError("marked elements require unique IDs")
        keys.add(key)
        if not row["visible"]:
            unknown.append((key,"not_visible"))
            continue
        if row["clipX"] or row["clipY"]:
            results.append(Evidence(key,"clipping",1.0))
        if row["broken"]:
            results.append(Evidence(key,"broken_image",1.0))
        elif row["pending"]:
            unknown.append((key,"image_pending"))
        if row["text"]:
            fg,bg=map(parse_rgb,(row["foreground"],row["background"]))
            if fg is None or bg is None or not row["simplePaint"]:
                unknown.append((key,"unsupported_paint"))
            else:
                minimum=3.0 if row["fontSize"]>=24 or (row["fontSize"]>=18.667 and row["weight"]>=700) else 4.5
                ratio=contrast_ratio(fg,bg)
                if ratio<minimum:
                    results.append(Evidence(key,"low_contrast",1-ratio/minimum))
    return results,unknown


def new_evidence(before,after,tolerance=0.02):
    if not 0<=tolerance<=1:
        raise ValueError("invalid tolerance")
    prior={(e.key,e.kind):e.value for e in before}
    return [e for e in after if (e.key,e.kind) not in prior or e.value>prior[(e.key,e.kind)]+tolerance]
