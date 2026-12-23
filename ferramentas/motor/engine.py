import math, re, json
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 30
GF = '/usr/share/fonts/truetype/google-fonts/'
FONTS = {'bold': GF + 'Poppins-Bold.ttf', 'med': GF + 'Poppins-Medium.ttf', 'reg': GF + 'Poppins-Regular.ttf', 'anton': GF + 'ofl/anton/Anton-Regular.ttf', 'it': GF + 'Poppins-Italic.ttf'}
# paleta "calor e tempestade"
BG = (22, 12, 40); BG2 = (92, 20, 48)
PURPLE = (92, 80, 200); LILAC = (190, 184, 240); ORANGE = (255, 122, 48); CYAN = (64, 196, 224); YELLOW = (255, 206, 64)
RED = (238, 66, 72); GREEN = (84, 200, 120); WHITE = (248, 248, 250); GREY = (160, 172, 188); DARK = (38, 22, 58); MID = (104, 74, 124)
BLUE = (48, 128, 220); INK = (10, 20, 30); SILVER = (204, 214, 224); GOLD = (232, 178, 62); BROWN = (122, 82, 52); LEAF = (52, 150, 84); SKINS = [(122, 78, 52), (196, 140, 100), (92, 58, 40), (224, 176, 136), (158, 104, 70)]
AA = cv2.LINE_AA; SH = 4; SF = 16
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ramp(t, a, d=0.5): return clamp((t - a) / d) if d > 0 else float(t >= a)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x): x = clamp(x); c1 = 1.70158; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def lp2(a, b, x): return (lerp(a[0], b[0], x), lerp(a[1], b[1], x))
def win(t, a, b, f=0.35):
    if t < a or t > b + f: return 0.0
    return min(eo((t - a) / f), 1 - clamp((t - b) / f))
def mix(c1, c2, x): return tuple(int(lerp(c1[i], c2[i], clamp(x))) for i in range(3))
@lru_cache(None)
def font(name, size): return ImageFont.truetype(FONTS[name], size)
@lru_cache(4096)
def txt(s, f='bold', size=48, color=WHITE, stroke=0, scolor=(0, 0, 0)):
    fo = font(f, size); asc, desc = fo.getmetrics()
    im = Image.new('RGBA', (int(fo.getlength(s)) + 2 * stroke + 8, asc + desc + 2 * stroke + 4), color + (0,))
    ImageDraw.Draw(im).text((stroke + 4, stroke + 2), s, font=fo, fill=color + (255,), stroke_width=stroke, stroke_fill=scolor + (255,)); return np.array(im)
@lru_cache(512)
def rich(s, size=42, maxw=1500, f='med', color=WHITE, accent=YELLOW, align='c', lh=1.32):
    fo = font(f, size); fb = font('bold', size); toks = []; prev = True
    for part in re.split(r'(\*[^*]+\*)', s):
        if not part: continue
        acc = part.startswith('*')
        if acc: part = part[1:-1]
        glue = not part.startswith(' ') and not prev and bool(toks); prev = part.endswith(' ')
        for j, wd in enumerate(part.split(' ')):
            if wd: toks.append((wd, acc, glue and j == 0))
    sp = fo.getlength(' '); lines, cur, cw = [], [], 0
    for wd, acc, gl in toks:
        wl = (fb if acc else fo).getlength(wd)
        if gl and cur: cur.append((wd, acc, wl, True)); cw += wl; continue
        if cur and cw + sp + wl > maxw: lines.append((cur, cw)); cur, cw = [], 0
        cw += (sp if cur else 0) + wl; cur.append((wd, acc, wl, False))
    if cur: lines.append((cur, cw))
    asc, desc = fo.getmetrics(); lhp = int(size * lh); Wd = int(max(l[1] for l in lines)) + 12
    im = Image.new('RGBA', (Wd, lhp * (len(lines) - 1) + asc + desc + 6), (255, 255, 255, 0)); d = ImageDraw.Draw(im)
    for i, (ws, lw) in enumerate(lines):
        x = (Wd - lw) / 2 if align == 'c' else 4; y = i * lhp + 2
        for wd, acc, wl, gl in ws:
            if gl: x -= sp
            d.text((x, y), wd, font=fb if acc else fo, fill=(accent if acc else color) + (255,)); x += wl + sp
    return np.array(im)
def blit(fr, spr, x, y, alpha=1.0, anchor='c', scale=1.0):
    if alpha <= 0.003 or scale <= 0.02: return
    if abs(scale - 1) > .004: spr = cv2.resize(spr, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR if scale > .5 else cv2.INTER_AREA)
    h, w = spr.shape[:2]; FH, FW = fr.shape[:2]; x = int(round(x)); y = int(round(y))
    if anchor[0] == 'c': x -= w // 2
    elif anchor[0] == 'r': x -= w
    if len(anchor) == 1 or anchor[1] == 'c': y -= h // 2
    elif anchor[1] == 'b': y -= h
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, FW), min(y + h, FH)
    if x1 <= x0 or y1 <= y0: return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:4].astype(np.float32) * (alpha / 255.0)
    reg = fr[y0:y1, x0:x1]; reg[:] = (s[..., :3] * a + reg * (1 - a) + .5).astype(np.uint8)
def T(fr, s, x, y, size=48, color=WHITE, f='bold', alpha=1.0, anchor='c', scale=1.0, stroke=0, maxw=None):
    if alpha <= 0.003: return
    if maxw:
        w = font(f, size).getlength(s)
        if w > maxw: size = int(size * maxw / w)
    blit(fr, txt(s, f, size, color, stroke), x, y, alpha, anchor, scale)
def pop(fr, s, x, y, size, color, u, at, f='anton', maxw=None, anchor='c', big=True):
    a = eo(ramp(u, at, .3))
    if a > 0: T(fr, s, x, y, size, color, f, a, anchor, lerp(.75, 1, back(ramp(u, at, .45))) if big else 1.0, 0, maxw)
def layer(fr, alpha, fn):
    if alpha <= 0.003: return
    if alpha >= 0.997: fn(fr); return
    tmp = fr.copy(); fn(tmp); cv2.addWeighted(tmp, alpha, fr, 1 - alpha, 0, dst=fr)
def I(p): return (int(round(p[0])), int(round(p[1])))
def Q(p): return (int(round(p[0] * SF)), int(round(p[1] * SF)))
def poly(fr, pts, color, th=-1):
    p = np.array([Q(q) for q in pts], np.int32)
    if th < 0: cv2.fillPoly(fr, [p], color, AA, SH)
    else: cv2.polylines(fr, [p], True, color, max(1, int(th)), AA, SH)
def rrect(fr, x0, y0, x1, y1, r, color, th=-1):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1); r = int(max(0, min(r, (x1 - x0) // 2, (y1 - y0) // 2)))
    if x1 <= x0 or y1 <= y0: return
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(0, 91, 9 if r > 8 else 30): a = math.radians(a0 + k); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly(fr, pts, color, th)
def pline(fr, pts, color, th=3):
    if len(pts) > 1: cv2.polylines(fr, [np.array([Q(q) for q in pts], np.int32)], False, color, max(1, int(th)), AA, SH)
def line(fr, a, b, color, th=3): cv2.line(fr, Q(a), Q(b), color, max(1, int(th)), AA, SH)
def circ(fr, c, r, color, th=-1):
    if r > .5: cv2.circle(fr, Q(c), int(r * SF), color, th if th < 0 else max(1, int(th)), AA, SH)
def ell(fr, c, rx, ry, color, rot=0): cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot)); poly(fr, [(c[0] + rx * math.cos(a) * cr - ry * math.sin(a) * sr, c[1] + rx * math.cos(a) * sr + ry * math.sin(a) * cr) for a in np.linspace(0, 2 * math.pi, 36)], color)
def arc(fr, c, rx, ry, a0, a1, color, th=4):
    n = max(3, int(abs(a1 - a0) / 4) + 2); pline(fr, [(c[0] + rx * math.cos(math.radians(lerp(a0, a1, k / (n - 1)))), c[1] + ry * math.sin(math.radians(lerp(a0, a1, k / (n - 1))))) for k in range(n)], color, th)
def dash(fr, a, b, color, th=3, L=18, off=0):
    d = math.hypot(b[0] - a[0], b[1] - a[1]); s = -(off % (2 * L))
    while s < d and d >= 1:
        p, q = max(0, s), min(d, s + L)
        if q > p: line(fr, lp2(a, b, p / d), lp2(a, b, q / d), color, th)
        s += 2 * L
def arrow(fr, a, b, color, th=8, head=26):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    if L < 3: return
    head = min(head, L); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; hb = (b[0] - ux * head, b[1] - uy * head); line(fr, a, hb, color, th)
    poly(fr, [b, (hb[0] - uy * head * .6, hb[1] + ux * head * .6), (hb[0] + uy * head * .6, hb[1] - ux * head * .6)], color)
def chip(fr, s, x, y, color=PURPLE, tcolor=WHITE, size=40, alpha=1.0, scale=1.0, pad=28, anchor='c', f='bold'):
    if alpha <= 0.003: return
    spr = txt(s, f, int(size * scale), tcolor); h, w = spr.shape[:2]; bw, bh = w + 2 * pad * scale, h + .5 * pad * scale; cx = x if anchor == 'c' else x + bw / 2
    layer(fr, alpha, lambda im: rrect(im, cx - bw / 2, y - bh / 2, cx + bw / 2, y + bh / 2, bh / 2, color)); blit(fr, spr, cx, y + 1, alpha)
def pchip(fr, s, x, y, color, u, at, size=42, tcolor=INK): a = eo(ramp(u, at, .3)); chip(fr, s, x, y + 16 * (1 - a), color, tcolor, size, a)
def panel(fr, x0, y0, x1, y1, color=DARK, alpha=1.0, r=24, border=None, bw=3):
    def fn(im):
        rrect(im, x0, y0, x1, y1, r, color)
        if border: rrect(im, x0, y0, x1, y1, r, border, bw)
    layer(fr, alpha, fn)
@lru_cache(4)
def starbg(w=W, h=H):
    """fundo de igreja à noite: degradê vinho com losangos de vitral e uma rosácea apagada"""
    y = np.linspace(0, 1, h)[:, None, None]; x = np.linspace(0, 1, w)[None, :, None]; c1, c2 = np.array(BG, np.float32), np.array(BG2, np.float32)
    g = c1 + (c2 - c1) * (.7 * y + .2 * np.abs(x - .5) * 2); d = np.sqrt((x - .5) ** 2 + ((y - .42) * h / w) ** 2); g = g + np.clip(.45 - d, 0, None) * 60 * np.array([1.1, .6, .9], np.float32)
    img = np.ascontiguousarray(np.clip(g + np.random.RandomState(1).uniform(-.5, .5, (h, w, 1)), 0, 255).astype(np.uint8)); lay = img.copy(); c = (236, 170, 130); L = 96
    for k in range(-int(h / L) - 2, int(w / L) + 2): line(lay, (k * L, 0), (k * L + h * .62, h), c, 2); line(lay, (k * L + h * .62, 0), (k * L, h), c, 2)
    cx, cy = w / 2, h * .42; R = min(w, h) * .43; [circ(lay, (cx, cy), R * q, c, 4) for q in (1, .72, .3)]
    for k in range(12): a = k * math.pi / 6; circ(lay, (cx + R * .86 * math.cos(a), cy + R * .86 * math.sin(a)), R * .13, c, 3); line(lay, (cx + R * .3 * math.cos(a), cy + R * .3 * math.sin(a)), (cx + R * .72 * math.cos(a), cy + R * .72 * math.sin(a)), c, 4); circ(lay, (cx + R * .56 * math.cos(a + .26), cy + R * .56 * math.sin(a + .26)), R * .11, c, 3)
    return cv2.addWeighted(lay, .10, img, .90, 0)
def background(): return starbg()
# ---------------- globo 3D ----------------
@lru_cache(3)
def earthtex(dry=0):
    tw, th = 2048, 1024; t = np.zeros((th, tw, 3), np.uint8); t[:] = (24, 84, 150); lat = np.abs(np.linspace(90, -90, th))[:, None, None]; m = np.zeros((th, tw), np.uint8)
    for r in json.load(open('land.json')): cv2.fillPoly(m, [np.round(np.array([[(lo + 180) / 360 * tw, (90 - la) / 180 * th] for lo, la in r]) * SF).astype(np.int32)], 255, AA, SH)
    land = np.zeros((th, tw, 3), np.float32); land[:] = (62, 150, 96); q = np.exp(-((lat - 23) / 9) ** 2); land = land * (1 - q * .55) + np.array((196, 168, 104), np.float32) * q * .55
    ice = np.clip((lat - 66) / 8, 0, 1); land = land * (1 - ice) + 235 * ice; a = m[..., None] / 255.; t = (t * (1 - a) + land * a).astype(np.uint8)
    if dry: t = np.clip(t * np.array((1.35, .72, .5)) + np.array((70, 12, 0)), 0, 255).astype(np.uint8)
    return np.concatenate([t, t, t[:, :16]], 1)
@lru_cache(16)
def _gm(R, tilt):
    n = 2 * R + 5; g = (np.arange(n) - (R + 2)) / R; X, Y = np.meshgrid(g, -g); r2 = X * X + Y * Y; Z = np.sqrt(np.clip(1 - r2, 0, 1)); a = math.radians(tilt); y = Y * math.cos(a) + Z * math.sin(a); z = -Y * math.sin(a) + Z * math.cos(a)
    lat = np.arcsin(np.clip(y, -1, 1)); lon = np.arctan2(X, z); mx = ((np.degrees(lon) + 180) / 360 * 2048).astype(np.float32); my = ((90 - np.degrees(lat)) / 180 * 1024).astype(np.float32)
    sh = np.clip(.30 + .85 * np.clip(-.45 * X + .5 * Y + .74 * Z, 0, 1), 0, 1.12); al = np.clip((1 - np.sqrt(r2)) * R + .5, 0, 1); rim = np.clip(np.sqrt(r2), 0, 1) ** 6 * .45
    c = R * 1.3; yy, xx = np.mgrid[0:int(R * 2.6), 0:int(R * 2.6)]; d = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / R; glow = (np.clip(1.3 - d, 0, .3) / .3) ** 2 * 120
    return mx, my, sh.astype(np.float32)[..., None], al.astype(np.float32)[..., None], rim.astype(np.float32)[..., None], glow.astype(np.uint8)
def globe(im, cx, cy, R, lon0=-50, tilt=-8, hot=0.0):
    R = int(R); mx, my, sh, al, rim, glow = _gm(R, tilt); gc = mix((80, 160, 255), (255, 90, 40), hot); g = np.zeros(glow.shape + (4,), np.uint8); g[..., :3] = gc; g[..., 3] = glow; blit(im, g, cx, cy); off = np.float32((lon0 % 360) / 360 * 2048)
    tx = cv2.remap(earthtex(0), mx + off, my, cv2.INTER_LINEAR)
    if hot > .01: tx = cv2.addWeighted(cv2.remap(earthtex(1), mx + off, my, cv2.INTER_LINEAR), hot, tx, 1 - hot, 0)
    x, y = int(round(cx)) - R - 2, int(round(cy)) - R - 2; n = tx.shape[0]; FH, FW = im.shape[:2]; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + n, FW), min(y + n, FH)
    if x1 <= x0 or y1 <= y0: return
    s = (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x)); c = np.clip(tx[s] * sh[s] + rim[s] * np.array(gc, np.float32), 0, 255); reg = im[y0:y1, x0:x1]; reg[:] = (c * al[s] + reg * (1 - al[s])).astype(np.uint8)
# ---------------- mapa do Brasil ----------------
BR = np.array(json.load(open('brasil.json')), np.float32)
def bpt(lat, lon, cx, cy, k): return (cx + (lon + 53) * k, cy - (lat + 14.5) * k * 1.03)
def brasil(im, cx, cy, k, fill=(40, 110, 86), edge=(120, 200, 150)):
    p = [bpt(a[1], a[0], cx, cy, k) for a in BR[::2]]; poly(im, p, fill); poly(im, p, edge, 3)
def pinm(im, x, y, s=1.0, color=RED):
    if s > .02: poly(im, [(x - 27 * s, y - 52 * s), (x + 27 * s, y - 52 * s), (x, y)], color); circ(im, (x, y - 66 * s), 34 * s, color); circ(im, (x, y - 66 * s), 13 * s, WHITE)
# ---------------- objetos (originais) ----------------
def xf(pts, x, y, s, deg):
    c, n = math.cos(math.radians(deg)) * s, math.sin(math.radians(deg)) * s; return [(x + a * c - b * n, y + a * n + b * c) for a, b in pts]
def rain(im, t, x0=0, y0=0, x1=W, y1=H, n=150, color=(130, 180, 214), v=1500, th=3, L=44, seed=0):
    r = np.random.RandomState(seed)
    for a, b, c in r.rand(n, 3):
        y = y0 + ((b * (y1 - y0) + t * v * (.7 + .5 * c)) % (y1 - y0)); x = x0 + (a * (x1 - x0) - (y - y0) * .16) % (x1 - x0); line(im, (x, y), (x - L * .16, min(y1, y + L)), color, th)
def cloud(im, x, y, s=1.0, color=(150, 166, 184)):
    for dx, dy, r in ((-90, 10, 48), (-38, -22, 64), (32, -30, 72), (92, 8, 50)): circ(im, (x + dx * s, y + dy * s), r * s, color)
    rrect(im, x - 130 * s, y + 4 * s, x + 135 * s, y + 58 * s, 28 * s, color)
def bolt(im, x, y, s=1.0, c=YELLOW): poly(im, xf([(10, -70), (-34, 12), (-4, 12), (-18, 74), (36, -14), (6, -14), (26, -70)], x, y, s, 0), c)
def sun(im, x, y, r, t, c=YELLOW, face=False):
    for k in range(12): a = k * math.pi / 6 + t * .25; q = 1.32 + .08 * math.sin(t * 3 + k); line(im, (x + r * 1.18 * math.cos(a), y + r * 1.18 * math.sin(a)), (x + r * (q + .22) * math.cos(a), y + r * (q + .22) * math.sin(a)), c, r * .11)
    circ(im, (x, y), r, c); circ(im, (x, y), r * .82, mix(c, WHITE, .22))
def water(im, y, t, color=(44, 104, 150), a=.82, x0=0, x1=None, y1=None, amp=9):
    x1 = im.shape[1] if x1 is None else x1; y1 = im.shape[0] if y1 is None else y1
    def f(v): poly(v, [(x0, y1)] + [(x, y + amp * math.sin(x * .016 + t * 2.2) + amp * .5 * math.sin(x * .037 - t * 3)) for x in np.linspace(x0, x1, 60)] + [(x1, y1)], color)
    layer(im, a, f); pline(im, [(x, y + amp * math.sin(x * .016 + t * 2.2) + amp * .5 * math.sin(x * .037 - t * 3)) for x in np.linspace(x0, x1, 60)], mix(color, WHITE, .5), 5)
def house(im, x, y, s=1.0, color=ORANGE, roof=(120, 52, 44), lit=True):
    rrect(im, x - 60 * s, y - 80 * s, x + 60 * s, y, 3, color); poly(im, [(x - 74 * s, y - 78 * s), (x + 74 * s, y - 78 * s), (x, y - 130 * s)], roof); rrect(im, x - 44 * s, y - 58 * s, x - 10 * s, y - 28 * s, 3, (255, 226, 140) if lit else (60, 80, 100)); rrect(im, x + 12 * s, y - 54 * s, x + 42 * s, y, 3, mix(roof, INK, .4))
def brick(im, x, y, s=1.0, color=(186, 96, 66), lit=True):
    rrect(im, x - 52 * s, y - 74 * s, x + 52 * s, y, 2, color); rrect(im, x - 58 * s, y - 82 * s, x + 58 * s, y - 72 * s, 2, mix(color, WHITE, .35))
    for k in range(3): line(im, (x - 50 * s, y - (18 + 18 * k) * s), (x + 50 * s, y - (18 + 18 * k) * s), mix(color, INK, .22), 2 * s)
    rrect(im, x - 36 * s, y - 56 * s, x - 8 * s, y - 28 * s, 2, (255, 226, 140) if lit else (50, 66, 84)); rrect(im, x + 10 * s, y - 50 * s, x + 36 * s, y, 2, (62, 46, 50))
HILL = [(j, r) for r in range(5) for j in range(7 - r)]; HC = [(186, 96, 66), (206, 124, 74), (90, 140, 168), (214, 170, 84), (168, 86, 80), (110, 160, 120)]
def comunidade(im, x, y, s=1.0, n=99, lit=True, dx=0):
    poly(im, [(x - 430 * s, y), (x - 300 * s, y - 190 * s), (x - 90 * s, y - 400 * s), (x + 60 * s, y - 410 * s), (x + 300 * s, y - 210 * s), (x + 430 * s, y)], (70, 58, 52))
    for i, (j, r) in reversed(list(enumerate(HILL))):
        if i < n: brick(im, x + (j - (6 - r) / 2) * 112 * s + (12 if r % 2 else -8) * s, y - r * 82 * s, s, HC[(i * 5 + r) % 6], lit and (i * 7) % 4 > 0)
def tree(im, x, y, s=1.0, c=LEAF, sw=0):
    line(im, (x, y), (x + sw * .4, y - 70 * s), BROWN, max(3, 14 * s))
    for dx, dy, r in ((-28, -86, 36), (28, -88, 36), (0, -122, 42)): circ(im, (x + dx * s + sw, y + dy * s), r * s, mix(c, INK, .12) if dx < 0 else c)
def stump(im, x, y, s=1.0): rrect(im, x - 16 * s, y - 28 * s, x + 16 * s, y, 3, BROWN); ell(im, (x, y - 28 * s), 16 * s, 6 * s, (206, 164, 114))
def fire(im, x, y, s=1.0, t=0.0):
    for k, (c, q) in enumerate(((RED, 1), (ORANGE, .74), (YELLOW, .42))): f = 1 + .13 * math.sin(t * 13 + k * 2); poly(im, [(x - 44 * s * q, y), (x - 50 * s * q, y - 46 * s * q), (x - 22 * s * q, y - 70 * s * q * f), (x - 14 * s * q, y - 58 * s * q), (x + 6 * s * q + 7 * math.sin(t * 9), y - 140 * s * q * f), (x + 26 * s * q, y - 62 * s * q), (x + 38 * s * q, y - 84 * s * q * f), (x + 50 * s * q, y - 38 * s * q), (x + 42 * s * q, y)], c)
def smoke(im, x, y, s, t, c=(120, 128, 140), n=6, wind=40):
    for k in range(n): q = (t * .28 + k / n) % 1; layerless = mix(c, BG, q); circ(im, (x + wind * s * q * 2 + 12 * s * math.sin(k * 2 + t), y - 190 * s * q), (16 + 44 * q) * s, layerless)
