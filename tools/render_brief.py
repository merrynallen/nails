"""Build the full nail brief email.

Usage: python3 render_brief.py brief.json OUTDIR
brief.json: {"client": "Name", "date": "Saturday 19 December 2026" or "",
  "sections": [{"title": "...", "lines": ["..."]}],          # in order; first may be "⚠ Allergies or sensitivities"
  "visual": {"shape": "Round", "length": "Medium",
     "skin": ["#c98d72","#efc4aa"],   # optional: edge and centre skin tones
     "nails": [10 x {"base":"#rrggbb","accent":"#rrggbb","colours":["#rrggbb",...],
                     "svg": "<custom art markup>",   # optional, preferred: your own design for this nail
                     "art":"none|blobs|swirl|block|dots|wave|french|line",  # fallback preset if no svg
                     "finish":["glossy","matte","chrome","jelly","glitter","cateye","ombre"],"gems":false}]},
  Nail order: Left thumb, index, middle, ring, little, then Right thumb, index, middle, ring, little.
  Custom "svg" art is drawn in a box 100 wide x 160 tall: y=0 is the free edge (tip), y=160 the cuticle;
  it is clipped to the nail shape, then shaded, glossed and finished automatically. Allowed elements:
  g, path, circle, ellipse, rect, polygon, polyline, line, defs, linearGradient, radialGradient, stop
  (no text, images or scripts). Gradients need an id; ids are made unique per nail automatically.
  "photos": ["/abs/path/Photo 1.jpg", ...]}
Writes OUTDIR/left_hand.png, OUTDIR/right_hand.png, OUTDIR/nail_01.png .. nail_10.png and OUTDIR/email.html.
Attach them inline in exactly this order: left_hand.png (cid:att0), right_hand.png (att1), nail_01..nail_10
(att2..att11), then the photos (att12..). The printed JSON lists "attachments" in that order. Without a valid
"visual", no design images are made and the photos start at cid:att0.
"""
import json, sys, os, html, re
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
brief = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
FING = ["Thumb", "Index", "Middle", "Ring", "Little"]

import xml.etree.ElementTree as ET
OK_TAGS={"g","path","circle","ellipse","rect","polygon","polyline","line","defs","linearGradient","radialGradient","stop"}
OK_ATTR={"d","cx","cy","r","rx","ry","x","y","x1","y1","x2","y2","fx","fy","width","height","points","fill","stroke","stroke-width",
 "stroke-linecap","stroke-linejoin","stroke-dasharray","opacity","fill-opacity","stroke-opacity","transform","id","offset",
 "stop-color","stop-opacity","gradientTransform","gradientUnits","fill-rule"}
def clean_svg(markup, prefix):
    if not isinstance(markup, str) or not markup.strip(): return ""
    try: root = ET.fromstring("<g>" + markup + "</g>")
    except ET.ParseError: return ""
    def walk(el):
        tag = el.tag.split("}")[-1]
        if tag not in OK_TAGS: return ""
        attrs = []
        for k, v in el.attrib.items():
            k = k.split("}")[-1]
            if k not in OK_ATTR or re.search(r"javascript|expression|<|>|data:|http", v, re.I): continue
            v = re.sub(r"url\(#([\w-]+)\)", lambda m: f"url(#{prefix}{m.group(1)})", v)
            if k == "id": v = prefix + v
            attrs.append(f'{k}="{html.escape(v, quote=True)}"')
        inner = "".join(walk(c) for c in el)
        return f"<{tag} {' '.join(attrs)}>{inner}</{tag}>"
    return "".join(walk(c) for c in root)[:40000]

def clean_nail(n, i=0):
    h = lambda c: c if isinstance(c, str) and HEX.match(c) else None
    fin = n.get("finish") or []
    return {"base": h(n.get("base")) or "#e8c4b8", "accent": h(n.get("accent")) or "#ffffff",
            "pal": [c for c in map(h, n.get("colours") or []) if c],
            "art": n.get("art") if n.get("art") in ["none","blobs","swirl","block","dots","wave","french","line"] else "none",
            "gems": n.get("gems") is True, "svg": clean_svg(n.get("svg"), f"u{i}_"),
            "finish": {k: (k in fin) for k in ["chrome","matte","glitter","jelly","cateye","ombre"]}}

