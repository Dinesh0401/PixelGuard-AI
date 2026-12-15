"""Synthetic raster scenes with known geometry; not real website screenshots."""
from PIL import Image, ImageDraw
from .geometry import Box, Element


CASES = ("unchanged", "color_change", "overlap", "offscreen")


def scene(template: int, case: str):
    if case not in CASES or template < 0:
        raise ValueError("unknown case or invalid template")
    w, h = 320, 200
    offset = template % 31
    y = 45 + template % 19
    first = Box(20+offset,y,105,35)
    second = Box(175+offset,y,100,35)
    if case == "overlap":
        second = Box(first.x+65,y+10,100,35)
    elif case == "offscreen":
        second = Box(w-40,y,100,35)
    elements = [Element("first",first,"controls"),Element("second",second,"controls")]
    image = Image.new("RGB",(w,h),(245,245,245))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0,0,w-1,25),fill=(36,46,67))
    for i,e in enumerate(elements):
        b=e.box
        fill = (33,126,180) if i==0 else (45,150,90)
        if case=="color_change" and i==1:
            fill=(190,70,140)
        draw.rectangle((int(b.x),int(b.y),int(b.x+b.width-1),int(b.y+b.height-1)),fill=fill)
        draw.text((int(b.x)+8,int(b.y)+8),e.key,fill="white")
    return image,elements
