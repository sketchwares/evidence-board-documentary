import numpy as np, cv2, math, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ASSETS = "assets/"
IMG = {k: ASSETS + v for k, v in dict(
    map="map.jpg",
    moto="moto.jpg",
    car="car.jpg",
    flare="flare.jpg",
).items()}

# 9:16 Vertical 1080p
W, H, FPS = 1080, 1920, 30
DUR = 34.0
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

# Subject-matched accent: Road-Flare Signal Orange (#ff5a1f)
ACCENT = (255, 90, 31)   # RGB
WW, WH = 4200, 5000
R = 1.6

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

rng = np.random.default_rng(1968)

# ---------- background world (Dark Tokyo Asphalt Indigo-Slate + 1968 West Tokyo Map) ----------
MAP_X0, MAP_Y0, MAP_S = 1020, 1080, 2.4
MAP = lambda x, y: (MAP_X0 + x * MAP_S, MAP_Y0 + y * MAP_S)

def build_bg():
    # Deep rain-slicked Tokyo indigo-slate BGR (38, 28, 22)
    bg = np.zeros((WH, WW, 3), np.float32) + np.array([38, 28, 22], np.float32)
    n = cv2.resize(rng.random((WH//45, WW//45)).astype(np.float32), (WW, WH), interpolation=cv2.INTER_CUBIC)
    bg += (n[..., None] - .5) * 14
    m = cv2.cvtColor(cv2.imread(IMG["map"]), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    mw, mh = int(m.shape[1] * MAP_S), int(m.shape[0] * MAP_S)
    m = cv2.resize(m, (mw, mh), interpolation=cv2.INTER_CUBIC)
    m = cv2.GaussianBlur(m, (0, 0), 1.0)
    dark, light = np.array([34, 26, 20]), np.array([134, 126, 118])
    tint = dark + (light - dark) * m[..., None]
    fy = np.minimum(np.arange(mh), np.arange(mh)[::-1]) / 260.0
    fx = np.minimum(np.arange(mw), np.arange(mw)[::-1]) / 260.0
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .84
    reg = bg[MAP_Y0:MAP_Y0+mh, MAP_X0:MAP_X0+mw]
    bg[MAP_Y0:MAP_Y0+mh, MAP_X0:MAP_X0+mw] = reg * (1 - f) + tint * f
    for g in range(0, WW, 260): bg[:, g:g+2] += 5
    for g in range(0, WH, 260): bg[g:g+2, :] += 5
    return np.clip(bg, 0, 255).astype(np.uint8)

# ---------- cards ----------
def make_card(path, wworld, border=14, crop=None, gray=True):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop(crop)
    if gray: im = im.convert("L").convert("RGB")
    pw = int(wworld * R); ph = int(im.height * pw / im.width)
    im = im.resize((pw, ph), Image.LANCZOS)
    b = int(border * R); pad = int(45 * R)
    cw, ch = pw + 2*b, ph + 2*b
    c = Image.new("RGBA", (cw + 2*pad, ch + 2*pad), (0, 0, 0, 0))
    sh = Image.new("L", c.size, 0)
    ImageDraw.Draw(sh).rectangle([pad, pad + int(14*R), pad+cw, pad+ch+int(14*R)], fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(13*R))
    c.paste((0, 0, 0, 255), (0, 0), sh)
    paper = Image.new("RGBA", (cw, ch), (234, 228, 214, 255))
    paper.paste(im, (b, b))
    c.alpha_composite(paper, (pad, pad))
    return cv2.cvtColor(np.array(c), cv2.COLOR_RGBA2BGRA)

def make_stamp(text):
    f = font(SERIF, 112*R)
    bb = f.getbbox(text)
    tw = (bb[2] - bb[0]) + int(64*R)
    th = int(158*R)
    c = Image.new("RGBA", (int(tw), int(th)), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rectangle([int(6*R), int(6*R), tw-int(6*R), th-int(6*R)], outline=ACCENT+(238,), width=int(9*R))
    d.text((int(30*R) - bb[0], int(14*R)), text, font=f, fill=ACCENT+(238,))
    a = np.array(c); noise = rng.random(a.shape[:2]) > .20; a[..., 3] = a[..., 3] * noise
    return cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA)

# ---------- precision geometry helpers ----------
def card_local_to_world(cd, lx_world, ly_world):
    rr = math.radians(cd["rot"])
    c, s = math.cos(rr), math.sin(rr)
    return (cd["c"][0] + c * lx_world - s * ly_world,
            cd["c"][1] + s * lx_world + c * ly_world)

def card_anchor(cd, u=0.0, v=0.0, pad_world=45.0):
    h_px, w_px = cd["img"].shape[:2]
    bw = w_px / R - 2 * pad_world
    bh = h_px / R - 2 * pad_world
    return card_local_to_world(cd, u * bw, v * bh)

def make_paper_tracked(lines, wworld, hworld):
    pw, ph = int(wworld*R), int(hworld*R); pad = int(45*R)
    c = Image.new("RGBA", (pw+2*pad, ph+2*pad), (0, 0, 0, 0))
    sh = Image.new("L", c.size, 0)
    ImageDraw.Draw(sh).rectangle([pad, pad+int(14*R), pad+pw, pad+ph+int(14*R)], fill=150)
    c.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(13*R)))
    p = Image.new("RGBA", (pw, ph), (230, 224, 206, 255)); d = ImageDraw.Draw(p)
    for i in range(0, ph, int(28*R)): d.line([(0, i), (pw, i)], fill=(204, 198, 180), width=2)
    y = int(42*R); line_boxes = []
    for txt, sz in lines:
        f = font(MONO, sz*R)
        x0 = int(38*R)
        d.text((x0, y), txt, font=f, fill=(32, 30, 28))
        bb = f.getbbox(txt) if txt else (0, 0, 0, int(sz*R))
        line_boxes.append((x0 + bb[0], y + bb[1], x0 + bb[2], y + bb[3]))
        y += int(sz*R*1.72)
    c.alpha_composite(p, (pad, pad))
    meta = dict(pw=pw, ph=ph, lines=line_boxes)
    return cv2.cvtColor(np.array(c), cv2.COLOR_RGBA2BGRA), meta

def text_underline_world(cd, meta, line_idx, y_pad=6.0):
    x0, y0, x1, y1 = meta["lines"][line_idx]
    pw, ph = meta["pw"], meta["ph"]
    lx0, lx1 = (x0 - pw/2) / R, (x1 - pw/2) / R
    ly = (y1 - ph/2) / R + y_pad
    return card_local_to_world(cd, lx0, ly), card_local_to_world(cd, lx1, ly)

def text_circle_world(cd, meta, line_idx, pad_x=18.0, pad_y=12.0):
    x0, y0, x1, y1 = meta["lines"][line_idx]
    pw, ph = meta["pw"], meta["ph"]
    cx, cy = card_local_to_world(cd, ((x0+x1)/2 - pw/2) / R, ((y0+y1)/2 - ph/2) / R)
    return (cx, cy), (x1 - x0) / (2*R) + pad_x, (y1 - y0) / (2*R) + pad_y

# ---------- exact map coordinates (verified from map_grid.jpg) ----------
KOKUBUNJI = MAP(488, 265)
FUCHU = MAP(474, 625)
ROUTE = [MAP(488, 265), MAP(481, 440), MAP(474, 625)]

CARDS = []
TAGS = []
LINES = []
ELLS = []
UNDERLINES = []
STAMPS = {}

def add(img, cx, cy, rot, t0):
    cd = dict(img=img, c=(cx, cy), rot=rot, t0=t0)
    CARDS.append(cd)
    return cd

# ---------- camera keyframes (9:16 vertical framing, 34.0s) ----------
K = [
    # Beat 1: Year Card 1968 (0.0 - 2.4) gliding onto motorcycle
    (0.0,  980, 1020, 0.96, -1.2),
    (2.4,  980, 1060, 1.08, -1.2),
    # Beat 2: Motorcycle -> Fuchu Prison map stop (2.4 - 7.7)
    (4.6, 1520, 1580, 0.78,  0.0),
    (7.5, 2040, 2320, 0.78,  0.0),
    # Beat 3: Black Sedan Trunk & 300M Yen Manifest (7.7 - 12.7)
    (8.4, 3160, 1620, 1.08,  1.0),
    (9.6, 3160, 2120, 1.08, -0.8),
    (12.6,3160, 2240, 1.18, -0.8),
    # Beat 4: Vintage 2D Insert replaces frames 381..648 (12.70 - 21.60)
    (13.2, 980, 3260, 1.08,  0.0),
    (21.5, 980, 3260, 1.08,  0.0),
    # Beat 5: Spent Road Flare Evidence (21.6 - 26.3)
    (22.0, 980, 3260, 1.10, -1.0),
    (26.2, 980, 3280, 1.22, -1.0),
    # Beat 6: 7-Year Manhunt File -> Network Reveal + UNSOLVED + Glitch Title (26.3 - 34.0)
    (27.0,2080, 3860, 1.14,  0.8),
    (29.8,2080, 3880, 1.22,  0.8),
    (30.8,2100, 2600, 0.32,  0.0),
    (DUR, 2100, 2600, 0.30,  0.0),
]

def cam(t):
    for i in range(len(K)-1):
        a, b = K[i], K[i+1]
        if a[0] <= t <= b[0]:
            u = ease((t-a[0])/(b[0]-a[0]))
            z = math.exp(math.log(a[3]) + (math.log(b[3])-math.log(a[3]))*u)
            return (a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, z, a[4]+(b[4]-a[4])*u)
    return K[-1][1:]

def to_screen(p, C):
    cx, cy, z, r = C; a = math.radians(-r)
    x, y = (p[0]-cx)*z, (p[1]-cy)*z
    return (x*math.cos(a) - y*math.sin(a) + W/2, x*math.sin(a) + y*math.cos(a) + H/2)

def world_M(C):
    cx, cy, z, r = C; a = math.radians(-r); c, s = math.cos(a)*z, math.sin(a)*z
    return np.array([[c, -s, W/2 - c*cx + s*cy], [s, c, H/2 - s*cx - c*cy]], np.float32)

def blend(frame, bgra, M):
    w = cv2.warpAffine(bgra, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = w[..., 3:4].astype(np.float32) / 255
    frame[:] = frame * (1 - a) + w[..., :3] * a

def card_M(cd, C, extra_scale=1, dy=0):
    h, w = cd["img"].shape[:2]
    rr = math.radians(cd["rot"]); k = extra_scale / R
    c, s = math.cos(rr)*k, math.sin(rr)*k
    L = np.array([[c, -s, cd["c"][0] - (c*w/2 - s*h/2)],
                  [s,  c, cd["c"][1] + dy - (s*w/2 + c*h/2)],
                  [0,  0, 1]])
    Wm = np.vstack([world_M(C), [0, 0, 1]])
    return (Wm @ L)[:2].astype(np.float32)

def wobble_ellipse(c, rx, ry, frac, C, seed=0):
    n = int(90*frac)+2; pts = []
    for i in range(n):
        th = -2.3 + 2*math.pi*1.08*(i/89)
        jit = 1 + .035*math.sin(i*.7+seed)
        pts.append(to_screen((c[0]+rx*jit*math.cos(th), c[1]+ry*jit*math.sin(th)), C))
    return np.array(pts, np.int32)

def build():
    CARDS.clear(); TAGS.clear(); LINES.clear(); ELLS.clear(); UNDERLINES.clear(); STAMPS.clear()

    # 1. White Police Motorcycle
    c_moto = add(make_card(IMG["moto"], 720), 980, 1060, -3, 1.8)

    # 2. Black Sedan Trunk + 300M Yen Manifest
    c_car = add(make_card(IMG["car"], 700), 3160, 1540, 3, 7.5)
    p_man, m_man = make_paper_tracked([
        ("NIPPON TRUST BANK CAR", 24),
        ("", 10),
        ("CARGO: 294,307,500 YEN", 24),
        ("TOSHIBA FUCHU BONUSES", 22),
        ("3 METAL CASH BOXES", 22),
    ], 640, 400)
    c_man = add(p_man, 3160, 2280, -2, 8.2)

    # 3. Spent Road Flare Evidence
    c_flare = add(make_card(IMG["flare"], 720), 980, 3260, -3, 21.5)

    # 4. 7-Year Manhunt File
    p_mh, m_mh = make_paper_tracked([
        ("TOKYO POLICE MANHUNT", 25),
        ("", 10),
        ("DURATION: 7 YEARS", 24),
        ("OFFICERS: 170,000+", 23),
        ("CASH RECOVERED: ZERO", 24),
    ], 640, 400)
    c_mh = add(p_mh, 2080, 3860, 2, 26.2)

    # --- Precision Underlines ---
    UNDERLINES.append((*text_underline_world(c_man, m_man, 3, y_pad=8), 10.6, 0.5))
    UNDERLINES.append((*text_underline_world(c_mh, m_mh, 4, y_pad=8), 28.8, 0.5))

    # --- Precision Circles ---
    ELLS.append((FUCHU, 165, 96, 5.4, 0.5))
    c_yen, rx_y, ry_y = text_circle_world(c_man, m_man, 2, pad_x=20, pad_y=14)
    ELLS.append((c_yen, rx_y, ry_y, 9.2, 0.5))

    # --- Precision Strings ---
    LINES.append((card_anchor(c_moto, 0.47, 0.15), FUCHU, 5.0, 0.6, "string"))
    LINES.append((card_anchor(c_car, 0.0, 0.47), card_anchor(c_man, 0.0, -0.47), 8.6, 0.5, "string"))
    LINES.append((card_anchor(c_flare, 0.47, -0.15), FUCHU, 23.6, 0.6, "string"))
    LINES.append((card_anchor(c_flare, 0.45, 0.35), card_anchor(c_mh, -0.47, -0.15), 26.8, 0.6, "string"))

    # --- Anti-Collision Mono Tags ---
    TAGS.extend([
        (card_anchor(c_moto, 0.0, -0.46), "FAKE MOTORCYCLE COP", 3.0, (-210, -105)),
        (FUCHU, "FUCHU PRISON · TOKYO", 5.8, (-160, 120)),
        (card_anchor(c_car, 0.0, -0.46), "300 MILLION YEN", 8.0, (-180, -105)),
        (card_anchor(c_flare, 0.0, -0.46), "CHEAP ROAD FLARE", 22.8, (-190, -105)),
    ])

    STAMPS["unsolved"] = make_stamp("UNSOLVED")

def draw_overlays(img, t, C):
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
    z = C[2]
    for c, rx, ry, t0, du in ELLS:
        if t < t0: continue
        pts = wobble_ellipse(c, rx, ry, clamp((t-t0)/du), C, seed=t0)
        d.line([tuple(p) for p in pts], fill=ACCENT+(242,), width=max(3, int(6*z)), joint="curve")
    for A_, B_, t0, du in UNDERLINES:
        if t < t0: continue
        u = ease((t-t0)/du)
        a = to_screen(A_, C); b0 = to_screen(B_, C)
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u)
        d.line([a, b], fill=ACCENT+(245,), width=max(4, int(7*z)))
    for A_, B_, t0, du, kind in LINES:
        if t < t0: continue
        u = ease((t-t0)/du); a = to_screen(A_, C); b0 = to_screen(B_, C)
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u + math.sin(u*math.pi)*22*z)
        d.line([a, b], fill=ACCENT+(230,), width=max(2, int(4.5*z)))
        for p in (a, b): d.ellipse([p[0]-7, p[1]-7, p[0]+7, p[1]+7], fill=ACCENT+(255,))
    # Dashed Bank Car Route (Kokubunji -> Fuchu Prison)
    if t > 4.6:
        u = clamp((t-4.6)/1.6); pts = [to_screen(p, C) for p in ROUTE]
        segs = len(pts)-1; L = u*segs
        for i in range(segs):
            if L <= i: break
            f = min(1, L-i); a, b = pts[i], pts[i+1]
            b = (a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f)
            n = int(math.dist(a, b)//16)
            for k in range(0, n, 2):
                p, q = k/max(n, 1), min(1, (k+1)/max(n, 1))
                d.line([(a[0]+(b[0]-a[0])*p, a[1]+(b[1]-a[1])*p),
                        (a[0]+(b[0]-a[0])*q, a[1]+(b[1]-a[1])*q)], fill=ACCENT+(245,), width=max(3, int(6*z)))
    fm = font(MONO, 27)
    for anchor, txt, t0, off in TAGS:
        if t < t0: continue
        life = 1 - ss((t-t0-5.0)/.5)
        if t > 29.8: life = max(life, ss((t-29.8)/.5))
        if life <= 0: continue
        LA = int(238*life)
        n = min(len(txt), int((t-t0)*24)); s = txt[:n]
        if n < len(txt) or (int(t*2.5) % 2 == 0 and t-t0 < 2.6): s += "_"
        p = to_screen(anchor, C)
        if not (20 < p[0] < W-20 and 90 < p[1] < H-90): continue
        tw = fm.getbbox(txt + "_")[2]
        qx = clamp(p[0] + off[0], 36, W - tw - 48)
        qy = clamp(p[1] + off[1], 80, H - 120)
        d.line([p, (qx + tw/2, qy + 20)], fill=ACCENT+(LA,), width=2)
        d.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill=ACCENT+(LA,))
        d.rectangle([qx-10, qy-4, qx+tw+12, qy+40], fill=(16, 16, 20, LA))
        d.text((qx, qy+2), s, font=fm, fill=(238, 236, 228, LA))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def text_center(d, y, s, f, fill):
    bb = f.getbbox(s); w = bb[2] - bb[0]
    d.text(((W - w)/2 - bb[0], y), s, font=f, fill=fill)

def screen_overlays(img, t):
    out = img.astype(np.float32)
    # YEAR CARD: 0.0 - 2.3 ("On December 10th, 1968...")
    if 0.0 <= t < 2.35:
        a = ss((t-0.05)/.22) * (1-ss((t-1.95)/.38))
        out *= 1 - .62*a
        fl = math.exp(-(t-0.05)*5.0) * a
        yy, xx = np.ogrid[:H, :W]
        g = np.exp(-(((xx-W/2)/460)**2 + ((yy-H/2)/520)**2))
        # Signal-orange glow (BGR)
        out += (g*fl*130)[..., None] * np.array([31, 90, 255]) / 255.0
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB))
        d = ImageDraw.Draw(pil, "RGBA")
        roll = int(clamp((t-0.12)/.55)*14)
        yr = "196" + str(min(8, roll % 10 if roll < 10 else 8)) if roll < 14 else "1968"
        al = int(255*a)
        text_center(d, 740, "10 DEC · FUCHU, TOKYO", font(MONO, 38), ACCENT+(al,))
        text_center(d, 820, yr, font(SERIF, 210), (242, 238, 228, al))
        d.line([(160, 1080), (420, 1080)], fill=(210, 206, 196, al), width=3)
        d.line([(660, 1080), (920, 1080)], fill=(210, 206, 196, al), width=3)
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

    # GLITCH END TITLE: 31.5 - 34.0
    if t > 31.5:
        a = ss((t-31.6)/.35); fade = 1 - ss((t-33.3)/.65)
        out *= (1 - .88*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB))
        d = ImageDraw.Draw(pil, "RGBA")
        text_center(d, 780, "300 MILLION YEN", font(SERIF, 108), ACCENT+(int(255*a),))
        text_center(d, 940, "TOKYO · 1968", font(MONO, 40), (228, 226, 218, int(255*a)))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if 31.6 < t < 32.1:
            for k in range(7):
                y = int(rng.integers(740, 1020)); hh = int(rng.integers(10, 34)); sh = int(rng.integers(-55, 55))
                o[y:y+hh] = np.roll(o[y:y+hh], sh, axis=1)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def render(frames, out):
    bg = build_bg(); build()
    yy, xx = np.ogrid[:H, :W]
    vig = 1 - .45*np.clip(((xx-W/2)/(W*.64))**2 + ((yy-H/2)/(H*.60))**2, 0, 1)
    vig = vig[..., None].astype(np.float32)
    grains = [rng.normal(0, 6.5, (H, W, 1)).astype(np.float32) for _ in range(6)]
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out
    ], stdin=subprocess.PIPE)
    for fi in frames:
        t = fi / FPS; C = list(cam(t))
        for st in (30.5,):
            if st < t < st+.32:
                k = (1-(t-st)/.32)*16
                C[0] += k*math.sin(t*92)/C[2]; C[1] += k*math.cos(t*79)/C[2]
        frame = cv2.warpAffine(bg, world_M(C), (W, H), flags=cv2.INTER_LINEAR, borderValue=(34, 26, 20)).astype(np.float32)
        for cd in CARDS:
            if t < cd["t0"]: continue
            u = (t - cd["t0"]) / .45
            sc = 1.10 - .10*backout(u); dy = -55*(1-ease(u))
            p = to_screen(cd["c"], C); r = max(cd["img"].shape[:2]) / R * C[2]
            if p[0]+r < 0 or p[0]-r > W or p[1]+r < 0 or p[1]-r > H: continue
            im = cd["img"]
            if u < 1:
                im = im.copy(); im[..., 3] = (im[..., 3] * ss(u*1.6)).astype(np.uint8)
            blend(frame, im, card_M(dict(cd, img=im), C, sc, dy))
        if t > 30.5:
            u = (t-30.5)/.18; sc = 2.6 - .9*backout(u, 2.2)
            sd = dict(img=STAMPS["unsolved"], c=(2100, 2620), rot=-8)
            blend(frame, sd["img"], card_M(sd, C, sc))
        frame = np.clip(frame, 0, 255).astype(np.uint8)
        frame = draw_overlays(frame, t, C)
        frame = screen_overlays(frame, t)
        f = frame.astype(np.float32)
        if 30.5 < t < 30.68:
            sh = int((1-(t-30.5)/.18)*10)
            f[..., 2] = np.roll(f[..., 2], sh, axis=1)
            f[..., 0] = np.roll(f[..., 0], -sh, axis=1)
        f = f * vig + grains[fi % len(grains)]
        ff.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")]
        render([int(t*FPS) for t in ts], "stills.mp4")
    elif mode == "full":
        s, e, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        render(range(s, e), out)