vis = brief.get("visual") or {}
nails = [clean_nail(n, i) for i, n in enumerate(vis.get("nails") or [])][:10]
hands = []; closes = []
if len(nails) == 10:
    skin = vis.get("skin") if isinstance(vis.get("skin"), list) and len(vis["skin"]) == 2 and all(isinstance(c, str) and HEX.match(c) for c in vis["skin"]) else None
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 700, "height": 770}, device_scale_factor=2)
        for side, part in (("left", nails[:5]), ("right", nails[5:])):
            pg.set_content("<body style='margin:0'></body>"); pg.add_script_tag(path=os.path.join(HERE, "hand.js"))
            svg = pg.evaluate("([o])=>handSvg(o)", [{"hand": side, "shape": vis.get("shape"), "length": vis.get("length"), "skin": skin, "nails": part}])
            pg.set_content("<body style='margin:0'>" + svg.replace("<svg ", "<svg style='width:700px;height:auto;display:block' ", 1) + "</body>")
            path = os.path.join(out, f"{side}_hand.png"); pg.screenshot(path=path, type="png", clip={"x": 40, "y": 40, "width": 620, "height": 500}); hands.append(path)
        pg.set_viewport_size({"width": 300, "height": 380})
        for i, n in enumerate(nails):
            pg.set_content("<body style='margin:0'></body>"); pg.add_script_tag(path=os.path.join(HERE, "hand.js"))
            svg = pg.evaluate("([o])=>nailCloseSvg(o)", [{"shape": vis.get("shape"), "length": vis.get("length"), "skin": skin, "nail": n}])
            pg.set_content("<body style='margin:0'>" + svg + "</body>")
            path = os.path.join(out, f"nail_{i+1:02d}.png"); pg.screenshot(path=path, type="png"); closes.append(path)
        b.close()
png = bool(hands)