def factory(im, x, y, s=1.0, t=0.0, sm=True, c=(96, 110, 134), smc=(120, 128, 140)):
    for k in range(2):
        if sm: smoke(im, x + (-80 + 70 * k) * s, y - 215 * s, s, t + k * .4, smc)
    for k in range(2): poly(im, [(x + (-100 + 70 * k) * s, y), (x + (-92 + 70 * k) * s, y - 210 * s), (x + (-66 + 70 * k) * s, y - 210 * s), (x + (-58 + 70 * k) * s, y)], mix(c, INK, .25)); rrect(im, x + (-91 + 70 * k) * s, y - 190 * s, x + (-67 + 70 * k) * s, y - 168 * s, 0, RED)
    poly(im, [(x - 130 * s, y), (x - 130 * s, y - 80 * s), (x - 60 * s, y - 116 * s), (x - 60 * s, y - 80 * s), (x + 20 * s, y - 116 * s), (x + 20 * s, y - 80 * s), (x + 100 * s, y - 116 * s), (x + 130 * s, y - 80 * s), (x + 130 * s, y)], c)
    for k in range(4): rrect(im, x + (-108 + 58 * k) * s, y - 52 * s, x + (-74 + 58 * k) * s, y - 26 * s, 2, (255, 214, 120))
def car(im, x, y, s=1.0, color=ORANGE):
    rrect(im, x - 90 * s, y - 52 * s, x + 90 * s, y - 12 * s, 14 * s, color); poly(im, [(x - 55 * s, y - 50 * s), (x - 34 * s, y - 88 * s), (x + 34 * s, y - 88 * s), (x + 58 * s, y - 50 * s)], color); poly(im, [(x - 42 * s, y - 52 * s), (x - 27 * s, y - 79 * s), (x + 28 * s, y - 79 * s), (x + 44 * s, y - 52 * s)], (190, 226, 250))
    for dx in (-50, 50): circ(im, (x + dx * s, y - 16 * s), 20 * s, INK); circ(im, (x + dx * s, y - 16 * s), 9 * s, SILVER)
def bus(im, x, y, s=1.0, color=GREEN):
    rrect(im, x - 170 * s, y - 130 * s, x + 170 * s, y - 16 * s, 16 * s, color)
    for k in range(5): rrect(im, x + (-152 + 62 * k) * s, y - 114 * s, x + (-102 + 62 * k) * s, y - 68 * s, 6 * s, (200, 232, 250))
    for dx in (-100, 100): circ(im, (x + dx * s, y - 18 * s), 24 * s, INK); circ(im, (x + dx * s, y - 18 * s), 10 * s, SILVER)
def cow(im, x, y, s=1.0):
    for dx in (-52, -30, 34, 56): rrect(im, x + (dx - 7) * s, y - 44 * s, x + (dx + 7) * s, y, 3, SILVER)
    rrect(im, x - 74 * s, y - 104 * s, x + 74 * s, y - 34 * s, 30 * s, WHITE); ell(im, (x - 20 * s, y - 78 * s), 24 * s, 17 * s, (60, 48, 46)); ell(im, (x + 38 * s, y - 60 * s), 18 * s, 13 * s, (60, 48, 46)); rrect(im, x + 62 * s, y - 128 * s, x + 122 * s, y - 80 * s, 18 * s, WHITE); rrect(im, x + 98 * s, y - 108 * s, x + 130 * s, y - 82 * s, 11 * s, (236, 170, 160)); circ(im, (x + 88 * s, y - 112 * s), 4 * s, INK); line(im, (x + 72 * s, y - 126 * s), (x + 64 * s, y - 146 * s), GOLD, 6 * s); line(im, (x - 74 * s, y - 90 * s), (x - 92 * s, y - 52 * s), SILVER, 5 * s)
def person(im, x, y, s, color, skin=None):
    rrect(im, x - 42 * s, y - 42 * s, x + 42 * s, y + 46 * s, 34 * s, color); circ(im, (x, y - 78 * s), 30 * s, skin or color)
def avatar(im, x, y, r, ini, c=ORANGE): circ(im, (x, y), r + 8, WHITE); circ(im, (x, y), r, mix(c, INK, .35)); T(im, ini, x, y - r * .02, int(r * .95), WHITE, 'anton')
def thermo(im, x, y0, y1, w, q, c=RED):
    rrect(im, x - w, y0, x + w, y1, w, SILVER); circ(im, (x, y1 + w * .6), w * 1.9, SILVER); rrect(im, x - w * .62, y0 + w * .5, x + w * .62, y1, w * .6, (30, 48, 66)); circ(im, (x, y1 + w * .6), w * 1.45, c); yy = lerp(y1, y0 + w, q); rrect(im, x - w * .62, yy, x + w * .62, y1 + w, w * .4, c)
    for k in range(9): yk = lerp(y1 - w, y0 + w * 1.4, k / 8); line(im, (x + w * 1.3, yk), (x + w * (2.3 if k % 2 == 0 else 1.8), yk), SILVER, 4)
def phone(im, x, y, s=1.0, scr=(14, 26, 40)):
    w, h = 190 * s, 390 * s; rrect(im, x - w, y - h, x + w, y + h, 44 * s, (40, 56, 76)); rrect(im, x - w, y - h, x + w, y + h, 44 * s, SILVER, max(2, 5 * s)); rrect(im, x - w + 16 * s, y - h + 46 * s, x + w - 16 * s, y + h - 40 * s, 14 * s, scr); rrect(im, x - 40 * s, y - h + 17 * s, x + 40 * s, y - h + 29 * s, 6 * s, INK)
def warn(im, x, y, s=1.0, c=YELLOW, t=0.0):
    p = [(x, y - 100 * s), (x + 112 * s, y + 88 * s), (x - 112 * s, y + 88 * s)]; poly(im, p, c); poly(im, p, c, 22 * s); poly(im, [(x - 13 * s, y - 42 * s), (x + 13 * s, y - 42 * s), (x + 8 * s, y + 30 * s), (x - 8 * s, y + 30 * s)], INK); circ(im, (x, y + 57 * s), 12 * s, INK)
def camera(im, x, y, s=1.0, t=0.0, flip=1):
    circ(im, (x - 44 * s * flip, y - 96 * s), 44 * s, MID); circ(im, (x + 38 * s * flip, y - 88 * s), 34 * s, MID); circ(im, (x - 44 * s * flip, y - 96 * s), 14 * s, INK); circ(im, (x + 38 * s * flip, y - 88 * s), 11 * s, INK)
    rrect(im, x - 92 * s, y - 60 * s, x + 80 * s, y + 52 * s, 14 * s, SILVER); rrect(im, x - 74 * s, y - 40 * s, x + 20 * s, y + 30 * s, 8 * s, DARK); poly(im, [(x + 80 * s * flip, y - 22 * s), (x + 142 * s * flip, y - 54 * s), (x + 142 * s * flip, y + 46 * s), (x + 80 * s * flip, y + 14 * s)], GREY)
    if (t * 1.4) % 1 < .55: circ(im, (x + 52 * s, y - 34 * s), 11 * s, RED)
def mic(im, x, y, s=1.0, c=SILVER): rrect(im, x - 32 * s, y - 100 * s, x + 32 * s, y + 24 * s, 32 * s, c); [line(im, (x - 28 * s, y - k * s), (x + 28 * s, y - k * s), GREY, 3) for k in (20, 40, 60)]; arc(im, (x, y - 4 * s), 56 * s, 56 * s, 0, 180, c, 8 * s); line(im, (x, y + 52 * s), (x, y + 92 * s), c, 8 * s); line(im, (x - 36 * s, y + 92 * s), (x + 36 * s, y + 92 * s), c, 8 * s)
def clapper(im, x, y, s=1.0, op=.5):
    rrect(im, x - 150 * s, y - 60 * s, x + 150 * s, y + 120 * s, 10 * s, (36, 50, 66)); rrect(im, x - 150 * s, y - 60 * s, x + 150 * s, y + 120 * s, 10 * s, SILVER, 4)
    for d, a in ((0, 0), (1, -28 * op)):
        o = (x - 150 * s, y - 62 * s)
        poly(im, xf([(0, 0), (300, 0), (300, -40), (0, -40)], *o, s, a), WHITE) if d else poly(im, [(x - 150 * s, y - 60 * s), (x + 150 * s, y - 60 * s), (x + 150 * s, y - 24 * s), (x - 150 * s, y - 24 * s)], WHITE)
        for k in range(4): poly(im, xf([(12 + 74 * k, 0), (48 + 74 * k, 0), (70 + 74 * k, -40), (34 + 74 * k, -40)] if d else [(12 + 74 * k, 2), (48 + 74 * k, 2), (70 + 74 * k, 38), (34 + 74 * k, 38)], *o, s, a), INK)
def tv(im, x0, y0, x1, y1, c=SILVER): rrect(im, x0 - 16, y0 - 16, x1 + 16, y1 + 16, 22, c); rrect(im, x0, y0, x1, y1, 10, (14, 30, 46)); m = (x0 + x1) / 2; poly(im, [(m - 40, y1 + 16), (m + 40, y1 + 16), (m + 80, y1 + 52), (m - 80, y1 + 52)], c)
def solar(im, x, y, s=1.0):
    line(im, (x, y), (x, y - 60 * s), GREY, 12 * s); p = [(-120, -40), (90, -40), (120, -150), (-90, -150)]; poly(im, xf(p, x, y, s, 0), (28, 74, 150)); poly(im, xf(p, x, y, s, 0), SILVER, 5 * s)
    for k in (1, 2, 3): a = k / 4; line(im, *xf([(lerp(-120, 90, a), -40), (lerp(-90, 120, a), -150)], x, y, s, 0), (140, 190, 240), 3 * s)
    line(im, *xf([(-105, -95), (105, -95)], x, y, s, 0), (140, 190, 240), 3 * s)
def turbine(im, x, y, s=1.0, t=0.0):
    poly(im, [(x - 9 * s, y), (x + 9 * s, y), (x + 5 * s, y - 230 * s), (x - 5 * s, y - 230 * s)], SILVER); [poly(im, xf([(0, -8), (0, 8), (125, 2), (125, -2)], x, y - 232 * s, s, t * 80 + 120 * k), WHITE) for k in range(3)]; circ(im, (x, y - 232 * s), 11 * s, GREY)
def faucet(im, x, y, s=1.0, on=1.0, t=0.0, fl=200):
    rrect(im, x - 150 * s, y - 24 * s, x + 30 * s, y + 24 * s, 6, SILVER); rrect(im, x + 2 * s, y - 24 * s, x + 50 * s, y + 66 * s, 10, SILVER); rrect(im, x - 62 * s, y - 66 * s, x - 44 * s, y - 20 * s, 2, GREY); a = lerp(90, 0, 1 - on); line(im, *xf([(-54, 0), (54, 0)], x - 53 * s, y - 70 * s, s, a * .8), RED, 18 * s)
    if on > .05: rrect(im, x + (26 - 16 * on) * s, y + 66 * s, x + (26 + 16 * on) * s, y + (66 + fl) * s, 8, CYAN); [circ(im, (x + 26 * s + 8 * math.sin(k), y + (80 + ((t * 300 + k * 50) % fl)) * s), 5 * s, WHITE) for k in range(4)]
    elif (t * .8) % 1 < .8: circ(im, (x + 26 * s, y + (76 + 200 * ((t * .8) % 1)) * s), 7 * s, CYAN)
def co2(im, x, y, s=1.0, a=0.0, c=(120, 132, 148)):
    for d in (-1, 1): circ(im, xf([(34 * d, 0)], x, y, s, a)[0], 21 * s, RED)
    circ(im, (x, y), 25 * s, c); T(im, 'C', x, y, max(8, int(27 * s)), WHITE, 'bold') if s > .5 else None
def bulb(im, x, y, s=1.0, c=YELLOW): circ(im, (x, y - 30 * s), 62 * s, c); poly(im, [(x - 40 * s, y + 10 * s), (x + 40 * s, y + 10 * s), (x + 26 * s, y + 50 * s), (x - 26 * s, y + 50 * s)], c); [rrect(im, x - 26 * s, y + (54 + 14 * k) * s, x + 26 * s, y + (64 + 14 * k) * s, 4, SILVER) for k in range(3)]
def cycle(im, x, y, r, t, c=GREEN, th=16, n=3):
    for k in range(n): a0 = t * 40 + 360 / n * k; a1 = a0 + 360 / n - 34; arc(im, (x, y), r, r, a0, a1, c, th); e = math.radians(a1); p = (x + r * math.cos(e), y + r * math.sin(e)); d = (-math.sin(e), math.cos(e)); poly(im, [(p[0] + d[0] * th * 2.2, p[1] + d[1] * th * 2.2), (p[0] + math.cos(e) * th * 1.5, p[1] + math.sin(e) * th * 1.5), (p[0] - math.cos(e) * th * 1.5, p[1] - math.sin(e) * th * 1.5)], c)
def shirt(im, x, y, s=1.0, c=CYAN): poly(im, xf([(-40, -70), (-18, -60), (18, -60), (40, -70), (92, -34), (68, 4), (46, -10), (46, 76), (-46, 76), (-46, -10), (-68, 4), (-92, -34)], x, y, s, 0), c)
def cart(im, x, y, s=1.0, c=ORANGE): pline(im, xf([(-110, -80), (-76, -80), (-46, 30), (70, 30)], x, y, s, 0), SILVER, 10 * s); poly(im, xf([(-68, -56), (92, -56), (70, 10), (-50, 10)], x, y, s, 0), c); [circ(im, xf([(d, 56)], x, y, s, 0)[0], 14 * s, SILVER) for d in (-34, 56)]
def bag(im, x, y, s=1.0, c=(60, 70, 84)): ell(im, (x, y - 40 * s), 56 * s, 52 * s, c); poly(im, [(x - 18 * s, y - 84 * s), (x + 18 * s, y - 84 * s), (x + 34 * s, y - 116 * s), (x - 34 * s, y - 116 * s)], c); line(im, (x - 20 * s, y - 86 * s), (x + 20 * s, y - 86 * s), YELLOW, 7 * s)
def bear(im, x, y, s=1.0):
    W_ = (236, 240, 246); G_ = (206, 216, 228); [rrect(im, x + (d - 17) * s, y - 60 * s, x + (d + 17) * s, y, 12 * s, G_ if i % 2 else W_) for i, d in enumerate((-78, -40, 40, 76))]
    ell(im, (x, y - 88 * s), 112 * s, 54 * s, W_); ell(im, (x + 116 * s, y - 118 * s), 42 * s, 32 * s, W_, 14); ell(im, (x + 148 * s, y - 104 * s), 24 * s, 16 * s, W_, 10); circ(im, (x + 96 * s, y - 148 * s), 11 * s, W_); circ(im, (x + 166 * s, y - 104 * s), 7 * s, INK); circ(im, (x + 128 * s, y - 126 * s), 4 * s, INK)
def scale_(im, x, y, s=1.0, a=0.0, c=GOLD):
    line(im, (x, y), (x, y - 330 * s), c, 14 * s); rrect(im, x - 90 * s, y - 14 * s, x + 90 * s, y + 8 * s, 6, c); L, R = xf([(-250, 0), (250, 0)], x, y - 320 * s, s, a); line(im, L, R, c, 13 * s); circ(im, (x, y - 320 * s), 18 * s, c); out = []
    for p in (L, R): q = (p[0], p[1] + 150 * s); line(im, p, (q[0] - 90 * s, q[1]), SILVER, 3); line(im, p, (q[0] + 90 * s, q[1]), SILVER, 3); poly(im, [(q[0] + 105 * s * math.cos(b), q[1] + 40 * s * math.sin(b)) for b in np.linspace(0, math.pi, 14)], c); out.append(q)
    return out
def sofa(im, x, y, s=1.0, c=(196, 84, 84)): rrect(im, x - 130 * s, y - 104 * s, x + 130 * s, y - 24 * s, 20 * s, mix(c, INK, .18)); rrect(im, x - 112 * s, y - 60 * s, x + 112 * s, y - 14 * s, 10 * s, c); [rrect(im, x + d * s - 22 * s, y - 80 * s, x + d * s + 22 * s, y - 8 * s, 14 * s, c) for d in (-134, 134)]; [rrect(im, x + d * s - 6 * s, y - 10 * s, x + d * s + 6 * s, y + 8 * s, 2, BROWN) for d in (-110, 110)]
def fridge(im, x, y, s=1.0): rrect(im, x - 62 * s, y - 230 * s, x + 62 * s, y, 12 * s, (214, 224, 232)); line(im, (x - 62 * s, y - 150 * s), (x + 62 * s, y - 150 * s), GREY, 4); line(im, (x + 42 * s, y - 208 * s), (x + 42 * s, y - 172 * s), GREY, 7 * s); line(im, (x + 42 * s, y - 128 * s), (x + 42 * s, y - 70 * s), GREY, 7 * s)
def mus(im, x, y, s=1.0, c=YELLOW): [ell(im, (x + d * s, y), 17 * s, 13 * s, c, -20) for d in (0, 62)]; [line(im, (x + (d + 15) * s, y - 4 * s), (x + (d + 15) * s, y - (92 - 14 * (d > 0) + 14 * (d > 0)) * s), c, 6 * s) for d in (0, 62)]; line(im, (x + 15 * s, y - 90 * s), (x + 77 * s, y - 94 * s), c, 14 * s)
def crossx(im, c, s, color, th=12): line(im, (c[0] - s, c[1] - s), (c[0] + s, c[1] + s), color, th); line(im, (c[0] - s, c[1] + s), (c[0] + s, c[1] - s), color, th)
def check(im, x, y, s=1.0, c=GREEN): circ(im, (x, y), 40 * s, c); pline(im, xf([(-18, 0), (-4, 15), (21, -15)], x, y, s, 0), WHITE, 9 * s)
def wavebars(im, x0, x1, y, t, n=20, hmax=60, color=ORANGE, th=8):
    for i in range(n): x = lerp(x0, x1, i / (n - 1)); h = hmax * (.2 + .8 * abs(math.sin(t * (3 + i * 1.7 % 4) + i * 1.3))); line(im, (x, y - h / 2), (x, y + h / 2), color, th)
def heat(im, x0, x1, y, t, c=ORANGE, n=3, L=70):
    for k in range(n): x = lerp(x0, x1, k / max(1, n - 1)); pline(im, [(x + 9 * math.sin(j * .7 + t * 4), y - j * L / 10) for j in range(11)], c, 6)
def cracked(im, x0, y0, x1, y1, c=(168, 112, 70)):
    rrect(im, x0, y0, x1, y1, 0, c); r = np.random.RandomState(4)
    for k in range(int((x1 - x0) / 46)): x = x0 + 46 * k + r.randint(0, 20); m = lerp(y0, y1, .5) + r.randint(-14, 14); pline(im, [(x, y0), (x + r.randint(-14, 20), m), (x + r.randint(-20, 24), y1)], mix(c, INK, .5), 4); line(im, (x, m), (min(x1, x + 46), m + r.randint(-16, 16)), mix(c, INK, .5), 4)
# ---------------- objetos novos (Falas da Terra) ----------------
def cocar(im, x, y, s=1.0, cs=(RED, YELLOW, BLUE)):
    for k, a in enumerate(np.linspace(-170, -10, 11)):
        r = math.radians(a); L = (118 if k % 2 == 0 else 98) * s; c, n = math.cos(r), math.sin(r); w = 11 * s
        poly(im, [(x + 34 * s * c, y + 34 * s * n), (x + L * .6 * c - w * n, y + L * .6 * n + w * c), (x + L * c, y + L * n), (x + L * .6 * c + w * n, y + L * .6 * n - w * c)], cs[k % len(cs)]); line(im, (x + 34 * s * c, y + 34 * s * n), (x + L * .9 * c, y + L * .9 * n), mix(cs[k % len(cs)], INK, .35), 2 * s)
    arc(im, (x, y), 34 * s, 34 * s, -176, -4, (240, 226, 200), 11 * s)
def gente(im, x, y, s=1.0, color=ORANGE, skin=SKINS[1], hair='curto', acc=None):
    H_ = (28, 22, 22)
    if hair == 'longo': rrect(im, x - 38 * s, y - 116 * s, x + 38 * s, y - 14 * s, 34 * s, H_)
    rrect(im, x - 48 * s, y - 40 * s, x + 48 * s, y + 56 * s, 34 * s, color); rrect(im, x - 12 * s, y - 56 * s, x + 12 * s, y - 30 * s, 6 * s, mix(skin, INK, .15)); circ(im, (x, y - 80 * s), 31 * s, skin)
    poly(im, [(x + 33 * s * math.cos(a), y - 82 * s + 34 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)] + [(x + 20 * s, y - 96 * s), (x - 20 * s, y - 96 * s)], H_)
    if acc == 'med': poly(im, [(x - 16 * s, y - 40 * s), (x + 16 * s, y - 40 * s), (x, y - 6 * s)], CYAN); arc(im, (x, y - 36 * s), 24 * s, 44 * s, 0, 180, INK, 5 * s); circ(im, (x + 2 * s, y + 12 * s), 9 * s, SILVER)
    elif acc == 'livro': livro(im, x, y + 20 * s, .42 * s, YELLOW)
    elif acc == 'mic': rrect(im, x + 20 * s, y - 52 * s, x + 32 * s, y + 6 * s, 5, INK); circ(im, (x + 26 * s, y - 58 * s), 13 * s, SILVER)
    elif acc == 'beca': poly(im, [(x - 52 * s, y - 116 * s), (x, y - 138 * s), (x + 52 * s, y - 116 * s), (x, y - 94 * s)], INK); line(im, (x + 40 * s, y - 116 * s), (x + 42 * s, y - 84 * s), YELLOW, 5 * s)
    elif acc == 'cocar': cocar(im, x, y - 88 * s, .72 * s)
    elif acc == 'cel': rrect(im, x + 12 * s, y - 14 * s, x + 38 * s, y + 32 * s, 5 * s, INK); rrect(im, x + 15 * s, y - 9 * s, x + 35 * s, y + 25 * s, 2, CYAN)
    elif acc == 'pincel': line(im, (x + 14 * s, y + 22 * s), (x + 52 * s, y - 34 * s), BROWN, 7 * s); circ(im, (x + 55 * s, y - 38 * s), 9 * s, RED)
def livro(im, x, y, s=1.0, c=ORANGE, t=0.0):
    poly(im, xf([(-122, -64), (0, -44), (122, -64), (122, 74), (0, 92), (-122, 74)], x, y, s, 0), c)
    for d in (-1, 1): poly(im, xf([(0, -36), (d * 60, -62), (d * 110, -54), (d * 110, 62), (d * 60, 54), (0, 80)], x, y, s, 0), (250, 244, 230)); [line(im, *xf([(d * 20, -20 + 22 * k), (d * 92, -32 + 22 * k)], x, y, s, 0), (176, 160, 140), 4 * s) for k in range(4)]
def oca(im, x, y, s=1.0, c=(164, 122, 68)):
    p = [(x + 130 * s * math.cos(a), y - 128 * s * math.sin(a) ** .8) for a in np.linspace(0, math.pi, 24)]; poly(im, p, c)
    for k in range(-5, 6): arc(im, (x, y), abs(23 * k) * s, 126 * s, 180 if k < 0 else 270, 270 if k < 0 else 360, mix(c, INK, .3), 3 * s)
    for h in (36, 74): w = 130 * s * math.sqrt(max(0, 1 - (h / 128) ** 2.5)); line(im, (x - w, y - h * s), (x + w, y - h * s), mix(c, INK, .3), 3 * s)
    poly(im, [(x + 26 * s * math.cos(a), y - 62 * s * math.sin(a)) for a in np.linspace(0, math.pi, 12)], (44, 28, 18))
