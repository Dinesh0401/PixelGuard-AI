"""Authored controlled fixtures, not independently collected websites."""
FAMILIES=("checkout","settings","dashboard")
CASES=("clean","copy_change","theme_change","clipping","broken_image","low_contrast","overlap","paint_failure")
POSITIVE=frozenset(("clipping","broken_image","low_contrast","overlap","paint_failure"))
IMAGE="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='60'%3E%3Crect width='120' height='60' fill='%233b82f6'/%3E%3C/svg%3E"


def html(family,case):
    if family not in FAMILIES or case not in CASES:
        raise ValueError("unknown fixture")
    text="Manage your account and confirm your preferences"
    if case=="copy_change":
        text="Review your details before continuing"
    src="data:image/png;base64,invalid" if case=="broken_image" else IMAGE
    label=f'<p id="copy" data-inspect="text">{text}</p>'
    image=f'<img id="preview" data-inspect="image" src="{src}" width="120" height="60" alt="Preview">'
    buttons='<div class="actions"><button id="first">Continue</button><button id="second">Save</button></div>'
    if family=="checkout":
        body=f'<main class="checkout"><section>{label}{buttons}</section><aside>{image}</aside></main>'
    elif family=="settings":
        body=f'<main class="settings"><aside>{image}</aside><section>{label}{buttons}</section></main>'
    else:
        body=f'<main class="dashboard"><section>{image}{label}{buttons}</section></main>'
    mutation={
        "clipping":"#copy{width:45px;white-space:nowrap;overflow:hidden}",
        "low_contrast":"#copy{color:#dddddd}",
        "overlap":"#second{transform:translateX(-65px)}",
        "theme_change":"body{background:#dbeafe}header{background:#312e81}",
        # The overlay is deliberately not opted into DOM inspection.
        "paint_failure":"section:after{content:'';position:absolute;inset:0;background:#111827;pointer-events:none}",
    }.get(case,"")
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}body{{margin:0;background:#eef2f7;font:14px Arial}}
header{{background:#1e293b;color:white;padding:15px;font-size:20px}}
main{{display:grid;gap:16px;padding:16px}}
.checkout{{grid-template-columns:1fr 145px}}
.settings{{grid-template-columns:145px 1fr}}
.dashboard{{grid-template-columns:1fr}}
section,aside{{background:white;padding:12px;border-radius:6px;min-width:0;position:relative}}
#copy{{background:#fff;color:#172033;font-size:14px;font-weight:400}}
.actions{{display:flex;gap:10px;flex-wrap:nowrap}}
button{{flex:none;width:92px;height:35px;background:#1d4ed8;color:white;border:0}}
@media(max-width:500px){{.checkout,.settings{{grid-template-columns:1fr}}}}
{mutation}
</style></head><body><header>{family.title()}</header>{body}</body></html>"""