e = lambda s: html.escape(str(s))
ACC, INK, SOFT, LINE = "#0fa596", "#111111", "#666666", "#dcdcdc"
SERIF = "Georgia,'Times New Roman',serif"; SANS = "Arial,Helvetica,sans-serif"
cards = []; n = 0
for s in brief["sections"]:
    warn = s["title"].startswith("⚠")
    title = "Allergies or sensitivities" if warn else s["title"]
    if not warn: n += 1
    eye = "PLEASE NOTE" if warn else f"SECTION {n}"
    bullet = lambda l: (f'<tr><td valign="top" width="18" style="color:{ACC};padding:7px 8px 7px 0;font:bold 18px/1.4 {SANS}">&bull;</td>'
                        f'<td style="padding:7px 0;font:16px/1.55 {SANS};color:{INK};border-bottom:1px solid #f0f0f0">{e(l)}</td></tr>')
    lines = "".join(bullet(l) for l in s.get("lines", []))
    visual = ""
    if png and closes and s["title"].lower().startswith("nail-by-nail"):
        FN = ["Left thumb","Left index","Left middle","Left ring","Left little","Right thumb","Right index","Right middle","Right ring","Right little"]
        src = list(s.get("lines", []))
        rows = ""
        for i in range(10):
            text = src[i] if i < len(src) else ""
            m = re.match(r"\s*(left|right)\s+(thumb|index|middle|ring|little)\w*\s*[:\-–—]\s*", text, re.I)
            if m: text = text[m.end():]
            rows += (f'<tr><td width="132" valign="top" style="padding:12px 14px 12px 0;border-bottom:1px solid #eeeeee">'
                     f'<img src="cid:att{i+2}" width="120" style="display:block;width:120px;height:auto;border-radius:14px" alt="{FN[i]} design"></td>'
                     f'<td valign="top" style="padding:12px 0;border-bottom:1px solid #eeeeee"><p style="margin:0 0 4px;font:600 12px {SANS};letter-spacing:2px;color:{ACC}">{FN[i].upper()}</p>'
                     f'<p style="margin:0;font:15px/1.55 {SANS};color:{INK}">{e(text)}</p></td></tr>')
        extra = "".join(bullet(l) for l in src[10:])
        img = lambda cid, lab: (f'<p style="margin:10px 0 4px;font:14px {SANS};color:{SOFT}">{lab}</p>'
                  f'<img src="cid:{cid}" width="100%" style="display:block;width:100%;max-width:560px;height:auto;border:0;border-radius:16px" alt="{lab} design">')
        visual = (img("att0", "Left hand") + img("att1", "Right hand") +
                  f'<p style="margin:8px 0 6px;font:12px {SANS};color:{SOFT}">Illustrated mock-ups of the proposed design. The final design is agreed at the appointment.</p>'
                  f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>' +
                  (f'<table role="presentation" cellpadding="0" cellspacing="0">{extra}</table>' if extra else ""))
        lines = ""
    elif png and s["title"].lower().startswith("nail-by-nail"):
        img = lambda cid, lab: (f'<p style="margin:10px 0 4px;font:14px {SANS};color:{SOFT}">{lab}</p>'
                  f'<img src="cid:{cid}" width="100%" style="display:block;width:100%;max-width:560px;height:auto;border:0;border-radius:16px" alt="{lab} design">')
        visual = (img("att0", "Left hand") + img("att1", "Right hand") +
                  f'<p style="margin:8px 0 10px;font:12px {SANS};color:{SOFT}">Illustrated mock-ups of the proposed design. The final design is agreed at the appointment.</p>')
    cards.append(f'''<tr><td style="padding:0 0 14px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:2px solid {'#c62828' if warn else LINE};border-radius:22px;background:{'#fdf1f1' if warn else '#ffffff'}"><tr><td style="padding:22px 24px">
<p style="margin:0 0 4px;font:600 12px {SANS};letter-spacing:3px;color:{'#c62828' if warn else ACC}">{eye}</p>
<p style="margin:0 0 8px;font:28px/1.15 {SERIF};color:{'#c62828' if warn else INK}">{e(title)}</p>{visual}
<table role="presentation" cellpadding="0" cellspacing="0">{lines}</table></td></tr></table></td></tr>''')
photos = brief.get("photos") or []
if photos:
    cells = "".join(f'<td width="50%" valign="top" style="padding:6px"><img src="cid:att{i+12 if png else i}" width="100%" style="display:block;width:100%;height:auto;border-radius:16px" alt="Photo {i+1}"><p style="margin:6px 0 0;font:14px {SANS};color:{SOFT}">Photo {i+1}</p></td>' + ("</tr><tr>" if i % 2 == 1 else "") for i in range(len(photos)))
    cards.append(f'''<tr><td style="padding:0 0 14px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:2px solid {LINE};border-radius:22px"><tr><td style="padding:22px 18px">
<p style="margin:0 0 4px 6px;font:600 12px {SANS};letter-spacing:3px;color:{ACC}">INSPIRATION</p><p style="margin:0 0 8px 6px;font:28px {SERIF};color:{INK}">Inspiration photos</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{cells}</tr></table></td></tr></table></td></tr>''')
doc = f'''<!DOCTYPE html><html><body style="margin:0;background:#ffffff">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:640px">
<tr><td style="background:#0d0d0d;border-bottom:5px solid {ACC};padding:30px 26px">
<p style="margin:0 0 6px;font:600 12px {SANS};letter-spacing:3px;color:{ACC}">YOUR APPOINTMENT BRIEF</p>
<p style="margin:0;font:40px/1.1 {SERIF};color:#ffffff">{e(brief.get("client") or "Client")}</p>
<p style="margin:8px 0 0;font:15px {SANS};color:#c4c4c4">{e(brief.get("date") or "Date to be confirmed")}</p></td></tr>
<tr><td style="padding:18px 12px 6px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{"".join(cards)}</table></td></tr>
<tr><td align="center" style="padding:4px 0 26px;font:12px {SANS};color:{SOFT}">Written by Claude from the intake form and inspiration photos</td></tr>
</table></td></tr></table></body></html>'''
open(os.path.join(out, "email.html"), "w", encoding="utf-8").write(doc)
print(json.dumps({"attachments": hands + closes + photos, "hand_images": hands, "nail_images": closes, "email_html": os.path.join(out, "email.html"), "photos": photos}))