def arco(im, x, y, s=1.0, puxa=0.0):
    arc(im, (x - 60 * s, y), 90 * s, 130 * s, -75, 75, BROWN, 12 * s); a, b = (x - 60 * s + 90 * s * math.cos(1.309), y - 126 * s), (x - 60 * s + 90 * s * math.cos(1.309), y + 126 * s); m = (a[0] - 60 * s * puxa, y); pline(im, [a, m, b], (240, 226, 200), 4 * s); line(im, m, (x + 90 * s, y), (222, 190, 130), 7 * s); poly(im, [(x + 122 * s, y), (x + 86 * s, y - 16 * s), (x + 86 * s, y + 16 * s)], SILVER)
def balao(im, x, y, w, h, c=WHITE, tail=-1, tx=0): rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 34, c); b = x + tx + tail * w * .22; poly(im, [(b - 26, y + h / 2 - 6), (b + 26, y + h / 2 - 6), (b + tail * 34, y + h / 2 + 52)], c)
def ondas(im, x, y, s, u, c=YELLOW, d=1):
    for j in range(3): q = (u * 1.3 + j / 3) % 1; r = (34 + 90 * q) * s; arc(im, (x, y), r, r, (-38 if d > 0 else 142), (38 if d > 0 else 218), mix(c, DARK, q), 9 * s)
def predios(im, x, y, s=1.0):
    for d, h, c in ((-190, 210, (92, 104, 118)), (-104, 300, (122, 132, 142)), (-18, 180, (82, 94, 108)), (68, 250, (106, 118, 130))): rrect(im, x + d * s, y - h * s, x + (d + 76) * s, y, 3, c); [rrect(im, x + (d + 12 + 21 * i) * s, y - (h - 22 - 34 * j) * s, x + (d + 25 + 21 * i) * s, y - (h - 40 - 34 * j) * s, 0, (255, 222, 130) if (i * 3 + j * 5 + int(d)) % 4 else (60, 72, 84)) for i in range(3) for j in range(int((h - 40) / 34))]
def caravela(im, x, y, s=1.0):
    poly(im, xf([(-130, 0), (130, 0), (92, 62), (-92, 62)], x, y, s, 0), BROWN); line(im, *xf([(-112, 22), (112, 22)], x, y, s, 0), GOLD, 6 * s)
    for dx, h, w in ((-70, 120, 74), (0, 176, 100), (66, 126, 74)): line(im, *xf([(dx, 0), (dx, -h - 14)], x, y, s, 0), (70, 44, 28), 7 * s); poly(im, xf([(dx - w / 2, -h), (dx + w / 2, -h), (dx + w / 2 + 14, -h * .6), (dx + w / 2, -28), (dx - w / 2, -28), (dx - w / 2 + 14, -h * .6)], x, y, s, 0), (242, 232, 212))
def machado(im, x, y, s=1.0, a=0): poly(im, xf([(-7, -90), (7, -90), (7, 90), (-7, 90)], x, y, s, a), BROWN); poly(im, xf([(4, -88), (56, -104), (64, -60), (56, -22), (4, -40)], x, y, s, a), SILVER)
def carta(im, x, y, s=1.0, tit='1988', c=(34, 116, 74)):
    rrect(im, x - 130 * s, y - 180 * s, x + 130 * s, y + 180 * s, 12 * s, c); rrect(im, x - 130 * s, y - 180 * s, x - 100 * s, y + 180 * s, 8 * s, mix(c, INK, .35)); rrect(im, x - 82 * s, y - 150 * s, x + 112 * s, y + 150 * s, 6, YELLOW, 4 * s); T(im, 'CONSTITUIÇÃO', x + 15 * s, y - 60 * s, int(24 * s), YELLOW, 'bold'); T(im, tit, x + 15 * s, y + 24 * s, int(82 * s), WHITE, 'anton')
def martelo(im, x, y, s=1.0, a=-30): poly(im, xf([(-10, 0), (10, 0), (10, 170), (-10, 170)], x, y, s, a), BROWN); poly(im, xf([(-78, -46), (78, -46), (78, 18), (-78, 18)], x, y, s, a), (150, 92, 50)); [poly(im, xf([(d - 11, -54), (d + 11, -54), (d + 11, 26), (d - 11, 26)], x, y, s, a), GOLD) for d in (-66, 66)]
def olho(im, x, y, s=1.0, c=GREEN, dx=0.0, ab=1.0): pts = [(x + 150 * s * math.cos(a), y - 76 * s * ab * math.sin(a)) for a in np.linspace(0, 6.28, 50)]; poly(im, pts, WHITE); circ(im, (x + dx * s, y), 58 * s * ab, c); circ(im, (x + dx * s, y), 27 * s * ab, INK); circ(im, (x + (dx + 15) * s, y - 15 * s), 9 * s * ab, WHITE); poly(im, pts, c, 7 * s)
def folhas(im, x, y, s, t, n=46, seed=2):
    r = np.random.RandomState(seed)
    for k in range(n): a, q, z = r.rand() * 6.28, r.rand() ** .5, r.rand(); ell(im, (x + 92 * s * q * math.cos(a) + 3 * math.sin(t * 2 + k), y + 150 * s * q * math.sin(a)), (30 + 16 * z) * s, (11 + 5 * z) * s, mix((40, 120, 66), (150, 196, 84), z), r.rand() * 180)
def rio(im, x0, y0, x1, y1, t, w=60, c=(60, 140, 178)):
    n = 40; L = [(lerp(x0, x1, k / n) + 34 * math.sin(k * .33 + .4), lerp(y0, y1, k / n)) for k in range(n + 1)]; W2 = [w * (.45 + .75 * k / n) for k in range(n + 1)]; poly(im, [(p[0] - q, p[1]) for p, q in zip(L, W2)] + [(p[0] + q, p[1]) for p, q in zip(L, W2)][::-1], c)
    for j in range(9): k = int((j / 9 + t * .06) % 1 * n); p = L[k]; arc(im, (p[0] + 14 * math.sin(j * 3), p[1]), W2[k] * .45, 8, 200, 340, mix(c, WHITE, .5), 4)
def mata(im, y, n=9, s=1.0, x0=0, x1=W, t=0.0, c=LEAF):
    for k in range(n): tree(im, lerp(x0, x1, (k + .5) / n), y - 18 * (k % 2), s * (1 + .22 * ((k * 5) % 3)), mix(c, (24, 92, 54), (k % 3) / 2.2), 4 * math.sin(t * 1.3 + k))
def doc(im, x, y, s=1.0, selo=RED, falso=False):
    rrect(im, x - 84 * s, y - 112 * s, x + 84 * s, y + 112 * s, 8, (246, 238, 220)); [line(im, (x - 58 * s, y - (78 - 26 * k) * s), (x + (58 - 34 * (k % 3 == 2)) * s, y - (78 - 26 * k) * s), (170, 160, 146), 6 * s) for k in range(5)]; circ(im, (x + 40 * s, y + 74 * s), 24 * s, selo)
# ---------------- objetos novos (Terraplanismo) ----------------
@lru_cache(2)
def _dg():
    n = 700; g = (np.arange(n) - n / 2) / (n / 2); X, Y = np.meshgrid(g, g); r = np.sqrt(X * X + Y * Y); lon = (np.arctan2(X, Y) / (2 * np.pi) + .5) * 2048; my = np.clip(r / .94, 0, 1) * 1000; return X, r, lon.astype(np.float32), my.astype(np.float32)
@lru_cache(64)
def _disc(k):
    X, r, lon, my = _dg(); t = cv2.remap(earthtex(0), (lon + k * 32) % 2048, my, cv2.INTER_LINEAR); ice = r > .9; t[ice] = (236, 242, 252); a = (np.clip((1 - r) * 350, 0, 1) * 255).astype(np.uint8); return np.dstack([t, a])
def disco(im, x, y, s=1.0, u=0.0, cupula=1.0):
    """Terra plana: disco com borda de gelo, cúpula, Sol e Lua pequenos"""
    rx, ry = 330 * s, 112 * s; poly(im, [(x + rx * math.cos(a), y + ry * math.sin(a)) for a in np.linspace(0, math.pi, 30)] + [(x - rx * .72, y + 92 * s), (x - rx * .3, y + 172 * s), (x + rx * .2, y + 150 * s), (x + rx * .7, y + 100 * s)][::1], (104, 78, 62))
    ell(im, (x, y + 10 * s), rx, ry, (190, 206, 230)); sp = cv2.resize(_disc(int(u * 3) % 64), (int(2 * rx), int(2 * ry)), interpolation=cv2.INTER_AREA); blit(im, sp, x, y)
    if cupula > .01:
        def f(v): poly(v, [(x + rx * math.cos(a), y - 330 * s * math.sin(a)) for a in np.linspace(0, math.pi, 40)] + [(x + rx * math.cos(a), y + ry * math.sin(a)) for a in np.linspace(math.pi, 0, 30)], (150, 200, 255))
        layer(im, .16 * cupula, f); arc(im, (x, y), rx, 330 * s, 180, 360, mix(BG, (190, 224, 255), cupula), 4)
    a = u * .8; circ(im, (x + 170 * s * math.cos(a), y - 190 * s + 40 * s * math.sin(a)), 25 * s, YELLOW); circ(im, (x - 170 * s * math.cos(a), y - 190 * s - 40 * s * math.sin(a)), 21 * s, SILVER)
def lupa(im, x, y, s=1.0, c=YELLOW, vidro=True):
    line(im, (x + 62 * s, y + 62 * s), (x + 138 * s, y + 138 * s), BROWN, 34 * s); layer(im, .22, lambda v: circ(v, (x, y), 84 * s, WHITE)) if vidro else None; circ(im, (x, y), 84 * s, c, 18 * s); arc(im, (x, y), 58 * s, 58 * s, 200, 260, WHITE, 8 * s)
def peca(im, x, y, s, c, t=(1, 1)):
    rrect(im, x - 100 * s, y - 100 * s, x + 100 * s, y + 100 * s, 10, c)
    if t[0]: circ(im, (x + 112 * s, y), 36 * s, c)
    if t[1]: circ(im, (x - 90 * s, y), 38 * s, DARK)
def vacina(im, x, y, s=1.0, a=-40):
    poly(im, xf([(-90, -24), (60, -24), (60, 24), (-90, 24)], x, y, s, a), WHITE); poly(im, xf([(-30, -18), (54, -18), (54, 18), (-30, 18)], x, y, s, a), CYAN); poly(im, xf([(60, -10), (82, -10), (82, 10), (60, 10)], x, y, s, a), GREY); line(im, *xf([(82, 0), (140, 0)], x, y, s, a), SILVER, 5 * s); line(im, *xf([(-90, 0), (-136, 0)], x, y, s, a), SILVER, 11 * s); line(im, *xf([(-136, -26), (-136, 26)], x, y, s, a), SILVER, 11 * s); line(im, *xf([(-90, -40), (-90, 40)], x, y, s, a), SILVER, 9 * s)
def foguete(im, x, y, s=1.0, t=0.0, a=0):
    f = 1 + .25 * math.sin(t * 30); poly(im, xf([(-22, 88), (22, 88), (0, 88 + 70 * f)], x, y, s, a), ORANGE); poly(im, xf([(-11, 88), (11, 88), (0, 88 + 40 * f)], x, y, s, a), YELLOW); [poly(im, xf([(d * 36, 30), (d * 74, 92), (d * 34, 82)], x, y, s, a), RED) for d in (-1, 1)]; poly(im, xf([(0, -120), (26, -76), (38, -20), (36, 88), (-36, 88), (-38, -20), (-26, -76)], x, y, s, a), WHITE); circ(im, xf([(0, -22)], x, y, s, a)[0], 18 * s, BLUE); circ(im, xf([(0, -22)], x, y, s, a)[0], 18 * s, GREY, 5 * s)
def cogumelo(im, x, y, s=1.0, t=0.0):
    c = (214, 122, 74); poly(im, [(x - 34 * s, y), (x - 20 * s, y - 130 * s), (x + 20 * s, y - 130 * s), (x + 34 * s, y)], c); ell(im, (x, y), 100 * s, 20 * s, mix(c, INK, .3))
    for d, h, r in ((-62, -140, 40), (62, -140, 40), (-30, -172, 48), (32, -174, 48), (0, -152, 52)): circ(im, (x + d * s, y + h * s + 3 * math.sin(t * 2 + d)), r * s, mix(c, YELLOW, .12 + abs(d) / 260))
def monstro(im, x, y, s=1.0, t=0.0, c=(70, 128, 110)):
    b = 6 * math.sin(t * 1.6) * s; [poly(im, [(x + d * s + 62 * s * math.cos(a), y + b - h * s * math.sin(a)) for a in np.linspace(0, math.pi, 16)], c) for d, h in ((40, 84), (150, 58), (240, 34))]
    p = [(x - 60 * s, y + 6), (x - 86 * s, y - 90 * s + b), (x - 76 * s, y - 170 * s + b), (x - 118 * s, y - 206 * s + b)]; pline(im, p, c, 34 * s); [circ(im, q, 16 * s, c) for q in p[1:]]; ell(im, (x - 134 * s, y - 206 * s + b), 38 * s, 22 * s, c); circ(im, (x - 138 * s, y - 214 * s + b), 5 * s, WHITE)
def telescopio(im, x, y, s=1.0, a=-28):
    [line(im, (x, y), (x + d * s, y + 150 * s), BROWN, 11 * s) for d in (-70, 0, 70)]; poly(im, xf([(-110, -20), (110, -34), (110, 34), (-110, 20)], x, y, s, a), GOLD); poly(im, xf([(110, -42), (134, -42), (134, 42), (110, 42)], x, y, s, a), SILVER); poly(im, xf([(-140, -13), (-110, -13), (-110, 13), (-140, 13)], x, y, s, a), SILVER)
def palco(im, x, y, s=1.0, u=0.0, c=PURPLE):
    layer(im, .2, lambda v: poly(v, [(x - 40 * s, y - 520 * s), (x + 40 * s, y - 520 * s), (x + 250 * s, y), (x - 250 * s, y)], YELLOW)); ell(im, (x, y + 8 * s), 270 * s, 48 * s, mix(c, INK, .4)); ell(im, (x, y), 270 * s, 46 * s, c)
    gente(im, x + 8 * math.sin(u * .8), y - 72 * s, 1.35 * s, YELLOW, SKINS[1], 'longo', 'mic')
def plateia(im, y, n=11, s=1.0, x0=0, x1=W):
    for k in range(n): x = lerp(x0, x1, (k + .5) / n); c = mix((20, 20, 46), (44, 42, 90), (k * 5 % 4) / 4); rrect(im, x - 62 * s, y + 24 * s, x + 62 * s, y + 200 * s, 40 * s, c); circ(im, (x, y), 40 * s, c)
def bolha(im, x0, y0, x1, y1, c, dir=1): rrect(im, x0, y0, x1, y1, 22, c); poly(im, [(x0 + 6, y1 - 34), (x0 - 20, y1 + 4), (x0 + 40, y1 - 4)] if dir > 0 else [(x1 - 6, y1 - 34), (x1 + 20, y1 + 4), (x1 - 40, y1 - 4)], c)
# ---------------- objetos novos (Xondaro) ----------------
MODOS = {'normal': (SKINS[1], (255, 206, 64)), 'agua': ((40, 128, 190), (90, 210, 245)), 'raio': (SKINS[1], (255, 230, 90)), 'fogo': ((214, 78, 36), (255, 150, 50)), 'folha': ((48, 132, 72), (140, 230, 120)), 'universo': ((56, 38, 120), (190, 150, 255))}
def aura(im, x, y, r, c, t=0.0, a=.5):
    for k in range(4, 0, -1): layer(im, a * .16 * (5 - k) / 2, lambda v, k=k: circ(v, (x, y), r * (.75 + .17 * k + .02 * math.sin(t * 3 + k)), c))
def contas(im, a, b, s, cs=((238, 66, 72), (248, 248, 250), (255, 206, 64)), sag=0, n=13):
    for k in range(n + 1): q = k / n; circ(im, (lerp(a[0], b[0], q), lerp(a[1], b[1], q) + sag * math.sin(math.pi * q)), 7 * s, cs[k % len(cs)])
def guerreiro(im, x, y, s=1.0, t=0.0, modo='normal', vr=0.0, micr=False, au=True, rot=0.0):
    """busto do guerreiro (personagem original): cocar, pintura no rosto, colares; modo muda o corpo (agua, fogo, folha, universo, raio)"""
    sk, gl = MODOS[modo]; hx, hy = x + rot * 60 * s, y - 96 * s
    if au: aura(im, x, y - 60 * s, 250 * s, gl, t)
    if modo == 'fogo': [fire(im, x + d * s, y + 40 * s, z * s, t + d) for d, z in ((-150, 1.2), (150, 1.2), (-90, 1.7), (90, 1.7))]
    cocar(im, hx, hy - 22 * s, 1.95 * s)
    rrect(im, hx - 74 * s, hy - 40 * s, hx + 74 * s, hy + 92 * s, 40 * s, (24, 18, 20))
    body = [(x - 34 * s, y - 26 * s), (x + 34 * s, y - 26 * s), (x + 60 * s, y + 6 * s), (x + 150 * s, y + 34 * s), (x + 184 * s, y + 84 * s), (x + 196 * s, y + 190 * s), (x - 196 * s, y + 190 * s), (x - 184 * s, y + 84 * s), (x - 150 * s, y + 34 * s), (x - 60 * s, y + 6 * s)]; poly(im, body, sk)
    rrect(im, x - 32 * s, y - 60 * s, x + 32 * s, y + 20 * s, 10 * s, mix(sk, INK, .22)); ell(im, (hx, hy), 64 * s, 78 * s, sk)
    r = np.random.RandomState(7)
    if modo == 'universo':
        for k in range(46): a, b = r.rand(2); circ(im, (x + (a - .5) * 340 * s, y + (50 + 130 * b) * s), (1.5 + 3 * r.rand()) * s * (.6 + .4 * math.sin(t * 4 + k)), WHITE)
        for k in range(10): circ(im, (hx + (r.rand() - .5) * 90 * s, hy + (r.rand() - .5) * 110 * s), 2.4 * s, WHITE)
    elif modo == 'folha':
        for k in range(44): a, b, c = r.rand(3); ell(im, (x + (a - .5) * 340 * s, y + (48 + 130 * b) * s + 2 * math.sin(t * 2 + k)), 24 * s, 10 * s, mix((30, 100, 54), (170, 214, 96), c), c * 180)
    elif modo == 'agua':
        for k in range(5): yy = y + (56 + 28 * k) * s; w = (160 + 7 * k) * s; pline(im, [(xx, yy + 6 * s * math.sin(xx * .04 + t * 4 + k)) for xx in np.linspace(x - w, x + w, 26)], (150, 222, 250), 4 * s)
    arc(im, (hx, hy - 30 * s), 66 * s, 50 * s, 180, 360, (24, 18, 20), 20 * s)
    if vr < .98:
        for d in (-1, 1): ell(im, (hx + d * 27 * s, hy - 2 * s), 13 * s, 7.5 * s if (t % 3.7) > .12 else 1.5 * s, WHITE); circ(im, (hx + (d * 27 + 2) * s, hy - 2 * s), 6 * s if (t % 3.7) > .12 else 1, INK); line(im, (hx + d * 14 * s, hy - 20 * s), (hx + d * 42 * s, hy - 24 * s), (24, 18, 20), 6 * s)
    pt = (190, 34, 40) if modo != 'fogo' else (90, 14, 14)
    for d in (-1, 1): [line(im, (hx + d * 22 * s, hy + (19 + 11 * k) * s), (hx + d * (56 - 5 * k) * s, hy + (15 + 11 * k) * s), pt, 6 * s) for k in range(2)]
    line(im, (hx, hy + 2 * s), (hx - 6 * s, hy + 22 * s), mix(sk, INK, .35), 4 * s); arc(im, (hx, hy + 38 * s), 18 * s, 8 * s, 10, 170, mix(sk, INK, .55), 5 * s)
    contas(im, (x - 120 * s, y + 30 * s), (x + 96 * s, y + 178 * s), s); contas(im, (x + 120 * s, y + 30 * s), (x - 96 * s, y + 178 * s), s)
    if vr > .02: yy = hy - 2 * s - 160 * s * (1 - vr); layer(im, vr, lambda v: oculos(v, hx, yy, .5 * s, t))
    if micr: line(im, (x + 96 * s, y + 150 * s), (hx + 50 * s, hy + 74 * s), (40, 46, 60), 24 * s); circ(im, (hx + 44 * s, hy + 60 * s), 25 * s, SILVER); circ(im, (hx + 44 * s, hy + 60 * s), 25 * s, GREY, 4 * s); circ(im, (x + 84 * s, y + 126 * s), 30 * s, mix(sk, WHITE, .1))
def oculos(im, x, y, s=1.0, t=0.0):
    line(im, (x - 160 * s, y), (x + 160 * s, y), INK, 30 * s); rrect(im, x - 136 * s, y - 62 * s, x + 136 * s, y + 62 * s, 34 * s, (232, 238, 248)); rrect(im, x - 112 * s, y - 42 * s, x + 112 * s, y + 42 * s, 26 * s, (20, 30, 60)); q = (t * .6) % 1; line(im, (x + lerp(-86, 60, q) * s, y - 32 * s), (x + lerp(-106, 40, q) * s, y + 32 * s), (90, 220, 255), 14 * s); rrect(im, x - 112 * s, y - 42 * s, x + 112 * s, y + 42 * s, 26 * s, (90, 220, 255), 6 * s)
def gota(im, x, y, s=1.0, c=CYAN): poly(im, [(x, y - 120 * s), (x + 40 * s, y - 44 * s), (x - 40 * s, y - 44 * s)], c); circ(im, (x, y), 60 * s, c); poly(im, [(x, y - 120 * s), (x + 56 * s, y - 18 * s), (x - 56 * s, y - 18 * s)], c); arc(im, (x, y), 40 * s, 40 * s, 110, 170, WHITE, 9 * s)
def violao(im, x, y, s=1.0, a=0, c=(196, 116, 52)):
    f = lambda p: xf(p, x, y, s, a); poly(im, f([(-9, -190), (9, -190), (9, -20), (-9, -20)]), BROWN); poly(im, f([(-16, -224), (16, -224), (13, -188), (-13, -188)]), INK); [circ(im, f([p])[0], r * s, c) for p, r in (((0, -20), 48), ((0, 48), 64), ((0, 14), 42))]; circ(im, f([(0, 2)])[0], 20 * s, INK); [line(im, *f([(d, -186), (d, 66)]), (240, 230, 210), 2) for d in (-5, 0, 5)]; line(im, *f([(-26, 68), (26, 68)]), INK, 8 * s)
def rabeca(im, x, y, s=1.0, a=0, arco_=0.0):
    f = lambda p: xf(p, x, y, s, a); c = (150, 74, 40); poly(im, f([(-6, -150), (6, -150), (6, -20), (-6, -20)]), INK); [circ(im, f([p])[0], r * s, c) for p, r in (((0, -14), 34), ((0, 40), 44), ((0, 12), 27))]; [line(im, *f([(d, -146), (d, 50)]), (240, 230, 210), 2) for d in (-3, 3)]; line(im, *f([(-14, 54), (14, 54)]), INK, 7 * s); line(im, *f([(-120 + arco_, 30), (110 + arco_, 2)]), (226, 200, 150), 6 * s)
