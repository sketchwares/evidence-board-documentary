"""9:16 Vintage 2D Silent-Film Insert for 300 Million Yen Robbery (Fuchu Road Flare Trick).
Frames: 381..648 (t = 12.70s -> 21.60s, 8.90s total)."""
import numpy as np, cv2, math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F0, F1 = 381, 648
T0, T1 = F0 / FPS, F1 / FPS      # 12.70 -> 21.60
S2 = T0 + 2.20                   # 14.90: side-view street flare trick
FLASH_T = T0 + 4.25              # 16.95: "RUN!" flare ignition flash
S3 = T0 + 6.90                   # 19.60: intertitle card

def _pick_font(candidates):
    for p in candidates:
        if os.path.exists(p): return p
    return candidates[0]

MONO = _pick_font([
    "/usr/share/fonts/truetype/liberation2/LiberationMono-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
])
SERIF = _pick_font([
    "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
])

INK = (44, 34, 24)
PAPER = (224, 208, 174)
MID = (152, 130, 96)
DARK = (82, 64, 44)
ACCENT = (255, 90, 31)           # Road-Flare Signal Orange matching board accent

def F(p, s): return ImageFont.truetype(p, int(s))
def cl(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = cl(x); return x*x*(3-2*x)
def J(t, k, a=2.2):
    q = int(t*12); r = np.random.default_rng(q*97 + k); return r.uniform(-a, a)

def wline(d, pts, t, k, fill=INK, w=5):
    pts = [(x+J(t, k+i), y+J(t, k+i+50)) for i, (x, y) in enumerate(pts)]
    d.line(pts, fill=fill, width=w, joint="curve")

def wpoly(d, pts, t, k, fill, outline=INK, w=4):
    pts = [(x+J(t, k+i, 1.5), y+J(t, k+i+50, 1.5)) for i, (x, y) in enumerate(pts)]
    d.polygon(pts, fill=fill); d.line(pts+[pts[0]], fill=outline, width=w)

# ---------- Scene 1: 9:16 Schematic Fuchu Prison Street Stop ----------
PATH = [(520, 1760), (520, 1320), (520, 860)]
def map_scene(t):
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    for y in range(0, H, 70): d.line([(0, y), (W, y)], fill=(212, 195, 160), width=1)
    for x in range(0, W, 70): d.line([(x, 0), (x, H)], fill=(212, 195, 160), width=1)
    # Fuchu Prison compound on right
    wpoly(d, [(620, 560), (980, 560), (980, 1180), (620, 1180)], t, 15, (198, 178, 144), INK, 5)
    d.text((665, 840), "FUCHU PRISON", font=F(MONO, 30), fill=INK)
    # Street
    wline(d, [(520, 260), (520, H)], t, 10, INK, 46); d.line([(520, 260), (520, H)], fill=PAPER, width=32)
    d.text((70, 120), "FUCHU, TOKYO · 1968", font=F(SERIF, 54), fill=INK)
    d.text((70, 192), "200 METERS FROM TOSHIBA", font=F(MONO, 30), fill=DARK)
    # Bank car rolling up and stopped by motorcycle
    u = ease((t - T0 - 0.20) / 1.15)
    cy = 1660 - 760 * u
    for y_dash in range(int(cy), 1680, 44):
        d.line([(520, y_dash), (520, min(1680, y_dash+22))], fill=ACCENT, width=8)
    d.rounded_rectangle([520-26, cy-46, 520+26, cy+46], 8, fill=INK)
    # Motorcycle blocking ahead
    d.rounded_rectangle([520-16, 770-26, 520+16, 770+26], 6, fill=PAPER, outline=ACCENT, width=5)
    if t > T0 + 1.0:
        u2 = cl((t - T0 - 1.0) / 0.35); pts = []
        for i in range(int(60*u2)+2):
            th = -1.6 + 2*math.pi*1.05*i/60
            pts.append((520 + 145*math.cos(th) + J(t, i, 2), 840 + 125*math.sin(th) + J(t, i+9, 2)))
        d.line(pts, fill=ACCENT, width=8)
        d.text((90, 620), "CAR BLOCKED"[:int((t-T0-1.0)*28)], font=F(MONO, 36), fill=ACCENT)
    return im

# ---------- Scene 2: 9:16 Side-View Rainy Street & Road Flare Trick ----------
def sedan(d, x, y, t):
    wpoly(d, [(x-260, y), (x+260, y), (x+250, y-85), (x+130, y-95), (x+70, y-165), (x-110, y-165), (x-170, y-95), (x-255, y-80)], t, 300, DARK, INK, 4)
    wpoly(d, [(x-95, y-150), (x+55, y-150), (x+100, y-98), (x-130, y-98)], t, 310, PAPER, INK, 3)
    for wx in (x-155, x+155):
        d.ellipse([wx-48, y-28, wx+48, y+68], fill=(34, 26, 20))
        d.ellipse([wx-24, y-4, wx+24, y+44], fill=(134, 114, 86))

def clerk(d, x, y, t, k, running=0.0):
    s = 1.0
    wpoly(d, [(x-24, y), (x+24, y), (x+26, y-125), (x-26, y-125)], t, k, (32, 24, 18), INK, 3)
    d.ellipse([x-18, y-165, x+18, y-128], fill=(32, 24, 18))
    stride = math.sin(t*22 + k) * 28 * running
    wline(d, [(x-8, y), (x-8-stride, y+88)], t, k+5, (32, 24, 18), 13)
    wline(d, [(x+8, y), (x+8+stride, y+88)], t, k+9, (32, 24, 18), 13)

def street_trick(t):
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    lt = t - S2
    for i in range(0, 1260, 14):
        d.rectangle([0, i, W, i+14], fill=tuple(int(c*(0.84 + 0.16*i/1260)) for c in PAPER))
    # Prison concrete wall in background
    d.rectangle([0, 920, W, 1260], fill=(166, 148, 118))
    d.line([(0, 920), (W, 920)], fill=INK, width=5)
    for wx in range(0, W, 180): d.line([(wx, 920), (wx, 1260)], fill=DARK, width=3)
    # Wet road
    d.rectangle([0, 1260, W, H], fill=(182, 164, 132))
    d.line([(0, 1260), (W, 1260)], fill=INK, width=5)
    # Rain streaks
    r = np.random.default_rng(int(t*12)+99)
    for _ in range(28):
        rx = int(r.integers(0, W)); ry = int(r.integers(0, 1400))
        d.line([(rx, ry), (rx-14, ry+65)], fill=MID, width=2)
    # Black Nissan sedan stopped on left-center
    sedan(d, 380, 1320, t)
    # Fake officer crouching under car, then flare erupts at FLASH_T!
    st = t - FLASH_T
    if st < 0:
        # Crouching silhouette near underside
        wpoly(d, [(320, 1340), (410, 1340), (400, 1385), (320, 1385)], t, 500, (24, 18, 12))
        d.text((130, 820), "CRAWLS UNDER CAR"[:int(max(0, lt-0.2)*26)], font=F(MONO, 34), fill=ACCENT)
    else:
        # Organic rising sepia smoke clouds + glowing orange flare core under car
        for k, (dx, dy, base_r) in enumerate([(-110, -40, 42), (-40, -95, 54), (45, -135, 62), (115, -75, 48), (-15, -185, 58), (85, -205, 50)]):
            rad = base_r + min(st, 1.8) * (18 + k*4)
            ox = 380 + dx + math.sin(t*5 + k)*14 + st*24
            oy = 1350 + dy - st*(58 + k*12)
            d.ellipse([ox-rad, oy-rad, ox+rad, oy+rad], fill=(228, 218, 194), outline=MID, width=3)
        # Bright glowing signal-orange flare core underneath chassis
        fr = 24 + 8*math.sin(t*28)
        d.ellipse([380-fr*1.6, 1345-fr, 380+fr*1.6, 1345+fr], fill=ACCENT)
        d.ellipse([380-fr*0.7, 1345-fr*0.5, 380+fr*0.7, 1345+fr*0.5], fill=(255, 220, 140))
        d.text((130, 820), "ROAD FLARE IGNITED!"[:int(st*36)], font=F(MONO, 38), fill=ACCENT)
    # Four bank clerks scattering to the right after FLASH_T
    run = ease((t - FLASH_T) / 1.8) if t > FLASH_T else 0.0
    for idx, base_x in enumerate((710, 790, 870, 950)):
        cx = base_x + run * (360 + idx*35)
        clerk(d, cx, 1290, t, 700 + idx*19, running=1.0 if run > 0.05 else 0.0)
    return im

# ---------- Scene 3: 9:16 Classic Silent-Film Intertitle ----------
def intertitle(t):
    im = Image.new("RGB", (W, H), (18, 16, 14)); d = ImageDraw.Draw(im)
    d.rectangle([80, 260, W-80, H-260], outline=(204, 188, 152), width=5)
    d.rectangle([104, 284, W-104, H-284], outline=(204, 188, 152), width=2)
    for (x, y) in ((104, 284), (W-104, 284), (104, H-284), (W-104, H-284)):
        d.ellipse([x-13, y-13, x+13, y+13], fill=ACCENT)
    lines = [
        ("3 MINUTES.", 750, F(SERIF, 108)),
        ("Just a road flare.", 940, F(SERIF, 74)),
        ("300 million yen gone.", 1040, F(SERIF, 68)),
    ]
    for s, y, ff in lines:
        bb = ff.getbbox(s); w = bb[2] - bb[0]
        d.text(((W-w)/2 - bb[0], y), s, font=ff, fill=(236, 224, 198))
    d.line([(W/2-170, 895), (W/2+170, 895)], fill=ACCENT, width=5)
    return im

# ---------- Film Treatment (Preserving Road-Flare Signal Orange Accent) ----------
yy, xx = np.ogrid[:H, :W]
VIG = (1 - .62*np.clip(((xx-W/2)/(W*.58))**2 + ((yy-H/2)/(H*.58))**2, 0, 1))[..., None].astype(np.float32)

def film(img, t, fi):
    a = np.asarray(img).astype(np.float32)
    g = a.mean(axis=2, keepdims=True)
    sep = np.concatenate([g*1.07, g*.95, g*.78], 2)
    orangemask = ((a[..., 0] > 200) & (a[..., 1] < 130) & (a[..., 2] < 70))[..., None]
    a = np.where(orangemask, a, sep*.85 + a*.15)
    r = np.random.default_rng(fi)
    a *= 0.93 + 0.07*r.random()
    a = a*VIG + r.normal(0, 12, (H, W, 1))
    out = np.clip(a, 0, 255).astype(np.uint8)
    for _ in range(r.integers(0, 3)):
        x = int(r.integers(0, W))
        cv2.line(out, (x, 0), (x+int(r.integers(-18, 18)), H), (235, 225, 200) if r.random() < .6 else (40, 30, 20), 1)
    for _ in range(r.integers(2, 7)):
        cv2.circle(out, (int(r.integers(0, W)), int(r.integers(0, H))), int(r.integers(1, 4)), (25, 18, 12), -1)
    M = np.float32([[1, 0, r.normal(0, 1.4)], [0, 1, r.normal(0, 1.8)]])
    out = cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return out

def frame(fi):
    t = fi / FPS
    tq = math.floor(t*12)/12 if (t < FLASH_T - 0.05 or t > FLASH_T + 0.35) else t
    if t < S2: img = map_scene(tq)
    elif t < S3: img = street_trick(tq)
    else: img = intertitle(tq)
    out = film(img, t, fi)
    st = t - FLASH_T
    if 0 <= st < .25:
        k = 1 - st/.25
        out = np.clip(out.astype(np.float32) + 230*k, 0, 255).astype(np.uint8)
        out = np.roll(out, int(16*k), axis=0)
    def iris(o, r):
        m = ((xx-W/2)**2 + (yy-H/2)**2 <= r*r).astype(np.float32)[..., None]
        m = cv2.GaussianBlur(m, (0, 0), 6)[..., None] if m.ndim == 3 else m
        return (o*m).astype(np.uint8)
    full = math.hypot(W/2, H/2)
    if t < T0 + .45: out = iris(out, full*ease((t-T0)/.45))
    if S2 - .20 < t < S2: out = iris(out, full*(1-ease((t-(S2-.20))/.20)))
    if S2 <= t < S2 + .24: out = iris(out, full*ease((t-S2)/.24))
    if t > T1 - .40: out = iris(out, full*(1-ease((t-(T1-.40))/.40)))
    return cv2.cvtColor(out, cv2.COLOR_RGB2BGR)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for s in sys.argv[2].split(","):
            cv2.imwrite(f"v_{s}.jpg", frame(int(float(s)*FPS)))
    else:
        p = subprocess.Popen([
            "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "vintage.mp4"
        ], stdin=subprocess.PIPE)
        for fi in range(F0, F1):
            p.stdin.write(frame(fi).tobytes())
        p.stdin.close(); p.wait()
