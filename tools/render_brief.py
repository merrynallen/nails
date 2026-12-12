"""Build the full nail brief email.

Usage: python3 render_brief.py brief.json OUTDIR
brief.json: {"client": "Name", "date": "Saturday 19 December 2026" or "",
  "sections": [{"title": "...", "lines": ["..."]}],          # in order; first may be "⚠ Allergies or sensitivities"
  "visual": {"shape": "Round", "length": "Medium",
     "nails": [10 x {"base":"#rrggbb","accent":"#rrggbb","colours":["#rrggbb",...],
                     "art":"none|blobs|swirl|block|dots|wave|french|line",
                     "finish":["glossy","matte","chrome","jelly","glitter","cateye","ombre"],"gems":false}]},
  "photos": ["/abs/path/Photo 1.jpg", ...]}
Writes OUTDIR/nails.png and OUTDIR/email.html. In email.html, cid:att0 is nails.png and
cid:att1.. are the photos in order, so attach nails.png first, then the photos, all inline.
"""
import json, sys, os, html, re
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
brief = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
FING = ["Thumb", "Index", "Middle", "Ring", "Little"]

def clean_nail(n):
    h = lambda c: c if isinstance(c, str) and HEX.match(c) else None
    fin = n.get("finish") or []
    return {"base": h(n.get("base")) or "#e8c4b8", "accent": h(n.get("accent")) or "#ffffff",
            "pal": [c for c in map(h, n.get("colours") or []) if c],
            "art": n.get("art") if n.get("art") in ["none","blobs","swirl","block","dots","wave","french","line"] else "none",
            "gems": n.get("gems") is True,
            "finish": {k: (k in fin) for k in ["chrome","matte","glitter","jelly","cateye","ombre"]}}

vis = brief.get("visual") or {}
nails = [clean_nail(n) for n in (vis.get("nails") or [])][:10]
png = os.path.join(out, "nails.png")
if len(nails) == 10:
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 760, "height": 900}, device_scale_factor=2)
        pg.set_content("<html><body style='margin:0;background:#fff;font-family:Arial,sans-serif'><div id=w></div></body></html>")
        pg.add_script_tag(path=os.path.join(HERE, "nails.js"))
        pg.evaluate("""([v,nails,F])=>{const shape=SHAPES.includes(v.shape)?v.shape:'Oval',len=LENS.includes(v.length)?v.length:'Medium';
          const fig=(n,i)=>`<div style="background:#f0f0f0;border-radius:18px;padding:10px 4px 8px;text-align:center"><div style="height:150px;display:flex;align-items:flex-end;justify-content:center">${nailSvg({...n,shape,len},'e'+i).replace('<svg ','<svg style="height:150px;width:auto" ')}</div><div style="font-size:15px;color:#111;margin-top:6px">${F[i%5]}</div></div>`;
          const row=(lab,a,o)=>`<div style="font-size:15px;color:#666;margin:6px 0 8px">${lab}</div><div style="display:grid;grid-template-columns:repeat(5,1fr);gap:8px">${a.map((n,i)=>fig(n,o+i)).join('')}</div>`;
          document.getElementById('w').innerHTML=`<div style="padding:16px;width:728px">${row('Left hand',nails.slice(0,5),0)}<div style="height:14px"></div>${row('Right hand',nails.slice(5),5)}</div>`}""", [vis, nails, FING])
        pg.query_selector("#w > div").screenshot(path=png); b.close()
else:
    png = None

e = lambda s: html.escape(str(s))
ACC, INK, SOFT, LINE = "#0fa596", "#111111", "#666666", "#dcdcdc"
SERIF = "Georgia,'Times New Roman',serif"; SANS = "Arial,Helvetica,sans-serif"
cards = []; n = 0
for s in brief["sections"]:
    warn = s["title"].startswith("⚠")
    title = "Allergies or sensitivities" if warn else s["title"]
    if not warn: n += 1
    eye = "PLEASE NOTE" if warn else f"SECTION {n}"
    lines = "".join(f'<tr><td valign="top" style="color:{SOFT};padding:3px 10px 3px 0;font:16px {SANS}">&ndash;</td><td style="padding:3px 0;font:16px/1.5 {SANS};color:{INK}">{e(l)}</td></tr>' for l in s.get("lines", []))
    visual = ""
    if png and s["title"].lower().startswith("nail-by-nail"):
        visual = (f'<img src="cid:att0" width="100%" style="display:block;width:100%;max-width:560px;height:auto;border:0;margin:8px 0 6px" alt="Nail mock-ups">'
                  f'<p style="margin:0 0 10px;font:12px {SANS};color:{SOFT}">Illustrative mock-ups. The final design is agreed at the appointment.</p>')
    cards.append(f'''<tr><td style="padding:0 0 14px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:2px solid {'#c62828' if warn else LINE};border-radius:22px;background:{'#fdf1f1' if warn else '#ffffff'}"><tr><td style="padding:22px 24px">
<p style="margin:0 0 4px;font:600 12px {SANS};letter-spacing:3px;color:{'#c62828' if warn else ACC}">{eye}</p>
<p style="margin:0 0 8px;font:28px/1.15 {SERIF};color:{'#c62828' if warn else INK}">{e(title)}</p>{visual}
<table role="presentation" cellpadding="0" cellspacing="0">{lines}</table></td></tr></table></td></tr>''')
photos = brief.get("photos") or []
if photos:
    cells = "".join(f'<td width="50%" valign="top" style="padding:6px"><img src="cid:att{i+1 if png else i}" width="100%" style="display:block;width:100%;height:auto;border-radius:16px" alt="Photo {i+1}"><p style="margin:6px 0 0;font:14px {SANS};color:{SOFT}">Photo {i+1}</p></td>' + ("</tr><tr>" if i % 2 == 1 else "") for i in range(len(photos)))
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
print(json.dumps({"nails_png": png, "email_html": os.path.join(out, "email.html"), "photos": photos}))