def maraca(im, x, y, s=1.0, a=20): f = lambda p: xf(p, x, y, s, a); line(im, *f([(0, 0), (0, 110)]), BROWN, 13 * s); ell(im, f([(0, -34)])[0], 42 * s, 52 * s, (214, 146, 64), a); line(im, *f([(-38, -34), (38, -34)]), RED, 9 * s); [circ(im, f([(d, -58)])[0], 5 * s, INK) for d in (-16, 0, 16)]
def tambor(im, x, y, s=1.0): poly(im, [(x - 66 * s, y - 60 * s), (x + 66 * s, y - 60 * s), (x + 50 * s, y + 66 * s), (x - 50 * s, y + 66 * s)], (156, 84, 46)); [line(im, (x + d * s, y - 58 * s), (x + (d * .76 + 14) * s, y + 64 * s), (240, 220, 180), 4 * s) for d in (-52, -18, 18, 50)]; ell(im, (x, y - 60 * s), 66 * s, 20 * s, (244, 230, 204)); ell(im, (x, y + 66 * s), 50 * s, 12 * s, (110, 58, 32))
def vinil(im, x, y, r, t, c=RED): circ(im, (x, y), r, (20, 20, 26)); [circ(im, (x, y), r * q, (58, 58, 70), 2) for q in (.9, .78, .66, .54)]; circ(im, (x, y), r * .36, c); circ(im, (x, y), r * .06, WHITE); a = t * 3; [arc(im, (x, y), r * .8, r * .8, math.degrees(a) + d, math.degrees(a) + d + 34, (120, 120, 140), 5) for d in (0, 180)]
def som(im, x, y, s=1.0, t=0.0):
    rrect(im, x - 200 * s, y - 96 * s, x + 200 * s, y + 96 * s, 22 * s, (54, 60, 84)); rrect(im, x - 200 * s, y - 96 * s, x + 200 * s, y + 96 * s, 22 * s, SILVER, 5 * s); arc(im, (x, y - 96 * s), 120 * s, 52 * s, 180, 360, SILVER, 12 * s)
    for d in (-1, 1): q = 1 + .06 * math.sin(t * 9.6); circ(im, (x + 122 * d * s, y + 6 * s), 62 * s, INK); circ(im, (x + 122 * d * s, y + 6 * s), 46 * s * q, (112, 122, 150)); circ(im, (x + 122 * d * s, y + 6 * s), 18 * s * q, YELLOW)
    rrect(im, x - 44 * s, y - 50 * s, x + 44 * s, y + 6 * s, 6 * s, CYAN); [rrect(im, x + (-42 + 30 * k) * s, y + 30 * s, x + (-20 + 30 * k) * s, y + 50 * s, 3, YELLOW) for k in range(3)]
def cachimbo(im, x, y, s=1.0, t=0.0): smoke(im, x - 92 * s, y - 60 * s, 1.0 * s, t, (206, 214, 226), 8, 30); poly(im, xf([(-40, -4), (150, -46), (150, -30), (-40, 26)], x, y, s, 0), BROWN); poly(im, xf([(-130, -58), (-54, -58), (-44, 22), (-74, 44), (-112, 40), (-130, 10)], x, y, s, 0), (176, 92, 56)); ell(im, (x - 92 * s, y - 58 * s), 38 * s, 11 * s, (70, 34, 24)); line(im, *xf([(-126, -26), (-54, -26)], x, y, s, 0), (240, 220, 180), 6 * s)
def faixa(im, x, y, s, a, b, t=0.0): pts = [(x + d * s, y + 7 * s * math.sin(d * .012 + t * 3)) for d in np.linspace(-330, 330, 24)]; poly(im, [(p[0], p[1] - 62 * s) for p in pts] + [(p[0], p[1] + 62 * s) for p in pts[::-1]], RED); T(im, a, x, y, int(82 * s), WHITE, 'anton')
def jornal(im, x, y, s=1.0, c=RED, tit='NOTÍCIA'): rrect(im, x - 120 * s, y - 140 * s, x + 120 * s, y + 140 * s, 6, (244, 240, 230)); rrect(im, x - 104 * s, y - 126 * s, x + 104 * s, y - 80 * s, 3, c); T(im, tit, x, y - 104 * s, int(34 * s), WHITE, 'anton'); rrect(im, x - 104 * s, y - 64 * s, x - 4 * s, y + 24 * s, 2, (170, 176, 186)); [line(im, (x + 12 * s, y + (-56 + 22 * k) * s), (x + 102 * s, y + (-56 + 22 * k) * s), (150, 150, 156), 6 * s) for k in range(4)]; [line(im, (x - 102 * s, y + (48 + 22 * k) * s), (x + (102 - 60 * (k == 3)) * s, y + (48 + 22 * k) * s), (150, 150, 156), 6 * s) for k in range(4)]
def museu(im, x, y, s=1.0, c=(222, 214, 196)): poly(im, [(x - 190 * s, y - 170 * s), (x + 190 * s, y - 170 * s), (x, y - 270 * s)], c); rrect(im, x - 176 * s, y - 166 * s, x + 176 * s, y - 146 * s, 2, mix(c, INK, .2)); [rrect(im, x + (-160 + 73 * k) * s, y - 144 * s, x + (-128 + 73 * k) * s, y - 22 * s, 4, c) for k in range(5)]; rrect(im, x - 190 * s, y - 20 * s, x + 190 * s, y, 2, mix(c, INK, .15))
def trofeu(im, x, y, s=1.0, c=GOLD): [arc(im, (x + d * 66 * s, y - 70 * s), 40 * s, 44 * s, 0, 360, c, 12 * s) for d in (-1, 1)]; poly(im, [(x - 76 * s, y - 130 * s), (x + 76 * s, y - 130 * s), (x + 58 * s, y - 40 * s), (x + 16 * s, y), (x - 16 * s, y), (x - 58 * s, y - 40 * s)], c); rrect(im, x - 12 * s, y - 4 * s, x + 12 * s, y + 50 * s, 2, mix(c, INK, .2)); rrect(im, x - 62 * s, y + 48 * s, x + 62 * s, y + 84 * s, 6, BROWN)
def escudo(im, x, y, s=1.0, c=GREEN): p = [(-120, -130), (0, -160), (120, -130), (116, 20), (70, 110), (0, 160), (-70, 110), (-116, 20)]; poly(im, xf(p, x, y, s, 0), mix(c, INK, .35)); poly(im, xf(p, x, y, s, 0), c, 14 * s)
def corpo(im, x, y, s=1.0, lean=0.0, c=ORANGE, skin=SKINS[1], t=0.0, coc=True, passo=0.0):
    """figura inteira que se inclina (lean em graus) para dançar e esquivar"""
    hip = (x, y - 100 * s); f = lambda px, py: xf([(px, py)], hip[0], hip[1], s, lean)[0]; [pline(im, [hip, (x + (d * 26 + 10 * passo) * s, y - 52 * s), (x + (d * 34 - 6 * passo) * s, y)], skin, 20 * s) for d in (-1, 1)]; sh = f(0, -92); neck = f(0, -110); hd = f(0, -140)
    for d in (-1, 1): e = f(d * 58, -58 - 20 * passo * d); h = f(d * 84, -96 - 24 * passo * d); pline(im, [f(d * 26, -88), e, h], skin, 15 * s)
    poly(im, [f(-34, -98), f(34, -98), f(26, 8), f(-26, 8)], c); poly(im, [(hip[0] - 30 * s, hip[1] - 8 * s), (hip[0] + 30 * s, hip[1] - 8 * s), (hip[0] + 38 * s, hip[1] + 40 * s), (hip[0] - 38 * s, hip[1] + 40 * s)], (232, 214, 178)); line(im, sh, neck, skin, 16 * s)
    if coc: cocar(im, hd[0], hd[1] - 4 * s, .66 * s)
    circ(im, hd, 26 * s, skin); arc(im, (hd[0], hd[1] - 4 * s), 25 * s, 22 * s, 180, 360, (24, 18, 20), 9 * s); line(im, (hd[0] - 18 * s, hd[1] + 6 * s), (hd[0] + 18 * s, hd[1] + 6 * s), (190, 34, 40), 4 * s)
def estrelas_(im, t, n=90, y1=H, seed=3):
    r = np.random.RandomState(seed)
    for k in range(n): a, b, c = r.rand(3); circ(im, (a * im.shape[1], b * y1), 1.2 + 2.6 * c * (.6 + .4 * math.sin(t * 2 + k)), mix((90, 100, 140), WHITE, c))
def nave(im, x, y, s=1.0, t=0.0): ell(im, (x, y), 130 * s, 34 * s, (150, 160, 200)); poly(im, [(x + 64 * s * math.cos(a), y - 10 * s - 62 * s * math.sin(a)) for a in np.linspace(0, math.pi, 18)], (120, 220, 250)); [circ(im, (x + d * s, y + 6 * s), 9 * s, YELLOW if (t * 3 + i) % 3 > 1 else RED) for i, d in enumerate((-84, -42, 0, 42, 84))]
# ---------------- objetos novos (Medeia / teatro e Grécia Antiga) ----------------
MARM = (222, 218, 210)
def busto(im, x, y, s=1.0, c=PURPLE, skin=SKINS[1], cab='longo', mood='neutro', t=0.0, faixa_=GOLD, hc=None):
    """personagem grego (original): cab = longo|curto|barba|rei|velho|veu|lenco|crianca ; mood = neutro|triste|raiva|medo|riso|fala"""
    hx, hy = x, y - 96 * s; hc = hc or {'velho': (206, 206, 210), 'rei': (120, 112, 110), 'veu': (196, 146, 72)}.get(cab, (34, 24, 26)); dk = mix(skin, INK, .3)
    if cab == 'longo': rrect(im, hx - 92 * s, hy - 60 * s, hx + 92 * s, hy + 150 * s, 60 * s, hc); [circ(im, (hx + d * (84 + 5 * math.sin(t * 1.5 + k)) * s, hy + (-30 + 44 * k) * s), 26 * s, hc) for d in (-1, 1) for k in range(5)]
    if cab == 'veu': rrect(im, hx - 96 * s, hy - 78 * s, hx + 96 * s, hy + 190 * s, 70 * s, (244, 240, 232))
    if cab == 'lenco': rrect(im, hx - 84 * s, hy - 84 * s, hx + 84 * s, hy + 110 * s, 70 * s, faixa_)
    poly(im, [(x - 36 * s, y - 20 * s), (x + 36 * s, y - 20 * s), (x + 70 * s, y + 8 * s), (x + 146 * s, y + 34 * s), (x + 182 * s, y + 90 * s), (x + 192 * s, y + 190 * s), (x - 192 * s, y + 190 * s), (x - 182 * s, y + 90 * s), (x - 146 * s, y + 34 * s), (x - 70 * s, y + 8 * s)], c)
    poly(im, [(x - 146 * s, y + 34 * s), (x - 70 * s, y + 8 * s), (x + 150 * s, y + 190 * s), (x + 20 * s, y + 190 * s)], mix(c, WHITE, .16)); [line(im, (x + (-128 + 34 * k) * s, y + (34 + 4 * k) * s), (x + (24 + 40 * k) * s, y + 188 * s), mix(c, INK, .28), 3 * s) for k in range(3)]
    poly(im, [(x - 54 * s, y + 0 * s), (x + 54 * s, y + 0 * s), (x, y + 52 * s)], skin); rrect(im, x - 32 * s, y - 56 * s, x + 32 * s, y + 18 * s, 10 * s, mix(skin, INK, .18)); circ(im, (x - 108 * s, y + 32 * s), 17 * s, faixa_)
    ell(im, (hx, hy), 64 * s, 78 * s, skin)
    if cab in ('barba', 'rei', 'velho'):
        poly(im, [(hx + 66 * s * math.cos(a), hy + 12 * s + (96 if cab != 'barba' else 74) * s * math.sin(a)) for a in np.linspace(0, math.pi, 20)] + [(hx - 50 * s, hy + 20 * s), (hx, hy + 30 * s), (hx + 50 * s, hy + 20 * s)], hc)
    if cab not in ('lenco',):
        arc(im, (hx, hy - 28 * s), 62 * s, 48 * s, 180, 360, hc, 30 * s); [circ(im, (hx + 66 * s * math.cos(a), hy - 32 * s + 52 * s * math.sin(a)), 19 * s, hc) for a in np.linspace(math.pi, 2 * math.pi, 9)] if cab != 'veu' else None
    if cab == 'lenco': arc(im, (hx, hy - 14 * s), 62 * s, 66 * s, 180, 360, faixa_, 24 * s)
    if cab in ('longo', 'veu'): arc(im, (hx, hy - 24 * s), 62 * s, 40 * s, 196, 344, faixa_, 9 * s); circ(im, (hx, hy - 64 * s), 9 * s, RED)
    if cab == 'rei' or (cab == 'velho' and faixa_ == GOLD): coroa(im, hx, hy - 66 * s, .72 * s)
    bl = 1 if (t % 3.9) > .12 else .15; bi, bo = {'raiva': (8, -10), 'triste': (-10, 6), 'medo': (-12, -4), 'riso': (-3, -3), 'fala': (-3, -4)}.get(mood, (0, 0)); ew = 1.25 if mood == 'medo' else 1
    for d in (-1, 1):
        ell(im, (hx + d * 27 * s, hy - 2 * s), 13 * s, 8.5 * s * bl * ew, WHITE); circ(im, (hx + d * 27 * s, hy - 1 * s), 6 * s * max(.3, bl), INK); line(im, (hx + d * 13 * s, hy + (-22 + bi) * s), (hx + d * 43 * s, hy + (-22 + bo) * s), mix(hc, INK, .3), 7 * s)
    line(im, (hx, hy + 2 * s), (hx - 7 * s, hy + 22 * s), dk, 4 * s); mc = (150, 58, 58); my = hy + 42 * s
    if mood == 'riso': arc(im, (hx, my - 8 * s), 21 * s, 13 * s, 10, 170, mc, 6 * s)
    elif mood in ('triste', 'raiva'): arc(im, (hx, my + 10 * s), 20 * s, 12 * s, 195, 345, mc, 6 * s)
    elif mood == 'medo': ell(im, (hx, my), 11 * s, 14 * s, (90, 30, 34))
    elif mood == 'fala': ell(im, (hx, my), 15 * s, (4 + 9 * abs(math.sin(t * 7))) * s, (90, 30, 34))
    else: line(im, (hx - 16 * s, my), (hx + 16 * s, my), mc, 6 * s)
    if mood == 'triste': q = (t * .5) % 1; circ(im, (hx + 30 * s, hy + (14 + 60 * q) * s), 7 * s * (1 - q * .5), CYAN)
def medeia(im, x, y, s=1.0, mood='neutro', t=0.0, c=(132, 44, 120)): busto(im, x, y, s, c, SKINS[1], 'longo', mood, t)
def jasao(im, x, y, s=1.0, mood='neutro', t=0.0): busto(im, x, y, s, (44, 104, 170), SKINS[3], 'barba', mood, t, SILVER, (96, 60, 36))
def creonte(im, x, y, s=1.0, mood='neutro', t=0.0): busto(im, x, y, s, (168, 44, 48), SKINS[3], 'rei', mood, t)
def egeu(im, x, y, s=1.0, mood='neutro', t=0.0): busto(im, x, y, s, (48, 128, 88), SKINS[1], 'velho', mood, t)
def princesa(im, x, y, s=1.0, mood='riso', t=0.0): busto(im, x, y, s, (226, 178, 190), SKINS[3], 'veu', mood, t)
def ama(im, x, y, s=1.0, mood='medo', t=0.0): busto(im, x, y, s, (112, 104, 118), SKINS[3], 'lenco', mood, t, (170, 150, 130))
def marmore(im, x, y, s=1.0, cab='velho', mood='neutro'):
    busto(im, x, y, s, MARM, (236, 232, 224), cab, mood, 1.0, (196, 190, 180), (206, 200, 190)); rrect(im, x - 110 * s, y + 188 * s, x + 110 * s, y + 220 * s, 4, (180, 174, 166)); rrect(im, x - 140 * s, y + 218 * s, x + 140 * s, y + 250 * s, 4, (158, 152, 146))
def criancas(im, x, y, s=1.0, t=0.0, presentes=False):
    for d, h, c in ((-1, 1.0, ORANGE), (1, .86, CYAN)):
        q = x + d * 62 * s; rrect(im, q - 34 * s * h, y - 100 * s * h, q + 34 * s * h, y, 18 * s, c); [rrect(im, q + e * 15 * s - 8 * s, y - 6 * s, q + e * 15 * s + 8 * s, y + 34 * s, 6 * s, SKINS[1]) for e in (-1, 1)]; circ(im, (q, y - 132 * s * h), 37 * s, (34, 24, 26)); circ(im, (q, y - 124 * s * h), 32 * s, SKINS[1]); [circ(im, (q + e * 11 * s, y - 126 * s * h), 4 * s, INK) for e in (-1, 1)]; line(im, (q - 7 * s, y - 109 * s * h), (q + 7 * s, y - 109 * s * h), (150, 58, 58), 4 * s)
    if presentes: rrect(im, x - 112 * s, y - 70 * s, x - 30 * s, y - 20 * s, 6, (240, 232, 250)); line(im, (x - 71 * s, y - 70 * s), (x - 71 * s, y - 20 * s), RED, 8 * s); coroa(im, x + 66 * s, y - 34 * s, .55 * s)
def coroa(im, x, y, s=1.0, c=GOLD):
    poly(im, xf([(-74, 20), (-86, -44), (-44, -14), (0, -66), (44, -14), (86, -44), (74, 20)], x, y, s, 0), c); rrect(im, x - 76 * s, y + 10 * s, x + 76 * s, y + 30 * s, 5 * s, mix(c, INK, .2)); [circ(im, (x + d * s, y + e * s), 9 * s, k) for d, e, k in ((-86, -48, RED), (0, -72, CYAN), (86, -48, RED))]
def manto(im, x, y, s=1.0, t=0.0, c=(238, 224, 248)):
    w_ = 8 * math.sin(t * 1.8) * s; poly(im, [(x - 60 * s, y - 130 * s), (x + 60 * s, y - 130 * s), (x + 110 * s + w_, y + 130 * s), (x + 50 * s + w_, y + 112 * s), (x + w_, y + 134 * s), (x - 50 * s + w_, y + 112 * s), (x - 110 * s + w_, y + 130 * s)], c); [line(im, (x + d * .5 * s, y - 126 * s), (x + d * s + w_, y + 112 * s), mix(c, PURPLE, .35), 4 * s) for d in (-70, -25, 25, 70)]; line(im, (x - 62 * s, y - 128 * s), (x + 62 * s, y - 128 * s), GOLD, 11 * s)
def veneno(im, x, y, s=1.0, t=0.0, c=(120, 220, 90)):
    poly(im, xf([(-20, -90), (20, -90), (20, -44), (62, 50), (46, 76), (-46, 76), (-62, 50), (-20, -44)], x, y, s, 0), (190, 214, 220)); poly(im, xf([(-36, -8), (36, -8), (58, 50), (44, 70), (-44, 70), (-58, 50)], x, y, s, 0), c); rrect(im, x - 26 * s, y - 110 * s, x + 26 * s, y - 86 * s, 5, BROWN); [circ(im, (x + 26 * s * math.sin(k * 2.2), y + (50 - 60 * ((t * .6 + k / 5) % 1)) * s), 6 * s, WHITE) for k in range(5)]
def _cr(im, x0, x1, y, n, r, c): [circ(im, (lerp(x0, x1, k / (n - 1)), y), r, c) for k in range(n)]
def mascara(im, x, y, s=1.0, c=ORANGE, k=1, t=0.0):
    """máscara de teatro original; k = 0 comédia (sorriso), 1 abandonada, 2 mulher, 3 estrangeira, 4 estrategista, 5 mãe, 6 neta do Sol"""
    hc = mix(c, INK, .62); dk = mix(c, INK, .8)
    if k == 6: [poly(im, xf([(-15, -165), (15, -165), (0, -238)], x, y, s, 24 * j + 6 * math.sin(t)), YELLOW) for j in range(15)]
    [circ(im, (x + 126 * s * math.cos(a), y + 10 * s + 160 * s * math.sin(a)), 34 * s, hc) for a in np.linspace(math.radians(160), math.radians(380), 14)]
    F = [(x + 118 * s * (1 - .2 * max(0, math.sin(a)) ** 2) * math.cos(a), y + 152 * s * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48)]; poly(im, F, c); layer(im, .16, lambda v: poly(v, [p for p in F if p[0] >= x] + [(x, y - 152 * s)], INK) if k != 5 else None)
    if k == 5: R_ = [p for p in F if p[0] >= x - 1]; R_.sort(key=lambda p: p[1]); poly(im, [(x, y - 152 * s)] + R_ + [(x, y + 152 * s)], RED)
    [circ(im, (x + 92 * s * math.cos(a), y - 60 * s + 88 * s * math.sin(a)), 24 * s, hc) for a in np.linspace(math.pi, 2 * math.pi, 9)]
    if k == 3: [poly(im, [(x + (d - 24) * s, y - (100 + 14 * (1 - abs(d) / 84)) * s), (x + (d + 24) * s, y - (100 + 14 * (1 - abs(d) / 84)) * s), (x + d * s, y - (176 + 34 * (1 - abs(d) / 84)) * s)], RED if j % 2 else CYAN) for j, d in enumerate((-84, -42, 0, 42, 84))]; arc(im, (x, y - 60 * s), 116 * s, 52 * s, 190, 350, GOLD, 26 * s); [circ(im, (x + d * s, y - 108 * s), 8 * s, RED) for d in (-40, 0, 40)]; [circ(im, (x + d * 122 * s, y + 62 * s), 26 * s, GOLD, 9 * s) for d in (-1, 1)]
    sl = {0: 9, 1: 16, 2: 4, 3: 8, 4: -16, 5: 14, 6: -8}[k]
    for d in (-1, 1):
        z = -14 if k == 5 and d > 0 else sl; ey = 11 if k == 4 else 18; ell(im, (x + d * 47 * s, y - 24 * s), 31 * s, ey * s, dk, d * z); line(im, *xf([(-36, 0), (36, 0)], x + d * 47 * s, y - 60 * s, s, d * z * 1.3), dk, 11 * s)
    line(im, (x, y - 14 * s), (x, y + 30 * s), dk, 7 * s); my = y + 82 * s
    if k == 0: poly(im, [(x + 54 * s * math.cos(a), my - 12 * s + 46 * s * math.sin(a)) for a in np.linspace(0, math.pi, 18)] + [(x - 30 * s, my - 2 * s), (x, my + 4 * s), (x + 30 * s, my - 2 * s)], dk)
    elif k == 4: poly(im, [(x - 42 * s, my - 8 * s), (x, my + 4 * s), (x + 50 * s, my - 24 * s), (x + 36 * s, my + 14 * s), (x, my + 26 * s), (x - 30 * s, my + 12 * s)], dk)
    elif k in (2, 6): ell(im, (x, my), 40 * s, (18 + 9 * abs(math.sin(t * 4))) * s, dk)
    else: poly(im, [(x + 50 * s * math.cos(a), my + 24 * s + 50 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)] + [(x + 32 * s, my + 26 * s), (x, my + 8 * s), (x - 32 * s, my + 26 * s)], dk)
    if k in (1, 5): q = (t * .4) % 1; circ(im, (x - 50 * s, y + (8 + 84 * q) * s), 11 * s, CYAN)
