"""Build receipt.svg, the profile header, in the manner of a Poetry Voucher receipt.

python3 assets/make_receipt.py path/to/courier-prime-latin-400.woff2
Courier Prime is embedded under the SIL Open Font License (assets/OFL-CourierPrime.txt).
"""
import base64
import random
import sys
from pathlib import Path
from xml.sax.saxutils import escape

FONT = Path(sys.argv[1]).read_bytes()
OUT = Path(__file__).with_name("receipt.svg")

COLS = 36
SIZE = 12.5
ADVANCE = SIZE * 0.6
LINE = 17.5
MARGIN = 18
PAPER_W = MARGIN * 2 + COLS * ADVANCE
TOP = 10  # room for the torn top edge

# (kind, text, right)  kinds: c = centred, l = left/right pair, rule, gap, h = heading
ROWS = [
    ("c", "HANPU LI", None),
    ("c", "WRITER · RESEARCHER", None),
    ("c", "LONDON", None),
    ("gap", None, None),
    ("l", "STORE  GITHUB", "TILL 01"),
    ("l", "OPERATOR  HANPU LI", "TRANS 0001"),
    ("rule", None, None),
    ("h", "RESEARCH AND WRITING", None),
    ("l", "  FIRST LOVE (MIIKE)", "1"),
    ("l", "  SHEPPERTON SPATIAL AUDIT", "1"),
    ("h", "PUBLISHING", None),
    ("l", "  POETRY VOUCHER", "1"),
    ("h", "TOOLS", None),
    ("l", "  SCOPERAIL", "1"),
    ("l", "  LUMENDISPLAY", "1"),
    ("l", "  PHOSIGNAL", "1"),
    ("h", "ARCHIVE", None),
    ("l", "  LONDON CHINATOWN F&B", "1"),
    ("rule", None, None),
    ("l", "NUMBER OF ITEMS", "7"),
    ("l", "TOTAL TO PAY", "GBP 0.00"),
    ("l", "TENDERED", "READING"),
    ("rule", None, None),
    ("c", "NO PAYMENT PROCESSED", None),
    ("c", "NOT PROOF OF PURCHASE", None),
    ("gap", None, None),
    ("c", "THANK YOU", None),
    ("barcode", None, None),
    ("c", "GITHUB 2026.11.30", None),
]

body = []
y = TOP + 30
for kind, text, right in ROWS:
    if kind == "gap":
        y += LINE * 0.6
        continue
    if kind == "rule":
        body.append(f'<text x="{MARGIN}" y="{y:.1f}" class="t dim">{"-" * COLS}</text>')
    elif kind == "barcode":
        rnd = random.Random("hanpuli")
        x, bars = MARGIN + ADVANCE * 6, []
        end = PAPER_W - MARGIN - ADVANCE * 6
        while x < end:
            w = rnd.choice((1, 1, 1.5, 2, 3))
            bars.append(f'<rect x="{x:.1f}" y="{y - 11:.1f}" width="{w}" height="30"/>')
            x += w + rnd.choice((1, 1.5, 2, 2.5))
        body.append(f'<g class="ink">{"".join(bars)}</g>')
        y += LINE * 1.6
    elif kind == "c" and text == "HANPU LI":
        # thermal printers print the shop name double height
        y += LINE * 0.55
        body.append(f'<text x="{PAPER_W / 2:.1f}" y="0" text-anchor="middle" class="t b" transform="translate(0 {y:.1f}) scale(1 1.9)">{escape(text)}</text>')
        y += LINE * 0.5
    elif kind in ("c", "h"):
        cls = "t b" if kind == "h" else "t"
        if kind == "c":
            body.append(f'<text x="{PAPER_W / 2:.1f}" y="{y:.1f}" text-anchor="middle" class="{cls}">{escape(text)}</text>')
        else:
            body.append(f'<text x="{MARGIN}" y="{y:.1f}" class="{cls}">{escape(text)}</text>')
    else:
        body.append(f'<text x="{MARGIN}" y="{y:.1f}" class="t">{escape(text)}</text>')
        body.append(f'<text x="{PAPER_W - MARGIN:.1f}" y="{y:.1f}" text-anchor="end" class="t">{escape(right)}</text>')
    y += LINE

paper_h = y + 14 - TOP
SLOT = TOP + paper_h  # the paper runs on into the printer below this line
tooth = 8
# torn top edge (cut from the previous receipt), walked left to right
pts = [f"M0 {SLOT + 6:.1f}", f"V{TOP:.1f}"]
x, up = 0.0, True
while x < PAPER_W:
    x = min(PAPER_W, x + tooth / 2)
    pts.append(f"L{x:.1f} {TOP - (5 if up else 0):.1f}")
    up = not up
pts += [f"V{SLOT + 6:.1f}", "Z"]
paper = " ".join(pts)

H = SLOT + 12
W = PAPER_W + 24
font64 = base64.b64encode(FONT).decode()
feed = paper_h + 8
lines = int(paper_h / LINE)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" viewBox="-12 0 {W:.1f} {H:.1f}" width="{W:.0f}" height="{H:.0f}" role="img" aria-labelledby="title desc">
<title id="title">Hanpu Li</title>
<desc id="desc">A receipt-style header. Hanpu Li, writer and researcher, London. Items: research and writing, publishing, tools, archive. Total to pay GBP 0.00.</desc>
<!-- Courier Prime, Copyright 2015 The Courier Prime Project Authors, SIL Open Font License 1.1 (assets/OFL-CourierPrime.txt). -->
<style>
@font-face {{ font-family: "Receipt"; src: url(data:font/woff2;base64,{font64}) format("woff2"); }}
.t {{ font: {SIZE}px "Receipt", "Courier Prime", "Courier New", monospace; fill: #1c1b19; white-space: pre; }}
.b {{ font-weight: 400; letter-spacing: 0.06em; }}
.dim {{ fill: #8a857c; }}
.ink {{ fill: #1c1b19; }}
.paper {{ fill: #f5f2eb; stroke: #d9d3c7; stroke-width: 0.8; }}
.slot {{ fill: #2a2926; }}
.feed {{ animation: feed 2.6s steps({lines}, end) 0.4s both; }}
@keyframes feed {{ from {{ transform: translateY({feed:.0f}px); }} to {{ transform: translateY(0); }} }}
@media (prefers-reduced-motion: reduce) {{ .feed {{ animation: none; }} }}
</style>
<defs>
<clipPath id="out"><rect x="-12" y="0" width="{W:.1f}" height="{SLOT + 1:.1f}"/></clipPath>
<filter id="shadow" x="-10%" y="-5%" width="120%" height="115%"><feDropShadow dx="0" dy="1.5" stdDeviation="2" flood-color="#000" flood-opacity="0.18"/></filter>
</defs>
<g clip-path="url(#out)">
<g class="feed">
<path class="paper" filter="url(#shadow)" d="{paper}"/>
{chr(10).join(body)}
</g>
</g>
<rect class="slot" x="-10" y="{SLOT - 1:.1f}" width="{PAPER_W + 20:.1f}" height="8" rx="4"/>
</svg>
"""
OUT.write_text(svg)
print(OUT, f"{len(svg) / 1024:.1f} KB", f"{W:.0f}x{H:.0f}")
