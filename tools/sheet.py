# Contact sheet of stills for a visual check: python tools/sheet.py <stills dir> <out.jpg>
# Pink lines mark the Instagram safe zone (y 260 and y 1500 of 1920).
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(f"{d}/t_*.jpg"), key=lambda f: float(os.path.basename(f)[2:-4]))
cw, ch, cols = 360, 640, 7
rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (cols * cw, rows * (ch + 40)), '#fff'); dr = ImageDraw.Draw(S)
try: fnt = ImageFont.truetype('DejaVuSans.ttf', 26)
except OSError: fnt = ImageFont.load_default()
for i, f in enumerate(fs):
    im = Image.open(f).resize((cw, ch), Image.LANCZOS); x, y = (i % cols) * cw, (i // cols) * (ch + 40)
    S.paste(im, (x, y + 40)); dr.text((x + 10, y + 6), 't=' + os.path.basename(f)[2:-4], fill='#c00', font=fnt)
    for yy in (260, 1500): dr.line([(x, y + 40 + yy / 3), (x + cw, y + 40 + yy / 3)], fill='#f0a', width=1)
S.save(out, quality=88)