def coluna(im, x, y, h, w=54, c=MARM):
    rrect(im, x - w / 2, y - h, x + w / 2, y, 2, c); [line(im, (x + d * w, y - h + 10), (x + d * w, y - 12), mix(c, INK, .22), 4) for d in (-.28, 0, .28)]; rrect(im, x - w * .8, y - h - 18, x + w * .8, y - h + 8, 4, mix(c, WHITE, .3)); rrect(im, x - w * .75, y - 14, x + w * .75, y + 6, 4, mix(c, INK, .1))
def templo(im, x, y, s=1.0, c=MARM, n=6):
    [rrect(im, x - (250 + 18 * k) * s, y - (36 - 12 * k) * s, x + (250 + 18 * k) * s, y - (22 - 12 * k) * s, 2, mix(c, INK, .1 + .1 * k)) for k in range(3)]; bgr = mix(c, INK, .65); rrect(im, x - 226 * s, y - 236 * s, x + 226 * s, y - 34 * s, 0, bgr); [coluna(im, x + (-212 + 424 * k / (n - 1)) * s, y - 40 * s, 176 * s, 38 * s, c) for k in range(n)]; rrect(im, x - 246 * s, y - 262 * s, x + 246 * s, y - 230 * s, 2, mix(c, INK, .06)); poly(im, [(x - 262 * s, y - 262 * s), (x + 262 * s, y - 262 * s), (x, y - 352 * s)], c); poly(im, [(x - 180 * s, y - 274 * s), (x + 180 * s, y - 274 * s), (x, y - 334 * s)], mix(c, INK, .25))
def palco_grego(im, u=0.0, y=700, porta=0.0, ceu=((40, 24, 62), (196, 92, 58))):
    """cena de teatro ao ar livre: fachada (skené), porta, orquestra"""
    g = np.linspace(0, 1, H)[:, None, None]; im[:] = np.repeat((np.array(ceu[0]) * (1 - g) + np.array(ceu[1]) * g).astype(np.uint8), W, 1); poly(im, [(0, 520), (300, 400), (620, 500), (1000, 380), (1420, 500), (1700, 410), (W, 500), (W, H), (0, H)], (76, 44, 62)); c = (214, 184, 146)
    rrect(im, 330, y - 330, 1590, y, 2, mix(c, INK, .22)); [coluna(im, 380 + 193 * k, y, 320, 48, c) for k in range(7) if k != 3]; rrect(im, 300, y - 366, 1620, y - 326, 2, c); rrect(im, 850, y - 270, 1070, y, 2, (40, 22, 26)); o = 100 * porta; [rrect(im, 960 + (d * 55 - 53 + d * o * .9), y - 262, 960 + (d * 55 + 53 + d * o * .9), y, 2, (112, 64, 40)) for d in (-1, 1)]
    bgfill_ = (150, 104, 78); cv2.rectangle(im, (0, y), (W, H), bgfill_, -1); ell(im, (960, y + 150), 820, 120, (190, 142, 104)); ell(im, (960, y + 150), 790, 106, (176, 126, 92))
def mulher_coro(im, x, y, s, c, t=0.0, k=0, mood='fala'): busto(im, x, y, s, c, SKINS[[3, 1, 4][k % 3]], 'lenco', mood, t + k * .4, mix(c, WHITE, .4))
def argo(im, x, y, s=1.0, t=0.0):
    b = 8 * math.sin(t * 1.6) * s; y += b; line(im, (x, y - 10 * s), (x, y - 270 * s), (92, 58, 36), 13 * s); f = 14 * math.sin(t * 1.4) * s; poly(im, [(x - 140 * s, y - 250 * s), (x + 140 * s, y - 250 * s), (x + 156 * s + f, y - 160 * s), (x + 134 * s, y - 70 * s), (x - 134 * s, y - 70 * s), (x - 118 * s + f, y - 160 * s)], (240, 226, 196)); [poly(im, [(x + d * s, y - 249 * s), (x + (d + 34) * s, y - 249 * s), (x + (d + 40) * s + f * .8, y - 160 * s), (x + (d + 34) * s, y - 71 * s), (x + d * s, y - 71 * s), (x + (d + 6) * s + f * .8, y - 160 * s)], RED) for d in (-96, -17, 62)]; line(im, (x - 150 * s, y - 252 * s), (x + 150 * s, y - 252 * s), (92, 58, 36), 11 * s)
    poly(im, [(x - 250 * s, y - 84 * s), (x - 210 * s, y - 20 * s), (x + 190 * s, y - 20 * s), (x + 262 * s, y - 110 * s), (x + 250 * s, y - 20 * s), (x + 190 * s, y + 54 * s), (x - 180 * s, y + 54 * s), (x - 236 * s, y + 6 * s)], (128, 76, 44)); line(im, (x - 214 * s, y - 4 * s), (x + 226 * s, y - 4 * s), GOLD, 7 * s); ell(im, (x + 206 * s, y + 6 * s), 17 * s, 11 * s, WHITE); circ(im, (x + 209 * s, y + 6 * s), 6 * s, INK); [line(im, (x + (-150 + 52 * k) * s, y + 14 * s), (x + (-182 + 52 * k + 20 * math.sin(t * 2.4)) * s, y + 96 * s), (196, 150, 100), 7 * s) for k in range(6)]
def velocino(im, x, y, s=1.0, t=0.0):
    aura(im, x, y, 150 * s, YELLOW, t, .6); [circ(im, (x + 84 * s * a, y + 58 * s * b), 34 * s, mix(GOLD, YELLOW, (k % 3) / 2.4)) for k, (a, b) in enumerate(((-1, 0), (-.7, -.8), (0, -1), (.7, -.8), (1, 0), (.7, .8), (0, 1), (-.7, .8), (0, 0), (-.4, .2), (.45, -.1)))]; circ(im, (x, y - 92 * s), 34 * s, (244, 220, 150)); [arc(im, (x + d * 42 * s, y - 96 * s), 26 * s, 26 * s, 0, 300, (176, 120, 40), 11 * s) for d in (-1, 1)]; [circ(im, (x + d * 11 * s, y - 94 * s), 4 * s, INK) for d in (-1, 1)]
def uvas(im, x, y, s=1.0, c=(130, 60, 160)): [circ(im, (x + (d - (4 - r) / 2) * 40 * s + 0 * r, y + r * 34 * s), 21 * s, mix(c, WHITE, .12 * ((r + d) % 3))) for r in range(5) for d in range(5 - r)]; line(im, (x, y - 14 * s), (x + 8 * s, y - 62 * s), BROWN, 8 * s); ell(im, (x + 44 * s, y - 50 * s), 42 * s, 22 * s, LEAF, -18)
def pergaminho(im, x, y, s=1.0, c=(240, 224, 186)): rrect(im, x - 70 * s, y - 90 * s, x + 70 * s, y + 90 * s, 4, c); [rrect(im, x - 84 * s, y + d * 90 * s - 13 * s, x + 84 * s, y + d * 90 * s + 13 * s, 12 * s, mix(c, BROWN, .4)) for d in (-1, 1)]; [line(im, (x - 48 * s, y + (-56 + 26 * k) * s), (x + (48 - 26 * (k % 3 == 2)) * s, y + (-56 + 26 * k) * s), (150, 118, 84), 6 * s) for k in range(5)]
def carro_sol(im, x, y, s=1.0, t=0.0, passag=True):
    y += 9 * math.sin(t * 1.7) * s; sun(im, x, y - 96 * s, 190 * s, t, (255, 176, 54)); 
    if passag: medeia(im, x - 4 * s, y - 84 * s, .74 * s, 'neutro', t)
    poly(im, [(x - 176 * s, y - 30 * s), (x + 150 * s, y - 30 * s), (x + 196 * s, y - 116 * s), (x + 214 * s, y - 104 * s), (x + 176 * s, y + 70 * s), (x - 130 * s, y + 70 * s)], GOLD); line(im, (x - 158 * s, y + 2 * s), (x + 176 * s, y + 2 * s), RED, 9 * s); [poly(im, xf([(0, -26), (22, 0), (0, 26), (-22, 0)], x + d * s, y + 36 * s, .8 * s, 0), RED) for d in (-84, 0, 84)]
    circ(im, (x, y + 84 * s), 70 * s, mix(GOLD, INK, .35), 15 * s); [line(im, (x + 62 * s * math.cos(a + t), y + 84 * s + 62 * s * math.sin(a + t)), (x - 62 * s * math.cos(a + t), y + 84 * s - 62 * s * math.sin(a + t)), mix(GOLD, INK, .35), 8 * s) for a in (0, 1.047, 2.094)]
    [pline(im, [(x - (200 + 60 * k) * s, y + (30 + 40 * k) * s), (x - (300 + 70 * k + 20 * math.sin(t * 5 + k)) * s, y + (40 + 40 * k) * s)], ORANGE, 9 * s) for k in range(3)]
def guindaste(im, x, y, s=1.0, ang=0.0, fn=None):
    poly(im, [(x - 80 * s, y), (x + 80 * s, y), (x + 20 * s, y - 420 * s), (x - 20 * s, y - 420 * s)], (132, 86, 52)); [line(im, (x - (70 - 13 * k) * s, y - 80 * k * s), (x + (57 - 13 * k) * s, y - 80 * (k + 1) * s), mix(BROWN, INK, .3), 8 * s) for k in range(4)]; p = (x, y - 420 * s); a = math.radians(-26 + ang); e = (p[0] + 460 * s * math.cos(a), p[1] + 460 * s * math.sin(a)); b = (p[0] - 170 * s * math.cos(a), p[1] - 170 * s * math.sin(a)); line(im, b, e, (160, 106, 62), 24 * s); circ(im, p, 24 * s, SILVER); rrect(im, b[0] - 40 * s, b[1] - 10 * s, b[0] + 40 * s, b[1] + 80 * s, 6, GREY); q = (e[0], e[1] + 150 * s); line(im, e, q, (236, 220, 180), 6 * s)
    if fn: fn(*q)
def coracao(im, x, y, s=1.0, c=RED, partido=False):
    [poly(im, [(x + d * (g + a * s), y + b * s) for a, b in ((0, -30), (18, -58), (50, -66), (80, -40), (76, 0), (46, 40), (0, 82))], c) for d in (-1, 1) for g in ((12 if partido else 0),)]
    if partido: pline(im, [(x, y - 44 * s), (x - 14 * s, y - 14 * s), (x + 12 * s, y + 16 * s), (x - 8 * s, y + 46 * s), (x, y + 84 * s)], BG, 12 * s)
def espada(im, x, y, s=1.0, a=0): poly(im, xf([(-13, -170), (0, -200), (13, -170), (13, 40), (-13, 40)], x, y, s, a), SILVER); line(im, *xf([(0, -170), (0, 36)], x, y, s, a), GREY, 4 * s); poly(im, xf([(-56, 40), (56, 40), (56, 58), (-56, 58)], x, y, s, a), GOLD); poly(im, xf([(-11, 58), (11, 58), (11, 116), (-11, 116)], x, y, s, a), BROWN); circ(im, xf([(0, 126)], x, y, s, a)[0], 16 * s, GOLD)
def hoplo(im, x, y, s=1.0, c=ORANGE): line(im, (x + 70 * s, y - 180 * s), (x + 70 * s, y + 130 * s), BROWN, 9 * s); poly(im, [(x + 70 * s, y - 226 * s), (x + 86 * s, y - 176 * s), (x + 54 * s, y - 176 * s)], SILVER); circ(im, (x, y), 92 * s, GOLD); circ(im, (x, y), 78 * s, c); poly(im, xf([(0, -46), (44, 38), (24, 38), (0, -10), (-24, 38), (-44, 38)], x, y, s, 0), WHITE)
def berco(im, x, y, s=1.0, t=0.0): a = 5 * math.sin(t * 2); poly(im, xf([(-100, -30), (100, -30), (76, 44), (-76, 44)], x, y, s, a), (150, 96, 56)); ell(im, xf([(-34, -42)], x, y, s, a)[0], 32 * s, 30 * s, SKINS[1]); poly(im, xf([(-10, -56), (84, -36), (84, -20), (-14, -20)], x, y, s, a), CYAN); arc(im, (x, y - 10 * s), 110 * s, 74 * s, 30, 150, BROWN, 12 * s)
def ampulheta(im, x, y, s=1.0, q=.5): [rrect(im, x - 76 * s, y + d * 124 * s - 12 * s, x + 76 * s, y + d * 124 * s + 12 * s, 6, GOLD) for d in (-1, 1)]; poly(im, [(x - 58 * s, y - 112 * s), (x + 58 * s, y - 112 * s), (x + 8 * s, y), (x + 58 * s, y + 112 * s), (x - 58 * s, y + 112 * s), (x - 8 * s, y)], (206, 226, 240)); z = 1 - q; poly(im, [(x - 50 * s * z, y - 104 * s * z), (x + 50 * s * z, y - 104 * s * z), (x, y)], ORANGE); poly(im, [(x - 52 * s, y + 108 * s), (x + 52 * s, y + 108 * s), (x, y + (108 - 88 * q) * s)], ORANGE); line(im, (x, y), (x, y + 104 * s), ORANGE, 4 * s)
def moedas(im, x, y, s=1.0, n=7): [(ell(im, (x + 60 * s * c, y - 15 * k * s), 38 * s, 14 * s, mix(GOLD, INK, .25)), ell(im, (x + 60 * s * c, y - (15 * k + 5) * s), 38 * s, 14 * s, GOLD)) for c in (-1, 0, 1) for k in range(max(1, n - 2 * abs(c)))]
@lru_cache(4)
def _medmap(clon, clat, k):
    im = np.zeros((H, W, 3), np.uint8); im[:] = (28, 66, 104)
    for r in json.load(open('land.json')):
        a = np.array(r, np.float32)
        if a[:, 0].max() < clon - 30 or a[:, 0].min() > clon + 30 or a[:, 1].max() < clat - 16 or a[:, 1].min() > clat + 16: continue
        p = np.stack([W / 2 + (a[:, 0] - clon) * k, H / 2 - 40 - (a[:, 1] - clat) * k * 1.28], 1); p = np.clip(np.round(p * SF), -4e8, 4e8).astype(np.int32); cv2.fillPoly(im, [p], (196, 156, 104), AA, SH); cv2.polylines(im, [p], True, (120, 82, 54), 4, AA, SH)
    return im
def mpt(lon, lat, clon, clat, k): return (W / 2 + (lon - clon) * k, H / 2 - 40 - (lat - clat) * k * 1.28)
def medmap(im, clon, clat, k): im[:] = _medmap(clon, clat, k)
def nome(im, s, x, y, size=54, c=WHITE, a=1.0, anchor='c'): T(im, s, x, y, size, c, 'anton', a, anchor, 1.0, 5)
# ---------------- objetos novos (A Pena e a Lei: mamulengo e sertão) ----------------
def flor(im, x, y, r, c, a=0.0):
    for k in range(5): q = a + k * 1.2566; ell(im, (x + r * .58 * math.cos(q), y + r * .58 * math.sin(q)), r * .46, r * .34, c, math.degrees(q))
    circ(im, (x, y), r * .24, (255, 226, 130))
MAMU = {  # cor, pele, cabelo/chapéu, bigode, largura
 'cheiroso': ((120, 60, 170), SKINS[1], 'cartola', 1, 1.0), 'cheirosa': ((228, 70, 140), SKINS[3], 'longo', 0, .94), 'benedito': ((214, 52, 48), SKINS[0], 'bone', 0, .96), 'vicentao': ((226, 214, 190), SKINS[3], 'couro', 2, 1.22),
 'rosinha': ((112, 128, 70), SKINS[1], 'quepe', 1, 1.05), 'marieta': ((40, 140, 190), SKINS[4], 'longo', 0, .92), 'pedro': ((52, 150, 96), SKINS[1], 'bone', 0, 1.0), 'padre': ((34, 30, 38), SKINS[3], 'padre', 0, 1.0),
 'joaquim': ((206, 176, 126), SKINS[4], 'palha', 0, .8), 'mateus': ((226, 126, 50), SKINS[4], 'palha', 0, .95), 'joao': ((150, 92, 54), SKINS[1], 'couro', 1, .95), 'cristo': ((248, 244, 236), SKINS[1], 'cartola', 1, 1.0), 'eu': ((120, 112, 150), (150, 140, 170), 'nada', 0, 1.0)}
def mam(im, x, y, s=1.0, who='benedito', q=0.0, t=0.0, mood='neutro', halo=False):
    """q = 0 boneco de mamulengo (luva, mãos de pau, gestos duros) .. .5 meio-termo .. 1 gente"""
    c, sk, hat, big, wd = MAMU[who]; sd = sum(map(ord, who)) % 7; p = 1 - q
    if p > .3: k = math.floor((t + sd * .13) * 5); jx = [0, 9, -7, 6, -9][k % 5] * p; jr = [0, 8, -6, 4, -8, 5][k % 6] * p; x += jx * s
    else: jr = 1.5 * math.sin(t * 1.4 + sd)
    y += 3 * math.sin(t * 1.6 + sd) * s * q; hx = x + math.sin(math.radians(jr)) * 90 * s; hy = y - 96 * s; dk = mix(sk, INK, .32); w_ = wd * s; hc = (36, 26, 28) if hat != 'padre' else (150, 146, 150)
    if halo: [layer(im, .16, lambda v, k=k: circ(v, (hx, hy), (120 + 28 * k) * s, (255, 236, 160))) for k in range(3)]; circ(im, (hx, hy - 8 * s), 124 * s, GOLD, 9 * s)
    if hat == 'longo': rrect(im, hx - 86 * s, hy - 66 * s, hx + 86 * s, hy + (96 + 30 * q) * s, 56 * s, hc)
    sh = lerp(74, 150, q) * w_; sb = lerp(150, 186, q) * w_; ys = lerp(-8, 22, q)
    for d in (-1, 1):      # bracos
        a = p * (.55 + .45 * abs(math.sin(math.floor(t * 5 + d + sd) * 1.7))); hd = (x + d * (sb + 34 * s * a), y + lerp(150, -40, a) * s); el = (x + d * (sh + 26 * s), y + lerp(96, 50, a) * s); pline(im, [(x + d * sh * .82, y + (ys + 26) * s), el, hd], mix(c, INK, .18), lerp(50, 40, p) * s); circ(im, hd, 23 * s, sk)
        if p > .6: [line(im, hd, (hd[0] + (j * 11) * s, hd[1] - 32 * s), sk, 9 * s) for j in (-1, 0, 1)]
    body = [(x - 34 * s, y - 24 * s), (x + 34 * s, y - 24 * s), (x + sh, y + ys * s), (x + sb, y + 190 * s), (x - sb, y + 190 * s), (x - sh, y + ys * s)]; poly(im, body, c)
    if who == 'padre': rrect(im, x - 24 * s, y - 22 * s, x + 24 * s, y - 2 * s, 5 * s, WHITE); line(im, (x, y + 40 * s), (x, y + 110 * s), GOLD, 9 * s); line(im, (x - 22 * s, y + 62 * s), (x + 22 * s, y + 62 * s), GOLD, 9 * s)
    elif who == 'rosinha': [circ(im, (x, y + (30 + 44 * k) * s), 7 * s, GOLD) for k in range(4)]; star5(im, x - 62 * w_, y + 58 * s, 26 * s, GOLD)
    elif who == 'cristo': poly(im, [(x - sh, y + ys * s), (x - sh * .3, y + (ys - 14) * s), (x + sb * .8, y + 190 * s), (x + sb * .15, y + 190 * s)], (206, 50, 56))
    elif who in ('cheirosa', 'marieta'): [flor(im, x + dx * w_, y + dy * s, 27 * s, [YELLOW, WHITE, (255, 170, 190)][k % 3], k) for k, (dx, dy) in enumerate(((-70, 62), (0, 96), (74, 58), (-96, 146), (56, 156)))]
    elif who == 'vicentao': poly(im, [(x - 24 * s, y - 22 * s), (x + 24 * s, y - 22 * s), (x, y + 40 * s)], WHITE); poly(im, [(x - 10 * s, y + 0 * s), (x + 10 * s, y + 0 * s), (x + 15 * s, y + 80 * s), (x, y + 100 * s), (x - 15 * s, y + 80 * s)], RED)
    elif who == 'cheiroso': poly(im, [(x - 46 * s, y - 14 * s), (x, y + 6 * s), (x + 46 * s, y - 14 * s), (x + 46 * s, y + 28 * s), (x, y + 10 * s), (x - 46 * s, y + 28 * s)], YELLOW); [circ(im, (x, y + (60 + 42 * k) * s), 8 * s, YELLOW) for k in range(3)]
    elif who == 'benedito': poly(im, [(x - 52 * s, y - 10 * s), (x + 52 * s, y - 10 * s), (x, y + 44 * s)], YELLOW)
    elif who != 'eu': line(im, (x, y + 4 * s), (x, y + 186 * s), mix(c, INK, .3), 5 * s); [circ(im, (x + 12 * s, y + (34 + 44 * k) * s), 5 * s, WHITE) for k in range(4)]
    if p > .6: [line(im, (x - sb + (sb * 2) * (k + .5) / 9, y + 176 * s), (x - sb + (sb * 2) * (k + .5) / 9, y + 189 * s), mix(c, WHITE, .5), 6 * s) for k in range(9)]
    rrect(im, x - 27 * s, y - 52 * s, x + 27 * s, y + 6 * s, 10 * s, mix(sk, INK, .2)); rx, ry = lerp(74, 63, q) * (.9 if who == 'joaquim' else 1.0), lerp(74, 78, q); ell(im, (hx, hy), rx * s, ry * s, sk)
    for d in (-1, 1): circ(im, (hx + d * rx * s, hy + 4 * s), 13 * s, mix(sk, INK, .12))
    if p > .25: [layer(im, .75 * p, lambda v, d=d: circ(v, (hx + d * 42 * s, hy + 22 * s), 15 * s, (226, 84, 74))) for d in (-1, 1)]; [line(im, (hx + d * 24 * s, hy + 34 * s), (hx + d * 24 * s, hy + (ry - 8) * s), dk, 4 * s) for d in (-1, 1)] if p > .6 else None
    if hat == 'longo': arc(im, (hx, hy - 20 * s), 60 * s, 48 * s, 184, 356, hc, 30 * s); flor(im, hx + 52 * s, hy - 56 * s, 32 * s, YELLOW if who == 'cheirosa' else RED, .4)
    elif hat == 'padre': arc(im, (hx, hy - 10 * s), 64 * s, 60 * s, 186, 354, hc, 17 * s)
    elif hat == 'nada': pass
    else: arc(im, (hx, hy - 18 * s), 60 * s, 50 * s, 180, 360, hc, 22 * s)
    if hat == 'cartola': poly(im, [(hx - 52 * s, hy - 52 * s), (hx + 52 * s, hy - 52 * s), (hx + 60 * s, hy - 142 * s), (hx - 60 * s, hy - 142 * s)], (52, 30, 74)); rrect(im, hx - 55 * s, hy - 76 * s, hx + 55 * s, hy - 54 * s, 2, YELLOW); rrect(im, hx - 92 * s, hy - 60 * s, hx + 92 * s, hy - 42 * s, 9 * s, (52, 30, 74))
    elif hat == 'bone': col = (250, 200, 70) if who == 'benedito' else (40, 90, 160); poly(im, [(hx + 70 * s * math.cos(a), hy - 40 * s + 46 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 20)], col); rrect(im, hx - 4 * s, hy - 52 * s, hx + 104 * s, hy - 36 * s, 8 * s, mix(col, INK, .2))
    elif hat == 'couro': col = (120, 72, 40); poly(im, [(hx + 112 * s * math.cos(a), hy - 44 * s + 66 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 24)], col); arc(im, (hx, hy - 44 * s), 102 * s, 56 * s, 184, 356, mix(col, WHITE, .3), 5 * s); star5(im, hx, hy - 76 * s, 17 * s, GOLD); arc(im, (hx, hy - 26 * s), 66 * s, 26 * s, 180, 360, col, 16 * s)
    elif hat == 'palha': col = (232, 196, 110); ell(im, (hx, hy - 46 * s), 118 * s, 20 * s, col); poly(im, [(hx - 56 * s, hy - 48 * s), (hx + 56 * s, hy - 48 * s), (hx + 42 * s, hy - 112 * s), (hx - 42 * s, hy - 112 * s)], col); rrect(im, hx - 55 * s, hy - 68 * s, hx + 55 * s, hy - 52 * s, 2, mix(col, INK, .4))
    elif hat == 'quepe': col = (84, 98, 52); poly(im, [(hx - 82 * s, hy - 96 * s), (hx, hy - 124 * s), (hx + 82 * s, hy - 96 * s), (hx + 62 * s, hy - 54 * s), (hx - 62 * s, hy - 54 * s)], col); rrect(im, hx - 66 * s, hy - 60 * s, hx + 66 * s, hy - 42 * s, 6 * s, INK); star5(im, hx, hy - 82 * s, 17 * s, GOLD)
    if who == 'cristo': pass
    bl = 1 if ((t + sd * .5) % 3.7) > .12 else .15; bi, bo = {'raiva': (8, -10), 'triste': (-9, 6), 'medo': (-13, -6)}.get(mood, (-3, -3)); er = lerp(15, 9, q)
    if who == 'eu': [line(im, (hx + d * 16 * s, hy - 4 * s), (hx + d * 38 * s, hy - 4 * s), INK, 6 * s) for d in (-1, 1)]
    else:
        for d in (-1, 1): ell(im, (hx + d * 27 * s, hy - 4 * s), lerp(16, 13, q) * s, er * s * bl * (1.3 if mood == 'medo' else 1), WHITE); circ(im, (hx + d * 27 * s, hy - 3 * s), 6.5 * s * max(.3, bl), INK); line(im, (hx + d * 13 * s, hy + (-25 + bi) * s), (hx + d * 43 * s, hy + (-25 + bo) * s), mix(hc, INK, .2), 7 * s)
    if p > .5: circ(im, (hx, hy + 16 * s), 13 * s, mix(sk, RED, .35))
    else: line(im, (hx, hy + 2 * s), (hx - 7 * s, hy + 20 * s), dk, 5 * s)
    if big: z = 1.35 if big == 2 else 1; [poly(im, [(hx, hy + 25 * s), (hx + d * 22 * z * s, hy + 22 * s), (hx + d * 44 * z * s, hy + 34 * s), (hx + d * 20 * z * s, hy + 38 * s), (hx, hy + 35 * s)], hc) for d in (-1, 1)]
    mc = (140, 44, 50); my = hy + 47 * s
    if p > .6 and mood in ('neutro', 'fala', 'riso'): o = (6 + 12 * (math.floor(t * 6 + sd) % 2)) if mood == 'fala' else 6; rrect(im, hx - 21 * s, my - 4 * s, hx + 21 * s, my + o * s, 4 * s, (96, 28, 34)); rrect(im, hx - 17 * s, my - 3 * s, hx + 17 * s, my + 2 * s, 1, WHITE)
    elif mood == 'riso': arc(im, (hx, my - 8 * s), 22 * s, 14 * s, 10, 170, mc, 7 * s)
    elif mood in ('triste', 'raiva'): arc(im, (hx, my + 10 * s), 20 * s, 12 * s, 195, 345, mc, 7 * s)
    elif mood == 'medo': ell(im, (hx, my + 2 * s), 11 * s, 14 * s, (96, 28, 34))
    elif mood == 'fala': ell(im, (hx, my), 15 * s, (4 + 9 * abs(math.sin(t * 7 + sd))) * s, (96, 28, 34))
    else: line(im, (hx - 15 * s, my), (hx + 15 * s, my), mc, 6 * s)
