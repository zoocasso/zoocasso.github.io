# EN copy of the XR demo: same frames and timing, caption band redrawn in English (bands matched to the KR source frames)
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat
import os
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img')
SRC = os.path.join(IMG, 'xr-demo.webp')
OUT = os.path.join(IMG, 'xr-demo-en.webp')
REF = {0: ('Lights on · camera feed', False), 12: ('Lights off · camera feed', False), 61: ('Foggy water tank · camera feed', False),
       15: ('Lights off · pressing the button', False), 45: ('Low-light restoration on', True),
       75: ('Foggy water tank · pressing the button', False), 105: ('Fog removal on', True)}
W3 = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 18, index=0)
W6 = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 18, index=1)
im = Image.open(SRC)
frames, durs = [], []
for i in range(im.n_frames):
    im.seek(i); im.load(); durs.append(im.info['duration']); frames.append(im.convert('RGB'))
band = lambda f: f.crop((0, 0, 720, 44)).convert('L')
refs = {k: band(frames[k]) for k in REF}
labels = []
for i, f in enumerate(frames):
    b = band(f)
    d = {k: ImageStat.Stat(ImageChops.difference(b, r)).mean[0] for k, r in refs.items()}
    k = min(d, key=d.get); labels.append(k)
    if d[k] > 3: print('far match', i, k, round(d[k], 2))
runs = []
for i, k in enumerate(labels):
    if not runs or runs[-1][0] != k: runs.append([k, i, i])
    else: runs[-1][2] = i
print('runs', [(REF[k][0], a, b) for k, a, b in runs])
out = []
for i, f in enumerate(frames):
    text, on = REF[labels[i]]
    g = f.copy(); dr = ImageDraw.Draw(g)
    dr.rectangle((0, 0, 719, 43), fill=(14, 14, 14))
    if on:
        dr.rectangle((14, 13, 22, 31), fill=(196, 60, 87))
        dr.text((32, 22), text, font=W6, fill=(255, 255, 255), anchor='lm')
    else:
        dr.text((15, 22), text, font=W3, fill=(215, 215, 215), anchor='lm')
    out.append(g)
out[0].save(OUT, save_all=True, append_images=out[1:], duration=durs, loop=0, quality=80, method=4)
import os; print('bytes', os.path.getsize(OUT), 'src', os.path.getsize(SRC))