def star5(im, x, y, r, c): poly(im, [(x + (r if k % 2 == 0 else r * .42) * math.sin(k * math.pi / 5), y - (r if k % 2 == 0 else r * .42) * math.cos(k * math.pi / 5)) for k in range(10)], c)
def chita(im, x0, y0, x1, y1, c=(196, 40, 60), st=74, r=24):
    """retalho de chita (pano florido)"""
    x0, y0, x1, y1 = [int(round(v)) for v in (x0, y0, x1, y1)]; X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(im.shape[1], x1), min(im.shape[0], y1)
    if X1 - X0 < 4 or Y1 - Y0 < 4: return
    v = np.zeros((Y1 - Y0, X1 - X0, 3), np.uint8); v[:] = c
    for i in range(int((x1 - x0) / st) + 2):
        for j in range(int((y1 - y0) / st) + 2): px, py = x0 + i * st + (st / 2) * (j % 2) - X0, y0 + j * st + st * .3 - Y0; [ell(v, (px + d * r * .95, py + r * .7), r * .42, r * .17, (60, 150, 90), 35 * d) for d in (-1, 1)]; flor(v, px, py, r, [YELLOW, WHITE, (255, 150, 180)][(i + j) % 3], i + j)
    im[Y0:Y1, X0:X1] = v
def bandeir(im, y0, sag=60, t=0.0, x0=-20, x1=W + 20, n=24):
    f = lambda k: (lerp(x0, x1, k), y0 + sag * 4 * k * (1 - k)); pline(im, [f(k) for k in np.linspace(0, 1, 40)], (240, 226, 200), 4)
    for i in range(n): a, b = f((i + .15) / n), f((i + .85) / n); h = 44; d = 5 * math.sin(t * 2 + i); poly(im, [a, b, (b[0] + d, b[1] + h), ((a[0] + b[0]) / 2 + d, (a[1] + b[1]) / 2 + h * .62), (a[0] + d, a[1] + h)], (RED, YELLOW, GREEN, CYAN, ORANGE)[i % 5])
def tolda(im, x, y, s=1.0, fn=None, t=0.0, c=(196, 40, 60), nome_=None):
    """barraca do mamulengo: base em y; a boca fica entre y-430s e y-190s; fn(im, yb) desenha os bonecos com a base em yb"""
    w = 270 * s; rrect(im, x - w, y - 480 * s, x + w, y, 4, (70, 40, 30)); rrect(im, x - w + 34 * s, y - 432 * s, x + w - 34 * s, y - 180 * s, 2, (36, 22, 50))
    if fn: fn(im, y - 180 * s)
    chita(im, x - w, y - 196 * s, x + w, y, c, 78 * s, 25 * s); rrect(im, x - w - 14 * s, y - 212 * s, x + w + 14 * s, y - 186 * s, 6 * s, GOLD)
    for d in (-1, 1): poly(im, [(x + d * w, y - 470 * s), (x + d * (w - 40 * s), y - 470 * s), (x + d * (w - 66 * s), y - 320 * s), (x + d * (w - 30 * s), y - 212 * s), (x + d * w, y - 212 * s)], mix(c, INK, .15))
    chita(im, x - w, y - 500 * s, x + w, y - 424 * s, mix(c, YELLOW, .15), 78 * s, 22 * s); [ell(im, (x - w + (k + .5) * w / 4, y - 424 * s), w / 8, 17 * s, (YELLOW, GREEN)[k % 2]) for k in range(8)]; poly(im, [(x - w - 24 * s, y - 496 * s), (x + w + 24 * s, y - 496 * s), (x, y - 590 * s)], mix(c, INK, .25)); circ(im, (x, y - 596 * s), 14 * s, GOLD)
    if nome_: T(im, nome_, x, y - 528 * s, int(44 * s), YELLOW, 'anton')
def cortina(im, q, y1=None, c=(176, 28, 44)):
    """cortina de teatro na tela inteira: q = 0 fechada, 1 aberta"""
    h, w = im.shape[:2]; y1 = y1 or h; wd = lerp(w / 2 + 10, w * .075, eio(q)); n = 9
    for d in (0, 1):
        for k in range(n): a, b = wd * k / n, wd * (k + 1) / n + 1; X = (lambda z: z) if d == 0 else (lambda z: w - z); m = (a + b) / 2; poly(im, [(X(a), 0), (X(m), 0), (X(m), y1), (X(a), y1)], mix(c, INK, .34)); poly(im, [(X(m), 0), (X(b), 0), (X(b), y1), (X(m), y1)], c); line(im, (X(m + (b - m) * .5), 0), (X(m + (b - m) * .5), y1), mix(c, WHITE, .16), max(2, (b - a) * .16))
    m = 12
    for k in range(m): cx = (k + .5) * w / m; vh = max(12, min(66, h * .1)); ell(im, (cx, 0), w / m * .56, vh, mix(c, INK, .12)); arc(im, (cx, 0), w / m * .54, vh, 5, 175, GOLD, max(2, vh * .13))
def lampada(im, x, y, s=1.0, on=1.0, fio=True, cone=0):
    if fio: line(im, (x, 0), (x, y - 58 * s), (24, 16, 24), 6 * s)
    if on > .02 and cone: layer(im, .20 * on, lambda v: poly(v, [(x - 30 * s, y), (x + 30 * s, y), (x + cone, y + cone * 1.9), (x - cone, y + cone * 1.9)], (255, 232, 150)))
    if on > .02: [layer(im, .15 * on, lambda v, k=k: circ(v, (x, y), (64 + 30 * k) * s, (255, 220, 120))) for k in range(3)]
    rrect(im, x - 20 * s, y - 64 * s, x + 20 * s, y - 30 * s, 5 * s, SILVER); circ(im, (x, y), 40 * s, mix((74, 66, 84), (255, 232, 150), on))
def grad_(c1, c2): return np.repeat((np.array(c1) * (1 - np.linspace(0, 1, H)[:, None, None]) + np.array(c2) * np.linspace(0, 1, H)[:, None, None]).astype(np.uint8), W, 1)
@lru_cache(4)
def _sertao(k):
    a = {0: ((28, 24, 70), (170, 74, 66), (70, 36, 60), (104, 54, 50)), 1: ((250, 176, 84), (255, 226, 150), (190, 112, 66), (206, 142, 80)), 2: ((14, 10, 44), (60, 34, 96), (34, 22, 62), (46, 28, 60))}[k]; im = np.ascontiguousarray(grad_(a[0], a[1]))
    poly(im, [(0, 640), (260, 560), (420, 580), (560, 500), (760, 500), (840, 590), (1160, 610), (1330, 520), (1520, 520), (1620, 600), (W, 560), (W, H), (0, H)], a[2]); poly(im, [(0, 740), (500, 700), (1100, 740), (W, 700), (W, H), (0, H)], a[3]); return im
def sertao(im, k=0, t=0.0, cac=True):
    im[:] = _sertao(k)
    if k != 1: estrelas_(im, t, 70, 480)
    if cac: c = (46, 124, 84) if k == 1 else (30, 72, 66); mandacaru(im, 120, 800, 1.1, c); mandacaru(im, 1810, 790, 1.3, c)
def mandacaru(im, x, y, s=1.0, c=(46, 124, 84)):
    for a, b, w in (((0, 0), (0, -230), 40), ((0, -80), (-62, -80), 28), ((-62, -76), (-62, -170), 28), ((0, -120), (66, -120), 28), ((66, -116), (66, -214), 28)): p = [(x + a[0] * s, y + a[1] * s), (x + b[0] * s, y + b[1] * s)]; line(im, *p, c, w * s); [circ(im, z, w * s / 2, c) for z in p]
    for dx, y0, y1 in ((0, -10, -220), (-62, -90, -165), (66, -130, -208)): line(im, (x + dx * s, y + y0 * s), (x + dx * s, y + y1 * s), mix(c, WHITE, .25), 4 * s)
    circ(im, (x, y - 250 * s), 11 * s, (255, 120, 150))
def ceu(im, t=0.0, luz=.6):
    """o além: céu lilás com nuvens por baixo e luz de cima"""
    im[:] = _ceu(); estrelas_(im, t, 60, 420); layer(im, .18 * luz, lambda v: [poly(v, [(960 - 40, -20), (960 + 40, -20), (960 + 330 * d + 170, 900), (960 + 330 * d - 170, 900)], (255, 240, 190)) for d in (-2, -1, 0, 1, 2)]); [cloud(im, -60 + 250 * k + 18 * math.sin(t * .5 + k), 925 + 16 * (k % 2), 1.55, ((122, 92, 164), (104, 76, 146))[k % 2]) for k in range(9)]
@lru_cache(1)
def _ceu(): return grad_((40, 26, 92), (150, 96, 168))
def boi(im, x, y, s=1.0, c=(156, 92, 52), d=1):
    X = lambda v: x + d * v * s; R_ = lambda a, b, e, f, r, k: rrect(im, min(X(a), X(e)), y + b * s, max(X(a), X(e)), y + f * s, r * s, k)
    for dx in (-60, -36, 38, 62): R_(dx - 8, -60, dx + 8, 0, 4, mix(c, INK, .2))
    R_(-84, -130, 84, -42, 34, c); ell(im, (X(-20), y - 96 * s), 28 * s, 19 * s, (244, 226, 200)); R_(66, -162, 134, -100, 20, c); R_(112, -136, 146, -106, 12, (236, 186, 160)); circ(im, (X(98), y - 142 * s), 6 * s, INK); [arc(im, (X(92 + 8), y - 168 * s), 24 * s, 24 * s, a, b, (240, 230, 206), 10 * s) for a, b in ((150, 250),) ]; line(im, (X(-82), y - 118 * s), (X(-108), y - 60 * s), mix(c, INK, .3), 7 * s)
def cavalo(im, x, y, s=1.0, rot=0, c=(150, 98, 62)):
    P_ = lambda pts: xf(pts, x, y, s, rot)
    for a, b in ((-70, -84), (-46, -36), (52, 70), (74, 104)): pline(im, P_([(a, -60), (b, 0)]), mix(c, INK, .2), 15 * s)
    poly(im, P_([(-92, -120), (-40, -134), (40, -128), (92, -136), (96, -76), (60, -52), (-70, -52), (-100, -76)]), c); poly(im, P_([(56, -126), (104, -210), (128, -226), (184, -180), (178, -156), (134, -164), (100, -84)]), c); poly(im, P_([(56, -130), (98, -214), (112, -232), (84, -206), (40, -132)]), (50, 30, 26)); circ(im, P_([(136, -192)])[0], 5 * s, INK); pline(im, P_([(-94, -116), (-128, -92), (-126, -40)]), (50, 30, 26), 16 * s)
def pedra(im, x, y, s=1.0): poly(im, [(x - 90 * s, y), (x - 70 * s, y - 62 * s), (x - 10 * s, y - 92 * s), (x + 60 * s, y - 70 * s), (x + 96 * s, y)], (136, 130, 142)); poly(im, [(x - 10 * s, y - 92 * s), (x + 60 * s, y - 70 * s), (x + 96 * s, y), (x + 20 * s, y)], (108, 102, 118))
def caminhao(im, x, y, s=1.0, c=(52, 150, 96)):
    rrect(im, x - 170 * s, y - 130 * s, x + 50 * s, y - 34 * s, 5 * s, (150, 96, 56)); [line(im, (x - 170 * s, y - k * s), (x + 50 * s, y - k * s), (106, 64, 38), 5 * s) for k in (106, 82, 58)]; poly(im, [(x + 60 * s, y - 34 * s), (x + 60 * s, y - 156 * s), (x + 124 * s, y - 156 * s), (x + 150 * s, y - 98 * s), (x + 184 * s, y - 88 * s), (x + 184 * s, y - 34 * s)], c); poly(im, [(x + 76 * s, y - 142 * s), (x + 116 * s, y - 142 * s), (x + 136 * s, y - 98 * s), (x + 76 * s, y - 98 * s)], (190, 226, 240)); circ(im, (x + 176 * s, y - 64 * s), 9 * s, YELLOW)
    for d in (-120, -40, 122): circ(im, (x + d * s, y - 24 * s), 28 * s, INK); circ(im, (x + d * s, y - 24 * s), 12 * s, SILVER)
def prato(im, x, y, s=1.0): ell(im, (x, y), 120 * s, 34 * s, (226, 226, 234)); ell(im, (x, y - 3 * s), 84 * s, 21 * s, (188, 188, 202)); line(im, (x - 156 * s, y - 50 * s), (x - 150 * s, y + 34 * s), SILVER, 9 * s); [line(im, (x + (150 + d) * s, y - 50 * s), (x + (150 + d) * s, y - 20 * s), SILVER, 5 * s) for d in (-10, 0, 10)]; line(im, (x + 150 * s, y - 22 * s), (x + 146 * s, y + 34 * s), SILVER, 9 * s)
def garrafa(im, x, y, s=1.0): rrect(im, x - 34 * s, y - 130 * s, x + 34 * s, y, 12 * s, (120, 176, 150)); rrect(im, x - 12 * s, y - 196 * s, x + 12 * s, y - 120 * s, 5 * s, (120, 176, 150)); rrect(im, x - 14 * s, y - 208 * s, x + 14 * s, y - 190 * s, 3 * s, BROWN); rrect(im, x - 34 * s, y - 100 * s, x + 34 * s, y - 40 * s, 2, (246, 232, 196)); line(im, (x - 20 * s, y - 70 * s), (x + 20 * s, y - 70 * s), RED, 7 * s)
def cruz(im, x, y, s=1.0, c=(150, 98, 60)): rrect(im, x - 17 * s, y - 330 * s, x + 17 * s, y, 4 * s, c); rrect(im, x - 105 * s, y - 250 * s, x + 105 * s, y - 218 * s, 4 * s, c)
def galo(im, x, y, s=1.0, t=0.0, canta=1.0):
    k = canta * (6 * math.sin(t * 9)); [line(im, (x + d * s, y - 60 * s), (x + (d + 4) * s, y), (240, 170, 50), 8 * s) for d in (-10, 18)]
    for j, c in enumerate(((40, 120, 90), (30, 90, 130), (190, 60, 50))): arc(im, (x - 80 * s, y - (100 - 14 * j) * s), (86 - 15 * j) * s, (100 - 15 * j) * s, 180, 300, c, 20 * s)
    ell(im, (x, y - 100 * s), 76 * s, 56 * s, (196, 74, 44), -14); poly(im, [(x + 24 * s, y - 90 * s), (x + 74 * s, y - 110 * s), (x + 92 * s, y - (206 + k) * s), (x + 46 * s, y - (206 + k) * s)], (236, 150, 60)); circ(im, (x + 70 * s, y - (212 + k) * s), 29 * s, (236, 150, 60)); [circ(im, (x + (50 + 18 * j) * s, y - (244 + k) * s), 13 * s, RED) for j in range(3)]; circ(im, (x + 78 * s, y - (216 + k) * s), 5 * s, INK); o = 9 * canta * abs(math.sin(t * 5)); poly(im, [(x + 94 * s, y - (222 + k + o) * s), (x + 132 * s, y - (222 + k + 2 * o) * s), (x + 96 * s, y - (208 + k) * s)], YELLOW); poly(im, [(x + 94 * s, y - (208 + k) * s), (x + 124 * s, y - (204 + k - o) * s), (x + 92 * s, y - (198 + k) * s)], YELLOW); ell(im, (x + 90 * s, y - (184 + k) * s), 9 * s, 16 * s, RED); ell(im, (x - 6 * s, y - 100 * s), 42 * s, 28 * s, (150, 50, 36), -14)
def reu(im, x, y, s=1.0, lab='RÉU', c=(128, 78, 48)):
    """banco dos réus: cercado de madeira na frente de quem está sendo julgado"""
    rrect(im, x - 230 * s, y - 170 * s, x + 230 * s, y, 6 * s, c); rrect(im, x - 250 * s, y - 194 * s, x + 250 * s, y - 160 * s, 8 * s, mix(c, WHITE, .22)); [rrect(im, x + (-206 + 142 * k) * s, y - 136 * s, x + (-78 + 142 * k) * s, y - 20 * s, 5 * s, mix(c, INK, .22)) for k in range(3)]; rrect(im, x - 96 * s, y - 122 * s, x + 96 * s, y - 40 * s, 8 * s, GOLD); T(im, lab, x, y - 82 * s, int(56 * s), INK, 'anton')
def tribuna(im, x, y, s=1.0, c=(94, 56, 40)): rrect(im, x - 210 * s, y - 210 * s, x + 210 * s, y, 6 * s, c); rrect(im, x - 236 * s, y - 240 * s, x + 236 * s, y - 200 * s, 8 * s, mix(c, WHITE, .25)); scale_(im, x, y - 60 * s, .5 * s)
def trilho(im, a, b, q, c=RED, th=10): arrow(im, a, lp2(a, b, max(.02, q)), c, th, 34) if q > .03 else None

# ---------------- objetos novos (MOFs: cristal 3D, moléculas, laboratório, deserto) ----------------
COBRE = (232, 128, 70); METAL = (90, 170, 255); CARB = (100, 110, 138); NITR = (70, 110, 240); MADEIRA = (206, 154, 98)
@lru_cache(2048)
def _ball(r, c):
    n = 2 * r + 5; g = (np.arange(n) - r - 2) / r; X, Y = np.meshgrid(g, g); d = np.sqrt(X * X + Y * Y); Z = np.sqrt(np.clip(1 - d * d, 0, 1)); k = np.clip(.38 + .75 * np.clip(-.45 * X - .55 * Y + .7 * Z, 0, 1), 0, 1.1)[..., None]; sp = (np.clip(1 - np.sqrt((X + .36) ** 2 + (Y + .4) ** 2) / .3, 0, 1) ** 1.5 * 150)[..., None]
    o = np.zeros((n, n, 4), np.uint8); o[..., :3] = np.clip(np.array(c) * k + sp, 0, 255); o[..., 3] = np.clip((1 - d) * r + .5, 0, 1) * 255; return o
def ball(im, p, r, c, a=1.0):
    r = int(round(r))
    if r >= 2: blit(im, _ball(r, tuple(int(v) for v in c)), p[0], p[1], a)
def rod(im, a, b, w, c): line(im, a, b, mix(c, INK, .35), w); d = max(1, math.hypot(b[0] - a[0], b[1] - a[1])); n = ((b[1] - a[1]) / d * w * .16, -(b[0] - a[0]) / d * w * .16); n = n if n[1] < 0 else (-n[0], -n[1]); line(im, (a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1]), mix(c, WHITE, .12), max(1, w * .55))
def pj(p, cx, cy, s, ry, rx, persp=.10):
    x, y, z = p; a, b = math.radians(ry), math.radians(rx); x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a); y, z = y * math.cos(b) - z * math.sin(b), y * math.sin(b) + z * math.cos(b); k = 1 / (1 - persp * z); return (cx + x * s * k, cy + y * s * k, z, k)
def mof(im, cx, cy, s, ry=28, rx=-20, n=(2, 2, 2), grow=1.0, guests=0.0, gk='ball', cm=METAL, co=CARB, flex=0.0, t=0.0, fog=BG, r=.17, gc=YELLOW, hx=True, tr=None):
    """cristal original: nós de metal + barras orgânicas (com anel). grow monta aos poucos; guests enche os poros; flex inclina (pulmão)."""
    nx, ny, nz = n; off = lambda i, j, k: (i - nx / 2 + flex * (j - ny / 2) * -1, (j - ny / 2) * math.sqrt(max(.1, 1 - flex * flex)), k - nz / 2); items = []; N = [(i, j, k) for i in range(nx + 1) for j in range(ny + 1) for k in range(nz + 1)]; tot = len(N); zr = math.sqrt(nx * nx + ny * ny + nz * nz) / 2
    order = {v: q for q, v in enumerate(sorted(N, key=lambda v: (sum(v), v)))}
    vis = lambda v: clamp(grow * (tot + 2) - order[v])
    for v in N:
        a = vis(v)
        if a <= 0: continue
        p = pj(off(*v), cx, cy, s, ry, rx); items.append((p[2], 0, p, a))
        for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            u = tuple(v[q] + d[q] for q in range(3))
            if u in order and vis(u) > 0: b = vis(u); p2 = pj(off(*u), cx, cy, s, ry, rx); items.append(((p[2] + p2[2]) / 2 - .02, 1, p, p2, b, d, v))
    if guests > 0:
        C_ = [(i + .5, j + .5, k + .5) for k in range(nz) for j in range(ny) for i in range(nx)]
        for q, c in enumerate(C_):
            a = clamp(guests * len(C_) - q)
            if a > 0: e = eo(a); o = off(*c); w = .07 * math.sin(t * 2 + q); p = pj((o[0] + w, o[1] + .05 * math.cos(t * 1.7 + q) - (1 - e) * 2.2, o[2]), cx, cy, s, ry, rx); items.append((p[2], 2, p, a, q))
    f = lambda z: clamp((zr - z) / (2 * zr)) * .55
    for it in sorted(items, key=lambda v: v[0]):
        z = f(it[0])
        if it[1] == 0: ball(im, it[2], s * r * it[2][3] * back(it[3]), mix(cm, fog, z))
        elif it[1] == 1:
            _, _, a, b, q, d, v = it; e = lp2(a, b, q); w = s * .075 * a[3]; rod(im, a, e, w, mix(co, fog, z * .8))
            if hx and q > .9:   # anel orgânico no meio da barra
                ax = [pj((off(*v)[0] + d[0] * (.5 + .15 * math.cos(g)) + (0 if d[0] else .15 * math.sin(g)), off(*v)[1] + d[1] * (.5 + .15 * math.cos(g)) + (.15 * math.sin(g) if d[0] else 0), off(*v)[2] + d[2] * (.5 + .15 * math.cos(g))), cx, cy, s, ry, rx) for g in np.linspace(0, 2 * math.pi, 7)[:-1]] if not flex else None
                if ax: poly(im, [(p[0], p[1]) for p in ax], mix(mix(co, INK, .3), fog, z)); poly(im, [(p[0], p[1]) for p in ax], mix(mix(co, WHITE, .45), fog, z), max(2, s * .028))
        else:
            if gk == 'ball': layer(im, .82 * it[3] if s * r > 24 else it[3], lambda v: ball(v, it[2], s * .27 * it[2][3], mix(gc, fog, z * .35)))
            else: mol(im, it[2][0], it[2][1], gk if isinstance(gk, str) else gk[it[4] % len(gk)], s / 190 * it[2][3], t * 25 + it[4] * 47)
MOL = {'agua': [((0, 0), 25, RED), ((-27, 21), 16, WHITE), ((27, 21), 16, WHITE)], 'ch4': [((-27, -17), 15, WHITE), ((27, -17), 15, WHITE), ((0, 0), 25, CARB), ((0, 31), 15, WHITE)], 'n2': [((-15, 0), 23, NITR), ((15, 0), 23, NITR)], 'o2': [((-15, 0), 23, RED), ((15, 0), 23, RED)], 'h2': [((-12, 0), 17, WHITE), ((12, 0), 17, WHITE)], 'co2': [((-36, 0), 21, RED), ((36, 0), 21, RED), ((0, 0), 25, CARB)], 'eti': [((-40, -22), 14, WHITE), ((-40, 22), 14, WHITE), ((40, -22), 14, WHITE), ((40, 22), 14, WHITE), ((-18, 0), 23, CARB), ((18, 0), 23, CARB)], 'tox': [((-26, 12), 20, GREEN), ((26, 12), 20, GREEN), ((0, -10), 24, (160, 120, 210))], 'pol': [((-44, 0), 19, (190, 110, 230)), ((44, 0), 19, (190, 110, 230)), ((-16, 14), 20, CARB), ((16, -12), 20, CARB)]}
def mol(im, x, y, k, s=1.0, a=0.0): [ball(im, xf([p], x, y, s, a)[0], r * s, c) for p, r, c in MOL[k]]
TETRA = [(0, -1, 0), (.943, .333, 0), (-.471, .333, .816), (-.471, .333, -.816)]
def tetra(im, cx, cy, s, ry=0, rx=-12, cc=CARB, ca=CARB, r0=.26, r1=.2, q=1.0, faces=False, rods=(190, 200, 216)):
    p = [pj(v, cx, cy, s, ry, rx) for v in TETRA]; o = (cx, cy, 0, 1)
    if faces: layer(im, .16, lambda v: poly(v, [x[:2] for x in p[1:]] , CYAN)); [line(im, p[i], p[j], mix(CYAN, BG, .35), 4) for i in range(4) for j in range(i)]
    back_ = [x for x in p if x[2] < 0]; fr_ = [x for x in p if x[2] >= 0]
    for g in (back_, None, fr_):
        if g is None: ball(im, o, s * r0, cc); continue
        for x in sorted(g, key=lambda v: v[2]): e = lp2(o, x, q); rod(im, o, e, s * .09, rods); ball(im, e, s * r1 * x[3] * q, ca)
    ball(im, o, s * r0, cc)
@lru_cache(2)
def _dia():
    A = set()
    for i in range(-1, 2):
        for j in range(-1, 2):
            for k in range(-1, 2):
                for b in ((0, 0, 0), (.5, .5, 0), (.5, 0, .5), (0, .5, .5)):
                    for o in (0, .25): v = (i + b[0] + o, j + b[1] + o, k + b[2] + o); A.add(v)
    A = [v for v in A if max(abs(q - .25) for q in v) <= .52]; B = [(i, j) for i in range(len(A)) for j in range(i) if abs(math.dist(A[i], A[j]) - .433) < .01]; return [tuple((q - .25) * 2 for q in v) for v in A], B
def diamante(im, cx, cy, s, ry, rx=-18, cs=(CARB, CARB), rodc=(170, 180, 200), r=.13, grow=1.0):
    A, B = _dia(); P_ = [pj(v, cx, cy, s, ry, rx) for v in A]; n = int(len(A) * grow + .001); it = [(P_[i][2], 0, i) for i in range(n)] + [((P_[i][2] + P_[j][2]) / 2 - .02, 1, i, j) for i, j in B if i < n and j < n]
    for v in sorted(it):
        z = clamp((1.3 - v[0]) / 2.6) * .55
        if v[1] == 0: ev = round(sum(A[v[2]][q] / 2 + .25 for q in range(3)) * 4) % 4 == 0; ball(im, P_[v[2]], s * r * P_[v[2]][3], mix(cs[0 if ev else 1], BG, z))
        else: rod(im, P_[v[2]], P_[v[3]], s * .045, mix(rodc, BG, z))
def grafite(im, cx, cy, s, ry=20):
    for L in range(3):
        y = (L - 1) * .62; pts = [(i * 1.5 - 1.5, (math.sqrt(3) * (j + (i % 2) * .5)) - 1.3) for i in range(3) for j in range(2)]
        for hx_, hz in pts: q = [pj((( hx_ + math.cos(g)) * .5, y, (hz + math.sin(g)) * .5), cx, cy, s, ry, -22) for g in np.linspace(0, 2 * math.pi, 7)[:-1]]; poly(im, [v[:2] for v in q], (150, 160, 182), max(2, s * .035)); [ball(im, v, s * .085, CARB) for v in q]
def madeira(im, x, y, r, furos=()):
    ball(im, (x, y), r, MADEIRA); [arc(im, (x, y), r * k, r * .9, 20, 160, mix(MADEIRA, BROWN, .4), 3) for k in (.35, .65)]
    for a in furos: p = (x + r * .62 * math.cos(math.radians(a)), y + r * .62 * math.sin(math.radians(a))); circ(im, p, r * .17, (66, 40, 24))
def vareta(im, a, b, w=16): rod(im, a, b, w, (232, 200, 150))
def frasco(im, x, y, s=1.0, c=CYAN, u=0.0, nivel=.55):
    w = lambda h: 24 + (h > 0) * 0 if h > 130 else lerp(110, 24, h / 130); n = lerp(8, 120, nivel); poly(im, [(x - w(0) * s + 8 * s, y - 6 * s), (x + w(0) * s - 8 * s, y - 6 * s), (x + (w(n) - 6) * s, y - n * s), (x - (w(n) - 6) * s, y - n * s)], c); [circ(im, (x + (40 * math.sin(k * 2.3)) * s * (1 - q * .6), y - (10 + q * (n - 16)) * s), (4 + k % 3 * 2) * s, mix(c, WHITE, .55)) for k in range(7) for q in [(u * .5 + k / 7) % 1]]
    pline(im, [(x - 32 * s, y - 214 * s), (x - 24 * s, y - 206 * s), (x - 24 * s, y - 130 * s), (x - 110 * s, y - 8 * s), (x - 98 * s, y), (x + 98 * s, y), (x + 110 * s, y - 8 * s), (x + 24 * s, y - 130 * s), (x + 24 * s, y - 206 * s), (x + 32 * s, y - 214 * s)], (220, 236, 250), max(3, 9 * s)); line(im, (x - 70 * s, y - 30 * s), (x - 44 * s, y - 72 * s), WHITE, 6 * s)
def medalha(im, x, y, s=1.0, tx='2025', t=0.0):
    poly(im, [(x - 70 * s, y - 230 * s), (x - 10 * s, y - 230 * s), (x + 26 * s, y - 90 * s), (x - 26 * s, y - 90 * s)], BLUE); poly(im, [(x + 70 * s, y - 230 * s), (x + 10 * s, y - 230 * s), (x - 26 * s, y - 90 * s), (x + 26 * s, y - 90 * s)], mix(BLUE, WHITE, .25)); ball(im, (x, y), 122 * s, GOLD); circ(im, (x, y), 100 * s, mix(GOLD, BROWN, .35), 6 * s); frasco(im, x, y + 34 * s, .42 * s, ORANGE, t); T(im, tx, x, y + 64 * s, int(42 * s), INK, 'anton')
def cubo(im, x, y, s=1.0, c=(246, 246, 250)):
    a, b = 86.6 * s, 50 * s; poly(im, [(x, y - 2 * b), (x + a, y - b), (x, y), (x - a, y - b)], c); poly(im, [(x - a, y - b), (x, y), (x, y + 2 * b), (x - a, y + b)], mix(c, INK, .16)); poly(im, [(x + a, y - b), (x, y), (x, y + 2 * b), (x + a, y + b)], mix(c, INK, .3)); r = np.random.RandomState(3)
    for k in range(26): p, q = r.rand(2); circ(im, (x - a + a * p, y - b + b * p + 2 * b * q), 3 * s, mix(c, INK, .3)); circ(im, (x + a * p, y - b * p + 2 * b * q), 3 * s, mix(c, INK, .1))
def campo(im, x, y, s=1.0):
    f = lambda u, v: (x + lerp(-300, 300, u) * s * lerp(.66, 1, v), y + lerp(-150, 110, v ** 1.15) * s)
    for k in range(8): poly(im, [f(k / 8, 0), f((k + 1) / 8, 0), f((k + 1) / 8, 1), f(k / 8, 1)], (60, 160, 84) if k % 2 else (48, 140, 74))
    w = max(2, 6 * s); L_ = lambda *p: pline(im, [f(*q) for q in p], WHITE, w); L_((.03, .04), (.97, .04), (.97, .96), (.03, .96), (.03, .04)); L_((.5, .04), (.5, .96)); L_(*[(.5 + .1 * math.cos(a), .48 + .2 * math.sin(a)) for a in np.linspace(0, 6.29, 30)]); L_((.03, .25), (.16, .25), (.16, .75), (.03, .75)); L_((.97, .25), (.84, .25), (.84, .75), (.97, .75))
def bolsa(im, x, y, s=1.0, ab=1.0, c=(150, 70, 190)):
    if ab > 0: poly(im, [(x - 66 * s, y - 96 * s), (x + 66 * s, y - 96 * s), (x + (66 + 150 * ab) * s, y - (96 + 230 * ab) * s), (x - (66 + 150 * ab) * s, y - (96 + 230 * ab) * s)], mix(YELLOW, BG, .72)) if 0 else layer(im, .3, lambda v: poly(v, [(x - 66 * s, y - 96 * s), (x + 66 * s, y - 96 * s), (x + (66 + 150 * ab) * s, y - (96 + 230 * ab) * s), (x - (66 + 150 * ab) * s, y - (96 + 230 * ab) * s)], YELLOW))
    poly(im, [(x - 70 * s, y - 92 * s), (x + 70 * s, y - 92 * s), (x + 120 * s, y - 10 * s), (x + 104 * s, y + 60 * s), (x - 104 * s, y + 60 * s), (x - 120 * s, y - 10 * s)], c); [poly(im, [(x + d * s - 9 * s, y - 88 * s), (x + d * s + 9 * s, y - 88 * s), (x + d * 1.5 * s, y - 14 * s)], mix(c, INK, .3)) for d in (-44, -15, 15, 44)]; rrect(im, x - 82 * s, y - 106 * s, x + 82 * s, y - 84 * s, 11 * s, GOLD); [circ(im, (x + d * 86 * s, y - 60 * s), 13 * s, GOLD) for d in (-1, 1)]
@lru_cache(12)
def _des(k): q = k / 10; return grad_(mix((14, 18, 58), (90, 160, 220), q), mix((66, 44, 104), (252, 196, 130), q))
def deserto(im, u, dia=0.0, y=640):
    im[:] = _des(int(round(clamp(dia) * 10)))
    if dia < .6: layer(im, 1 - dia / .6, lambda v: (estrelas_(v, u, 80, y - 80), circ(v, (1650, 190), 62, (236, 236, 214)), circ(v, (1624, 176), 54, _des(int(round(clamp(dia) * 10)))[176, 0].tolist())))
    if dia > .02: sun(im, 1650, lerp(y + 80, 210, eo(dia)), 74, u)
    A = mix((92, 62, 96), (222, 150, 86), dia); poly(im, [(0, H), (0, y + 10)] + [(x, y + 26 * math.sin(x * .0052 + 1)) for x in range(0, W + 40, 40)] + [(W, H)], A); poly(im, [(0, H)] + [(x, y + 110 + 34 * math.sin(x * .0041 + 3)) for x in range(0, W + 40, 40)] + [(W, H)], mix(A, INK, .2))
def pulmao(im, x, y, s=1.0, q=0.0, c=(236, 130, 150)):
    k = 1 + .2 * q; line(im, (x, y - 170 * s), (x, y - 70 * s), mix(c, WHITE, .4), 22 * s)
    for d in (-1, 1): line(im, (x, y - 76 * s), (x + d * 46 * s, y - 40 * s), mix(c, WHITE, .4), 16 * s); poly(im, [(x + d * px * s * k, y + py * s * (1 + .08 * q)) for px, py in ((20, -40), (44, -104), (84, -96), (122, -20), (136, 70), (112, 112), (60, 96), (26, 74))], c); poly(im, [(x + d * px * s * k, y + py * s * (1 + .08 * q)) for px, py in ((20, -40), (44, -104), (84, -96), (122, -20), (136, 70), (112, 112), (60, 96), (26, 74))], mix(c, INK, .25), 7 * s)
def bloco(im, x, y, s=1.0, c=RED, n=2):
    w = 50 * n * s; rrect(im, x - w, y - 44 * s, x + w, y + 44 * s, 6 * s, c); [rrect(im, x - w + (100 * k + 24) * s, y - 62 * s, x - w + (100 * k + 76) * s, y - 40 * s, 4 * s, mix(c, WHITE, .18)) for k in range(n)]; rrect(im, x - w, y + 26 * s, x + w, y + 44 * s, 5 * s, mix(c, INK, .2))
def porta(im, x, y, s, c, q, num='1'):
    """porta de sala que abre (q 0..1)"""
    rrect(im, x - 128 * s, y - 330 * s, x + 128 * s, y + 6 * s, 10 * s, mix(c, INK, .45)); rrect(im, x - 106 * s, y - 308 * s, x + 106 * s, y, 4, mix(YELLOW, WHITE, .35)); w = 212 * s * (1 - .8 * q); poly(im, [(x - 106 * s, y - 308 * s), (x - 106 * s + w, y - (308 + 26 * q) * s), (x - 106 * s + w, y + 26 * q * s), (x - 106 * s, y)], c)
    if q < .55: circ(im, (x - 106 * s + w - 26 * s, y - 150 * s), 10 * s, GOLD); T(im, num, x - 106 * s + w / 2, y - 220 * s, max(8, int(90 * s)), WHITE, 'anton', 1 - q / .55)
def maca(im, x, y, s=1.0, c=RED): [circ(im, (x + d * 26 * s, y), 44 * s, c) for d in (-1, 1)]; ell(im, (x, y + 20 * s), 46 * s, 34 * s, c); line(im, (x, y - 30 * s), (x + 8 * s, y - 66 * s), BROWN, 8 * s); ell(im, (x + 30 * s, y - 60 * s), 24 * s, 11 * s, LEAF, -25); ell(im, (x - 38 * s, y - 14 * s), 9 * s, 15 * s, mix(c, WHITE, .5), 25)
def chip_(im, x, y, s=1.0): [rrect(im, x + (d - 6) * s, y - 118 * s, x + (d + 6) * s, y + 118 * s, 2, SILVER) for d in (-60, -30, 0, 30, 60)]; [rrect(im, x - 118 * s, y + (d - 6) * s, x + 118 * s, y + (d + 6) * s, 2, SILVER) for d in (-60, -30, 0, 30, 60)]; rrect(im, x - 90 * s, y - 90 * s, x + 90 * s, y + 90 * s, 10 * s, (40, 52, 66)); rrect(im, x - 46 * s, y - 46 * s, x + 46 * s, y + 46 * s, 6 * s, GREEN); T(im, 'CHIP', x, y, int(34 * s), INK, 'anton')
def quadro_hq(im, x0, y0, x1, y1, c, fn): rrect(im, x0, y0, x1, y1, 6, WHITE); im2 = im[int(y0) + 10:int(y1) - 10, int(x0) + 10:int(x1) - 10]; im2[:] = c; fn(im2, (x1 - x0 - 20) / 2, (y1 - y0 - 20) / 2)
def pontos(im, x0, y0, x1, y1, c, st=28, r=7): [circ(im, (x + (st / 2 if j % 2 else 0), y), r, c) for j, y in enumerate(range(int(y0), int(y1), st)) for x in range(int(x0), int(x1), st)]

# ---------------- objetos novos (O Rubor Sanguinis: Idade Média, mosteiro, canto) ----------------
VEUS = [(58, 40, 84), (120, 34, 52), (36, 66, 110), (70, 58, 50), (44, 88, 78)]
def freira(im, x, y, s=1.0, mood='neutro', t=0.0, c=(62, 44, 84), veu=(34, 24, 50), skin=SKINS[3], ouro=False):
    """monja medieval original; mood = neutro|riso|triste|fala|canta|firme ; ouro = detalhe dourado (Hildegard)"""
    hx, hy = x, y - 96 * s; b = 3 * math.sin(t * 2.2 + x) * s if mood == 'canta' else 0; hy += b
    poly(im, [(hx + 100 * s * math.cos(a), hy - 4 * s + 98 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 22)] + [(hx + 128 * s, y + 150 * s), (hx - 128 * s, y + 150 * s)], veu)
    poly(im, [(x - 60 * s, y - 8 * s), (x + 60 * s, y - 8 * s), (x + 142 * s, y + 38 * s), (x + 178 * s, y + 96 * s), (x + 190 * s, y + 190 * s), (x - 190 * s, y + 190 * s), (x - 178 * s, y + 96 * s), (x - 142 * s, y + 38 * s)], c); [line(im, (x + d * 60 * s, y + 70 * s), (x + d * 78 * s, y + 188 * s), mix(c, INK, .35), 5 * s) for d in (-1.6, -.6, .6, 1.6)]
    ell(im, (x, y + 8 * s), 98 * s, 52 * s, (236, 230, 222)); ell(im, (hx, hy + 8 * s), 82 * s, 98 * s, (250, 246, 238)); ell(im, (hx, hy + 6 * s), 58 * s, 68 * s, skin)
    poly(im, [(hx + 60 * s * math.cos(a), hy - 34 * s + 42 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)], (250, 246, 238)); arc(im, (hx, hy - 4 * s), 90 * s, 90 * s, 182, 358, veu, 22 * s)
    if ouro: arc(im, (hx, hy - 4 * s), 78 * s, 80 * s, 184, 356, GOLD, 6 * s); rrect(im, x - 6 * s, y + 66 * s, x + 6 * s, y + 126 * s, 3 * s, GOLD); rrect(im, x - 24 * s, y + 82 * s, x + 24 * s, y + 94 * s, 3 * s, GOLD); arc(im, (x, y + 20 * s), 54 * s, 48 * s, 10, 170, GOLD, 5 * s)
    dk = mix(skin, INK, .3); bl = 1 if ((t + x * .01) % 3.9) > .12 else .15
    for d in (-1, 1):
        ex = hx + d * 25 * s; circ(im, (hx + d * 38 * s, hy + 26 * s), 11 * s, mix(skin, RED, .35))
        if mood == 'canta': arc(im, (ex, hy + 2 * s), 12 * s, 7 * s, 10, 170, INK, 5 * s)
        else: ell(im, (ex, hy + 2 * s), 12 * s, 9 * s * bl, WHITE); circ(im, (ex, hy + 3 * s), 6 * s * max(.3, bl), INK)
        bi, bo = {'triste': (-7, 5), 'firme': (6, -5), 'canta': (-6, -2)}.get(mood, (-2, -2)); line(im, (hx + d * 12 * s, hy + (-17 + bi) * s), (hx + d * 38 * s, hy + (-17 + bo) * s), mix(dk, INK, .4), 5 * s)
    line(im, (hx, hy + 6 * s), (hx - 6 * s, hy + 24 * s), dk, 4 * s); mc = (156, 54, 60); my = hy + 44 * s
    if mood == 'riso': arc(im, (hx, my - 7 * s), 20 * s, 12 * s, 10, 170, mc, 6 * s)
    elif mood == 'triste': arc(im, (hx, my + 8 * s), 17 * s, 10 * s, 195, 345, mc, 6 * s)
    elif mood in ('fala', 'canta'): ell(im, (hx, my), (12 if mood == 'canta' else 14) * s, ((11 + 4 * math.sin(t * 3 + x)) if mood == 'canta' else 4 + 8 * abs(math.sin(t * 7))) * s, (92, 26, 36))
    else: line(im, (hx - 14 * s, my), (hx + 14 * s, my), mc, 6 * s)
def coro(im, y, n, s, x0, x1, t, mood='canta'):
    for k in range(n): freira(im, lerp(x0, x1, k / max(1, n - 1)), y, s, mood, t + k * .7, VEUS[k % 5], mix(VEUS[k % 5], INK, .45), SKINS[(3, 1, 4, 3, 1)[k % 5]])
def hild(im, x, y, s=1.0, mood='neutro', t=0.0): freira(im, x, y, s, mood, t, (54, 40, 92), (30, 24, 58), SKINS[3], True)
def serpente(im, x, y, s=1.0, t=0.0, L=420, d=1, c=(70, 150, 96)):
    """cabeça em (x, y), corpo ondulado para trás; d = lado para onde olha"""
    n = 46; pts = [(x - d * L * s * k / n, y + (34 * math.sin(k * .42 - t * 2.4) * min(1, k / 6) + 14 * k / n) * s) for k in range(n + 1)]
    for k in range(n, -1, -1): r = (30 * (1 - (k / n) ** 1.6) + 5) * s; circ(im, pts[k], r, mix(c, INK, .12) if (k // 3) % 2 else c)
    line(im, (x + d * 40 * s, y + 4 * s), (x + d * 78 * s, y + 6 * s), RED, 5 * s); [line(im, (x + d * 78 * s, y + 6 * s), (x + d * 96 * s, y + (6 + q) * s), RED, 5 * s) for q in (-10, 10)]
    ell(im, (x + d * 12 * s, y), 46 * s, 31 * s, c); circ(im, (x + d * 22 * s, y - 11 * s), 10 * s, YELLOW); ell(im, (x + d * 23 * s, y - 11 * s), 3.4 * s, 9 * s, INK); circ(im, (x + d * 46 * s, y - 2 * s), 3 * s, INK)
def floco(im, x, y, r, a=0.0, c=(214, 236, 255), th=None):
    for k in range(6):
        q = a + k * math.pi / 3; e = (x + r * math.cos(q), y + r * math.sin(q)); line(im, (x, y), e, c, th or max(2, r * .1)); m = (x + r * .6 * math.cos(q), y + r * .6 * math.sin(q)); [line(im, m, (m[0] + r * .3 * math.cos(q + b), m[1] + r * .3 * math.sin(q + b)), c, th or max(2, r * .08)) for b in (-.8, .8)]
def neve(im, t, x0, x1, y0, y1, n=26, seed=5, v=90):
    r = np.random.RandomState(seed)
    for a, b, c in r.uniform(0, 1, (n, 3)): y = y0 + (b * (y1 - y0) + t * v * (.6 + c)) % (y1 - y0); floco(im, x0 + a * (x1 - x0) + 24 * math.sin(t + a * 9), y, 10 + 18 * c, t * .5 + a * 6)
def sopro(im, x, y, L, t, d=1, s=1.0):
    for j in range(5): o = (j - 2) * 30 * s; q = (t * .8 + j * .23) % 1; pts = [(x + d * (L * k / 20), y + o * (.4 + k / 14) + 9 * math.sin(k * .6 + t * 5 + j)) for k in range(int(20 * max(.12, q)) + 1)]; pline(im, pts, (196, 228, 250), 7 * s)
def rosa(im, x, y, s=1.0, q=1.0, t=0.0, c=RED, h=250, brilho=True):
    """flor original que nasce (q 0->1): base do caule em (x, y)"""
    k = eo(clamp(q * 2)); f = back(clamp(q * 2 - 1)); sw = 8 * math.sin(t * 1.3) * s; top = (x + sw * k, y - h * s * k); pline(im, [(x + sw * k * (u / 12) ** 2, y - h * s * k * u / 12) for u in range(13)], (62, 142, 84), 13 * s)
    for d, u in ((-1, .35), (1, .55)):
        if k > u: z = clamp((k - u) * 3); ell(im, (x + d * 44 * s * z, y - h * s * u - 16 * s * z), 46 * s * z, 18 * s * z, GREEN, -28 * d)
    if f > .03:
        if brilho: [layer(im, .10, lambda v, j=j: circ(v, top, (120 + 34 * j) * s * f, (255, 190, 150))) for j in range(2)]
        for n, r, l, w, cc in ((8, 62, 52, 34, mix(c, INK, .22)), (8, 44, 42, 28, c), (5, 22, 28, 20, mix(c, WHITE, .28))):
            for j in range(n): a = j * 2 * math.pi / n + (.39 if n == 8 and r == 44 else 0) + .05 * math.sin(t); ell(im, (top[0] + r * s * f * math.cos(a), top[1] + r * s * f * math.sin(a)), l * s * f, w * s * f, cc, math.degrees(a))
        circ(im, top, 19 * s * f, GOLD)
    elif k > .1: ell(im, top, 17 * s, 25 * s, c)
def igreja_(im, u=0.0, luz=1.0):
    im[:] = _igreja(); layer(im, .13 * luz * (1 + .15 * math.sin(u * .8)), lambda v: [poly(v, [(x - 50, 210), (x + 50, 210), (x + 330, 1000), (x + 60, 1000)], c) for x, c in ((400, (255, 190, 150)), (960, (255, 226, 160)), (1520, (170, 200, 255)))])
@lru_cache(1)
def _igreja():
    im = np.repeat((np.array((52, 40, 62)) * (1 - np.linspace(0, 1, H)[:, None, None]) + np.array((92, 68, 78)) * np.linspace(0, 1, H)[:, None, None]).astype(np.uint8), W, 1).copy()
    for j in range(14): [line(im, (0, j * 62), (W, j * 62), (62, 46, 66), 3)]; [line(im, (i * 130 + 65 * (j % 2), j * 62), (i * 130 + 65 * (j % 2), j * 62 + 62), (62, 46, 66), 3) for i in range(16)]
    for k, x in enumerate((400, 960, 1520)): vitral(im, x, 520, 200, 400, (1, 5, 3)[k])
    for x in (120, 680, 1240, 1800): rrect(im, x - 44, 170, x + 44, 860, 0, (122, 98, 104)); rrect(im, x - 44, 170, x - 16, 860, 0, (146, 120, 122)); rrect(im, x - 66, 150, x + 66, 190, 4, (160, 134, 132)); rrect(im, x - 62, 830, x + 62, 870, 4, (160, 134, 132))
    for x in (400, 960, 1520): arc(im, (x, 160), 280, 210, 180, 360, (146, 120, 122), 36)
    cv2.rectangle(im, (0, 860), (W, H), (66, 46, 56), -1); [line(im, (960 + (x - 960) * .5, 860), (x, H), (84, 60, 68), 3) for x in range(-600, 2600, 200)]
    return im
VPAL = {1: ((160, 24, 40), (210, 44, 52), (120, 16, 40), (232, 120, 60)), 2: ((40, 110, 84), (70, 160, 110), (190, 50, 70), (110, 180, 220)), 3: ((190, 130, 40), (220, 168, 60), (120, 60, 130), (60, 90, 170)), 4: ((36, 84, 160), (60, 130, 200), (90, 70, 170), (120, 190, 220)), 5: ((110, 60, 160), (150, 90, 200), (210, 90, 130), (70, 80, 170)), 6: ((200, 90, 40), (226, 140, 60), (170, 40, 60), (90, 60, 140))}
@lru_cache(24)
def _vit(k, w, h, icon):
    im = np.zeros((h + 24, w + 24, 3), np.uint8); im[:] = (18, 12, 20); m = np.zeros((h + 24, w + 24, 3), np.uint8); r = np.random.RandomState(k * 7); st = w / 5; ox = oy = 12; A = [(ox + w / 2 + w / 2 * math.cos(a), oy + w / 2 + w / 2 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 24)] + [(ox + w, oy + h), (ox, oy + h)]; poly(m, A, (255, 255, 255))
    for j in range(-1, int(h / st * 1.3) + 2):
        for i in range(-1, 7): x = ox + (i + .5 * (j % 2)) * st; y = oy + j * st * .8; c = mix(VPAL[k][r.randint(4)], WHITE if r.rand() > .5 else INK, r.uniform(0, .22)); p = [(x, y - st * .8), (x + st / 2, y), (x, y + st * .8), (x - st / 2, y)]; poly(im, p, c); poly(im, p, (24, 14, 24), max(2, w // 70))
    if icon:
        cx, cy, R = ox + w / 2, oy + h * .5, w * .34; circ(im, (cx, cy), R + w * .05, (24, 14, 24)); circ(im, (cx, cy), R + w * .02, GOLD); circ(im, (cx, cy), R - w * .01, mix(VPAL[k][0], INK, .45)); s = R / 100
        if k == 1: gota(im, cx, cy + 22 * s, .85 * s, RED)
        elif k == 2: rosa(im, cx, cy + 92 * s, .62 * s, 1, 0, RED, 200, False)
        elif k == 3: coroa(im, cx, cy + 14 * s, .8 * s)
        elif k == 4: [line(im, (cx - 70 * s, cy + (-36 + 24 * q) * s), (cx + 70 * s, cy + (-36 + 24 * q) * s), (150, 170, 210), max(2, 3 * s)) for q in range(4)]; pline(im, [(cx + a * s, cy + b * s) for a, b in ((-60, 30), (-30, -10), (0, -38), (30, 0), (60, 24))], YELLOW, 9 * s); [rrect(im, cx + (a - 10) * s, cy + (b - 10) * s, cx + (a + 10) * s, cy + (b + 10) * s, 2, WHITE) for a, b in ((-60, 30), (-30, -10), (0, -38), (30, 0), (60, 24))]
        elif k == 5: [arc(im, (cx - 46 * s, cy), (24 + 26 * q) * s, (24 + 26 * q) * s, -48, 48, (YELLOW, ORANGE, WHITE)[q % 3], 10 * s) for q in range(4)]; circ(im, (cx - 50 * s, cy), 15 * s, WHITE)
        elif k == 6: freira(im, cx, cy + 34 * s, .5 * s, 'canta', 0, (54, 40, 92), (30, 24, 58), SKINS[3], True)
    poly(im, A, (16, 10, 18), max(5, w // 26)); return np.dstack([im, cv2.dilate(m[..., 0], np.ones((9, 9), np.uint8))])
def vitral(im, x, y, w, h, k, q=1.0, icon=False, a=1.0):
    """janela em arco, base em (x, y); q = quanto da luz já acendeu"""
    sp = _vit(k, int(w), int(h), icon)
    if q < .99: sp = sp.copy(); sp[..., :3] = (sp[..., :3] * (.22 + .78 * q)).astype(np.uint8)
    blit(im, sp, x, y + 12, a, 'cb')
def pauta(im, x0, x1, y, gap=26, n=4, c=(190, 150, 130)): [line(im, (x0, y + (k - (n - 1) / 2) * gap), (x1, y + (k - (n - 1) / 2) * gap), c, 3) for k in range(n)]
DEG = {60: -1, 62: 0, 64: 1, 65: 2, 67: 3, 69: 4, 71: 5, 72: 6, 74: 7, 76: 8}
def canto_(im, voz, x0, x1, y, gap, d, c=YELLOW, sz=15, fim=None):
    """notas quadradas na pauta, acesas conforme são cantadas; d = tempo do canto (s)"""
    T_ = sum(q for _, q in voz); t = 0; ant = None; pos = []
    for m, q in voz: pos.append((lerp(x0, x1, (t + q * .3) / T_), y + (3.5 - DEG[m]) * gap / 2, t, q)); t += q
    for k, (x, yy, t0, q) in enumerate(pos):
        if d >= t0 - .02:
            if ant: line(im, ant, (x, yy), mix(c, INK, .25), 5)
            ant = (x, yy)
    for x, yy, t0, q in pos: on = t0 <= d < t0 + q; z = sz * (1.45 if on else 1); rrect(im, x - z, yy - z, x + z, yy + z, 3, (WHITE if on else c) if d >= t0 - .02 else mix(MID, BG, .3))
    if 0 <= d <= T_: x = lerp(x0, x1, d / T_); line(im, (x, y - gap * 2.6), (x, y + gap * 2.6), WHITE, 3)
def mosteiro(im, x, y, s=1.0, c=(186, 164, 150), luz=True):
    r = (120, 62, 58); rrect(im, x - 210 * s, y - 120 * s, x + 210 * s, y, 0, c); poly(im, [(x - 226 * s, y - 118 * s), (x + 226 * s, y - 118 * s), (x + 180 * s, y - 180 * s), (x - 180 * s, y - 180 * s)], r)
    for d, h in ((-190, 250), (190, 250), (0, 310)): rrect(im, x + (d - 38) * s, y - h * s, x + (d + 38) * s, y, 0, mix(c, WHITE, .16)); poly(im, [(x + (d - 48) * s, y - h * s), (x + (d + 48) * s, y - h * s), (x + d * s, y - (h + 92) * s)], r); line(im, (x + d * s, y - (h + 88) * s), (x + d * s, y - (h + 124) * s), GOLD, 5 * s); line(im, (x + (d - 11) * s, y - (h + 110) * s), (x + (d + 11) * s, y - (h + 110) * s), GOLD, 5 * s); [(rrect(im, x + (d - 12) * s, y - (h - 30 - 74 * j) * s, x + (d + 12) * s, y - (h - 72 - 74 * j) * s, 12 * s, (255, 220, 140) if luz else INK)) for j in range(2)]
    [rrect(im, x + (e - 15) * s, y - 92 * s, x + (e + 15) * s, y - 42 * s, 15 * s, (255, 220, 140) if luz else INK) for e in (-120, -76, 76, 120)]; rrect(im, x - 24 * s, y - 66 * s, x + 24 * s, y, 24 * s, (70, 42, 38))
def sino(im, x, y, s=1.0, t=0.0):
    a = 16 * math.sin(t * 4); f = lambda p: xf(p, x, y, s, a); circ(im, f([(0, 128)])[0], 15 * s, mix(GOLD, INK, .4)); poly(im, f([(-26, 0), (26, 0), (42, 60), (76, 118), (-76, 118), (-42, 60)]), GOLD); line(im, *f([(-78, 116), (78, 116)]), mix(GOLD, WHITE, .4), 9 * s); circ(im, f([(0, -6)])[0], 15 * s, GOLD, 7 * s)
def vela(im, x, y, s=1.0, t=0.0): rrect(im, x - 15 * s, y - 120 * s, x + 15 * s, y, 4 * s, (246, 236, 214)); layer(im, .22, lambda v: circ(v, (x, y - 150 * s), (56 + 4 * math.sin(t * 9)) * s, (255, 210, 120))); ell(im, (x + 2 * math.sin(t * 7) * s, y - 146 * s), 11 * s, 24 * s, ORANGE); ell(im, (x, y - 140 * s), 6 * s, 13 * s, (255, 240, 170)); rrect(im, x - 34 * s, y, x + 34 * s, y + 12 * s, 5 * s, GOLD)
def barco(im, x, y, s=1.0, t=0.0, c=(196, 60, 66)):
    y += 6 * math.sin(t * 1.7 + x) * s; line(im, (x, y - 8 * s), (x, y - 190 * s), (84, 54, 36), 9 * s); poly(im, [(x - 72 * s, y - 176 * s), (x + 72 * s, y - 176 * s), (x + 88 * s, y - 100 * s), (x + 70 * s, y - 40 * s), (x - 70 * s, y - 40 * s), (x - 54 * s, y - 100 * s)], (246, 236, 216)); rrect(im, x + 2 * s, y - 160 * s, x + 18 * s, y - 56 * s, 0, c); rrect(im, x - 36 * s, y - 122 * s, x + 56 * s, y - 106 * s, 0, c); poly(im, [(x - 130 * s, y - 34 * s), (x + 130 * s, y - 34 * s), (x + 92 * s, y + 34 * s), (x - 92 * s, y + 34 * s)], BROWN); [circ(im, (x + e * s, y - 2 * s), 8 * s, GOLD) for e in (-66, -22, 22, 66)]
def osso(im, x, y, s=1.0, a=0, c=(238, 230, 210)): line(im, *xf([(-50, 0), (50, 0)], x, y, s, a), c, 17 * s); [circ(im, xf([(d * 54, e * 11)], x, y, s, a)[0], 14 * s, c) for d in (-1, 1) for e in (-1, 1)]
def relicario(im, x, y, s=1.0): rrect(im, x - 130 * s, y - 90 * s, x + 130 * s, y, 4, GOLD); poly(im, [(x - 146 * s, y - 88 * s), (x + 146 * s, y - 88 * s), (x + 108 * s, y - 158 * s), (x - 108 * s, y - 158 * s)], mix(GOLD, WHITE, .25)); [(rrect(im, x + (d - 24) * s, y - 76 * s, x + (d + 24) * s, y - 12 * s, 22 * s, (92, 34, 60)), circ(im, (x + d * s, y - 108 * s), 9 * s, RED)) for d in (-84, 0, 84)]; line(im, (x, y - 158 * s), (x, y - 196 * s), GOLD, 7 * s); line(im, (x - 14 * s, y - 180 * s), (x + 14 * s, y - 180 * s), GOLD, 7 * s)
def huno(im, x, y, s=1.0, mood='raiva', t=0.0): busto(im, x, y, s, (112, 84, 58), SKINS[4], 'barba', mood, t); hy = y - 96 * s; poly(im, [(x - 70 * s, hy - 40 * s), (x + 70 * s, hy - 40 * s), (x + 10 * s, hy - 150 * s)], (92, 62, 44)); [circ(im, (x + d * s, hy - 42 * s), 19 * s, (170, 130, 92)) for d in range(-66, 67, 22)]
def ursula(im, x, y, s=1.0, mood='neutro', t=0.0): busto(im, x, y, s, (190, 44, 66), SKINS[3], 'longo', mood, t, hc=(150, 84, 44)); coroa(im, x, y - 176 * s, .62 * s)
RENO = [(7.6, 47.55), (7.8, 48.6), (8.45, 49.3), (8.27, 50.0), (7.9, 49.97), (7.6, 50.36), (7.1, 50.73), (6.96, 50.94), (6.76, 51.22), (6.2, 51.83), (4.4, 51.9)]
def codice(im, x, y, s=1.0, a=1.0, ilum=True):
    """livro manuscrito aberto, com pauta e letra inicial"""
    poly(im, xf([(-300, -150), (0, -130), (300, -150), (300, 170), (0, 192), (-300, 170)], x, y, s, 0), (104, 58, 40))
    for d in (-1, 1): poly(im, xf([(0, -122), (d * 140, -150), (d * 284, -138), (d * 284, 154), (d * 140, 148), (0, 178)], x, y, s, 0), (246, 234, 204) if d > 0 else (238, 224, 192))
    line(im, *xf([(0, -122), (0, 178)], x, y, s, 0), (170, 140, 104), 4 * s); r = np.random.RandomState(4)
    for d in (-1, 1):
        for j in range(3):
            yy = -92 + 82 * j; x0 = (34 if d > 0 else -260) + (62 if d < 0 and j == 0 and ilum else 0); x1 = 262 if d > 0 else -34; [line(im, *xf([(x0, yy + 11 * k), (x1, yy + 11 * k)], x, y, s, 0), (206, 120, 100), 2) for k in range(4)]; n = int((x1 - x0) / 23); v = np.clip(np.cumsum(r.randint(-2, 3, n)), -3, 3); [rrect(im, *(lambda p: (p[0] - 5 * s, p[1] - 5 * s, p[0] + 5 * s, p[1] + 5 * s))(xf([(x0 + 10 + 23 * i, yy + 16 + 5 * v[i])], x, y, s, 0)[0]), 1, INK) for i in range(n) if (i + j * n) / (3 * n) <= a]; line(im, *xf([(x0, yy + 50), (x1 - 20, yy + 50)], x, y, s, 0), (120, 90, 74), 6 * s)
    if ilum: p = xf([(-232, -72)], x, y, s, 0)[0]; rrect(im, p[0] - 27 * s, p[1] - 32 * s, p[0] + 27 * s, p[1] + 32 * s, 4, (40, 80, 160)); ell(im, p, 19 * s, 23 * s, RED); ell(im, p, 10 * s, 14 * s, GOLD)
def cadeado(im, x, y, s=1.0, c=GOLD): arc(im, (x, y - 40 * s), 42 * s, 50 * s, 180, 360, SILVER, 17 * s); [line(im, (x + d * 42 * s, y - 42 * s), (x + d * 42 * s, y - 10 * s), SILVER, 17 * s) for d in (-1, 1)]; rrect(im, x - 70 * s, y - 14 * s, x + 70 * s, y + 88 * s, 14 * s, c); circ(im, (x, y + 28 * s), 14 * s, INK); line(im, (x, y + 28 * s), (x, y + 58 * s), INK, 11 * s)
def bispo(im, x, y, s=1.0, mood='raiva', t=0.0): busto(im, x, y, s, (150, 40, 60), SKINS[1], 'velho', mood, t, (236, 230, 220)); hy = y - 96 * s; poly(im, [(x - 72 * s, hy - 40 * s), (x + 72 * s, hy - 40 * s), (x + 78 * s, hy - 104 * s), (x, hy - 184 * s), (x - 78 * s, hy - 104 * s)], (246, 240, 228)); rrect(im, x - 9 * s, hy - 160 * s, x + 9 * s, hy - 42 * s, 0, GOLD); rrect(im, x - 74 * s, hy - 58 * s, x + 74 * s, hy - 40 * s, 3, GOLD)
def alaude(im, x, y, s=1.0, a=24): f = lambda p: xf(p, x, y, s, a); poly(im, f([(-12, -190), (12, -190), (14, -60), (-14, -60)]), BROWN); poly(im, f([(math.sin(q) * 72 * (1 if abs(q) > 1.2 else .9), 26 - math.cos(q) * 100) for q in np.linspace(-math.pi, math.pi, 30)]), (206, 140, 70)); circ(im, f([(0, 16)])[0], 23 * s, INK); [line(im, *f([(d, -186), (d, 86)]), (240, 230, 210), 2) for d in (-6, 0, 6)]; line(im, *f([(-30, 88), (30, 88)]), INK, 8 * s); poly(im, f([(-16, -190), (16, -190), (46, -226), (20, -236)]), INK)
def violino(im, x, y, s=1.0, a=20, arc_=0.0): rabeca(im, x, y, s, a, arc_)
