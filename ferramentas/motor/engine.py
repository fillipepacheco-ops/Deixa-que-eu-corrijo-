import math, re, json
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 30
GF = '/usr/share/fonts/truetype/google-fonts/'
FONTS = {'bold': GF + 'Poppins-Bold.ttf', 'med': GF + 'Poppins-Medium.ttf', 'reg': GF + 'Poppins-Regular.ttf', 'anton': GF + 'ofl/anton/Anton-Regular.ttf', 'it': GF + 'Poppins-Italic.ttf'}
# paleta "vinho e pergaminho"
BG = (12, 16, 48); BG2 = (24, 74, 84)
PURPLE = (92, 80, 200); LILAC = (190, 184, 240); ORANGE = (255, 122, 48); CYAN = (64, 196, 224); YELLOW = (255, 206, 64)
RED = (238, 66, 72); GREEN = (84, 200, 120); WHITE = (248, 248, 250); GREY = (160, 172, 188); DARK = (14, 24, 60); MID = (92, 104, 150)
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
    alpha = min(1.0, alpha)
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
    """verde de mata que desce para o barro, com curvas de rio bem suaves"""
    y = np.linspace(0, 1, h)[:, None, None]; c1, c2 = np.array(BG, np.float32), np.array(BG2, np.float32)
    img = np.ascontiguousarray(np.clip(np.repeat(c1 + (c2 - c1) * y ** 1.5, w, 1) + np.random.RandomState(1).uniform(-.5, .5, (h, w, 1)), 0, 255).astype(np.uint8)); lay = img.copy()
    for k in range(-2, h // 90 + 3): pline(lay, [(x, 90 * k + 46 * math.sin(x / 210 + k * .35) + 18 * math.sin(x / 90)) for x in range(-20, w + 40, 20)], (190, 236, 214), 6)
    return cv2.addWeighted(lay, .06, img, .94, 0)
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

# ---------------- objetos novos (Corelli: orquestra barroca) ----------------
VERNIZ = (176, 84, 40); PERUCA = (232, 226, 216)
def viol(im, x, y, s=1.0, a=0, c=VERNIZ, pin=False):
    """violino (pin=False) ou violoncelo (pin=True), braço para cima, centro no corpo"""
    f = lambda p: xf(p, x, y, s, a); dk = mix(c, INK, .45); P_ = lambda p: f([p])[0]
    if pin: line(im, P_((0, 90)), P_((0, 132)), SILVER, 6 * s)
    for k, cc in ((1, dk), (.88, c)):
        circ(im, P_((0, -30)), 41 * s * k, cc); circ(im, P_((0, 46)), 53 * s * k, cc); poly(im, f([(-30 * k, -40), (30 * k, -40), (25 * k, 4), (40 * k, 40), (-40 * k, 40), (-25 * k, 4)]), cc)
    circ(im, P_((-14, -34)), 13 * s, mix(c, WHITE, .16)); circ(im, P_((-18, 52)), 16 * s, mix(c, WHITE, .16))
    for d in (-1, 1): pline(im, f([(d * 17, -4), (d * 21, 6), (d * 18, 16), (d * 23, 28)]), INK, 4 * s)
    poly(im, f([(-7, -190), (7, -190), (9, -6), (-9, -6)]), INK); circ(im, P_((0, -200)), 13 * s, dk); circ(im, P_((0, -200)), 5 * s, c); [line(im, P_((d * 18, -180 + k * 14)), P_((0, -180 + k * 14)), dk, 5 * s) for k, d in enumerate((-1, 1, -1, 1))]
    poly(im, f([(-10, 88), (10, 88), (6, 50), (-6, 50)]), INK); line(im, P_((-14, 24)), P_((14, 24)), (240, 214, 160), 6 * s); [line(im, P_((d, -184)), P_((d * 1.5, 56)), (240, 232, 214), 1.6 * s) for d in (-4, -1.4, 1.4, 4)]
def arcada(im, a, b, s=1.0, c=(120, 66, 34)):
    """arco (de tocar), do talão a até a ponta b"""
    L = max(1, math.hypot(b[0] - a[0], b[1] - a[1])); n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L); m = [(lerp(a[0], b[0], k / 10) + n[0] * (10 + 12 * math.sin(k / 10 * math.pi)) * s, lerp(a[1], b[1], k / 10) + n[1] * (10 + 12 * math.sin(k / 10 * math.pi)) * s) for k in range(11)]
    line(im, a, b, (246, 238, 220), 5 * s); pline(im, m, c, 8 * s); line(im, a, m[0], INK, 12 * s); line(im, b, m[-1], c, 7 * s)
def peruca(im, x, y, s=1.0, c=(120, 30, 44), hc=(78, 50, 34), skin=SKINS[3], mood='neutro', t=0.0, longa=True):
    """busto barroco original: peruca cacheada, casaca e lenço de renda"""
    hx, hy = x, y - 96 * s; hd = mix(hc, INK, .28); hl = mix(hc, WHITE, .2); n = 6 if longa else 3
    [circ(im, (hx + d * (78 + 10 * (k % 2)) * s, hy + (-52 + 37 * k) * s), 35 * s, hd) for k in range(n) for d in (-1, 1)]; rrect(im, hx - 78 * s, hy - 66 * s, hx + 78 * s, hy + (120 if longa else 50) * s, 40 * s, hd)
    poly(im, [(x - 40 * s, y - 14 * s), (x + 40 * s, y - 14 * s), (x + 142 * s, y + 34 * s), (x + 182 * s, y + 96 * s), (x + 190 * s, y + 190 * s), (x - 190 * s, y + 190 * s), (x - 182 * s, y + 96 * s), (x - 142 * s, y + 34 * s)], c)
    [line(im, (x + d * 46 * s, y + 14 * s), (x + d * 62 * s, y + 190 * s), GOLD, 7 * s) for d in (-1, 1)]; [circ(im, (x + d * 80 * s, y + (70 + 38 * k) * s), 7 * s, GOLD) for k in range(3) for d in (-1, 1)]
    rrect(im, x - 28 * s, y - 50 * s, x + 28 * s, y + 10 * s, 8 * s, mix(skin, INK, .18)); [ell(im, (x, y + (14 + 30 * k) * s), (40 - 5 * k) * s, 25 * s, mix(WHITE, GREY, .12 * k)) for k in (2, 1, 0)]
    ell(im, (hx, hy), 62 * s, 76 * s, skin)
    for k in range(n):
        for d in (-1, 1): q = (hx + d * (72 + 8 * (k % 2) + 2 * math.sin(t * 1.4 + k)) * s, hy + (-46 + 36 * k) * s); circ(im, q, 28 * s, hc); arc(im, q, 15 * s, 15 * s, 30, 280, hd, 5 * s); circ(im, (q[0] - 8 * s, q[1] - 9 * s), 6 * s, hl)
    for d in (-1, 1): [circ(im, (hx + d * (13 + 24 * k) * s, hy + (-76 + 9 * k * k) * s), 25 * s, hc) for k in range(3)]; arc(im, (hx + d * 28 * s, hy - 74 * s), 19 * s, 15 * s, 190, 350, hl, 5 * s)
    line(im, (hx, hy - 98 * s), (hx, hy - 60 * s), hd, 5 * s)
    bl = 1 if (t % 3.7) > .12 else .15; mc = (150, 58, 58); my = hy + 38 * s
    for d in (-1, 1): ell(im, (hx + d * 25 * s, hy - 4 * s), 12 * s, 8 * s * bl, WHITE); circ(im, (hx + d * 25 * s, hy - 3 * s), 6 * s * max(.3, bl), INK); line(im, (hx + d * 12 * s, hy - 23 * s), (hx + d * 40 * s, hy - 25 * s), mix(hd, INK, .3) if sum(hc) < 500 else (120, 100, 84), 6 * s)
    line(im, (hx, hy), (hx - 7 * s, hy + 20 * s), mix(skin, INK, .3), 4 * s)
    if mood == 'riso': arc(im, (hx, my - 7 * s), 20 * s, 12 * s, 10, 170, mc, 6 * s)
    elif mood == 'fala': ell(im, (hx, my), 14 * s, (4 + 8 * abs(math.sin(t * 7))) * s, (90, 30, 34))
    else: line(im, (hx - 14 * s, my), (hx + 14 * s, my), mc, 6 * s)
def corelli(im, x, y, s=1.0, mood='neutro', t=0.0): peruca(im, x, y, s, (40, 52, 84), (74, 46, 32), SKINS[3], mood, t)
def handel(im, x, y, s=1.0, mood='neutro', t=0.0): peruca(im, x, y, s, (150, 44, 52), PERUCA, SKINS[3], mood, t)
def cardeal(im, x, y, s=1.0, mood='neutro', t=0.0, hc=(70, 52, 44)):
    busto(im, x, y, s, (176, 28, 44), SKINS[3], 'curto', mood, t, GOLD, hc); hy = y - 96 * s; poly(im, [(x - 62 * s, hy - 42 * s), (x + 62 * s, hy - 42 * s), (x + 72 * s, hy - 112 * s), (x - 72 * s, hy - 112 * s)], (196, 34, 50)); line(im, (x, hy - 42 * s), (x, hy - 112 * s), (130, 18, 34), 6 * s); circ(im, (x, hy - 116 * s), 11 * s, (196, 34, 50))
def rainha(im, x, y, s=1.0, mood='neutro', t=0.0): busto(im, x, y, s, (60, 84, 160), SKINS[3], 'longo', mood, t, GOLD, (120, 74, 40)); coroa(im, x, y - 178 * s, .68 * s)
CASACAS = [(150, 44, 56), (44, 84, 140), (52, 112, 84), (120, 70, 140), (168, 104, 44), (60, 62, 92)]
def musico(im, x, y, s=1.0, k='violino', t=0.0, i=0, toca=1.0, vel=3.2):
    """músico barroco (busto e instrumento); toca = 0 parado, 1 tocando"""
    c = CASACAS[i % 6]; sk = SKINS[(3, 1, 3, 4)[i % 4]]; b = math.sin(t * vel + i * .25) * toca; y += 3 * s * math.sin(t * 2 + i) * toca; hc = PERUCA if i % 3 != 1 else (96, 64, 42)
    [circ(im, (x + d * 33 * s, y + (-92 + 22 * j) * s), 18 * s, hc) for j in range(4) for d in (-1, 1)]
    rrect(im, x - 56 * s, y - 40 * s, x + 56 * s, y + 90 * s, 34 * s, c); line(im, (x, y - 30 * s), (x, y + 88 * s), GOLD, 4 * s); circ(im, (x, y - 76 * s), 31 * s, sk); [circ(im, (x + d * 13 * s, y + (-104 + 5 * abs(d)) * s), 17 * s, hc) for d in (-1.7, -.6, .6, 1.7)]
    [circ(im, (x + d * 11 * s, y - 76 * s), 3.4 * s, INK) for d in (-1, 1)]; arc(im, (x, y - 66 * s), 9 * s, 6 * s, 20, 160, (150, 58, 58), 3 * s); [ell(im, (x, y + (-36 + 13 * j) * s), (19 - 4 * j) * s, 11 * s, WHITE) for j in (1, 0)]
    if k == 'cello':
        viol(im, x + 4 * s, y + 78 * s, 1.02 * s, 8, pin=True); p = (x + 6 * s, y + 88 * s); arcada(im, (p[0] - (96 - 40 * b) * s, p[1] + 10 * s), (p[0] + (84 + 40 * b) * s, p[1] - 14 * s), .9 * s); circ(im, (p[0] - (96 - 40 * b) * s, p[1] + 8 * s), 14 * s, sk); circ(im, (x - 6 * s, y - 14 * s), 13 * s, sk)
    elif k == 'baixo':
        viol(im, x + 4 * s, y + 60 * s, 1.35 * s, 6, (120, 60, 36), True); p = (x + 6 * s, y + 74 * s); arcada(im, (p[0] - (96 - 40 * b) * s, p[1] + 8 * s), (p[0] + (84 + 40 * b) * s, p[1] - 8 * s), .9 * s); circ(im, (p[0] - (96 - 40 * b) * s, p[1] + 8 * s), 14 * s, sk)
    else:
        z = .56 if k == 'violino' else .66; viol(im, x + 34 * s, y - 22 * s, z * s, 78); q = (x + 34 * s, y - 24 * s); arcada(im, (q[0] - (30 + 34 * b) * s, q[1] + (78 - 14 * b) * s), (q[0] + (26 - 22 * b) * s, q[1] + (-62 - 20 * b) * s), .72 * s); circ(im, (q[0] - (30 + 34 * b) * s, q[1] + (80 - 14 * b) * s), 13 * s, sk); circ(im, (x + 118 * s, y - 4 * s), 12 * s, sk)
def trio(im, x, y, s=1.0, t=0.0, on=1.0, gap=250, vel=3.2):
    f = lambda v: (musico(v, x - gap * s, y, s, 'violino', t, 0, on, vel), musico(v, x, y, s, 'violino', t + .8, 1, on, vel), musico(v, x + gap * s, y - 10 * s, s, 'cello', t + .3, 2, on, vel * 1.6)); layer(im, .34 + .66 * on, f)
def turma(im, x, y, s=1.0, t=0.0, on=1.0, n=(5, 6), gap=190, vel=3.2):
    """ripieno: fileiras de cordas"""
    def f(v):
        for r, m in enumerate(n):
            for j in range(m): musico(v, x + (j - (m - 1) / 2) * gap * s, y + r * 150 * s, s, ('baixo' if j == m - 1 else 'violino') if r == 0 else ('cello' if j == m - 1 else 'viola' if j == m - 2 else 'violino'), t, j + 2 * r, on, vel)
    layer(im, .30 + .70 * on, f)
def cravo_(im, x, y, s=1.0, t=0.0, on=1.0):
    """cravo visto de frente/lado, tampa aberta"""
    c = (52, 104, 96); poly(im, [(x - 200 * s, y - 60 * s), (x + 190 * s, y - 60 * s), (x + 250 * s, y - 250 * s), (x - 90 * s, y - 250 * s)], mix(c, INK, .25)); poly(im, [(x - 182 * s, y - 70 * s), (x + 176 * s, y - 70 * s), (x + 228 * s, y - 238 * s), (x - 82 * s, y - 238 * s)], (214, 170, 100)); sun(im, x + 70 * s, y - 160 * s, 24 * s, t * .3, (236, 200, 130))
    rrect(im, x - 210 * s, y - 62 * s, x + 200 * s, y + 20 * s, 6 * s, c); rrect(im, x - 210 * s, y - 62 * s, x + 200 * s, y + 20 * s, 6 * s, GOLD, 4 * s); n = 17
    for k in range(n): pr = on and (k * 7 + int(t * 3.8) * 5) % n < 3; rrect(im, x + (-190 + 21.5 * k) * s, y + (-22 + 5 * pr) * s, x + (-171 + 21.5 * k) * s, y + (14 + 5 * pr) * s, 2, (40, 28, 26) if not pr else YELLOW)
    [rrect(im, x + (-182 + 21.5 * k) * s, y - 24 * s, x + (-170 + 21.5 * k) * s, y - 4 * s, 1, (244, 236, 216)) for k in range(n - 1) if k % 7 not in (2, 6)]; [poly(im, [(x + d * s - 12 * s, y + 20 * s), (x + d * s + 12 * s, y + 20 * s), (x + d * s + 6 * s, y + 150 * s), (x + d * s - 6 * s, y + 150 * s)], GOLD) for d in (-180, 170)]
def lustre(im, x, y, s=1.0, t=0.0):
    line(im, (x, 0), (x, y), GOLD, 4 * s); circ(im, (x, y), 15 * s, GOLD); [(arc(im, (x + d * 50 * s, y), 50 * s, 34 * s, 0, 180, GOLD, 6 * s)) for d in (-1, 1)]; arc(im, (x, y), 58 * s, 44 * s, 0, 180, GOLD, 5 * s); [vela(im, x + d * s, y - 4 * s, .38 * s, t + d) for d in (-100, -56, 0, 56, 100)]
@lru_cache(1)
def _salao():
    im = grad_((20, 48, 62), (28, 74, 80)); cy = 720
    for k in range(5): x = 192 + 384 * k; rrect(im, x - 150, 110, x + 150, 640, 6, (26, 62, 74)); rrect(im, x - 150, 110, x + 150, 640, 6, (150, 122, 66), 5); rrect(im, x - 128, 132, x + 128, 618, 6, (96, 92, 68), 2); arc(im, (x, 132), 60, 30, 0, 180, (150, 122, 66), 4)
    cv2.rectangle(im, (0, 0), (W, 60), (116, 92, 52), -1); cv2.rectangle(im, (0, 60), (W, 74), (176, 140, 76), -1); cv2.rectangle(im, (0, cy - 40), (W, cy), (92, 60, 40), -1); cv2.rectangle(im, (0, cy), (W, H), (104, 68, 44), -1)
    for k in range(-14, 15): line(im, (960 + k * 110, cy), (960 + k * 260, H), (84, 54, 36), 3)
    for y in (760, 820, 905, 1010): line(im, (0, y), (W, y), (84, 54, 36), 3)
    return im
def salao(im, t=0.0, lus=(480, 1440), escuro=0.0):
    im[:] = _salao(); [lustre(im, x, 170, 1.0, t) for x in lus]
    if escuro > 0: im[:] = cv2.convertScaleAbs(im, alpha=1 - escuro)
def nota(im, x, y, s=1.0, c=INK, haste=1, col=0): ell(im, (x, y), 15 * s, 11 * s, c, -20); line(im, (x + (13 if haste > 0 else -13) * s, y - 3 * s * haste), (x + (13 if haste > 0 else -13) * s, y - 74 * s * haste), c, 4 * s); line(im, (x + 13 * s, y - 74 * s), (x + 34 * s, y - 44 * s), c, 6 * s) if col else None
def partitura(im, x, y, s=1.0, a=0, tit='CONCERTO GROSSO', rep=False, n=4, c=(248, 238, 212)):
    f = lambda p: xf([p], x, y, s, a)[0]; poly(im, xf([(-190, -260), (190, -260), (190, 260), (-190, 260)], x + 8 * s, y + 10 * s, s, a), (6, 16, 24)); poly(im, xf([(-190, -260), (190, -260), (190, 260), (-190, 260)], x, y, s, a), c); T(im, tit, *f((0, -218)), int(36 * s), (90, 50, 30), 'anton', maxw=int(330 * s)) if tit and abs(a) < 3 else None; r = np.random.RandomState(9)
    for j in range(n):
        y0 = -150 + 104 * j; [line(im, f((-160, y0 + 11 * k)), f((160, y0 + 11 * k)), (120, 96, 76), 2 * s) for k in range(5)]; v = np.clip(np.cumsum(r.randint(-2, 3, 10)), -3, 3)
        for i in range(10):
            p = f((-126 + 28 * i, y0 + 22 + 5.5 * v[i])); ell(im, p, 7.5 * s, 5.6 * s, INK, -20); line(im, f((-119 + 28 * i, y0 + 22 + 5.5 * v[i])), f((-119 + 28 * i, y0 - 12 + 5.5 * v[i])), INK, 2.4 * s)
            if i % 2: line(im, f((-119 + 28 * (i - 1), y0 - 12 + 5.5 * v[i - 1])), f((-119 + 28 * i, y0 - 12 + 5.5 * v[i])), INK, 5 * s)
        if rep and j == 1: [line(im, f((160 - e, y0)), f((160 - e, y0 + 44)), INK, (6 if e == 0 else 3) * s) for e in (0, 9)]
def ovelha(im, x, y, s=1.0, t=0.0, d=1):
    [rrect(im, x + (e - 5) * s, y - 30 * s, x + (e + 5) * s, y, 3 * s, INK) for e in (-34, -14, 16, 36)]; [circ(im, (x + 40 * s * math.cos(a), y + (-52 + 24 * math.sin(a)) * s), 24 * s, (240, 238, 230)) for a in np.linspace(0, 6.28, 9)[:-1]]; ell(im, (x, y - 52 * s), 44 * s, 28 * s, (246, 244, 238)); hx = x + d * 62 * s; hy = y + (-62 + 4 * math.sin(t * 1.3 + x)) * s; ell(im, (hx, hy), 19 * s, 24 * s, (70, 58, 60), -20 * d); circ(im, (hx + 4 * d * s, hy - 6 * s), 3.5 * s, WHITE); circ(im, (hx - 6 * d * s, hy - 22 * s), 13 * s, (246, 244, 238))
def pastor(im, x, y, s=1.0, t=0.0, c=(150, 104, 62)):
    """pastor com gaita de foles"""
    rrect(im, x - 46 * s, y - 130 * s, x + 46 * s, y + 10 * s, 30 * s, c); [rrect(im, x + (d - 12) * s, y, x + (d + 12) * s, y + 70 * s, 6 * s, (84, 60, 48)) for d in (-20, 20)]; circ(im, (x, y - 168 * s), 30 * s, SKINS[1]); ell(im, (x, y - 188 * s), 56 * s, 12 * s, (92, 64, 40)); rrect(im, x - 28 * s, y - 218 * s, x + 28 * s, y - 188 * s, 12 * s, (92, 64, 40)); q = 1 + .05 * math.sin(t * 2.4); ell(im, (x + 26 * s, y - 88 * s), 44 * s * q, 32 * s * q, (176, 44, 56)); [line(im, (x + 40 * s, y - 108 * s), (x + (70 + 24 * k) * s, y - (186 - 24 * k) * s), INK, 8 * s) for k in range(2)]; line(im, (x + 4 * s, y - 150 * s), (x + 20 * s, y - 104 * s), INK, 6 * s); line(im, (x + 20 * s, y - 66 * s), (x + 4 * s, y - 14 * s), INK, 9 * s)
def metronomo(im, x, y, s=1.0, t=0.0, v=7.0):
    poly(im, [(x - 46 * s, y - 210 * s), (x + 46 * s, y - 210 * s), (x + 104 * s, y), (x - 104 * s, y)], (140, 78, 44)); poly(im, [(x - 30 * s, y - 188 * s), (x + 30 * s, y - 188 * s), (x + 62 * s, y - 50 * s), (x - 62 * s, y - 50 * s)], (240, 222, 180)); a = 24 * math.sin(t * v); b = xf([(0, 0), (0, -210), (0, -140)], x, y - 44 * s, s, a); line(im, b[0], b[1], INK, 7 * s); rrect(im, b[2][0] - 17 * s, b[2][1] - 14 * s, b[2][0] + 17 * s, b[2][1] + 14 * s, 4 * s, RED); rrect(im, x - 118 * s, y - 34 * s, x + 118 * s, y + 6 * s, 6 * s, (108, 58, 34))
def velocimetro(im, x, y, r, q, c=GREEN): arc(im, (x, y), r, r, 180, 360, MID, r * .16); arc(im, (x, y), r, r, 180, 180 + 180 * q, c, r * .16); a = math.radians(180 + 180 * q); line(im, (x, y), (x + r * .76 * math.cos(a), y + r * .76 * math.sin(a)), WHITE, r * .06); circ(im, (x, y), r * .1, WHITE)
def ouvido(im, x, y, s=1.0, c=SKINS[3]): ell(im, (x, y - 20 * s), 62 * s, 78 * s, c); ell(im, (x - 12 * s, y + 46 * s), 32 * s, 38 * s, c); arc(im, (x, y - 20 * s), 40 * s, 54 * s, 150, 400, mix(c, INK, .4), 10 * s); arc(im, (x - 6 * s, y - 8 * s), 20 * s, 28 * s, 160, 420, mix(c, INK, .4), 9 * s)
def etiqueta(im, x, y, s=1.0, tx='HWV 324', c=YELLOW, a=0):
    f = lambda p: xf(p, x, y, s, a); poly(im, f([(-170, -46), (150, -46), (150, 46), (-170, 46), (-210, 0)]), c); circ(im, f([(-172, 0)])[0], 10 * s, INK); T(im, tx, *f([(0, 0)])[0], int(66 * s), INK, 'anton')

# ---------- Tiro ao Álvaro: quermesse, personagens, instrumentos de samba, peças de letra ----------
def alvo(im, x, y, r, furos=0, tomb=0.0, c=RED, seed=3):
    """alvo redondo; tomb 0..1 = tombando para trás; furos = nº de marcas"""
    k = math.cos(tomb * math.pi / 2 * .96); [ell(im, (x, y + r * (1 - k)), r * q, max(1.2, r * q * k), WHITE if j % 2 else c) for j, q in enumerate((1, .8, .6, .4, .2))]
    if k > .5: g = np.random.RandomState(seed); [circ(im, (x + r * d * math.cos(a), y + r * d * math.sin(a)), r * .055, INK) for d, a in [(math.sqrt(g.uniform(.02, .7)), g.uniform(0, 6.28)) for _ in range(furos)]]
def flecha(im, p, a=0.0, s=1.0, c=YELLOW, cor=False):
    """flecha com a ponta em p, apontando para o ângulo a (graus)"""
    f = lambda q: xf(q, p[0], p[1], s, a); line(im, *f([(-170, 0), (-20, 0)]), (226, 196, 150), 8 * s); [poly(im, f([(-180 + k, 0), (-150 + k, 0), (-168 + k, d * 22), (-198 + k, d * 22)]), RED if k else WHITE) for k in (0, 22) for d in (-1, 1)]
    coracao(im, *f([(-18, 0)])[0], .42 * s, c) if cor else poly(im, f([(0, 0), (-40, -18), (-30, 0), (-40, 18)]), c)
def voa(im, a, b, q, s=1.0, c=YELLOW, cor=False, arc_=60):
    if q <= 0: return
    q = min(q, 1); f = lambda z: (lerp(a[0], b[0], z), lerp(a[1], b[1], z) - arc_ * math.sin(math.pi * z)); p, o = f(q), f(max(0, q - .03)) if q > 0 else a; p2 = f(min(1.03, q + .03)); flecha(im, p, math.degrees(math.atan2(p2[1] - o[1], p2[0] - o[0])), s, c, cor)
def cara(im, x, y, s=1.0, c=CYAN, skin=SKINS[1], cab='curto', mood='neutro', t=0.0, hat=None, hc=(36, 26, 28), gola=True, peito=0, furos=0, dx=0.0):
    """personagem moderno (busto, base em y+190s). cab curto|longo|coque|careca|cacho; hat palha|feltro|bone; mood riso|bobo|triste|raiva|medo|fala|neutro|canta; peito = raio do alvo na camisa"""
    hx, hy = x, y - 92 * s + 3 * s * math.sin(t * 2.2); dk = mix(skin, INK, .28)
    if cab == 'longo': rrect(im, hx - 86 * s, hy - 60 * s, hx + 86 * s, hy + 130 * s, 56 * s, hc)
    if cab == 'cacho': [circ(im, (hx + 82 * s * math.cos(a), hy - 6 * s + 82 * s * math.sin(a)), 30 * s, hc) for a in np.linspace(math.pi * .86, math.pi * 2.14, 11)]
    if cab == 'coque': circ(im, (hx, hy - 92 * s), 34 * s, hc)
    rrect(im, x - 128 * s, y + 6 * s, x + 128 * s, y + 250 * s, 70 * s, c); bgy = y + 190 * s; rrect(im, x - 30 * s, y - 40 * s, x + 30 * s, y + 30 * s, 12 * s, dk)
    if gola: [poly(im, [(x, y + 40 * s), (x + d * 46 * s, y + 2 * s), (x + d * 66 * s, y + 34 * s), (x + d * 30 * s, y + 62 * s)], mix(c, WHITE, .45)) for d in (-1, 1)]; [circ(im, (x, y + (80 + 36 * k) * s), 5 * s, mix(c, WHITE, .6)) for k in range(3)] if not peito else None
    if peito: alvo(im, x, y + 116 * s, peito * s, furos)
    [circ(im, (hx + d * 68 * s, hy + 6 * s), 16 * s, skin) for d in (-1, 1)]; ell(im, (hx, hy), 68 * s, 76 * s, skin)
    if cab != 'careca': poly(im, [(hx + 70 * s * math.cos(a), hy - 12 * s + 68 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 20)] + [(hx + 50 * s, hy - 34 * s), (hx - 10 * s, hy - 44 * s), (hx - 52 * s, hy - 26 * s)], hc)
    if hat == 'palha': ell(im, (hx, hy - 48 * s), 108 * s, 17 * s, (226, 190, 110)); rrect(im, hx - 62 * s, hy - 104 * s, hx + 62 * s, hy - 46 * s, 8 * s, (240, 208, 130)); rrect(im, hx - 62 * s, hy - 70 * s, hx + 62 * s, hy - 50 * s, 2, RED)
    if hat == 'roca': ell(im, (hx, hy - 44 * s), 124 * s, 22 * s, (196, 160, 92)); poly(im, [(hx - 66 * s, hy - 46 * s), (hx - 54 * s, hy - 96 * s), (hx, hy - 110 * s), (hx + 54 * s, hy - 96 * s), (hx + 66 * s, hy - 46 * s)], (212, 176, 106)); line(im, (hx - 62 * s, hy - 56 * s), (hx + 62 * s, hy - 56 * s), (150, 114, 62), 9 * s)
    if hat == 'lenco': poly(im, [(hx + 74 * s * math.cos(a_), hy - 20 * s + 62 * s * math.sin(a_)) for a_ in np.linspace(math.pi, 2 * math.pi, 18)], mix(c, WHITE, .75)); circ(im, (hx + 60 * s, hy - 40 * s), 16 * s, mix(c, WHITE, .6))
    if hat == 'feltro': ell(im, (hx, hy - 46 * s), 104 * s, 18 * s, (74, 62, 84)); poly(im, [(hx - 62 * s, hy - 46 * s), (hx - 52 * s, hy - 112 * s), (hx - 8 * s, hy - 100 * s), (hx + 50 * s, hy - 114 * s), (hx + 62 * s, hy - 46 * s)], (92, 78, 104)); rrect(im, hx - 62 * s, hy - 68 * s, hx + 62 * s, hy - 48 * s, 2, INK)
    if hat == 'bone': poly(im, [(hx + 72 * s * math.cos(a), hy - 34 * s + 56 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)], (60, 70, 96)); rrect(im, hx - 76 * s, hy - 44 * s, hx + 76 * s, hy - 26 * s, 6 * s, INK); star5(im, hx, hy - 60 * s, 15 * s, GOLD)
    bl = .15 if (t % 3.7) < .12 else 1; bi, bo = {'raiva': (9, -9), 'triste': (-9, 6), 'medo': (-12, -4), 'riso': (-5, -4), 'bobo': (-8, -4)}.get(mood, (0, 0))
    for d in (-1, 1):
        if mood == 'canta': arc(im, (hx + d * 28 * s, hy - 6 * s), 14 * s, 9 * s, 10, 170, mix(skin, INK, .7), 5 * s)
        elif mood == 'bobo': coracao(im, hx + d * 28 * s, hy - 2 * s, (.24 + .03 * math.sin(t * 5)) * s, RED)
        else: ell(im, (hx + d * 28 * s, hy - 2 * s), 13 * s, 10 * s * bl, WHITE); circ(im, (hx + d * 28 * s + dx * 5 * s, hy - 1 * s), 7 * s * max(.3, bl), INK)
        line(im, (hx + d * 14 * s, hy + (-27 + bi) * s), (hx + d * 44 * s, hy + (-27 + bo) * s), mix(hc, INK, .4), 7 * s); circ(im, (hx + d * 44 * s, hy + 24 * s), 10 * s, mix(skin, RED, .35 if sum(skin) > 380 else .07))
    line(im, (hx, hy + 6 * s), (hx - 6 * s, hy + 20 * s), dk, 5 * s); my = hy + 40 * s; mc = (140, 40, 48) if sum(skin) > 380 else mix(skin, (70, 20, 26), .7)
    if mood in ('riso', 'bobo'): poly(im, [(hx + 26 * s * math.cos(a), my - 6 * s + 22 * s * math.sin(a)) for a in np.linspace(0, math.pi, 14)], mc); rrect(im, hx - 19 * s, my - 6 * s, hx + 19 * s, my, 1, WHITE)
    elif mood in ('triste', 'raiva'): arc(im, (hx, my + 10 * s), 20 * s, 12 * s, 195, 345, mc, 6 * s)
    elif mood == 'medo': ell(im, (hx, my), 11 * s, 14 * s, mc)
    elif mood in ('fala', 'canta'): ell(im, (hx, my), 15 * s, (5 + 12 * abs(math.sin(t * (7 if mood == 'fala' else 3.4)))) * s, mc)
    else: line(im, (hx - 15 * s, my), (hx + 15 * s, my), mc, 6 * s)
def apaixonado(im, x, y, s=1.0, mood='bobo', t=0.0, furos=7): cara(im, x, y, s, CYAN, SKINS[1], 'curto', mood, t, 'palha', peito=68, furos=furos)
def amada(im, x, y, s=1.0, mood='riso', t=0.0, dx=0.0): cara(im, x, y, s, (214, 62, 120), SKINS[0], 'cacho', mood, t, dx=dx); flor(im, x + 62 * s, y - 150 * s, 24 * s, YELLOW)
def toldo(im, x0, x1, y, h=74, n=10, cs=(RED, (250, 240, 224))):
    st = (x1 - x0) / n
    for k in range(n): c = cs[k % 2]; poly(im, [(x0 + 30 + k * (x1 - x0 - 60) / n, y - h), (x0 + 30 + (k + 1) * (x1 - x0 - 60) / n, y - h), (x0 + (k + 1) * st, y), (x0 + k * st, y)], c); poly(im, [(x0 + k * st + st / 2 + st / 2 * math.cos(a), y + st * .42 * math.sin(a)) for a in np.linspace(0, math.pi, 12)], mix(c, INK, .14))
def barraca(im, x, y, w=900, h=560, t=0.0, tomb=(), n=6, nome_='TIRO AO ALVO', r=None, cs=None, luz=True):
    """barraca de tiro ao alvo; base em y, centro x; tomb = quanto cada alvo já tombou"""
    x0, x1 = x - w / 2, x + w / 2; yt = y - h; rrect(im, x0 + 22, yt + 40, x1 - 22, y, 4, (54, 32, 62)); [rrect(im, xx - 14, yt + 20, xx + 14, y, 3, (150, 98, 58)) for xx in (x0 + 22, x1 - 22)]
    r = r or min(70, w / n * .36); ys = y - h * .30; tomb = list(tomb) + [0] * n; rrect(im, x0 + 36, ys, x1 - 36, ys + 16, 2, (176, 118, 70))
    for k in range(n): xx = x0 + w * (k + .5) / n * .9 + w * .05; alvo(im, xx, ys - r, r, 0, tomb[k], (cs or [RED] * n)[k])
    rrect(im, x0 - 6, y - h * .17, x1 + 6, y, 4, (128, 78, 48)); [line(im, (x0 + w * k / 8, y - h * .17), (x0 + w * k / 8, y), (104, 62, 40), 4) for k in range(1, 8)]; rrect(im, x0 - 18, y - h * .19, x1 + 18, y - h * .16, 4, (176, 118, 70)); toldo(im, x0 - 24, x1 + 24, yt + 96, 80, max(8, int(w / 90)))
    if nome_: zz = min(64, w / len(nome_) * 1.05); ww = font('anton', int(zz)).getlength(nome_) / 2 + 40; rrect(im, x - ww, yt - 58, x + ww, yt + 32, 14, INK); rrect(im, x - ww, yt - 58, x + ww, yt + 32, 14, YELLOW, 5); T(im, nome_, x, yt - 14, int(zz), YELLOW, 'anton')
    if luz: [circ(im, (x0 + w * k / 11, yt + 150 + 10 * math.sin(k * 1.9)), 8, YELLOW if int(t * 3 + k) % 2 else (150, 110, 60)) for k in range(12)]
def garoa(im, t, x0=0, x1=W, y0=0, y1=H, n=70, a=.45, seed=8):
    """garoa: chuvinha fina que cai devagar"""
    g = np.random.RandomState(seed); lay = im.copy()
    for _ in range(n): px, py, v, L = g.uniform(x0, x1), g.uniform(0, 1), g.uniform(170, 260), g.uniform(10, 20); yy = y0 + (py * (y1 - y0) + t * v) % (y1 - y0); line(lay, (px, yy), (px - 3, min(y1, yy + L)), (200, 214, 246), 3)
    cv2.addWeighted(lay, a, im, 1 - a, 0, dst=im)
@lru_cache(4)
def _sampa(k):
    im = np.zeros((H, W, 3), np.uint8); im[:] = grad_((18, 20, 52), (112, 52, 96)) if k == 0 else grad_((52, 60, 104), (206, 140, 120)); g = np.random.RandomState(7 + k)
    for dep, (c, yb) in enumerate((((44, 38, 82), 620), ((32, 28, 64), 720))):
        x = -30
        while x < W + 30:
            w_, h_ = g.randint(80, 170), g.randint(150, 420) if dep == 0 else g.randint(90, 260); rrect(im, x, yb - h_, x + w_, 900, 3, c)
            [rrect(im, xx, yy, xx + 12, yy + 17, 1, mix((255, 208, 120), c, .45) if g.rand() < .22 else mix(c, INK, .3)) for xx in range(int(x + 14), int(x + w_ - 18), 28) for yy in range(int(yb - h_ + 18), 880, 34)]; x += w_ + g.randint(6, 30)
    bgfill_(im, (36, 30, 54), 860); [line(im, (x, 960), (x + 160, 960), (150, 130, 90), 8) for x in range(-40, W, 300)]; return im
def bgfill_(im, c, y0=0, y1=H, x0=0, x1=W): cv2.rectangle(im, (int(x0), int(y0)), (int(x1), int(y1)), c, -1)
def sampa(im, t=0.0, k=0, chuva=True): im[:] = _sampa(k); garoa(im, t) if chuva else None
def poste(im, x, y, s=1.0): aura(im, x + 46 * s, y - 300 * s, 90 * s, YELLOW, 0, .22); rrect(im, x - 7 * s, y - 330 * s, x + 7 * s, y, 2, INK); arc(im, (x + 23 * s, y - 326 * s), 23 * s, 23 * s, 180, 360, INK, 9 * s); poly(im, [(x + 26 * s, y - 326 * s), (x + 66 * s, y - 326 * s), (x + 80 * s, y - 300 * s), (x + 12 * s, y - 300 * s)], INK); ell(im, (x + 46 * s, y - 298 * s), 26 * s, 11 * s, (255, 232, 160))
def guarda_chuva(im, x, y, s=1.0, c=YELLOW): line(im, (x, y), (x, y + 150 * s), (120, 80, 50), 8 * s); poly(im, [(x + 130 * s * math.cos(a), y + 96 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 24)] + [(x + (130 - 43.3 * k) * s, y + (12 if k % 2 == 0 else -10) * s) for k in range(1, 6)], c); line(im, (x, y - 96 * s), (x, y - 114 * s), c, 8 * s)
def pandeiro(im, x, y, s=1.0, t=0.0, hit=0.0):
    a = 8 * math.sin(t * 9) * (1 if hit else .25); circ(im, (x, y), 78 * s, (176, 110, 60)); circ(im, (x, y), 64 * s, (246, 232, 206)); [(circ(im, (x + 72 * s * math.cos(math.radians(k * 60 + a)), y + 72 * s * math.sin(math.radians(k * 60 + a))), 15 * s, GOLD), circ(im, (x + 72 * s * math.cos(math.radians(k * 60 + a)), y + 72 * s * math.sin(math.radians(k * 60 + a))), 5 * s, BROWN)) for k in range(6)]
    if hit > .1: circ(im, (x, y), 40 * s, mix((246, 232, 206), YELLOW, hit))
def tanta(im, x, y, s=1.0, hit=0.0, c=(196, 60, 60)): poly(im, [(x - 60 * s, y - 100 * s), (x + 60 * s, y - 100 * s), (x + 66 * s, y), (x + 50 * s, y + 110 * s), (x - 50 * s, y + 110 * s), (x - 66 * s, y)], c); [rrect(im, x - 64 * s, y + d * s, x + 64 * s, y + (d + 12) * s, 2, SILVER) for d in (-84, 76)]; ell(im, (x, y - 100 * s), 62 * s, 20 * s, mix((246, 236, 214), YELLOW, hit)); arc(im, (x, y - 100 * s), 62 * s, 20 * s, 0, 360, SILVER, 6 * s)
def surdo(im, x, y, s=1.0, hit=0.0, c=(48, 110, 190)): rrect(im, x - 96 * s, y - 70 * s, x + 96 * s, y + 110 * s, 10 * s, c); [rrect(im, x - 100 * s, y + d * s, x + 100 * s, y + (d + 16) * s, 3, SILVER) for d in (-70, 92)]; [line(im, (x + d * s, y - 60 * s), (x + d * s, y + 98 * s), SILVER, 4 * s) for d in (-70, -35, 0, 35, 70)]; ell(im, (x, y - 72 * s), 98 * s, 30 * s, mix((246, 236, 214), YELLOW, hit)); arc(im, (x, y - 72 * s), 98 * s, 30 * s, 0, 360, SILVER, 8 * s); line(im, (x + 90 * s, y - (190 - 90 * hit) * s), (x + 20 * s, y - (150 - 74 * hit) * s), BROWN, 9 * s); circ(im, (x + 16 * s, y - (146 - 68 * hit) * s), 22 * s, WHITE)
def tamborim(im, x, y, s=1.0, hit=0.0): ell(im, (x, y), 66 * s, 66 * s, (190, 50, 60)); circ(im, (x, y), 54 * s, mix((246, 236, 214), YELLOW, hit)); arc(im, (x, y), 58 * s, 58 * s, 0, 360, SILVER, 5 * s); line(im, (x + 120 * s, y - (90 - 40 * hit) * s), (x + 12 * s, y - (34 - 30 * hit) * s), BROWN, 8 * s)
def afoxe(im, x, y, s=1.0, t=0.0): a = 10 * math.sin(t * 7); f = lambda p: xf(p, x, y, s, a); line(im, *f([(0, 40), (0, 130)]), BROWN, 18 * s); circ(im, f([(0, -10)])[0], 62 * s, (206, 140, 66)); [circ(im, f([(d * 20 + (j % 2) * 10, -52 + 21 * j)])[0], 9 * s, (RED, YELLOW, WHITE)[(d + j) % 3]) for j in range(5) for d in range(-3, 3) if (d * 20 + (j % 2) * 10) ** 2 + (-42 + 21 * j) ** 2 < 3400]
def diabo(im, x, y, s=1.0, t=0.0, inst=None, mood='riso', i=0, c=None, canta=0):
    """diabinho sambista (mascote original): base em y + 190s; inst pandeiro|violao|tenor|tanta|afoxe|None"""
    yy = y + 6 * s * math.sin(t * 5 + i); hx, hy = x, yy - 92 * s; v = (222, 58, 58); dk = mix(v, INK, .35); q = 8 * math.sin(t * 3 + i)
    pline(im, [(x + 110 * s, yy + 170 * s), (x + 150 * s, yy + 130 * s), (x + (136 + q) * s, yy + 70 * s), (x + (160 + q) * s, yy + 30 * s)], dk, 10 * s); poly(im, xf([(0, -26), (22, 10), (-22, 10)], x + (160 + q) * s, yy + 24 * s, s, 12), dk)
    [poly(im, [(hx + d * 28 * s, hy - 58 * s), (hx + d * 62 * s, hy - 40 * s), (hx + d * 70 * s, hy - 108 * s)], (250, 226, 180)) for d in (-1, 1)]; [poly(im, [(hx + d * 62 * s, hy - 14 * s), (hx + d * 104 * s, hy - 32 * s), (hx + d * 64 * s, hy + 22 * s)], v) for d in (-1, 1)]
    rrect(im, x - 112 * s, yy + 2 * s, x + 112 * s, yy + 190 * s, 56 * s, c or WHITE); [line(im, (x - 100 * s, yy + (50 + 34 * k) * s), (x + 100 * s, yy + (50 + 34 * k) * s), mix(c or WHITE, INK, .14), 9 * s) for k in range(4)]; rrect(im, x - 26 * s, yy - 34 * s, x + 26 * s, yy + 22 * s, 10 * s, dk); ell(im, (hx, hy), 72 * s, 74 * s, v)
    ell(im, (hx, hy - 56 * s), 92 * s, 14 * s, (226, 190, 110)); rrect(im, hx - 48 * s, hy - 98 * s, hx + 48 * s, hy - 54 * s, 7 * s, (240, 208, 130)); rrect(im, hx - 48 * s, hy - 74 * s, hx + 48 * s, hy - 58 * s, 2, INK)
    for d in (-1, 1): ell(im, (hx + d * 27 * s, hy - 8 * s), 15 * s, 15 * s * (.15 if (t + i * .7) % 3.4 < .12 else 1), WHITE); circ(im, (hx + d * 27 * s, hy - 7 * s), 7 * s, INK); line(im, (hx + d * 12 * s, hy - 28 * s), (hx + d * 44 * s, hy - 38 * s), INK, 7 * s)
    ab = abs(math.sin(t * 4.2 + i * .9)) if canta else .7; poly(im, [(hx + 30 * s * math.cos(a), hy + 26 * s + (10 + 24 * ab) * s * math.sin(a)) for a in np.linspace(0, math.pi, 14)], (96, 16, 30)); rrect(im, hx - 23 * s, hy + 26 * s, hx + 23 * s, hy + 33 * s, 1, WHITE)
    if inst == 'pandeiro': pandeiro(im, x + 6 * s, yy + 116 * s, .85 * s, t, 1)
    elif inst in ('violao', 'tenor'): violao(im, x - 10 * s, yy + 106 * s, (.86 if inst == 'violao' else .62) * s, 58, (196, 116, 52) if inst == 'violao' else (226, 150, 60))
    elif inst == 'tanta': tanta(im, x, yy + 128 * s, .72 * s, abs(math.sin(t * 5)))
    elif inst == 'afoxe': afoxe(im, x + 10 * s, yy + 90 * s, .85 * s, t)
    if inst: [circ(im, (x + d * 72 * s, yy + (112 + 8 * math.sin(t * 8 + d)) * s), 21 * s, v) for d in (-1, 1)]
def quinteto(im, x, y, s=1.0, t=0.0, gap=300, canta=1, insts=('violao', 'tenor', 'pandeiro', 'tanta', 'afoxe'), qs=(1, 1, 1, 1, 1)):
    for k in range(5): layer(im, qs[k], lambda v, k=k: diabo(v, x + (k - 2) * gap * s, y, s, t, insts[k] if insts else None, i=k, c=(WHITE, (255, 232, 170), (196, 230, 246), (255, 232, 170), WHITE)[k], canta=canta))
def pecas(im, s, x, y, z=110, hi={}, c=(250, 240, 220), a=1.0, dys={}, gap=8):
    """palavra em peças de letra (tipo jogo de tabuleiro); hi = {índice: cor}; dys = {índice: deslocamento}"""
    n = len(s); x0 = x - (n * z + (n - 1) * gap) / 2
    def f(v):
        for k, ch in enumerate(s): xx, yy = x0 + k * (z + gap), y - z / 2 + dys.get(k, 0); cc = hi.get(k, c); rrect(v, xx, yy + 8, xx + z, yy + z + 8, z * .14, mix(cc, INK, .45)); rrect(v, xx, yy, xx + z, yy + z, z * .14, cc); T(v, ch, xx + z / 2, yy + z * .47, int(z * .72), INK, 'anton')
    layer(im, a, f)
def carimbo(im, x, y, s=1.0, q=1.0, tx='VETADO', c=RED):
    """carimbo de madeira que desce; q 0..1"""
    yy = y - (1 - q) * 260 * s; rrect(im, x - 24 * s, yy - 190 * s, x + 24 * s, yy - 60 * s, 14 * s, (150, 92, 50)); circ(im, (x, yy - 200 * s), 44 * s, (176, 112, 62)); rrect(im, x - 120 * s, yy - 66 * s, x + 120 * s, yy - 20 * s, 8 * s, (120, 72, 42)); rrect(im, x - 112 * s, yy - 22 * s, x + 112 * s, yy, 3, c)
@lru_cache(16)
def _selo(tx, c, z, a):
    fo = font('anton', z); w = int(fo.getlength(tx)) + 70; h = int(z * 1.55); im = Image.new('RGBA', (w, h), c + (0,)); d = ImageDraw.Draw(im); d.rounded_rectangle((4, 4, w - 5, h - 5), 16, outline=c + (255,), width=9); d.text((w / 2, h / 2 - z * .04), tx, font=fo, fill=c + (255,), anchor='mm'); return np.array(im.rotate(a, expand=True, resample=Image.BICUBIC))
def marca(im, tx, x, y, z=90, c=RED, a=9, q=1.0): blit(im, _selo(tx, c, z, a), x, y, q, 'c', lerp(1.5, 1, eo(q)))
def letra(im, x, y, s=1.0, a=0, corr=0.0, n=8, tit=True):
    """folha datilografada (linhas, sem texto); corr = quantas linhas já foram riscadas de vermelho"""
    f = lambda p: xf(p, x, y, s, a); poly(im, f([(-150, -200), (150, -200), (150, 200), (-150, 200)]), (250, 244, 228)); line(im, *f([(-110, -160), (30, -160)]), INK, 12 * s) if tit else None; g = np.random.RandomState(5)
    for k in range(n):
        yy = -112 + 38 * k; xx = -110
        while xx < 90: w_ = g.randint(24, 70); line(im, *f([(xx, yy), (min(112, xx + w_), yy)]), (150, 144, 140), 8 * s); xx += w_ + 14
        if corr * n > k and k % 2 == 0: x1 = -70 + 40 * (k % 3); pline(im, f([(x1 + d * 12, yy + (6 if d % 2 else -8)) for d in range(8)]), RED, 6 * s)
def radio(im, x, y, s=1.0, t=0.0):
    """rádio capelinha de madeira, dos anos 1940"""
    poly(im, [(x + 130 * s * math.cos(a), y - 40 * s + 150 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 26)] + [(x + 130 * s, y + 130 * s), (x - 130 * s, y + 130 * s)], (134, 78, 44)); poly(im, [(x + 100 * s * math.cos(a), y - 40 * s + 118 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 26)] + [(x + 100 * s, y + 20 * s), (x - 100 * s, y + 20 * s)], (222, 186, 128)); [line(im, (x + d * s, y - 128 * s + abs(d) * .7 * s), (x + d * s, y + 14 * s), (134, 78, 44), 10 * s) for d in (-60, -20, 20, 60)]
    rrect(im, x - 70 * s, y + 40 * s, x + 70 * s, y + 72 * s, 5 * s, (255, 226, 150)); xx = x + 56 * s * math.sin(t * .8); line(im, (xx, y + 42 * s), (xx, y + 70 * s), RED, 5 * s); [circ(im, (x + d * 74 * s, y + 102 * s), 17 * s, GOLD) for d in (-1, 1)]
def marmita(im, x, y, s=1.0): [rrect(im, x - 58 * s, y - (52 * k + 48) * s, x + 58 * s, y - 52 * k * s, 9 * s, mix(SILVER, INK, .1 * k)) for k in range(3)]; arc(im, (x, y - 150 * s), 46 * s, 40 * s, 180, 360, SILVER, 9 * s); [line(im, (x + d * 64 * s, y - 154 * s), (x + d * 64 * s, y - 10 * s), GREY, 8 * s) for d in (-1, 1)]
def cupido(im, x, y, s=1.0, t=0.0, puxa=0.0):
    yy = y + 10 * s * math.sin(t * 2.4)
    for d in (-1, 1): ell(im, (x + d * 86 * s, yy - 10 * s), 62 * s, (24 + 7 * math.sin(t * 8)) * s, WHITE, d * -28)
    ell(im, (x, yy + 30 * s), 52 * s, 60 * s, SKINS[3]); rrect(im, x - 50 * s, yy + 48 * s, x + 50 * s, yy + 92 * s, 20 * s, WHITE); [circ(im, (x + d * 26 * s, yy + 104 * s), 20 * s, SKINS[3]) for d in (-1, 1)]; circ(im, (x, yy - 56 * s), 50 * s, SKINS[3]); [circ(im, (x + 44 * s * math.cos(a), yy - 66 * s + 42 * s * math.sin(a)), 19 * s, (214, 150, 60)) for a in np.linspace(math.pi, 2 * math.pi, 7)]
    [circ(im, (x + d * 17 * s, yy - 54 * s), 6 * s, INK) for d in (-1, 1)]; arc(im, (x, yy - 40 * s), 13 * s, 10 * s, 10, 170, (150, 50, 50), 5 * s); bx = x + 104 * s; arc(im, (bx - 34 * s, yy + 10 * s), 62 * s, 92 * s, -78, 78, (150, 92, 50), 10 * s); a, b = [(bx - 34 * s + 62 * s * math.cos(math.radians(k)), yy + 10 * s + 92 * s * math.sin(math.radians(k))) for k in (-78, 78)]; m = (bx - 22 * s - 60 * s * puxa, yy + 10 * s); pline(im, [a, m, b], WHITE, 4 * s); line(im, (x + 30 * s, yy + 14 * s), m, SKINS[3], 20 * s)
    if puxa > .02: flecha(im, (m[0] + 150 * s, m[1]), 0, .8 * s, RED, True)
def peixeira(im, x, y, s=1.0, a=0): poly(im, xf([(-14, 40), (-16, -120), (6, -176), (24, -120), (18, 40)], x, y, s, a), SILVER); line(im, *xf([(14, 34), (18, -120)], x, y, s, a), WHITE, 5 * s); poly(im, xf([(-18, 40), (22, 40), (20, 128), (-14, 128)], x, y, s, a), BROWN); [circ(im, xf([(3, k)], x, y, s, a)[0], 5 * s, GOLD) for k in (62, 104)]
def espoleta(im, x, y, s=1.0, a=0): poly(im, xf([(-110, -46), (70, -46), (70, -8), (-110, -8)], x, y, s, a), (120, 130, 150)); poly(im, xf([(30, -56), (110, -40), (128, 0), (96, 100), (44, 100), (60, 6), (20, -4)], x, y, s, a), BROWN); circ(im, xf([(34, -22)], x, y, s, a)[0], 34 * s, (96, 106, 126)); [circ(im, xf([(34 + 18 * math.cos(k * 1.26), -22 + 18 * math.sin(k * 1.26))], x, y, s, a)[0], 6 * s, INK) for k in range(5)]; arc(im, xf([(20, 20)], x, y, s, a)[0], 22 * s, 22 * s, 0, 180, (120, 130, 150), 7 * s)

# ---------- O Canto dos Escravos: garimpo, percussão afro-brasileira, trabalhadores ----------
CREME = (238, 226, 200); PALHA = (226, 190, 110)
def gema(im, x, y, s=1.0, c=CYAN, t=0.0, bril=True):
    """diamante lapidado"""
    a = [(-60, -14), (-34, -44), (34, -44), (60, -14), (0, 62)]; p = [(x + u * s, y + v * s) for u, v in a]; poly(im, p, c); m = [(x + d * 24 * s, y - 14 * s) for d in (-1, 1)]; poly(im, [p[0], p[1], m[0]], mix(c, WHITE, .45)); poly(im, [p[1], p[2], m[1], m[0]], mix(c, WHITE, .7)); poly(im, [p[2], p[3], m[1]], mix(c, WHITE, .25)); poly(im, [p[0], m[0], p[4]], mix(c, INK, .12)); poly(im, [m[1], p[3], p[4]], mix(c, INK, .3))
    if bril: q = abs(math.sin(t * 2 + x)); star5(im, x + 40 * s, y - 44 * s, 15 * s * q, WHITE)
def bateia(im, x, y, s=1.0, t=0.0, gemas=(), agua=True):
    """bacia de madeira do garimpeiro, vista de cima e de lado; base em y"""
    poly(im, [(x + 250 * s * math.cos(a), y - 110 * s + 110 * s * math.sin(a)) for a in np.linspace(0, math.pi, 26)] , (112, 68, 40)); ell(im, (x, y - 110 * s), 250 * s, 62 * s, (176, 116, 70)); ell(im, (x, y - 106 * s), 222 * s, 50 * s, (60, 130, 160) if agua else (92, 56, 36))
    if agua: [arc(im, (x, y - 106 * s), (60 + 50 * k) * s, (13 + 11 * k) * s, 200 + 20 * math.sin(t * 2 + k), 330 + 20 * math.sin(t * 2 + k), (150, 206, 222), 4 * s) for k in range(3)]
    n = len(gemas); [gema(im, x + (k - (n - 1) / 2) * 62 * s, y - (118 + 8 * (k % 2)) * s, .52 * s, c, t) for k, c in enumerate(gemas)]
@lru_cache(4)
def _gar(k):
    top, bot, m1, m2, m3 = {0: ((40, 34, 74), (232, 132, 84), (92, 54, 76), (70, 44, 58), (104, 66, 48)), 1: ((104, 176, 214), (226, 226, 196), (112, 140, 142), (92, 122, 92), (150, 108, 70)), 2: ((8, 14, 38), (34, 46, 88), (24, 32, 62), (18, 26, 48), (40, 36, 46))}[k]
    im = np.ascontiguousarray(grad_(top, bot)); poly(im, [(0, 560), (180, 440), (330, 500), (520, 340), (700, 470), (900, 380), (1120, 500), (1330, 350), (1560, 480), (1740, 400), (W, 470), (W, H), (0, H)], m1); poly(im, [(0, 660), (260, 560), (560, 640), (900, 560), (1240, 640), (1600, 560), (W, 640), (W, H), (0, H)], m2); poly(im, [(0, 760), (500, 720), (1100, 770), (W, 720), (W, H), (0, H)], m3)
    g = np.random.RandomState(3); [ell(im, (g.uniform(0, W), g.uniform(790, 1070)), g.uniform(8, 26), g.uniform(5, 13), mix(m3, WHITE if g.rand() < .5 else INK, .2)) for _ in range(120)]; return im
def garimpo(im, t=0.0, k=0, agua=True):
    im[:] = _gar(k)
    if k == 2: estrelas_(im, t, 80, 420)
    if k == 0: aura(im, 1500, 400, 90, YELLOW, t, .35)
    if agua:
        c = ((74, 120, 150), (70, 150, 180), (30, 60, 100))[k]; pts = [(x, 815 + 14 * math.sin(x * .006)) for x in range(-20, W + 40, 60)]; poly(im, pts + [(x, 905 + 12 * math.sin(x * .005 + 1)) for x in range(W + 20, -40, -60)], c)
        for j in range(16): x = (j * 137 + t * 60) % (W + 200) - 100; line(im, (x, 838 + (j * 29) % 52), (x + 70, 838 + (j * 29) % 52), mix(c, WHITE, .4), 4)
def garimpeiro(im, x, y, s=1.0, t=0.0, mood='neutro', skin=SKINS[2], c=CREME, item='bateia', hat='roca', cab='curto', dx=0.0):
    """trabalhador do garimpo; item bateia|enxada|None"""
    if item == 'enxada': a = 16 * math.sin(t * 2.4); line(im, *xf([(0, 120), (0, -190)], x + 140 * s, y + 60 * s, s, a), (150, 98, 58), 13 * s); poly(im, xf([(-8, -200), (72, -190), (66, -150), (-8, -166)], x + 140 * s, y + 60 * s, s, a), SILVER)
    cara(im, x, y, s, c, skin, cab, mood, t, hat, dx=dx, hc=(26, 20, 22))
    if item == 'bateia': bateia(im, x + 8 * s * math.sin(t * 2.6), y + 250 * s, .62 * s, t); [circ(im, (x + d * 118 * s + 8 * s * math.sin(t * 2.6), y + 188 * s), 24 * s, skin) for d in (-1, 1)]
    if item == 'enxada': circ(im, (x + 136 * s, y + 96 * s), 24 * s, skin)
def atabaque(im, x, y, s=1.0, hit=0.0, c=(150, 88, 50)): poly(im, [(x - 62 * s, y - 120 * s), (x + 62 * s, y - 120 * s), (x + 70 * s, y - 40 * s), (x + 40 * s, y + 130 * s), (x - 40 * s, y + 130 * s), (x - 70 * s, y - 40 * s)], c); [line(im, (x + d * s, y - 112 * s), (x + (d + 16) * .9 * s, y - 16 * s), CREME, 5 * s) for d in (-56, -28, 0, 28, 50)]; [line(im, (x - w_ * s, y + v * s), (x + w_ * s, y + v * s), GOLD, 9 * s) for w_, v in ((67, -14), (50, 76))]; ell(im, (x, y - 120 * s), 64 * s, 21 * s, mix((244, 232, 208), YELLOW, hit)); arc(im, (x, y - 120 * s), 64 * s, 21 * s, 0, 360, (110, 64, 38), 6 * s)
def agogo(im, x, y, s=1.0, hit=0.0):
    for d, r in ((-1, 1.0), (1, .74)): poly(im, [(x + d * 44 * s - 12 * s, y - 70 * s), (x + d * 44 * s + 12 * s, y - 70 * s), (x + d * 44 * s + 40 * r * s, y + 50 * r * s), (x + d * 44 * s - 40 * r * s, y + 50 * r * s)], mix(GOLD, WHITE, .5 * hit)); ell(im, (x + d * 44 * s, y + 50 * r * s), 40 * r * s, 11 * r * s, mix(GOLD, INK, .4))
    arc(im, (x, y - 70 * s), 44 * s, 46 * s, 180, 360, GOLD, 10 * s); line(im, (x + 110 * s, y - (70 - 40 * hit) * s), (x + 22 * s, y + (6 + 10 * hit) * s), BROWN, 9 * s)
def xequere(im, x, y, s=1.0, t=0.0): a = 8 * math.sin(t * 7); f = lambda p: xf([p], x, y, s, a)[0]; rrect(im, x - 16 * s, y - 110 * s, x + 16 * s, y - 30 * s, 8 * s, (206, 150, 80)); circ(im, f((0, 24)), 70 * s, (206, 150, 80)); [circ(im, f((d * 24 + 12 * (j % 2), -26 + 25 * j)), 9 * s, (RED, YELLOW, WHITE)[(d + j) % 3]) for j in range(5) for d in range(-3, 3) if (d * 24 + 12 * (j % 2)) ** 2 + (-50 + 25 * j) ** 2 < 4400]
def ganza(im, x, y, s=1.0, t=0.0): a = -30 + 9 * math.sin(t * 9); poly(im, xf([(-34, -100), (34, -100), (34, 100), (-34, 100)], x, y, s, a), SILVER); [poly(im, xf([(-38, v - 10), (38, v - 10), (38, v + 10), (-38, v + 10)], x, y, s, a), c) for v, c in ((-94, RED), (94, RED), (0, YELLOW))]
def caxixi(im, x, y, s=1.0, t=0.0): a = 9 * math.sin(t * 8); f = lambda p: xf(p, x, y, s, a); arc(im, f([(0, -76)])[0], 34 * s, 40 * s, 170, 370, (206, 150, 80), 12 * s); poly(im, f([(-30, -70), (30, -70), (62, 74), (-62, 74)]), (222, 176, 104)); [line(im, *f([(-34 - 5 * k, -50 + 26 * k), (34 + 5 * k, -50 + 26 * k)]), (RED, GREEN, RED, YELLOW, RED)[k], 7 * s) for k in range(5)]; poly(im, f([(-66, 66), (66, 66), (60, 88), (-60, 88)]), BROWN)
def cabaca(im, x, y, s=1.0): circ(im, (x, y + 34 * s), 66 * s, (196, 140, 72)); circ(im, (x, y - 44 * s), 38 * s, (206, 150, 80)); rrect(im, x - 9 * s, y - 104 * s, x + 9 * s, y - 70 * s, 4, BROWN); arc(im, (x - 10 * s, y + 24 * s), 40 * s, 44 * s, 130, 230, CREME, 8 * s)
def tronco(im, x, y, s=1.0): rrect(im, x - 110 * s, y - 46 * s, x + 96 * s, y + 46 * s, 14 * s, (118, 76, 48)); [line(im, (x - (90 - 30 * k) * s, y + (-24 + 22 * k) * s), (x + (40 + 10 * k) * s, y + (-24 + 22 * k) * s), (90, 56, 36), 6 * s) for k in range(3)]; ell(im, (x + 96 * s, y), 24 * s, 46 * s, (206, 160, 104)); [arc(im, (x + 96 * s, y), 15 * q * s, 30 * q * s, 0, 360, (150, 100, 60), 4 * s) for q in (1, .5)]
def trouxa(im, x, y, s=1.0, t=0.0): rrect(im, x - 150 * s, y - 76 * s, x + 150 * s, y, 20 * s, (130, 150, 170)); ell(im, (x, y - 76 * s), 152 * s, 30 * s, (170, 190, 208)); ell(im, (x, y - 76 * s), 134 * s, 23 * s, (90, 160, 196)); [circ(im, (x + d * s, y - (92 + 10 * math.sin(t * 3 + d)) * s), r * s, WHITE) for d, r in ((-90, 26), (-44, 34), (14, 28), (62, 36), (100, 22))]; poly(im, [(x - 20 * s, y - 104 * s), (x + 70 * s, y - 116 * s), (x + 96 * s, y - 60 * s), (x + 10 * s, y - 50 * s)], (226, 90, 100))
def panela(im, x, y, s=1.0, t=0.0): smoke(im, x, y - 80 * s, .8 * s, t, (214, 214, 220)); rrect(im, x - 80 * s, y - 70 * s, x + 80 * s, y + 20 * s, 26 * s, (52, 56, 66)); ell(im, (x, y - 70 * s), 84 * s, 18 * s, (90, 96, 108)); [arc(im, (x + d * 84 * s, y - 40 * s), 16 * s, 18 * s, 0, 360, (52, 56, 66), 9 * s) for d in (-1, 1)]; fire(im, x, y + 76 * s, .7 * s, t)
def folha_(im, x, y, s=1.0, n=1): rrect(im, x - 90 * s, y - 120 * s, x + 90 * s, y + 120 * s, 6, CREME); [([line(im, (x - 70 * s, y + (-84 + 74 * j + 11 * k) * s), (x + 70 * s, y + (-84 + 74 * j + 11 * k) * s), (150, 120, 100), 2) for k in range(5)], [ell(im, (x + (-54 + 27 * i) * s, y + (-62 + 74 * j + (0, 11, -11, 5, -5)[(i + j) % 5]) * s), 8 * s, 6 * s, INK) for i in range(5)]) for j in range(3)]

# ---------- Libras (Surdodum): mãos, sinalizadores, vibração, constelação ----------
def mao(im, x, y, s=1.0, a=0, ab=(1, 1, 1, 1, 1), skin=SKINS[1], flip=1, manga=None):
    """mão ilustrativa (palma na origem, dedos para cima); ab = quanto cada dedo está esticado (polegar..mínimo). Não representa um sinal."""
    dk = mix(skin, INK, .22); f = lambda p: xf([(p[0] * flip, p[1])], x, y, s, a)[0]
    if manga: line(im, f((0, 60)), f((0, 190)), manga, 74 * s)
    line(im, f((0, 40)), f((0, 104)), skin, 46 * s)
    for k, (bx, tx, L_) in enumerate(((-34, -46, 92), (-12, -15, 104), (11, 14, 96), (33, 42, 74))):
        e = .32 + .68 * ab[k + 1]; line(im, f((bx, -20)), f((lerp(bx, tx, e), -20 - L_ * e)), dk, 23 * s); line(im, f((bx, -20)), f((lerp(bx, tx, e), -20 - L_ * e)), skin, 19 * s)
    e = .25 + .75 * ab[0]; line(im, f((34 + 6, 34)), f((46 + 38 * e, 24 - 44 * e)), dk, 26 * s); line(im, f((40, 34)), f((46 + 38 * e, 24 - 44 * e)), skin, 22 * s)
    poly(im, [f(p) for p in ((-44, -30), (-22, -42), (26, -42), (44, -26), (46, 26), (28, 58), (-28, 58), (-46, 24))], skin); pline(im, [f(p) for p in ((-30, 4), (-6, -6), (26, 2))], dk, 4 * s); pline(im, [f(p) for p in ((-24, 26), (0, 18), (20, 34))], dk, 4 * s)
def sinaliza(im, x, y, s=1.0, t=0.0, c=PURPLE, skin=SKINS[1], cab='curto', mood='riso', hat=None, amp=1.0, hc=(36, 26, 28), i=0):
    """pessoa conversando com as mãos (movimento genérico, não é um sinal específico)"""
    cara(im, x, y, s, c, skin, cab, mood, t + i, hat, hc=hc); m = math.sin(t * 3 + i); n_ = math.sin(t * 2.3 + 1 + i)
    for d in (-1, 1):
        h = (x + d * (118 + 24 * m * amp * d) * s, y + (6 - 46 * (n_ if d > 0 else m) * amp) * s); pline(im, [(x + d * 104 * s, y + 70 * s), (x + d * 176 * s, y + 150 * s), (h[0] + d * 16 * s, h[1] + 66 * s)], mix(c, INK, .12), 50 * s)
        mao(im, h[0], h[1], .62 * s, d * (12 + 20 * m * amp), (1, .8 + .2 * m, .8 + .2 * n_, .8 + .2 * m, .8 + .2 * n_), skin, -d)
def vibra(im, x, y, r, t, c=CYAN, n=4, forca=1.0, th=8):
    for k in range(n): q = (t * .9 + k / n) % 1; layer(im, (1 - q) * .8 * forca, lambda v, q=q: circ(v, (x, y), r * (.35 + .9 * q), c, max(2, th * (1 - q))))
def caixa(im, x, y, s=1.0, t=0.0, on=1.0):
    """caixa de som grande"""
    p = 1 + .05 * on * math.sin(t * 14); rrect(im, x - 130 * s, y - 220 * s, x + 130 * s, y + 220 * s, 18 * s, (34, 36, 58)); rrect(im, x - 130 * s, y - 220 * s, x + 130 * s, y + 220 * s, 18 * s, MID, 7 * s); circ(im, (x, y - 122 * s), 52 * s, INK); circ(im, (x, y - 122 * s), 26 * s * p, SILVER); circ(im, (x, y + 72 * s), 112 * s, INK); circ(im, (x, y + 72 * s), 92 * s * p, (74, 80, 112)); circ(im, (x, y + 72 * s), 36 * s * p, SILVER)
LIB = [(0, -130), (-112, -30), (96, -52), (-84, 104), (120, 86), (-150, 190)]; LIBL = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 4), (3, 5)]
def const_libra(im, x, y, s=1.0, q=1.0, t=0.0, c=YELLOW):
    p = [(x + a * s, y + b * s) for a, b in LIB]
    for k, (a, b) in enumerate(LIBL): z = clamp(q * 7 - k); line(im, p[a], lp2(p[a], p[b], z), mix(c, WHITE, .3), 5 * s) if z > 0 else None
    for k, a in enumerate(p): star5(im, a[0], a[1], (22 + 4 * math.sin(t * 3 + k)) * s * clamp(q * 7 - k + 1), c)
def palcao(im, t=0.0, y=790):
    """palco de show com feixes de luz e chão que vibra"""
    im[:] = grad_((26, 14, 66), (18, 58, 96)); lay = im.copy()
    for k, (x0, c) in enumerate(((260, CYAN), (700, (220, 90, 200)), (1220, YELLOW), (1660, CYAN))): dx = 220 * math.sin(t * .7 + k * 1.7); poly(lay, [(x0 - 26, 0), (x0 + 26, 0), (x0 + dx + 210, y), (x0 + dx - 210, y)], c)
    cv2.addWeighted(lay, .20, im, .80, 0, dst=im); rrect(im, -20, y, W + 20, H + 20, 0, (30, 26, 70)); line(im, (0, y), (W, y), (120, 110, 200), 8)
    for k in range(5): q = (t * .35 + k / 5) % 1; arc(im, (W / 2, y + 10), 300 + 900 * q, 20 + 240 * q, 5, 175, mix((90, 90, 190), (30, 26, 70), q), 5)
def cadeirante(im, x, y, s=1.0, t=0.0):
    """músico na cadeira de rodas com violão"""
    cara(im, x, y - 130 * s, .8 * s, ORANGE, SKINS[4], 'curto', 'riso', t); violao(im, x - 6 * s, y - 20 * s, .8 * s, 58); [circ(im, (x + d * 60 * s, y - 14 * s), 17 * s, SKINS[4]) for d in (-1, 1)]; rrect(im, x - 104 * s, y + 50 * s, x + 96 * s, y + 78 * s, 8 * s, (40, 60, 110)); line(im, (x - 110 * s, y - 50 * s), (x - 104 * s, y + 70 * s), SILVER, 12 * s); circ(im, (x - 40 * s, y + 100 * s), 84 * s, SILVER, 11 * s); circ(im, (x - 40 * s, y + 100 * s), 13 * s, SILVER); [line(im, (x - 40 * s, y + 100 * s), (x + (-40 + 78 * math.cos(k * .785 + t * .4)) * s, y + (100 + 78 * math.sin(k * .785 + t * .4)) * s), GREY, 3 * s) for k in range(8)]; circ(im, (x + 96 * s, y + 150 * s), 32 * s, SILVER, 9 * s); pline(im, [(x + 90 * s, y + 66 * s), (x + 130 * s, y + 130 * s), (x + 160 * s, y + 130 * s)], SILVER, 10 * s)
def aplauso(im, x, y, s=1.0, t=0.0, skin=SKINS[1], c=CYAN, cab='curto', i=0):
    """aplauso em Libras: braços para cima, mãos girando"""
    for d in (-1, 1): pline(im, [(x + d * 96 * s, y + 70 * s), (x + d * 170 * s, y - 20 * s), (x + d * 150 * s, y - 130 * s)], mix(c, INK, .12), 46 * s); mao(im, x + d * 150 * s, y - 190 * s, .6 * s, 26 * math.sin(t * 9 + i), (1, 1, 1, 1, 1), skin, d)
    cara(im, x, y, s, c, skin, cab, 'riso', t + i)
def relogio(im, x, y, r, t): circ(im, (x, y), r, WHITE); circ(im, (x, y), r, GOLD, r * .1); [line(im, (x + r * .72 * math.sin(k * .5236), y - r * .72 * math.cos(k * .5236)), (x + r * .84 * math.sin(k * .5236), y - r * .84 * math.cos(k * .5236)), INK, r * .05) for k in range(12)]; a = math.floor(t * 2) * .5236; line(im, (x, y), (x + r * .66 * math.sin(a), y - r * .66 * math.cos(a)), RED, r * .06); line(im, (x, y), (x + r * .42, y - r * .2), INK, r * .08); circ(im, (x, y), r * .08, INK)
def pegadas(im, x, y, s, q): [(ell(im, (x + (k * 74 - 150) * s, y + (24 if k % 2 else -24) * s), 27 * s, 15 * s, WHITE), circ(im, (x + (k * 74 - 118) * s, y + (24 if k % 2 else -24) * s), 11 * s, WHITE)) for k in range(5) if q * 5 > k]
def cerebro(im, x, y, s=1.0, q=0.0): poly(im, [(x + 150 * s * math.cos(a) * (1 + .05 * math.sin(a * 9)), y + 112 * s * math.sin(a) * (1 + .06 * math.sin(a * 8))) for a in np.linspace(0, 6.283, 70)], (238, 150, 170)); [pline(im, [(x + (-120 + 60 * k + 16 * math.sin(j * 1.1)) * s, y + (-76 + 19 * j) * s) for j in range(9)], (206, 104, 132), 8 * s) for k in range(5)]; layer(im, q, lambda v: (aura(v, x + 62 * s, y + 18 * s, 62 * s, YELLOW, 0, .6), circ(v, (x + 62 * s, y + 18 * s), 40 * s, YELLOW)))
def leib(im, x, y, s=1.0, num='10.436', ano='2002', c=(34, 116, 74)):
    """livro da lei (número e ano)"""
    rrect(im, x - 130 * s, y - 180 * s, x + 130 * s, y + 180 * s, 8 * s, c); rrect(im, x - 130 * s, y - 180 * s, x - 104 * s, y + 180 * s, 4 * s, mix(c, INK, .3)); rrect(im, x - 84 * s, y - 150 * s, x + 112 * s, y + 150 * s, 6 * s, YELLOW, 5 * s); T(im, 'LEI', x + 14 * s, y - 80 * s, int(84 * s), YELLOW, 'anton'); T(im, num, x + 14 * s, y + 18 * s, int(66 * s), WHITE, 'anton', maxw=int(180 * s)); T(im, ano, x + 14 * s, y + 100 * s, int(44 * s), WHITE, 'bold')

# ---------------- objetos novos (Sinfonia das Florestas: biomas, bichos e orquestra sinfônica) ----------------
def gigante(im, x, y, h, s=1.0, c=(34, 104, 66), tr=(74, 52, 40), sw=0):
    """árvore alta da Amazônia, com raiz em tábua"""
    poly(im, [(x - 60 * s, y), (x - 20 * s, y - 90 * s), (x - 13 * s + sw, y - h), (x + 13 * s + sw, y - h), (x + 20 * s, y - 90 * s), (x + 60 * s, y)], tr)
    for dx, dy, r in ((-86, 10, 58), (86, 12, 56), (-44, -36, 68), (46, -38, 70), (0, -66, 74), (0, 8, 60)): circ(im, (x + dx * s + sw, y - h + dy * s), r * s, mix(c, WHITE, .05 if dy < 0 else 0) if dx >= 0 else mix(c, INK, .14))
def torta(im, x, y, s=1.0, c=(96, 128, 54), tr=(84, 58, 42), sw=0):
    """árvore torta do Cerrado"""
    pline(im, [(x, y), (x - 10 * s, y - 50 * s), (x + 16 * s, y - 92 * s), (x - 6 * s + sw * .5, y - 140 * s), (x + 20 * s + sw, y - 184 * s)], tr, 17 * s); pline(im, [(x + 14 * s, y - 92 * s), (x + 60 * s, y - 116 * s), (x + 74 * s + sw, y - 156 * s)], tr, 11 * s); pline(im, [(x - 8 * s, y - 124 * s), (x - 60 * s, y - 146 * s), (x - 68 * s + sw, y - 176 * s)], tr, 11 * s)
    for dx, dy, r in ((-76, -184, 44), (18, -208, 54), (84, -168, 42), (-26, -196, 38), (52, -200, 36)): ell(im, (x + dx * s + sw, y + dy * s), r * 1.25 * s, r * .66 * s, mix(c, INK, .12) if dx < 0 else c)
def queimada_(im, x, y, h, s=1.0, c=(24, 16, 18)):
    """tronco queimado"""
    pline(im, [(x, y), (x - 5 * s, y - h * .5), (x + 6 * s, y - h)], c, 17 * s); [pline(im, [(x, y - h * q), (x + d * 46 * s, y - h * q - 44 * s), (x + d * 52 * s, y - h * q - 84 * s)], c, 8 * s) for d, q in ((1, .5), (-1, .66), (1, .82))]
def _morro(im, y, a, f, c, ph=0): poly(im, [(-10, H + 10)] + [(x, y - a * abs(math.sin(x * f + ph)) ** .8 - a * .3 * math.sin(x * f * 2.7 + ph)) for x in range(-10, W + 40, 24)] + [(W + 40, H + 10)], c)
@lru_cache(None)
def _bioma(k):
    r = np.random.RandomState(4)
    if k == 'amz':
        im = grad_((10, 40, 58), (92, 164, 118))
        for y, c, h, s, n in ((640, (44, 116, 92), 330, .7, 15), (720, (28, 90, 70), 400, .95, 11), (800, (16, 64, 52), 470, 1.2, 8)): [gigante(im, W * (j + .5 + r.uniform(-.25, .25)) / n, y, h * r.uniform(.8, 1.15), s, c, mix(c, INK, .4)) for j in range(n)]; cv2.rectangle(im, (0, y - 12), (W, H), mix(c, INK, .1), -1)
        poly(im, [(820, 716), (1100, 716), (1420, H), (420, H)], (36, 110, 124)); [arc(im, (940 + 30 * math.sin(j * 2), 760 + 48 * j), 70 + 30 * j, 8, 200, 340, (110, 184, 190), 4) for j in range(6)]
    elif k == 'cer':
        im = grad_((84, 150, 206), (255, 214, 142)); poly(im, [(-10, 640), (120, 520), (560, 520), (640, 600), (980, 610), (1080, 500), (1560, 500), (1660, 590), (W + 10, 560), (W + 10, H), (-10, H)], (176, 122, 104)); poly(im, [(-10, 690), (400, 640), (1000, 670), (W + 10, 630), (W + 10, H), (-10, H)], (206, 164, 84)); cv2.rectangle(im, (0, 740), (W, H), (188, 144, 66), -1)
        for x, y, s in ((150, 760, 1.25), (520, 710, .8), (820, 700, .7), (1180, 705, .75), (1490, 720, .9), (1780, 770, 1.35)): torta(im, x, y, s)
        for j in range(420): x, y = r.uniform(0, W), r.uniform(700, H); line(im, (x, y), (x + r.uniform(-9, 9), y - r.uniform(16, 40)), (226, 186, 92) if j % 2 else (160, 122, 54), 3)
    elif k == 'que':
        im = grad_((30, 12, 20), (188, 66, 24)); [circ(im, (r.uniform(0, W), r.uniform(20, 380)), r.uniform(60, 150), mix((52, 30, 34), (96, 44, 34), r.rand())) for _ in range(34)]; im[:] = cv2.GaussianBlur(im, (0, 0), 28); cv2.rectangle(im, (0, 740), (W, H), (34, 18, 18), -1)
        for j in range(15): queimada_(im, 60 + j * 130 + r.uniform(-30, 30), 760 + r.uniform(-20, 30), r.uniform(220, 470), r.uniform(.8, 1.3))
        for j in range(90): circ(im, (r.uniform(0, W), r.uniform(750, H)), r.uniform(2, 6), (240, 110, 40))
    elif k == 'atl':
        im = grad_((96, 178, 214), (226, 238, 214)); cv2.rectangle(im, (0, 560), (W, 700), (54, 140, 168), -1); [line(im, (r.uniform(0, W), y), (r.uniform(0, W) * .1 + r.uniform(0, W), y), (120, 190, 206), 3) for y in range(575, 690, 16)]
        _morro(im, 560, 250, .0042, (92, 152, 142), 1.9); _morro(im, 640, 230, .0036, (56, 128, 98), .5); _morro(im, 730, 150, .0051, (34, 104, 70), 1.2)
        for y, c, n, s in ((770, (30, 98, 62), 17, 1.05), (840, (22, 80, 52), 13, 1.35)): [tree(im, W * (j + .5) / n + r.uniform(-20, 20), y, s * r.uniform(.9, 1.25), mix(c, (110, 170, 70), r.uniform(0, .3))) for j in range(n)]; cv2.rectangle(im, (0, y), (W, H), c, -1)
        [circ(im, (r.uniform(0, W), r.uniform(690, 760)), 9, (214, 90, 180)) for _ in range(16)]
    else:
        im = grad_((128, 100, 92), (222, 184, 138)); _morro(im, 640, 60, .003, (176, 134, 102), .4); cv2.rectangle(im, (0, 690), (W, H), (172, 128, 92), -1)
        for j in range(60): x, y = r.uniform(0, W), r.uniform(700, H); p = [(x, y)]; [p.append((p[-1][0] + r.uniform(-60, 60), p[-1][1] + r.uniform(5, 30))) for _ in range(3)]; pline(im, p, (120, 84, 60), 4)
        for x, y, s in ((230, 760, 2.0), (640, 720, 1.4), (1300, 730, 1.6), (1690, 780, 2.2), (980, 790, 1.8)): rrect(im, x - 16 * s, y - 28 * s, x + 16 * s, y, 3, (84, 60, 50)); ell(im, (x, y - 28 * s), 16 * s, 6 * s, (140, 108, 84))
    return im
def bioma(im, k, t=0.0, vivo=True, esc=0.0):
    """paisagem de fundo: amz, cer, que, atl, des"""
    im[:] = _bioma(k)
    if vivo and k == 'amz': [circ(im, ((j * 211 + 40 * math.sin(t * .7 + j)) % W, 300 + (j * 97) % 420 + 24 * math.sin(t * .9 + j * 2)), 4 + 2 * math.sin(t * 3 + j), (232, 240, 140)) for j in range(16)]
    if vivo and k == 'cer': [pline(im, [(x + (t * 260 + j * 480) % 2500 - 300 + z, 250 + 110 * j + 16 * math.sin(z * .02 + t * 2)) for z in range(0, 240, 20)], (255, 244, 214), 5) for j, x in enumerate((0, 200, 90))]
    if vivo and k == 'que': [fire(im, 90 + j * 250 + 20 * math.sin(j), 790, 1.05 + .3 * (j % 3), t + j * .7) for j in range(8)]; [circ(im, ((j * 173 + 60 * math.sin(t + j)) % W, (900 - (t * (70 + 9 * (j % 7)) + j * 83) % 900)), 4, (255, 170, 70)) for j in range(26)]
    if vivo and k == 'atl': [ave(im, (t * 70 + j * 330) % (W + 200) - 100, 200 + 60 * (j % 3) + 12 * math.sin(t + j), .8, t + j, WHITE) for j in range(5)]
    if esc > 0: im[:] = cv2.convertScaleAbs(im, alpha=1 - esc)
def ave(im, x, y, s=1.0, t=0.0, c=INK): a = 26 * s * math.sin(t * 7); pline(im, [(x - 46 * s, y - a), (x - 20 * s, y - 16 * s - a * .4), (x, y), (x + 20 * s, y - 16 * s - a * .4), (x + 46 * s, y - a)], c, 8 * s)
def onca(im, x, y, s=1.0, t=0.0, ruge=0.0, pele=(236, 172, 74), d=1):
    """onça-pintada de lado (pés em y)"""
    X = lambda a: x + d * a * s; Y = lambda b: y + b * s; esc_ = mix(pele, INK, .82); pline(im, [(X(-150), Y(-128)), (X(-205), Y(-120)), (X(-236), Y(-170 + 12 * math.sin(t * 3))), (X(-216), Y(-214 + 16 * math.sin(t * 3)))], pele, 19 * s)
    for a in (-128, -84, 74, 118): rrect(im, x + (d * a - 18) * s, Y(-90), x + (d * a + 18) * s, Y(0), 12 * s, mix(pele, INK, .14) if a in (-84, 118) else pele)
    ell(im, (X(-8), Y(-124)), 166 * s, 60 * s, pele); ell(im, (X(-8), Y(-88)), 120 * s, 22 * s, mix(pele, WHITE, .55))
    for a, b in ((-130, -140), (-98, -106), (-88, -156), (-54, -128), (-20, -160), (-12, -110), (24, -138), (56, -108), (62, -160), (94, -132)): circ(im, (X(a), Y(b)), 15 * s, esc_, 6 * s)
    hx, hy = X(172), Y(-176 - 6 * ruge); [circ(im, (hx + e * 38 * s, hy - 42 * s), 17 * s, pele) for e in (-1, 1)]; [circ(im, (hx + e * 38 * s, hy - 42 * s), 8 * s, esc_) for e in (-1, 1)]; circ(im, (hx, hy), 58 * s, pele); ell(im, (hx + d * 8 * s, hy + 24 * s), 33 * s, 24 * s, mix(pele, WHITE, .7))
    [ell(im, (hx + e * 22 * s, hy - 10 * s), 9 * s, 7 * s, (120, 190, 90)) for e in (-1, 1)]; [circ(im, (hx + e * 22 * s, hy - 10 * s), 4 * s, INK) for e in (-1, 1)]; poly(im, [(hx - 10 * s, hy + 8 * s), (hx + 14 * s, hy + 8 * s), (hx + 2 * s, hy + 20 * s)], INK); [circ(im, (hx + a * s, hy + b * s), 5 * s, esc_) for a, b in ((-18, -36), (0, -42), (18, -36), (-42, 6), (42, 6))]
    if ruge > .05: ell(im, (hx + d * 6 * s, hy + 34 * s), 20 * s, 17 * s * ruge, (120, 30, 36)); [poly(im, [(hx + (e * 11 + 6 * d - 4) * s, hy + 20 * s), (hx + (e * 11 + 6 * d + 4) * s, hy + 20 * s), (hx + (e * 11 + 6 * d) * s, hy + 32 * s)], WHITE) for e in (-1, 1)]
    else: line(im, (hx - 10 * s, hy + 30 * s), (hx + 16 * s, hy + 30 * s), esc_, 4 * s)
def tucano(im, x, y, s=1.0, t=0.0, d=1):
    X = lambda a: x + d * a * s; Y = lambda b: y + (b + 3 * math.sin(t * 2)) * s; poly(im, [(X(-20), Y(30)), (X(-74), Y(120)), (X(-44), Y(126)), (X(10), Y(50))], (18, 22, 34)); ell(im, (X(0), Y(0)), 50 * s, 78 * s, (22, 28, 42), 14 * d); ell(im, (X(24), Y(-32)), 27 * s, 40 * s, (250, 244, 226)); circ(im, (X(18), Y(-74)), 38 * s, (22, 28, 42)); circ(im, (X(28), Y(-80)), 13 * s, (70, 160, 220)); circ(im, (X(28), Y(-80)), 6 * s, INK)
    poly(im, [(X(46), Y(-104)), (X(108), Y(-108)), (X(152), Y(-78)), (X(150), Y(-58)), (X(118), Y(-70)), (X(46), Y(-60))], (255, 150, 40)); circ(im, (X(144), Y(-70)), 10 * s, INK)
def coruja(im, x, y, s=1.0, t=0.0):
    ell(im, (x, y), 58 * s, 80 * s, (132, 92, 62)); [poly(im, [(x + d * 20 * s, y - 72 * s), (x + d * 54 * s, y - 60 * s), (x + d * 52 * s, y - 104 * s)], (132, 92, 62)) for d in (-1, 1)]; [ell(im, (x + a * s, y + b * s), 12 * s, 7 * s, (206, 170, 122)) for a, b in ((-20, 20), (18, 26), (0, 46), (-4, 8))]; bl = .1 if t % 2.8 < .15 else 1
    [(circ(im, (x + d * 26 * s, y - 40 * s), 25 * s, (240, 224, 190)), ell(im, (x + d * 26 * s, y - 40 * s), 13 * s, 13 * s * bl, INK)) for d in (-1, 1)]; poly(im, [(x - 9 * s, y - 30 * s), (x + 9 * s, y - 30 * s), (x, y - 10 * s)], ORANGE)
def sagui(im, x, y, s=1.0, t=0.0):
    pts = [(x - 40 * s - 60 * s * math.sin(k * .2), y + 20 * s + 12 * s * k) for k in range(16)]; [line(im, a, b, (90, 84, 88) if k % 2 else (210, 204, 200), 17 * s) for k, (a, b) in enumerate(zip(pts, pts[1:]))]; ell(im, (x, y), 46 * s, 62 * s, (128, 112, 108)); circ(im, (x + 8 * s, y - 76 * s), 40 * s, (146, 128, 120))
    [[line(im, (x + (8 + d * 34) * s, y - 80 * s), (x + (8 + d * (62 + 6 * (j % 2))) * s, y + (-118 + 18 * j) * s), WHITE, 7 * s) for j in range(5)] for d in (-1, 1)]; ell(im, (x + 8 * s, y - 68 * s), 24 * s, 22 * s, (232, 206, 180)); [circ(im, (x + (8 + d * 12) * s, y - 80 * s), 6 * s, INK) for d in (-1, 1)]; circ(im, (x + 8 * s, y - 104 * s), 8 * s, WHITE); arc(im, (x + 8 * s, y - 64 * s), 9 * s, 6 * s, 10, 170, INK, 3 * s)
def lobo(im, x, y, s=1.0, t=0.0, d=1, passo=1.0):
    """lobo-guará de lado (pés em y)"""
    X = lambda a: x + d * a * s; Y = lambda b: y + b * s; c = (214, 110, 48)
    for k, a in enumerate((-78, -50, 62, 90)): q = 22 * math.sin(t * 5 + k * 1.7) * passo; line(im, (X(a), Y(-120)), (X(a + q), Y(0)), (40, 28, 30), 17 * s)
    poly(im, [(X(-100), Y(-190)), (X(80), Y(-196)), (X(112), Y(-130)), (X(-92), Y(-120))], c); circ(im, (X(-92), Y(-156)), 34 * s, c); circ(im, (X(86), Y(-162)), 36 * s, c); line(im, (X(-110), Y(-170)), (X(-168), Y(-118)), (238, 226, 206), 24 * s); poly(im, [(X(60), Y(-196)), (X(120), Y(-150)), (X(166), Y(-246)), (X(126), Y(-268))], c); line(im, (X(66), Y(-200)), (X(128), Y(-262)), (50, 32, 32), 13 * s)
    circ(im, (X(152), Y(-262)), 32 * s, c); poly(im, [(X(170), Y(-280)), (X(236), Y(-246)), (X(168), Y(-236))], c); circ(im, (X(232), Y(-248)), 9 * s, INK); [poly(im, [(X(a), Y(-280)), (X(a + 30), Y(-284)), (X(a + 4), Y(-348))], c) for a in (124, 150)]; circ(im, (X(164), Y(-268)), 5 * s, INK)
def abelha(im, x, y, s=1.0, t=0.0, viva=True): f = math.sin(t * 34) if viva else .2; [ell(im, (x + d * 16 * s, y - 34 * s), 15 * s, (28 + 6 * f) * s, (214, 236, 250), d * 24) for d in (-1, 1)]; ell(im, (x, y), 42 * s, 26 * s, YELLOW); [line(im, (x + a * s, y - 22 * s), (x + a * s, y + 22 * s), INK, 9 * s) for a in (-14, 8)]; circ(im, (x + 40 * s, y - 2 * s), 16 * s, INK); crossx(im, (x + 42 * s, y - 2 * s), 5 * s, WHITE, 3 * s) if not viva else circ(im, (x + 45 * s, y - 5 * s), 4 * s, WHITE)
def peixe(im, x, y, s=1.0, c=ORANGE, d=1): poly(im, [(x - d * 40 * s, y), (x - d * 86 * s, y - 34 * s), (x - d * 86 * s, y + 34 * s)], mix(c, INK, .15)); ell(im, (x, y), 58 * s, 30 * s, c); circ(im, (x + d * 32 * s, y - 7 * s), 7 * s, WHITE); circ(im, (x + d * 34 * s, y - 7 * s), 3.5 * s, INK)
def trator(im, x, y, s=1.0, t=0.0, d=-1):
    X = lambda a: x + d * a * s; Y = lambda b: y + b * s; rrect(im, min(X(-90), X(70)), Y(-120), max(X(-90), X(70)), Y(-50), 8, (240, 178, 40)); rrect(im, min(X(-70), X(0)), Y(-190), max(X(-70), X(0)), Y(-116), 6, (240, 178, 40)); rrect(im, min(X(-58), X(-12)), Y(-178), max(X(-58), X(-12)), Y(-126), 4, (150, 200, 220)); rrect(im, min(X(-104), X(90)), Y(-52), max(X(-104), X(90)), Y(0), 26 * s, (40, 40, 46)); [circ(im, (X(a), Y(-26)), 17 * s, (120, 120, 128)) for a in (-74, -24, 26, 66)]
    poly(im, [(X(104), Y(-110)), (X(128), Y(-100)), (X(128), Y(-6)), (X(146), Y(4)), (X(100), Y(4))], (170, 176, 184)); line(im, (X(60), Y(-44)), (X(110), Y(-50)), (120, 120, 128), 13 * s); smoke(im, X(40), Y(-130), .6 * s, t, (110, 100, 100), 5, 20)
def saci_novo(im, x, y, s=1.0, t=0.0):
    """guardião da mata: redemoinho de folhas e gorro vermelho (figura de luz verde, original)"""
    for k in range(9): q = k / 8; ry = 14 + 6 * q; arc(im, (x + 10 * math.sin(t * 3 + k), y - 210 * s * q), (40 + 96 * q) * s, ry * s, (t * 240 + k * 50) % 360, (t * 240 + k * 50) % 360 + 230, mix((120, 220, 150), (210, 240, 170), q), 8 * s)
    aura(im, x, y - 260 * s, 130 * s, (140, 240, 160), t, .4); c = (70, 176, 104); line(im, (x, y - 200 * s), (x, y - 96 * s), c, 30 * s); poly(im, [(x - 62 * s, y - 300 * s), (x + 62 * s, y - 300 * s), (x + 34 * s, y - 180 * s), (x - 34 * s, y - 180 * s)], c); [ell(im, (x + d * (30 + 14 * j) * s, y + (-280 + 34 * j) * s), 26 * s, 12 * s, (150, 214, 100), d * 40) for d in (-1, 1) for j in range(3)]
    [line(im, (x + d * 52 * s, y - 290 * s), (x + d * 116 * s, y + (-330 + 14 * math.sin(t * 3)) * s), c, 20 * s) for d in (-1, 1)]; circ(im, (x, y - 352 * s), 54 * s, c); poly(im, [(x - 58 * s, y - 372 * s), (x + 58 * s, y - 372 * s), (x + 40 * s, y - 440 * s), (x + 84 * s, y - 470 * s), (x + 4 * s, y - 462 * s)], (226, 54, 60)); rrect(im, x - 60 * s, y - 386 * s, x + 60 * s, y - 364 * s, 9 * s, (190, 36, 46)); [ell(im, (x + d * 20 * s, y - 348 * s), 8 * s, 10 * s, INK) for d in (-1, 1)]; arc(im, (x, y - 334 * s), 20 * s, 12 * s, 10, 170, INK, 5 * s)
# ---- orquestra
def flauta(im, x, y, s=1.0, a=-14, c=SILVER): f = lambda p: xf([p], x, y, s, a)[0]; line(im, f((-150, 0)), f((150, 0)), c, 17 * s); [circ(im, f((q, -3)), 9 * s, mix(c, INK, .3)) for q in range(-60, 130, 26)]; ell(im, f((-112, 0)), 20 * s, 12 * s, mix(c, INK, .25), a)
def clarinete(im, x, y, s=1.0, a=60): f = lambda p: xf([p], x, y, s, a)[0]; line(im, f((-150, 0)), f((120, 0)), (34, 32, 40), 19 * s); poly(im, [f((110, -10)), f((160, -28)), f((160, 28)), f((110, 10))], (34, 32, 40)); [circ(im, f((q, 0)), 6 * s, SILVER) for q in range(-90, 100, 28)]; line(im, f((-150, 0)), f((-176, -4)), (220, 190, 130), 11 * s)
def trompa(im, x, y, s=1.0, c=GOLD): circ(im, (x, y), 74 * s, c, 15 * s); circ(im, (x, y), 46 * s, mix(c, INK, .18), 11 * s); poly(im, xf([(40, 40), (70, 14), (176, 60), (100, 150)], x, y, s, 0), c); ell(im, xf([(138, 106)], x, y, s, 0)[0], 62 * s, 24 * s, mix(c, INK, .4), -50); pline(im, xf([(-60, -46), (-120, -90)], x, y, s, 0), c, 12 * s)
def trompete(im, x, y, s=1.0, a=-12, c=GOLD): f = lambda p: xf([p], x, y, s, a)[0]; line(im, f((-150, 0)), f((90, 0)), c, 13 * s); poly(im, [f((80, -9)), f((160, -46)), f((160, 46)), f((80, 9))], c); [pline(im, [f((-70, 0)), f((-90, 24)), f((-70, 48)), f((50, 48)), f((70, 24)), f((50, 0))], c, 11 * s)]; [line(im, f((q, -26)), f((q, 48)), mix(c, INK, .3), 13 * s) for q in (-34, -8, 18)]; line(im, f((-150, -10)), f((-150, 10)), SILVER, 11 * s)
def timpano(im, x, y, s=1.0, hit=0.0, c=(196, 110, 62)): poly(im, [(x + 92 * s * math.cos(a), y + 100 * s * math.sin(a)) for a in np.linspace(0, math.pi, 24)], c); ell(im, (x, y), 96 * s, 24 * s, SILVER); ell(im, (x, y), 84 * s, 18 * s, mix((246, 238, 220), YELLOW, hit)); [line(im, (x + d * 56 * s, y + 70 * s), (x + d * 78 * s, y + 130 * s), INK, 9 * s) for d in (-1, 1)]
def harpa(im, x, y, s=1.0, t=0.0, c=GOLD):
    pline(im, xf([(-90, 170), (90, 170), (110, -60), (60, -176), (0, -150), (-60, -200), (-104, -170), (-90, 170)], x, y, s, 0), c, 19 * s); [line(im, *xf([(-70 + 17 * k + 2 * math.sin(t * 20 + k), -170 + 6 * k), (-60 + 15 * k, 160)], x, y, s, 0), (250, 246, 226), 3 * s) for k in range(10)]
def _mini(im, x, y, s, k, c, t, i, on):
    b = math.sin(t * 5 + i * .3) * on; rrect(im, x - 27 * s, y - 28 * s, x + 27 * s, y + 46 * s, 16 * s, (26, 30, 44)); poly(im, [(x - 8 * s, y - 28 * s), (x + 8 * s, y - 28 * s), (x, y - 4 * s)], WHITE); circ(im, (x, y - 46 * s), 19 * s, SKINS[i % 5]); arc(im, (x, y - 50 * s), 15 * s, 14 * s, 180, 360, [(36, 26, 28), (96, 64, 42), (30, 24, 40), (180, 170, 160)][i % 4], 10 * s)
    if k == 'c': ell(im, (x + 14 * s, y + 2 * s), 15 * s, 23 * s, c, -40); line(im, (x + (2 + 14 * b) * s, y + 26 * s), (x + (34 + 14 * b) * s, y - 26 * s), WHITE, 4 * s)
    elif k == 'm': line(im, (x, y - 34 * s), (x + 22 * s, y + 24 * s), c, 8 * s)
    elif k == 't': line(im, (x, y - 32 * s), (x + 30 * s, y - 20 * s), c, 8 * s); circ(im, (x + 34 * s, y - 18 * s), 13 * s, c)
    else: ell(im, (x, y + 24 * s), 36 * s, 15 * s, c); line(im, (x - 22 * s, y - 6 * s), (x - 10 * s, y + (16 - 14 * max(0, b)) * s), WHITE, 5 * s)
FAM = {'c': (255, 140, 60), 'm': (90, 210, 130), 't': (255, 206, 64), 'p': (90, 190, 240)}
def orquestra(im, x, y, s=1.0, t=0.0, on=1.0, foco=None):
    """orquestra sinfônica em meia-lua (centro do palco em x, y); foco = c, m, t ou p"""
    for k, n, row, sp in (('p', 5, 4, 190), ('t', 9, 3, 116), ('m', 9, 2, 106), ('c', 12, 1, 92), ('c', 10, 0, 92)):
        pos = [((j - (n - 1) / 2) * sp, row, j) for j in range(n)]; pos = [(x + (d + (46 if d > 0 else -46) * (row < 2)) * s, y - (row * 92 - 60 * (d / 520) ** 2 * (1 if row < 4 else .4)) * s) for d, _, j in pos]
        f = lambda v: [_mini(v, px, py, .98 * s, k, FAM[k], t, i + row, on) for i, (px, py) in enumerate(pos)]; layer(im, 1 if foco in (None, k) else .25, f)
def maestro(im, x, y, s=1.0, t=0.0, on=1.0):
    b = math.sin(t * 3.2) * on; skn = SKINS[3]; [pline(im, [(x + d * 100 * s, y + 40 * s), (x + d * 176 * s, y + (20 - 20 * b) * s), (x + d * (196 + 16 * b) * s, y + (-70 - 46 * b * d) * s)], (24, 26, 38), 40 * s) for d in (-1, 1)]; [circ(im, (x + d * (196 + 16 * b) * s, y + (-86 - 46 * b * d) * s), 21 * s, skn) for d in (-1, 1)]; line(im, (x + (196 + 16 * b) * s, y + (-90 - 46 * b) * s), (x + (256 + 40 * b) * s, y + (-176 - 60 * b) * s), WHITE, 6 * s)
    cara(im, x, y, s, (24, 26, 38), skn, 'curto', 'neutro', t, hc=(120, 116, 116), gola=False); poly(im, [(x - 34 * s, y + 8 * s), (x + 34 * s, y + 8 * s), (x, y + 96 * s)], WHITE); [poly(im, [(x, y + 26 * s), (x + d * 28 * s, y + 12 * s), (x + d * 28 * s, y + 42 * s)], INK) for d in (-1, 1)]
def cantora(im, x, y, s=1.0, t=0.0, canta=1, c=(190, 40, 84)):
    """soprano em traje de concerto (busto, base em y+190s)"""
    [pline(im, [(x + d * 100 * s, y + 50 * s), (x + d * 170 * s, y + 96 * s), (x + d * (150 + 8 * math.sin(t * 2)) * s, y + (20 + 8 * math.sin(t * 2)) * s)], SKINS[0], 27 * s) for d in (-1, 1)]; cara(im, x, y, s, c, SKINS[0], 'coque', 'canta' if canta else 'neutro', t, hc=(34, 22, 26), gola=False); poly(im, [(x - 60 * s, y + 6 * s), (x + 60 * s, y + 6 * s), (x + 20 * s, y + 52 * s), (x - 20 * s, y + 52 * s)], SKINS[0]); [circ(im, (x + 9 * k * s, y + (30 + 16 - .5 * k * k) * s), 5 * s, GOLD) for k in range(-5, 6)]; [circ(im, (x + d * 68 * s, y - 66 * s), 7 * s, GOLD) for d in (-1, 1)]
    if canta: [arc(im, (x + 96 * s, y - 58 * s), (40 + 34 * j) * s, (40 + 34 * j) * s, -34, 34, mix(YELLOW, c, .2 * j), 8 * s) for j in range(3) if (t * 2.4) % 4 > j]
def silhueta(im, x0, x1, y, t, amp=1.0, n=17, cs=((84, 200, 120), (64, 196, 224), (255, 206, 64)), q=0.0):
    """floresta-equalizador: a altura das árvores acompanha o som; q = 1 queimada"""
    for k in range(n):
        h = (46 + 150 * amp * abs(math.sin(k * .9 + t * 2.1) * math.sin(k * .37 + t * 1.3))); x = lerp(x0, x1, (k + .5) / n); wd = (x1 - x0) / n * .33; c = mix(cs[k % len(cs)], (60, 40, 40), q); rrect(im, x - 6, y - h * .5, x + 5, y, 2, mix(BROWN, INK, .5 * q))
        if q < .9: [ell(im, (x + a * wd, y - h * b), wd * r_, max(9, h * .2), mix(c, WHITE, z)) for a, b, r_, z in ((-.34, .42, .66, 0), (.34, .45, .66, .06), (0, .66, .72, .12))]
    line(im, (x0, y), (x1, y), mix((120, 200, 140), (90, 60, 50), q), 6)

# ---------------- objetos novos (Saga da Amazônia: xilogravura de cordel) ----------------
PAPEL = (244, 226, 186); TINTA = (30, 20, 22)
def folheto(im, x0, y0, x1, y1, q=1.0, fn=None, tit=None, c=PAPEL, borda=RED, a=0):
    """folha de cordel: papel, moldura de xilogravura e desenho em tinta preta"""
    def f(v):
        rrect(v, x0 + 10, y0 + 12, x1 + 10, y1 + 12, 4, mix(TINTA, BG, .4)); rrect(v, x0, y0, x1, y1, 4, c); rrect(v, x0 + 12, y0 + 12, x1 - 12, y1 - 12, 2, TINTA, 6)
        for k in range(int((x1 - x0 - 40) // 26)): xx = x0 + 28 + 26 * k; [poly(v, [(xx, yy), (xx + 16, yy), (xx + 8, yy + d * 9)], borda) for yy, d in ((y0 + 18, 1), (y1 - 18, -1))]
        if fn: fn(v)
        if tit: T(v, tit, (x0 + x1) / 2, y1 - 62, 58, TINTA, 'anton', maxw=int(x1 - x0 - 60))
    layer(im, q, f)
def cortes(im, pts, c=PAPEL, th=4): [line(im, a, b, c, th) for a, b in pts]
def xarvore(im, x, y, s=1.0, c=TINTA, cc=PAPEL, sw=0.0, k=0):
    """árvore entalhada em madeira"""
    poly(im, [(x - 30 * s, y), (x - 12 * s, y - 40 * s), (x - 10 * s + sw, y - 150 * s), (x + 12 * s + sw, y - 150 * s), (x + 14 * s, y - 40 * s), (x + 34 * s, y)], c); cortes(im, [((x - 3 * s, y - 20 * s), (x - 1 * s + sw * .6, y - 130 * s)), ((x + 7 * s, y - 34 * s), (x + 6 * s + sw * .6, y - 110 * s))], cc, 3 * s)
    for dx, dy, rx, ry in ((0, -200, 78, 62), (-62, -168, 56, 44), (62, -170, 56, 44)):
        cx, cy = x + dx * s + sw, y + dy * s; ell(im, (cx, cy), rx * s, ry * s, c)
        for j in range(5):
            a = -2.7 + .55 * j + k * .1; line(im, (cx + rx * .28 * s * math.cos(a), cy + ry * .28 * s * math.sin(a)), (cx + rx * .74 * s * math.cos(a), cy + ry * .74 * s * math.sin(a)), cc, 4 * s)
def xfloresta(im, y, x0, x1, n=6, s=1.0, c=TINTA, cc=PAPEL, t=0.0): [xarvore(im, lerp(x0, x1, (k + .5) / n), y - 12 * (k % 2), s * (1 + .16 * ((k * 5) % 3 - 1)), c, cc, 5 * math.sin(t * 1.4 + k), k) for k in range(n)]
def xsol(im, x, y, r, t=0.0, c=RED, triste=False):
    for k in range(16): a = k * math.pi / 8 + t * .2; poly(im, [(x + r * 1.12 * math.cos(a - .12), y + r * 1.12 * math.sin(a - .12)), (x + r * 1.12 * math.cos(a + .12), y + r * 1.12 * math.sin(a + .12)), (x + r * 1.6 * math.cos(a), y + r * 1.6 * math.sin(a))], c)
    circ(im, (x, y), r, c); [circ(im, (x + d * r * .34, y - r * .14), r * .11, TINTA) for d in (-1, 1)]; arc(im, (x, y + (r * .62 if triste else r * .16)), r * .38, r * .3, 200 if triste else 20, 340 if triste else 160, TINTA, r * .1)
def xrio(im, x0, x1, y, h, t=0.0, c=(44, 116, 150), cc=PAPEL):
    bg = [(x0, y + h)] + [(x, y + 7 * math.sin(x * .03 + t * 2)) for x in np.linspace(x0, x1, 40)] + [(x1, y + h)]; poly(im, bg, c)
    for j in range(int(h // 26)): pline(im, [(x, y + 24 + 26 * j + 6 * math.sin(x * .05 + t * 2 + j * 1.7)) for x in np.linspace(x0 + 10 + 20 * (j % 2), x1 - 10 - 20 * (j % 2), 40)], cc, 3)
def dragao(im, x, y, s=1.0, t=0.0, d=-1, n=4, fogo=0.0, c=TINTA, cc=PAPEL, olho_=YELLOW):
    """dragão de ferro: cabeça de máquina com dentes de serra, chaminé e corpo de vagões (trilho em y)"""
    X = lambda a: x + d * a * s; Y = lambda b: y + b * s; box = lambda a0, b0, a1, b1, cor, r=6: rrect(im, min(X(a0), X(a1)), Y(b0), max(X(a0), X(a1)), Y(b1), r * s, cor)
    for k in range(n):
        a = -120 - 210 * k; dy = 7 * math.sin(t * 6 - k); line(im, (X(a + 14), Y(-60)), (X(a - 10), Y(-60)), c, 13 * s); box(a - 190, -150 + dy, a, -36 + dy, c); [line(im, (X(a - 24 - 34 * j), Y(-136 + dy)), (X(a - 24 - 34 * j), Y(-52 + dy)), cc, 4 * s) for j in range(5)]
        [poly(im, [(X(a - 20 - 56 * j), Y(-150 + dy)), (X(a - 62 - 56 * j), Y(-150 + dy)), (X(a - 41 - 56 * j), Y(-190 + dy))], RED) for j in range(3)]
        for w in (-48, -142): circ(im, (X(a + w), Y(-24)), 27 * s, c); circ(im, (X(a + w), Y(-24)), 15 * s, cc, 4 * s); an = t * 6; line(im, (X(a + w) - 15 * s * math.cos(an), Y(-24) - 15 * s * math.sin(an)), (X(a + w) + 15 * s * math.cos(an), Y(-24) + 15 * s * math.sin(an)), cc, 4 * s)
    box(-116, -210, 70, -40, c, 16); poly(im, [(X(-70), Y(-206)), (X(-34), Y(-206)), (X(-22), Y(-300)), (X(-82), Y(-300))], c); [circ(im, (X(-52 - 60 * ((t * .5 + j / 5) % 1)), Y(-320 - 150 * ((t * .5 + j / 5) % 1))), (18 + 34 * ((t * .5 + j / 5) % 1)) * s, mix((90, 70, 66), BG, .3 * j % 1)) for j in range(5)]
    ab = 16 + 14 * abs(math.sin(t * 4)); poly(im, [(X(60), Y(-206)), (X(210), Y(-176 - ab * .6)), (X(226), Y(-120 - ab * .6)), (X(60), Y(-112))], c); poly(im, [(X(60), Y(-96)), (X(214), Y(-84 + ab * .6)), (X(196), Y(-44 + ab * .6)), (X(60), Y(-40))], c)
    for j in range(6): a = 78 + 24 * j; yy = -113 - (ab * .6) * (j + 1) / 6; poly(im, [(X(a), Y(yy)), (X(a + 20), Y(yy)), (X(a + 10), Y(yy + 26))], WHITE); y2 = -94 + (12 + ab * .6) * (j + 1) / 7; poly(im, [(X(a), Y(y2)), (X(a + 20), Y(y2)), (X(a + 10), Y(y2 - 24))], WHITE)
    circ(im, (X(96), Y(-166)), 21 * s, olho_); circ(im, (X(101), Y(-166)), 9 * s, RED); line(im, (X(70), Y(-196)), (X(122), Y(-180)), cc, 6 * s); poly(im, [(X(20), Y(-208)), (X(48), Y(-208)), (X(10), Y(-270))], RED); [line(im, (X(-100 + 26 * j), Y(-190)), (X(-100 + 26 * j), Y(-62)), cc, 4 * s) for j in range(5)]
    for w in (-70, 24): circ(im, (X(w), Y(-24)), 34 * s, c); circ(im, (X(w), Y(-24)), 20 * s, cc, 5 * s)
    if fogo > .05: fire_h = lambda L, cor, q: poly(im, [(X(214), Y(-116)), (X(214 + L), Y(-150 + 12 * math.sin(t * 11))), (X(214 + L * .8), Y(-104)), (X(214 + L * 1.1), Y(-80 + 10 * math.sin(t * 9))), (X(214), Y(-86))], cor); fire_h(190 * fogo, RED, 1); fire_h(120 * fogo, ORANGE, 1); fire_h(66 * fogo, YELLOW, 1)
def trilhos(im, y, t=0.0, x0=0, x1=W, c=TINTA): [rrect(im, x, y + 6, x + 34, y + 22, 2, c) for x in np.arange(x0 - (t * 90) % 70, x1, 70)]; line(im, (x0, y + 4), (x1, y + 4), c, 7)
def caipora(im, x, y, s=1.0, t=0.0, c=(150, 60, 40), braco=0.0, d=1):
    """guardião da mata montado num porco-do-mato (figura original, pés em y)"""
    X = lambda a: x + d * a * s; Y = lambda b: y + (b + 4 * math.sin(t * 3)) * s; [line(im, (X(a), Y(-60)), (X(a), y), TINTA, 17 * s) for a in (-78, -44, 48, 82)]; ell(im, (X(0), Y(-88)), 112 * s, 54 * s, TINTA); circ(im, (X(112), Y(-100)), 42 * s, TINTA); rrect(im, min(X(134), X(172)), Y(-104), max(X(134), X(172)), Y(-76), 8 * s, TINTA); [line(im, (X(-80 + 30 * k), Y(-128 + abs(k - 3) * 4)), (X(-92 + 30 * k), Y(-104)), PAPEL, 4 * s) for k in range(6)]; circ(im, (X(122), Y(-112)), 6 * s, YELLOW); poly(im, [(X(92), Y(-134)), (X(116), Y(-136)), (X(98), Y(-170))], TINTA)
    line(im, (X(-10), Y(-120)), (X(26), Y(-64)), c, 21 * s); poly(im, [(X(-40), Y(-126)), (X(34), Y(-126)), (X(26), Y(-218)), (X(-30), Y(-218))], c); [ell(im, (X(-34 + 17 * k), Y(-126)), 10 * s, 24 * s, (60, 140, 80)) for k in range(5)]
    q = braco; line(im, (X(20), Y(-204)), (X(74 + 16 * q), Y(-190 - 66 * q)), c, 17 * s); line(im, (X(78 + 16 * q), Y(-100 - 60 * q)), (X(70 + 18 * q), Y(-330 - 40 * q)), BROWN, 9 * s); poly(im, [(X(58 + 18 * q), Y(-326 - 40 * q)), (X(84 + 18 * q), Y(-328 - 40 * q)), (X(70 + 20 * q), Y(-382 - 40 * q))], (60, 140, 80)); line(im, (X(-22), Y(-200)), (X(-58), Y(-150)), c, 17 * s)
    circ(im, (X(0), Y(-256)), 42 * s, c); [poly(im, [(X(-40 + 13 * k), Y(-272)), (X(-26 + 13 * k), Y(-276)), (X(-60 + 17 * k), Y(-336 + 5 * abs(k - 3)))], (226, 74, 40)) for k in range(7)]; [circ(im, (X(a), Y(-258)), 8 * s, YELLOW) for a in (2, 28)]; [circ(im, (X(a + 2), Y(-258)), 3.5 * s, INK) for a in (2, 28)]; line(im, (X(4), Y(-236)), (X(30), Y(-238)), INK, 5 * s)
def iara(im, x, y, s=1.0, t=0.0):
    pts = [(x + 26 * s * math.sin(k * .5 + t * 1.5) * k / 8, y - 100 * s + 24 * s * k) for k in range(9)]; [circ(im, p, (46 - 4 * k) * s, (40, 140, 130)) for k, p in enumerate(pts)]; e = pts[-1]; poly(im, [(e[0], e[1] - 10 * s), (e[0] - 60 * s, e[1] + 44 * s), (e[0], e[1] + 26 * s), (e[0] + 60 * s, e[1] + 44 * s)], (40, 140, 130)); [arc(im, (p[0], p[1]), 26 * s, 14 * s, 20, 160, PAPEL, 4 * s) for p in pts[1:7]]
    cara(im, x, y - 250 * s, .78 * s, (40, 140, 130), SKINS[1], 'longo', 'canta', t, gola=False); flor(im, x + 52 * s, y - 370 * s, 17 * s, YELLOW)
def uirapuru(im, x, y, s=1.0, t=0.0, d=1):
    X = lambda a: x + d * a * s; Y = lambda b: y + b * s; ell(im, (X(0), Y(0)), 62 * s, 42 * s, TINTA, -14 * d); circ(im, (X(52), Y(-36)), 32 * s, (214, 84, 40)); poly(im, [(X(78), Y(-44)), (X(122), Y(-34 - 5 * math.sin(t * 8))), (X(80), Y(-26))], YELLOW); circ(im, (X(60), Y(-42)), 6 * s, WHITE); poly(im, [(X(-50), Y(-6)), (X(-124), Y(-40)), (X(-116), Y(14))], TINTA); a = 16 * math.sin(t * 4); poly(im, [(X(-22), Y(-12)), (X(26), Y(-14)), (X(-40), Y(-70 - a))], (214, 84, 40)); [arc(im, (X(122), Y(-34)), (26 + 26 * j) * s, (26 + 26 * j) * s, -36 if d > 0 else 144, 36 if d > 0 else 216, YELLOW, 6 * s) for j in range(3) if (t * 3) % 4 > j]
def tamandua(im, x, y, s=1.0, t=0.0, d=1, anda=1.0):
    X = lambda a: x + d * a * s; Y = lambda b: y + b * s; [line(im, (X(a), Y(-60)), (X(a + 13 * anda * math.sin(t * 4 + a)), y), TINTA, 25 * s) for a in (-60, -26, 50, 82)]; ell(im, (X(8), Y(-88)), 112 * s, 48 * s, TINTA); poly(im, [(X(-90), Y(-110)), (X(-250), Y(-150)), (X(-262), Y(-60)), (X(-196), Y(-14)), (X(-86), Y(-70))], TINTA); [line(im, (X(-110 - 22 * k), Y(-106 - 4 * k)), (X(-116 - 22 * k), Y(-52 + 5 * k)), PAPEL, 4 * s) for k in range(6)]
    poly(im, [(X(94), Y(-126)), (X(140), Y(-122)), (X(258), Y(-58)), (X(252), Y(-46)), (X(120), Y(-66))], TINTA); poly(im, [(X(20), Y(-128)), (X(104), Y(-100)), (X(56), Y(-62))], PAPEL); circ(im, (X(136), Y(-100)), 6 * s, PAPEL); circ(im, (X(108), Y(-126)), 14 * s, TINTA)
def tartaruga(im, x, y, s=1.0, t=0.0, d=1):
    X = lambda a: x + d * a * s; Y = lambda b: y + b * s; [ell(im, (X(a + 9 * math.sin(t * 4 + a)), Y(-14)), 24 * s, 17 * s, (90, 130, 70)) for a in (-58, 56)]; circ(im, (X(106), Y(-46 + 3 * math.sin(t * 4))), 25 * s, (90, 130, 70)); circ(im, (X(114), Y(-52)), 5 * s, INK); poly(im, [(X(92 * math.cos(a)), Y(-22 - 80 * math.sin(a))) for a in np.linspace(0, math.pi, 22)], TINTA); [line(im, (X(p), Y(q)), (X(r_), Y(u_)), PAPEL, 5 * s) for p, q, r_, u_ in ((-60, -24, -30, -76), (-30, -76, 30, -76), (30, -76, 60, -24), (-18, -24, -30, -76), (18, -24, 30, -76))]
def cata(im, x, y, s=1.0, k='castanheiro', t=0.0, mood='neutro'):
    """personagens do conflito de terra: castanheiro, seringueiro, posseiro, grileiro, violeiro"""
    c, sk, hat, cab = {'castanheiro': ((190, 120, 60), SKINS[0], 'roca', 'curto'), 'seringueiro': ((70, 140, 100), SKINS[4], 'palha', 'curto'), 'posseiro': ((64, 120, 180), SKINS[1], 'palha', 'curto'), 'grileiro': ((70, 60, 74), SKINS[3], 'feltro', 'curto'), 'violeiro': ((196, 74, 52), SKINS[4], 'roca', 'curto')}[k]
    cara(im, x, y, s, c, sk, cab, mood, t, hat)
    if k == 'castanheiro': poly(im, [(x + 70 * s, y + 60 * s), (x + 190 * s, y + 60 * s), (x + 172 * s, y + 180 * s), (x + 88 * s, y + 180 * s)], (150, 104, 56)); [line(im, (x + (78 + 24 * j) * s, y + 64 * s), (x + (92 + 19 * j) * s, y + 176 * s), PAPEL, 4 * s) for j in range(5)]; [circ(im, (x + (90 + 27 * j) * s, y + 52 * s), 19 * s, BROWN) for j in range(4)]
    elif k == 'seringueiro': rrect(im, x + 112 * s, y - 130 * s, x + 176 * s, y + 200 * s, 8 * s, (120, 86, 58)); [line(im, (x + 114 * s, y + (-90 + 34 * j) * s), (x + 146 * s, y + (-70 + 34 * j) * s), PAPEL, 5 * s) for j in range(5)]; line(im, (x + 146 * s, y - 86 * s), (x + 146 * s, y + 92 * s), WHITE, 5 * s); rrect(im, x + 124 * s, y + 92 * s, x + 168 * s, y + 130 * s, 5, SILVER)
    elif k == 'posseiro': line(im, (x + 130 * s, y - 130 * s), (x + 150 * s, y + 190 * s), BROWN, 12 * s); poly(im, [(x + 96 * s, y - 140 * s), (x + 160 * s, y - 146 * s), (x + 158 * s, y - 116 * s), (x + 100 * s, y - 108 * s)], SILVER)
    elif k == 'grileiro': doc(im, x + 128 * s, y + 90 * s, .82 * s, RED); T(im, 'FALSO', x + 128 * s, y + 96 * s, int(44 * s), RED, 'anton')
    else: violao(im, x + 20 * s, y + 128 * s, .95 * s, 62); [circ(im, (x + a * s, y + b * s), 19 * s, sk) for a, b in ((-34, 150), (112, 74))]
def lagrima(im, x, y, s, t): [gota(im, x + d * 28 * s, y + (-84 + 90 * ((t * .6 + .5 * (d > 0)) % 1)) * s, .16 * s) for d in (-1, 1)]
def domino(im, x0, x1, y, t, n=12, h=170, c=PAPEL):
    """fila de dominós que caem um a um (t = 0 a 1)"""
    for k in range(n): q = eio(clamp(t * (n + 1) - k)); a = 64 * q; x = lerp(x0, x1, k / (n - 1)); poly(im, xf([(-13, 0), (13, 0), (13, -h), (-13, -h)], x, y, 1, a), mix(c, RED, q)); p = xf([(0, -h * .28), (0, -h * .72)], x, y, 1, a); [circ(im, e, 6, TINTA) for e in p]

# ---------------- objetos novos (Quatro Contas: contas, princesas encantadas, terreiro e carimbó) ----------------
CV, CA, CB, CG = (226, 48, 62), (250, 200, 50), (246, 244, 236), (40, 170, 96)
QC = [CV, CA, CG, CB]
def conta(im, x, y, r, c, a=1.0): ball(im, (x, y), max(2, r), c, a); ell(im, (x, y - r * .82), r * .22, r * .08, mix(c, INK, .5)) if r > 22 else None
def fio(im, pts, r, cs, q=1.0, linha=(230, 214, 180)):
    """fio de contas ao longo de uma curva; q = quanto já foi enfiado"""
    d = [0]
    for a, b in zip(pts, pts[1:]): d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    pline(im, pts, linha, max(2, r * .22)); n = max(1, int(d[-1] / (2 * r))); xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    for k in range(int(n * clamp(q))): s = (k + .5) / n * d[-1]; conta(im, float(np.interp(s, d, xs)), float(np.interp(s, d, ys)), r, cs[k % len(cs)])
def colar(im, x, y, w, h, r, cs, q=1.0): fio(im, [(x + w * math.cos(a), y + h * math.sin(a)) for a in np.linspace(math.pi * -.06, math.pi * 1.06, 60)], r, cs, q)
def arara(im, x, y, s=1.0, t=0.0, d=1, c=CV):
    X = lambda a: x + d * a * s; Y = lambda b: y + (b + 3 * math.sin(t * 2)) * s; poly(im, [(X(-16), Y(50)), (X(16), Y(56)), (X(-30), Y(230)), (X(-54), Y(222))], c); poly(im, [(X(-20), Y(60)), (X(-2), Y(60)), (X(-52), Y(200))], (40, 110, 200)); ell(im, (X(0), Y(0)), 46 * s, 82 * s, c, 10 * d); f = 10 * math.sin(t * 3); poly(im, [(X(-34), Y(-40)), (X(8), Y(-30)), (X(0), Y(70)), (X(-44 - f * .4), Y(110))], (250, 200, 50)); poly(im, [(X(-36), Y(10)), (X(2), Y(20)), (X(-46 - f * .4), Y(122))], (40, 110, 200)); circ(im, (X(14), Y(-86)), 44 * s, c); ell(im, (X(30), Y(-84)), 25 * s, 27 * s, WHITE); circ(im, (X(28), Y(-90)), 6 * s, INK); poly(im, [(X(44), Y(-112)), (X(84), Y(-92)), (X(70), Y(-52)), (X(60), Y(-72)), (X(44), Y(-70))], (50, 44, 50))
def jiboia(im, x, y, s=1.0, t=0.0, c=CA):
    p = [(x + (-150 + 13 * k) * s, y + 44 * s * math.sin(k * .55 + t * 1.6)) for k in range(24)]; [circ(im, a, (13 + 13 * math.sin(math.pi * min(1, (k + 4) / 26))) * s, c) for k, a in enumerate(p)]; [ell(im, a, 13 * s, 9 * s, mix(c, (90, 50, 20), .7), 30) for a in p[2:22:3]]; h = p[-1]; ell(im, (h[0] + 22 * s, h[1]), 36 * s, 23 * s, c); circ(im, (h[0] + 32 * s, h[1] - 8 * s), 5 * s, INK); line(im, (h[0] + 56 * s, h[1] + 2 * s), (h[0] + (74 + 8 * math.sin(t * 8)) * s, h[1] + 2 * s), CV, 4 * s)
def borboleta(im, x, y, s=1.0, t=0.0, c=CA): f = .35 + .65 * abs(math.cos(t * 4)); [(ell(im, (x + d * 40 * s * f, y - 24 * s), 42 * s * f, 38 * s, c, d * 20), ell(im, (x + d * 32 * s * f, y + 26 * s), 30 * s * f, 28 * s, mix(c, (230, 120, 30), .5), -d * 20), circ(im, (x + d * 44 * s * f, y - 24 * s), 11 * s * f + 1, (60, 120, 210))) for d in (-1, 1)]; ell(im, (x, y), 7 * s, 40 * s, INK); [line(im, (x, y - 36 * s), (x + d * 17 * s, y - 64 * s), INK, 3 * s) for d in (-1, 1)]
def protetora(im, x, y, s=1.0, k=0, t=0.0, mood='neutro', nav=False):
    """as quatro protetoras (figuras originais): 0 Mariana, 1 Jarina, 2 Herondina, 3 Jurema; base em y+190s"""
    c = QC[k]; sk = [SKINS[3], SKINS[1], SKINS[0], SKINS[4]][k]; aura(im, x, y - 40 * s, 175 * s, c, t, .30)
    if k < 3:
        rrect(im, x - 100 * s, y - 192 * s, x + 100 * s, y + 130 * s, 84 * s, mix(c, INK, .30)); cara(im, x, y, s, c, sk, 'longo', mood, t, hc=(34, 24, 28), gola=False); arc(im, (x, y - 100 * s), 82 * s, 92 * s, 180, 360, c, 25 * s); [circ(im, (x + 78 * s * math.cos(a), y - 104 * s + 84 * s * math.sin(a)), 7 * s, GOLD) for a in np.linspace(math.pi * 1.1, math.pi * 1.9, 9)]; poly(im, [(x - 13 * s, y - 196 * s), (x + 13 * s, y - 196 * s), (x, y - 228 * s)], GOLD); circ(im, (x, y - 186 * s), 12 * s, [CV, CA, CG][k]); circ(im, (x, y - 186 * s), 12 * s, GOLD, 4 * s)
    else:
        cara(im, x, y, s, (232, 232, 222), sk, 'longo', mood, t, hc=(26, 20, 24), gola=False); [ell(im, (x + 84 * s * math.cos(a), y - 128 * s + 60 * s * math.sin(a)), 30 * s, 12 * s, [CG, (70, 190, 110), (120, 200, 90)][j % 3], math.degrees(a)) for j, a in enumerate(np.linspace(math.pi, 2 * math.pi, 11))]
    colar(im, x, y + 18 * s, 66 * s, 78 * s, 9 * s, [c, GOLD, c])
def menina(im, x, y, s=1.0, t=0.0, mood='riso', c=(246, 244, 236)):
    """criança genérica, de vestido branco, com fio de contas"""
    cara(im, x, y, s, c, SKINS[4], 'cacho', mood, t, gola=False); [flor(im, x + d * 74 * s, y - 150 * s, 20 * s, CV) for d in (-1, 1)]; colar(im, x, y + 18 * s, 66 * s, 80 * s, 10 * s, QC)
def micflor(im, x, y, s=1.0, t=0.0, canta=1):
    """microfone com flores: a voz da cantora, sem retratar a artista"""
    rrect(im, x - 15 * s, y + 10 * s, x + 15 * s, y + 260 * s, 8 * s, (50, 44, 66)); rrect(im, x - 90 * s, y + 250 * s, x + 90 * s, y + 274 * s, 10 * s, (50, 44, 66)); mic(im, x, y, 1.15 * s); [flor(im, x + 62 * s * math.cos(a), y + 40 * s + 34 * s * math.sin(a), 25 * s, [CV, CA, WHITE, (250, 130, 170), CG][k % 5]) for k, a in enumerate(np.linspace(-.2, math.pi + .2, 6))]
    if canta: [arc(im, (x, y - 40 * s), (90 + 44 * j) * s, (90 + 44 * j) * s, a0, a0 + 60, mix(CA, BG, .2 * j), 8 * s) for j in range(3) for a0 in (-30, 150) if (t * 2.6) % 4 > j]
def curimbo(im, x, y, s=1.0, hit=0.0, c=(150, 92, 52)):
    """curimbó: tambor deitado, de tronco escavado, tocado com as mãos"""
    rrect(im, x - 170 * s, y - 62 * s, x + 150 * s, y + 62 * s, 22 * s, c); [line(im, (x - 150 * s, y + d * s), (x + 130 * s, y + (d + 5) * s), mix(c, INK, .3), 4 * s) for d in (-36, -12, 14, 38)]; ell(im, (x - 168 * s, y), 34 * s, 70 * s, mix(c, INK, .35)); ell(im, (x - 172 * s, y), 28 * s, 62 * s, mix((240, 226, 196), YELLOW, hit)); [line(im, (x + a * s, y + 60 * s), (x + (a - 20) * s, y + 104 * s), mix(c, INK, .4), 15 * s) for a in (-90, 80)]
    if hit > .1: [arc(im, (x - 180 * s, y), (60 + 34 * j) * s, (76 + 34 * j) * s, 130, 230, mix(YELLOW, BG, .25 * j), 8 * s) for j in range(3)]
def nauta(im, x, y, s=1.0, t=0.0, c=(120, 66, 44)):
    """navio da lenda, com velas coloridas"""
    a = 3.5 * math.sin(t * 1.6); f = lambda p: xf(p, x, y, s, a); poly(im, f([(-210, -40), (210, -40), (250, -86), (150, 56), (-150, 56), (-236, -96)]), c); line(im, *f([(-190, -10), (196, -10)]), GOLD, 8 * s); [(line(im, *f([(dx, -40), (dx, -h - 30)]), mix(c, INK, .3), 9 * s), poly(im, f([(dx - w, -h), (dx + w, -h), (dx + w * 1.15, -h * .55), (dx + w, -66), (dx - w, -66), (dx - w * .85, -h * .55)]), cv)) for dx, h, w, cv in ((-116, 210, 52, CV), (0, 280, 60, CA), (116, 210, 52, CG))]
def agua_(im, y, t, c=(24, 104, 130), n=4, x0=0, x1=None, y1=None):
    x1 = im.shape[1] if x1 is None else x1; y1 = im.shape[0] if y1 is None else y1
    for k in range(n): yy = y + (y1 - y) * k / n; poly(im, [(x0, y1)] + [(xx, yy + 13 * math.sin(xx * .012 + t * (1.4 + .2 * k) + k * 1.9)) for xx in np.linspace(x0, x1, 50)] + [(x1, y1)], mix(c, (120, 220, 220), .10 * (n - 1 - k)))
@lru_cache(4)
def _noite(k):
    im = grad_(*(((10, 14, 48), (30, 78, 110)), ((36, 16, 52), (150, 60, 70)), ((8, 40, 60), (24, 110, 104)))[k]); r = np.random.RandomState(3)
    if k < 2: [circ(im, (r.uniform(0, W), r.uniform(0, 480)), r.uniform(1.2, 3.6), (250, 240, 214)) for _ in range(110)]
    return im
def noite(im, k=0): im[:] = _noite(k)
def terreiro(im, t=0.0):
    """barracão em festa: palhas, bandeirinhas e luz de velas"""
    noite(im, 1); poly(im, [(120, 330), (960, 110), (1800, 330), (1740, 370), (960, 168), (180, 370)], (92, 58, 44)); [line(im, (180 + 78 * k, 352 - 9.2 * min(k, 20 - k)), (170 + 78 * k, 420 - 9.2 * min(k, 20 - k)), (190, 146, 82), 9) for k in range(21)]; [rrect(im, x - 16, 340, x + 16, 800, 4, (82, 52, 40)) for x in (230, 1690)]; cv2.rectangle(im, (0, 790), (W, H), (96, 52, 44), -1); bandeir(im, 300, 70, t, 220, 1700, 18)
def santa(im, x, y, s=1.0, t=0.0):
    """berlinda florida com manto (símbolo do Círio, sem copiar a imagem)"""
    aura(im, x, y - 120 * s, 210 * s, (255, 220, 140), t, .4); rrect(im, x - 130 * s, y - 280 * s, x + 130 * s, y, 70 * s, (236, 226, 200)); rrect(im, x - 108 * s, y - 256 * s, x + 108 * s, y, 56 * s, (60, 40, 90)); poly(im, [(x, y - 226 * s), (x + 86 * s, y - 4 * s), (x - 86 * s, y - 4 * s)], (250, 236, 190)); poly(im, [(x, y - 206 * s), (x + 56 * s, y - 4 * s), (x - 56 * s, y - 4 * s)], (70, 130, 210)); circ(im, (x, y - 204 * s), 22 * s, SKINS[1]); coroa(im, x, y - 224 * s, .32 * s); [flor(im, x + (-140 + 35 * k) * s, y + 6 * s, 25 * s, [WHITE, (250, 150, 180), CA][k % 3]) for k in range(9)]

# ---------------- objetos novos (Sinfonia nº 2, Brasília: canteiro de obras) ----------------
TERRA = (172, 84, 50); CONC = (198, 200, 206)
def capacete(im, x, y, s=1.0, c=YELLOW):
    poly(im, [(x + 84 * s * math.cos(a), y - 74 * s * math.sin(a)) for a in np.linspace(0, math.pi, 26)], c); rrect(im, x - 104 * s, y - 8 * s, x + 104 * s, y + 14 * s, 10 * s, mix(c, INK, .18)); rrect(im, x - 13 * s, y - 84 * s, x + 13 * s, y - 6 * s, 9 * s, mix(c, WHITE, .45)); [arc(im, (x + d * 40 * s, y - 4 * s), 22 * s, 60 * s, 200 if d < 0 else 270, 270 if d < 0 else 340, mix(c, INK, .2), 5 * s) for d in (-1, 1)]
@lru_cache(None)
def _obra(k):
    c1, c2, tr = (((74, 156, 216), (246, 214, 170), TERRA), ((12, 16, 48), (62, 44, 96), (74, 40, 44)), ((56, 60, 120), (250, 160, 96), (140, 68, 48)))[k]; im = np.ascontiguousarray(grad_(c1, c2)); r = np.random.RandomState(4)
    if k == 1: [circ(im, (r.randint(0, W), r.randint(0, 560)), r.uniform(1, 3), (220, 226, 250)) for _ in range(110)]
    _morro(im, 706, 26, .0021, mix(tr, c2, .5)); bgfill_(im, tr, 716); [ell(im, (r.randint(0, W), r.randint(730, 1060)), r.randint(40, 150), r.randint(4, 10), mix(tr, INK, .14)) for _ in range(34)]
    for q in range(15): x = 60 + 128 * q + r.randint(-30, 30); torta(im, x, 716 + r.randint(0, 8), .34 + .12 * r.rand(), mix((96, 128, 54), c2, .35), sw=0)
    return im
def esqueleto(im, x, y, s=1.0, n=6, q=1.0, w=150, c=CONC):
    """prédio em construção, com lajes e colunas; q = quanto já subiu"""
    m = n * clamp(q); h = 62 * s
    for k in range(int(math.ceil(m))): z = min(1, m - k); y0 = y - k * h; [rrect(im, x + (d * w / 2 - 6) * s, y0 - h * z, x + (d * w / 2 + 6) * s, y0, 0, mix(c, INK, .18)) for d in (-1, -.33, .33, 1)]; rrect(im, x - (w / 2 + 16) * s, y0 - h * z - 7 * s, x + (w / 2 + 16) * s, y0 - h * z + 5 * s, 0, c)
def grua(im, x, y, s=1.0, t=0.0, d=1, c=YELLOW, h=520):
    """guindaste de torre com carga que sobe e desce"""
    [line(im, (x + e * 17 * s, y), (x + e * 17 * s, y - h * s), c, 6 * s) for e in (-1, 1)]; [line(im, (x - 17 * s * (1 if k % 2 else -1), y - k * 34 * s), (x + 17 * s * (1 if k % 2 else -1), y - (k + 1) * 34 * s), c, 4 * s) for k in range(int(h / 34))]
    Y = y - h * s; line(im, (x - d * 150 * s, Y), (x + d * 430 * s, Y), c, 9 * s); line(im, (x - d * 150 * s, Y), (x, Y - 74 * s), c, 4 * s); line(im, (x + d * 400 * s, Y), (x, Y - 74 * s), c, 4 * s); line(im, (x, Y), (x, Y - 78 * s), c, 8 * s); rrect(im, x - d * 150 * s - 30 * s, Y, x - d * 150 * s + 30 * s, Y + 44 * s, 4, CONC); rrect(im, x - 24 * s, Y + 4 * s, x + 24 * s, Y + 52 * s, 5, SILVER)
    px = x + d * (250 + 130 * math.sin(t * .5)) * s; py = Y + (190 + 110 * math.sin(t * .8 + 1)) * s; line(im, (px, Y), (px, py), SILVER, 4 * s); rrect(im, px - 46 * s, py, px + 46 * s, py + 26 * s, 3, (186, 96, 66))
def poeira(im, x, y, t, s=1.0, c=(222, 160, 120)): [layer(im, .30 * (1 - q), lambda v, q=q, k=k: circ(v, (x + (k * 37 % 90 - 45) * s, y - 60 * q * s), (14 + 34 * q) * s, c)) for k in range(4) for q in [(t * .7 + k / 4) % 1]]
def candango(im, x, y, s=1.0, t=0.0, act='martelo', c=ORANGE, skin=SKINS[1], hat='palha', i=0, d=1, hit=None):
    """operário de corpo inteiro (pés em y): act = martelo, pa, carrega, mala, parado; hit 0..1 força a posição do braço"""
    f = lambda a, b: (x + d * a * s, y + b * s); z = hit if hit is not None else abs(math.sin(t * 4.2 + i)); pn = (62, 70, 104)
    [(pline(im, [f(a, -86), f(a * 1.35, -44), f(a * 1.5, -6)], pn, 24 * s), rrect(im, min(f(a * 1.5 - 14, 0)[0], f(a * 1.5 + 22, 0)[0]), y - 14 * s, max(f(a * 1.5 - 14, 0)[0], f(a * 1.5 + 22, 0)[0]), y + 2 * s, 6 * s, (52, 34, 30))) for a in (-15, 15)]
    sh = f(18, -164)
    if act == 'martelo': e = f(62, -150 - 60 * (1 - z)); h_ = f(92 - 20 * (1 - z), -128 - 128 * (1 - z)); a_ = 78 * z - 22; pline(im, [sh, e, h_], mix(skin, INK, .12), 19 * s); tip = (h_[0] + d * 84 * s * math.sin(math.radians(a_)), h_[1] - 84 * s * math.cos(math.radians(a_))); line(im, h_, tip, BROWN, 9 * s); ux, uy = d * math.cos(math.radians(a_)), math.sin(math.radians(a_)); line(im, (tip[0] - ux * 26 * s, tip[1] - uy * 26 * s), (tip[0] + ux * 26 * s, tip[1] + uy * 26 * s), SILVER, 27 * s)
    rrect(im, x - 38 * s, y - 192 * s, x + 38 * s, y - 78 * s, 24 * s, c); rrect(im, x - 10 * s, y - 206 * s, x + 10 * s, y - 180 * s, 5, mix(skin, INK, .2))
    hy = y - 230 * s; circ(im, (x, hy), 32 * s, skin); poly(im, [(x + 33 * s * math.cos(a), hy - 4 * s + 32 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 14)], (34, 26, 28)); [circ(im, (x + (d * 7 + e * 10) * s, hy + 3 * s), 3.6 * s, INK) for e in (-1, 1)]; arc(im, (x + d * 7 * s, hy + 11 * s), 9 * s, 6 * s, 20, 160, INK, 3 * s)
    if hat == 'palha': ell(im, (x, hy - 14 * s), 60 * s, 10 * s, (226, 190, 110)); poly(im, [(x - 31 * s, hy - 15 * s), (x - 24 * s, hy - 46 * s), (x + 24 * s, hy - 46 * s), (x + 31 * s, hy - 15 * s)], (240, 208, 130)); rrect(im, x - 30 * s, hy - 24 * s, x + 30 * s, hy - 15 * s, 0, (150, 96, 50))
    elif hat: capacete(im, x, hy - 12 * s, .42 * s, YELLOW if hat == 'capacete' else hat)
    if act == 'martelo': pline(im, [f(-26, -164), f(-50, -128), f(-30, -96)], mix(skin, INK, .12), 19 * s)
    elif act == 'pa': b = 34 * z; pline(im, [f(-24, -164), f(10, -126), f(46, -118 - b)], mix(skin, INK, .12), 19 * s); pline(im, [sh, f(58, -140), f(70, -96 - b)], mix(skin, INK, .12), 19 * s); line(im, f(26, -142 - b), f(112, -30 - b), BROWN, 9 * s); poly(im, [f(104, -46 - b), f(126, -34 - b), f(134, 2 - b), f(100, 2 - b), f(90, -26 - b)], SILVER)
    elif act == 'carrega': [pline(im, [f(e * 26, -164), f(e * 60, -196), f(e * 50, -262)], mix(skin, INK, .12), 19 * s) for e in (-1, 1)]; rrect(im, x - 86 * s, y - 304 * s, x + 86 * s, y - 266 * s, 6 * s, (206, 190, 164))
    elif act == 'mala': [pline(im, [f(e * 30, -164), f(e * 46, -124), f(e * 48, -88)], mix(skin, INK, .12), 19 * s) for e in (-1, 1)]; rrect(im, f(50, 0)[0] - 36 * s, y - 84 * s, f(50, 0)[0] + 36 * s, y - 30 * s, 6 * s, (136, 84, 52)); rrect(im, f(50, 0)[0] - 14 * s, y - 94 * s, f(50, 0)[0] + 14 * s, y - 84 * s, 3, (90, 54, 34))
    elif act == 'parado': [pline(im, [f(e * 30, -164), f(e * 48, -126), f(e * 42, -88)], mix(skin, INK, .12), 19 * s) for e in (-1, 1)]
def betoneira(im, x, y, s=1.0, t=0.0):
    [line(im, (x + a * s, y), (x + a * .4 * s, y - 90 * s), INK, 10 * s) for a in (-60, 60)]; a0 = t * 160 % 60; q = [(-60, -40), (20, -58), (86, -34), (86, 34), (20, 58), (-60, 40)]; poly(im, xf(q, x, y - 120 * s, s, -28), ORANGE); [line(im, *xf([(-60 + b, -42 - b * .16), (-60 + b, 42 + b * .16)], x, y - 120 * s, s, -28), mix(ORANGE, INK, .25), 7 * s) for b in ((a0) % 80, (a0 + 40) % 80)]; ell(im, xf([(88, 0)], x, y - 120 * s, s, -28)[0], 12 * s, 34 * s, (70, 50, 46), -28)
def obra(im, t=0.0, k=0, vida=1.0, q=1.0, gente_=True, guin=True):
    """canteiro completo: k 0 dia, 1 noite, 2 amanhecer; vida = máquinas ligadas; q = altura dos prédios"""
    im[:] = _obra(k)
    if k == 0: sun(im, 1640, 150, 58, t)
    if k == 2: sun(im, 1500, 610, 80, t, (255, 196, 110)); bgfill_(im, (140, 68, 48), 716, 740)
    def f(v):
        esqueleto(v, 520, 780, 1.0, 7, q); esqueleto(v, 720, 780, 1.0, 5, q * 1.1); esqueleto(v, 1330, 790, 1.15, 6, q); grua(v, 1000, 800, 1.0, t) if guin else None; poeira(v, 760, 850, t, 1.6)
        if gente_: candango(v, 300, 850, .8, t, 'martelo', CYAN, SKINS[1], 'palha', 0); candango(v, 620, 850, .8, t, 'pa', WHITE, SKINS[0], 'capacete', 1); candango(v, 1180, 850, .8, t, 'carrega', GREEN, SKINS[4], 'palha', 2); betoneira(v, 1560, 850, .9, t)
        if k == 1: [layer(v, .16, lambda z, x=x: poly(z, [(x, 250), (x - 230, 860), (x + 230, 860)], (255, 236, 170))) for x in (420, 1420)]; [circ(v, (x, 250), 20, (255, 244, 200)) for x in (420, 1420)]
    layer(im, vida, f)
def capital_(im, x, y, s=1.0, q=1.0, c=WHITE):
    """cidade moderna estilizada: duas torres gêmeas, duas conchas e colunas em curva"""
    h = 330 * clamp(q); sm = mix(c, INK, .16); [rrect(im, x + a * s - 26 * s, y - h * s, x + a * s + 26 * s, y, 0, cc) for a, cc in ((-34, c), (34, sm))]; rrect(im, x - 10 * s, y - h * .56 * s, x + 10 * s, y - h * .46 * s, 0, sm) if q > .5 else None
    p = clamp(q * 1.6 - .6)
    if p > .03: rrect(im, x - 330 * s, y - 34 * s * p, x + 330 * s, y, 0, sm); poly(im, [(x - 210 * s + 78 * s * math.cos(a), y - 34 * s - 58 * s * p * math.sin(a)) for a in np.linspace(0, math.pi, 22)], c); poly(im, [(x + 210 * s - 92 * s, y - (34 + 58 * p) * s), (x + 210 * s + 92 * s, y - (34 + 58 * p) * s)] + [(x + 210 * s + 92 * s * math.cos(a), y - (34 + 58 * p) * s + 58 * p * s * math.sin(a)) for a in np.linspace(0, math.pi, 22)], c)
def bumbo(im, x, y, s=1.0, hit=0.0, c=RED): circ(im, (x, y), 130 * s, c); circ(im, (x, y), 112 * s, mix((246, 238, 220), YELLOW, hit)); circ(im, (x, y), 121 * s, SILVER, 7 * s); [rrect(im, x + 124 * s * math.cos(a) - 8 * s, y + 124 * s * math.sin(a) - 8 * s, x + 124 * s * math.cos(a) + 8 * s, y + 124 * s * math.sin(a) + 8 * s, 2, GOLD) for a in np.linspace(0, 5.5, 8)]; q = (x + (150 - 90 * hit) * s, y - (60 - 40 * hit) * s); line(im, (q[0] + 120 * s, q[1] - 90 * s), q, BROWN, 11 * s); circ(im, q, 27 * s, (236, 226, 204))
def caixa_clara(im, x, y, s=1.0, hit=0.0): rrect(im, x - 100 * s, y - 30 * s, x + 100 * s, y + 56 * s, 8 * s, (150, 160, 180)); [rrect(im, x - 104 * s, y + d * s, x + 104 * s, y + (d + 14) * s, 3, GOLD) for d in (-32, 46)]; ell(im, (x, y - 32 * s), 102 * s, 28 * s, mix((246, 238, 220), YELLOW, hit)); [line(im, (x + d * 130 * s, y - (130 - 50 * hit) * s), (x + d * 24 * s, y - (48 - 12 * hit) * s), BROWN, 9 * s) for d in (-1, 1)]
def pratos_(im, x, y, s=1.0, hit=0.0): g = (50 - 34 * hit) * s; [(ell(im, (x + d * g, y), 34 * s, 118 * s, mix(GOLD, WHITE, .25 * (d > 0)), d * 8), ell(im, (x + d * g, y), 12 * s, 36 * s, mix(GOLD, INK, .2), d * 8), rrect(im, x + d * (g + 40 * s) - 12 * s, y - 14 * s, x + d * (g + 40 * s) + 12 * s, y + 14 * s, 5, BROWN)) for d in (-1, 1)]
def xilofone(im, x, y, s=1.0, k=None, n=9, cs=((196, 96, 56), (214, 120, 66))):
    """xilofone visto de cima; k = barra que está tocando"""
    [line(im, (x - 200 * s, y + d * 46 * s), (x + 200 * s, y + d * 26 * s), INK, 12 * s) for d in (-1, 1)]
    for j in range(n): h = (108 - 6 * j) * s; bx = x + (j - (n - 1) / 2) * 44 * s; on = k == j; rrect(im, bx - 17 * s, y - h, bx + 17 * s, y + h, 6 * s, YELLOW if on else cs[j % 2]); [circ(im, (bx, y + d * h * .62), 4 * s, INK) for d in (-1, 1)]
    if k is not None: bx = x + (k - (n - 1) / 2) * 44 * s; line(im, (bx + 90 * s, y + 200 * s), (bx, y + 10 * s), (232, 214, 180), 7 * s); circ(im, (bx, y + 10 * s), 18 * s, RED)
def alfaia(im, x, y, s=1.0, hit=0.0, c=(206, 70, 50)):
    rrect(im, x - 92 * s, y - 80 * s, x + 92 * s, y + 90 * s, 6 * s, c); [line(im, (x + a * s, y - 76 * s), (x + (a + 23) * s, y + 86 * s), CREME, 4 * s) for a in range(-92, 80, 46)]; [line(im, (x + (a + 23) * s, y - 76 * s), (x + a * s, y + 86 * s), CREME, 4 * s) for a in range(-92, 80, 46)]; rrect(im, x - 100 * s, y - 90 * s, x + 100 * s, y - 66 * s, 5, (232, 186, 96)); rrect(im, x - 100 * s, y + 78 * s, x + 100 * s, y + 102 * s, 5, (232, 186, 96)); ell(im, (x, y - 90 * s), 100 * s, 28 * s, mix((246, 236, 214), YELLOW, hit)); [line(im, (x + d * 130 * s, y - (200 - 80 * (hit if d > 0 else 1 - hit)) * s), (x + d * 24 * s, y - (112 - 16 * (hit if d > 0 else 1 - hit)) * s), BROWN, 12 * s) for d in (-1, 1)]
def cortejo(im, x, y, s=1.0, t=0.0):
    """cortejo de maracatu original: rainha e rei sob o pálio, baianas e batuqueiros"""
    b = 8 * math.sin(t * 4); line(im, (x, y + 20 * s), (x, y - 330 * s + b), GOLD, 10 * s); poly(im, [(x + 210 * s * math.cos(a), y - 300 * s + b - 96 * s * math.sin(a)) for a in np.linspace(0, math.pi, 26)], RED); [circ(im, (x + (k * 52 - 208) * s, y - 296 * s + b), 13 * s, YELLOW) for k in range(9)]; circ(im, (x, y - 404 * s + b), 14 * s, GOLD)
    for d, c, sk, hc in ((-1, (190, 60, 140), SKINS[0], 'longo'), (1, (60, 90, 190), SKINS[2], 'curto')): z = 6 * math.sin(t * 4 + d); gente(im, x + d * 92 * s, y - 40 * s + z, 1.25 * s, c, sk, hc); coroa(im, x + d * 92 * s, y - 176 * s + z, .42 * s)
    for d in (-1, 1): gente(im, x + d * 320 * s, y - 30 * s + 6 * math.sin(t * 4 + 2 * d), 1.15 * s, WHITE, SKINS[(1, 4)[d > 0]], 'curto'); alfaia(im, x + d * 320 * s, y + 50 * s, .72 * s, max(0, math.sin(t * 8 + d)))
def planta(im, x, y, s=1.0, q=1.0, c=(190, 222, 255), th=7, cheio=False):
    """planta em forma de avião (traçado simplificado, original)"""
    R_ = 560 * s; A = math.radians(48); n = 40
    asa = lambda d, r: [(x + d * r * math.sin(A * j / n * q), y + r * (1 - math.cos(A * j / n * q)) - (r - R_)) for j in range(n + 1)]
    if cheio: [poly(im, asa(d, R_ + 46 * s) + asa(d, R_ - 46 * s)[::-1], mix(c, BG, .72)) for d in (-1, 1)]
    for d in (-1, 1):
        for r in (R_ + 46 * s, R_ - 46 * s): pline(im, asa(d, r), c, th)
        if q > .97: e = (asa(d, R_ + 46 * s)[-1], asa(d, R_ - 46 * s)[-1]); line(im, *e, c, th); [line(im, asa(d, R_ + 46 * s)[j], asa(d, R_ - 46 * s)[j], c, max(1, th * .5)) for j in range(6, n, 6)]
    z = clamp(q * 1.2); rrect(im, x - 34 * s, y - 300 * s * z, x + 34 * s, y + 300 * s * z, 14 * s, c, th); poly(im, [(x - 34 * s, y - 300 * s * z), (x + 34 * s, y - 300 * s * z), (x, y - 360 * s * z)], c, th); [line(im, (x - 34 * s, y + a * s * z), (x + 34 * s, y + a * s * z), c, max(1, th * .5)) for a in range(-240, 300, 60)]
def teclado_(im, x0, x1, y, h=300, n=8, on=(), cor=YELLOW):
    """piano: n teclas brancas a partir do dó; on = semitons acesos"""
    wd = (x1 - x0) / n; W_ = [0, 2, 4, 5, 7, 9, 11]; pos = {}
    for k in range(n): m = W_[k % 7] + 12 * (k // 7); rrect(im, x0 + k * wd + 2, y, x0 + (k + 1) * wd - 2, y + h, 10, cor if m in on else (246, 246, 250)); pos[m] = (x0 + (k + .5) * wd, y + h * .82)
    for k in range(n - 1):
        if k % 7 not in (2, 6): m = W_[k % 7] + 12 * (k // 7) + 1; xx = x0 + (k + 1) * wd; rrect(im, xx - wd * .3, y, xx + wd * .3, y + h * .6, 8, mix(cor, ORANGE, .5) if m in on else INK); pos[m] = (xx, y + h * .46)
    return pos
def sanduiche(im, x, y, s=1.0, a=1.0, b=1.0, c=1.0):
    p = (222, 158, 84)
    if c > .02: rrect(im, x - 300 * s, y + (90 + 200 * (1 - c)) * s, x + 300 * s, y + (180 + 200 * (1 - c)) * s, 34 * s, p)
    if b > .02: dx = -700 * (1 - b) * s; rrect(im, x - 290 * s + dx, y + 46 * s, x + 290 * s + dx, y + 88 * s, 12 * s, (196, 84, 72)); poly(im, [(x + dx - 310 * s, y + 20 * s)] + [(x + dx + (k * 31 - 310) * s, y + (48 if k % 2 else 26) * s) for k in range(21)] + [(x + dx + 310 * s, y + 10 * s)], GREEN); rrect(im, x - 280 * s + dx, y - 6 * s, x + 280 * s + dx, y + 20 * s, 6 * s, YELLOW)
    if a > .02: yy = y - 8 * s - 110 * (1 - a) * s; poly(im, [(x + 300 * s * math.cos(q), yy - 150 * s * math.sin(q)) for q in np.linspace(0, math.pi, 34)], p); [ell(im, (x + (k * 78 - 195) * s, yy - (70 + 34 * (k % 2)) * s), 12 * s, 6 * s, (250, 226, 170), 20 * k) for k in range(6)]
def podio(im, x, y, s=1.0): [(rrect(im, x + a * s - 150 * s, y - h * s, x + a * s + 150 * s, y, 6, c), T(im, n, x + a * s, y - h * s + 76 * s, int(110 * s), WHITE, 'anton')) for a, h, c, n in ((-310, 190, mix(SILVER, INK, .3), '2'), (0, 280, mix(GOLD, INK, .15), '1'), (310, 130, (168, 104, 62), '3'))]
def cadeira(im, x, y, s=1.0, c=(150, 96, 56)): rrect(im, x - 70 * s, y - 330 * s, x - 48 * s, y, 5, c); rrect(im, x + 48 * s, y - 330 * s, x + 70 * s, y, 5, c); [rrect(im, x - 60 * s, y - d * s, x + 60 * s, y - (d - 26) * s, 5, mix(c, WHITE, .12)) for d in (316, 262)]; poly(im, [(x - 84 * s, y - 150 * s), (x + 84 * s, y - 150 * s), (x + 104 * s, y - 116 * s), (x - 104 * s, y - 116 * s)], mix(c, WHITE, .2)); [rrect(im, x + d * 92 * s - 10 * s, y - 118 * s, x + d * 92 * s + 10 * s, y + 40 * s, 4, mix(c, INK, .15)) for d in (-1, 1)]
def chapeu(im, x, y, s=1.0): ell(im, (x, y), 120 * s, 22 * s, (226, 190, 110)); poly(im, [(x - 62 * s, y - 2 * s), (x - 48 * s, y - 70 * s), (x + 48 * s, y - 70 * s), (x + 62 * s, y - 2 * s)], (240, 208, 130)); rrect(im, x - 60 * s, y - 24 * s, x + 60 * s, y - 4 * s, 0, (150, 96, 50))
def pau_de_arara(im, x, y, s=1.0, t=0.0):
    """caminhão com migrantes na carroceria"""
    b = 3 * math.sin(t * 9); [gente(im, x + (-140 + 62 * k) * s, y - 150 * s + b + 3 * math.sin(t * 8 + k), .62 * s, (CYAN, WHITE, YELLOW, GREEN)[k % 4], SKINS[k % 5], 'longo' if k == 2 else 'curto') for k in range(4)]; caminhao(im, x, y + b, s); poly(im, [(x - 180 * s, y - 262 * s + b), (x + 50 * s, y - 262 * s + b), (x + 34 * s, y - 286 * s + b), (x - 164 * s, y - 286 * s + b)], (214, 190, 140)); [line(im, (x + d * s, y - 262 * s + b), (x + d * s, y - 128 * s + b), BROWN, 6 * s) for d in (-168, 44)]; poeira(im, x - 210 * s, y, t, s)
def nuvemf(im, x, y, w, h, c=WHITE): [ell(im, (x + a * w, y + b * h), w * r_, h * r_ * 1.1, c) for a, b, r_ in ((-.3, .06, .26), (0, -.12, .34), (.3, .06, .26), (0, .16, .36))]
def coral(im, y, n, s, x0, x1, t, on=1.0):
    """coro de concerto (vozes mistas, roupa preta e pasta); y = altura dos ombros"""
    CB = ('curto', 'longo', 'cacho', 'careca', 'coque', 'curto', 'longo')
    for k in range(n): x = lerp(x0, x1, (k + .5) / n); cara(im, x, y + (10 if k % 2 else 0) * s, s, ((78, 90, 160), (128, 70, 140))[k % 2], SKINS[(k * 3 + 1) % 5], CB[k % 7], 'canta' if on else 'neutro', t + k * .3, hc=((36, 26, 28), (96, 64, 42), (30, 24, 40), (120, 116, 116))[k % 4], gola=False); poly(im, [(x - 56 * s, y + 96 * s), (x, y + 112 * s), (x + 56 * s, y + 96 * s), (x + 56 * s, y + 160 * s), (x, y + 178 * s), (x - 56 * s, y + 160 * s)], (228, 70, 66) if k % 2 else (240, 224, 190))

# ---------------- objetos novos (Ondas do mar de Vigo: mar, cantiga e pergaminho) ----------------
AREIA = (226, 192, 138); PERG = (240, 222, 178)
CEU_M = (((60, 44, 116), (250, 166, 112), (24, 104, 138)), ((14, 18, 58), (60, 56, 122), (16, 58, 104)), ((70, 84, 108), (142, 156, 172), (36, 84, 104)), ((92, 176, 226), (226, 240, 236), (28, 128, 164)))
@lru_cache(8)
def _ceum(k): return grad_(CEU_M[k][0], CEU_M[k][1])
def mar_(im, t=0.0, k=0, y=560, amp=1.0, areia=True, astro=True):
    """praia: k 0 pôr do sol, 1 noite, 2 mar agitado, 3 dia"""
    im[:] = _ceum(k); c = CEU_M[k][2]
    if k == 1: estrelas_(im, t, 70, 460)
    if astro and k == 0: circ(im, (1380, y - 20), 120, (255, 214, 140)); layer(im, .25, lambda v: circ(v, (1380, y - 20), 170, (255, 214, 140)))
    if astro and k == 1: circ(im, (1520, 190), 62, (244, 238, 214)); circ(im, (1548, 172), 54, mix(CEU_M[1][0], CEU_M[1][1], .15))
    if astro and k == 3: sun(im, 1620, 170, 60, t)
    if k == 2: [cloud(im, 260 + 460 * j + 20 * math.sin(t * .5 + j), 150 + 40 * (j % 2), 2.0, (96, 108, 128)) for j in range(4)]
    n = 6
    for j in range(n): y0 = y + j * (H - y) / n * .78; A = (6 + 7 * j) * amp; cc = mix(c, (190, 232, 240), .07 * j); pts = [(x, y0 + A * math.sin(x * (.012 - .0011 * j) + t * (1.2 + .16 * j) * (1.6 if amp > 1.4 else 1) + j * 1.7) + A * .4 * math.sin(x * .031 + t * 1.9 + j)) for x in range(-20, W + 40, 20)]; poly(im, [(-20, H + 10)] + pts + [(W + 40, H + 10)], cc); pline(im, pts, mix(cc, WHITE, .5), 3 + j * .8)
    if areia: poly(im, [(-10, H + 10)] + [(x, 850 + 70 * max(0, x / W) ** 1.6 + 8 * math.sin(x * .008 + t * .9)) for x in range(-10, W + 40, 30)] + [(W + 40, H + 10)], mix(AREIA, CEU_M[k][0], .22 if k != 1 else .5))
def moca(im, x, y, s=1.0, t=0.0, mood='triste', c=(176, 48, 76), d=1, skin=SKINS[3], chama=0.0, manto_=(236, 226, 206)):
    """moça medieval de corpo inteiro (pés em y), vestido longo e véu ao vento; chama = braço estendido para o mar"""
    f = lambda a, b: (x + d * a * s, y + b * s); v = 10 * math.sin(t * 2.2)
    poly(im, [f(-6, -262), f(-34, -236), f(-70 - v, -150), f(-96 - v * 1.6, -96), f(-52, -110), f(-22, -190)], manto_)
    poly(im, [f(-26, -196), f(26, -196), f(34, -120), f(74 + v * .3, -4), f(-78 + v * .5, -4), f(-36, -120)], c); poly(im, [f(-9, -190), f(9, -190), f(20, -4), f(-20, -4)], mix(c, WHITE, .18)); line(im, f(-33, -122), f(33, -122), GOLD, 9 * s); rrect(im, x - 9 * s, y - 214 * s, x + 9 * s, y - 188 * s, 4, mix(skin, INK, .15))
    e = (lerp(40, 78, chama), lerp(-150, -196, chama)); h_ = (lerp(14, 134, chama), lerp(-128, -226 + v * .4, chama)); pline(im, [f(22, -184), f(*e), f(*h_)], mix(c, INK, .12), 20 * s); circ(im, f(*h_), 10 * s, skin); pline(im, [f(-22, -184), f(-40, -148), f(-8, -128)], mix(c, INK, .12), 20 * s) if chama < .5 else pline(im, [f(-22, -184), f(-36, -150), f(2, -166)], mix(c, INK, .12), 20 * s)
    hy = y - 240 * s; circ(im, (x - d * 5 * s, hy - 4 * s), 38 * s, manto_); circ(im, (x + d * 5 * s, hy), 29 * s, skin); poly(im, [(x + d * 5 * s + 29 * s * math.cos(a), hy + 29 * s * math.sin(a)) for a in np.linspace(math.pi * 1.08, math.pi * 1.92, 14)] + [f(20, -254), f(-8, -260)], (92, 56, 36)); line(im, (x - 26 * s, hy - 24 * s), (x + 32 * s, hy - 24 * s), GOLD, 6 * s)
    [circ(im, f(5 + d_ * 11 + 5, -240), 3.6 * s, INK) for d_ in (-1, 1)]; m = f(10, -224); arc(im, (m[0], m[1] + (8 if mood == 'triste' else -4) * s), 9 * s, 6 * s, 200 if mood == 'triste' else 20, 340 if mood == 'triste' else 160, (150, 50, 50), 3.5 * s) if mood != 'canta' else ell(im, m, 6 * s, 8 * s, (120, 40, 46))
def jogral(im, x, y, s=1.0, t=0.0, d=1, nobre=False):
    """jogral com alaúde (ou trovador nobre com capa e carta)"""
    f = lambda a, b: (x + d * a * s, y + b * s); c1, c2 = ((60, 84, 170), (232, 178, 62)) if nobre else ((84, 160, 96), (226, 98, 60)); [line(im, f(a, -92), f(a * 1.4, -8), (c1, c2)[j], 26 * s) for j, a in enumerate((-16, 16))]; [ell(im, f(a * 1.4 + 8, -6), 24 * s, 9 * s, (70, 44, 34)) for a in (-16, 16)]
    if nobre: poly(im, [f(-30, -190), f(30, -190), f(70, -30), f(-74, -30)], (140, 36, 56))
    rrect(im, x - 38 * s, y - 194 * s, x + 38 * s, y - 80 * s, 20 * s, c1); poly(im, [f(0, -194), f(38, -194), f(38, -80), f(0, -80)], c2) if not nobre else None; rrect(im, x - 10 * s, y - 210 * s, x + 10 * s, y - 186 * s, 5, mix(SKINS[3], INK, .15)); hy = y - 236 * s; circ(im, (x, hy), 32 * s, SKINS[3]); poly(im, [(x + 34 * s * math.cos(a), hy + 2 * s + 34 * s * math.sin(a)) for a in np.linspace(math.pi * .95, math.pi * 2.05, 16)] + [f(24, -246), f(-24, -246)], (96, 60, 36)); [circ(im, f(e * 11 + 5, -234), 3.6 * s, INK) for e in (-1, 1)]; ell(im, f(6, -217), 7 * s, (5 + 3 * math.sin(t * 6)) * s, (120, 40, 46))
    if nobre: coroa(im, x, y - 268 * s, .34 * s); pline(im, [f(28, -170), f(62, -140), f(80, -170)], c1, 20 * s); pergaminho(im, f(92, -190)[0], f(0, -190)[1], .40 * s)
    else: poly(im, [f(-36, -258), f(36, -258), f(20, -292), f(-52, -288)], c2); line(im, f(-40, -286), f(-84, -316), RED, 8 * s); alaude(im, x + 6 * s, y - 132 * s, .62 * s, 66 * d); z = 9 * math.sin(t * 9); pline(im, [f(-28, -170), f(-46, -128), f(4, -112 + z)], c1, 18 * s); pline(im, [f(28, -170), f(62, -150), f(74, -168)], c2, 18 * s)
def ondinha(im, x, y, s=1.0, c=CYAN, t=0.0):
    """ícone de onda com crista"""
    P0 = [(-120, 60), (-96, 20), (-60, -30), (-10, -64), (44, -66), (86, -36), (92, 4), (66, 26), (40, 14), (44, -8), (60, -10), (48, -28), (18, -26), (-4, 4), (6, 38), (44, 60), (120, 60)]; 
    for _ in range(3): P0 = [q for p, r in zip(P0, P0[1:]) for q in ((p[0] * .75 + r[0] * .25, p[1] * .75 + r[1] * .25), (p[0] * .25 + r[0] * .75, p[1] * .25 + r[1] * .75))]
    poly(im, [(x + a * s, y + (b + 3 * math.sin(t * 3 + a * .02)) * s) for a, b in [(-124, 62)] + P0 + [(124, 62), (124, 76), (-124, 76)]], c); arc(im, (x + 22 * s, y + 14 * s), 66 * s, 62 * s, 185, 255, mix(c, WHITE, .6), 7 * s)
def vila(im, x, y, s=1.0, luz=True):
    """vila medieval à beira-mar"""
    for a, h, c in ((-250, 70, (206, 190, 160)), (-160, 96, (190, 172, 146)), (-66, 74, (214, 198, 168)), (150, 84, (198, 180, 152)), (238, 66, (210, 194, 164))): rrect(im, x + a * s, y - h * s, x + (a + 78) * s, y, 0, c); poly(im, [(x + (a - 10) * s, y - h * s), (x + (a + 88) * s, y - h * s), (x + (a + 39) * s, y - (h + 44) * s)], (150, 70, 52)); rrect(im, x + (a + 28) * s, y - (h - 24) * s, x + (a + 48) * s, y - (h - 50) * s, 0, (255, 222, 130) if luz else (70, 60, 70))
    rrect(im, x + 24 * s, y - 120 * s, x + 136 * s, y, 0, (176, 160, 142)); rrect(im, x + 52 * s, y - 210 * s, x + 108 * s, y, 0, (190, 174, 154)); poly(im, [(x + 44 * s, y - 210 * s), (x + 116 * s, y - 210 * s), (x + 80 * s, y - 268 * s)], (120, 60, 50)); line(im, (x + 80 * s, y - 268 * s), (x + 80 * s, y - 304 * s), GOLD, 5 * s); line(im, (x + 68 * s, y - 290 * s), (x + 92 * s, y - 290 * s), GOLD, 5 * s); poly(im, [(x + 66 * s, y)] + [(x + 80 * s + 14 * s * math.cos(a), y - 36 * s - 14 * s * math.sin(a)) for a in np.linspace(math.pi, 0, 10)] + [(x + 94 * s, y)], (80, 52, 40))
def folio(im, x, y, s=1.0, a=1.0, vazia=5, brilho=None):
    """folha medieval original: quatro colunas, pautas vermelhas e sete cantigas (a sexta com pauta sem notas)"""
    w, h = 460, 330; r = np.random.RandomState(9); poly(im, [(x + p * s, y + q * s) for p, q in ((-w, -h), (-w * .3, -h + 7), (w * .4, -h - 5), (w, -h + 4), (w - 6, h * .2), (w, h), (w * .1, h - 8), (-w + 5, h))], PERG); n = 0
    for col in range(4):
        x0 = x + (-w + 34 + col * 222) * s; x1 = x0 + 192 * s
        for b in range(2):
            if n > 6: break
            y0 = y + (-h + 34 + b * 318) * s; on = brilho == n; rrect(im, x0 - 10 * s, y0 - 12 * s, x1 + 10 * s, y0 + 284 * s, 6, mix(PERG, YELLOW, .55)) if on else None
            for g in range(2):
                yy = y0 + (30 + g * 74) * s; [line(im, (x0, yy + k * 9 * s), (x1, yy + k * 9 * s), (196, 60, 50), max(1, 2 * s)) for k in range(5)]
                if n != vazia: [rrect(im, x0 + (16 + 21 * k) * s, yy + (r.randint(0, 5) * 9 - 4) * s, x0 + (25 + 21 * k) * s, yy + (r.randint(0, 5) * 0 + 5 + r.randint(0, 4) * 8) * s, 1, INK) for k in range(8)]
                line(im, (x0, yy + 52 * s), (x1 - r.randint(0, 40) * s, yy + 52 * s), (80, 60, 52), max(1, 5 * s))
            [line(im, (x0, y0 + (176 + 19 * k) * s), (x1 - r.randint(0, 60) * s, y0 + (176 + 19 * k) * s), (80, 60, 52), max(1, 5 * s)) for k in range(5)]; rrect(im, x0, y0 + 2 * s, x0 + 30 * s, y0 + 30 * s, 2, ((60, 90, 180), (196, 60, 50))[n % 2]); n += 1
def livrao(im, x, y, s=1.0, q=0.0, c=(120, 66, 44)):
    """livro antigo; q = capa abrindo e mostrando a folha escondida"""
    rrect(im, x - 190 * s, y - 250 * s, x + 200 * s, y + 250 * s, 8 * s, (228, 214, 180)); [line(im, (x + 192 * s, y + a * s), (x + 192 * s, y + (a + 14) * s), (190, 170, 130), 3) for a in range(-240, 236, 22)]
    if q > .03: z = y; w = 380 * abs(math.cos(math.pi * q * .5 + .02)); L_ = x - 190 * s; k = 1 - q * 1.7; X = L_ + 390 * s * k; poly(im, [(L_, y - 250 * s), (X, y - (250 + 40 * math.sin(math.pi * q)) * s), (X, y + (250 + 40 * math.sin(math.pi * q)) * s), (L_, y + 250 * s)], c)
    else: rrect(im, x - 200 * s, y - 258 * s, x + 200 * s, y + 258 * s, 10 * s, c); rrect(im, x - 160 * s, y - 216 * s, x + 168 * s, y + 216 * s, 6 * s, mix(c, GOLD, .5), 7 * s); [circ(im, (x + a * 130 * s, y + b * 180 * s), 14 * s, GOLD) for a in (-1, 1) for b in (-1, 1)]
    rrect(im, x - 212 * s, y - 258 * s, x - 176 * s, y + 258 * s, 10 * s, mix(c, INK, .35)); [rrect(im, x - 216 * s, y + b * s - 9 * s, x - 172 * s, y + b * s + 9 * s, 4, mix(c, GOLD, .3)) for b in (-170, -60, 60, 170)]
def corredor(im, x, y, s=1.0, t=0.0, c=ORANGE, bastao=True, d=1, i=0):
    f = lambda a, b: (x + d * a * s, y + b * s); z = math.sin(t * 9 + i); k = SKINS[i % 5]; [pline(im, [f(0, -90), f(34 * e * z + 8, -52), f(52 * e * z - 14 * (e * z < 0), -8 - 22 * max(0, -e * z))], (40, 50, 90), 22 * s) for e in (-1, 1)]; line(im, f(0, -92), f(14, -168), c, 52 * s); circ(im, f(24, -216), 29 * s, k); arc(im, f(22, -222), 26 * s, 24 * s, 180, 360, INK, 14 * s); pline(im, [f(12, -164), f(-26 * z - 10, -132), f(-44 * z + 6, -118)], mix(k, INK, .1), 17 * s); h_ = f(72, -160); pline(im, [f(16, -164), f(44, -140), h_], mix(k, INK, .1), 17 * s); line(im, f(64, -148), f(94, -190), YELLOW, 14 * s) if bastao else None
def dama(im, x, y, s=1.0, t=0.0): rrect(im, x - 90 * s, y - 330 * s, x + 90 * s, y, 4, (150, 140, 156)); [rrect(im, x + a * s, y - 366 * s, x + (a + 34) * s, y - 326 * s, 2, (150, 140, 156)) for a in (-90, -34, 22, 56)]; poly(im, [(x - 40 * s, y - 130 * s)] + [(x + 40 * s * math.cos(a), y - 240 * s - 40 * s * math.sin(a)) for a in np.linspace(math.pi, 0, 16)] + [(x + 40 * s, y - 130 * s)], (44, 36, 62)); circ(im, (x, y - 206 * s), 24 * s, SKINS[3]); poly(im, [(x - 30 * s, y - 130 * s), (x + 30 * s, y - 130 * s), (x + 16 * s, y - 184 * s), (x - 16 * s, y - 184 * s)], (90, 110, 200)); arc(im, (x, y - 212 * s), 24 * s, 24 * s, 170, 370, (232, 200, 110), 13 * s)
def conversa(im, x, y, w, tx, c=GREEN, a=1.0, d=1, z=36): layer(im, a, lambda v: (rrect(v, x - w / 2, y - 44, x + w / 2, y + 44, 26, c), T(v, tx, x, y, z, INK, 'bold')))

# ---------------- objetos novos (Palmares 1999: livro, quilombo e reggae) ----------------
PAG = (246, 236, 212)
def livroab(im, x, y, s=1.0, esq=None, dir_=None, linhas=1.0, vazio=False):
    """livro aberto grande; esq e dir_ desenham em cada página"""
    poly(im, [(x - 620 * s, y - 280 * s), (x + 620 * s, y - 280 * s), (x + 640 * s, y + 310 * s), (x - 640 * s, y + 310 * s)], (124, 44, 40)); [poly(im, [(x, y - 280 * s), (x + d * 600 * s, y - 310 * s), (x + d * 612 * s, y + 280 * s), (x, y + 300 * s)], mix(PAG, INK, .04 * (d < 0))) for d in (-1, 1)]; line(im, (x, y - 280 * s), (x, y + 300 * s), (190, 172, 140), 7 * s)
    for d in (-1, 1):
        if (esq if d < 0 else dir_) is None and not (vazio and d > 0): [line(im, (x + (d * 310 - 220) * s, y + (-200 + 58 * k) * s), (x + (d * 310 - 220 + 440 * min(1, max(0, linhas * 8 - k)) * (1 - .3 * (k % 4 == 3))) * s, y + (-200 + 58 * k) * s), (120, 108, 96), 9 * s) for k in range(8) if linhas * 8 > k]
    if esq: esq(im, x - 310 * s, y)
    if dir_: dir_(im, x + 310 * s, y)
def pena(im, x, y, s=1.0, a=28, c=(240, 244, 248)): f = lambda p: xf(p, x, y, s, a); poly(im, f([(0, 0), (-7, -40), (-44, -120), (-46, -210), (-8, -300), (30, -214), (32, -124), (7, -40)]), c); line(im, *f([(0, 0), (-8, -290)]), (150, 160, 176), 5 * s); [line(im, *f([(-4, -80 - 40 * k), (-36, -110 - 40 * k)]), (190, 200, 212), 4 * s) for k in range(4)]; poly(im, f([(-5, -14), (5, -14), (0, 14)]), INK)
def caneta(im, x, y, s=1.0, a=28, c=RED): f = lambda p: xf(p, x, y, s, a); poly(im, f([(-17, -60), (17, -60), (17, -290), (-17, -290)]), c); poly(im, f([(-17, -60), (17, -60), (0, 0)]), PAG); poly(im, f([(-6, -20), (6, -20), (0, 2)]), INK); poly(im, f([(-17, -300), (17, -300), (17, -250), (-17, -250)]), mix(c, INK, .3))
def palmeira_(im, x, y, s=1.0, t=0.0, c=(40, 130, 78)): w = 8 * math.sin(t * 1.3 + x); pline(im, [(x, y), (x + 8 * s, y - 100 * s), (x + (4 + w) * s, y - 200 * s)], (112, 78, 52), 17 * s); [pline(im, [(x + (4 + w) * s, y - 200 * s), (x + (4 + w + a * .55) * s, y - (212 + b) * s), (x + (4 + w + a) * s, y - (200 + b - 60) * s)], mix(c, WHITE, .08 * (k % 3)), 17 * s) for k, (a, b) in enumerate(((-110, 26), (-84, 60), (-34, 84), (40, 84), (92, 58), (114, 22)))]
def palhoca(im, x, y, s=1.0): rrect(im, x - 62 * s, y - 74 * s, x + 62 * s, y, 0, (170, 112, 66)); [line(im, (x + a * s, y - 74 * s), (x + a * s, y), (132, 84, 50), 4 * s) for a in range(-50, 60, 20)]; poly(im, [(x - 92 * s, y - 66 * s), (x + 92 * s, y - 66 * s), (x + 24 * s, y - 158 * s), (x - 24 * s, y - 158 * s)], (214, 176, 98)); [line(im, (x + a * .3 * s, y - 154 * s), (x + a * s, y - 68 * s), (176, 138, 70), 4 * s) for a in (-70, -36, 0, 36, 70)]; rrect(im, x - 18 * s, y - 54 * s, x + 18 * s, y, 3, (70, 42, 30))
@lru_cache(None)
def _quil(k):
    c1, c2, m1, m2 = (((250, 176, 96), (252, 224, 170), (60, 118, 84), (40, 92, 66)), ((18, 24, 66), (92, 60, 110), (34, 60, 74), (22, 42, 56)))[k]; im = np.ascontiguousarray(grad_(c1, c2)); _morro(im, 620, 190, .0026, mix(m1, c2, .45), .6); _morro(im, 700, 150, .0034, m1, 2.1); poly(im, [(-10, H + 10)] + [(x, 780 - 90 * math.exp(-((x - 960) / 620) ** 2)) for x in range(-10, W + 40, 30)] + [(W + 40, H + 10)], m2); return im
def quilombo(im, t=0.0, k=0, cerca=True, gente_=True):
    """Serra da Barriga imaginada: morros, palhoças, palmeiras e paliçada; k 0 amanhecer, 1 noite"""
    im[:] = _quil(k)
    if k == 0: circ(im, (1500, 260), 80, (255, 236, 176))
    else: estrelas_(im, t, 60, 420)
    [palmeira_(im, x, y, s, t) for x, y, s in ((180, 800, 1.3), (1740, 800, 1.4), (420, 760, 1.0), (1480, 760, 1.05))]; [palhoca(im, x, y, s) for x, y, s in ((640, 760, 1.0), (860, 730, 1.15), (1090, 730, 1.1), (1310, 760, 1.0))]
    if k == 1: [(layer(im, .25, lambda v, x=x: circ(v, (x, 770), 90, (255, 190, 90))), fire(im, x, 800, .6, t + x)) for x in (740, 1210)]
    if gente_: [quilombola(im, x, 850, .85, t, a, c, SKINS[sk], i, d) for i, (x, a, c, sk, d) in enumerate(((560, 'enxada', (236, 226, 204), 0, 1), (780, 'cesto', (206, 90, 60), 2, 1), (1190, 'parado', (240, 200, 90), 4, -1), (1400, 'enxada', (120, 160, 110), 2, -1)))]
    if cerca: [poly(im, [(x, 960), (x, 862 - 8 * (j % 3)), (x + 15, 842 - 8 * (j % 3)), (x + 30, 862 - 8 * (j % 3)), (x + 30, 960)], mix((132, 86, 52), INK, .12 * (j % 2))) for j, x in enumerate(range(-10, W + 20, 34))]; rrect(im, -10, 890, W + 10, 904, 0, (96, 60, 38))
def quilombola(im, x, y, s=1.0, t=0.0, act='parado', c=(236, 226, 204), skin=SKINS[0], i=0, d=1, lider=False, saia=False):
    """pessoa de corpo inteiro (pés em y): parado, enxada, cesto, lanca, livro, punho; lider = manto e faixa"""
    f = lambda a, b: (x + d * a * s, y + b * s); dk = mix(skin, INK, .12); z = abs(math.sin(t * 2.6 + i))
    if lider: poly(im, [f(-34, -190), f(34, -190), f(70 + 5 * math.sin(t * 2), -26), f(-78 - 6 * math.sin(t * 2), -20)], (176, 40, 48))
    if saia: poly(im, [f(-34, -110), f(34, -110), f(58, -14), f(-58, -14)], mix(c, INK, .1))
    else: [pline(im, [f(a, -90), f(a * 1.3, -46), f(a * 1.4, -8)], (226, 214, 188), 25 * s) for a in (-15, 15)]
    [ell(im, f(a * 1.4 + 6, -4), 19 * s, 7 * s, dk) for a in (-15, 15)]
    if act == 'enxada': pline(im, [f(20, -164), f(56, -140 - 40 * z), f(84, -160 - 60 * z)], dk, 19 * s); line(im, f(52, -110 - 30 * z), f(118, -230 - 60 * z), BROWN, 9 * s); line(im, f(118, -230 - 60 * z), f(150, -206 - 60 * z), SILVER, 17 * s)
    if act == 'lanca': line(im, f(76, -4), f(76, -318), BROWN, 10 * s); poly(im, [f(76, -372), f(62, -312), f(90, -312)], SILVER)
    rrect(im, x - 37 * s, y - 192 * s, x + 37 * s, y - 80 * s, 22 * s, c); rrect(im, x - 10 * s, y - 208 * s, x + 10 * s, y - 182 * s, 5, dk)
    hy = y - 232 * s; [circ(im, (x + 27 * s * math.cos(a), hy - 9 * s + 27 * s * math.sin(a)), 14 * s, (30, 22, 24)) for a in np.linspace(math.pi * .98, math.pi * 2.02, 8)]; circ(im, (x, hy), 31 * s, skin); poly(im, [(x + 32 * s * math.cos(a), hy - 6 * s + 31 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 14)], (30, 22, 24)); [circ(im, f(7 + e * 11, -230), 3.6 * s, INK) for e in (-1, 1)]; arc(im, (f(7, 0)[0], hy + 12 * s), 9 * s, 5 * s, 20, 160, INK, 3 * s) if not lider else line(im, f(0, -218), f(15, -218), INK, 3 * s)
    if lider or act == 'cesto': line(im, (x - 32 * s, hy - 13 * s), (x + 32 * s, hy - 13 * s), GOLD if lider else RED, 10 * s)
    if lider: [circ(im, (x + 25 * s * math.cos(a), y - 186 * s + 30 * s * math.sin(a)), 5 * s, ((238, 66, 72), (255, 206, 64), (84, 200, 120))[j % 3]) for j, a in enumerate(np.linspace(0, math.pi, 9))]
    if act == 'enxada': pline(im, [f(-26, -164), f(8, -128), f(56, -118 - 30 * z)], dk, 19 * s)
    elif act == 'cesto': [pline(im, [f(e * 28, -166), f(e * 58, -206), f(e * 42, -262)], dk, 18 * s) for e in (-1, 1)]; poly(im, [f(-60, -304), f(60, -304), f(42, -256), f(-42, -256)], (196, 146, 82)); [circ(im, f(a, -310), 15 * s, cc) for a, cc in ((-34, ORANGE), (0, YELLOW), (34, GREEN))]
    elif act == 'lanca': pline(im, [f(28, -166), f(58, -140), f(76, -170)], dk, 19 * s); pline(im, [f(-30, -164), f(-52, -126), f(-34, -96)], dk, 19 * s)
    elif act == 'livro': [pline(im, [f(e * 28, -164), f(e * 46, -126), f(e * 20, -116)], dk, 18 * s) for e in (-1, 1)]; livro(im, x, y - 122 * s, .42 * s, RED)
    elif act == 'punho': pline(im, [f(28, -166), f(62, -190), f(58, -262)], dk, 19 * s); circ(im, f(58, -274), 17 * s, skin); pline(im, [f(-30, -164), f(-50, -126), f(-42, -88)], dk, 19 * s)
    else: [pline(im, [f(e * 30, -164), f(e * 48, -126), f(e * 42, -88)], dk, 18 * s) for e in (-1, 1)]
def guitarra(im, x, y, s=1.0, a=-24, c=RED, baixo=False): f = lambda p: xf(p, x, y, s, a); L_ = -250 if baixo else -205; poly(im, f([(-8, -30), (8, -30), (7, L_), (-7, L_)]), (70, 44, 34)); poly(im, f([(-12, L_ - 44), (12, L_ - 36), (9, L_), (-9, L_)]), INK); [circ(im, f([(d * 17, L_ - 10 - 12 * k)])[0], 4 * s, SILVER) for k in range(2) for d in (-1, 1)]; [circ(im, f([p])[0], r * s, c) for p, r in (((-20, -8), 34), ((20, -8), 32), ((0, 20), 34), ((0, 54), 52))]; poly(im, f([(-22, 0), (24, -8), (26, 58), (-14, 64)]), PAG); [line(im, *f([(-14, 14 + 26 * k), (16, 14 + 26 * k)]), INK, 7 * s) for k in range(2)]; [line(im, *f([(q, L_), (q * 1.8, 72)]), SILVER, 1.6 * s) for q in (-4, 0, 4)]
def bateria_(im, x, y, s=1.0, hit=0.0, c=GREEN):
    [line(im, (x + d * 130 * s, y), (x + d * 124 * s, y - 220 * s), SILVER, 6 * s) for d in (-1, 1)]; [ell(im, (x + d * 124 * s, y - (222 - 5 * hit) * s), 62 * s, 11 * s, GOLD, d * 8) for d in (-1, 1)]; [(rrect(im, x + a * s - 40 * s, y - 176 * s, x + a * s + 40 * s, y - 122 * s, 7, c), ell(im, (x + a * s, y - 176 * s), 41 * s, 11 * s, PAG)) for a in (-46, 46)]; circ(im, (x, y - 62 * s), 66 * s, c); circ(im, (x, y - 62 * s), 55 * s, mix(PAG, YELLOW, hit)); circ(im, (x, y - 62 * s), 60 * s, SILVER, 4 * s); [(rrect(im, x + d * 110 * s - 36 * s, y - 100 * s, x + d * 110 * s + 36 * s, y - 44 * s, 6, c), ell(im, (x + d * 110 * s, y - 100 * s), 37 * s, 10 * s, PAG)) for d in (-1, 1)]
def musicor(im, x, y, s=1.0, t=0.0, inst='voz', c=ORANGE, skin=SKINS[1], i=0, dread=False):
    """músico de banda (busto a partir da cintura em y)"""
    b = 5 * math.sin(t * 3.2 + i) * s; dk = mix(skin, INK, .12); hy = y - 222 * s + b; rrect(im, x - 62 * s, y - 170 * s + b, x + 62 * s, y, 34 * s, c); rrect(im, x - 14 * s, y - 192 * s + b, x + 14 * s, y - 160 * s + b, 6, dk)
    if dread: [pline(im, [(x + a * s, hy - 24 * s), (x + (a * 1.35 + 4 * math.sin(t * 3 + a)) * s, hy + 34 * s), (x + (a * 1.4 + 7 * math.sin(t * 3 + a)) * s, hy + 86 * s)], (44, 30, 28), 13 * s) for a in (-40, -28, 28, 40)]
    circ(im, (x, hy), 40 * s, skin); poly(im, [(x + 42 * s * math.cos(a), hy - 6 * s + 41 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)], (44, 30, 28)); [circ(im, (x + e * 14 * s, hy + 2 * s), 4.5 * s, INK) for e in (-1, 1)]
    if inst == 'voz': ell(im, (x, hy + 20 * s), 9 * s, (6 + 5 * abs(math.sin(t * 5))) * s, (110, 40, 44)); line(im, (x + 26 * s, y - 60 * s), (x + 16 * s, hy + 36 * s), INK, 10 * s); circ(im, (x + 14 * s, hy + 34 * s), 13 * s, SILVER); pline(im, [(x + 54 * s, y - 140 * s + b), (x + 74 * s, y - 80 * s), (x + 26 * s, y - 104 * s)], dk, 20 * s)
    else: arc(im, (x, hy + 14 * s), 12 * s, 7 * s, 20, 160, INK, 4 * s)
    if inst in ('guitarra', 'baixo'): guitarra(im, x - 8 * s, y - 80 * s, .72 * s, 62, RED if inst == 'guitarra' else BLUE, inst == 'baixo'); z = 9 * math.sin(t * 8 + i); pline(im, [(x - 54 * s, y - 140 * s + b), (x - 76 * s, y - 84 * s), (x - 24 * s, y - (72 + z) * s)], dk, 19 * s); pline(im, [(x + 54 * s, y - 140 * s + b), (x + 92 * s, y - 108 * s), (x + 104 * s, y - 140 * s)], dk, 19 * s)
def banda_(im, x, y, s=1.0, t=0.0): bateria_(im, x + 10 * s, y - 60 * s, 1.0 * s, max(0, math.sin(t * 6))); musicor(im, x - 330 * s, y, s, t, 'guitarra', (226, 170, 60), SKINS[4], 1); musicor(im, x + 330 * s, y, s, t, 'baixo', (80, 150, 110), SKINS[3], 2); musicor(im, x - 10 * s, y + 14 * s, 1.08 * s, t, 'voz', (190, 54, 54), SKINS[1], 0, True)
def florz(im, x, y, s=1.0, t=0.0, c=(226, 74, 92)):
    """flor africana imaginada: pétalas pontudas e miolo dourado"""
    line(im, (x, y + 40 * s), (x + 10 * s, y + 250 * s), (52, 130, 80), 15 * s); [ell(im, (x + d * 52 * s + 6 * s, y + (150 + 26 * d) * s), 54 * s, 19 * s, (60, 150, 92), -30 * d) for d in (-1, 1)]
    for r, n, k in ((120, 14, 0), (88, 11, .5)): [poly(im, [(x + 40 * s * math.cos(a - .34), y + 40 * s * math.sin(a - .34)), (x + r * .72 * s * math.cos(a - .15), y + r * .72 * s * math.sin(a - .15)), (x + r * s * math.cos(a), y + r * s * math.sin(a)), (x + r * .72 * s * math.cos(a + .15), y + r * .72 * s * math.sin(a + .15)), (x + 40 * s * math.cos(a + .34), y + 40 * s * math.sin(a + .34))], mix(c, WHITE, .28 * k * 2)) for j in range(n) for a in [2 * math.pi * (j + k) / n + .05 * math.sin(t)]]
    circ(im, (x, y), 40 * s, GOLD); [circ(im, (x + 24 * s * math.cos(a), y + 24 * s * math.sin(a)), 5 * s, (150, 90, 30)) for a in np.linspace(0, 5.6, 9)]
def espelho_(im, x, y, s=1.0, fn=None): line(im, (x, y + 200 * s), (x, y + 300 * s), GOLD, 26 * s); ell(im, (x, y + 306 * s), 110 * s, 20 * s, GOLD); ell(im, (x, y), 190 * s, 236 * s, GOLD); ell(im, (x, y), 164 * s, 210 * s, (150, 190, 204)); poly(im, [(x - 90 * s, y - 140 * s), (x - 60 * s, y - 160 * s), (x - 110 * s, y + 60 * s), (x - 130 * s, y + 40 * s)], (186, 216, 226)); fn(im, x, y) if fn else None
def trioeletrico(im, x, y, s=1.0, t=0.0): rrect(im, x - 260 * s, y - 210 * s, x + 200 * s, y - 40 * s, 8, (226, 70, 90)); [circ(im, (x + (-200 + 92 * k) * s, y - 126 * s), 38 * s, INK) for k in range(4)]; [circ(im, (x + (-200 + 92 * k) * s, y - 126 * s), (18 + 6 * abs(math.sin(t * 7 + k))) * s, SILVER) for k in range(4)]; rrect(im, x - 270 * s, y - 230 * s, x + 210 * s, y - 206 * s, 4, YELLOW); [musicor(im, x + (-160 + 130 * k) * s, y - 224 * s, .5 * s, t, ('guitarra', 'voz', 'baixo')[k], (WHITE, ORANGE, CYAN)[k], SKINS[(3, 1, 3)[k]], k) for k in range(3)]; poly(im, [(x + 210 * s, y - 40 * s), (x + 210 * s, y - 150 * s), (x + 280 * s, y - 140 * s), (x + 310 * s, y - 40 * s)], CYAN); [circ(im, (x + a * s, y - 30 * s), 34 * s, INK) for a in (-190, -100, 100, 250)]

# ---------------- objetos novos (Universidade de Sankoré: Tombuctu, terra crua e manuscritos) ----------------
TER1 = (214, 158, 102); TER2 = (184, 126, 78); TER3 = (146, 94, 60); PAU_ = (86, 56, 38); INDIGO = (44, 62, 140)
def tor(im, x, y, s=1.0, L=1.0): poly(im, [(x + 6 * s, y + 6 * s), (x + 34 * s, y + 44 * s), (x + 22 * s, y + 46 * s), (x - 6 * s, y + 8 * s)], TER3); rrect(im, x - 8 * s, y - 8 * s, x + 8 * s, y + 8 * s, 3 * s, PAU_); line(im, (x, y), (x + 9 * s * L, y - 5 * s * L), (124, 84, 56), 11 * s)
def cone_(im, x, y, w, h, c=TER1): poly(im, [(x - w, y), (x - w * .7, y - h * .55), (x, y - h), (x + w * .7, y - h * .55), (x + w, y)], c); poly(im, [(x, y), (x, y - h), (x + w * .7, y - h * .55), (x + w, y)], mix(c, TER3, .5))
def minarete(im, x, y, s=1.0, q=1.0, tors=1.0, c=TER1):
    """torre de terra em pirâmide alta, base em y; q = quanto já foi erguido; tors = quantos torons aparecem"""
    if q <= .02: return
    Ht = 560 * s; b, a = 150 * s, 74 * s; h = Ht * q; tw = lerp(b, a, q)
    poly(im, [(x - b, y), (x - tw, y - h), (x + tw, y - h), (x + b, y)], c); poly(im, [(x + b * .28, y), (x + tw * .28, y - h), (x + tw, y - h), (x + b, y)], mix(c, TER3, .55))
    r = np.random.RandomState(4)
    for _ in range(int(46 * q)):
        v = r.uniform(.02, .98); z = lerp(b, a, v); xx = x + r.uniform(-.85, .8) * z
        if v < q: arc(im, (xx, y - Ht * v), 17 * s, 8 * s, 200, 340, mix(c, TER3, .3 if xx < x + z * .28 else .8), 3 * s)
    for k in range(6):
        v = .16 + .145 * k
        if v > q - .04: break
        z = lerp(b, a, v)
        for j in range(4):
            if (k * 4 + j) / 24 < tors: tor(im, x + (-.72 + .46 * j) * z, y - Ht * v, .95 * s)
    if q > .97: cone_(im, x - a * .6, y - Ht + 4 * s, 26 * s, 60 * s, c); cone_(im, x + a * .6, y - Ht + 4 * s, 26 * s, 60 * s, c); cone_(im, x, y - Ht + 4 * s, 34 * s, 92 * s, c)
def muro_(im, x0, x1, y, h, c=TER1, dentes=True, s=1.0, tors=0):
    poly(im, [(x0 - 8 * s, y), (x0 + 4 * s, y - h), (x1 - 4 * s, y - h), (x1 + 8 * s, y)], c); poly(im, [(x0 - 8 * s, y), (x0 - 4 * s, y - 34 * s), (x1 + 4 * s, y - 34 * s), (x1 + 8 * s, y)], mix(c, TER3, .35))
    if dentes: n = max(2, int((x1 - x0) / (92 * s))); [cone_(im, lerp(x0 + 24 * s, x1 - 24 * s, k / (n - 1)), y - h + 3 * s, 20 * s, 50 * s, c) for k in range(n)]
    if tors: [tor(im, lerp(x0 + 50 * s, x1 - 70 * s, k / max(1, tors - 1)), y - h * .72, .8 * s) for k in range(tors)]
def porta_(im, x, y, w, h, c=(74, 44, 34)): poly(im, [(x - w / 2, y)] + [(x + w / 2 * math.cos(a), y - h + w / 2 - w / 2 * math.sin(a)) for a in np.linspace(math.pi, 0, 12)] + [(x + w / 2, y)], c)
def sankore(im, x, y, s=1.0, q=1.0, tors=1.0, luz=False):
    """mesquita de terra (desenho original e simplificado): muros, contrafortes, portas baixas e minarete em pirâmide"""
    e = clamp(q * 1.6); muro_(im, x - 640 * s, x + 640 * s, y, 170 * s * e, mix(TER1, TER2, .5), q > .55, s) if e > .03 else None
    minarete(im, x - 60 * s, y - 40 * s, s, clamp((q - .25) / .75), tors)
    if e > .03: muro_(im, x - 420 * s, x + 420 * s, y, 215 * s * e, TER1, q > .55, s, 8 if q > .8 else 0); [poly(im, [(x + d * s - 30 * s, y), (x + d * s - 18 * s, y - 250 * s * e), (x + d * s + 18 * s, y - 250 * s * e), (x + d * s + 30 * s, y)], mix(TER1, WHITE, .10)) for d in (-420, -250, 250, 420)]
    if q > .7: [porta_(im, x + d * s, y, 62 * s, 118 * s, (250, 190, 90) if luz else (74, 44, 34)) for d in (-150, 0, 150)]; [porta_(im, x + d * s, y, 50 * s, 90 * s, (250, 190, 90) if luz else (74, 44, 34)) for d in (-540, 540)]
def casinha(im, x, y, s=1.0, c=TER2, h=1.0, luz=False): rrect(im, x - 80 * s, y - 110 * s * h, x + 80 * s, y, 4 * s, c); rrect(im, x + 34 * s, y - 110 * s * h, x + 80 * s, y, 4 * s, mix(c, TER3, .5)); rrect(im, x - 86 * s, y - 118 * s * h, x + 86 * s, y - 104 * s * h, 3 * s, mix(c, WHITE, .12)); porta_(im, x - 30 * s, y, 34 * s, 62 * s, (250, 190, 90) if luz else (74, 44, 34)); rrect(im, x + 2 * s, y - 80 * s, x + 22 * s, y - 56 * s, 2, (250, 190, 90) if luz else (74, 44, 34))
SKK = [((96, 168, 220), (250, 214, 160)), ((70, 44, 110), (250, 150, 84)), ((12, 18, 60), (74, 60, 124)), ((216, 170, 110), (240, 206, 150))]
@lru_cache(8)
def _tomb(k, casas):
    im = grad_(*SKK[k]).copy(); sd = [(236, 192, 130), (206, 130, 86), (66, 58, 96), (222, 180, 120)][k]
    if k == 2: estrelas_(im, 1.0, 120, 560); circ(im, (1660, 170), 58, (244, 240, 214)); circ(im, (1636, 156), 50, grad_(*SKK[2])[156, 0].tolist())
    elif k < 2: circ(im, (1640, 220 if k == 0 else 470), 78, (255, 238, 190) if k == 0 else (255, 216, 130))
    for y, a, f, m in ((600, 60, .0032, .18), (650, 44, .0047, .06)): poly(im, [(0, H)] + [(x, y - a * math.sin(x * f + y)) for x in range(0, W + 40, 30)] + [(W, H)], mix(sd, INK, m))
    if casas:
        r = np.random.RandomState(7); c0 = [TER2, (170, 96, 66), (58, 48, 78), TER2][k]
        for j in range(17): casinha(im, 40 + 118 * j + r.uniform(-20, 20), 716 + r.uniform(-6, 6), r.uniform(.74, 1.0), mix(c0, WHITE, r.uniform(0, .14)), r.uniform(.8, 1.35), k == 2)
    cv2.rectangle(im, (0, 706), (W, H), sd, -1); r = np.random.RandomState(2); [arc(im, (r.uniform(0, W), r.uniform(730, 1060)), r.uniform(30, 90), 8, 200, 340, mix(sd, INK, .12), 3) for _ in range(60)]
    return im
def tombuctu(im, t=0.0, k=0, casas=True): im[:] = _tomb(k, casas); [ave(im, (300 + 460 * j + 34 * t) % (W + 200) - 100, 180 + 50 * j + 10 * math.sin(t + j), .6, t + j) for j in range(3)] if k < 2 else None
def camelo(im, x, y, s=1.0, t=0.0, d=1, carga=None, c=(206, 152, 96), anda=1.0):
    """camelo de perfil (pés em y); carga = 'sal' | 'ouro' | 'livro' | None"""
    f = lambda a, b: (x + d * a * s, y + b * s); dk = mix(c, INK, .28); bo = 4 * math.sin(t * 5) * anda
    for a, p, cc in ((-74, 0, dk), (66, 2.2, dk), (-96, 3.1, c), (88, 5.2, c)): z = 20 * math.sin(t * 5 + p) * anda; pline(im, [f(a, -150 + bo), f(a + z * .3, -78), f(a + z, -4)], cc, 19 * s); ell(im, f(a + z + 6, -4), 17 * s, 8 * s, dk)
    ell(im, f(0, -190 + bo), 132 * s, 58 * s, c); poly(im, [f(-66, -216 + bo), f(-26, -286 + bo), f(8, -296 + bo), f(44, -274 + bo), f(76, -214 + bo)], c)
    pline(im, [f(112, -196 + bo), f(160, -178 + bo), f(186, -236 + bo), f(184, -304 + bo)], c, 38 * s); ell(im, f(204, -322 + bo), 46 * s, 25 * s, c, 10 * d); ell(im, f(240, -312 + bo), 20 * s, 15 * s, mix(c, WHITE, .2)); circ(im, f(204, -330 + bo), 5 * s, INK); ell(im, f(172, -346 + bo), 8 * s, 15 * s, dk); pline(im, [f(-128, -200 + bo), f(-150, -160 + bo), f(-146, -120 + bo)], dk, 8 * s)
    if carga:
        rrect(im, *sorted((f(-60, 0)[0], f(74, 0)[0]))[:1], f(0, -262 + bo)[1], sorted((f(-60, 0)[0], f(74, 0)[0]))[1], f(0, -236 + bo)[1], 6, (190, 60, 60))
        if carga == 'sal': [rrect(im, f(q, 0)[0] - 34 * s, f(0, -240 + bo)[1], f(q, 0)[0] + 34 * s, f(0, -140 + bo)[1], 5 * s, (238, 242, 248) if q < 0 else (214, 222, 234)) for q in (-34, 44)]
        else: rrect(im, f(6, 0)[0] - 62 * s, f(0, -244 + bo)[1], f(6, 0)[0] + 62 * s, f(0, -150 + bo)[1], 20 * s, (150, 96, 52)); (manusc(im, f(6, 0)[0], f(0, -250 + bo)[1], .3 * s) if carga == 'livro' else moedas(im, f(6, 0)[0], f(0, -244 + bo)[1], .5 * s, 4))
def piroga(im, x, y, s=1.0, t=0.0, carga='ouro', c=(110, 62, 42)):
    y = y + 5 * s * math.sin(t * 2); poly(im, [(x - 230 * s, y - 56 * s), (x - 170 * s, y - 22 * s), (x + 170 * s, y - 22 * s), (x + 230 * s, y - 56 * s), (x + 150 * s, y + 26 * s), (x - 150 * s, y + 26 * s)], c); pline(im, [(x - 200 * s, y - 36 * s), (x - 160 * s, y - 8 * s), (x + 160 * s, y - 8 * s), (x + 200 * s, y - 36 * s)], YELLOW, 6 * s)
    andante(im, x - 110 * s, y - 8 * s, .74 * s, t, CYAN, 0, 'remo')
    if carga == 'ouro': rrect(im, x - 20 * s, y - 74 * s, x + 100 * s, y - 16 * s, 16 * s, (150, 96, 52)); moedas(im, x + 40 * s, y - 70 * s, .6 * s, 5)
    elif carga == 'saco': [saco(im, x + (0 + 78 * k) * s, y - 12 * s, .42 * s, k == 1) for k in range(2)]
def andante(im, x, y, s=1.0, t=0.0, c=CYAN, i=0, act='anda', d=1, skin=None, lenco=False):
    """figura de corpo inteiro com túnica (pés em y). act: anda | parado | remo | reboco | agua | reza | livro"""
    k = skin or SKINS[(0, 2, 4)[i % 3]]; f = lambda a, b: (x + d * a * s, y + b * s); z = math.sin(t * 6 + i) if act in ('anda', 'agua', 'livro') else 0
    [rrect(im, f(a + 10 * z * e, 0)[0] - 9 * s, y - 34 * s, f(a + 10 * z * e, 0)[0] + 9 * s, y, 5 * s, k) for a, e in ((-16, 1), (16, -1))]
    poly(im, [f(-26, -186), f(26, -186), f(52 + 5 * z, -20), f(-52 + 5 * z, -20)], c); poly(im, [f(2, -186), f(26, -186), f(52 + 5 * z, -20), f(14, -20)], mix(c, INK, .18)); line(im, f(0, -180), f(0, -120), mix(c, WHITE, .6), 6 * s)
    circ(im, f(0, -222), 30 * s, k); hz = mix(c, WHITE, .65)
    if lenco: poly(im, [f(34 * math.cos(a), -228 + 36 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 12)], (236, 120, 60)); circ(im, f(-22, -252), 15 * s, (236, 120, 60))
    else: rrect(im, f(0, 0)[0] - 30 * s, y - 256 * s, f(0, 0)[0] + 30 * s, y - 228 * s, 12 * s, hz)
    [circ(im, f(a, -220), 3.4 * s, INK) for a in (2, 18)]
    A = {'remo': [f(16, -168), f(52, -150), f(74, -190)], 'reboco': [f(16, -168), f(54, -190 + 12 * math.sin(t * 5)), f(92, -210 + 26 * math.sin(t * 5))], 'agua': [f(-16, -168), f(-52, -216), f(-26, -262)], 'reza': [f(16, -164), f(44, -140), f(22, -152)], 'livro': [f(-16, -160), f(-26, -124), f(26, -124)]}.get(act, [f(16, -164), f(36 + 8 * z, -130), f(34 + 16 * z, -98)])
    pline(im, A, c, 22 * s); circ(im, A[-1], 11 * s, k)
    if act == 'remo': line(im, f(74, -300), f(60, 30), (150, 104, 62), 9 * s)
    if act == 'agua': ell(im, f(0, -296), 38 * s, 36 * s, (186, 96, 60)); ell(im, f(0, -328), 20 * s, 7 * s, (120, 60, 40))
    if act == 'livro': rrect(im, f(4, 0)[0] - 34 * s, y - 152 * s, f(4, 0)[0] + 34 * s, y - 108 * s, 4, (168, 60, 50)); rrect(im, f(4, 0)[0] - 30 * s, y - 158 * s, f(4, 0)[0] + 30 * s, y - 148 * s, 2, CREME)
def turb(im, x, y, s=1.0, c=WHITE, t=0.0, veu=False):
    hy = y - 92 * s + 3 * s * math.sin(t * 2.2); dk = mix(c, INK, .18)
    poly(im, [(x + 84 * s * math.cos(a), hy - 26 * s + 74 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 20)], c); rrect(im, x - 84 * s, hy - 46 * s, x + 84 * s, hy - 16 * s, 14 * s, c); [arc(im, (x - 20 * s + 22 * k * s, hy - 20 * s), (74 - 6 * k) * s, (60 - 13 * k) * s, 190, 330, dk, 5 * s) for k in range(3)]; ell(im, (x + 10 * s, hy - 88 * s), 30 * s, 17 * s, dk)
    if veu: poly(im, [(x - 76 * s, hy + 8 * s), (x + 76 * s, hy + 8 * s), (x + 84 * s, hy + 80 * s), (x + 30 * s, hy + 122 * s), (x - 60 * s, hy + 118 * s), (x - 86 * s, hy + 70 * s)], c); [line(im, (x - 70 * s, hy + (30 + 24 * k) * s), (x + 70 * s, hy + (24 + 28 * k) * s), dk, 4 * s) for k in range(3)]
def mestre(im, x, y, s=1.0, t=0.0, mood='neutro', c=(238, 232, 216), tc=WHITE, i=0, barba=True, veu=False):
    """sábio de Tombuctu (personagem original): túnica larga, turbante e barba"""
    k = SKINS[(0, 2, 4)[i % 3]]; cara(im, x, y, s, c, k, 'careca', mood, t, None, (210, 206, 200) if barba == 2 else (40, 30, 30), False); hy = y - 92 * s + 3 * s * math.sin(t * 2.2); [poly(im, [(x + d * 30 * s, y + 6 * s), (x + d * 128 * s, y + 30 * s), (x + d * 176 * s, y + 230 * s), (x + d * 96 * s, y + 240 * s)], mix(c, INK, .08)) for d in (-1, 1)]; poly(im, [(x - 34 * s, y + 8 * s), (x + 34 * s, y + 8 * s), (x, y + 90 * s)], mix(c, GOLD, .7))
    if barba and not veu: poly(im, [(x + 58 * s * math.cos(a), hy + 48 * s + 44 * s * math.sin(a)) for a in np.linspace(0, math.pi, 16)] + [(x - 44 * s, hy + 50 * s), (x, hy + 58 * s), (x + 44 * s, hy + 50 * s)], (214, 210, 204) if barba == 2 else (44, 34, 34))
    turb(im, x, y, s, tc, t, veu)
def senhora(im, x, y, s=1.0, t=0.0, mood='riso', c=INDIGO, lc=(226, 110, 60), rosto=True):
    """a mulher que pagou a obra: véu e joias; rosto=False deixa só a silhueta (anônima)"""
    k = SKINS[4] if rosto else (30, 32, 66); hy = y - 92 * s + 3 * s * math.sin(t * 2.2); poly(im, [(x + 104 * s * math.cos(a), hy - 8 * s + 104 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 22)] + [(x + 150 * s, y + 200 * s), (x - 150 * s, y + 200 * s)], lc if rosto else (52, 56, 104))
    if rosto: cara(im, x, y, s, c, k, 'careca', mood, t, None, (30, 24, 26), False); arc(im, (x, hy - 16 * s), 74 * s, 66 * s, 180, 360, lc, 30 * s); [circ(im, (x + (-36 + 24 * j) * s, hy - 52 * s + abs(j - 1.5) * 5 * s), 7 * s, GOLD) for j in range(4)]; [circ(im, (x + d * 70 * s, hy + 34 * s), 10 * s, GOLD) for d in (-1, 1)]; arc(im, (x, y + 10 * s), 46 * s, 40 * s, 10, 170, GOLD, 10 * s)
    else: rrect(im, x - 128 * s, y + 6 * s, x + 128 * s, y + 250 * s, 70 * s, k); ell(im, (x, hy), 68 * s, 76 * s, k); T(im, '?', x, hy + 2 * s, int(110 * s), YELLOW, 'anton')
def sentado(im, x, y, s=1.0, t=0.0, c=CYAN, i=0, tabua=True, costas=False, mao_=0.0):
    k = SKINS[(0, 2, 4)[i % 3]]; b = 3 * s * math.sin(t * 2 + i); ell(im, (x, y - 14 * s), 78 * s, 24 * s, mix(c, INK, .25)); poly(im, [(x - 40 * s, y - 118 * s + b), (x + 40 * s, y - 118 * s + b), (x + 66 * s, y - 12 * s), (x - 66 * s, y - 12 * s)], c); circ(im, (x, y - 150 * s + b), 34 * s, k); rrect(im, x - 33 * s, y - 188 * s + b, x + 33 * s, y - 160 * s + b, 12 * s, mix(c, WHITE, .7))
    if not costas: [circ(im, (x + d * 12 * s, y - 148 * s + b), 4 * s, INK) for d in (-1, 1)]; line(im, (x - 8 * s, y - 132 * s + b), (x + 8 * s, y - 132 * s + b), mix(k, INK, .5), 4 * s)
    if mao_ > .05: pline(im, [(x + 34 * s, y - 104 * s), (x + 66 * s, y - 140 * s), (x + 62 * s, y - (140 + 70 * mao_) * s)], c, 18 * s); circ(im, (x + 62 * s, y - (144 + 70 * mao_) * s), 11 * s, k)
    if tabua and not costas: rrect(im, x - 34 * s, y - 88 * s, x + 34 * s, y - 14 * s, 8 * s, (176, 122, 70)); rrect(im, x - 8 * s, y - 104 * s, x + 8 * s, y - 86 * s, 4 * s, (176, 122, 70)); [line(im, (x + 24 * s, y - (76 - 16 * j) * s), (x + (24 - 46 * (1 if j < 3 else .5)) * s, y - (76 - 16 * j) * s), (70, 44, 34), 4 * s) for j in range(4)]
def manusc(im, x, y, s=1.0, k=0, q=1.0, astro=False, c=None):
    """folha de manuscrito: traços abstratos (não é texto real), moldura e medalhão"""
    c = c or (244, 228, 188); rrect(im, x - 96 * s, y - 130 * s, x + 96 * s, y + 130 * s, 5 * s, mix(c, INK, .2)); poly(im, [(x - 92 * s, y - 128 * s), (x + 90 * s, y - 126 * s), (x + 94 * s, y + 124 * s), (x - 90 * s, y + 128 * s)], c); rrect(im, x - 72 * s, y - 106 * s, x + 72 * s, y + 106 * s, 2, (184, 70, 54), 4 * s)
    if astro: [circ(im, (x, y), r * s, (60, 70, 130), 4 * s) for r in (62, 42, 22)]; [circ(im, (x + r * s * math.cos(a), y + r * s * math.sin(a)), 8 * s, cc) for r, a, cc in ((62, .6, RED), (42, 2.6, GOLD), (62, 4.1, BLUE), (22, 5.4, (60, 70, 130)))]; return
    r = np.random.RandomState(k + 3)
    for j in range(7):
        if j / 7 > q: break
        y0 = y + (-80 + 27 * j) * s; x1 = x + 60 * s
        while x1 > x - 50 * s: L_ = r.uniform(14, 34) * s; pline(im, [(x1, y0 - 5 * s), (x1 - L_ * .3, y0 + 5 * s), (x1 - L_ * .7, y0 + r.uniform(-7, 5) * s), (x1 - L_, y0 + 3 * s)], (72, 40, 34) if j else (170, 48, 40), 4.5 * s); r.rand() > .5 and circ(im, (x1 - L_ * .5, y0 - 11 * s), 2.6 * s, (72, 40, 34)); x1 -= L_ + 8 * s
    circ(im, (x + 84 * s, y - 60 * s), 13 * s, GOLD); circ(im, (x + 84 * s, y - 60 * s), 7 * s, (50, 90, 150))
def saco(im, x, y, s=1.0, livro_=False, tx='ARROZ'):
    if livro_: manusc(im, x + 14 * s, y - 250 * s, .62 * s, 2)
    poly(im, [(x - 80 * s, y), (x - 96 * s, y - 120 * s), (x - 66 * s, y - 210 * s), (x + 66 * s, y - 210 * s), (x + 96 * s, y - 120 * s), (x + 80 * s, y)], (226, 206, 164)); poly(im, [(x + 20 * s, y), (x + 40 * s, y - 210 * s), (x + 66 * s, y - 210 * s), (x + 96 * s, y - 120 * s), (x + 80 * s, y)], (200, 178, 136)); T(im, tx, x, y - 100 * s, max(10, int(44 * s)), (150, 60, 50), 'anton'); [line(im, (x + a * s, y - 210 * s), (x + (a + 6) * s, y - 228 * s), (200, 178, 136), 8 * s) for a in range(-60, 66, 20)]
def jumento(im, x, y, s=1.0, t=0.0, d=1, cor=(132, 124, 128)):
    f = lambda a, b: (x + d * a * s, y + b * s); [pline(im, [f(a, -76), f(a + 9 * math.sin(t * 7 + p), 0)], mix(cor, INK, .25 * (p % 2)), 13 * s) for a, p in ((-46, 0), (44, 3), (-34, 1), (56, 5))]; ell(im, f(4, -98), 78 * s, 36 * s, cor); pline(im, [f(62, -108), f(96, -150)], cor, 32 * s); ell(im, f(114, -156), 34 * s, 18 * s, cor, 25 * d); ell(im, f(138, -146), 12 * s, 11 * s, WHITE); [ell(im, f(a, -188), 7 * s, 24 * s, mix(cor, INK, .2), 12 * d) for a in (88, 102)]; circ(im, f(110, -162), 4 * s, INK)
    line(im, f(-60, -90), f(-170, -84), PAU_, 9 * s); poly(im, [f(-340, -84), f(-150, -84), f(-160, -58), f(-330, -58)], (150, 96, 58)); [circ(im, f(a, -28), 30 * s, INK) or circ(im, f(a, -28), 30 * s, (170, 116, 70), 8 * s) or line(im, (f(a, 0)[0] - 28 * s * math.cos(t * 5), y - 28 * s - 28 * s * math.sin(t * 5)), (f(a, 0)[0] + 28 * s * math.cos(t * 5), y - 28 * s + 28 * s * math.sin(t * 5)), (170, 116, 70), 5 * s) for a in (-250,)]; [saco(im, f(a, 0)[0], y - 82 * s, .42 * s, k) for a, k in ((-300, False), (-206, True))]
def moto(im, x, y, s=1.0, t=0.0, d=1):
    f = lambda a, b: (x + d * a * s, y + b * s); [(circ(im, f(a, -40), 40 * s, INK), circ(im, f(a, -40), 24 * s, SILVER), circ(im, f(a, -40), 8 * s, INK)) for a in (-88, 88)]; pline(im, [f(-88, -40), f(-30, -78), f(40, -78), f(88, -40)], (200, 50, 50), 16 * s); poly(im, [f(-20, -104), f(48, -112), f(40, -70), f(-20, -70)], RED); rrect(im, min(f(-100, 0)[0], f(-16, 0)[0]), y - 112 * s, max(f(-100, 0)[0], f(-16, 0)[0]), y - 94 * s, 8 * s, INK); pline(im, [f(88, -40), f(58, -130), f(38, -140)], SILVER, 10 * s); circ(im, f(74, -112), 13 * s, YELLOW)
    line(im, f(-40, -108), f(-22, -190), CYAN, 44 * s); pline(im, [f(-18, -176), f(20, -146), f(46, -140)], CYAN, 17 * s); pline(im, [f(-36, -104), f(16, -96), f(10, -46)], (40, 50, 90), 20 * s); circ(im, f(-14, -232), 29 * s, SKINS[0]); arc(im, f(-14, -238), 27 * s, 26 * s, 180, 360, WHITE, 17 * s); saco(im, f(-104, 0)[0], y - 108 * s, .46 * s, True)
def aviaoz(im, x, y, s=1.0, d=1, c=(240, 242, 248)): f = lambda a, b: (x + d * a * s, y + b * s); poly(im, [f(-20, 0), f(-120, -150), f(-80, -150), f(60, -10)], mix(c, INK, .2)); ell(im, f(0, 0), 220 * s, 40 * s, c); poly(im, [f(-160, -10), f(-236, -100), f(-196, -100), f(-110, -24)], RED); poly(im, [f(10, 6), f(-110, 120), f(-60, 120), f(84, 12)], mix(c, INK, .3)); [circ(im, f(a, -10), 8 * s, BLUE) for a in range(-110, 130, 34)]; poly(im, [f(160, -22), f(196, -14), f(206, -2), f(164, -4)], INK)
def caixote(im, x, y, s=1.0, livro_=False): manusc(im, x, y - 110 * s, .6 * s, 1) if livro_ else None; rrect(im, x - 90 * s, y - 110 * s, x + 90 * s, y, 4, (172, 118, 70)); [line(im, (x - 90 * s, y - a * s), (x + 90 * s, y - a * s), (124, 80, 48), 5 * s) for a in (36, 74)]; [rrect(im, x + a * s - 9 * s, y - 110 * s, x + a * s + 9 * s, y, 0, (146, 96, 56)) for a in (-80, 80)]
def caaba(im, x, y, s=1.0): poly(im, [(x - 120 * s, y - 210 * s), (x + 30 * s, y - 230 * s), (x + 30 * s, y + 20 * s), (x - 120 * s, y)], (28, 28, 34)); poly(im, [(x + 30 * s, y - 230 * s), (x + 130 * s, y - 206 * s), (x + 130 * s, y - 6 * s), (x + 30 * s, y + 20 * s)], (16, 16, 22)); poly(im, [(x - 120 * s, y - 164 * s), (x + 30 * s, y - 178 * s), (x + 30 * s, y - 150 * s), (x - 120 * s, y - 138 * s)], GOLD); poly(im, [(x + 30 * s, y - 178 * s), (x + 130 * s, y - 162 * s), (x + 130 * s, y - 136 * s), (x + 30 * s, y - 150 * s)], mix(GOLD, INK, .25)); poly(im, [(x + 62 * s, y - 100 * s), (x + 92 * s, y - 96 * s), (x + 92 * s, y - 2 * s), (x + 62 * s, y + 6 * s)], GOLD)
@lru_cache(6)
def _afmap(clon, clat, k):
    im = np.zeros((H, W, 3), np.uint8); im[:] = (28, 70, 120); f = 1 / math.cos(math.radians(clat))
    for r in json.load(open('land.json')):
        a = np.array(r, np.float32); p = np.stack([W / 2 + (a[:, 0] - clon) * k, H / 2 - 40 - (a[:, 1] - clat) * k * f], 1)
        if p[:, 0].max() < 0 or p[:, 0].min() > W or p[:, 1].max() < 0 or p[:, 1].min() > H: continue
        p = np.clip(np.round(p * SF), -4e8, 4e8).astype(np.int32); cv2.fillPoly(im, [p], (228, 184, 120), AA, SH); cv2.polylines(im, [p], True, (150, 100, 62), 4, AA, SH)
    yy = np.arange(H); lat = clat - (yy - H / 2 + 40) / (k * f); g = np.clip((17.0 - lat) / 7, 0, 1)[:, None, None]; m = (im[..., 0:1] > 200); return np.where(m, (im * (1 - g) + np.array((92, 158, 84)) * g).astype(np.uint8), im)
def afp(lon, lat, clon, clat, k): return (W / 2 + (lon - clon) * k, H / 2 - 40 - (lat - clat) * k / math.cos(math.radians(clat)))
def afmap(im, clon, clat, k): im[:] = _afmap(clon, clat, k)
NIGER = [(-10.7, 9.1), (-9.6, 10.6), (-9.0, 11.6), (-8.0, 12.6), (-6.3, 13.4), (-4.2, 14.5), (-3.8, 15.6), (-3.0, 16.6), (-1.6, 16.8), (-.4, 17.0), (0, 16.3), (1.2, 14.4), (2.1, 13.5), (3.5, 11.9), (4.7, 9.9), (6.7, 7.9), (6.6, 5.6), (6.1, 4.4)]
def niger(im, clon, clat, k, q=1.0, th=14, c=(40, 130, 210)): P_ = [afp(a, b, clon, clat, k) for a, b in NIGER]; n = max(2, int(round(len(P_) * q))); pline(im, P_[:n], c, th)
def tijolo(im, x, y, s=1.0, c=TER2): rrect(im, x - 60 * s, y - 34 * s, x + 60 * s, y, 5 * s, c); rrect(im, x - 60 * s, y - 34 * s, x + 60 * s, y - 24 * s, 4 * s, mix(c, WHITE, .18)); [line(im, (x + a * s, y - 16 * s), (x + (a + 14) * s, y - 11 * s), mix(c, GOLD, .6), 3 * s) for a in (-44, -12, 24)]
def escada_(im, x, y, h, s=1.0, a=.16): [line(im, (x + d * 26 * s, y), (x + d * 26 * s + a * h, y - h), (150, 104, 62), 9 * s) for d in (-1, 1)]; [line(im, (x - 26 * s + a * z, y - z), (x + 26 * s + a * z, y - z), (150, 104, 62), 7 * s) for z in np.arange(24, h, 40 * s)]
def areia_(im, t, n=70, c=(240, 206, 150)): r = np.random.RandomState(6); [line(im, (((r.uniform(0, W) + (300 + 260 * (j % 4)) * t) % (W + 200)) - 100, r.uniform(120, 850)), (((r.uniform(0, 1)) * 0 + 0), 0), c, 1) if False else None for j in range(0)]; P_ = [(r.uniform(0, W + 200), r.uniform(100, 860), r.uniform(260, 620)) for _ in range(n)]; [line(im, ((a + v * t) % (W + 200) - 100, b), ((a + v * t) % (W + 200) - 100 + v * .09, b - 3), c, 3) for a, b, v in P_]
def tomb_(k): return _tomb(k, True)

# ---------------- objetos novos (Forró Pé de Serra: xilogravura colorida, contorno forte) ----------------
XCOR = ((226, 62, 52), (40, 120, 190), (246, 186, 44), (44, 146, 92), (236, 116, 40), (150, 70, 160))
def op(im, pts, c, th=6, o=TINTA): poly(im, pts, c); poly(im, pts, o, th)
def oc(im, p, r, c, th=6, o=TINTA): circ(im, p, r + th * .5, o); circ(im, p, r - th * .5, c)
def orr(im, x0, y0, x1, y1, r, c, th=6, o=TINTA): rrect(im, x0 - th / 2, y0 - th / 2, x1 + th / 2, y1 + th / 2, r + th / 2, o); rrect(im, x0 + th / 2, y0 + th / 2, x1 - th / 2, y1 - th / 2, r, c)
def ol(im, pts, c, w, th=5, o=TINTA): pline(im, pts, o, w + 2 * th); pline(im, pts, c, w); [circ(im, p, w / 2 + th if 0 else w / 2, c) for p in pts]
def sanfona(im, x, y, s=1.0, ab=.5, c=(226, 62, 52), a=0):
    """sanfona de frente; ab = 0 fechada, 1 aberta"""
    w = (70 + 90 * ab) * s; F = lambda pts: xf(pts, x, y, 1, a)
    n = 7
    for k in range(n): q0, q1 = lerp(-w, w, k / n), lerp(-w, w, (k + 1) / n); op(im, F([(q0, -62 * s), ((q0 + q1) / 2, -74 * s), (q1, -62 * s), (q1, 62 * s), ((q0 + q1) / 2, 74 * s), (q0, 62 * s)]), (250, 240, 216) if k % 2 else mix(c, WHITE, .1), 4 * s)
    for d in (-1, 1): op(im, F([(d * w, -78 * s), (d * (w + 58 * s), -70 * s), (d * (w + 58 * s), 70 * s), (d * w, 78 * s)]), c, 6 * s)
    [op(im, F([(w + 34 * s, (-60 + 15 * k) * s), (w + 54 * s, (-60 + 15 * k) * s), (w + 54 * s, (-48 + 15 * k) * s), (w + 34 * s, (-48 + 15 * k) * s)]), WHITE, 2 * s) for k in range(8)]; [circ(im, F([(-w - (18 + 20 * j) * s, (-46 + 23 * k) * s)])[0], 6 * s, YELLOW) for j in range(2) for k in range(5)]
def zabumba(im, x, y, s=1.0, hit=0.0, c=(40, 120, 190)): op(im, [(x - 100 * s, y - 52 * s), (x + 100 * s, y - 52 * s), (x + 100 * s, y + 52 * s), (x - 100 * s, y + 52 * s)], c, 6 * s); [line(im, (x + (-90 + 45 * k) * s, y - 48 * s), (x + (-68 + 45 * k) * s, y + 48 * s), (250, 240, 216), 5 * s) for k in range(4)]; [orr(im, x + d * 100 * s - 12 * s, y - 72 * s, x + d * 100 * s + 12 * s, y + 72 * s, 8 * s, (250, 220, 150), 5 * s) for d in (-1, 1)]; [arc(im, (x + 100 * s, y), (30 + 26 * j + 16 * hit) * s, (50 + 30 * j) * s, -50, 50, YELLOW, 6 * s) for j in range(1, 3) if hit > .3]
def triang(im, x, y, s=1.0, hit=0.0):
    a = 5 * hit; P_ = xf([(-58, 46), (0, -58), (58, 46)], x, y, s, a); pline(im, [P_[0], P_[1], P_[2], xf([(-34, 46)], x, y, s, a)[0]], TINTA, 20 * s); pline(im, [P_[0], P_[1], P_[2], xf([(-34, 46)], x, y, s, a)[0]], SILVER, 10 * s); line(im, (x + 84 * s, y - 20 * s), (x + (24 + 14 * (1 - hit)) * s, y + 30 * s), TINTA, 15 * s); line(im, (x + 84 * s, y - 20 * s), (x + (24 + 14 * (1 - hit)) * s, y + 30 * s), WHITE, 7 * s)
    if hit > .4: [line(im, (x + 62 * s * math.cos(q), y + 10 * s + 62 * s * math.sin(q)), (x + 90 * s * math.cos(q), y + 10 * s + 90 * s * math.sin(q)), YELLOW, 6 * s) for q in (-.5, .2, .8)]
def matuto(im, x, y, s=1.0, t=0.0, act='parado', i=0, d=1, c=None, skin=None, hat=True, mulher=False, th=5):
    """figura popular de contorno grosso e cor chapada (pés em y). act: parado | danca | sanfona | zabumba | triangulo | corta | vende | palma | le"""
    c = c or XCOR[i % 6]; k = skin or ((176, 112, 72), (120, 76, 50), (206, 150, 106))[i % 3]; th = th * s; b = 6 * s * abs(math.sin(t * 5 + i)) if act in ('danca', 'sanfona', 'zabumba', 'triangulo', 'palma') else 0; y0 = y; y = y - b; lean = 9 * math.sin(t * 2.5 + i) if act == 'danca' else 3 * math.sin(t * 2.5 + i) if b else 0
    f = lambda a, e: xf([(d * a, e)], x, y, s, lean)[0]; z = 14 * math.sin(t * 5 + i) if act == 'danca' else 0; calca = (54, 60, 96) if i % 2 else (112, 74, 48)
    if mulher: op(im, [f(-30, -190), f(30, -190), f(78 + z, -34), f(-78 + z, -34)], c, th); [circ(im, f(a + z * .8, e), 6 * s, (250, 240, 216)) for a, e in ((-46, -60), (-14, -56), (20, -60), (48, -52), (-26, -96), (8, -100), (34, -90))]; [ol(im, [f(a, -36), (f(a + z * .3, 0)[0], y0 - 5 * s)], k, 13 * s, th * .8) for a in (-20, 20)]
    else: [ol(im, [f(a, -112), f(a * 1.3 + z * e * .4, -58), (f(a * 1.4, 0)[0], y0 - 6 * s)], calca, 24 * s, th * .8) for a, e in ((-15, 1), (15, -1))]; [op(im, [(f(a * 1.4, 0)[0] - 16 * s, y0), (f(a * 1.4, 0)[0] + 20 * s, y0), (f(a * 1.4, 0)[0] + 12 * s, y0 - 15 * s), (f(a * 1.4, 0)[0] - 14 * s, y0 - 15 * s)], TINTA, 2) for a in (-15, 15)]
    op(im, [f(-34, -232), f(34, -232), f(38, -110 if not mulher else -176), f(-38, -110 if not mulher else -176)], c, th)
    if not mulher: line(im, f(0, -228), f(0, -118), TINTA, 3 * s)
    A = {'sanfona': ([f(-32, -220), f(-74, -176), f(-64, -150)], [f(32, -220), f(74, -176), f(64, -150)]), 'zabumba': ([f(-32, -220), f(-82, -190), f(-96, -150)], [f(32, -220), f(84, -196 - 20 * math.sin(t * 10)), f(98, -160)]), 'triangulo': ([f(-32, -220), f(-10, -190), f(30, -214)], [f(32, -220), f(78, -200), f(88, -222)]), 'danca': ([f(-32, -220), f(-60, -250), f(-84, -284)], [f(32, -220), f(66, -196), f(96, -206)]), 'corta': ([f(-32, -220), f(0, -170), f(48, -160)], [f(32, -220), f(66, -186), f(78 + 10 * math.sin(t * 6), -160)]), 'vende': ([f(-32, -220), f(-60, -180), f(-44, -140)], [f(32, -220), f(78, -230), f(104, -270)]), 'palma': ([f(-32, -220), f(-24, -180), f(34 + 8 * math.sin(t * 9), -196)], [f(32, -220), f(66, -190), f(46 - 8 * math.sin(t * 9), -196)]), 'le': ([f(-32, -220), f(-40, -170), f(-6, -168)], [f(32, -220), f(50, -170), f(30, -168)])}.get(act, ([f(-32, -220), f(-50, -170), f(-46, -122)], [f(32, -220), f(50, -170), f(46, -122)]))
    P0 = f(0, -270)
    if act == 'sanfona': pass
    else: [ol(im, q, c, 17 * s, th * .8) for q in A]; [oc(im, q[-1], 13 * s, k, th * .8) for q in A]
    ol(im, [f(0, -236), f(0, -250)], k, 22 * s, th * .7); oc(im, P0, 36 * s, k, th); H_ = lambda a, e: xf([(d * a, e)], P0[0], P0[1], s, lean)[0]
    [circ(im, H_(a, -4), 5 * s, TINTA) for a in (0, 20)]; line(im, H_(12, 4), H_(18, 10), TINTA, 4 * s); arc(im, H_(10, 12), 13 * s, 8 * s, 10, 170, TINTA, 4 * s)
    if mulher: poly(im, [H_(38 * math.cos(q), -6 + 38 * math.sin(q)) for q in np.linspace(math.pi, 2 * math.pi, 14)], TINTA); circ(im, H_(-32, 12), 20 * s, TINTA); circ(im, H_(-34, 40), 15 * s, TINTA); flor(im, *H_(-24, -28), 13 * s, YELLOW)
    elif hat: op(im, [H_(-60, -16), H_(60, -16), H_(48, -28), H_(-48, -28)], (240, 200, 110), th * .8); op(im, [H_(-32, -28), H_(-26, -58), H_(26, -58), H_(32, -28)], (240, 200, 110), th * .8)
    else: poly(im, [H_(38 * math.cos(q), -6 + 38 * math.sin(q)) for q in np.linspace(math.pi, 2 * math.pi, 14)], TINTA)
    if act == 'sanfona': g = f(0, -164); sanfona(im, g[0], g[1], .72 * s, .5 + .5 * math.sin(t * 5 + i), (226, 62, 52) if i % 6 else (40, 120, 190), lean); [oc(im, (g[0] + e * (62 + 65 * (.5 + .5 * math.sin(t * 5 + i))) * .72 * s + e * 26 * s, g[1] - 4 * s), 13 * s, k, th * .8) for e in (-1, 1)]
    if act == 'zabumba': g = f(0, -146); zabumba(im, g[0], g[1], .82 * s, max(0, math.sin(t * 10))); q = A[1][-1]; line(im, q, (g[0] + 88 * s, g[1] - 8 * s), TINTA, 9 * s); oc(im, (g[0] + 92 * s, g[1] - 4 * s), 13 * s, WHITE, th * .7)
    if act == 'triangulo': g = f(44, -190); triang(im, g[0], g[1], .74 * s, max(0, math.sin(t * 20)))
    if act == 'vende': g = f(106, -300); folhetim(im, g[0], g[1], .42 * s, i)
    if act == 'corta': g = f(82 + 10 * math.sin(t * 6), -156); faca_(im, g[0], g[1], .5 * s, 150)
    if act == 'le': g = f(14, -176); op(im, [(g[0] - 40 * s, g[1] - 30 * s), (g[0], g[1] - 20 * s), (g[0], g[1] + 34 * s), (g[0] - 40 * s, g[1] + 24 * s)], PAPEL, th * .7); op(im, [(g[0] + 40 * s, g[1] - 30 * s), (g[0], g[1] - 20 * s), (g[0], g[1] + 34 * s), (g[0] + 40 * s, g[1] + 24 * s)], PAPEL, th * .7)
def casal(im, x, y, s=1.0, t=0.0, i=0):
    a = 12 * s * math.sin(t * 2.5 + i); matuto(im, x - 46 * s + a, y, s, t + i, 'danca', i, 1); matuto(im, x + 46 * s + a, y, s * .94, t + i, 'danca', i + 1, -1, XCOR[(i + 2) % 6], mulher=True)
def faca_(im, x, y, s=1.0, a=0): op(im, xf([(-12, 0), (12, 0), (14, 110), (-14, 110)], x, y, s, a), (160, 98, 56), 5 * s); op(im, xf([(-10, 0), (10, 0), (10, -50), (-10, -86)], x, y, s, a), SILVER, 5 * s)
def folhetim(im, x, y, s=1.0, k=0, a=0):
    """capinha de cordel com desenho simples"""
    c = ((250, 214, 120), (170, 214, 226), (246, 176, 150), (190, 224, 170))[k % 4]; op(im, xf([(-70, -96), (70, -96), (70, 96), (-70, 96)], x, y, s, a), c, 5 * s); [line(im, *xf([(-50, -76 + 14 * j), (50 - 24 * j, -76 + 14 * j)], x, y, s, a), TINTA, 6 * s) for j in range(2)]
    if k % 4 == 0: circ(im, (x, y + 20 * s), 34 * s, TINTA); [line(im, (x + 40 * s * math.cos(q), y + 20 * s + 40 * s * math.sin(q)), (x + 54 * s * math.cos(q), y + 20 * s + 54 * s * math.sin(q)), TINTA, 6 * s) for q in np.linspace(0, 5.5, 8)]
    elif k % 4 == 1: poly(im, [(x - 44 * s, y + 66 * s), (x - 30 * s, y), (x, y - 20 * s), (x + 44 * s, y + 10 * s), (x + 36 * s, y + 66 * s), (x + 20 * s, y + 66 * s), (x + 14 * s, y + 34 * s), (x - 18 * s, y + 34 * s), (x - 26 * s, y + 66 * s)], TINTA)
    elif k % 4 == 2: flor(im, x, y + 20 * s, 44 * s, TINTA)
    else: poly(im, [(x, y - 30 * s), (x + 46 * s, y + 66 * s), (x - 46 * s, y + 66 * s)], TINTA); circ(im, (x, y - 24 * s), 20 * s, TINTA)
def barbante(im, x0, x1, y, n=7, t=0.0, s=.8, q=1.0):
    fy = lambda x: y + 40 * math.sin(math.pi * clamp((x - x0) / (x1 - x0))); pline(im, [(x, fy(x)) for x in np.linspace(x0, x1, 30)], TINTA, 8); pline(im, [(x, fy(x)) for x in np.linspace(x0, x1, 30)], (222, 196, 140), 4)
    for k in range(n):
        if (k + 1) / n <= q + .001: x = lerp(x0, x1, (k + .5) / n); a = 3 * math.sin(t * 1.6 + k); folhetim(im, x, fy(x) + 100 * s, s, k, a); orr(im, x - 7, fy(x) - 14, x + 7, fy(x) + 22, 3, (226, 62, 52), 3)
@lru_cache(8)
def _arr(k):
    ceus = [(250, 236, 200), (252, 206, 128), (40, 34, 78), (196, 226, 226)]; chao = [(222, 142, 74), (206, 98, 58), (120, 62, 60), (226, 160, 84)][k]; im = np.zeros((H, W, 3), np.uint8); im[:] = ceus[k]; tc = TINTA
    if k == 2: estrelas_(im, 1.0, 90, 520)
    for x, r, h, c in ((260, 420, 250, (96, 150, 92)), (900, 520, 300, (72, 128, 96)), (1580, 480, 270, (96, 150, 92))): op(im, [(x + r * math.cos(a), 700 - h * math.sin(a)) for a in np.linspace(0, math.pi, 30)], mix(c, (30, 34, 70), .5 if k == 2 else 0), 7); [line(im, (x + r * z, 690 - h * .5), (x + r * z + 40, 690 - h * .5 + 50), mix(TINTA, c, .3), 5) for z in (-.5, -.2, .15, .45)]
    op(im, [(-20, 690), (W + 20, 690), (W + 20, H + 20), (-20, H + 20)], chao, 8); r = np.random.RandomState(4)
    for _ in range(46): x, y = r.uniform(0, W), r.uniform(720, 1070); line(im, (x, y), (x + r.uniform(26, 60), y), mix(chao, TINTA, .5), 5)
    return im
def arraial(im, t=0.0, k=0, bandeiras=True, sol=True):
    """cenário de festa em estilo de gravura colorida: 0 dia, 1 tarde, 2 noite, 3 azul"""
    im[:] = _arr(k); (xsol(im, 1660, 230, 66, t, (240, 110, 50)) if k != 2 else oc(im, (1660, 200), 56, (250, 240, 210), 7)) if sol else None
    if bandeiras: bandeir(im, 60, 60, t)
def tabua(im, x, y, w, h, fn=None, q=1.0, tinta=0.0, esp=False):
    """matriz de madeira; fn(im, cx, cy) desenha o relevo (q = quanto já foi talhado); esp = desenho espelhado; tinta = cor já passada"""
    op(im, [(x - w / 2 + 14, y - h / 2 + 18), (x + w / 2 + 14, y - h / 2 + 18), (x + w / 2 + 14, y + h / 2 + 18), (x - w / 2 + 14, y + h / 2 + 18)], (92, 54, 34), 6); op(im, [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], (206, 146, 86), 8)
    x0, x1, y0, y1 = int(x - w / 2 + 8), int(x + w / 2 - 8), int(y - h / 2 + 8), int(y + h / 2 - 8); base = im[y0:y1, x0:x1].copy(); R = im[y0:y1, x0:x1]
    for j in range(9): yy = y0 + (y1 - y0) * (j + .5) / 9; pline(im, [(xx, yy + 7 * math.sin(xx * .012 + j)) for xx in np.linspace(x0, x1, 24)], (184, 124, 70), 4)
    if fn:
        tmp = np.zeros((H, W, 3), np.uint8); tmp[:] = PAPEL; fn(tmp, x, y); S = tmp[y0:y1, x0:x1]; S = S[:, ::-1] if esp else S; m = (cv2.cvtColor(S, cv2.COLOR_RGB2GRAY) < 100); n = int((x1 - x0) * clamp(q)); cor = np.array(mix((120, 72, 42), TINTA, tinta), np.uint8); low = np.array((232, 186, 128), np.uint8)
        R[:, :n] = np.where(m[:, :n, None], cor, low)
def papelg(im, x, y, w, h, fn=None, q=1.0, a=0):
    """folha impressa"""
    op(im, [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], (252, 246, 230), 6)
    if fn and q > .02: x0, x1, y0, y1 = int(x - w / 2 + 8), int(x + w / 2 - 8), int(y - h / 2 + 8), int(y + h / 2 - 8); tmp = np.zeros((H, W, 3), np.uint8); tmp[:] = (252, 246, 230); fn(tmp, x, y); S = tmp[y0:y1, x0:x1]; S = np.where((cv2.cvtColor(S, cv2.COLOR_RGB2GRAY) < 100)[..., None], np.array(TINTA, np.uint8), np.array((252, 246, 230), np.uint8)) if getattr(fn, 'mono', 0) else S; R = im[y0:y1, x0:x1]; R[:] = (S * q + R * (1 - q)).astype(np.uint8)
def rolo_(im, x, y, s=1.0, a=0): ol(im, xf([(0, 0), (0, 70), (70, 100), (70, 170)], x, y, s, a), SILVER, 11 * s, 4 * s); op(im, xf([(-90, -34), (90, -34), (90, 34), (-90, 34)], x, y, s, a), (50, 40, 46), 5 * s); op(im, xf([(54, 160), (86, 160), (86, 260), (54, 260)], x, y, s, a), RED, 5 * s)
def quadro_(im, x, y, w, h, fn=None): orr(im, x - w / 2 - 24, y - h / 2 - 24, x + w / 2 + 24, y + h / 2 + 24, 4, GOLD, 7); papelg(im, x, y, w, h, fn)
def gaveta(im, x, y, w, h, q, c, tx, fn=None):
    """gaveta que abre (q)"""
    orr(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 6, mix(c, INK, .45), 8); d = 60 * q
    if fn and q > .1: fn(im, x, y - h * .5 - 20 * q)
    orr(im, x - w / 2 - 12 * q, y - h / 2 + d * .5, x + w / 2 + 12 * q, y + h / 2 + d, 8, c, 8); orr(im, x - 60, y + d + h * .18, x + 60, y + d + h * .18 + 26, 12, GOLD, 5); T(im, tx, x, y - h * .1 + d * .7, 62, WHITE, 'anton', stroke=5, maxw=int(w - 40))
def cena_(im, x, y, s=1.0, t=0.0, cor=True):
    """nossa gravura-exemplo (composição própria): sol, sanfoneiro e casal"""
    c = None if cor else (252, 246, 230); xsol(im, x - 150 * s, y - 130 * s, 26 * s, 0, (240, 110, 50) if cor else TINTA); k_ = None if cor else (214, 160, 116); matuto(im, x - 120 * s, y + 170 * s, .92 * s, t, 'sanfona', 0, c=c, skin=k_); matuto(im, x + 30 * s, y + 170 * s, .92 * s, t, 'danca', 2, 1, c=c, skin=k_); matuto(im, x + 120 * s, y + 170 * s, .86 * s, t, 'danca', 3, -1, c=c or XCOR[5], mulher=True, skin=k_); line(im, (x - 230 * s, y + 176 * s), (x + 230 * s, y + 176 * s), TINTA, 7 * s)


# ---------------- objetos novos (Baixão da Vaca: paredão de arenito, pinturas rupestres e caatinga) ----------------
OCRE = (170, 46, 30); OCREA = (222, 150, 52); PEDR = [(226, 164, 112), (206, 138, 90), (178, 112, 74), (240, 190, 140)]
def rp(im, x, y, s=1.0, pose='danca', c=OCRE, d=1, t=0.0, q=1.0):
    """figura humana rupestre (criação nossa, estilo de traço cheio e pequeno). pose: danca | corre | lanca | parado | senta | carrega | cocar"""
    f = lambda a, b: (x + d * a * s, y + b * s); z = 6 * math.sin(t * 5) if t else 0
    if q <= .02: return
    K = {'danca': ([(-30, 62), (-14, 30)], [(26, 60), (30, 26)], [(-40, -58 + z), (-26, -28)], [(42, -62 - z), (28, -30)]), 'corre': ([(-52, 40), (-26, 34)], [(44, 52), (34, 22)], [(-34, -8 + z), (-20, -26)], [(40, -44 - z), (26, -24)]), 'lanca': ([(-40, 58), (-18, 32)], [(30, 60), (30, 28)], [(-36, -40), (-22, -30)], [(48, -34), (24, -26)]), 'parado': ([(-14, 64), (-12, 34)], [(14, 64), (12, 34)], [(-28, 10), (-22, -14)], [(28, 10), (22, -14)]), 'senta': ([(30, 34), (24, 12)], [(40, 40), (30, 18)], [(-20, 4), (-22, -14)], [(38, -16), (22, -20)]), 'carrega': ([(-24, 62), (-12, 32)], [(26, 62), (24, 30)], [(-10, -76), (-20, -48)], [(20, -76), (24, -48)]), 'cocar': ([(-24, 62), (-12, 32)], [(26, 62), (24, 30)], [(-44, -26 + z), (-26, -22)], [(46, -30 - z), (28, -24)])}[pose]
    n = 4 * q + .001
    if n > 0: ell(im, f(0, -52), 13 * s, 15 * s, c)
    if n > 1: poly(im, [f(-9, -40), f(9, -40), f(15, 8), f(10, 20), f(-10, 20), f(-14, 8)], c)
    for k, (P_, j) in enumerate(((K[0], (-5, 16)), (K[1], (5, 16)), (K[2], (-7, -34)), (K[3], (7, -34)))):
        if n > 2 + k * .4: pline(im, [f(*j), f(*P_[1]), f(*P_[0])], c, 8 * s)
    if pose == 'lanca' and q > .8: line(im, f(20, -46), f(92, -22), c, 4 * s)
    if pose == 'cocar' and q > .8: [line(im, f(6 * a, -62), f(13 * a, -88 + 3 * abs(a)), c, 4 * s) for a in (-2, -1, 0, 1, 2)]
    if pose == 'carrega' and q > .8: ell(im, f(4, -86), 28 * s, 13 * s, c)
def rveado(im, x, y, s=1.0, c=OCRE, d=1, t=0.0, cheio=True, corre=True):
    f = lambda a, b: (x + d * a * s, y + b * s); z = 8 * math.sin(t * 6) if t else 0
    P_ = [f(-66, -20), f(-30, -30), f(30, -28), f(58, -52), f(70, -80), f(96, -78), f(88, -62), f(74, -50), f(58, -8), f(30, 8), f(-30, 10), f(-62, 2)]
    poly(im, P_, c) if cheio else (poly(im, P_, c, 6 * s), [line(im, f(a, -22), f(a + 6, 2), c, 5 * s) for a in range(-44, 50, 18)])
    for a, b, e in ((-54, -88 if corre else -58, -1), (-42, -52, 1), (38, 62, -1), (48, 92 if corre else 50, 1)): pline(im, [f(a, 0), f((a + b) / 2 + 4, 30), f(b + z * e, 60)], c, 7 * s)
    [pline(im, [f(76, -80), f(72 + 14 * e, -104), f(66 + 26 * e, -126)], c, 5 * s) or line(im, f(72 + 14 * e, -104), f(84 + 14 * e, -118), c, 4 * s) for e in (-1, 1)]; line(im, f(-64, -16), f(-80, -30), c, 6 * s)
def rema(im, x, y, s=1.0, c=OCRE, d=1, t=0.0): f = lambda a, b: (x + d * a * s, y + b * s); z = 6 * math.sin(t * 6) if t else 0; ell(im, f(0, -30), 42 * s, 28 * s, c); pline(im, [f(30, -40), f(46, -74), f(40, -108), f(56, -112)], c, 8 * s); line(im, f(54, -112), f(74, -106), c, 5 * s); [pline(im, [f(a, -8), f(a + b, 24), f(a - 2 + e * z, 56), f(a + 14 + e * z, 58)], c, 6 * s) for a, b, e in ((-10, 6, 1), (12, 8, -1))]; [line(im, f(-34, -34 + 10 * k), f(-62, -38 + 16 * k), c, 5 * s) for k in range(3)]
def rtatu(im, x, y, s=1.0, c=OCRE, d=1): f = lambda a, b: (x + d * a * s, y + b * s); poly(im, [f(-50, 0)] + [f(50 * math.cos(a), -40 * math.sin(a)) for a in np.linspace(math.pi, 0, 14)] + [f(80, -2), f(50, 4)], c); [line(im, f(a, -34 + abs(a) * .3), f(a, -2), PEDR[0], 4 * s) for a in (-26, -8, 10, 28)]; line(im, f(-48, -2), f(-88, 8), c, 6 * s); [line(im, f(a, 0), f(a, 16), c, 8 * s) for a in (-28, 26)]
def rarvore(im, x, y, s=1.0, c=OCRE): line(im, (x, y), (x, y - 120 * s), c, 9 * s); [line(im, (x, y - h * s), (x + e * (52 - h * .2) * s, y - (h + 40) * s), c, 6 * s) for h in (40, 66, 92) for e in (-1, 1)]
def rgrande(im, x, y, s=1.0, c=OCRE):
    """figura grande e parada (Tradição Agreste, criação nossa)"""
    ell(im, (x, y - 150 * s), 44 * s, 48 * s, c); rrect(im, x - 58 * s, y - 108 * s, x + 58 * s, y + 70 * s, 34 * s, c); [rrect(im, x + d * 40 * s - 18 * s, y + 50 * s, x + d * 40 * s + 18 * s, y + 160 * s, 14 * s, c) for d in (-1, 1)]; [pline(im, [(x + d * 50 * s, y - 84 * s), (x + d * 100 * s, y - 60 * s), (x + d * 108 * s, y + 20 * s)], c, 28 * s) for d in (-1, 1)]
@lru_cache(6)
def _rocha(k):
    """parede de arenito em camadas"""
    im = np.zeros((H, W, 3), np.uint8); r = np.random.RandomState(9 + k); base = PEDR[k % 4]; im[:] = base; y = -40
    while y < H:
        h = r.uniform(46, 120); c = mix(PEDR[r.randint(4)], base, .45); a, p, f_ = r.uniform(6, 20), r.uniform(0, 6), r.uniform(.002, .006); poly(im, [(x, y + a * math.sin(x * f_ + p)) for x in range(-20, W + 60, 40)] + [(x, y + h + 60 + a * math.sin(x * f_ + p)) for x in range(W + 40, -40, -40)], c); y += h
    n = cv2.resize(r.randn(H // 6, W // 6).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); im = np.clip(im + n[..., None] * 5, 0, 255).astype(np.uint8)
    for _ in range(16): x, y = r.uniform(0, W), r.uniform(0, H); L_ = r.uniform(80, 260); pline(im, [(x, y), (x + L_ * .4, y + r.uniform(-12, 12)), (x + L_, y + r.uniform(-20, 20))], mix(base, INK, .28), 3)
    return im
def rocha(im, k=0): im[:] = _rocha(k)
@lru_cache(6)
def _serra(k):
    ceu, chao, vd = (((112, 184, 226), (250, 226, 180)), (214, 140, 88), (104, 132, 70)) if k == 0 else (((94, 46, 96), (252, 150, 84)), (170, 88, 62), (92, 84, 58)) if k == 1 else (((10, 16, 52), (50, 60, 110)), (56, 44, 64), (34, 50, 58)); im = grad_(*ceu).copy()
    if k == 2: estrelas_(im, 1.0, 130, 560); circ(im, (420, 170), 52, (244, 240, 214))
    for x0, w, y0, c in ((-60, 700, 330, .18), (560, 560, 390, .06), (1040, 960, 280, 0)):
        cc = mix(PEDR[1], (chao if k else PEDR[2]), .3 if k < 2 else .85); cc = mix(cc, ceu[1], c); poly(im, [(x0, 760), (x0 + 40, y0 + 60), (x0 + 110, y0), (x0 + w * .5, y0 + 18), (x0 + w - 90, y0 - 6), (x0 + w - 20, y0 + 80), (x0 + w, 760)], cc)
        for j in range(6): yy = y0 + 60 + 56 * j; pline(im, [(x0 + 36, yy), (x0 + w * .5, yy + 10), (x0 + w - 24, yy)], mix(cc, INK, .16), 5)
        ell(im, (x0 + w * .5, y0 + 4), w * .42, 20, mix(vd, cc, .15))
    cv2.rectangle(im, (0, 730), (W, H), chao, -1); r = np.random.RandomState(5)
    for _ in range(34): x, y = r.uniform(0, W), r.uniform(716, 772); s = r.uniform(.5, 1.1); [ell(im, (x + d * 26 * s, y - 16 * s), 32 * s, 24 * s, mix(vd, INK, r.uniform(0, .25))) for d in (-1, 0, 1)]
    for _ in range(40): x, y = r.uniform(0, W), r.uniform(800, 1070); ell(im, (x, y), r.uniform(8, 22), 6, mix(chao, INK, .16))
    return im
def serra_cap(im, t=0.0, k=0): im[:] = _serra(k); [ave(im, (200 + 520 * j + 30 * t) % (W + 200) - 100, 150 + 46 * j + 10 * math.sin(t + j), .6, t + j) for j in range(3)] if k < 2 else None
def abrigo(im, t=0.0, x0=300, luz=1.0, blocos=True, figs=True):
    """abrigo sob rocha visto de frente: marquise de pedra em cima, parede pintada e chão"""
    im[:] = _serra(0); R = _rocha(0); poly_ = np.array([(x0, H), (x0 + 70, 520), (x0 + 30, 330), (x0 - 160, 250), (x0 - 190, 90), (x0 - 60, -20), (W + 20, -20), (W + 20, H)], np.int32); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [poly_], 255, AA); a = (m / 255.)[..., None]; im[:] = (R * a + im * (1 - a)).astype(np.uint8)
    poly(im, [(x0 - 160, 250), (x0 + 30, 330), (x0 + 70, 420), (W + 20, 380), (W + 20, 250)], mix(PEDR[2], INK, .42)); poly(im, [(x0 - 190, 90), (x0 - 160, 250), (W + 20, 250), (W + 20, 232), (x0 - 150, 222)], mix(PEDR[2], INK, .15)); cv2.rectangle(im, (0, 800), (W, H), (214, 140, 88), -1)
    if figs: [rp(im, x0 + 230 + 150 * k, 600 + 40 * (k % 2), .9, ('danca', 'corre', 'cocar', 'lanca')[k % 4]) for k in range(4)]; rveado(im, x0 + 960, 610, .95); rema(im, x0 + 1170, 640, .95); rveado(im, x0 + 1360, 560, .7)
    if blocos: [poly(im, [(x - 110 * s, 850), (x - 90 * s, 850 - 80 * s), (x - 10 * s, 850 - 118 * s), (x + 84 * s, 850 - 84 * s), (x + 116 * s, 850)], mix(PEDR[1], INK, .12)) or poly(im, [(x - 10 * s, 850 - 118 * s), (x + 84 * s, 850 - 84 * s), (x + 116 * s, 850), (x + 30 * s, 850)], mix(PEDR[2], INK, .2)) for x, s in ((x0 + 240, 1.0), (x0 + 1240, 1.25), (x0 + 1440, .8))]
def painel_(im, t=0.0, k=0, q=1.0, dens=1, mov=False):
    """parede com cena de figuras pequenas (composição nossa)"""
    rocha(im, k); r = np.random.RandomState(21); L_ = []
    for j in range(2 + dens):
        for i in range(9): L_.append((150 + 200 * i + r.uniform(-40, 40), 330 + 210 * j + r.uniform(-34, 34), r.randint(10)))
    for n, (x, y, z) in enumerate(L_):
        qq = clamp(q * len(L_) - n); tt = t + n if mov else 0
        if qq <= .02: continue
        if z < 6: rp(im, x, y, .78, ('danca', 'corre', 'lanca', 'cocar', 'danca', 'parado')[z], (OCRE, OCRE, mix(OCRE, INK, .2), OCREA)[n % 4], 1 if n % 3 else -1, tt, qq)
        elif z < 8: layer(im, qq, lambda v, x=x, y=y, n=n, tt=tt: rveado(v, x, y, .66, OCRE, 1 if n % 2 else -1, tt))
        else: layer(im, qq, lambda v, x=x, y=y, tt=tt: rema(v, x, y, .7, OCRE, 1, tt))
def originario(im, x, y, s=1.0, t=0.0, act='pinta', i=0, d=1, c=None):
    """pessoa daquele tempo (corpo inteiro, respeitosa e simples; pés em y). act: pinta | moe | parado | aponta | senta"""
    k = ((168, 104, 66), (150, 90, 58), (184, 118, 78))[i % 3]; f = lambda a, b: (x + d * a * s, y + b * s); c = c or ((150, 96, 54), (176, 120, 66), (120, 78, 50))[i % 3]; z = math.sin(t * 5 + i)
    if act in ('senta', 'moe'): ell(im, f(0, -16), 66 * s, 22 * s, k); hy = -80
    else: [rrect(im, *sorted((f(a - 10, 0)[0], f(a + 10, 0)[0]))[:1], y - 84 * s, sorted((f(a - 10, 0)[0], f(a + 10, 0)[0]))[1], y, 9 * s, k) for a in (-15, 15)]; hy = -80
    line(im, f(0, hy - 104), f(0, hy - 84), mix(k, INK, .12), 18 * s); poly(im, [f(-28, hy - 92), f(28, hy - 92), f(30, hy + 2), f(-30, hy + 2)], k); poly(im, [f(-34, hy - 22), f(34, hy - 22), f(40, hy + 24), f(-40, hy + 24)], c); circ(im, f(0, hy - 128), 32 * s, k); poly(im, [f(37 * math.cos(a), hy - 134 + 34 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 14)] + [f(38, hy - 116), f(30, hy - 134), f(-30, hy - 134), f(-38, hy - 100)], (26, 20, 22)); [circ(im, f(a, hy - 124), 3.6 * s, INK) for a in (2, 18)]; arc(im, f(9, hy - 112), 9 * s, 5 * s, 10, 170, mix(k, INK, .5), 3 * s)
    A = {'pinta': [f(18, hy - 80), f(52, hy - 96), f(82 + 6 * z, hy - 124 + 9 * z)], 'moe': [f(18, hy - 76), f(50, hy - 40), f(62 + 9 * z, hy + 28)], 'aponta': [f(18, hy - 80), f(54, hy - 110), f(92, hy - 140)], 'senta': [f(18, hy - 76), f(40, hy - 40), f(30, hy - 10)]}.get(act, [f(20, hy - 80), f(36, hy - 44), f(34, hy - 4)])
    pline(im, A, mix(k, INK, .08), 17 * s); circ(im, A[-1], 11 * s, k)
    if act == 'pinta': line(im, A[-1], (A[-1][0] + d * 26 * s, A[-1][1] - 14 * s), (110, 70, 42), 6 * s); circ(im, (A[-1][0] + d * 28 * s, A[-1][1] - 15 * s), 6 * s, OCRE)
    if act == 'moe': ell(im, f(70, -10), 52 * s, 18 * s, (128, 104, 92)); ell(im, f(70, -16), 40 * s, 11 * s, OCRE); ell(im, f(62 + 9 * z, -30), 18 * s, 13 * s, (156, 132, 118))
def cumbuca(im, x, y, s=1.0, c=OCRE): poly(im, [(x + 80 * s * math.cos(a), y - 6 * s + 62 * s * math.sin(a)) for a in np.linspace(0, math.pi, 18)], (126, 84, 54)); ell(im, (x, y - 6 * s), 80 * s, 22 * s, (92, 60, 40)); ell(im, (x, y - 4 * s), 66 * s, 16 * s, c)
def moco(im, x, y, s=1.0, t=0.0): ell(im, (x, y - 30 * s), 56 * s, 32 * s, (132, 110, 92)); circ(im, (x + 48 * s, y - 48 * s), 24 * s, (146, 122, 102)); [circ(im, (x + a * s, y - 68 * s), 8 * s, (120, 98, 82)) for a in (38, 56)]; circ(im, (x + 56 * s, y - 50 * s), 4 * s, INK); [rrect(im, x + a * s, y - 8 * s, x + (a + 14) * s, y, 3, (110, 90, 76)) for a in (-34, 22)]
def cupim(im, x, y, s=1.0, q=1.0): r = np.random.RandomState(3); [pline(im, [(x + 14 * s * math.sin(k * 1.3 + j * 2) + (j - 1) * 70 * s, y - 34 * s * k) for k in range(int(9 * q) + 1)], (104, 66, 44), 17 * s) for j in range(3)] if q > .1 else None
def vespa(im, x, y, s=1.0, t=0.0): z = math.sin(t * 34); [ell(im, (x + d * 12 * s, y - 22 * s), 10 * s, 24 * s * (.7 + .3 * abs(z)), (230, 236, 244), 26 * d) for d in (-1, 1)]; ell(im, (x, y), 30 * s, 15 * s, (246, 186, 50)); [line(im, (x + a * s, y - 13 * s), (x + a * s, y + 13 * s), INK, 6 * s) for a in (-10, 4, 16)]; circ(im, (x - 30 * s, y - 2 * s), 11 * s, INK)
def niede(im, x, y, s=1.0, t=0.0): avatar(im, x, y, 150 * s, 'NG', (150, 70, 50))
def fusca(im, x, y, s=1.0, c=(110, 170, 190), t=0.0): b = 3 * math.sin(t * 16) * s; poly(im, [(x - 150 * s, y - 40 * s + b), (x - 140 * s, y - 84 * s + b), (x - 84 * s, y - 100 * s + b), (x - 48 * s, y - 154 * s + b), (x + 26 * s, y - 162 * s + b), (x + 70 * s, y - 106 * s + b), (x + 134 * s, y - 92 * s + b), (x + 152 * s, y - 40 * s + b)], c); poly(im, [(x - 66 * s, y - 104 * s + b), (x - 38 * s, y - 142 * s + b), (x - 6 * s, y - 146 * s + b), (x - 6 * s, y - 104 * s + b)], (214, 234, 240)); poly(im, [(x + 6 * s, y - 104 * s + b), (x + 6 * s, y - 146 * s + b), (x + 22 * s, y - 146 * s + b), (x + 52 * s, y - 104 * s + b)], (214, 234, 240)); [(circ(im, (x + a * s, y - 34 * s), 40 * s, mix(c, INK, .2)), circ(im, (x + a * s, y - 30 * s), 31 * s, INK), circ(im, (x + a * s, y - 30 * s), 14 * s, SILVER)) for a in (-92, 92)]; circ(im, (x + 142 * s, y - 74 * s + b), 11 * s, YELLOW)
def piram(im, x, y, s=1.0): poly(im, [(x - 210 * s, y), (x, y - 270 * s), (x + 210 * s, y)], (232, 192, 116)); poly(im, [(x, y - 270 * s), (x + 210 * s, y), (x + 54 * s, y)], (196, 152, 84)); [line(im, (x - 210 * s + 40 * k * s, y - 51 * k * s), (x + 54 * s - 10 * k * s, y - 51 * k * s), (206, 164, 94), 3 * s) for k in range(1, 5)]

# ---------------- objetos novos (Ourives trabalhando / Egito Antigo; desenhos originais) ----------------
GESSO = (240, 219, 176); OCV = (178, 68, 44); OCA_ = (226, 172, 66); AZE = (36, 98, 166); TURQ = (58, 172, 160); PRET = (34, 28, 32); PELE = (172, 92, 58); PELE2 = (150, 76, 46); LINHO = (250, 246, 234); MADC = (206, 156, 96); MADE = (112, 66, 40)
@lru_cache(4)
def _gesso(w, h, sd=1):
    r = np.random.RandomState(sd); n = cv2.resize(r.uniform(-1, 1, (max(2, h // 60), max(2, w // 60), 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)[..., None]; g = np.clip(np.array(GESSO, np.float32) + n * 8 + r.uniform(-2.5, 2.5, (h, w, 1)), 0, 255).astype(np.uint8).copy()
    for _ in range(w * h // 90000 + 2):
        p = [(r.uniform(0, w), r.uniform(0, h))]
        for _ in range(6): p.append((p[-1][0] + r.uniform(-46, 46), p[-1][1] + r.uniform(8, 40)))
        pline(g, p, (212, 188, 144), 2)
    return g
def friso(im, x0, x1, y, h=20, cs=(AZE, OCA_, TURQ, OCV)):
    rrect(im, x0, y, x1, y + h, 0, PRET); n = max(1, int((x1 - x0) / 46)); w = (x1 - x0) / n
    for k in range(n): rrect(im, x0 + k * w + 3, y + 3, x0 + (k + 1) * w - 3, y + h - 3, 0, cs[k % len(cs)])
def mural(im, x0=90, y0=240, x1=1830, y1=840, chao=26, regs=1, sd=1):
    """parede de gesso com friso colorido em cima e linha de chão; regs = quantas faixas (registros). Devolve o y do chão de cada faixa"""
    x0, y0, x1, y1 = map(int, (x0, y0, x1, y1)); im[y0:y1, x0:x1] = _gesso(x1 - x0, y1 - y0, sd); friso(im, x0, x1, y0, 22); hh = (y1 - y0 - 22) / regs; ys = [y0 + 22 + hh * (k + 1) - (chao if k == regs - 1 else 8) for k in range(regs)]
    [line(im, (x0, y), (x1, y), PRET, 5) for y in ys]; bgfill_(im, OCV, ys[-1] + 3, y1, x0, x1); return ys
def _rosto(im, f, s, k, wig, fala=0.0, bl=1, band=None):
    g = lambda a, b: f(a * 1.0, b)
    circ(im, g(0, 0), 28 * s, k); poly(im, [g(6, -28), g(24, -17), g(26, -7), g(39, 5), g(29, 10), g(32, 15 - 2 * fala), g(28, 18 + 3 * fala), g(26, 28), g(12, 33), g(-8, 28), g(-16, 10)], k)
    if fala > .3: line(im, g(20, 17), g(31, 17), mix(k, INK, .6), 4 * s)
    else: line(im, g(20, 17), g(30, 17), mix(k, INK, .5), 3 * s)
    if wig == 'peruca': poly(im, [g(18, -22), g(8, -34), g(-10, -36), g(-27, -26), g(-36, -6), g(-40, 26), g(-38, 40), g(-8, 40), g(-6, 8), g(2, -8)], PRET); [line(im, g(-34 + 9 * j, 38), g(-24 + 9 * j, -24), (74, 62, 66), 2 * s) for j in range(3)]
    elif wig == 'chefe': poly(im, [g(20, -22), g(10, -38), g(-12, -41), g(-33, -28), g(-43, 0), g(-46, 34), g(-42, 52), g(-4, 48), g(-4, 10), g(4, -10)], PRET); [circ(im, g(-38 + 9 * (j % 4) + 4 * (j // 4 % 2), 42 - 13 * (j // 4)), 3.2 * s, (84, 70, 72)) for j in range(24)]; line(im, g(-38, -14), g(22, -22), OCA_, 6 * s)
    elif wig == 'curto': poly(im, [g(20, -22), g(6, -33), g(-12, -33), g(-28, -20), g(-32, 4), g(-22, 14), g(-10, 6), g(-4, -10)], PRET)
    elif wig == 'mulher': poly(im, [g(20, -22), g(8, -38), g(-14, -40), g(-36, -26), g(-46, 10), g(-48, 80), g(-6, 80), g(-4, 10), g(4, -10)], PRET); line(im, g(-38, -14), g(22, -22), OCA_, 6 * s)
    ey = g(13, -5); circ(im, ey, .5, k)
    poly(im, [g(2, -4), g(8, -11 * bl - 1), g(16, -11 * bl - 1), g(23, -4), g(15, 1), g(7, 1)], WHITE); circ(im, g(13, -5), 5.2 * s * max(.35, bl), PRET); pline(im, [g(23, -4), g(16, -12), g(8, -12), g(-9, -3)], PRET, 3.4 * s); line(im, g(3, -20), g(22, -19), PRET, 3.4 * s); ell(im, g(-6, 6), 5 * s, 8 * s, mix(k, INK, .22)) if wig in ('careca',) else None
def _braco(im, a, b, s, k, d, sag=20):
    m = ((a[0] + b[0]) / 2 - d * 5 * s, (a[1] + b[1]) / 2 + sag * s); pline(im, [a, m, b], mix(k, INK, .35), 24 * s); pline(im, [a, m, b], k, 19 * s); circ(im, m, 9.5 * s, k); circ(im, b, 12 * s, k)
def egip(im, x, y, s=1.0, pose='pe', maos=((60, -40), (50, -10)), d=1, t=0.0, wig='peruca', c=None, k=None, colarl=False, fala=0.0, tunica=False, passo=0.0, sag=(20, 20)):
    """figura egípcia original (cabeça e pernas de perfil, olho e ombros de frente). Pés em y. pose: pe | banco | joelho | chao | mulher
    maos: duas mãos em coordenadas do corpo, contadas a partir do quadril (x para a frente, y para cima negativo). Devolve as duas mãos e a boca na tela"""
    k = k or PELE; c = c or LINHO; hb = {'pe': -132, 'banco': -92, 'joelho': -40, 'chao': -26, 'mulher': -132}[pose]; f = lambda a, b: (x + d * a * s, y + b * s); g = lambda a, b: f(a, hb + b); dk = mix(k, INK, .16); z = passo * 9 * math.sin(t * 6)
    pe = lambda a, b=0, q=k: poly(im, [f(a - 11, b - 12), f(a + 10, b - 16), f(a + 36, b - 5), f(a + 38, b), f(a - 13, b)], q)
    if pose == 'pe': pline(im, [f(-8, hb), f(-26 - z, 0 - 8)], dk, 23 * s); pe(-26 - z, 0, dk); pline(im, [f(10, hb), f(30 + z, -8)], k, 23 * s); pe(30 + z)
    elif pose == 'banco': pline(im, [f(0, hb + 2), f(62, hb + 6), f(64, -8)], k, 24 * s); pe(64)
    elif pose == 'joelho': pline(im, [f(0, hb + 8), f(64, -14)], k, 26 * s); pline(im, [f(62, -11), f(-26, -10)], dk, 19 * s); poly(im, [f(-22, -20), f(-44, -2), f(-14, 0)], dk)
    elif pose == 'chao': pline(im, [f(0, hb + 8), f(54, hb - 52), f(66, -8)], k, 23 * s); pe(66)
    if pose == 'mulher': poly(im, [g(-34, -58), g(34, -58), g(26, 0), f(34, -12), f(-26, -12), g(-26, 0)], c); pe(-12, 0, dk); pe(14); line(im, g(-30, -98), g(-22, -56), c, 9 * s); line(im, g(28, -98), g(22, -56), c, 9 * s)
    # braço de trás, tronco, saiote, braço da frente
    A, B = g(38, -96), g(-38, -96); h1, h2 = g(*maos[0]), g(*maos[1]); _braco(im, A, h1, s, dk, d, sag[0])
    poly(im, [g(-46, -106), g(46, -106), g(50, -92), g(25, -26), g(24, 6), g(-24, 6), g(-25, -26), g(-50, -92)], c if tunica else k); rrect(im, min(g(-10, 0)[0], g(10, 0)[0]), g(0, -124)[1], max(g(-10, 0)[0], g(10, 0)[0]), g(0, -98)[1], 4 * s, dk)
    if pose == 'mulher': poly(im, [g(-34, -62), g(34, -62), g(25, -20), g(26, 8), g(-26, 8), g(-25, -20)], c)
    if pose == 'pe': poly(im, [g(-25, -8), g(25, -8), g(46, 66), g(-33, 60)], c); [line(im, g(16 - 6 * j, -4), g(40 - 17 * j, 62), mix(c, BROWN, .28), 2.5 * s) for j in range(4)]; line(im, g(-25, -6), g(25, -6), mix(c, BROWN, .4), 6 * s)
    elif pose == 'banco': poly(im, [g(-26, -10), g(26, -12), g(72, -10), g(74, 20), g(-28, 24)], c); [line(im, g(4 + 14 * j, -8), g(2 + 15 * j, 20), mix(c, BROWN, .28), 2.5 * s) for j in range(5)]; line(im, g(-25, -8), g(26, -10), mix(c, BROWN, .4), 6 * s)
    elif pose == 'joelho': poly(im, [g(-26, -8), g(26, -10), g(66, 12), g(60, 32), g(-30, 26)], c); [line(im, g(6 + 13 * j, -4 + 3 * j), g(2 + 13 * j, 24), mix(c, BROWN, .28), 2.5 * s) for j in range(4)]; line(im, g(-25, -6), g(26, -8), mix(c, BROWN, .4), 6 * s)
    elif pose == 'chao': poly(im, [g(-26, -8), g(22, -12), g(46, -50), g(62, -34), g(34, 22), g(-30, 24)], c); line(im, g(-25, -6), g(22, -10), mix(c, BROWN, .4), 6 * s)
    if colarl: poly(im, [g(44 * math.cos(a), -106 + 34 * math.sin(a)) for a in np.linspace(0, math.pi, 16)], AZE); [pline(im, [g(q * math.cos(a), -106 + q * .77 * math.sin(a)) for a in np.linspace(0, math.pi, 16)], cc, 6 * s) for q, cc in ((41, OCA_), (30, TURQ), (20, OCV))]
    _braco(im, B, h2, s, k, d, sag[1]); bl = 1 if (t + x * .01) % 4.1 > .13 else .15
    _rosto(im, lambda a, b: g(4 + a, -148 + b), s, k, wig, fala, bl); return h1, h2, g(40, -132)
def banco_(im, x, y, s=1.0, h=88, c=MADC): rrect(im, x - 44 * s, y - h * s, x + 44 * s, y - (h - 14) * s, 3, c); [poly(im, [(x + a * s, y - (h - 14) * s), (x + (a + 11) * s, y - (h - 14) * s), (x + (a * 1.12 + 11) * s, y), (x + a * 1.12 * s, y)], mix(c, INK, .2)) for a in (-40, 28)]; line(im, (x - 36 * s, y - 34 * s), (x + 36 * s, y - 34 * s), mix(c, INK, .2), 6 * s)
def trono_(im, x, y, s=1.0, d=1, c=WHITE): f = lambda a, b: (x + d * a * s, y + b * s); poly(im, [f(-46, -88), f(44, -88), f(44, -70), f(-46, -70)], c); pline(im, [f(-40, -80), f(-58, -178)], c, 13 * s); [pline(im, [f(a, -74), f(a + 4, -34), f(a, -4)], c, 12 * s) or rrect(im, f(a, 0)[0] - 10 * s, y - 10 * s, f(a, 0)[0] + 10 * s, y, 3, OCA_) for a in (-38, 36)]; pline(im, [f(-46, -88), f(44, -88), f(44, -70), f(-46, -70), f(-46, -88)], PRET, 3 * s)
def lotus(im, x, y, s=1.0, a=0, haste=90):
    g = lambda p, q: xf([(p, q)], x, y, s, a)[0]; pline(im, [g(0, 0), g(0, haste)], TURQ, 7 * s)
    for e, c in ((-52, AZE), (52, AZE), (-28, (120, 176, 226)), (28, (120, 176, 226)), (0, WHITE)): poly(im, [xf([p], *g(0, 0), s, a + e)[0] for p in ((0, 6), (-15, -26), (0, -66), (15, -26))], c)
    poly(im, [g(-22, -4), g(22, -4), g(8, 16), g(-8, 16)], TURQ)
def chefe_(im, x, y, s=1.0, d=1, t=0.0, fala=0.0): trono_(im, x, y, s, d); h1, h2, b = egip(im, x, y, s, 'banco', ((86, -84), (66, -120 + 4 * math.sin(t * 2))), d, t, 'chefe', LINHO, PELE, True, fala, True); lotus(im, h2[0] + d * 8 * s, h2[1] - 30 * s, .62 * s, 14 * d, 60)
def maat(im, x, y, s=1.0):
    """Maat sentada, com a pluma na cabeça (y = base)"""
    rrect(im, x - 26 * s, y - 8 * s, x + 26 * s, y, 1, OCA_); poly(im, [(x - 20 * s, y - 8 * s), (x - 16 * s, y - 46 * s), (x + 4 * s, y - 50 * s), (x + 20 * s, y - 34 * s), (x + 24 * s, y - 8 * s)], OCV); circ(im, (x + 1 * s, y - 62 * s), 13 * s, OCA_); poly(im, [(x + 10 * s, y - 70 * s), (x - 2 * s, y - 78 * s), (x - 15 * s, y - 68 * s), (x - 16 * s, y - 42 * s), (x - 4 * s, y - 46 * s)], PRET); circ(im, (x + 6 * s, y - 63 * s), 2.4 * s, PRET); pluma(im, x - 1 * s, y - 74 * s, .62 * s)
def pluma(im, x, y, s=1.0, a=0): f = lambda p: xf(p, x, y, s, a); poly(im, f([(-6, 0), (-22, -50), (-22, -96), (-6, -124), (16, -130), (30, -112), (26, -92), (20, -60), (8, 0)]), WHITE); line(im, *f([(0, 6), (4, -116)]), AZE, 5 * s); [line(im, *f([(2, -20 - 16 * j), (20, -30 - 16 * j)]), TURQ, 3 * s) for j in range(5)]
def touro_(im, x, y, s=1.0, c=(150, 96, 62)): poly(im, [(x - 34 * s, y - 60 * s), (x + 34 * s, y - 60 * s), (x + 20 * s, y - 8 * s), (x + 12 * s, y), (x - 12 * s, y), (x - 20 * s, y - 8 * s)], c); [pline(im, [(x + e * 26 * s, y - 60 * s), (x + e * 50 * s, y - 72 * s), (x + e * 46 * s, y - 100 * s)], LINHO, 9 * s) for e in (-1, 1)]; [ell(im, (x + e * 42 * s, y - 50 * s), 15 * s, 8 * s, mix(c, INK, .2), 20 * e) for e in (-1, 1)]; [circ(im, (x + e * 16 * s, y - 40 * s), 5 * s, PRET) for e in (-1, 1)]; [circ(im, (x + e * 7 * s, y - 9 * s), 3 * s, PRET) for e in (-1, 1)]
def anel_(im, x, y, r, c=GOLD): ell(im, (x, y), r, r * .5, mix(c, INK, .3)); ell(im, (x, y - r * .16), r, r * .5, c); ell(im, (x, y - r * .16), r * .56, r * .24, mix(c, INK, .5))
def aneis_(im, x, y, s=1.0, n=4): [anel_(im, x + (e * 30) * s, y - (8 + 15 * k) * s, 27 * s) for e in (-1, 1) for k in range(n)]
def balanca_(im, x, y, s=1.0, a=0.0, dir_='touro', esq='anel', mt=True, n=3):
    """balança egípcia (pé em y): esquerda = ouro, direita = peso; a = inclinação em graus"""
    rrect(im, x - 60 * s, y - 14 * s, x + 60 * s, y, 3, MADE); rrect(im, x - 9 * s, y - 330 * s, x + 9 * s, y - 10 * s, 3, MADC); L, R = xf([(-150, 0), (150, 0)], x, y - 300 * s, s, a); line(im, L, R, PRET, 15 * s); line(im, L, R, OCA_, 10 * s); circ(im, (x, y - 300 * s), 12 * s, OCV)
    for p, q in ((L, esq), (R, dir_)):
        b = (p[0], p[1] + 150 * s); [line(im, p, (b[0] + e * 62 * s, b[1]), PRET, 3 * s) for e in (-1, 1)]
        if q == 'anel': aneis_(im, b[0], b[1] - 2 * s, .82 * s, n)
        elif q == 'touro': touro_(im, b[0], b[1], .78 * s)
        elif q == 'coracao': poly(im, [(b[0] - 24 * s, b[1] - 62 * s), (b[0] + 24 * s, b[1] - 62 * s), (b[0] + 34 * s, b[1] - 40 * s), (b[0], b[1]), (b[0] - 34 * s, b[1] - 40 * s)], OCV); rrect(im, b[0] - 12 * s, b[1] - 76 * s, b[0] + 12 * s, b[1] - 60 * s, 2, OCV)
        elif q == 'pluma': pluma(im, b[0], b[1], .62 * s)
        poly(im, [(b[0] + 66 * s * math.cos(z), b[1] + 26 * s * math.sin(z)) for z in np.linspace(0, math.pi, 14)], OCA_); line(im, (b[0] - 66 * s, b[1]), (b[0] + 66 * s, b[1]), PRET, 3 * s)
    line(im, (x + 22 * s, y - 296 * s), (x + 22 * s, y - 190 * s), PRET, 2.5 * s); poly(im, [(x + 22 * s, y - 196 * s), (x + 14 * s, y - 178 * s), (x + 22 * s, y - 164 * s), (x + 30 * s, y - 178 * s)], OCV)
    if mt: maat(im, x, y - 328 * s, 1.0 * s)
def usekh(im, x, y, s=1.0, q=1.0, base=None):
    """colar largo de contas (nosso desenho)"""
    if base: ell(im, (x, y + 96 * s), 150 * s, 26 * s, base)
    for r, c in ((148, OCA_), (130, AZE), (110, TURQ), (90, OCV), (70, OCA_)):
        n = int(r / 5.2); A = np.linspace(-.12, math.pi + .12, n); [circ(im, (x + r * s * math.cos(a), y + r * s * .78 * math.sin(a)), 9.5 * s, c) for j, a in enumerate(A) if j < q * n]
    if q > .97: [circ(im, (x + 170 * s * math.cos(a), y + 133 * s * math.sin(a)), 8 * s, OCA_) for a in np.linspace(.05, math.pi - .05, 21)]; [poly(im, [(x + e * 62 * s, y - 24 * s), (x + e * 156 * s, y - 24 * s), (x + e * 150 * s, y + 2 * s), (x + e * 62 * s, y + 2 * s)], GOLD) for e in (-1, 1)]
def pulseira(im, x, y, s=1.0): ell(im, (x, y), 46 * s, 30 * s, GOLD); ell(im, (x, y), 28 * s, 15 * s, mix(GOLD, INK, .55)); [circ(im, (x + 38 * s * math.cos(a), y + 23 * s * math.sin(a)), 6 * s, c) for a, c in zip(np.linspace(.3, 2.84, 5), (AZE, OCV, TURQ, OCV, AZE))]
def vaso_(im, x, y, s=1.0, c=GOLD, brilho=0.0, k=0):
    """vaso de libação dourado (base em y)"""
    P_ = [(-24, 0), (-36, -44), (-48, -96), (-44, -128), (-22, -150), (-15, -190), (-30, -206)] if k == 0 else [(-30, 0), (-58, -40), (-60, -78), (-34, -104), (-24, -126), (-34, -136)]; h = [(x + a * s, y + b * s) for a, b in P_]; poly(im, h + [(2 * x - p[0], p[1]) for p in h[::-1]], c); poly(im, [(x + (x - p[0]) * .25, p[1]) for p in h] + [(2 * x - p[0], p[1]) for p in h[::-1]], mix(c, BROWN, .3)); pline(im, [(p[0] + 13 * s, p[1]) for p in h[1:4]], mix(c, WHITE, .75), 7 * s)
    if k == 0: pline(im, [(x + 38 * s, y - 128 * s), (x + 74 * s, y - 150 * s), (x + 82 * s, y - 180 * s)], c, 11 * s)
    if brilho > 0: [estrela4(im, x + a * s, y + b * s, 30 * s * brilho * (.6 + .4 * math.sin(brilho * 9 + a))) for a, b in ((-40, -140), (34, -60), (20, -196))]
def estrela4(im, x, y, r, c=WHITE): poly(im, [(x + (r if j % 2 == 0 else r * .22) * math.cos(j * math.pi / 4), y + (r if j % 2 == 0 else r * .22) * math.sin(j * math.pi / 4)) for j in range(8)], c) if r > 1 else None
def esfinge_(im, x, y, s=1.0, c=GOLD, d=1, asa=1.0):
    f = lambda a, b: (x + d * a * s, y + b * s); dk = mix(c, BROWN, .4); rrect(im, x - 130 * s, y - 14 * s, x + 130 * s, y, 2, AZE); poly(im, [f(-110, -14), f(-116, -60), f(-86, -86), f(20, -86), f(52, -110), f(66, -60), f(60, -34), f(124, -34), f(126, -14)], c); pline(im, [f(-108, -40), f(-140, -64), f(-128, -100)], c, 9 * s); arc(im, f(-78, -42), 34 * s, 30 * s, 180, 320, dk, 5 * s)
    if asa > .03: [poly(im, [f(0, -70), f(-20 - 26 * j, -80 - (92 - 13 * j) * asa), f(-44 - 26 * j, -72 - (82 - 14 * j) * asa)], (AZE, TURQ, OCV, OCA_)[j]) for j in range(4)]
    circ(im, f(56, -130), 25 * s, c); poly(im, [f(74, -150), f(56, -164), f(32, -154), f(20, -92), f(46, -92), f(50, -124)], AZE); [line(im, f(26 + 3 * j, -100 - 14 * j), f(50, -104 - 13 * j), OCA_, 4 * s) for j in range(4)]; circ(im, f(67, -132), 4 * s, PRET); line(im, f(66, -106), f(74, -92), AZE, 8 * s)
def chama_(im, x, y, s=1.0, t=0.0, q=1.0): [poly(im, [(x - w * s, y), (x - w * .8 * s, y - h * .4 * s * q), (x + 8 * math.sin(t * 9 + h) * s, y - h * s * q * (1 + .08 * math.sin(t * 13 + h))), (x + w * .8 * s, y - h * .4 * s * q), (x + w * s, y)], c) for w, h, c in ((40, 120, (236, 84, 40)), (27, 88, (250, 150, 48)), (15, 54, (255, 226, 120)))]
def forno_(im, x, y, s=1.0, t=0.0, q=1.0): chama_(im, x, y - 60 * s, s, t, q); poly(im, [(x - 62 * s, y - 72 * s), (x + 62 * s, y - 72 * s), (x + 46 * s, y - 26 * s), (x + 24 * s, y - 18 * s), (x + 34 * s, y), (x - 34 * s, y), (x - 24 * s, y - 18 * s), (x - 46 * s, y - 26 * s)], (150, 74, 48)); [circ(im, (x + (-42 + 21 * j) * s, y - 74 * s), 12 * s, mix((255, 120, 40), PRET, .35 + .35 * math.sin(t * 5 + j * 2))) for j in range(5)]
def soprador(im, x, y, s=1.0, d=1, t=0.0, q=1.0, wig='careca', forno=True):
    """ourives no banco: canudo na boca e pinça; o forno fica à frente"""
    banco_(im, x, y, s); forno_(im, x + d * 192 * s, y, s, t, .7 + .5 * q * (.6 + .4 * math.sin(t * 4))) if forno else None; b = (x + d * 44 * s, y - 224 * s); e = (x + d * 170 * s, y - 96 * s); h = egip(im, x, y, s, 'banco', ((82, -88), (96, -16)), d, t, wig); line(im, h[2], e, (176, 140, 84), 9 * s); circ(im, h[0], 11 * s, PELE); pline(im, [h[1], (h[1][0] + d * 64 * s, h[1][1] + 6 * s)], PRET, 5 * s); pline(im, [h[1], (h[1][0] + d * 64 * s, h[1][1] + 16 * s)], PRET, 5 * s); circ(im, (h[1][0] + d * 68 * s, h[1][1] + 10 * s), 10 * s, (255, 190, 70))
    if q > .05: [circ(im, lp2(h[2], e, (t * 1.6 + j / 4) % 1), 5 * s, CYAN) for j in range(4)]
def foles_(im, x, y, s=1.0, t=0.0):
    """dois foles de pele e o artesão que pisa neles"""
    z = math.sin(t * 5)
    for e, q in ((-1, .5 + .5 * z), (1, .5 - .5 * z)): ell(im, (x + e * 46 * s, y - (16 + 14 * q) * s), 46 * s, (16 + 14 * q) * s, (124, 78, 52)); ell(im, (x + e * 46 * s, y - (28 + 26 * q) * s), 36 * s, 9 * s, (150, 100, 68)); line(im, (x + e * 46 * s, y - (28 + 26 * q) * s), (x + e * 40 * s, y - 200 * s), (120, 96, 60), 4 * s)
    egip(im, x, y - 34 * s, s, 'pe', ((40, -26), (-40, -26)), 1, t, 'careca', None, PELE2)
def broca3(im, x, y, s=1.0, t=0.0, d=1):
    """furador de contas: arco com a corda em volta de três brocas; h = corpo"""
    z = 26 * math.sin(t * 5.5); bx = x + d * 150 * s; rrect(im, bx - 74 * s, y - 62 * s, bx + 74 * s, y - 48 * s, 2, MADC); [rrect(im, bx + a * s, y - 48 * s, bx + (a + 12) * s, y, 1, MADE) for a in (-66, 54)]; [circ(im, (bx + (-34 + 34 * j) * s, y - 68 * s), 10 * s, (TURQ, OCV, AZE)[j]) for j in range(3)]; [(line(im, (bx + (-34 + 34 * j) * s, y - 76 * s), (bx + (-34 + 34 * j) * s, y - 176 * s), PRET, 7 * s), circ(im, (bx + (-34 + 34 * j) * s, y - 176 * s), 8 * s, OCA_)) for j in range(3)]
    a, b = (bx - (96 - z) * s, y - 122 * s), (bx + (96 + z) * s, y - 122 * s); line(im, a, b, LINHO, 4 * s); pline(im, [a, (a[0] + 40 * s, y - 158 * s + 0), ((a[0] + b[0]) / 2, y - 172 * s), (b[0] - 40 * s, y - 158 * s), b], MADE, 9 * s)
    banco_(im, x, y, s); hb = -92; egip(im, x, y, s, 'banco', (((bx - x) * d / s - 6, -86), ((a[0] - x) * d / s + 0, -122 + 92)), d, t, 'peruca')
def contas_fio(im, x0, x1, y, s=1.0, q=1.0, sag=60, r=13, cs=(AZE, OCA_, TURQ, OCV)):
    n = int((x1 - x0) / (r * 2.3 * s)); p = [(lerp(x0, x1, j / n), y + sag * s * 4 * (j / n) * (1 - j / n)) for j in range(n + 1)]; pline(im, p, MADE, 3 * s); [ball(im, a, r * s, cs[j % len(cs)]) for j, a in enumerate(p) if j <= q * n]
def cartucho_(im, x, y, s=1.0, c=GOLD, fn=None, w=62, h=120): rrect(im, x - w * s, y - h * s, x + w * s, y + h * s, w * s, mix(c, INK, .1)); rrect(im, x - (w - 11) * s, y - (h - 11) * s, x + (w - 11) * s, y + (h - 11) * s, (w - 11) * s, (250, 232, 180)); rrect(im, x - w * s, y + (h + 2) * s, x + w * s, y + (h + 16) * s, 4, c); fn(im) if fn else [circ(im, (x, y - 62 * s), 21 * s, OCV), poly(im, [(x - 26 * s, y - 8 * s), (x + 26 * s, y - 8 * s), (x + 20 * s, y + 16 * s), (x - 20 * s, y + 16 * s)], AZE), pline(im, [(x - 30 * s, y + 46 * s), (x - 15 * s, y + 34 * s), (x, y + 46 * s), (x + 15 * s, y + 34 * s), (x + 30 * s, y + 46 * s)], TURQ, 8 * s), ell(im, (x, y + 76 * s), 20 * s, 9 * s, PRET)]
def djed(im, x, y, s=1.0, c=OCA_, barras=4, ct=AZE):
    """pilar djed (base em y)"""
    rrect(im, x - 44 * s, y - 16 * s, x + 44 * s, y, 2, c); poly(im, [(x - 30 * s, y - 16 * s), (x - 20 * s, y - 130 * s), (x + 20 * s, y - 130 * s), (x + 30 * s, y - 16 * s)], c); [line(im, (x - 22 * s, y - (112 - 12 * j) * s), (x + 22 * s, y - (112 - 12 * j) * s), ct, 5 * s) for j in range(3)]; rrect(im, x - 18 * s, y - 226 * s, x + 18 * s, y - 126 * s, 2, c)
    for j in range(4):
        if j < barras: rrect(im, x - 58 * s, y - (148 + 24 * j) * s, x + 58 * s, y - (134 + 24 * j) * s, 5 * s, c); rrect(im, x - 58 * s, y - (148 + 24 * j) * s, x + 58 * s, y - (134 + 24 * j) * s, 5 * s, ct, 3 * s)
def tyet(im, x, y, s=1.0, c=OCV):
    """nó de Ísis (base em y)"""
    pline(im, [(x + 34 * s * math.cos(a), y - 184 * s + 46 * s * math.sin(a)) for a in np.linspace(math.pi * .62, math.pi * 2.38, 24)], c, 19 * s); rrect(im, x - 30 * s, y - 150 * s, x + 30 * s, y - 122 * s, 9 * s, c); poly(im, [(x - 16 * s, y - 124 * s), (x + 16 * s, y - 124 * s), (x + 26 * s, y), (x - 26 * s, y)], c); [pline(im, [(x + e * 24 * s, y - 136 * s), (x + e * 58 * s, y - 128 * s), (x + e * 56 * s, y - 44 * s)], c, 17 * s) for e in (-1, 1)]; [line(im, (x - 28 * s, y - (130 + 10 * j) * s), (x + 28 * s, y - (130 + 10 * j) * s), mix(c, INK, .35), 3 * s) for j in range(2)]
def capela_(im, x, y, s=1.0, q=1.0):
    """armação de madeira do funeral, com djeds e nós de Ísis; q = quanto já está montada"""
    rrect(im, x - 210 * s, y - 22 * s, x + 210 * s, y, 3, MADE); [rrect(im, x + a * s, y - 330 * s, x + (a + 20) * s, y - 22 * s, 2, MADC) for a in (-204, 184)]; poly(im, [(x - 232 * s, y - 330 * s), (x + 232 * s, y - 330 * s), (x + 232 * s, y - 352 * s)] + [(x + 226 * s - 440 * s * v, y - (352 + 52 * math.sin(min(1, v * 1.25 + .2) * 1.57)) * s) for v in np.linspace(0, 1, 14)] + [(x - 232 * s, y - 352 * s)], OCA_)
    if q > .1: [(djed if (j + r) % 2 == 0 else tyet)(im, x + (-150 + 75 * j) * s, y - (34 + 146 * r) * s, .56 * s, OCA_ if (j + r) % 2 == 0 else OCV) for r in range(2) for j in range(5) if (r * 5 + j) / 10 < q]; rrect(im, x - 184 * s, y - 180 * s, x + 184 * s, y - 168 * s, 1, MADE)
def serrador(im, x, y, s=1.0, d=1, t=0.0):
    z = 14 * math.sin(t * 6); px = x + d * 118 * s; rrect(im, px - 34 * s, y - 262 * s, px - 16 * s, y, 2, MADE); poly(im, [(px - 12 * s, y - 280 * s), (px + 22 * s, y - 280 * s), (px + 22 * s, y), (px - 12 * s, y)], (92, 54, 36)); [line(im, (px - 38 * s, y - (110 + 9 * j) * s), (px + 26 * s, y - (110 + 9 * j) * s), LINHO, 5 * s) for j in range(3)]; line(im, (px + 5 * s, y - 280 * s), (px + 5 * s, y - (196 - z) * s), GESSO, 5 * s); a = (px - d * 46 * s, y - (150 - z) * s); poly(im, [a, (px + d * 44 * s, y - (222 - z) * s), (px + d * 40 * s, y - (196 - z) * s)], SILVER); egip(im, x, y, s, 'pe', ((66, -20 + z), (62, -8 + z)), d, t, 'careca'); line(im, (x + d * 60 * s, y - (150 - z) * s), a, MADE, 11 * s)
def enxo(im, x, y, s=1.0, d=1, t=0.0, peca='tyet', wig='peruca'):
    """carpinteiro no banco talhando um djed ou um nó com a enxó"""
    z = max(0, math.sin(t * 5)); banco_(im, x, y, s); bx = x + d * 116 * s; rrect(im, bx - 40 * s, y - 30 * s, bx + 40 * s, y, 3, MADE); (tyet if peca == 'tyet' else djed)(im, bx, y - 30 * s, .62 * s, PRET if peca == 'tyet' else MADC); h = egip(im, x, y, s, 'banco', ((92, -44), (58, -104 - 34 * z)), d, t, wig); g = (h[1][0] + d * 46 * s, h[1][1] + (26 - 26 * z) * s); line(im, h[1], g, MADC, 9 * s); line(im, g, (g[0] - d * 2 * s, g[1] + 30 * s), (190, 116, 70), 11 * s)
def oferece(im, x, y, s=1.0, d=1, t=0.0, item='colar', wig='curto', passo=1.0):
    h = egip(im, x, y, s, 'pe', ((92, -76), (80, -70)), d, t, wig, passo=passo); cx = x + d * 104 * s; cy = y - 214 * s; rrect(im, cx - 56 * s, cy, cx + 56 * s, cy + 13 * s, 4, OCA_)
    if item == 'colar': usekh(im, cx, cy - 58 * s, .33 * s)
    elif item == 'pulseira': [pulseira(im, cx + (-32 + 32 * j) * s, cy - (14 + 16 * (j == 1)) * s, .46 * s) for j in (0, 2, 1)]
    elif item == 'pano': rrect(im, cx - 44 * s, cy - 40 * s, cx + 44 * s, cy, 4, WHITE); djed(im, cx - 18 * s, cy - 40 * s, .28 * s); tyet(im, cx + 22 * s, cy - 40 * s, .28 * s)
    elif item == 'vaso': vaso_(im, cx, cy, .5 * s)
    circ(im, h[0], 11 * s, PELE)
def polidor(im, x, y, s=1.0, d=1, t=0.0, k=0, br=0.0):
    z = math.sin(t * 6); vx = x + d * 98 * s; vaso_(im, vx, y, .92 * s, GOLD, br, k); hb = -26; yy = (-96 + 22 * z) if k == 0 else (-62 + 12 * z); h = egip(im, x, y, s, 'chao', ((82, -118 if k == 0 else -84), (70, yy + 26)), d, t, 'curto' if k else 'careca', None, PELE2 if k else PELE); ell(im, h[1], 17 * s, 11 * s, (150, 150, 160))
def cinzela(im, x, y, s=1.0, d=1, t=0.0):
    z = max(0, math.sin(t * 7)); rrect(im, x + (94 if d > 0 else -254) * s, y - 96 * s, x + (254 if d > 0 else -94) * s, y - 82 * s, 2, MADC); [rrect(im, x + d * a * s - 7 * s, y - 82 * s, x + d * a * s + 7 * s, y, 1, MADE) for a in (106, 242)]; esfinge_(im, x + d * 176 * s, y - 96 * s, .62 * s, GOLD, -d); banco_(im, x, y, s); h = egip(im, x, y, s, 'banco', ((96, -72), (74, -112 - 26 * z)), d, t, 'peruca'); line(im, h[0], (h[0][0] + d * 34 * s, h[0][1] + 8 * s), SILVER, 7 * s); g = (h[1][0] + d * 18 * s, h[1][1] + (14 - 24 * z) * s); line(im, (h[1][0] - d * 10 * s, h[1][1] - 6 * s), g, MADE, 8 * s); rrect(im, g[0] - 12 * s, g[1] - 11 * s, g[0] + 12 * s, g[1] + 11 * s, 3, (130, 120, 120))
def pesador(im, x, y, s=1.0, t=0.0, a=0.0, mt=True):
    """ajoelhado diante da balança (balança à direita)"""
    balanca_(im, x + 250 * s, y, s, a, mt=mt); egip(im, x, y, s, 'joelho', ((116, -130), (124, -84)), 1, t, 'peruca')
def pintor_(im, x, y, s=1.0, d=1, t=0.0, c=OCV): z = 16 * math.sin(t * 3); h = egip(im, x, y, s, 'pe', ((62, -40), (96, -118 + z)), d, t, 'curto'); line(im, h[1], (h[1][0] + d * 40 * s, h[1][1] - 10 * s), MADC, 7 * s); circ(im, (h[1][0] + d * 42 * s, h[1][1] - 10 * s), 7 * s, c); rrect(im, h[0][0] - 30 * s, h[0][1] - 6 * s, h[0][0] + 30 * s, h[0][1] + 8 * s, 3, MADE); [circ(im, (h[0][0] + (-18 + 12 * j) * s, h[0][1] - 5 * s), 6 * s, (OCV, OCA_, AZE, PRET)[j]) for j in range(4)]
def mumia_(im, x, y, s=1.0): ell(im, (x, y - 30 * s), 200 * s, 30 * s, LINHO); circ(im, (x - 176 * s, y - 40 * s), 38 * s, LINHO); [line(im, (x + (-150 + 34 * j) * s, y - 57 * s + abs(j - 4) * 1.5 * s), (x + (-136 + 34 * j) * s, y - 3 * s - abs(j - 4) * 1.5 * s), (206, 190, 156), 4 * s) for j in range(10)]; poly(im, [(x - 214 * s, y - 40 * s), (x - 190 * s, y - 78 * s), (x - 140 * s, y - 72 * s), (x - 136 * s, y - 12 * s), (x - 170 * s, y - 8 * s)], OCA_); [line(im, (x - (150 + 12 * j) * s, y - 72 * s), (x - (148 + 10 * j) * s, y - 12 * s), AZE, 5 * s) for j in range(2)]
@lru_cache(4)
def _vale(k):
    im = grad_(*[((250, 196, 128), (252, 228, 178)), ((20, 26, 70), (92, 62, 104)), ((240, 134, 84), (252, 210, 140))][k]); r = np.random.RandomState(4); c = [(214, 160, 100), (84, 66, 92), (196, 116, 76)][k]
    poly(im, [(-20, 640), (200, 480), (420, 430), (700, 330), (960, 210), (1150, 330), (1420, 420), (1700, 460), (1960, 560), (1960, 1090), (-20, 1090)], c); poly(im, [(960, 210), (1150, 330), (1420, 420), (1700, 460), (1960, 560), (1960, 1090), (1060, 1090)], mix(c, INK, .12))
    for j in range(9): y = 470 + 38 * j; pline(im, [(x_, y + 12 * math.sin(x_ * .01 + j) + r.uniform(-4, 4)) for x_ in range(0, 1960, 60)], mix(c, INK, .14), 3)
    poly(im, [(-20, 700), (300, 640), (760, 670), (1200, 640), (1960, 690), (1960, 1090), (-20, 1090)], mix(c, WHITE, .14)); return im
def tumba_(im, x, y, s=1.0, luz=False, n=None): rrect(im, x - 66 * s, y - 128 * s, x + 66 * s, y, 1, (232, 196, 140)); rrect(im, x - 76 * s, y - 142 * s, x + 76 * s, y - 124 * s, 1, (246, 214, 160)); rrect(im, x - 34 * s, y - 100 * s, x + 34 * s, y, 1, (255, 196, 92) if luz else (52, 34, 34)); T(im, n, x, y - 158 * s, max(10, int(40 * s)), INK, 'anton') if n else None
def vale(im, t=0.0, k=0, tumbas=True, alvo=None):
    im[:] = _vale(k)
    if tumbas: [tumba_(im, x, y, z, k == 1 and j == 4, '181' if j == 4 and alvo else None) for j, (x, y, z) in enumerate(((250, 660, .7), (520, 620, .6), (1450, 610, .62), (1720, 660, .72), (960, 700, 1.15)))]
def nilo(im, y, t, h=60): bgfill_(im, (48, 120, 160), y, y + h); [pline(im, [(x, y + 14 + 14 * j + 4 * math.sin(x * .03 + t * 2 + j)) for x in range(0, W + 20, 20)], (110, 176, 200), 3) for j in range(max(1, int(h / 18)))]; bgfill_(im, (70, 130, 74), y - 14, y)
def bancada_(im, x, y, s=1.0, w=300): rrect(im, x - w * s, y - 90 * s, x + w * s, y - 68 * s, 4, MADC); [rrect(im, x + e * (w - 34) * s - 14 * s, y - 68 * s, x + e * (w - 34) * s + 14 * s, y, 2, MADE) for e in (-1, 1)]
def faraoh(im, x, y, s=1.0, t=0.0, d=1):
    """rei genérico: nemes listrado, barba e cajado"""
    h = egip(im, x, y, s, 'pe', ((56, -40), (34, -60)), d, t, 'careca', None, PELE, True); f = lambda a, b: (x + d * a * s, y + b * s); poly(im, [f(30, -300), f(10, -318), f(-22, -312), f(-46, -250), f(-52, -196), f(-22, -200), f(-10, -262), f(8, -290)], OCA_); [line(im, f(-46 + 4 * j, -208 - 15 * j), f(-18 + 3 * j, -212 - 15 * j), AZE, 6 * s) for j in range(6)]; line(im, f(20, -250), f(28, -222), AZE, 9 * s); line(im, (h[0][0], y), (h[0][0], y - 260 * s), OCA_, 8 * s); pline(im, [f(30, -300), f(42, -306), f(36, -322)], OCA_, 7 * s)
def furador(im, x, y, s=1.0, d=1, t=0.0, wig='curto'):
    """carpinteiro furando a peça com uma broca de mão (gira entre as palmas)"""
    banco_(im, x, y, s); bx = x + d * 116 * s; rrect(im, bx - 40 * s, y - 30 * s, bx + 40 * s, y, 3, MADE); rrect(im, bx - 34 * s, y - 92 * s, bx + 34 * s, y - 30 * s, 3, MADC); z = 5 * math.sin(t * 16); line(im, (bx, y - 88 * s), (bx, y - 218 * s), PRET, 8 * s); circ(im, (bx, y - 218 * s), 11 * s, OCA_); [circ(im, (bx + (14 + 9 * j) * s * (1 if (j + int(t * 8)) % 2 else -1), y - (96 + 5 * j) * s), 4 * s, (226, 186, 128)) for j in range(4)]; egip(im, x, y, s, 'banco', ((104 + z, -70), (106 - z, -88)), d, t, wig)
# ---------------- objetos novos (Laocoonte: mármore, serpentes, Troia, escavação; desenhos originais) ----------------
MAR_C = (232, 228, 220); MAR_S = (164, 164, 172); COBC = (62, 158, 104)
def spl(P_, n=14):
    """curva suave que passa por todos os pontos"""
    Q_ = [P_[0]] + list(P_) + [P_[-1]]; o = []
    for i in range(1, len(Q_) - 2):
        a, b, c, d = [np.array(z, float) for z in Q_[i - 1:i + 3]]
        for k in range(n): t = k / n; o.append(tuple(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)))
    return o + [tuple(P_[-1])]
def membro(im, pts, ws, c=MAR_C, sh=None, off=.26):
    """braço ou perna: cápsula que afina, com sombra de um lado"""
    sh = sh or mix(c, (70, 74, 100), .42)
    for col, k, o in ((sh, 1.0, 0), (c, .74, off)):
        for (a, b), (wa, wb) in zip(zip(pts, pts[1:]), zip(ws, ws[1:])):
            L_ = max(1, math.hypot(b[0] - a[0], b[1] - a[1])); nx, ny_ = -(b[1] - a[1]) / L_, (b[0] - a[0]) / L_; A = (a[0] - wa * o * .5, a[1] - wa * o * .3); B = (b[0] - wb * o * .5, b[1] - wb * o * .3)
            poly(im, [(A[0] + nx * wa * k / 2, A[1] + ny_ * wa * k / 2), (B[0] + nx * wb * k / 2, B[1] + ny_ * wb * k / 2), (B[0] - nx * wb * k / 2, B[1] - ny_ * wb * k / 2), (A[0] - nx * wa * k / 2, A[1] - ny_ * wa * k / 2)], col); circ(im, A, wa * k / 2, col); circ(im, B, wb * k / 2, col)
def cobrap(im, pts, w=30, q=1.0, c=COBC, t=0.0, cab=True, fina=True, amp=0, n=14):
    """serpente que corre por um caminho; q = quanto já apareceu"""
    S_ = spl(pts, n); N_ = len(S_); m = max(2, int(N_ * clamp(q)));
    if q <= .02: return
    if amp: S_ = [(p[0] + amp * math.sin(k * .33 - t * 3), p[1] + amp * .6 * math.cos(k * .29 - t * 3)) for k, p in enumerate(S_)]
    S_ = S_[:m]; W_ = [w * ((.28 + .72 * min(1, k / (N_ * .3))) if fina else 1) for k in range(m)]
    for col, z in ((mix(c, INK, .55), 1.0), (c, .80)):
        for k in range(m - 1): line(im, S_[k], S_[k + 1], col, max(2, W_[k] * z)); circ(im, S_[k], W_[k] * z / 2, col)
    for k in range(3, m - 2, 3): circ(im, S_[k], W_[k] * .2, mix(c, YELLOW, .5))
    if cab: a = S_[-1]; b = S_[max(0, m - 5)]; cabcobra(im, a[0], a[1], w / 30, math.degrees(math.atan2(a[1] - b[1], a[0] - b[0])), c, t)
def cabcobra(im, x, y, s=1.0, a=0, c=COBC, t=0.0):
    f = lambda P_: xf(P_, x, y, s, a); lg = 1 if (t * 1.3) % 1 < .55 else .2; line(im, *f([(44, 0), (44 + 34 * lg, 0)]), RED, 6 * s); [line(im, *f([(44 + 34 * lg, 0), (44 + 52 * lg, d * 11)]), RED, 5 * s) for d in (-1, 1)]
    for z, col in ((1.0, mix(c, INK, .55)), (.86, c)): poly(im, f([(-30 * z, -20 * z), (6, -31 * z), (36 * z, -20 * z), (54 * z, 0), (36 * z, 20 * z), (6, 31 * z), (-30 * z, 20 * z)]), col)
    for d in (-1, 1): p = f([(16, d * 14)])[0]; circ(im, p, 8.5 * s, YELLOW); circ(im, p, 4 * s, INK)
def cabmarm(im, x, y, s=1.0, a=0, boca=.6, jovem=False, dor=1.0, hl=None):
    """cabeça de mármore (criação nossa): cachos, barba, testa franzida; hl = parte em destaque: testa, boca, cabelo"""
    f = lambda P_: xf(P_, x, y, s, a); hc = (176, 172, 170); hd = (120, 118, 126); g = lambda k: ORANGE if hl == k else None
    def cacho(p, r): q = f([p])[0]; circ(im, q, r * s, hd); circ(im, (q[0] - r * .14 * s, q[1] - r * .16 * s), r * .78 * s, mix(hc, ORANGE, .5) if hl == 'cabelo' else hc); arc(im, q, r * .42 * s, r * .42 * s, 20, 250, hd, max(2, 4 * s))
    [cacho((66 * math.cos(z), -26 + 66 * math.sin(z)), 25) for z in np.linspace(math.pi * .92, math.pi * 2.08, 9)]
    if not jovem: [cacho((58 * math.cos(z), 26 + 66 * math.sin(z)), 22) for z in np.linspace(.05, math.pi - .05, 9)]
    pe = [(56 * math.cos(z), 74 * math.sin(z)) for z in np.linspace(0, 6.28, 40)]; poly(im, f(pe), MAR_S); poly(im, f([(p[0] * .93 - 4, p[1] * .95 - 2) for p in pe]), MAR_C)
    [cacho((48 * math.cos(z), -46 + 34 * math.sin(z)), 19) for z in np.linspace(math.pi, math.pi * 2, 7)]
    if not jovem: [cacho((40 * math.cos(z), 40 + 36 * math.sin(z)), 17) for z in np.linspace(.0, math.pi, 7)]; pline(im, f([(-26, 22), (-12, 14), (0, 17), (12, 14), (26, 22)]), hd, 11 * s)
    for d in (-1, 1): o = [f([(d * 24 + 13 * math.cos(z), -8 + 8 * math.sin(z))])[0] for z in np.linspace(0, 6.28, 16)]; poly(im, o, (250, 250, 250)); circ(im, f([(d * 24 + 1, -11)])[0], 4.6 * s, (96, 96, 110)); line(im, *f([(d * 8, -24 - 9 * dor), (d * 40, -22 + 5 * dor)]), g('testa') or (112, 110, 118), 8 * s); pline(im, f([(d * 12, 3), (d * 24, 6), (d * 36, 2)]), MAR_S, 3 * s)
    if dor > .3 and not jovem or hl == 'testa': [pline(im, f([(-20 + 3 * k, -40 - 8 * k), (0, -36 - 8 * k), (20 - 3 * k, -40 - 8 * k)]), g('testa') or MAR_S, 4 * s) for k in range(2)]; [line(im, *f([(d * 4, -30), (d * 6, -18)]), g('testa') or MAR_S, 4 * s) for d in (-1, 1)]
    pline(im, f([(1, -14), (-7, 10), (4, 12)]), MAR_S, 5 * s); poly(im, f([(15 * math.cos(z), 31 + (4 + 11 * boca) * math.sin(z)) for z in np.linspace(0, 6.28, 20)]), g('boca') or (92, 78, 90)); 
    if hl == 'boca': poly(im, f([(9 * math.cos(z), 31 + (1 + 8 * boca) * math.sin(z)) for z in np.linspace(0, 6.28, 20)]), (92, 78, 90))
def altar(im, x, y, s=1.0, c=(204, 198, 188)): rrect(im, x - 170 * s, y - 180 * s, x + 170 * s, y, 3, mix(c, INK, .18)); rrect(im, x - 170 * s, y - 180 * s, x + 110 * s, y, 3, c); rrect(im, x - 188 * s, y - 200 * s, x + 188 * s, y - 172 * s, 4, mix(c, WHITE, .3)); rrect(im, x - 188 * s, y - 24 * s, x + 188 * s, y, 4, mix(c, INK, .1))
def grupo(im, x, y, s=1.0, t=0.0, braco='dobrado', cob=1.0, pai=1.0, fe=1.0, fd=1.0, base=True, cc=COBC, hl=None, cobs=True):
    """esquema nosso do grupo do Laocoonte (não é cópia). braco: dobrado | esticado | falta; pai/fe/fd: opacidade; hl: pai | fe | fd"""
    f = lambda *P_: [(x + a * s, y + b * s) for a, b in P_]; G_ = lambda k: mix(MAR_C, YELLOW, .55) if hl == k else MAR_C; m = lambda P_, W_, c: membro(im, f(*P_), [z * s for z in W_], c)
    if base: rrect(im, x - 430 * s, y - 2, x + 470 * s, y + 40 * s, 4, (188, 184, 178)); rrect(im, x - 450 * s, y + 36 * s, x + 490 * s, y + 66 * s, 4, (150, 148, 150))
    altar(im, x + 10 * s, y, s); f0 = f; f = lambda *P_: [(x + (a + .2 * min(0, b + 200)) * s, y + b * s) for a, b in P_]
    if cobs: cobrap(im, f((-330, -30), (-390, -120), (-330, -230), (-190, -330), (-120, -480), (-70, -600)), 34 * s, cob * 1.6, cc, t, cab=False); cobrap(im, f((420, -20), (440, -130), (300, -150), (180, -330), (60, -330)), 34 * s, cob * 1.6, cc, t, cab=False)
    def P1(v):
        nonlocal im; o = im; im = v; c = G_('pai')
        poly(v, f((-120, -200), (150, -200), (190, -90), (150, -40), (80, -150), (-60, -140), (-130, -70), (-160, -120)), (214, 208, 204)); [line(v, *f((60 + 24 * k, -190), (110 + 22 * k, -66)), MAR_S, 4 * s) for k in range(3)]
        m([(-20, -215), (-110, -150), (-90, -20)], (84, 66, 40), c); m([(-96, -14), (-140, -8)], (32, 24), c); m([(50, -215), (150, -170), (215, -20)], (86, 64, 38), c); m([(214, -14), (262, -8)], (32, 24), c)
        T_ = f((-52, -190), (86, -190), (84, -270), (78, -330), (108, -400), (96, -452), (30, -470), (-40, -478), (-112, -462), (-128, -412), (-92, -340), (-66, -270)); poly(v, T_, mix(c, (70, 74, 100), .42)); poly(v, [(p[0] - 9 * s, p[1] - 5 * s) if p[0] > x else p for p in T_], c)
        g = mix(c, (70, 74, 100), .36); pline(v, f((-10, -452), (-4, -380), (8, -300), (14, -226)), g, 5 * s); [pline(v, f((d * 14 - 4, -386), (d * 52 - 6, -372), (d * 92 - 8, -396)), g, 5 * s) for d in (-1, 1)]; [pline(v, f((d * 8 + 4, -338 + 38 * k), (d * 34 + 6, -334 + 38 * k), (d * 56 + 8, -342 + 38 * k)), g, 4 * s) for d in (-1, 1) for k in range(3)]; [line(v, *f((d * 66, -366 + 18 * k), (d * 88, -356 + 18 * k)), g, 4 * s) for d in (-1, 1) for k in range(3)]
        m([(80, -430), (176, -370), (196, -262)], (64, 50, 32), c); circ(v, f((198, -256))[0], 19 * s, c)
        if braco == 'dobrado': m([(-104, -440), (-206, -520), (-112, -596)], (64, 50, 32), c); circ(v, f((-104, -598))[0], 19 * s, c)
        elif braco == 'esticado': m([(-104, -440), (-196, -548), (-262, -690)], (64, 50, 32), c); circ(v, f((-266, -702))[0], 19 * s, c)
        else: m([(-104, -440), (-128, -462)], (64, 58), c); q_ = f((-138, -470))[0]; circ(v, q_, 27 * s, (150, 140, 136)); circ(v, q_, 20 * s, (190, 180, 172))
        m([(-26, -462), (-36, -500)], (50, 44), c); cabmarm(v, x - 118 * s, y - 542 * s, .66 * s, -20, .75); poly(v, f((-70, -236), (92, -236), (176, -190), (196, -120), (120, -150), (40, -176), (-30, -170), (-92, -150), (-104, -196)), (214, 208, 204)); [pline(v, f((-60 + 44 * k, -228), (-30 + 44 * k, -200), (-34 + 52 * k, -168 + 6 * k)), MAR_S, 4 * s) for k in range(4)]; im = o
    def F1(v):
        nonlocal im; o = im; im = v; c = G_('fe'); m([(-262, -178), (-214, -96), (-236, -10)], (50, 38, 24), c); m([(-290, -178), (-306, -92), (-280, -10)], (50, 38, 24), c); m([(-276, -186), (-286, -300)], (74, 84), c); m([(-250, -310), (-196, -356), (-150, -318)], (34, 28, 20), c); m([(-318, -308), (-352, -238), (-318, -180)], (34, 28, 20), c); m([(-290, -330), (-304, -356)], (30, 28), c); cabmarm(v, x - 354 * s, y - 384 * s, .46 * s, -38, .5, True, .8); im = o
    def F2(v):
        nonlocal im; o = im; im = v; c = G_('fd'); m([(338, -212), (352, -108), (344, -10)], (50, 40, 25), c); m([(312, -212), (268, -150), (300, -66)], (50, 40, 25), c); m([(326, -220), (330, -340)], (76, 86), c); m([(296, -346), (262, -270), (286, -120)], (34, 28, 20), c); m([(364, -346), (404, -290), (372, -404)], (34, 28, 20), c); m([(326, -364), (318, -390)], (30, 28), c); cabmarm(v, x + 262 * s, y - 424 * s, .46 * s, -14, .35, True, .9); im = o
    layer(im, fe, F1); layer(im, fd, F2); layer(im, pai, P1)
    if cobs and cob > .3:
        q = clamp((cob - .3) / .7); cobrap(im, f((-70, -600), (-150, -560), (-190, -430), (-240, -300), (-330, -262), (-300, -220), (-238, -236)), 34 * s, q, cc, t, fina=False); cobrap(im, f((286, -100), (320, -84), (300, -60), (180, -92), (60, -110), (-60, -84), (-120, -96)), 30 * s, q, cc, t, cab=False); cobrap(im, f((60, -330), (150, -290), (196, -262), (180, -214), (120, -222), (84, -232)), 34 * s, q, cc, t, fina=False)
def cavalot(im, x, y, s=1.0, t=0.0, aberto=0.0, rod=True, olhos=True):
    f = lambda *P_: [(x + a * s, y + b * s) for a, b in P_]; D_, M_, C_ = (86, 54, 34), (150, 98, 54), (190, 132, 74)
    if rod: rrect(im, x - 190 * s, y - 62 * s, x + 190 * s, y - 34 * s, 2, D_); [(circ(im, f((a, -34))[0], 35 * s, D_), circ(im, f((a, -34))[0], 26 * s, M_), line(im, *f((a - 24, -34), (a + 24, -34)), D_, 5 * s), line(im, *f((a, -58), (a, -10)), D_, 5 * s)) for a in (-140, 140)]
    poly(im, f((-136, -62), (-88, -62), (-78, -250), (-146, -250)), M_); poly(im, f((80, -62), (128, -62), (138, -250), (70, -250)), M_); poly(im, f((-160, -240), (-172, -330), (-120, -372), (110, -372), (166, -330), (160, -244), (110, -218), (-120, -218)), C_); [line(im, *f((-164, h), (162, h)), D_, 4 * s) for h in (-256, -292, -330)]
    poly(im, f((80, -350), (150, -300), (222, -470), (290, -470), (302, -506), (232, -556), (176, -560), (120, -500)), C_); [poly(im, f((168 - 26 * k, -566 + 42 * k), (120 - 26 * k, -556 + 44 * k), (140 - 26 * k, -506 + 42 * k)), D_) for k in range(5)]; poly(im, f((178, -560), (190, -606), (208, -560)), M_); circ(im, f((222, -520))[0], 10 * s, INK); circ(im, f((225, -523))[0], 4 * s, YELLOW); pline(im, f((-168, -330), (-214, -290), (-216 + 8 * math.sin(t * 2), -210)), D_, 20 * s)
    if aberto > .02:
        h = 92 * aberto; rrect(im, x - 56 * s, y - 336 * s, x + 48 * s, y - (336 - h) * s, 2, (36, 24, 24))
        if aberto > .6 and olhos: [(ell(im, f((a, -296))[0], 11 * s, 8 * s, WHITE), circ(im, f((a + 3 * math.sin(t * 1.6), -296))[0], 4.5 * s, INK)) for a in (-36, -14, 10, 32)]
@lru_cache(6)
def _troia(k):
    """praia e muralhas de Troia: 0 dia, 1 noite, 2 céu pesado, 3 incêndio"""
    c1, c2 = (((92, 168, 206), (238, 214, 168)), ((14, 22, 58), (58, 52, 104)), ((44, 60, 88), (128, 128, 140)), ((54, 16, 34), (226, 108, 50)))[k]; g = np.linspace(0, 1, H)[:, None, None]; im = np.ascontiguousarray(np.repeat((np.array(c1) * (1 - g) + np.array(c2) * g).astype(np.uint8), W, 1)); n = (0, .5, .24, .42)[k]; D_ = (16, 20, 48) if k < 3 else (44, 12, 26); Z = lambda c: mix(c, D_, n)
    if k == 1: r = np.random.RandomState(3); [circ(im, (r.randint(0, W), r.randint(0, 460)), r.uniform(1, 3), (230, 234, 255)) for _ in range(90)]; circ(im, (330, 190), 62, (244, 240, 214))
    poly(im, [(0, 620), (300, 540), (700, 600), (1100, 520), (1500, 590), (W, 530), (W, 800), (0, 800)], Z((150, 142, 132))); cv2.rectangle(im, (0, 640), (W, H), Z((226, 196, 142)), -1)
    c = Z((206, 172, 126)); d = Z((150, 118, 86)); rrect(im, 1080, 380, W + 10, 760, 0, c); [rrect(im, 1080 + 62 * j, 350, 1118 + 62 * j, 384, 0, c) for j in range(15)]; [line(im, (1080, 430 + 46 * j), (W, 430 + 46 * j), d, 3) for j in range(7)]; [line(im, (1110 + 90 * i + 45 * (j % 2), 430 + 46 * j), (1110 + 90 * i + 45 * (j % 2), 476 + 46 * j), d, 3) for j in range(7) for i in range(10)]
    for x in (1120, 1700): rrect(im, x - 90, 250, x + 90, 770, 0, mix(c, WHITE, .1)); [rrect(im, x - 100 + 54 * j, 216, x - 64 + 54 * j, 256, 0, mix(c, WHITE, .1)) for j in range(4)]; rrect(im, x - 16, 320, x + 16, 396, 14, d if k != 1 else (255, 206, 110))
    poly(im, [(1330, 770)] + [(1430 + 100 * math.cos(a), 540 - 100 * math.sin(a)) for a in np.linspace(math.pi, 0, 14)] + [(1530, 770)], Z((84, 56, 42))); return im
def troia(im, t=0.0, k=0, porta=0.0, mar=True):
    im[:] = _troia(k)
    if porta > .02: poly(im, [(1330, 770)] + [(1430 + 100 * math.cos(a), 540 - 100 * math.sin(a)) for a in np.linspace(math.pi, 0, 14)] + [(1530, 770)], mix((84, 56, 42), (255, 210, 130) if k in (1, 3) else (60, 40, 34), porta))
    if mar: c = ((40, 126, 164), (24, 50, 104), (38, 82, 112), (92, 40, 60))[k]; poly(im, [(0, 700)] + [(520 + 60 * math.sin(j * .5 + t) - 38 * j, 700 + 24 * j) for j in range(16)] + [(0, H)], mix(c, WHITE, .35)); poly(im, [(0, 706)] + [(496 + 60 * math.sin(j * .5 + t) - 38 * j, 706 + 24 * j) for j in range(16)] + [(0, H)], c); [arc(im, (70 + 90 * j + 20 * math.sin(t + j), 760 + 50 * (j % 3)), 34, 8, 180, 360, mix(c, WHITE, .5), 4) for j in range(4)]
def antigo(im, x, y, s=1.0, act='pe', d=1, t=0.0, c=(236, 230, 214), fx=(196, 60, 60), skin=SKINS[1], hc=(60, 44, 40), barba=True, capac=False, i=0, mood='neutro'):
    """gente da Antiguidade, corpo inteiro, pés em y. act: pe | aponta | lanca | fala | corre | recua | puxa | esculpe | aponta2"""
    f = lambda a, b: (x + d * a * s, y + b * s); z = math.sin(t * 7 + i); sw = {'corre': 34 * z, 'puxa': 12 * z}.get(act, 0); le = {'puxa': -26, 'recua': -16, 'corre': 14, 'esculpe': 8, 'lanca': 6}.get(act, 0); sk = skin; dk = mix(c, INK, .26)
    for e in (-1, 1): line(im, f(e * 15, -92), f(e * 17 + e * sw + (22 * e if act in ('lanca', 'recua', 'puxa') else 0), -12), mix(sk, INK, .12 if e < 0 else 0), 22 * s); q = f(e * 17 + e * sw + 8 + (22 * e if act in ('lanca', 'recua', 'puxa') else 0), -8); ell(im, q, 20 * s, 9 * s, BROWN)
    H_ = f(le * 1.5, -300); A = f(le - 30, -232); B = f(le + 30, -232); hh = {'pe': ((-46, -168), (46, -168)), 'aponta': ((-44, -168), (112, -262)), 'aponta2': ((-44, -168), (92, -330)), 'fala': ((-62, -190), (74, -236 + 10 * z)), 'lanca': ((62, -214), (-96, -292)), 'corre': ((-52, -200), (70, -200)), 'recua': ((40, -300), (76, -258)), 'puxa': ((64, -196), (52, -178)), 'esculpe': ((70, -208), (86 + 12 * abs(z), -254 - 16 * abs(z)))}[act]
    line(im, A, f(*hh[0]), mix(sk, INK, .16), 19 * s); circ(im, f(*hh[0]), 11 * s, mix(sk, INK, .1))
    poly(im, [f(le - 36, -244), f(le + 36, -244), f(le * .6 + 30, -160), f(52, -76), f(-52, -76), f(le * .6 - 30, -160)], c); [line(im, f(-26 + 26 * k, -150), f(-32 + 32 * k, -80), dk, 4 * s) for k in range(3)]; pline(im, [f(le - 36, -240), f(le + 6, -196), f(34, -160)], fx, 13 * s); line(im, f(-32, -160), f(34, -160), fx, 10 * s)
    line(im, f(le, -250), f(le * 1.3, -270), mix(sk, INK, .15), 20 * s); line(im, B, f(*hh[1]), sk, 19 * s); circ(im, f(*hh[1]), 11 * s, sk)
    [circ(im, (H_[0] + 30 * s * math.cos(a), H_[1] - 6 * s + 30 * s * math.sin(a)), 13 * s, hc) for a in np.linspace(math.pi, 6.283, 7)]; circ(im, H_, 32 * s, sk)
    if barba: poly(im, [(H_[0] + 31 * s * math.cos(a), H_[1] + 4 * s + 36 * s * math.sin(a)) for a in np.linspace(0, math.pi, 14)], hc); ell(im, (H_[0] + d * 5 * s, H_[1] - 2 * s), 22 * s, 14 * s, sk)
    [ell(im, (H_[0] + (d * 7 + e * 11) * s, H_[1] - 4 * s), 4 * s, (6 if mood == 'medo' else 4.5) * s, INK) for e in (-1, 1)]; q = (H_[0] + d * 7 * s, H_[1] + 14 * s); (ell(im, q, 8 * s, (5 + 4 * abs(z)) * s, (120, 44, 44)) if act in ('fala', 'aponta', 'aponta2', 'recua', 'lanca') or mood == 'medo' else line(im, (q[0] - 7 * s, q[1]), (q[0] + 7 * s, q[1]), (120, 44, 44), 4 * s)); arc(im, (H_[0], H_[1] - 8 * s), 31 * s, 27 * s, 185, 355, hc, 11 * s)
    if capac: arc(im, (H_[0], H_[1] - 2 * s), 33 * s, 35 * s, 178, 362, GOLD, 17 * s); [rrect(im, H_[0] + e * 34 * s - 7 * s, H_[1] - 6 * s, H_[0] + e * 34 * s + 7 * s, H_[1] + 22 * s, 3, GOLD) for e in (-1, 1)]; poly(im, [(H_[0] - 40 * s, H_[1] - 40 * s), (H_[0] - 18 * s, H_[1] - 74 * s), (H_[0] + 18 * s, H_[1] - 74 * s), (H_[0] + 40 * s, H_[1] - 40 * s), (H_[0], H_[1] - 50 * s)], RED)
    if act == 'esculpe': p = f(*hh[1]); q = f(*hh[0]); line(im, q, (q[0] + d * 40 * s, q[1] - 4 * s), SILVER, 9 * s); line(im, p, (p[0] + d * 4 * s, p[1] - 44 * s), BROWN, 9 * s); rrect(im, p[0] - 22 * s, p[1] - 62 * s, p[0] + 30 * s, p[1] - 34 * s, 5, GREY)
    return f(*hh[1])
def menino(im, x, y, s=1.0, d=1, t=0.0, c=CYAN, i=0, medo=True): antigo(im, x, y, s * .66, 'recua' if medo else 'pe', d, t, c, YELLOW, SKINS[1], (60, 40, 34), False, i=i, mood='medo' if medo else 'neutro')
def lanca_(im, x, y, s=1.0, a=0): line(im, *xf([(-170, 0), (130, 0)], x, y, s, a), BROWN, 10 * s); poly(im, xf([(190, 0), (128, -17), (128, 17)], x, y, s, a), SILVER)
def bracom(im, x, y, s=1.0, dob=1.0, a=0):
    """braço de mármore solto; dob 0 = esticado, 1 = dobrado"""
    o = (x, y); e = xf([(-110, -90)], x, y, s, a)[0]; h = xf([(lerp(-210, -14, dob), lerp(-230, -176, dob))], x, y, s, a)[0]; membro(im, [o, e, h], [66 * s, 52 * s, 34 * s]); circ(im, h, 22 * s, MAR_C); v = (h[0] - e[0], h[1] - e[1]); L_ = max(1, math.hypot(*v)); [line(im, h, (h[0] + v[0] / L_ * 34 * s + g * v[1] / L_ * 15 * s, h[1] + v[1] / L_ * 34 * s - g * v[0] / L_ * 15 * s), MAR_C, 12 * s) for g in (-1, 0, 1)]; circ(im, o, 30 * s, (150, 140, 136)); circ(im, o, 23 * s, (192, 182, 174))
def bloco_(im, x, y, w, h, c=(222, 218, 212), sd=1):
    r = np.random.RandomState(sd); poly(im, [(x - w / 2, y), (x - w / 2 + 8, y - h * .5), (x - w / 2 - 6, y - h), (x - w * .1, y - h - 12), (x + w / 2 + 4, y - h + 4), (x + w / 2 - 6, y - h * .5), (x + w / 2, y)], c); poly(im, [(x + w * .28, y), (x + w * .24, y - h * .6), (x + w * .3, y - h), (x + w / 2 + 4, y - h + 4), (x + w / 2 - 6, y - h * .5), (x + w / 2, y)], mix(c, (80, 84, 110), .3)); [pline(im, [(x + r.uniform(-.42, .2) * w, y - r.uniform(.1, .9) * h) for _ in range(3)], mix(c, (120, 124, 146), .35), 3) for _ in range(5)]
def lascas(im, x, y, t, n=9, s=1.0): [poly(im, xf([(-9, -5), (8, -8), (5, 8)], x + (30 + 170 * ((t * 1.3 + k / n) % 1)) * math.cos(k * 1.9) * s, y + (-90 * math.sin(((t * 1.3 + k / n) % 1) * 3.1) + 150 * ((t * 1.3 + k / n) % 1) ** 2) * s, 1.1 * s, k * 50 + t * 300), MAR_C) for k in range(n)]
@lru_cache(3)
def _vinha(k):
    g = np.linspace(0, 1, H)[:, None, None]; im = np.ascontiguousarray(np.repeat((np.array((120, 186, 214)) * (1 - g) + np.array((246, 222, 170)) * g).astype(np.uint8), W, 1)); poly(im, [(0, 430), (260, 330), (620, 420), (1000, 300), (1400, 410), (1700, 340), (W, 400), (W, H), (0, H)], (128, 158, 104)); [rrect(im, 1240 + 74 * j, 330 - (j % 2) * 24, 1302 + 74 * j, 430, 0, (206, 150, 108)) for j in range(6)]; poly(im, [(1390, 330), (1470, 330), (1430, 270)], (150, 80, 60)); arc(im, (1590, 330), 60, 60, 180, 360, (206, 150, 108), 60)
    cv2.rectangle(im, (0, 430), (W, H), (104, 138, 76), -1); cv2.rectangle(im, (0, 560), (W, H), (134, 90, 58), -1); r = np.random.RandomState(2); [circ(im, (r.randint(0, W), r.randint(590, H)), r.randint(4, 13), mix((134, 90, 58), INK if q % 2 else WHITE, .16)) for q in range(150)]
    for j in range(14): x = 60 + 140 * j; line(im, (x, 560), (x, 400), (104, 70, 44), 10); [circ(im, (x + a, 420 + b), 34, mix(LEAF, (120, 170, 70), ((j + q) % 3) / 3)) for q, (a, b) in enumerate(((-40, 0), (0, -16), (40, 2), (-20, 30), (22, 32)))]; [circ(im, (x - 14 + 12 * (q % 3), 470 + 11 * (q // 3)), 7, (112, 44, 120)) for q in range(7)]
    return im
def vinha(im, t=0.0, q=1.0):
    """vinhedo em Roma com a escavação; q = quanto do buraco já foi aberto"""
    im[:] = _vinha(0)
    if q > .02: w = 420 * q; poly(im, [(960 - w - 50, 560), (960 + w + 50, 560), (960 + w, 560 + 330 * q), (960 - w, 560 + 330 * q)], (70, 44, 34)); poly(im, [(960 - w - 50, 560), (960 - w, 560), (960 - w + 40, 560 + 330 * q), (960 - w, 560 + 330 * q)], (98, 64, 44))
def nicho(im, x, y, s=1.0, c=(196, 150, 128)): poly(im, [(x - 330 * s, y), (x - 330 * s, y - 540 * s)] + [(x + 330 * s * math.cos(a), y - 540 * s - 230 * s * math.sin(a)) for a in np.linspace(math.pi, 0, 24)] + [(x + 330 * s, y)], mix(c, WHITE, .25)); poly(im, [(x - 290 * s, y), (x - 290 * s, y - 530 * s)] + [(x + 290 * s * math.cos(a), y - 530 * s - 200 * s * math.sin(a)) for a in np.linspace(math.pi, 0, 24)] + [(x + 290 * s, y)], mix(c, INK, .45)); [arc(im, (x, y - 530 * s), 290 * s * k / 5, 200 * s, 180, 360, mix(c, INK, .3), 4) for k in (1, 2, 3, 4)]
def papa_(im, x, y, s=1.0, t=0.0, mood='neutro'): busto(im, x, y, s, (190, 40, 50), SKINS[3], 'velho', mood, t, (240, 236, 228), (226, 224, 222)); poly(im, [(x + 60 * s * math.cos(a), y - 142 * s - 40 * s * math.sin(a)) for a in np.linspace(0, math.pi, 16)], (250, 248, 242)); poly(im, [(x - 70 * s, y + 6 * s), (x + 70 * s, y + 6 * s), (x + 120 * s, y + 70 * s), (x, y + 110 * s), (x - 120 * s, y + 70 * s)], (214, 60, 68)); line(im, (x, y + 20 * s), (x, y + 84 * s), GOLD, 5 * s); line(im, (x, y + 84 * s), (x, y + 128 * s), GOLD, 11 * s); line(im, (x - 16 * s, y + 98 * s), (x + 16 * s, y + 98 * s), GOLD, 11 * s)
def lousa_tri(im, x, y, w, c): poly(im, [(x - w / 2, y), (x + w / 2, y), (x, y - w * .8)], c, 8)

# ---------------- objetos novos (Coliseu: arcos, ordens, arena, hipogeu; desenhos originais) ----------------
TRAV = (232, 204, 164); TRAVS = (170, 128, 100); VAO = (72, 42, 48); AREIA = (232, 196, 132)
def _bay(P_, a0, a1, h0, h1, c, vao, col, ordem, luz):
    m = 4; quad = [P_(lerp(a0, a1, k / m), h0) for k in range(m + 1)] + [P_(lerp(a1, a0, k / m), h1) for k in range(m + 1)]; o = [(quad, c)]
    H_ = h1 - h0
    if vao == 'arco': w0, w1 = lerp(a0, a1, .24), lerp(a0, a1, .76); r = (w1 - w0) / 2; am = (w0 + w1) / 2; top = h0 + H_ * .52; o.append(([P_(w0, h0)] + [P_(am - r * math.cos(z), top + H_ * .24 * math.sin(z)) for z in np.linspace(0, math.pi, 10)] + [P_(w1, h0)], luz))
    elif vao == 'jan': w0, w1 = lerp(a0, a1, .4), lerp(a0, a1, .6); o.append(([P_(w0, h0 + H_ * .4), P_(w0, h0 + H_ * .66), P_(w1, h0 + H_ * .66), P_(w1, h0 + H_ * .4)], luz))
    return o
def coliseu(im, x, y, s=1.0, q=4.0, ruina=False, luz=VAO, hl=None, c=TRAV, n=26):
    """fachada em perspectiva cilíndrica; q = andares prontos (0 a 4); ruina = anel de fora quebrado; hl = andar em destaque (0 a 3)"""
    R = 620 * s; D = 70 * s; hs = [0, 118, 232, 340, 440]
    def ring(R_, D_, a, b, k0, k1, cc, hh=1.0):
        P_ = lambda t, h: (x + R_ * math.sin(t), y + D_ * math.cos(t) * (1 - h / 190) - h * s * hh)
        A = np.linspace(-math.pi / 2, math.pi / 2, n + 1); idx = sorted(range(n), key=lambda i: -abs(A[i] + A[i + 1]))
        for k in range(k0, k1):
            qk = clamp(q - k)
            if qk <= 0: continue
            for i in idx:
                t = (A[i] + A[i + 1]) / 2
                if not a <= t <= b: continue
                lim = b - .035 * math.sin(k * 9 + i) if ruina else 9; f_ = .55 + .45 * math.cos(t + .5); base = mix(TRAVS, cc, f_); base = mix(base, YELLOW, .55) if hl == k else base; h0, h1 = hs[k], lerp(hs[k], hs[k + 1], qk)
                for pts, col in _bay(P_, A[i], A[i + 1], h0, h1, base, 'arco' if k < 3 else 'jan', None, k, luz): poly(im, pts, col)
                p0, p1 = P_(A[i], h0), P_(A[i], h1 - 12); line(im, p0, p1, mix(base, WHITE, .35), max(2, 7 * s * math.cos(A[i]) + 1)); 
            L_ = [P_(t, hs[k] + (hs[k + 1] - hs[k]) * qk) for t in np.linspace(max(a, -math.pi / 2), min(b, math.pi / 2), 40)]; pline(im, L_, mix(cc, WHITE, .3), 11 * s); pline(im, [(p[0], p[1] + 9 * s) for p in L_], mix(TRAVS, INK, .15), 4 * s)
    if ruina: ring(R * .86, D * .8, -2, 2, 0, 2, mix(c, (186, 130, 100), .5)); ring(R, D, -2, .12, 0, 4, c); Q_ = lambda t, h: (x + R * math.sin(t), y + D * math.cos(t) * (1 - h / 190) - h * s); poly(im, [Q_(.10, 0), Q_(.10, 440), Q_(.17, 400), Q_(.20, 330), Q_(.27, 260), Q_(.31, 150), Q_(.40, 60), Q_(.46, 0)], mix(TRAVS, c, .55)); [line(im, Q_(.12, 30 + 50 * k), Q_(.40 - .035 * k, 30 + 50 * k), TRAVS, 3) for k in range(6)]
    else: ring(R, D, -2, 2, 0, 4, c)
@lru_cache(6)
def _roma(k):
    """céu e colinas de Roma: 0 entardecer, 1 dia, 2 noite, 3 fumaça"""
    c1, c2 = (((66, 40, 92), (246, 156, 96)), ((112, 178, 216), (244, 222, 180)), ((14, 18, 52), (70, 52, 100)), ((60, 40, 56), (170, 110, 90)))[k]; g = np.linspace(0, 1, H)[:, None, None]; im = np.ascontiguousarray(np.repeat((np.array(c1) * (1 - g) + np.array(c2) * g).astype(np.uint8), W, 1)); D_ = (40, 24, 60); n_ = (.35, 0, .62, .4)[k]; Z = lambda c: mix(c, D_, n_)
    if k == 2: r = np.random.RandomState(3); [circ(im, (r.randint(0, W), r.randint(0, 460)), r.uniform(1, 3), (230, 234, 255)) for _ in range(90)]
    if k == 0: circ(im, (1500, 520), 90, (255, 214, 140))
    poly(im, [(0, 640), (260, 560), (640, 630), (1000, 560), (1420, 620), (1700, 550), (W, 600), (W, 860), (0, 860)], Z((126, 140, 92)))
    for x in (90, 180, 1690, 1790, 1860): line(im, (x, 660), (x, 560), Z((104, 70, 50)), 9); ell(im, (x, 540), 62, 24, Z((58, 104, 66))); ell(im, (x, 524), 44, 18, Z((74, 124, 76)))
    cv2.rectangle(im, (0, 700), (W, H), Z((206, 168, 124)), -1); return im
def roma(im, t=0.0, k=0): im[:] = _roma(k)
def arcod(im, x, y, w, h, q=1.0, c=TRAV, n=11, esp=54, chave=None, flux=None):
    """arco de aduelas sobre dois pilares; q = pedras já postas; flux = instante para as setas de peso"""
    r = w / 2; yb = y - h; [(rrect(im, x + d * (r + esp / 2) - esp / 2, yb, x + d * (r + esp / 2) + esp / 2, y, 2, mix(c, TRAVS, .2)), [line(im, (x + d * (r + esp / 2) - esp / 2, yb + j * 48), (x + d * (r + esp / 2) + esp / 2, yb + j * 48), TRAVS, 3) for j in range(int(h // 48) + 1)]) for d in (-1, 1)]
    ordem = sorted(range(n), key=lambda k: -abs(k - (n - 1) / 2))
    for z, k in enumerate(ordem):
        qk = clamp(q * n - z)
        if qk <= 0: continue
        a0, a1 = math.pi - math.pi * k / n, math.pi - math.pi * (k + 1) / n; off = 60 * (1 - eo(qk)); f = lambda R_, a: (x + R_ * math.cos(a), yb - R_ * math.sin(a) - off); ce = k == (n - 1) // 2; col = YELLOW if ce and chave else (c if k % 2 else mix(c, TRAVS, .22)); p = [f(r, a0), f(r, (a0 + a1) / 2), f(r, a1), f(r + esp, a1), f(r + esp, (a0 + a1) / 2), f(r + esp, a0)]; poly(im, p, col); poly(im, p, TRAVS, 3)
    if flux is not None:
        for d in (-1, 1):
            for j in range(4): z = (flux * .5 + j / 4) % 1; a = math.pi / 2 - d * math.pi / 2 * min(1, z * 1.6); p = (x + (r + esp / 2) * math.cos(a), yb - (r + esp / 2) * math.sin(a)) if z * 1.6 < 1 else (x + d * (r + esp / 2), lerp(yb, y - 10, (z * 1.6 - 1) / .6)); circ(im, p, 13, RED)
def colord(im, x, y, h, o=0, w=64, c=TRAV, hl=False):
    """coluna: 0 dórica, 1 jônica, 2 coríntia"""
    d = mix(c, INK, .3); y0 = y - h; rrect(im, x - w * .8, y - 18, x + w * .8, y, 3, mix(c, INK, .1)); rrect(im, x - w * .62, y - 34, x + w * .62, y - 16, 8, c); poly(im, [(x - w * .5, y - 32), (x + w * .5, y - 32), (x + w * .42, y0 + 70), (x - w * .42, y0 + 70)], c); [line(im, (x + k * w, y - 34), (x + k * w * .84, y0 + 72), d, 4) for k in (-.3, -.1, .1, .3)]; ab = mix(c, WHITE, .3)
    if o == 0: poly(im, [(x - w * .44, y0 + 72), (x + w * .44, y0 + 72), (x + w * .72, y0 + 34), (x - w * .72, y0 + 34)], ab); rrect(im, x - w * .82, y0 + 8, x + w * .82, y0 + 36, 3, ab); rrect(im, x - w * .48, y0 + 70, x + w * .48, y0 + 80, 3, d)
    elif o == 1:
        rrect(im, x - w * .8, y0 + 26, x + w * .8, y0 + 52, 6, ab); rrect(im, x - w * .86, y0 + 8, x + w * .86, y0 + 26, 3, ab)
        for e in (-1, 1): p = (x + e * w * .72, y0 + 58); circ(im, p, w * .36, ab); pline(im, [(p[0] + e * w * .30 * (1 - k / 22) * math.cos(k * .55), p[1] + w * .30 * (1 - k / 22) * math.sin(k * .55)) for k in range(21)], d, 5)
    else:
        poly(im, [(x - w * .42, y0 + 74), (x + w * .42, y0 + 74), (x + w * .76, y0 + 26), (x - w * .76, y0 + 26)], ab); rrect(im, x - w * .86, y0 + 6, x + w * .86, y0 + 26, 3, ab)
        for j, (yy, m, z) in enumerate(((y0 + 74, 4, 1.0), (y0 + 52, 5, .86))): [(ell(im, (x + (k - (m - 1) / 2) * w * .30, yy - 13 * z), w * .15, 20 * z, mix(LEAF, c, .45 + .12 * j), 14 * (k - (m - 1) / 2)), circ(im, (x + (k - (m - 1) / 2) * w * .34, yy - 30 * z), 6, mix(LEAF, c, .3))) for k in range(m)]
@lru_cache(3)
def _arena(k):
    """interior: 0 cheio, 1 vazio com areia"""
    im = np.zeros((H, W, 3), np.uint8); im[:] = (120, 182, 214); cx, cy = 960, 640; r = np.random.RandomState(5); cols_ = [(214, 60, 64), (240, 236, 226), (226, 160, 70), (120, 150, 190), (150, 110, 80)]
    for j in range(9, 0, -1):
        rx, ry = 700 + 92 * j, 200 + 62 * j; yy = cy - 20 * j; c = mix(TRAV, TRAVS, .2 + .06 * j) if j % 3 else mix(TRAVS, INK, .15); ell(im, (cx, yy), rx, ry, c)
        if k == 0 and j % 3:
            for a in np.linspace(math.pi * .98, math.pi * 2.02, 46 + 5 * j): p = (cx + (rx - 34) * math.cos(a), yy + (ry - 26) * math.sin(a)); col = [(240, 238, 230), (196, 50, 60), (240, 206, 120)][r.randint(0, 3)] if j < 3 else cols_[r.randint(0, 5)] if j < 7 else [(130, 104, 84), (150, 128, 100), (110, 90, 84)][r.randint(0, 3)]; rrect(im, p[0] - 13, p[1] - 6, p[0] + 13, p[1] + 20, 9, col); circ(im, (p[0], p[1] - 14), 11, SKINS[r.randint(0, 5)])
    ell(im, (cx, cy + 10), 716, 214, mix(TRAVS, INK, .35)); ell(im, (cx, cy + 34), 700, 196, AREIA); [ell(im, (cx + r.uniform(-560, 560), cy + 34 + r.uniform(-130, 130)), r.uniform(10, 40), r.uniform(3, 7), mix(AREIA, BROWN, .18)) for _ in range(40)]; cv2.rectangle(im, (0, 900), (W, H), mix(TRAVS, INK, .5), -1); return im
def arena(im, t=0.0, k=0, velario=0.0):
    im[:] = _arena(k)
    if velario > .02:
        for j in range(12): a0 = j * W / 12 - 40; poly(im, [(a0, -20), (a0 + W / 12 + 6, -20), (lerp(a0, 960, .30 * velario), 60 + 150 * velario + 10 * math.sin(t * 2 + j)), (lerp(a0 - W / 12, 960, .30 * velario) + W / 12 * .3, 60 + 150 * velario + 10 * math.sin(t * 2 + j - 1))], (226, 66, 60) if j % 2 else (246, 232, 206))
def glad(im, x, y, s=1.0, d=1, t=0.0, c=(200, 60, 56), i=0, arma='espada', act='lanca', skin=SKINS[1]):
    h = antigo(im, x, y, s, act, d, t, c, GOLD, skin, capac=True, i=i); f = lambda a, b: (x + d * a * s, y + b * s)
    z = 10 * math.sin(t * 4 + i)
    if arma == 'espada': e = f(-96, -292); line(im, e, (e[0] - d * 10 * s, e[1] - 92 * s), SILVER, 12 * s); line(im, (e[0] - 16 * s, e[1] - 14 * s), (e[0] + 16 * s, e[1] - 14 * s), GOLD, 8 * s)
    else: e = f(-96, -292); line(im, (e[0] - d * 40 * s, e[1] + 70 * s), (e[0] + d * 60 * s, e[1] - 110 * s), BROWN, 9 * s); [line(im, (e[0] + d * 60 * s, e[1] - 110 * s), (e[0] + d * (60 + g) * s, e[1] - 160 * s), SILVER, 7 * s) for g in (4, 26, 46)]
    p = f(76, -200 + z * .4); rrect(im, p[0] - 40 * s, p[1] - 64 * s, p[0] + 40 * s, p[1] + 72 * s, 14 * s, GOLD); rrect(im, p[0] - 33 * s, p[1] - 57 * s, p[0] + 33 * s, p[1] + 65 * s, 11 * s, mix(c, INK, .2)); circ(im, p, 15 * s, GOLD)
def leao(im, x, y, s=1.0, t=0.0, urra=0.0):
    [ell(im, (x + 74 * s * math.cos(a), y + 74 * s * math.sin(a)), 34 * s, 22 * s, (150, 84, 40), math.degrees(a)) for a in np.linspace(0, 5.9, 16)]; circ(im, (x, y), 74 * s, (168, 98, 48)); [circ(im, (x + d * 44 * s, y - 46 * s), 17 * s, (222, 164, 92)) for d in (-1, 1)]; ell(im, (x, y), 56 * s, 54 * s, (226, 172, 98)); [(ell(im, (x + d * 22 * s, y - 12 * s), 9 * s, 8 * s, WHITE), circ(im, (x + d * 22 * s, y - 11 * s), 5 * s, INK)) for d in (-1, 1)]; ell(im, (x, y + 22 * s), 30 * s, 20 * s, (244, 214, 166)); poly(im, [(x - 12 * s, y + 8 * s), (x + 12 * s, y + 8 * s), (x, y + 21 * s)], (92, 48, 40)); (ell(im, (x, y + 36 * s), 17 * s, (4 + 13 * urra) * s, (120, 34, 40)) if urra > .05 else arc(im, (x, y + 22 * s), 14 * s, 10 * s, 20, 160, (92, 48, 40), 4 * s))
def jaula(im, x, y, s=1.0): [line(im, (x - 100 * s + 33 * k * s, y - 180 * s), (x - 100 * s + 33 * k * s, y), GREY, 8 * s) for k in range(7)]; rrect(im, x - 112 * s, y - 192 * s, x + 112 * s, y - 176 * s, 3, BROWN); rrect(im, x - 112 * s, y - 8 * s, x + 112 * s, y + 10 * s, 3, BROWN)
def imper(im, x, y, s=1.0, t=0.0, c=(130, 40, 110), mood='neutro', k=0):
    busto(im, x, y, s, c, SKINS[3], 'curto', mood, t, GOLD, [(110, 92, 80), (96, 62, 40), (60, 44, 38), (150, 92, 50)][k]); [ell(im, (x + d * 60 * s * math.cos(a), y - 128 * s - 48 * s * math.sin(a)), 15 * s, 7 * s, GOLD, -d * math.degrees(a) + 60 * d) for d in (-1, 1) for a in np.linspace(.0, 1.35, 5)]
def lagonero(im, t=0.0, agua_=1.0, k=1):
    im[:] = _roma(k); [(rrect(im, 330 + 182 * j, 470, 372 + 182 * j, 660, 2, (244, 232, 208)), rrect(im, 322 + 182 * j, 458, 380 + 182 * j, 476, 2, GOLD)) for j in range(8)]; rrect(im, 300, 410, 1660, 460, 2, (244, 232, 208)); rrect(im, 300, 400, 1660, 414, 2, GOLD); poly(im, [(760, 400), (1200, 400), (980, 300)], (236, 218, 186)); rrect(im, 280, 656, 1680, 690, 2, (222, 204, 174)); ell(im, (960, 800), 760, 130, (170, 130, 92)); w = agua_; 
    if w > .02: ell(im, (960, 800 + 40 * (1 - w)), 740 * (.25 + .75 * w), 116 * (.2 + .8 * w), (52, 134, 176)); [arc(im, (560 + 200 * j + 20 * math.sin(t + j), 790 + 24 * (j % 2) + 30 * (1 - w)), 60 * w, 10, 190, 350, (150, 210, 230), 5) for j in range(5)]
def ingresso(im, x, y, s=1.0, num='XXIII', a=0, c=(240, 220, 180)): poly(im, xf([(-170, -90), (170, -90), (170, -26), (150, 0), (170, 26), (170, 90), (-170, 90), (-170, 26), (-150, 0), (-170, -26)], x, y, s, a), c); poly(im, xf([(-150, -72), (150, -72), (150, 72), (-150, 72)], x, y, s, a), (180, 70, 56), 5 * s); T(im, 'PORTÃO', x, y - 38 * s, int(34 * s), (150, 54, 46), 'bold'); T(im, num, x, y + 22 * s, int(84 * s), INK, 'anton')
def plano(im, x, y, s=1.0, tipo='anf', t=0.0, n=40):
    """planta vista de cima: anfiteatro, teatro ou circo"""
    if tipo == 'circo': [(rrect(im, x - (330 - 34 * k) * s, y - (110 - 26 * k) * s, x + (330 - 34 * k) * s, y + (110 - 26 * k) * s, (110 - 26 * k) * s, c)) for k, c in enumerate((TRAV, TRAVS, AREIA))]; rrect(im, x - 170 * s, y - 9 * s, x + 170 * s, y + 9 * s, 6 * s, (180, 70, 56)); return
    A = np.linspace(0, 2 * math.pi, 60) if tipo == 'anf' else np.linspace(math.pi, 2 * math.pi, 40)
    for R_, r_, c in ((300, 230, TRAV), (262, 196, mix(TRAV, TRAVS, .5)), (222, 160, TRAV), (182, 124, mix(TRAV, TRAVS, .5)), (144, 90, AREIA)): poly(im, [(x + R_ * s * math.cos(a), y + (r_ if tipo == 'anf' else R_ * .9) * s * math.sin(a)) for a in A], c)
    [line(im, (x + 146 * s * math.cos(a), y + (92 if tipo == 'anf' else 130) * s * math.sin(a)), (x + 298 * s * math.cos(a), y + (228 if tipo == 'anf' else 268) * s * math.sin(a)), TRAVS, 3) for a in (np.linspace(0, 2 * math.pi, n + 1) if tipo == 'anf' else np.linspace(math.pi, 2 * math.pi, 20))]
    if tipo != 'anf': rrect(im, x - 300 * s, y + 10 * s, x + 300 * s, y + 64 * s, 3, (180, 70, 56))
def arquib(im, x, y, s=1.0, t=0.0, q=1.0, hl=None, gente_=True):
    """corte da arquibancada: 4 faixas sociais sobre arcos"""
    F = lambda a, b: (x + a * s, y - b * s); poly(im, [F(0, 0), F(0, 60), F(200, 120), F(200, 150), F(420, 260), F(420, 300), F(680, 430), F(680, 480), F(900, 560), F(940, 560), F(940, 0)], TRAVS)
    for a, h, w in ((250, 90, 90), (380, 110, 90), (510, 230, 100), (650, 230, 100), (800, 330, 100)): poly(im, [F(a - w / 2, 0), F(a - w / 2, h - w / 2)] + [F(a - w / 2 * math.cos(z), h - w / 2 + w / 2 * math.sin(z)) for z in np.linspace(0, math.pi, 10)] + [F(a + w / 2, 0)], VAO)
    faixas = ((0, 60, 200, 120, (176, 44, 90), 3), (200, 150, 420, 260, (236, 178, 70), 4), (420, 300, 680, 430, (90, 150, 200), 5), (680, 480, 900, 560, (150, 120, 100), 5)); 
    for k, (a, b, c_, d, col, n) in enumerate(faixas):
        c = mix(col, WHITE, .3) if hl == k else col
        for j in range(n): u0, u1 = j / n, (j + 1) / n; p0, p1 = (lerp(a, c_, u0), lerp(b, d, u1)), (lerp(a, c_, u1), lerp(b, d, u1)); poly(im, [F(p0[0], 0 if 0 else p0[1] - (d - b) / n - 26), F(*p0), F(*p1), F(p1[0], p1[1] - 26)], mix(TRAV, c, .25 if hl != k else .6)); 
        if gente_:
            for j in range(n):
                if q * 4 > k + j / n: pr = F(lerp(a, c_, (j + .45) / n), lerp(b, d, (j + 1) / n)); person(im, pr[0], pr[1] - 26 * s - 5 * abs(math.sin(t * 5 + j + k)) * s, .56 * s, c, SKINS[(j * 2 + k) % 5])
    return [F((a + c_) / 2, (b + d) / 2) for a, b, c_, d, *_ in faixas]
def hipogeu(im, t=0.0, sobe=0.0):
    """corte da arena: areia, madeira, túneis e elevador"""
    im[:] = (52, 32, 40); cv2.rectangle(im, (0, 0), (W, 330), (150, 190, 210), -1); [(rrect(im, 0, 110 + 48 * j, W, 160 + 48 * j, 0, mix(TRAV, TRAVS, .2 + .25 * (j % 2))), [person(im, 30 + 62 * k + 31 * (j % 2), 128 + 48 * j, .42, [(214, 60, 64), (240, 236, 226), (226, 160, 70), (120, 150, 190)][(k * 3 + j) % 4], SKINS[(k + j) % 5]) for k in range(32)]) for j in range(3)]; cv2.rectangle(im, (0, 250), (W, 330), TRAVS, -1); cv2.rectangle(im, (0, 330), (W, 352), AREIA, -1); cv2.rectangle(im, (0, 352), (W, 380), (128, 82, 50), -1); [line(im, (60 * k, 352), (60 * k, 380), (92, 56, 36), 4) for k in range(33)]
    for x in (150, 520, 890, 1260, 1630): poly(im, [(x - 130, 860), (x - 130, 560)] + [(x - 130 * math.cos(a), 560 - 120 * math.sin(a)) for a in np.linspace(0, math.pi, 14)] + [(x + 130, 860)], (30, 18, 26))
    for x in range(-35, W, 370): rrect(im, x, 380, x + 100, 900, 0, (150, 96, 76)); [line(im, (x, 410 + 36 * j), (x + 100, 410 + 36 * j), (110, 68, 56), 3) for j in range(14)]
    cv2.rectangle(im, (0, 860), (W, H), (92, 58, 50), -1); bgx = 890; cv2.rectangle(im, (bgx - 100, 330), (bgx + 100, 382), (30, 18, 26), -1)
    yb = lerp(840, 348, sobe); [line(im, (bgx + d * 104, 382), (bgx + d * 104, 850), (190, 150, 96), 6) for d in (-1, 1)]; return bgx, yb
def tijolinhos(im, x, y, w, h, c=(190, 96, 66)): rrect(im, x - w / 2, y - h, x + w / 2, y, 3, c); [line(im, (x - w / 2, y - h + 24 * j), (x + w / 2, y - h + 24 * j), mix(c, WHITE, .4), 3) for j in range(1, int(h // 24) + 1)]; [line(im, (x - w / 2 + 44 * i + 22 * (j % 2), y - h + 24 * j), (x - w / 2 + 44 * i + 22 * (j % 2), y - h + min(h, 24 * j + 24)), mix(c, WHITE, .4), 3) for j in range(int(h // 24)) for i in range(1, int(w // 44))]

# ---------------- objetos novos (Mosaico de Teodora: tesselas, corte bizantina, igreja; desenhos originais) ----------------
PURP = (112, 40, 118); OURO = (236, 184, 66); VERDE_B = (74, 132, 84)
@lru_cache(12)
def _tz(nh, nw, sd): r = np.random.RandomState(sd); return r.uniform(.80, 1.16, (nh, nw, 1)).astype(np.float32), r.uniform(0, 6.28, (nh, nw, 1)).astype(np.float32)
def tess(im, x0=0, y0=0, x1=W, y1=H, cel=12, t=0.0, a=1.0, brilho=.10, rejunte=.55):
    """transforma o que já está desenhado em mosaico: uma cor por pecinha, brilho variado e rejunte"""
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(im.shape[1], int(x1)), min(im.shape[0], int(y1)); cel = int(cel); nw, nh = (x1 - x0) // cel, (y1 - y0) // cel
    if nw < 1 or nh < 1 or a <= .01: return
    reg = im[y0:y0 + nh * cel, x0:x0 + nw * cel]; p = cv2.resize(reg, (nw, nh), interpolation=cv2.INTER_AREA).astype(np.float32); b, f = _tz(nh, nw, cel); p = np.clip(p * (b + brilho * np.sin(t * 2.2 + f)), 0, 255); q = cv2.resize(p, (nw * cel, nh * cel), interpolation=cv2.INTER_NEAREST); g = max(1, cel // 8)
    m = np.ones((nh * cel, nw * cel, 1), np.float32); 
    for k in range(g): m[k::cel] = rejunte; m[:, k::cel] = rejunte
    q = (q * m).astype(np.uint8); reg[:] = q if a >= .99 else cv2.addWeighted(q, a, reg, 1 - a, 0)
def magos(im, x, y, s=1.0, c=OURO, t=0.0):
    for k in range(3): X = x + (k - 1) * 46 * s; b = 2 * math.sin(t * 5 + k) * s; circ(im, (X, y - 58 * s + b), 10 * s, c); poly(im, [(X - 11 * s, y - 62 * s + b), (X + 11 * s, y - 62 * s + b), (X + 6 * s, y - 84 * s + b), (X - 3 * s, y - 80 * s + b)], c); poly(im, [(X - 9 * s, y - 48 * s + b), (X + 9 * s, y - 48 * s + b), (X + 16 * s, y - 14 * s + b), (X - 18 * s, y - 14 * s + b)], c); line(im, (X + 6 * s, y - 38 * s + b), (X + 26 * s, y - 40 * s + b), c, 6 * s); rrect(im, X + 22 * s, y - 50 * s + b, X + 36 * s, y - 36 * s + b, 2, c); [line(im, (X + e * 5 * s, y - 15 * s + b), (X + e * 5 * s + 5 * s * math.sin(t * 5 + k) * e, y), c, 6 * s) for e in (-1, 1)]
def calice(im, x, y, s=1.0, c=OURO):
    poly(im, [(x - 46 * s, y - 70 * s), (x + 46 * s, y - 70 * s), (x + 36 * s, y - 16 * s), (x + 10 * s, y + 4 * s), (x - 10 * s, y + 4 * s), (x - 36 * s, y - 16 * s)], c); ell(im, (x, y - 70 * s), 46 * s, 11 * s, mix(c, INK, .45)); rrect(im, x - 8 * s, y, x + 8 * s, y + 38 * s, 2, mix(c, INK, .15)); circ(im, (x, y + 18 * s), 14 * s, c); poly(im, [(x - 36 * s, y + 56 * s), (x + 36 * s, y + 56 * s), (x + 12 * s, y + 34 * s), (x - 12 * s, y + 34 * s)], c); [circ(im, (x + d * s, y - 40 * s), 7 * s, k) for d, k in ((-24, RED), (0, (60, 170, 120)), (24, BLUE))]; [arc(im, (x + d * 48 * s, y - 46 * s), 14 * s, 18 * s, 0, 360, c, 6 * s) for d in (-1, 1)]
def patena(im, x, y, s=1.0, c=OURO): ell(im, (x, y), 66 * s, 24 * s, mix(c, INK, .25)); ell(im, (x, y - 6 * s), 66 * s, 24 * s, c); ell(im, (x, y - 8 * s), 46 * s, 14 * s, mix(c, INK, .2)); ell(im, (x, y - 14 * s), 34 * s, 14 * s, (244, 226, 190)); line(im, (x - 12 * s, y - 16 * s), (x + 12 * s, y - 16 * s), (200, 160, 110), 4 * s); line(im, (x, y - 24 * s), (x, y - 8 * s), (200, 160, 110), 4 * s)
def bizr(im, x, y, s=1.0, sk=(236, 200, 164), hc=(54, 36, 34), mulher=True, barba=False, t=0.0):
    """rosto bizantino: oval comprido, olhos grandes, de frente"""
    (rrect(im, x - 40 * s, y - 52 * s, x + 40 * s, y + 24 * s, 34 * s, hc) if mulher else ell(im, (x, y - 16 * s), 37 * s, 40 * s, hc)); ell(im, (x, y), 30 * s, 42 * s, mix(sk, (150, 90, 80), .25)); ell(im, (x - 2 * s, y - 1 * s), 27 * s, 40 * s, sk); ell(im, (x, y - 40 * s), 32 * s, 13 * s, hc)
    if barba: poly(im, [(x + 29 * s * math.cos(a), y + 12 * s + 36 * s * math.sin(a)) for a in np.linspace(0, math.pi, 14)], hc); ell(im, (x, y + 6 * s), 20 * s, 14 * s, sk)
    for d in (-1, 1): ell(im, (x + d * 12 * s, y - 5 * s), 9 * s, 6.5 * s, WHITE); circ(im, (x + d * 12 * s, y - 5 * s), 4.8 * s, (40, 26, 28)); arc(im, (x + d * 13.5 * s, y - 13 * s), 9 * s, 5 * s, 200, 340, (70, 44, 40), 3 * s)
    line(im, (x, y - 4 * s), (x - 2 * s, y + 10 * s), mix(sk, (150, 90, 80), .5), 3.4 * s); line(im, (x - 6 * s, y + 20 * s), (x + 6 * s, y + 20 * s), (176, 74, 74), 4 * s)
def bizf(im, x, y, s=1.0, c=(196, 170, 90), c2=WHITE, tipo='dama', i=0, t=0.0):
    """figura da corte, comprida como coluna; pés em y; tipo dama | corte | guarda | bispo"""
    sk = [(236, 200, 164), (222, 180, 142), (244, 212, 180), (206, 160, 122)][i % 4]; hc = [(60, 40, 36), (96, 58, 34), (40, 28, 32), (140, 120, 106)][i % 4]
    [ell(im, (x + d * 17 * s, y - 5 * s), 13 * s, 7 * s, (186, 50, 50) if tipo == 'dama' else (40, 30, 34)) for d in (-1, 1)]; poly(im, [(x - 40 * s, y - 330 * s), (x + 40 * s, y - 330 * s), (x + 52 * s, y - 300 * s), (x + 50 * s, y - 12 * s), (x - 50 * s, y - 12 * s), (x - 52 * s, y - 300 * s)], mix(c, INK, .22)); poly(im, [(x - 40 * s, y - 330 * s), (x + 34 * s, y - 330 * s), (x + 42 * s, y - 300 * s), (x + 38 * s, y - 14 * s), (x - 50 * s, y - 14 * s), (x - 52 * s, y - 300 * s)], c)
    [line(im, (x + (-34 + 17 * k) * s, y - 230 * s), (x + (-36 + 18 * k) * s, y - 18 * s), mix(c, INK, .28), 3 * s) for k in range(5)]
    if tipo == 'dama': poly(im, [(x - 52 * s, y - 306 * s), (x + 44 * s, y - 326 * s), (x + 50 * s, y - 190 * s), (x - 10 * s, y - 150 * s), (x - 52 * s, y - 180 * s)], c2); [circ(im, (x + (-36 + 24 * (k % 4)) * s, y - (284 - 34 * (k // 4) + 10 * (k % 2)) * s), 6 * s, mix(c, RED, .4)) for k in range(12)]; [circ(im, (x + 26 * s * math.cos(a), y - 334 * s + 13 * s * math.sin(a)), 5 * s, OURO) for a in np.linspace(.1, 3.04, 9)]
    elif tipo == 'corte': poly(im, [(x - 52 * s, y - 310 * s), (x + 42 * s, y - 326 * s), (x + 36 * s, y - 120 * s), (x - 50 * s, y - 60 * s)], c2); poly(im, [(x - 20 * s, y - 230 * s), (x + 18 * s, y - 236 * s), (x + 16 * s, y - 160 * s), (x - 20 * s, y - 154 * s)], PURP); circ(im, (x + 30 * s, y - 306 * s), 9 * s, OURO)
    elif tipo == 'bispo': rrect(im, x - 11 * s, y - 326 * s, x + 11 * s, y - 30 * s, 2, WHITE); [(rrect(im, x - 4 * s, y - (300 - 90 * k) * s, x + 4 * s, y - (262 - 90 * k) * s, 0, INK), rrect(im, x - 12 * s, y - (288 - 90 * k) * s, x + 12 * s, y - (280 - 90 * k) * s, 0, INK)) for k in (0, 1, 2)]
    elif tipo == 'guarda': circ(im, (x, y - 200 * s), 62 * s, OURO); circ(im, (x, y - 200 * s), 52 * s, (60, 130, 90)); line(im, (x + 62 * s, y), (x + 62 * s, y - 440 * s), BROWN, 7 * s); poly(im, [(x + 62 * s, y - 476 * s), (x + 74 * s, y - 436 * s), (x + 50 * s, y - 436 * s)], SILVER)
    rrect(im, x - 11 * s, y - 352 * s, x + 11 * s, y - 320 * s, 4 * s, mix(sk, INK, .12)); bizr(im, x, y - 384 * s, .92 * s, sk, hc, tipo == 'dama', tipo == 'bispo', t)
def halo(im, x, y, r, c=OURO): circ(im, (x, y), r, mix(c, RED, .55)); circ(im, (x, y), r * .92, c); circ(im, (x, y), r * .92, mix(c, WHITE, .35), max(2, r * .05))
def coroab(im, x, y, s=1.0, pend=True):
    poly(im, [(x - 48 * s, y + 10 * s), (x + 48 * s, y + 10 * s), (x + 48 * s, y - 32 * s), (x + 17 * s, y - 36 * s), (x, y - 72 * s), (x - 17 * s, y - 36 * s), (x - 48 * s, y - 32 * s)], (150, 84, 40)); rrect(im, x - 42 * s, y - 24 * s, x + 42 * s, y + 6 * s, 5 * s, YELLOW); [circ(im, (x + d * s, y - 9 * s), 7 * s, k) for d, k in ((-28, (60, 170, 120)), (0, RED), (28, (60, 170, 120)))]; [circ(im, (x + d * s, y - 30 * s), 6 * s, WHITE) for d in range(-36, 37, 12)]; poly(im, [(x - 11 * s, y - 26 * s), (x + 11 * s, y - 26 * s), (x, y - 58 * s)], OURO); circ(im, (x, y - 62 * s), 7 * s, WHITE)
    if pend: [circ(im, (x + d * (38 + 3 * (k > 3)) * s, y + (14 + 13 * k) * s), (5.5 if k % 2 else 4.5) * s, WHITE if k % 3 else (60, 170, 120)) for d in (-1, 1) for k in range(8)]
def teod(im, x, y, s=1.0, t=0.0, hl=None, au=True, cal=True):
    """Teodora em criação nossa: manto púrpura, coroa, auréola, cálice, Magos na barra. hl: manto | coroa | aureola | magos | calice | colar"""
    pc = mix(PURP, WHITE, .28) if hl == 'manto' else PURP
    if au: halo(im, x, y - 478 * s, (98 + (10 * math.sin(t * 5) if hl == 'aureola' else 0)) * s, YELLOW if hl == 'aureola' else OURO)
    [ell(im, (x + d * 20 * s, y - 5 * s), 15 * s, 8 * s, OURO) for d in (-1, 1)]; poly(im, [(x - 30 * s, y - 400 * s), (x + 30 * s, y - 400 * s), (x + 44 * s, y - 14 * s), (x - 44 * s, y - 14 * s)], (240, 234, 220)); [line(im, (x + d * 14 * s, y - 380 * s), (x + d * 18 * s, y - 20 * s), (206, 196, 180), 3 * s) for d in (-1, 0, 1)]; rrect(im, x - 44 * s, y - 40 * s, x + 44 * s, y - 14 * s, 0, OURO)
    M_ = [(x - 44 * s, y - 404 * s), (x + 44 * s, y - 404 * s), (x + 82 * s, y - 360 * s), (x + 96 * s, y - 14 * s), (x + 26 * s, y - 14 * s), (x + 6 * s, y - 330 * s), (x - 30 * s, y - 14 * s), (x - 104 * s, y - 14 * s), (x - 84 * s, y - 360 * s)]; poly(im, M_, pc); [line(im, (x + a * s, y - 340 * s), (x + b * s, y - 110 * s), mix(pc, INK, .3), 4 * s) for a, b in ((-64, -84), (-44, -62), (58, 74), (38, 54))]
    bc = YELLOW if hl == 'magos' else OURO; pline(im, [(x - 103 * s, y - 100 * s), (x - 34 * s, y - 100 * s)], bc, 5 * s); magos(im, x - 68 * s, y - 20 * s, .56 * s if hl != 'magos' else .60 * s, bc, t); line(im, (x + 34 * s, y - 100 * s), (x + 93 * s, y - 100 * s), bc, 5 * s); [circ(im, (x + (44 + 20 * k) * s, y - 60 * s), 6 * s, bc) for k in range(3)]
    kc = YELLOW if hl == 'colar' else OURO; poly(im, [(x + 74 * s * math.cos(a), y - 402 * s + 52 * s * math.sin(a)) for a in np.linspace(.0, math.pi, 20)] + [(x - 26 * s, y - 408 * s), (x + 26 * s, y - 408 * s)], kc); [circ(im, (x + 60 * s * math.cos(a), y - 400 * s + 40 * s * math.sin(a)), 7 * s, k) for a, k in zip(np.linspace(.2, math.pi - .2, 7), (WHITE, (60, 170, 120), WHITE, RED, WHITE, (60, 170, 120), WHITE))]; rrect(im, x - 12 * s, y - 436 * s, x + 12 * s, y - 400 * s, 5 * s, (222, 184, 150)); bizr(im, x, y - 472 * s, 1.0 * s, (240, 206, 172), (52, 34, 36), True, False, t); coroab(im, x, y - 512 * s, (1.0 + (.1 * abs(math.sin(t * 4)) if hl == 'coroa' else 0)) * s)
    if cal: z = 4 * math.sin(t * 2) * s; [line(im, (x + d * 60 * s, y - 330 * s), (x + (8 + d * 26) * s, y - 268 * s + z), mix(pc, INK, .18), 24 * s) for d in (-1, 1)]; calice(im, x + 8 * s, y - 280 * s + z, (.78 + (.12 * abs(math.sin(t * 4)) if hl == 'calice' else 0)) * s); [circ(im, (x + (8 + d * 30) * s, y - 264 * s + z), 12 * s, (236, 200, 166)) for d in (-1, 1)]
def justi(im, x, y, s=1.0, t=0.0, prato=True):
    halo(im, x, y - 430 * s, 84 * s); bizf(im, x, y - 0, 1.0 * s, PURP, mix(PURP, INK, .1), 'corte', 1, t); poly(im, [(x - 20 * s, y - 230 * s), (x + 18 * s, y - 236 * s), (x + 16 * s, y - 160 * s), (x - 20 * s, y - 154 * s)], OURO); coroab(im, x, y - 414 * s, .8 * s); 
    if prato: patena(im, x + 18 * s, y - 218 * s + 3 * math.sin(t * 2), .8 * s)
def cenateo(im, x0, y0, x1, y1, t=0.0, q=9.0, hl=None, cel=0, cor=0):
    """esquema nosso do painel de Teodora: fonte, cortina, dois homens, Teodora sob o nicho, damas"""
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1); v = im[y0:y1, x0:x1]; w_, h_ = x1 - x0, y1 - y0; k = h_ / 660; P_ = lambda a, b: (a * w_, b * h_); v[:] = (200, 158, 60); cv2.rectangle(v, (0, int(h_ * .86)), (w_, h_), VERDE_B, -1); cv2.rectangle(v, (0, int(h_ * .84)), (w_, int(h_ * .865)), (60, 100, 72), -1)
    rrect(v, w_ * .005, h_ * .10, w_ * .115, h_ * .86, 2, (44, 30, 50)); 
    if q > .5: fx = w_ * .06; rrect(v, fx - 9 * k, h_ * .60, fx + 9 * k, h_ * .86, 2, (222, 214, 204)); ell(v, (fx, h_ * .59), 40 * k, 15 * k, (222, 214, 204)); [arc(v, (fx + d * 13 * k, h_ * .585), 14 * k, 44 * k, 180, 360, (130, 200, 226), 5 * k) for d in (-1, 1)]
    poly(v, [P_(0, .10), P_(.12, .10), P_(.115, .30), P_(.09, .46), P_(.115, .62), P_(.12, .10)], (226, 230, 214)); poly(v, [P_(.045, .10), P_(.122, .10), P_(.118, .56), P_(.095, .60)], (88, 150, 130))
    nx = w_ * .405; poly(v, [(nx - 128 * k, h_ * .86), (nx - 128 * k, h_ * .24)] + [(nx - 128 * k * math.cos(a), h_ * .24 - 118 * k * math.sin(a)) for a in np.linspace(0, math.pi, 20)] + [(nx + 128 * k, h_ * .86)], (230, 196, 110)); [line(v, (nx, h_ * .24), (nx - 122 * k * math.cos(a), h_ * .24 - 112 * k * math.sin(a)), (120, 150, 140), 5 * k) for a in np.linspace(.1, math.pi - .1, 9)]
    [poly(v, [P_(.60 + .1 * j, .06), P_(.70 + .1 * j, .06), P_(.69 + .1 * j, .13), P_(.65 + .1 * j, .165), P_(.61 + .1 * j, .13)], [(196, 60, 60), (236, 230, 214), (70, 120, 160), (196, 60, 60)][j]) for j in range(4)]
    yb = h_ * .955
    if q > 1: [bizf(v, w_ * a, yb, 1.18 * k, (240, 232, 214), (214, 176, 96) if j else (236, 228, 210), 'corte', j, t) for j, a in enumerate((.17, .265))]
    if q > 3: [bizf(v, w_ * a, yb, 1.16 * k, c, c2, 'dama', j, t) for j, (a, c, c2) in enumerate(((.955, (170, 90, 70), (222, 190, 120)), (.885, (90, 130, 150), (240, 226, 200)), (.81, (206, 150, 70), (150, 70, 90)), (.735, (196, 180, 150), (120, 160, 130)), (.66, (120, 60, 110), (240, 232, 214)), (.575, (222, 206, 176), (176, 60, 70))))]
    if q > 2: teod(v, nx, yb, 1.07 * k, t, hl)
    if cel: tess(im, x0, y0, x1, y1, cel, t)
    rrect(im, x0 - 7, y0 - 7, x1 + 7, y1 + 7, 4, (170, 60, 50), 12); rrect(im, x0 - 16, y0 - 16, x1 + 16, y1 + 16, 6, OURO, 6)
def cenajus(im, x0, y0, x1, y1, t=0.0, cel=0):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1); v = im[y0:y1, x0:x1]; w_, h_ = x1 - x0, y1 - y0; k = h_ / 660; v[:] = (206, 164, 66); cv2.rectangle(v, (0, int(h_ * .86)), (w_, h_), VERDE_B, -1); yb = h_ * .955; [bizf(v, w_ * a, yb, 1.16 * k, c, c2, tp, j, t) for j, (a, c, c2, tp) in enumerate(((.07, (90, 140, 110), WHITE, 'guarda'), (.17, (150, 90, 70), WHITE, 'guarda'), (.29, (240, 232, 214), (236, 228, 210), 'corte'), (.39, (240, 232, 214), (214, 176, 96), 'corte'), (.70, (206, 170, 90), WHITE, 'bispo'), (.82, (240, 234, 220), WHITE, 'bispo'), (.93, (240, 234, 220), WHITE, 'bispo')))]; justi(v, w_ * .54, yb, 1.2 * k, t)
    if cel: tess(im, x0, y0, x1, y1, cel, t)
    rrect(im, x0 - 7, y0 - 7, x1 + 7, y1 + 7, 4, (170, 60, 50), 12); rrect(im, x0 - 16, y0 - 16, x1 + 16, y1 + 16, 6, OURO, 6)
def sanvit(im, x, y, s=1.0):
    """igreja octogonal de tijolo (San Vitale), criação esquemática"""
    c, d = (190, 110, 78), (146, 78, 58); f = lambda a, b: (x + a * s, y - b * s)
    for a0, a1, h, cc in ((-330, -180, 210, d), (-180, 60, 230, c), (60, 230, 210, mix(c, d, .5)), (230, 330, 190, d)): poly(im, [f(a0, 0), f(a1, 0), f(a1, h), f(a0, h)], cc); [rrect(im, *f(a0 + (a1 - a0) * (j + .5) / 2 - 17, 160), *f(a0 + (a1 - a0) * (j + .5) / 2 + 17, 80), 15 * s, (60, 40, 54)) for j in range(2)]
    poly(im, [f(-350, 206), f(350, 186), f(240, 262), f(-240, 270)], (206, 130, 86))
    for a0, a1, cc in ((-220, -120, d), (-120, 60, c), (60, 170, mix(c, d, .5)), (170, 225, d)): poly(im, [f(a0, 240), f(a1, 240), f(a1, 400), f(a0, 400)], cc); rrect(im, *f((a0 + a1) / 2 - 20, 366), *f((a0 + a1) / 2 + 20, 290), 18 * s, (60, 40, 54))
    poly(im, [f(-240, 396), f(245, 396), f(0, 500)], (214, 140, 92)); poly(im, [f(-240, 396), f(-120, 396), f(0, 500)], (180, 106, 72)); line(im, f(0, 500), f(0, 560), OURO, 6 * s); line(im, f(-18, 540), f(18, 540), OURO, 6 * s)
def abside(im, t=0.0, luz=1.0, teo=True, jus=True, cel=6):
    """interior: altar no centro, os dois painéis frente a frente"""
    im[:] = (66, 40, 60); poly(im, [(0, 0), (W, 0), (W, H), (0, H)], (58, 34, 56)); poly(im, [(560, 1080), (560, 420)] + [(960 - 400 * math.cos(a), 420 - 330 * math.sin(a)) for a in np.linspace(0, math.pi, 30)] + [(1360, 1080)], (206, 160, 62)); [circ(im, (960 + (110 + 42 * j) * math.cos(a), 410 + (90 + 36 * j) * math.sin(a)), 5, (250, 226, 150)) for j in range(6) for a in np.linspace(3.3, 6.1, 12 + 3 * j)]
    [(rrect(im, 700 + 200 * k, 440, 820 + 200 * k, 720, 58, (150, 200, 226)), [line(im, (700 + 200 * k, 500 + 44 * j), (820 + 200 * k, 500 + 44 * j), (96, 80, 90), 4) for j in range(5)]) for k in range(3)]; rrect(im, 780, 760, 1140, 880, 3, (236, 226, 210)); rrect(im, 760, 740, 1160, 768, 3, (250, 244, 232)); [vela(im, 830 + 86 * k, 740, .5, t + k) for k in range(4)] if 0 else [(rrect(im, 826 + 86 * k, 690, 840 + 86 * k, 742, 2, (250, 240, 214)), ell(im, (833 + 86 * k, 676), 7, 15 + 3 * math.sin(t * 9 + k), YELLOW)) for k in range(4)]; line(im, (960, 650), (960, 742), OURO, 10); line(im, (930, 676), (990, 676), OURO, 10)
    sr = np.float32([[0, 0], [900, 0], [900, 560], [0, 560]])
    for on, dst, fn in ((jus, [[30, 170], [520, 300], [520, 700], [30, 820]], cenajus), (teo, [[1400, 300], [1890, 170], [1890, 820], [1400, 700]], cenateo)):
        if on:
            tmp = np.zeros((560, 900, 3), np.uint8); fn(tmp, 16, 16, 884, 544, t, cel=cel); M = cv2.getPerspectiveTransform(sr, np.float32(dst)); wp = cv2.warpPerspective(tmp, M, (W, H), flags=cv2.INTER_LINEAR); mk = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(mk, np.int32(dst), 255, AA); im[mk > 0] = wp[mk > 0]
def tessela(im, x, y, s=1.0, c=OURO, a=0, br=0.0):
    f = lambda P_: xf(P_, x, y, s, a); poly(im, f([(-50, -42), (42, -50), (50, 42), (-42, 50)]), mix(c, WHITE, .15 + .5 * br)); poly(im, f([(-42, 50), (50, 42), (56, 62), (-34, 70)]), mix(c, INK, .4)); poly(im, f([(50, 42), (42, -50), (50, -34), (56, 62)]), mix(c, INK, .25)); poly(im, f([(-38, -32), (-8, -36), (-34, 6)]), mix(c, WHITE, .6 + .4 * br))
def concha(im, x, y, s=1.0): poly(im, [(x + 90 * s * math.cos(a), y - 80 * s * math.sin(a)) for a in np.linspace(-.25, math.pi + .25, 24)] + [(x, y + 60 * s)], (196, 176, 190)); [line(im, (x, y + 50 * s), (x + 80 * s * math.cos(a), y - 70 * s * math.sin(a)), (226, 214, 236), 7 * s) for a in np.linspace(.05, 3.1, 8)]; ell(im, (x, y + 6 * s), 34 * s, 22 * s, (244, 236, 250)); circ(im, (x + 6 * s, y), 13 * s, WHITE)
def urso(im, x, y, s=1.0, t=0.0): c = (120, 78, 50); [circ(im, (x + d * 50 * s, y - 54 * s), 22 * s, c) for d in (-1, 1)]; circ(im, (x, y), 74 * s, c); ell(im, (x, y + 22 * s), 38 * s, 28 * s, (190, 146, 104)); ell(im, (x, y + 10 * s), 14 * s, 9 * s, INK); [circ(im, (x + d * 26 * s, y - 14 * s), 7 * s, INK) for d in (-1, 1)]; arc(im, (x, y + 24 * s), 14 * s, 10 * s, 20, 160, INK, 4 * s)
def velona(im, x, y, s=1.0, t=0.0): [circ(im, (x, y - 190 * s), (70 + 34 * k + 6 * math.sin(t * 7)) * s, mix((255, 200, 90), BG, .45 + .2 * k)) for k in (2, 1, 0)]; rrect(im, x - 24 * s, y - 130 * s, x + 24 * s, y, 6 * s, (246, 236, 212)); poly(im, [(x - 17 * s, y - 158 * s), (x + 3 * math.sin(t * 9) * s, y - 236 * s), (x + 17 * s, y - 158 * s), (x, y - 138 * s)], ORANGE); poly(im, [(x - 9 * s, y - 158 * s), (x + 2 * math.sin(t * 9) * s, y - 206 * s), (x + 9 * s, y - 158 * s), (x, y - 144 * s)], YELLOW)

# ---------------- objetos novos (Juízo Final na cúpula: octógono visto de baixo, fatias, figuras maneiristas, afresco; desenhos originais) ----------------
ANELC = ((236, 190, 84), (92, 150, 204), (222, 176, 132), (86, 158, 130), (150, 38, 40)); ANELN = ('ANCIÃOS', 'ANJOS', 'SANTOS', 'VIRTUDES', 'INFERNO'); ANELR = (.14, .32, .49, .66, .81, 1.0)
TIJ = (196, 88, 58); PEDR = (238, 226, 206)
def octo(cx, cy, r, a0=22.5, n=8): return [(cx + r * math.cos(math.radians(a0 + 360 / n * k)), cy + r * math.sin(math.radians(a0 + 360 / n * k))) for k in range(n)]
def asaz(im, x, y, s, d, c, t=0.0):
    b = 6 * math.sin(t * 4 + x) * s
    for k in range(4): poly(im, [(x, y + 10 * k * s), (x + d * (40 + 8 * k) * s, y - (44 - 22 * k) * s + b), (x + d * (74 - 9 * k) * s, y - (56 - 34 * k) * s + b), (x + d * (58 - 6 * k) * s, y - (8 - 22 * k) * s + b), (x, y + (22 + 10 * k) * s)], mix(c, INK, .07 * k))
def chifr(im, x, y, s, c=(240, 216, 170)): [poly(im, [(x + d * 10 * s, y - 14 * s), (x + d * 24 * s, y - 20 * s), (x + d * 30 * s, y - 48 * s)], c) for d in (-1, 1)]
def figz(im, x, y, s=1.0, k='santo', t=0.0, i=0, c=None, d=1):
    """figura maneirista, corpo em S, pés em y (altura ~230*s). k: anciao anjo santo virtude diabo alma cristo maria joao adao eva fe caridade esperanca tempo morte criança"""
    sk = [(232, 188, 152), (214, 160, 120), (240, 204, 172), (190, 136, 100)][i % 4]; c = c or {'anciao': (240, 232, 214), 'anjo': [(236, 150, 120), (120, 170, 220), (240, 206, 120)][i % 3], 'santo': [(190, 70, 60), (70, 110, 180), (224, 170, 70), (90, 140, 96)][i % 4], 'estacao': [(240, 150, 160), (240, 206, 90), (220, 120, 60)][i % 3], 'virtude': [(90, 170, 150), (230, 160, 90), (200, 120, 160)][i % 3], 'cristo': (250, 248, 240), 'maria': (60, 100, 190), 'joao': (150, 104, 62), 'fe': (244, 240, 230), 'caridade': (214, 52, 52), 'esperanca': (80, 160, 90), 'tempo': (150, 140, 170)}.get(k, sk)
    z = math.sin(t * 2.2 + i * 1.7); f = lambda a, b: (x + d * a * s, y + b * s); dk = mix(c, INK, .3); lt = mix(c, WHITE, .28)
    nu = k in ('diabo', 'alma', 'adao', 'eva', 'morte', 'crianca')
    if k == 'diabo': sk = c = [(150, 52, 44), (92, 110, 70), (120, 60, 110)][i % 3]; asaz(im, *f(-8, -150), s * .9, -d, mix(c, INK, .5), t); asaz(im, *f(8, -150), s * .9, d, mix(c, INK, .45), t)
    if k == 'morte': sk = c = (232, 226, 206)
    if k == 'anjo': asaz(im, *f(-10, -156), s * 1.1, -d, (246, 236, 220), t); asaz(im, *f(10, -156), s * 1.1, d, (255, 248, 236), t)
    H_ = f(16 + 3 * z, -204)
    if k in ('santo', 'maria', 'joao', 'virtude', 'fe', 'caridade', 'esperanca'): circ(im, H_, 32 * s, mix(OURO, WHITE, .1)); circ(im, H_, 32 * s, mix(OURO, BROWN, .4), 3 * s)
    if k == 'cristo': [circ(im, (H_[0], H_[1]), (70 - 18 * j) * s, mix((255, 236, 150), OURO, .6 - .2 * j)) for j in range(3)]
    ab = {'cristo': ((-84, -176 + 5 * z), (92, -182 - 5 * z)), 'maria': ((22, -140), (30, -146)), 'joao': ((-46, -120), (70, -190)), 'anjo': ((-52, -176), (66, -150 + 8 * z)), 'anciao': ((-44, -110), (56, -170 + 6 * z)), 'diabo': ((-60, -190 + 14 * z), (66, -170 - 14 * z)), 'alma': ((-50, -226 + 10 * z), (56, -222 - 10 * z)), 'caridade': ((-48, -110), (34, -146)), 'fe': ((-46, -110), (56, -176)), 'esperanca': ((20, -150), (60, -210)), 'tempo': ((-50, -120), (62, -150))}.get(k, ((-46, -112 + 5 * z), (58, -172 + 8 * z)))
    line(im, f(-24, -166), f(*ab[0]), mix(sk if nu else dk, INK, .12), 15 * s); circ(im, f(*ab[0]), 9 * s, mix(sk, INK, .1))
    if nu:
        for e, q in ((-1, -26), (1, 30)): pline(im, [f(e * 11, -90), f(q + e * 8, -48 + 6 * z * e), f(q * .5 + e * 10, -4)], mix(sk, INK, .14 if e < 0 else 0), 20 * s)
        if k == 'morte': line(im, f(0, -90), f(8, -176), c, 9 * s); [line(im, f(-18, -168 + 15 * j), f(30, -170 + 15 * j), c, 6 * s) for j in range(4)]
        else: poly(im, [f(-27, -172), f(34, -176), f(22, -118), f(26, -82), f(-24, -82), f(-20, -124)], sk); poly(im, [f(-26, -98), f(28, -100), f(26, -66), f(-26, -62)], (92, 128, 70) if k in ('adao', 'eva') else mix(sk, INK, .3))
    else:
        poly(im, [f(-28, -172), f(38, -176), f(24, -120), f(44, -60), f(50 + 5 * z, -4), f(-44 + 5 * z, -4), f(-18, -66), f(-22, -126)], c); poly(im, [f(-28, -172), f(-4, -174), f(-8, -120), f(6, -60), f(-10 + 5 * z, -4), f(-44 + 5 * z, -4), f(-18, -66), f(-22, -126)], dk)
        poly(im, [f(-30, -160), f(-8, -172), f(40, -110), f(34, -84), f(-12, -110)], lt); [line(im, f(10 + 12 * j, -100), f(14 + 13 * j + 5 * z, -10), dk, 3 * s) for j in range(3)]
    line(im, f(6, -174), f(14, -188), mix(sk, INK, .15), 14 * s); line(im, f(30, -166), f(*ab[1]), sk if nu else c, 15 * s); circ(im, f(*ab[1]), 9.5 * s, sk)
    hc = {'anciao': (244, 244, 248), 'tempo': (236, 236, 240), 'cristo': (120, 76, 44), 'maria': (250, 246, 240), 'morte': c}.get(k, [(70, 44, 32), (150, 96, 50), (40, 30, 34), (196, 150, 80)][i % 4])
    if k not in ('morte', 'diabo'): circ(im, (H_[0] - d * 3 * s, H_[1] - 4 * s), 23 * s, hc)
    if k in ('maria', 'eva', 'fe', 'caridade', 'esperanca', 'virtude', 'cristo'): poly(im, [(H_[0] - 24 * s, H_[1] - 6 * s), (H_[0] + 22 * s, H_[1] - 6 * s), (H_[0] + 23 * s, H_[1] + 26 * s), (H_[0] - 28 * s, H_[1] + 30 * s)], hc)
    ell(im, (H_[0] + d * 2 * s, H_[1] + 1 * s), 16 * s, 20 * s, sk)
    if k in ('anciao', 'tempo', 'cristo', 'joao') or (k == 'santo' and i % 2 == 0): poly(im, [(H_[0] + d * 2 * s + 16 * s * math.cos(a), H_[1] + 6 * s + (34 if k in ('anciao', 'tempo') else 21) * s * math.sin(a)) for a in np.linspace(0, math.pi, 10)], hc); ell(im, (H_[0] + d * 3 * s, H_[1] + 3 * s), 12 * s, 8 * s, sk)
    if s > .3:
        [line(im, (H_[0] + (d * 3 + e * 8 - 4) * s, H_[1]), (H_[0] + (d * 3 + e * 8 + 4) * s, H_[1]), INK, 2.5 * s) if k == 'estacao' else circ(im, (H_[0] + (d * 3 + e * 7) * s, H_[1] - 2 * s), (4.5 if k == 'morte' else 2.6) * s, INK if k != 'diabo' else YELLOW) for e in (-1, 1)]
        if k in ('alma', 'diabo'): ell(im, (H_[0] + d * 3 * s, H_[1] + 10 * s), 5 * s, 6 * s, (90, 24, 24))
    if k == 'anciao': coroa(im, H_[0], H_[1] - 18 * s, .24 * s)
    if k == 'diabo': chifr(im, H_[0], H_[1], s)
    if k == 'adao': line(im, f(58, -172), f(64, -60), BROWN, 6 * s)
    if k == 'joao': line(im, f(70, -262), f(70, -20), (190, 140, 80), 6 * s); line(im, f(54, -236), f(86, -236), (190, 140, 80), 6 * s)
    if k == 'fe': line(im, f(56, -250), f(56, -120), OURO, 8 * s); line(im, f(36, -222), f(76, -222), OURO, 8 * s)
    if k == 'caridade': coracao(im, *f(44, -156), .20 * s * (1 + .08 * math.sin(t * 6)), (255, 120, 90))
    if k == 'tempo': asaz(im, *f(-20, -150), s * .9, -d, (170, 160, 190), t); ampulheta(im, *f(66, -166), .24 * s, (t * .2) % 1)
    if k == 'morte': line(im, f(62, -10), f(58, -240), BROWN, 7 * s); pline(im, [f(58, -236), f(30, -262), f(-10, -262), f(-34, -240)], SILVER, 10 * s)
KRING = ('anciao', 'anjo', 'santo', 'virtude', 'diabo'); NRING = (3, 4, 6, 5, 8)
@lru_cache(48)
def _cupz(R, on, hl, hs, luz, cor):
    """octógono visto de baixo; on = quantos anéis pintados (de dentro para fora), hl = anel aceso (-1), hs = fatia acesa (-1); fatia 0 = Cristo, embaixo"""
    n = 2 * R + 60; c = n / 2; im = np.zeros((n, n, 3), np.uint8); im[:] = 1; P0 = lambda r, a: (c + r * math.cos(math.radians(a)), c + r * math.sin(math.radians(a))); poly(im, octo(c, c, R + 24), mix(PEDR, INK, .35)); poly(im, octo(c, c, R + 12), PEDR)
    for s_ in range(8):
        a0, a1 = 67.5 + 45 * s_, 112.5 + 45 * s_; am = 90 + 45 * s_
        for g in range(4, -1, -1):
            r0, r1 = ANELR[g] * R, ANELR[g + 1] * R; pint = g < on; cc = ANELC[g] if not (s_ == 0 and g == 4) else (110, 100, 150)
            if not pint: cc = (232, 228, 220)
            cc = mix(cc, INK, .12 * (s_ % 2)); dim = (hl >= 0 and hl != g) or (hs >= 0 and hs != s_)
            if dim: cc = mix(cc, INK, .62)
            poly(im, [P0(r0, a0), P0(r1, a0), P0(r1, a1), P0(r0, a1)], cc)
            if pint:
                m = NRING[g]; h = (r1 - r0) * .84
                for j in range(m):
                    q = (j + .5) / m; b = lp2(P0(r1, a0), P0(r1, a1), .06 + .88 * q); ap = math.cos(math.radians(22.5)); e = (math.cos(math.radians(am)), math.sin(math.radians(am))); b = (b[0] - e[0] * (r1 - r0) * .10 * ap, b[1] - e[1] * (r1 - r0) * .10 * ap); tp = (b[0] - e[0] * h * .8, b[1] - e[1] * h * .8); w_ = h * .13; pr = (-e[1], e[0])
                    fc = {0: (250, 246, 236), 1: ((250, 236, 214), (240, 160, 130), (246, 210, 120))[j % 3], 2: ((186, 60, 54), (64, 100, 176), (240, 220, 180), (80, 130, 90))[j % 4], 3: ((240, 200, 120), (230, 240, 230), (220, 120, 100))[j % 3], 4: ((236, 176, 140), (60, 26, 30), (240, 110, 50))[j % 3]}[g]
                    if s_ == 0 and g == 4: fc = (214, 206, 226)
                    if dim: fc = mix(fc, INK, .62)
                    poly(im, [(b[0] + pr[0] * w_ * 1.3, b[1] + pr[1] * w_ * 1.3), (b[0] - pr[0] * w_ * 1.3, b[1] - pr[1] * w_ * 1.3), (tp[0] - pr[0] * w_ * .7, tp[1] - pr[1] * w_ * .7), (tp[0] + pr[0] * w_ * .7, tp[1] + pr[1] * w_ * .7)], fc); circ(im, (tp[0] - e[0] * w_ * .8, tp[1] - e[1] * w_ * .8), w_ * .95, mix((236, 190, 150), INK, .62 if dim else 0))
                    if g == 1: [poly(im, [tp, (tp[0] + pr[0] * w_ * 3 * z - e[0] * w_, tp[1] + pr[1] * w_ * 3 * z - e[1] * w_), (tp[0] + e[0] * w_ * 2.4, tp[1] + e[1] * w_ * 2.4)], mix((255, 250, 240), INK, .62 if dim else 0)) for z in (-1, 1)]
        if s_ == 0 and on > 2:
            p = P0(R * .50, am); dim = (hl >= 0) or (hs > 0)
            if not dim: circ(im, p, R * .105, (255, 236, 150)); circ(im, p, R * .075, (255, 250, 220)); poly(im, [(p[0] - R * .02, p[1] - R * .03), (p[0] + R * .02, p[1] - R * .03), (p[0] + R * .035, p[1] + R * .06), (p[0] - R * .035, p[1] + R * .06)], (250, 250, 250)); poly(im, [(p[0] - R * .035, p[1] + R * .06), (p[0] - R * .02, p[1] - R * .03), (p[0] - R * .004, p[1] + R * .06)], (176, 172, 180)); circ(im, (p[0], p[1] - R * .045), R * .018, (150, 100, 70)); line(im, (p[0] - R * .055, p[1] - R * .035), (p[0] + R * .055, p[1] - R * .035), (236, 200, 170), R * .014)
    for s_ in range(8): line(im, P0(R * .13, 67.5 + 45 * s_), P0(R + 4, 67.5 + 45 * s_), mix(PEDR, BROWN, .25), max(3, R * .014))
    [poly(im, octo(c, c, R * q), mix(PEDR, BROWN, .3), max(2, R * .009)) for q in ANELR[1:]]; poly(im, octo(c, c, R * .15), PEDR); poly(im, octo(c, c, R * .125), (255, 246, 206) if luz else (120, 150, 190)); return im
def cupz(im, cx, cy, R, rot=0.0, on=5, hl=-1, hs=-1, luz=1, q=1.0):
    """desenha a cúpula vista de baixo, girando; q = tamanho (0 a 1)"""
    b = _cupz(int(R), on, hl, hs, luz, BG); n = b.shape[0]; k = max(.03, q); m = int(n * k); M = cv2.getRotationMatrix2D((n / 2, n / 2), rot, k); M[:, 2] += m / 2 - n / 2; r = cv2.warpAffine(b, M, (m, m), flags=cv2.INTER_LINEAR if k > .5 else cv2.INTER_AREA); x0, y0 = int(cx - m / 2), int(cy - m / 2); a0, b0 = max(0, x0), max(0, y0); a1, b1 = min(im.shape[1], x0 + m), min(im.shape[0], y0 + m)
    if a1 > a0 and b1 > b0:
        mk = np.zeros((m, m), np.uint8); cv2.fillPoly(mk, [np.array([Q(p) for p in octo(m / 2, m / 2, (R + 23) * k, 22.5 - rot)], np.int32)], 255, AA, SH); a = (mk[b0 - y0:b1 - y0, a0 - x0:a1 - x0, None] / 255.).astype(np.float32); reg = im[b0:b1, a0:a1]; reg[:] = (r[b0 - y0:b1 - y0, a0 - x0:a1 - x0] * a + reg * (1 - a)).astype(np.uint8)
def fatiaz(im, cx, y0, y1, w0, w1, t=0.0, cristo=False, on=5, hl=-1, rot=True, x_r=None):
    """uma fatia em pé: topo estreito, base larga; on = faixas à mostra (de cima para baixo)"""
    im0 = im; xa, xb, ya, yb_ = max(0, int(cx - w1 / 2 - 40)), min(im.shape[1], int(cx + w1 / 2 + 40)), max(0, int(y0)), min(im.shape[0], int(y1) + 4); im = im0.copy()
    Y = [lerp(y0, y1, q) for q in (0, .17, .37, .58, .77, 1)]; wd = lambda y: lerp(w0, w1, ((y - y0) / (y1 - y0)) ** .8)
    for g in range(5):
        a, b = Y[g], Y[g + 1]; cc = ANELC[g] if not (cristo and g == 4) else (104, 94, 146)
        if g >= on: cc = (226, 222, 214)
        dim = hl >= 0 and hl != g
        if dim: cc = mix(cc, INK, .6)
        poly(im, [(cx - wd(a) / 2, a), (cx + wd(a) / 2, a), (cx + wd(b) / 2, b), (cx - wd(b) / 2, b)], cc)
        if g < on and not dim:
            n = (3, 3, 4, 3, 5)[g]; s = (b - a) / 250; W_ = wd((a + b) / 2) * .86; kk = KRING[g]
            if cristo and g in (1, 2): n = 2
            for j in range(n):
                x = cx + W_ * ((j + .5) / n - .5) if n > 1 else cx
                if cristo and g in (1, 2): x = cx + (j * 2 - 1) * W_ * .40
                k = kk if not (cristo and g >= 3) else (('fe', 'caridade', 'esperanca')[j] if g == 3 else ('tempo', 'estacao', 'estacao', 'estacao', 'morte')[j])
                if g == 4 and not cristo and j % 2 == 0: k = 'alma'
                figz(im, x, b - 6 * s - (5 * abs(math.sin(t * 3 + j)) if g == 4 else 0), s, k, t, j + g, d=1 if j % 2 else -1)
            if g == 4 and not cristo: [chama_(im, cx + W_ * (q - .5), b, .34 * s * 1.6, t + q * 7) for q in (.08, .3, .52, .74, .95)]
        line(im, (cx - wd(b) / 2, b), (cx + wd(b) / 2, b), PEDR, 6)
    mk = np.zeros(im.shape[:2], np.uint8); e_ = [(cx - wd(y) / 2, y) for y in np.linspace(y0, y1, 16)]; cv2.fillPoly(mk, [np.array([Q(p) for p in e_ + [(2 * cx - a, b) for a, b in e_[::-1]]], np.int32)], 255, AA, SH); m_ = mk[ya:yb_, xa:xb] > 127; im0[ya:yb_, xa:xb][m_] = im[ya:yb_, xa:xb][m_]; im = im0
    if cristo and on > 2 and hl < 0: s = (Y[3] - Y[1]) / 270; figz(im, cx, Y[3] - 16, s, 'cristo', t)
    [line(im, (cx + d * w0 / 2, y0), (cx + d * w1 / 2, y1), PEDR, 12) for d in ()]; pts = [(cx - wd(y) / 2, y) for y in np.linspace(y0, y1, 16)]; pline(im, pts, PEDR, 12); pline(im, [(2 * cx - a, b) for a, b in pts], PEDR, 12); line(im, (cx - w0 / 2, y0), (cx + w0 / 2, y0), PEDR, 10)
def duomo(im, x, y, s=1.0, corte=0.0, branca=False, sol=True):
    """catedral de Florença em esquema próprio: tambor, cúpula ogival de tijolo com nervuras, lanterna; corte > 0 abre a parede e mostra o interior"""
    f = lambda a, b: (x + a * s, y - b * s); w = lambda q: 230 * math.sqrt(max(0, 1 - (q * .965) ** 2)); pf = lambda e, n=26: [f(e * w(q), 250 + 300 * q) for q in np.linspace(0, 1, n)]
    [(rrect(im, *f(a - 74, 190), *f(a + 74, 0), 3, mix(PEDR, INK, .1)), poly(im, [f(a + 80 * math.cos(z), 190 + 60 * math.sin(z)) for z in np.linspace(0, math.pi, 16)], TIJ)) for a in (-270, 270)]; rrect(im, *f(-250, 262), *f(250, 0), 3, PEDR); [rrect(im, *f(-250, h + 9), *f(250, h), 0, (120, 146, 126)) for h in (176, 40, 246)]; [(circ(im, f(a, 212), 24 * s, (120, 146, 126)), circ(im, f(a, 212), 17 * s, (50, 44, 66))) for a in (-170, 0, 170)]; [rrect(im, *f(a - 24, 150), *f(a + 24, 50), 22 * s, (66, 54, 74)) for a in (-150, 0, 150)]
    poly(im, pf(-1) + pf(1)[::-1], TIJ); poly(im, pf(-1) + [f(-w(q) * .42, 250 + 300 * q) for q in np.linspace(1, 0, 26)], mix(TIJ, INK, .24)); poly(im, pf(1) + [f(w(q) * .42, 250 + 300 * q) for q in np.linspace(1, 0, 26)], mix(TIJ, WHITE, .12)); [pline(im, [f(k * w(q), 250 + 300 * q) for q in np.linspace(0, 1, 26)], PEDR, 11 * s) for k in (-1, -.42, .42, 1)]; [line(im, f(k * 1.0, 300 + 60 * j), f(k + 8, 300 + 60 * j), mix(TIJ, INK, .5), 5 * s) for j in range(3) for k in (-140, 0, 140)]
    if corte > .02:
        W_ = 200 * corte; v = [f(-W_ * math.sqrt(max(0, 1 - q * q)), 262 + 250 * q) for q in np.linspace(0, 1, 20)] + [f(W_ * math.sqrt(max(0, 1 - q * q)), 262 + 250 * q) for q in np.linspace(1, 0, 20)]; poly(im, v, (236, 232, 222) if branca else (70, 60, 100))
        if not branca:
            for g in range(5): q0, q1 = 1 - (g + .0) / 5, 1 - (g + 1) / 5; poly(im, [f(e * W_ * .97 * math.sqrt(max(0, 1 - q * q)), 262 + 250 * q) for e, q in [(-1, q0), (-1, q1), (1, q1), (1, q0)]], ANELC[g])
        pline(im, v, PEDR, 9 * s)
    rrect(im, *f(-44, 566), *f(44, 540), 3, PEDR); rrect(im, *f(-28, 640), *f(28, 560), 3, PEDR); [rrect(im, *f(a - 5, 630), *f(a + 5, 570), 4, (66, 54, 74)) for a in (-14, 14)]; poly(im, [f(-34, 638), f(34, 638), f(0, 706)], mix(PEDR, WHITE, .4)); circ(im, f(0, 716), 11 * s, YELLOW); line(im, f(0, 716), f(0, 752), YELLOW, 5 * s); line(im, f(-10, 740), f(10, 740), YELLOW, 5 * s)
def aluno_(im, x, y, s=1.0, t=0.0, c=PURPLE, sk=(150, 98, 68)):
    """estudante de costas, cabeça para trás, olhando para cima"""
    [rrect(im, x + d * 20 * s - 15 * s, y - 100 * s, x + d * 20 * s + 15 * s, y, 8 * s, (44, 54, 90)) for d in (-1, 1)]; [ell(im, (x + d * 22 * s, y), 22 * s, 9 * s, WHITE) for d in (-1, 1)]; [line(im, (x + d * 46 * s, y - 206 * s), (x + d * 58 * s, y - 110 * s), mix(c, INK, .2), 22 * s) for d in (-1, 1)]; rrect(im, x - 50 * s, y - 226 * s, x + 50 * s, y - 84 * s, 24 * s, c); rrect(im, x - 36 * s, y - 212 * s, x + 36 * s, y - 104 * s, 18 * s, ORANGE); rrect(im, x - 24 * s, y - 156 * s, x + 24 * s, y - 116 * s, 8 * s, mix(ORANGE, INK, .25)); rrect(im, x - 12 * s, y - 246 * s, x + 12 * s, y - 220 * s, 5 * s, sk); circ(im, (x, y - 262 * s), 36 * s, (40, 28, 30)); [ell(im, (x + d * 36 * s, y - 256 * s), 7 * s, 11 * s, sk) for d in (-1, 1)]
def nave_(im, t=0.0):
    """chão e pilares da igreja, para quem olha de baixo"""
    bgfill_ = lambda c, a, b: cv2.rectangle(im, (0, a), (W, b), c, -1); im[:] = (44, 34, 52); bgfill_((120, 92, 84), 820, H); [line(im, (960 + 90 * k, 820), (960 + 330 * k, H), (92, 68, 66), 5) for k in range(-9, 10)]; [line(im, (0, y), (W, y), (92, 68, 66), 5) for y in (850, 900, 980)]
    for d in (-1, 1): [(rrect(im, 960 + d * a - w_ / 2, 60, 960 + d * a + w_ / 2, 850 + e, 0, mix(PEDR, INK, .3 + .1 * (e < 10))), rrect(im, 960 + d * a - w_ / 2 + 16, 60, 960 + d * a - w_ / 2 + 30, 840 + e, 0, mix(PEDR, INK, .48)), rrect(im, 960 + d * a - w_ * .65, 40, 960 + d * a + w_ * .65, 84, 3, mix(PEDR, INK, .2))) for a, w_, e in ((640, 90, 0), (850, 130, 60))]
def lucif(im, x, y, s=1.0, t=0.0):
    """Lúcifer gigante, criação nossa: meio corpo saindo do fogo"""
    b = 5 * math.sin(t * 1.6) * s; c = (112, 34, 40); dk = mix(c, INK, .45); hy = y - 330 * s + b
    for d in (-1, 1):
        poly(im, [(x + d * 90 * s, y - 210 * s), (x + d * 250 * s, y - (390 + 16 * math.sin(t * 2)) * s), (x + d * 420 * s, y - (330 + 26 * math.sin(t * 2)) * s), (x + d * 360 * s, y - 240 * s), (x + d * 330 * s, y - 160 * s), (x + d * 250 * s, y - 170 * s), (x + d * 180 * s, y - 90 * s)], dk); [line(im, (x + d * 100 * s, y - 200 * s), (x + d * a * s, y - h * s), mix(c, WHITE, .12), 6 * s) for a, h in ((400, 326), (340, 240), (250, 172))]
    poly(im, [(x - 150 * s, y - 220 * s), (x - 60 * s, y - 262 * s), (x + 60 * s, y - 262 * s), (x + 150 * s, y - 220 * s), (x + 120 * s, y), (x - 120 * s, y)], c); [arc(im, (x + d * 48 * s, y - 186 * s), 52 * s, 36 * s, 20, 160, dk, 7 * s) for d in (-1, 1)]; [line(im, (x - 40 * s, y - (120 - 34 * k) * s), (x + 40 * s, y - (120 - 34 * k) * s), dk, 6 * s) for k in range(3)]
    for d in (-1, 1): z = 12 * math.sin(t * 2 + d) * s; pline(im, [(x + d * 136 * s, y - 206 * s), (x + d * 226 * s, y - 120 * s + z), (x + d * 206 * s, y - 226 * s + z)], c, 44 * s); figz(im, x + d * 208 * s, y - 206 * s + z, .62 * s, 'alma', t * 1.6, d + 2, d=d); circ(im, (x + d * 206 * s, y - 232 * s + z), 27 * s, mix(c, WHITE, .1))
    [poly(im, [(x + d * 46 * s, hy - 52 * s), (x + d * 78 * s, hy - 40 * s), (x + d * 150 * s, hy - 130 * s), (x + d * 124 * s, hy - 190 * s), (x + d * 112 * s, hy - 122 * s)], (226, 204, 164)) for d in (-1, 1)]; ell(im, (x, hy), 84 * s, 92 * s, c); poly(im, [(x - 60 * s, hy + 50 * s), (x + 60 * s, hy + 50 * s), (x, hy + 128 * s)], dk)
    [(poly(im, [(x + d * 16 * s, hy - 6 * s), (x + d * 58 * s, hy - 26 * s), (x + d * 50 * s, hy + 6 * s)], YELLOW), circ(im, (x + d * 40 * s, hy - 7 * s), 6 * s, INK), line(im, (x + d * 10 * s, hy - 20 * s), (x + d * 64 * s, hy - 46 * s), dk, 13 * s)) for d in (-1, 1)]; m = 15 + 9 * abs(math.sin(t * 2)); ell(im, (x, hy + 46 * s), 42 * s, m * s, (40, 8, 12)); [poly(im, [(x + a * s, hy + (46 - m * .8) * s), (x + (a + 12) * s, hy + (46 - m * .8) * s), (x + (a + 6) * s, hy + (62 - m * .8) * s)], WHITE) for a in (-32, -14, 4, 22)]
def corte_(im, x, y, w, h, q, seco=False, t=0.0, solta=0.0):
    """corte da parede: pedra, massa e tinta. q = tinta chegando; afresco: a cor entra na massa; a seco: fica na superfície e descasca (solta)"""
    x0 = x - w / 2; rrect(im, x0, y, x0 + w, y + h, 10, (112, 100, 100)); [rrect(im, x0 + 12 + (k % 4) * (w - 24) / 4 + (18 if k // 4 % 2 else 0), y + h * .56 + 6 + (k // 4) * h * .21, min(x0 + w - 12, x0 + 4 + (k % 4 + 1) * (w - 24) / 4 + (18 if k // 4 % 2 else 0)), y + h * .56 + (k // 4 + 1) * h * .21, 8, (142, 128, 124)) for k in range(8)]
    rrect(im, x0, y, x0 + w, y + h * .56, 10, (238, 228, 208) if seco else (206, 206, 204)); R_ = np.random.RandomState(5); cs = ((214, 62, 56), (54, 104, 190), (236, 176, 60), (70, 150, 100))
    if not seco: [ell(im, (x0 + w * a, y + h * .5 * b + 6 * math.sin(t * 2 + a * 20)), 7, 10, (150, 190, 216)) for a, b in R_.uniform(.05, .95, (26, 2))]
    for k in range(90):
        a, b, e = R_.uniform(0, 1), R_.uniform(0, 1), R_.uniform(0, .5); p = clamp(q * 1.6 - e); px = x0 + 14 + a * (w - 28); ci = cs[int(a * 4) % 4]
        if p <= 0: continue
        if not seco: circ(im, (px, y - 26 * (1 - p) + (14 + b * h * .40) * eo(p)), 8, ci)
    if seco and q > .02:
        for k in range(12):
            a = k / 12; ps = w / 12; g_ = clamp(solta * 2.2 - (k * 5 % 12) / 10) if k * 5 % 12 < 8 else 0
            if clamp(q * 1.4 - a * .4) > .2: poly(im, xf([(-ps / 2, -8), (ps / 2, -8), (ps / 2, 8), (-ps / 2, 8)], x0 + ps * (k + .5) + 40 * g_ * math.sin(k), y - 8 - (30 * math.sin(math.pi * min(1, g_ * 1.2)) if g_ < .8 else 0) - 120 * g_ * 0 + (h + 40) * g_ ** 2, 1, 160 * g_), cs[int(a * 4)]) if g_ < .99 else None
def pincel_(im, x, y, s=1.0, a=30, c=RED): f = lambda p: xf(p, x, y, s, a); poly(im, f([(-9, -60), (9, -60), (6, -250), (-6, -250)]), (176, 120, 70)); poly(im, f([(-15, -60), (15, -60), (15, -36), (-15, -36)]), SILVER); poly(im, f([(-15, -36), (15, -36), (13, -10), (0, 8), (-13, -10)]), c)
def andaime(im, x, y, w, h, n=3, q=1.0, t=0.0, gente_=True):
    """andaime de madeira que sobe; pintores nos andares"""
    M_ = (150, 104, 62); hh = h * q; [line(im, (x + e * w / 2, y), (x + e * w / 2, y - hh), M_, 13) for e in (-1, -.33, .33, 1)]
    for k in range(1, n + 1):
        yy = y - h * k / n
        if h * k / n <= hh + 1: rrect(im, x - w / 2 - 20, yy, x + w / 2 + 20, yy + 15, 3, mix(M_, WHITE, .16)); [line(im, (x + e * w / 2, yy + h / n), (x + (e + .66) * w / 2, yy + 14), mix(M_, INK, .3), 7) for e in (-1, .33)]
        if gente_ and h * k / n <= hh + 1: antigo(im, x + (-.4 + .45 * (k % 3)) * w * .5, yy, .55 * (h / n) / 180, 'aponta2', 1 if k % 2 else -1, t + k, [(80, 110, 170), (170, 80, 60), (90, 140, 96)][k % 3], YELLOW, SKINS[3], i=k)
def retr(im, x, y, s=1.0, k='vasari', t=0.0, mood='neutro'):
    """bustos originais: vasari | zuccari | borghini | cosme | francisco | lasca | critico | brunel"""
    sk = (228, 184, 146); hx, hy = x, y - 96 * s; c, cab, hc = {'vasari': ((40, 36, 48), 'barba', (120, 90, 66)), 'zuccari': ((120, 44, 60), 'barba', (84, 50, 34)), 'borghini': ((94, 68, 52), 'curto', (110, 92, 80)), 'cosme': ((140, 150, 170), 'barba', (52, 38, 34)), 'francisco': ((36, 70, 90), 'barba', (92, 58, 36)), 'lasca': ((60, 110, 80), 'barba', (70, 50, 40)), 'protest': ((36, 36, 46), 'curto', (120, 80, 50)), 'critico': ((70, 76, 96), 'curto', (150, 150, 156)), 'brunel': ((170, 60, 48), 'curto', (90, 60, 40))}[k]
    busto(im, x, y, s, c, sk, cab, mood, t, c, hc)
    if k in ('vasari', 'zuccari', 'francisco', 'lasca'): cc = {'vasari': (28, 26, 36), 'zuccari': (170, 50, 56), 'francisco': (24, 46, 62), 'lasca': (40, 80, 58)}[k]; ell(im, (hx + 10 * s, hy - 70 * s), 92 * s, 34 * s, cc, -6); ell(im, (hx + 26 * s, hy - 84 * s), 70 * s, 26 * s, mix(cc, WHITE, .12), -8)
    if k in ('vasari', 'zuccari', 'cosme', 'francisco', 'lasca'): [ell(im, (x + a * s, y + (12 + 6 * math.cos(a / 30)) * s), 17 * s, 13 * s, WHITE) for a in range(-60, 61, 20)]
    if k == 'borghini': ell(im, (hx, hy - 72 * s), 40 * s, 14 * s, sk); poly(im, [(x - 96 * s, y + 6 * s), (x - 40 * s, y - 22 * s), (x, y + 40 * s), (x + 40 * s, y - 22 * s), (x + 96 * s, y + 6 * s), (x, y + 84 * s)], (70, 48, 38))
    if k == 'cosme': [pline(im, [(x + d * 60 * s, y + 40 * s), (x + d * 90 * s, y + 110 * s), (x + d * 80 * s, y + 188 * s)], (90, 98, 118), 6 * s) for d in (-1, 1)]; arc(im, (x, y + 20 * s), 84 * s, 92 * s, 10, 170, GOLD, 10 * s); circ(im, (x, y + 114 * s), 17 * s, GOLD)
    if k == 'protest': [poly(im, [(x + d * 4 * s, y + 6 * s), (x + d * 46 * s, y - 6 * s), (x + d * 40 * s, y + 66 * s), (x + d * 8 * s, y + 66 * s)], WHITE) for d in (-1, 1)]
    if k == 'critico': [circ(im, (hx + d * 27 * s, hy - 1 * s), 21 * s, INK, 5 * s) for d in (-1, 1)]; line(im, (hx - 7 * s, hy - 2 * s), (hx + 7 * s, hy - 2 * s), INK, 5 * s); poly(im, [(x - 15 * s, y + 30 * s), (x + 15 * s, y + 30 * s), (x + 20 * s, y + 140 * s), (x, y + 164 * s), (x - 20 * s, y + 140 * s)], RED)
    if k == 'brunel': arc(im, (hx, hy - 28 * s), 66 * s, 60 * s, 180, 360, (170, 60, 48), 40 * s)
def escudo_m(im, x, y, s=1.0):
    """escudo com bolas, simplificado (Médici)"""
    poly(im, [(x + 92 * s * math.cos(a), y + 116 * s * math.sin(a)) for a in np.linspace(0, 6.28, 40)], GOLD); poly(im, [(x + 80 * s * math.cos(a), y + 104 * s * math.sin(a)) for a in np.linspace(0, 6.28, 40)], mix(GOLD, WHITE, .4)); [circ(im, (x + a * s, y + b * s), 19 * s, (200, 44, 48) if k else (50, 90, 180)) for k, (a, b) in enumerate(((0, -66), (-44, -34), (44, -34), (-38, 24), (38, 24), (0, 64)))]

# ---------------- objetos novos (Cúpula de Brunelleschi: canteiro, duas cascas, espinha de peixe, guincho; desenhos originais) ----------------
MADE = (150, 104, 62)
def _dw(q): return 230 * math.sqrt(max(0, 1 - (q * .965) ** 2))
def domoq(im, x, y, s=1.0, q=1.0, lant=1.0, buraco=True):
    """catedral com a cúpula construída até a fração q (0 = só o tambor, com buraco); lant = lanterna"""
    f = lambda a, b: (x + a * s, y - b * s); qs = np.linspace(0, q, 24) if q > .01 else [0]
    [(rrect(im, *f(a - 74, 190), *f(a + 74, 0), 3, mix(PEDR, INK, .1)), poly(im, [f(a + 80 * math.cos(z), 190 + 60 * math.sin(z)) for z in np.linspace(0, math.pi, 16)], TIJ)) for a in (-270, 270)]
    if q < .98: t_ = _dw(q) if q > .01 else 236; ell(im, f(0, 252 + 300 * q), t_ * s, (26 + 8 * (1 - q)) * s, (44, 36, 50))
    if q > .01:
        L_ = lambda k: [f(k * _dw(z), 250 + 300 * z) for z in qs]; poly(im, L_(-1) + L_(1)[::-1], TIJ); poly(im, L_(-1) + L_(-.42)[::-1], mix(TIJ, INK, .24)); poly(im, L_(1) + L_(.42)[::-1], mix(TIJ, WHITE, .12))
        for z in np.arange(.06, q, .07): w = _dw(z); line(im, f(-w, 250 + 300 * z), f(w, 250 + 300 * z), mix(TIJ, INK, .28), 2)
        [pline(im, L_(k), PEDR, 11 * s) for k in (-1, -.42, .42, 1)]
        if q < .98: w = _dw(q); ell(im, f(0, 250 + 300 * q), w * s, 20 * s, mix(TIJ, WHITE, .3)); ell(im, f(0, 250 + 300 * q), (w - 22) * s, 13 * s, (44, 36, 50))
    rrect(im, *f(-250, 262 if q > .01 else 250), *f(250, 0), 3, PEDR); [rrect(im, *f(-250, h + 9), *f(250, h), 0, (120, 146, 126)) for h in (176, 40)]; [(circ(im, f(a, 212), 24 * s, (120, 146, 126)), circ(im, f(a, 212), 17 * s, (50, 44, 66))) for a in (-170, 0, 170)]; [rrect(im, *f(a - 24, 150), *f(a + 24, 50), 22 * s, (66, 54, 74)) for a in (-150, 0, 150)]
    if lant > .02: d = (1 - lant) * 260; lantz(im, *f(0, 540 + d), s)
def lantz(im, x, y, s=1.0):
    f = lambda a, b: (x + a * s, y - b * s); rrect(im, *f(-46, 26), *f(46, 0), 3, PEDR); [poly(im, [f(d * 28, 78), f(d * 48, 24), f(d * 28, 24)], mix(PEDR, INK, .12)) for d in (-1, 1)]; rrect(im, *f(-28, 100), *f(28, 22), 3, PEDR); [rrect(im, *f(a - 5, 90), *f(a + 5, 32), 4, (255, 226, 130)) for a in (-14, 14)]; poly(im, [f(-34, 98), f(34, 98), f(0, 166)], mix(PEDR, WHITE, .4)); circ(im, f(0, 176), 12 * s, YELLOW); line(im, f(0, 176), f(0, 212), YELLOW, 5 * s); line(im, f(-10, 200), f(10, 200), YELLOW, 5 * s)
def cascas(im, x, y, s=1.0, q=1.0, u=0.0, hl=None, gente_=False, aneis=0.0):
    """corte da cúpula: casca de dentro, vão com escada e casca de fora; hl: dentro | fora | vao"""
    out = lambda e, n=30, k=1.0: [(x + e * 360 * k * math.sqrt(max(0, 1 - (z * .985) ** 2)) * s, y - 500 * z * k * s) for z in np.linspace(0, q, n)]; A, B, C_, D_ = 1.0, .93, .84, .73
    for e in (-1, 1):
        poly(im, out(e, k=A) + out(e, k=B)[::-1], YELLOW if hl == 'fora' else TIJ); poly(im, out(e, k=B) + out(e, k=C_)[::-1], (250, 214, 130) if hl == 'vao' else (60, 48, 66)); poly(im, out(e, k=C_) + out(e, k=D_)[::-1], YELLOW if hl == 'dentro' else mix(TIJ, WHITE, .28))
        for i in range(1, 15):
            z = i / 15 * q; g = lambda k: (x + e * 360 * k * math.sqrt(max(0, 1 - (z * .985) ** 2)) * s, y - 500 * z * k * s); line(im, g(C_), g(B), PEDR, 5 * s) if i % 2 else None
    if aneis > 0:
        for i, z in enumerate((.10, .32, .54, .74)):
            if z < q and aneis * 4 > i: w = 360 * math.sqrt(1 - (z * .985) ** 2) * s; ell_ = [(x + w * math.cos(a), y - 500 * z * s + 26 * s * math.sin(a)) for a in np.linspace(0, math.pi, 24)]; pline(im, ell_, SILVER if i % 2 == 0 else (190, 130, 70), 17 * s)
    if gente_:
        for i in range(4): z = ((u * .05 + i * .22) % .86) * q; a = x - 360 * .885 * math.sqrt(1 - (z * .985) ** 2) * s; b = y - 500 * z * .885 * s; person(im, a, b, .30 * s, PCOL_[i], SKINS[i])
    rrect(im, x - 400 * s, y, x + 400 * s, y + 24 * s, 3, PEDR)
PCOL_ = [CYAN, YELLOW, GREEN, LILAC]
def nerv(im, x, y, R, u=0.0, n8=1.0, n16=0.0):
    """planta: 8 nervuras aparentes e 16 escondidas"""
    poly(im, octo(x, y, R), TIJ); poly(im, octo(x, y, R), PEDR, 8); poly(im, octo(x, y, R * .2), (44, 36, 50))
    for k in range(8):
        a0 = math.radians(22.5 + 45 * k); a1 = a0 + math.radians(45); p0, p1 = (math.cos(a0), math.sin(a0)), (math.cos(a1), math.sin(a1))
        for j in (1 / 3, 2 / 3):
            if n16 * 16 > k * 2 + (j > .5): e = lp2(p0, p1, j); line(im, (x + e[0] * R * .2, y + e[1] * R * .2), (x + e[0] * R, y + e[1] * R), YELLOW, 8)
        if n8 * 8 > k: line(im, (x + p0[0] * R * .2, y + p0[1] * R * .2), (x + p0[0] * R, y + p0[1] * R), WHITE, 17)
def espinha(im, x0, y0, w, h, q=1.0, hl=False, fresco=0.0, so_deit=False):
    """parede de tijolos deitados com tijolos em pé formando a espinha de peixe; q = quanto já foi assentado"""
    ch = h / 9; cw = w / 9; rrect(im, x0 - 8, y0 - 8, x0 + w + 8, y0 + h + 8, 6, (214, 196, 170)); V_ = []; n = 0
    for r in range(8, -1, -1):
        for c in range(9):
            n += 1; a, b = x0 + c * cw, y0 + r * ch; cc = mix(TIJ, (230, 140, 90), ((c * 7 + r * 5) % 10) / 14)
            if n > q * 81: continue
            if not so_deit and (c + r) % 4 == 0: V_.append((a, b if r else b + ch * .92, b + ch - 3))
            else: rrect(im, a + 3, b + 3, a + cw - 3, b + ch / 2 - 2, 3, cc); rrect(im, a + 3, b + ch / 2 + 1, a + cw - 3, b + ch - 3, 3, mix(cc, INK, .10))
    [rrect(im, a + cw * .30, b - ch * .92 + 3, a + cw * .70, e, 4, YELLOW if hl else mix(TIJ, INK, .34)) for a, b, e in V_]
def ovo_(im, x, y, s=1.0, a=0, q=0.0):
    p = [(62 * math.sin(z) * (1 - .16 * math.cos(z)), -84 * math.cos(z)) for z in np.linspace(0, 2 * math.pi, 40)]; p = [(a_, min(b, 84 - 26 * q)) for a_, b in p]; poly(im, xf(p, x, y, s, a), (250, 240, 222)); ell(im, xf([(-20, -34)], x, y, s, a)[0], 12 * s, 20 * s, WHITE, a - 12)
    if q > .5: [line(im, (x + d * 18 * s, y + 58 * s), (x + d * 30 * s, y + 34 * s), (190, 170, 150), 3) for d in (-1, 0.2, 1)]
def cimbre_(im, x, y, s=1.0, q=1.0):
    """estrutura de madeira embaixo de um arco"""
    f = lambda a, b: (x + a * s, y - b * s)
    for i, (a, b) in enumerate([((-190, 0), (-190, 190)), ((-95, 0), (-95, 330)), ((0, 0), (0, 380)), ((95, 0), (95, 330)), ((190, 0), (190, 190)), ((-190, 60), (190, 60)), ((-190, 180), (190, 180)), ((-95, 300), (95, 300)), ((-190, 60), (-95, 180)), ((-95, 60), (0, 180)), ((95, 60), (0, 180)), ((190, 60), (95, 180)), ((-95, 180), (0, 300)), ((95, 180), (0, 300))]):
        if q * 14 > i: line(im, f(*a), f(*b), mix(MADE, WHITE, .12 * (i % 3)), 15 * s)
    if q > .9: pline(im, [f(235 * math.cos(z), 60 + 340 * math.sin(z)) for z in np.linspace(0, math.pi, 24)], MADE, 18 * s)
def engren(im, x, y, r, a, c=(170, 120, 70), n=12): [poly(im, xf([(-r * .11, -r * 1.2), (r * .11, -r * 1.2), (r * .15, -r * .9), (-r * .15, -r * .9)], x, y, 1, math.degrees(a) + 360 / n * k), c) for k in range(n)]; circ(im, (x, y), r, c); circ(im, (x, y), r * .72, mix(c, INK, .3), max(3, r * .07)); circ(im, (x, y), r * .18, INK); [line(im, (x, y), (x + r * .7 * math.cos(a + k * 1.047 * 1.5), y + r * .7 * math.sin(a + k * 1.047 * 1.5)), mix(c, INK, .3), max(3, r * .08)) for k in range(4)]
def guincho(im, x, y, s=1.0, u=0.0, h=0.0, sobe=True):
    """guincho de Brunelleschi em esquema próprio: bois giram o eixo, engrenagens enrolam a corda; h = altura da carga (0 a 1)"""
    a = u * 1.4; d = 1; f = lambda p, q: (x + p * s, y - q * s); rrect(im, *f(-70, 14), *f(430, 0), 3, MADE); [rrect(im, *f(e - 12, 330), *f(e + 12, 10), 3, MADE) for e in (-40, 400)]; rrect(im, *f(-60, 350), *f(420, 326), 3, mix(MADE, WHITE, .15)); rrect(im, *f(80, 326), *f(104, 10), 3, mix(MADE, INK, .15))
    engren(im, *f(92, 250), 66 * s, a); engren(im, *f(225, 250), 62 * s, -a + .26, (196, 146, 84)); rrect(im, *f(225, 268), *f(400, 232), 8 * s, mix(MADE, INK, .2)); [line(im, f(290 + 12 * k, 270), f(294 + 12 * k, 230), (226, 206, 160), 7 * s) for k in range(6)]
    line(im, f(92, 90), f(-190 + 14 * math.sin(u * 2), 90), MADE, 16 * s); boi(im, *f(-250 + 14 * math.sin(u * 2), 0), .95 * s, d=-1); boi(im, *f(-150 + 14 * math.sin(u * 2), -26), .95 * s, (196, 150, 110), d=-1)
    X = 560; line(im, f(330, 262), f(X, 620), (226, 206, 160), 6 * s); circ(im, f(X, 620), 26 * s, MADE); circ(im, f(X, 620), 9 * s, INK); yy = lerp(40, 540, h); line(im, f(X + 24, 620), f(X + 24, yy + 40), (226, 206, 160), 6 * s); [rrect(im, *f(X - 40 + 44 * i, yy + 20 - 26 * j + 20), *f(X + 40 - 36 + 44 * i - 4, yy - 26 * j + 18), 3, mix(TIJ, WHITE, .1 * ((i + j) % 2))) for i in range(3) for j in range(3)]; rrect(im, *f(X - 50, yy - 38), *f(X + 98, yy - 50), 3, MADE)
def arcobot(im, x, y, s=1.0):
    """igreja gótica com arcobotantes"""
    f = lambda a, b: (x + a * s, y - b * s); c = mix(PEDR, INK, .15)
    rrect(im, *f(-110, 330), *f(110, 0), 2, PEDR); poly(im, [f(-124, 326), f(124, 326), f(0, 470)], (96, 104, 128)); [poly(im, [f(a - 24, 60), f(a + 24, 60), f(a + 24, 210), f(a, 270), f(a - 24, 210)], (80, 96, 150)) for a in (-56, 56)]; circ(im, f(0, 292), 26 * s, (190, 90, 90))
    for d in (-1, 1): rrect(im, min(f(d * 250, 0)[0], f(d * 210, 0)[0]), f(0, 230)[1], max(f(d * 250, 0)[0], f(d * 210, 0)[0]), f(0, 0)[1], 2, c); poly(im, [f(d * 256, 228), f(d * 204, 228), f(d * 230, 290)], c); [pline(im, [f(d * lerp(210, 110, z), lerp(b0, b1, z) + 30 * math.sin(z * math.pi)) for z in np.linspace(0, 1, 12)], c, 20 * s) for b0, b1 in ((120, 200), (200, 300))]
def barril(im, x, y, s=1.0, q=1.0):
    P_ = [(x + e * (120 + 40 * math.cos(z)) * s, y + 190 * s * z / 1.5708) for e in (-1,) for z in np.linspace(-1.57, 1.57, 16)]; poly(im, P_ + [(2 * x - a, b) for a, b in P_[::-1]], MADE); [pline(im, [(x + k * (120 + 40 * math.cos(z)) * s, y + 190 * s * z / 1.5708) for z in np.linspace(-1.57, 1.57, 16)], mix(MADE, INK, .3), 4) for k in (-.6, -.2, .2, .6)]
    for i, b in enumerate((-130, -50, 50, 130)):
        if q * 4 > i: w = (122 + 40 * math.cos(b / 190 * 1.57)) * s; arc(im, (x, y + b * s), w, 20 * s, 0, 180, SILVER, 17 * s)
def panteao_(im, x, y, s=1.0): f = lambda a, b: (x + a * s, y - b * s); poly(im, [f(230 * math.cos(z), 150 + 150 * math.sin(z)) for z in np.linspace(0, math.pi, 30)], (186, 176, 166)); [arc(im, f(0, 150), (230 - 22 * k) * s, (150 - 14 * k) * s, 180, 360, (150, 140, 134), 5) for k in range(1, 4)]; rrect(im, *f(-250, 190), *f(250, 0), 2, (206, 190, 170)); poly(im, [f(-160, 150), f(160, 150), f(0, 220)], (228, 214, 192)); rrect(im, *f(-165, 152), *f(165, 130), 2, (216, 200, 178)); [rrect(im, *f(-150 + 42.8 * k - 9, 130), *f(-150 + 42.8 * k + 9, 0), 3, (240, 230, 212)) for k in range(8)]
def persp(im, x, y, w, h, q=1.0):
    """perspectiva: rua com linhas que convergem num ponto"""
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - h / 2, y + h / 2; F_ = (x, y - h * .05); rrect(im, x0, y0, x1, y1, 4, (178, 208, 226)); poly(im, [(x0, y1), (x1, y1), F_], (206, 176, 140))
    for d in (-1, 1): xa = x + d * w / 2; poly(im, [(xa, y0 + h * .05), (xa, y1), lp2((xa, y1), F_, .72), lp2((xa, y0 + h * .05), F_, .72)], mix(TIJ, WHITE, .28 if d > 0 else .12)); [poly(im, [lp2((xa, y0 + h * a), F_, b0), lp2((xa, y0 + h * a), F_, b1), lp2((xa, y0 + h * (a + .16)), F_, b1), lp2((xa, y0 + h * (a + .16)), F_, b0)], (80, 50, 56)) for a in (.18, .45, .70) for b0, b1 in ((.08, .2), (.32, .42), (.52, .6))]
    [line(im, p, lp2(p, F_, q), YELLOW, 6) for p in ((x0, y0 + h * .05), (x1, y0 + h * .05), (x0, y1), (x1, y1), (x0 + w * .3, y1), (x1 - w * .3, y1))]
    if q > .95: circ(im, F_, 17, RED); circ(im, F_, 17, WHITE, 4)
def predio17(im, x, y, w, h, q=1.0): [rrect(im, x - w / 2, y - h / 17 * (k + 1) + 3, x + w / 2, y - h / 17 * k, 2, mix(CYAN, INK, .35 + .1 * (k % 2))) or [rrect(im, x - w / 2 + 12 + (w - 24) / 3 * j, y - h / 17 * (k + 1) + 8, x - w / 2 + 4 + (w - 24) / 3 * (j + 1), y - h / 17 * k - 6, 1, (255, 226, 140)) for j in range(3)] for k in range(17) if q * 17 > k]

# ---------------- objetos novos (Igreja de São Jorge, Lalibela: rocha escavada em projeção, corte, peregrinos; desenhos originais) ----------------
ROC = (190, 98, 70); ROC2 = (146, 70, 54); ROCL = (216, 134, 92); LIQ = (206, 176, 84); FUND = (84, 42, 40)
CRUZP = [(-.36, -1), (.36, -1), (.36, -.36), (1, -.36), (1, .36), (.36, .36), (.36, 1), (-.36, 1), (-.36, .36), (-1, .36), (-1, -.36), (-.36, -.36)]
def lalib(im, x, y, s=1.0, q=1.0, forma=1.0, u=0.0, R=250, r=112, D=190, gente_=0, agua_=0.0, luz=None, aberto=False):
    """Igreja no poço, vista do alto em projeção: q = profundidade já escavada, forma = 0 bloco quadrado, 1 cruz; aberto = corta a frente do terreno"""
    P0 = lambda a, b, h=0: (x + (a - b) * .80 * s, y + (a + b) * .44 * s - h * s); d = max(2, D * q); g = im.copy()
    poly(g, [P0(-R, -R), P0(R, -R), P0(R, R), P0(-R, R)], FUND)
    poly(g, [P0(-R, -R), P0(R, -R), P0(R, -R, -d), P0(-R, -R, -d)], ROC2); poly(g, [P0(-R, -R), P0(-R, R), P0(-R, R, -d), P0(-R, -R, -d)], mix(ROC2, INK, .22)); poly(g, [P0(-R, -R, -d), P0(R, -R, -d), P0(R, R, -d), P0(-R, R, -d)], mix(ROC, INK, .30))
    for k in range(1, int(d // 34) + 1): line(g, P0(-R, -R, -34 * k), P0(R, -R, -34 * k), mix(ROC2, INK, .18), 3); line(g, P0(-R, -R, -34 * k), P0(-R, R, -34 * k), mix(ROC2, INK, .34), 3)
    if agua_ > 0: poly(g, [P0(-R + 14, R - 90, -d), P0(-R + 74, R - 90, -d), P0(-R + 74, R - 14, -d), P0(-R + 14, R - 14, -d)], mix(FUND, CYAN, agua_))
    pts = [(lerp(math.copysign(1, a), a, forma) * r, lerp(math.copysign(1, b), b, forma) * r) for a, b in CRUZP]
    sh = [P0(a + 26, b + 26, -d) for a, b in pts]; layer(g, .35, lambda v: poly(v, sh, INK)); E_ = []
    for i in range(12):
        (a0, b0), (a1, b1) = pts[i], pts[(i + 1) % 12]; nx, ny = (b1 - b0), -(a1 - a0)
        if nx > 1 or ny > 1: E_.append(((a0 + a1 + b0 + b1), (a0, b0), (a1, b1), nx > 1))
    for _, p, w_, lado in sorted(E_, key=lambda e: e[0]):
        c = ROCL if lado else ROC; poly(g, [P0(*p), P0(*w_), P0(*w_, -d), P0(*p, -d)], c); L_ = math.hypot(w_[0] - p[0], w_[1] - p[1])
        for z in (.30, .58, .84):
            if q > .25: line(g, P0(*p, -d * z), P0(*w_, -d * z), mix(c, WHITE, .22), 5 * s); line(g, P0(*p, -d * z - 5), P0(*w_, -d * z - 5), mix(c, INK, .3), 3 * s)
        if q > .8 and forma > .5 and L_ > r * .6:
            m = lp2(p, w_, .5); e = lp2(p, w_, .38); f = lp2(p, w_, .62); poly(g, [P0(*e, -d * .38), P0(*e, -d * .54), P0(*f, -d * .54), P0(*f, -d * .38), P0(*m, -d * .32)], (250, 220, 130) if luz else (50, 26, 34))
            if (w_[1] > r * .9 and p[1] > r * .9): poly(g, [P0(*e, -d * .64), P0(*e, -d * .98), P0(*f, -d * .98), P0(*f, -d * .64)], (40, 22, 30))
    poly(g, [P0(a, b) for a, b in pts], mix(ROCL, WHITE, .12)); poly(g, [P0(a, b) for a, b in pts], mix(ROC, INK, .25), 4)
    if forma > .6 and q > .12:
        for k_ in (.78, .52, .28): poly(g, [P0(a * k_, b * k_) for a, b in pts], mix(ROC, INK, .30), 9 * s); poly(g, [P0(a * k_, b * k_, 3) for a, b in pts], mix(ROCL, WHITE, .35), 4 * s)
    for i in range(gente_): z = ((u * .06 + i / max(1, gente_)) % 1); a, b = [(-R + 40 + z * (2 * R - 80), R - 44), (R - 44, R - 40 - z * (2 * R - 80))][i % 2]; pe = P0(a, b, -d); rrect(g, pe[0] - 8 * s, pe[1] - 34 * s, pe[0] + 8 * s, pe[1], 7 * s, WHITE); circ(g, (pe[0], pe[1] - 40 * s), 7 * s, SKINS[i % 3 * 2 % 5])
    cl = [P0(-R, -R), P0(R, -R), P0(R, R), P0(-R, R)] if not aberto else [P0(-R, -R), P0(R, -R), P0(R, -R, -d), P0(R, R, -d - 3), P0(-R, R, -d - 3), P0(-R, R)]
    if not aberto:
        pass
    mk = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(mk, [np.array([Q(p) for p in cl], np.int32)], 255, AA, SH)
    if aberto: cv2.fillPoly(mk, [np.array([Q(P0(a, b)) for a, b in pts], np.int32)], 255, AA, SH)
    m = mk > 127; im[m] = g[m]; pline(im, [P0(R, -R), P0(-R, -R), P0(-R, R)], ROCL, 8 * s)
    if not aberto: pline(im, [P0(-R, R), P0(R, R), P0(R, -R)], mix(ROCL, WHITE, .25), 9 * s)
def terreno(im, u=0.0, c1=(120, 170, 200), c2=(236, 206, 160)):
    """planalto da Etiópia: céu, montanhas em mesa e chão de rocha"""
    im[:] = np.repeat((np.array(c1) * (1 - np.linspace(0, 1, H)[:, None, None]) + np.array(c2) * np.linspace(0, 1, H)[:, None, None]).astype(np.uint8), W, 1)
    for x0, w_, h_, c in ((-80, 520, 250, (120, 128, 128)), (360, 420, 190, (138, 142, 134)), (820, 560, 270, (112, 120, 124)), (1330, 420, 210, (134, 138, 132)), (1640, 460, 290, (110, 118, 120))): poly(im, [(x0, 420), (x0 + 70, 420 - h_ * .72), (x0 + 100, 420 - h_), (x0 + w_ - 120, 420 - h_), (x0 + w_ - 70, 420 - h_ * .7), (x0 + w_, 420)], c)
    cv2.rectangle(im, (0, 380), (W, H), (196, 124, 84), -1); R_ = np.random.RandomState(2)
    for _ in range(46): a, b, z = R_.uniform(0, W), R_.uniform(400, H), R_.uniform(20, 90); ell(im, (a, b), z, z * .16, mix((196, 124, 84), INK if _ % 2 else WHITE, .10))
    [(line(im, (a, b), (a + d * 9, b - 26), (96, 130, 62), 4)) for a, b in zip(R_.uniform(0, W, 26), R_.uniform(400, 1000, 26)) for d in (-1, 0, 1)]
def cruzt(im, x, y, r, n=3, c=ROCL, a=0.0, luz=False):
    """planta da igreja: cruz grega com cruzes dentro"""
    f = lambda k: xf([(p * r * k, q * r * k) for p, q in CRUZP], x, y, 1, a); poly(im, f(1), c); poly(im, f(1), mix(ROC2, INK, .2), 7); [(poly(im, f(k), mix(ROC2, INK, .1), 12), poly(im, f(k), mix(c, WHITE, .4), 5)) for k in (.76, .5, .26)[:n]]
def fach(im, x, y, s=1.0, q=1.0, luz=False, poco=True):
    """fachada dentro do poço, vista de frente; q = quanto já foi revelado de cima para baixo"""
    f = lambda a, b: (x + a * s, y - b * s); Hh = 430
    if poco: poly(im, [f(-330, Hh), f(-250, Hh), f(-235, 0), f(235, 0), f(250, Hh), f(330, Hh), f(330, -40), f(-330, -40)], ROC2); poly(im, [f(-250, Hh), f(250, Hh), f(235, 0), f(-235, 0)], FUND)
    v = im.copy()
    for a0, a1, c in ((-190, -70, ROC), (70, 190, mix(ROC, INK, .1)), (-74, 74, ROCL)):
        poly(v, [f(a0, Hh), f(a1, Hh), f(a1 + (6 if a1 > 0 else -6), 0), f(a0 + (6 if a0 > 0 else -6), 0)], c); [(rrect(v, *f(a0 - 2, h + 9), *f(a1 + 2, h), 0, mix(c, WHITE, .25)), rrect(v, *f(a0, h), *f(a1, h - 7), 0, mix(c, INK, .3))) for h in (320, 200, 96)]
        m = (a0 + a1) / 2; w_ = 24; wc = (255, 224, 130) if luz else (52, 28, 36); poly(v, [f(m - w_, 226), f(m + w_, 226), f(m + w_, 268), f(m + 10, 292), f(m, 308), f(m - 10, 292), f(m - w_, 268)], wc); poly(v, [f(m - w_, 226), f(m + w_, 226), f(m + w_, 268), f(m + 10, 292), f(m, 308), f(m - 10, 292), f(m - w_, 268)], mix(c, WHITE, .35), 4 * s)
        rrect(v, *f(m - 17, 160), *f(m + 17, 122), 2, wc); [ell(v, f(a0 + (a1 - a0) * z, h), 13 * s, 20 * s, LIQ) for z, h in ((.2, 380), (.72, 350))]
    rrect(v, *f(-34, 92), *f(34, 0), 2, (40, 22, 30)); [rrect(v, *f(d * 44 - 9, 100), *f(d * 44 + 9, 0), 0, mix(ROCL, INK, .12)) for d in (-1, 1)]; [rrect(v, *f(-60 - 14 * k, 0 - 10 * k), *f(60 + 14 * k, -12 - 10 * k), 0, mix(ROC, WHITE, .1 * k)) for k in range(3)]; rrect(v, *f(-200, Hh + 14), *f(200, Hh), 0, mix(ROCL, WHITE, .2))
    if q >= .995: im[:] = v
    else: yy = int(clamp(y - lerp(Hh, -40, q) * s, 0, im.shape[0])); im[:yy] = v[:yy]; poly(im, [f(-196, lerp(Hh, -40, q)), f(196, lerp(Hh, -40, q)), f(200, 0), f(-200, 0)], mix(ROC, INK, .12)); [ell(im, f(-150 + 60 * k, lerp(Hh, -40, q) - 6), 26 * s, 9 * s, mix(ROC, WHITE, .12)) for k in range(6)]
def cinzel_(im, x, y, s=1.0, u=0.0, d=1):
    """martelo batendo no cinzel, com lascas"""
    z = abs(math.sin(u * 4.4)); f = lambda p, a=0: xf(p, x, y, s, a); poly(im, [(x, y), (x + d * 16 * s, y - 14 * s), (x + d * 92 * s, y - 96 * s), (x + d * 80 * s, y - 110 * s), (x + d * 6 * s, y - 22 * s)], SILVER); X, Y = x + d * (94 + 60 * z) * s, y - (112 + 60 * z) * s; poly(im, xf([(-30, -22), (30, -22), (30, 22), (-30, 22)], X, Y, s, -45 * d), GREY); line(im, (X, Y), (X + d * 96 * s, Y + 70 * s), BROWN, 15 * s)
    [poly(im, xf([(-9, -6), (8, -8), (5, 9)], x - d * (12 + 60 * ((u * 2.2 + k * .23) % 1)) * s, y - (18 + 70 * ((u * 2.2 + k * .23) % 1) * (1 - ((u * 2.2 + k * .23) % 1)) * 4 * (.4 + .2 * k)) * s, s, 90 * k + u * 200), ROCL) for k in range(4)]
def etiope(im, x, y, s=1.0, t=0.0, i=0, act='pe', d=1, c=(248, 246, 238), barra=None):
    """pessoa com manto branco (shamma) de barra colorida, pés em y. act: pe | reza | vela | cruz | cava | sombrinha"""
    sk = [(112, 70, 46), (134, 86, 56), (92, 58, 40)][i % 3]; f = lambda a, b: (x + d * a * s, y + b * s); z = math.sin(t * 2.4 + i); br = barra or [(200, 60, 50), (60, 130, 80), (226, 170, 60), (60, 90, 170)][i % 4]
    [ell(im, f(e * 15, -3), 13 * s, 6 * s, sk) for e in (-1, 1)]; poly(im, [f(-24, -200), f(26, -200), f(46, -150), f(44 + 3 * z, -8), f(-42 + 3 * z, -8), f(-44, -150)], c); poly(im, [f(-24, -200), f(-4, -202), f(-12, -100), f(-16 + 3 * z, -8), f(-42 + 3 * z, -8), f(-44, -150)], mix(c, INK, .13)); poly(im, [f(44 + 3 * z, -26), f(44 + 3 * z, -8), f(-42 + 3 * z, -8), f(-42, -26)], br); pline(im, [f(-26, -196), f(8, -150), f(42, -128)], br, 9 * s)
    H_ = f(2, -226 + (4 * z if act == 'reza' else 0)); poly(im, [(H_[0] + 36 * s * math.cos(a), H_[1] - 2 * s + 38 * s * math.sin(a)) for a in np.linspace(math.pi * .92, math.pi * 2.08, 16)] + [f(34, -190), f(-30, -190)], c if act != 'cava' else mix(c, sk, .0)); ell(im, (H_[0] + d * 3 * s, H_[1] + 2 * s), 24 * s, 29 * s, sk); [circ(im, (H_[0] + (d * 4 + e * 9) * s, H_[1] - 1 * s), 3.4 * s, INK) for e in (-1, 1)]; arc(im, (H_[0] + d * 4 * s, H_[1] + 10 * s), 7 * s, 4 * s, 15, 165, (70, 34, 34), 3 * s)
    if act == 'reza': [pline(im, [f(e * 24, -170), f(e * 16 + 14, -138), f(16, -164)], mix(c, INK, .1), 15 * s) for e in (-1, 1)]; ell(im, f(17, -170), 8 * s, 13 * s, sk)
    if act == 'vela': pline(im, [f(26, -176), f(50, -156), f(58, -178)], c, 15 * s); circ(im, f(58, -180), 9 * s, sk); rrect(im, f(58, 0)[0] - 4 * s, y - 226 * s, f(58, 0)[0] + 4 * s, y - 180 * s, 2, (250, 240, 200)); ell(im, f(58, -238), 6 * s, (11 + 2 * math.sin(t * 9 + i)) * s, YELLOW)
    if act in ('cruz', 'sombrinha'): pline(im, [f(26, -176), f(52, -150), f(62, -176)], c, 15 * s); circ(im, f(62, -178), 9 * s, sk)
    if act == 'cruz': line(im, f(62, -20), f(62, -290), OURO, 6 * s); cruz_et(im, *f(62, -330), .42 * s)
    if act == 'sombrinha': line(im, f(62, -150), f(62, -330), OURO, 6 * s); X, Y = f(62, -330); poly(im, [(X + 96 * s * math.cos(a), Y + 18 * s - 74 * s * math.sin(a)) for a in np.linspace(0, math.pi, 22)], br); [poly(im, [(X, Y - 56 * s), (X + (e * 38 - 14) * s, Y + 16 * s), (X + (e * 38 + 14) * s, Y + 16 * s)], OURO) for e in (-1, 0, 1)]; [line(im, (X + e * 24 * s, Y + 18 * s), (X + e * 24 * s, Y + 32 * s), OURO, 5 * s) for e in range(-4, 5)]
    if act == 'cava': cinzel_(im, *f(62, -110), .55 * s, t + i, -d)
def cruz_et(im, x, y, s=1.0, c=OURO):
    """cruz processional etíope, desenho próprio"""
    poly(im, xf([(p * 100, q * 100) for p, q in CRUZP], x, y, s, 0), c); [poly(im, xf([(-26, 0), (0, -26), (26, 0), (0, 26)], x + a * 100 * s, y + b * 100 * s, s, 0), c) for a, b in ((0, -1), (1, 0), (-1, 0), (0, 1))]; [circ(im, (x + a * 52 * s, y + b * 52 * s), 17 * s, c, 8 * s) for a in (-1, 1) for b in (-1, 1)]; poly(im, xf([(p * 58, q * 58) for p, q in CRUZP], x, y, s, 0), mix(c, INK, .4), 6 * s); circ(im, (x, y), 15 * s, mix(c, INK, .4))
def reil(im, x, y, s=1.0, t=0.0, mood='neutro'):
    """rei Lalibela, criação nossa: manto branco com barra dourada, coroa e auréola"""
    circ(im, (x, y - 96 * s), 124 * s, mix(OURO, BROWN, .35)); circ(im, (x, y - 96 * s), 116 * s, OURO); busto(im, x, y, s, (246, 242, 230), (118, 74, 48), 'barba', mood, t, OURO, (34, 26, 28)); poly(im, [(x - 70 * s, y + 6 * s), (x + 70 * s, y + 6 * s), (x + 44 * s, y + 60 * s), (x, y + 84 * s), (x - 44 * s, y + 60 * s)], (190, 50, 50)); pline(im, [(x - 70 * s, y + 8 * s), (x, y + 88 * s), (x + 70 * s, y + 8 * s)], OURO, 9 * s); coroa(im, x, y - 168 * s, .84 * s)
def sjorge(im, x, y, s=1.0, t=0.0):
    """São Jorge a cavalo, criação nossa"""
    cavalo(im, x, y, 1.5 * s, 0, (244, 240, 232)); hx, hy = x - 6 * s, y - 300 * s; circ(im, (hx, hy - 82 * s), 50 * s, OURO); poly(im, [(hx - 40 * s, hy - 40 * s), (hx + 36 * s, hy - 40 * s), (hx + 44 * s, hy + 70 * s), (hx - 50 * s, hy + 70 * s)], (60, 120, 84)); poly(im, [(hx - 40 * s, hy - 38 * s), (hx - 10 * s, hy - 40 * s), (hx - 110 * s, hy + (70 + 8 * math.sin(t * 3)) * s), (hx - 140 * s, hy + (30 + 8 * math.sin(t * 3)) * s)], (200, 50, 50)); line(im, (hx, hy + 60 * s), (hx + 20 * s, hy + 130 * s), (90, 60, 50), 26 * s); circ(im, (hx, hy - 78 * s), 30 * s, (120, 76, 50)); [circ(im, (hx + 32 * s * math.cos(a), hy - 84 * s + 32 * s * math.sin(a)), 13 * s, (34, 26, 28)) for a in np.linspace(math.pi, 6.283, 7)]; [circ(im, (hx + (4 + e * 10) * s, hy - 78 * s), 3.5 * s, INK) for e in (-1, 1)]
    line(im, (hx + 30 * s, hy - 24 * s), (hx + 78 * s, hy - 6 * s), (120, 76, 50), 20 * s); line(im, (hx + 50 * s, hy - 50 * s), (hx + 230 * s, hy + 200 * s), (150, 104, 62), 9 * s); poly(im, [(hx + 250 * s, hy + 228 * s), (hx + 214 * s, hy + 196 * s), (hx + 240 * s, hy + 178 * s)], SILVER)
def cristal(im, x, y, w, h, u, ab=1.0): rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 6, mix(CYAN, INK, .3)); [arc(im, (x, y + (a - .5) * h * .5), w * .34, h * .10, 200, 340, mix(CYAN, WHITE, .5), 5) for a in (.2, .55, .9)]
# ---- Grécia clássica (Apologia de Sócrates): desenhos originais
SOH = (208, 208, 212); TUN = (236, 230, 214)
def soc(im, x, y, s=1.0, mood='neutro', t=0.0, c=(222, 214, 196)):
    """Sócrates (busto original): careca, barba grisalha, nariz largo"""
    sk = SKINS[1]; busto(im, x, y, s, c, sk, 'velho', mood, t, (150, 120, 84), SOH); hx, hy = x, y - 96 * s
    ell(im, (hx, hy - 42 * s), 60 * s, 44 * s, sk); ell(im, (hx - 18 * s, hy - 62 * s), 18 * s, 8 * s, mix(sk, WHITE, .35), -18); [ell(im, (hx + d * 66 * s, hy - 14 * s), 15 * s, 30 * s, SOH) for d in (-1, 1)]
    bi, bo = {'raiva': (8, -10), 'triste': (-10, 6), 'medo': (-12, -4)}.get(mood, (-4, -6)); [line(im, (hx + d * 12 * s, hy + (-22 + bi) * s), (hx + d * 44 * s, hy + (-22 + bo) * s), (176, 176, 182), 9 * s) for d in (-1, 1)]
    ell(im, (hx, hy + 18 * s), 17 * s, 13 * s, mix(sk, (200, 90, 70), .28))
def socc(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro'):
    """Sócrates de corpo inteiro (pés em y)"""
    r = antigo(im, x, y, s, act, d, t, TUN, (150, 120, 84), SKINS[1], SOH, True, i=3, mood=mood); ell(im, (x, y - 323 * s), 29 * s, 18 * s, SKINS[1]); return r
def mutuca(im, x, y, s=1.0, t=0.0, d=1):
    """mutuca (inseto) com asas que batem"""
    y += 8 * s * math.sin(t * 5); f = 12 * math.sin(t * 40); [ell(im, (x - d * 26 * s, y - 52 * s), 78 * s, 24 * s, (206, 226, 240), d * (30 + e * 14 + f)) for e in (-1, 1)]
    [pline(im, [(x + d * (-10 + 22 * k) * s, y + 20 * s), (x + d * (-22 + 26 * k) * s, y + 48 * s), (x + d * (-14 + 28 * k) * s, y + 70 * s)], (40, 34, 40), 6 * s) for k in range(3)]
    ell(im, (x - d * 40 * s, y + 4 * s), 74 * s, 32 * s, (90, 74, 64), d * -8); [line(im, (x - d * (30 + 24 * k) * s, y - 22 * s), (x - d * (26 + 24 * k) * s, y + 30 * s), (214, 170, 84), 7 * s) for k in range(3)]; ell(im, (x + d * 22 * s, y - 4 * s), 38 * s, 34 * s, (64, 54, 56)); ell(im, (x + d * 60 * s, y - 2 * s), 28 * s, 30 * s, (74, 62, 62)); ell(im, (x + d * 66 * s, y - 8 * s), 19 * s, 22 * s, (70, 186, 120)); circ(im, (x + d * 72 * s, y - 14 * s), 6 * s, WHITE); line(im, (x + d * 78 * s, y + 18 * s), (x + d * 104 * s, y + 44 * s), INK, 6 * s)
@lru_cache(8)
def _atenas(h, tp=True):
    c = {'dia': ((92, 164, 216), (240, 226, 196)), 'tarde': ((74, 72, 130), (246, 170, 110)), 'noite': ((16, 22, 52), (70, 66, 110))}[h]; g = np.linspace(0, 1, H)[:, None, None] ** .9; im = np.ascontiguousarray(np.repeat((np.array(c[0]) * (1 - g) + np.array(c[1]) * g).astype(np.uint8), W, 1)); k = {'dia': 0, 'tarde': .18, 'noite': .55}[h]; m = lambda q: mix(q, (20, 20, 50), k)
    if h == 'noite': [circ(im, ((i * 397) % W, (i * 151) % 420), 1.5 + i % 3, (230, 230, 250)) for i in range(60)]
    poly(im, [(0, 600), (260, 470), (560, 560), (900, 480), (1200, 550), (1560, 450), (W, 560), (W, 760), (0, 760)], m((140, 160, 150))); poly(im, [(980, 680), (1090, 470), (1180, 420), (1680, 420), (1760, 470), (1880, 680)] if tp else [(980, 700), (1090, 640), (1700, 640), (1880, 700)], m((176, 150, 118))); templo(im, 1430, 424, .72, m(MARM), 7) if tp else None
    for i in range(24): x = i * 84 - 20; hh = 44 + (i * 37) % 46; rrect(im, x, 690 - hh, x + 78, 720, 0, m(mix((232, 214, 184), (206, 160, 120), (i * 7 % 10) / 14))); poly(im, [(x - 6, 690 - hh), (x + 84, 690 - hh), (x + 39, 666 - hh)], m((192, 96, 66))); rrect(im, x + 28, 700 - hh, x + 44, 722 - hh, 2, m((90, 70, 70)))
    rrect(im, 0, 706, W, H, 0, m((216, 196, 160))); [line(im, (960 + (i - 8) * 150, 706), (960 + (i - 8) * 420, H), m((190, 168, 132)), 4) for i in range(17)]; [line(im, (0, y), (W, y), m((190, 168, 132)), 4) for y in (752, 826, 940)]; return im
def atenas(im, hora='dia', tp=True): im[:] = _atenas(hora, tp)
def cidadao(im, x, y, s=1.0, i=0, act='pe', d=1, t=0.0, mood='neutro'): cs = [(196, 84, 70), (62, 128, 176), (222, 178, 92), (110, 150, 96), (150, 110, 170), (214, 134, 92)]; return antigo(im, x, y, s, act, d, t, cs[i % 6], mix(cs[i % 6], WHITE, .5), SKINS[[1, 3, 4, 1, 3][i % 5]], [(60, 44, 40), (110, 74, 46), (40, 32, 34), (150, 140, 140)][i % 4], i % 3 != 1, i=i, mood=mood)
def juri(im, y, n=26, rows=4, t=0.0, x0=90, x1=1830, s=1.0, votos=None):
    """jurados em arquibancada; votos = 0..1 (parte que vota contra, em vermelho)"""
    tot = n * rows
    for r in range(rows):
        yy = y + r * 74 * s; rrect(im, x0 - 40, yy + 30 * s, x1 + 40, yy + 76 * s, 4, mix((206, 188, 156), INK, .10 + .06 * (r % 2)))
        for k in range(n):
            x = x0 + (x1 - x0) * (k + .5 * (r % 2)) / (n - .5); j = (k * 7 + r * 11) % tot; col = [(196, 84, 70), (62, 128, 176), (222, 178, 92), (110, 150, 96), (232, 224, 208)][(k * 3 + r) % 5]
            if votos is not None: col = RED if (k * rows + r) / tot < votos else GREEN
            b = 3 * math.sin(t * 2 + j); rrect(im, x - 21 * s, yy - 8 * s + b, x + 21 * s, yy + 34 * s, 12 * s, col); circ(im, (x, yy - 24 * s + b), 17 * s, SKINS[[1, 3, 4][(k + r) % 3]]); arc(im, (x, yy - 28 * s + b), 16 * s, 14 * s, 180, 360, [(60, 44, 40), (110, 74, 46), (190, 190, 194)][(k * 5 + r) % 3], 8 * s)
def voto_(im, x, y, s=1.0, furado=True): circ(im, (x, y), 70 * s, mix(GOLD, BROWN, .35)); circ(im, (x, y), 54 * s, mix(GOLD, BROWN, .1)); circ(im, (x, y), 20 * s, INK if furado else mix(GOLD, WHITE, .4)); circ(im, (x, y), 26 * s, mix(GOLD, BROWN, .5), 7 * s)
def tripode(im, x, y, s=1.0, t=0.0):
    """trípode do oráculo com fumaça"""
    [circ(im, (x + 26 * s * math.sin(t * 1.3 + k), y - (210 + 46 * k + 20 * math.sin(t + k)) * s), (22 + 9 * k) * s, mix((190, 180, 220), (90, 90, 140), k / 6)) for k in range(5, -1, -1)]; [line(im, (x + d * 56 * s, y - 150 * s), (x + d * 78 * s, y), GOLD, 12 * s) for d in (-1, 0, 1)]; ell(im, (x, y - 156 * s), 92 * s, 24 * s, mix(GOLD, INK, .3)); poly(im, [(x + 88 * s * math.cos(a), y - 152 * s + 52 * s * math.sin(a)) for a in np.linspace(0, math.pi, 20)], GOLD); ell(im, (x, y - 158 * s), 78 * s, 16 * s, (90, 60, 40))
def interr(im, x, y, size, c, a=0.0, al=1.0): T(im, '?', x, y + 8 * math.sin(a), size, c, 'anton', al)
# ---- origem da linguagem (Linguagem humana existe há pelo menos 135 mil anos): desenhos originais
CORT = (150, 106, 70)
def dna(im, x, y, h, w=90, t=0.0, q=1.0, c1=CYAN, c2=ORANGE, sep=0.0):
    """dupla hélice vertical que gira; sep abre as duas fitas"""
    n = 26; pt = []
    for k in range(int(n * q) + 1):
        yy = y - h / 2 + h * k / n; a = k * .52 + t * 1.3; s = sep * max(0, (k / n - .35)); pt.append(((x + w * math.sin(a) - s * 260, yy), (x - w * math.sin(a) + s * 260, yy), math.cos(a), k))
    [(line(im, p, lp2(p, r, .5), (YELLOW, GREEN, RED, LILAC)[k % 4], 9), line(im, lp2(p, r, .5), r, (RED, LILAC, YELLOW, GREEN)[k % 4], 9)) for p, r, z, k in pt if sep < .05 or k / n < .4]
    for j, c in ((0, c1), (1, c2)):
        P_ = [q_[j] for q_ in pt]; [line(im, a, b, mix(c, INK, .25 if (z > 0) == (j == 0) else 0), 16) for a, b, (_, _, z, _) in zip(P_, P_[1:], pt)]
def primata(im, x, y, s=1.0, t=0.0, c=(38, 32, 36), pe=(170, 128, 108), d=1, fala=False):
    """bonobo sentado (original): rosto escuro, cabelo repartido, lábios rosados"""
    b = 4 * s * math.sin(t * 2); ell(im, (x, y - 90 * s), 86 * s, 96 * s, c); [ell(im, (x + e * 62 * s, y - 14 * s), 58 * s, 26 * s, c, e * 12) for e in (-1, 1)]; [ell(im, (x + e * 104 * s, y - 6 * s), 26 * s, 13 * s, mix(pe, INK, .35)) for e in (-1, 1)]
    h = y - 214 * s + b; [circ(im, (x + e * 70 * s, h + 4 * s), 20 * s, mix(pe, INK, .3)) for e in (-1, 1)]; ell(im, (x, h), 70 * s, 72 * s, c); [poly(im, [(x + e * 4 * s, h - 72 * s), (x + e * 92 * s, h - 40 * s), (x + e * 78 * s, h + 26 * s), (x + e * 50 * s, h - 30 * s)], c) for e in (-1, 1)]
    ell(im, (x, h + 14 * s), 50 * s, 48 * s, (78, 60, 60)); ell(im, (x, h + 36 * s), 40 * s, 28 * s, (96, 74, 72)); [(circ(im, (x + e * 20 * s, h - 2 * s), 9 * s, WHITE), circ(im, (x + e * 20 * s + d * 2 * s, h - 2 * s), 6 * s, (60, 34, 22))) for e in (-1, 1)]; line(im, (x - 34 * s, h - 20 * s), (x + 34 * s, h - 20 * s), c, 9 * s); [circ(im, (x + e * 7 * s, h + 22 * s), 3.5 * s, INK) for e in (-1, 1)]
    ell(im, (x, h + 44 * s), 18 * s, (5 + (9 * abs(math.sin(t * 6)) if fala else 0)) * s, (210, 128, 128)); z = 16 * math.sin(t * 5) if fala else 0
    [pline(im, [(x + e * 64 * s, y - 140 * s), (x + e * 112 * s, y - (90 + (60 + z if fala and e == d else 0)) * s), (x + e * (92 if not (fala and e == d) else 150) * s, y - (40 if not (fala and e == d) else 210 + z) * s)], mix(c, WHITE, .06), 34 * s) for e in (-1, 1)]; circ(im, (x + d * (150 if fala else 92) * s, y - (210 + z if fala else 40) * s), 20 * s, mix(pe, INK, .35))
def neand(im, x, y, s=1.0, t=0.0, mood='neutro'):
    """neandertal (busto original, digno): testa baixa, arcada forte, barba e manto de pele"""
    sk = (206, 160, 126); hc = (120, 70, 42); hx, hy = x, y - 92 * s; ell(im, (hx, hy + 6 * s), 104 * s, 100 * s, hc); poly(im, [(x - 180 * s, y + 190 * s), (x - 150 * s, y + 60 * s), (x - 60 * s, y + 6 * s), (x + 60 * s, y + 6 * s), (x + 150 * s, y + 60 * s), (x + 180 * s, y + 190 * s)], (134, 96, 66)); [poly(im, [(x + (a - 24) * s, y + (24 + abs(a) * .24) * s), (x + (a + 24) * s, y + (24 + abs(a) * .24) * s), (x + a * s, y + (74 + abs(a) * .24) * s)], (168, 126, 90)) for a in range(-130, 131, 37)]
    rrect(im, x - 40 * s, y - 40 * s, x + 40 * s, y + 26 * s, 14 * s, mix(sk, INK, .2)); ell(im, (hx, hy + 4 * s), 74 * s, 82 * s, sk); poly(im, [(hx + 76 * s * math.cos(a), hy + 18 * s + 82 * s * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 20)] + [(hx - 44 * s, hy + 34 * s), (hx, hy + 28 * s), (hx + 44 * s, hy + 34 * s)], hc); arc(im, (hx, hy - 34 * s), 70 * s, 44 * s, 176, 364, hc, 30 * s)
    rrect(im, hx - 56 * s, hy - 30 * s, hx + 56 * s, hy - 10 * s, 10 * s, mix(sk, hc, .45)); bl = 1 if (t % 4.1) > .12 else .2; [(ell(im, (hx + e * 28 * s, hy + 2 * s), 13 * s, 9 * s * bl, WHITE), circ(im, (hx + e * 28 * s, hy + 2 * s), 6 * s * bl, (52, 86, 70))) for e in (-1, 1)]; ell(im, (hx, hy + 24 * s), 22 * s, 17 * s, mix(sk, (190, 90, 70), .25)); ell(im, (hx, hy + 54 * s), 18 * s, (4 + (7 * abs(math.sin(t * 7)) if mood == 'fala' else 0)) * s, (150, 70, 66))
def detet(im, x, y, s=1.0, t=0.0, mood='neutro', lp=True):
    """detetive da ciência (busto): chapéu, sobretudo e lupa"""
    cara(im, x, y, s, (176, 130, 78), SKINS[4], 'curto', mood, t, 'feltro'); [poly(im, [(x + e * 20 * s, y + 30 * s), (x + e * 92 * s, y + 14 * s), (x + e * 60 * s, y + 130 * s)], (146, 104, 60)) for e in (-1, 1)]
    if lp: lupa(im, x + 176 * s, y + 10 * s + 8 * s * math.sin(t * 2), .72 * s)
def revista(im, x, y, s=1.0, q=1.0):
    """revista genérica aberta na reportagem (não copia o projeto gráfico da revista real)"""
    rrect(im, x - 190 * s, y - 250 * s, x + 190 * s, y + 250 * s, 8 * s, (246, 242, 232)); rrect(im, x - 190 * s, y - 250 * s, x - 172 * s, y + 250 * s, 4 * s, (206, 200, 188)); rrect(im, x - 150 * s, y - 224 * s, x + 170 * s, y - 40 * s, 6 * s, OCRE); rp(im, x - 60 * s, y - 80 * s, .9 * s, 'danca', (90, 34, 26)); rp(im, x + 50 * s, y - 80 * s, .9 * s, 'corre', (90, 34, 26))
    [rrect(im, x - 150 * s, y + (-16 + 40 * k) * s, x + (150 - 90 * k) * s, y + (10 + 40 * k) * s, 4 * s, INK) for k in range(2)]; [line(im, (x + (-150 + 166 * c) * s, y + (84 + 22 * k) * s), (x + (-4 + 166 * c - (40 if k == 6 else 0)) * s, y + (84 + 22 * k) * s), (150, 146, 140), 5 * s) for c in (0, 1) for k in range(7)]
def colarc(im, x, y, w, h, q=1.0):
    """colar de conchas perfuradas"""
    A = np.linspace(math.pi * -.04, math.pi * 1.04, 15); P_ = [(x + w * math.cos(a), y + h * math.sin(a)) for a in A]; pline(im, P_, (120, 84, 56), 6); [(ell(im, p, 21, 17, (240, 226, 206) if k % 2 else (222, 190, 160)), circ(im, (p[0] - 4, p[1] - 5), 5, (110, 76, 56))) for k, p in enumerate(P_) if k <= len(P_) * q]
def ocre_(im, x, y, s=1.0, q=1.0):
    """pedaço de ocre com riscos cruzados (padrão nosso)"""
    poly(im, [(x - 200 * s, y + 60 * s), (x - 190 * s, y - 50 * s), (x - 60 * s, y - 80 * s), (x + 130 * s, y - 74 * s), (x + 206 * s, y - 20 * s), (x + 190 * s, y + 70 * s), (x - 40 * s, y + 84 * s)], (166, 72, 44)); c = (250, 206, 160); n = 7
    for k in range(int(n * q)): a = x + (-150 + 46 * k) * s; line(im, (a, y - 46 * s), (a + 46 * s, y + 46 * s), c, 6 * s); line(im, (a + 46 * s, y - 46 * s), (a, y + 46 * s), c, 6 * s)
    if q > .9: [line(im, (x - 158 * s, y + d * 50 * s), (x + 178 * s, y + d * 46 * s), c, 6 * s) for d in (-1, 1)]
def arvpop(im, x, y, w, h, q=1.0, u=0.0, lb=True):
    """árvore das populações: tronco único que se divide"""
    a = clamp(q * 2); b = clamp(q * 2 - 1); p = (x, y); line(im, p, (x, y - h * .42 * a), YELLOW, 26); m = (x, y - h * .42)
    if b > 0: [(pline(im, [m, (x + e * w * .5 * min(1, b * 2), m[1] - h * .16 * min(1, b * 2)), (x + e * w * .5 * min(1, b * 2), m[1] - h * .16 - h * .42 * max(0, b * 2 - 1))] if b > .5 else [m, (x + e * w * .5 * b * 2, m[1] - h * .16 * b * 2)], c, 22)) for e, c in ((-1, ORANGE), (1, CYAN))]; circ(im, m, 24, RED)
    return m
@lru_cache(2)
def _quadro(k=0):
    im = np.zeros((H, W, 3), np.uint8); im[:] = CORT; r = np.random.RandomState(3)
    for _ in range(5200): p = (r.randint(0, W), r.randint(0, H)); circ(im, p, r.randint(1, 4), mix(CORT, INK if r.rand() < .5 else WHITE, r.uniform(.06, .22)))
    rrect(im, 0, 0, W, 22, 0, (92, 58, 36)); rrect(im, 0, H - 22, W, H, 0, (92, 58, 36)); return im
def quadro(im): im[:] = _quadro()
def polar(im, x, y, w, h, fn=None, a=0, c=WHITE, pino_=RED, fundo=(34, 44, 72)):
    """foto presa no quadro de investigação"""
    rrect(im, x - w / 2 + 6, y - h / 2 + 8, x + w / 2 + 6, y + h / 2 + 8, 4, mix(CORT, INK, .4)); rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 4, c); rrect(im, x - w / 2 + 12, y - h / 2 + 12, x + w / 2 - 12, y + h / 2 - 46, 2, fundo)
    if fn: fn(im)
    circ(im, (x, y - h / 2 + 4), 12, pino_); circ(im, (x - 3, y - h / 2), 4, WHITE)
# ---- garimpo ilegal, mercúrio e saúde indígena (Garimpo de ouro na Amazônia): desenhos originais
HGC = (196, 204, 216); LAMA = (150, 98, 56)
def hgot(im, x, y, s=1.0, t=0.0, n=7):
    """gotas de mercúrio: metal líquido que brilha"""
    r = np.random.RandomState(5)
    for k in range(n): a = k * 2.4; d = (0 if k == 0 else 52 + 16 * (k % 3)) * s; q = (56 if k == 0 else r.randint(14, 30)) * s; p = (x + d * math.cos(a + .1 * math.sin(t + k)), y + d * .7 * math.sin(a)); circ(im, p, q + 3 * s, mix(HGC, INK, .5)); circ(im, p, q, HGC); ell(im, (p[0] - q * .3, p[1] - q * .35), q * .32, q * .2, WHITE, -30); arc(im, p, q * .7, q * .7, 20, 110, mix(HGC, INK, .3), 5 * s)
def graos(im, x, y, s=1.0, n=26, seed=2, c=GOLD): r = np.random.RandomState(seed); [circ(im, (x + r.uniform(-130, 130) * s, y + r.uniform(-60, 60) * s), r.uniform(5, 12) * s, mix(c, WHITE, r.uniform(0, .4))) for _ in range(n)]
def amalg(im, x, y, s=1.0, q=1.0):
    """bolinha de amálgama: ouro preso no mercúrio"""
    circ(im, (x, y), 92 * s, mix(HGC, INK, .45)); circ(im, (x, y), 86 * s, HGC); r = np.random.RandomState(8)
    for k in range(int(46 * q)): a, d = r.uniform(0, 6.28), 80 * s * math.sqrt(r.uniform(0, 1)); circ(im, (x + d * math.cos(a), y + d * math.sin(a)), r.uniform(6, 12) * s, mix(GOLD, WHITE, r.uniform(0, .35)))
    ell(im, (x - 30 * s, y - 40 * s), 26 * s, 14 * s, WHITE, -30)
def anel_(im, x, y, s=1.0, t=0.0): arc(im, (x, y), 120 * s, 120 * s, 0, 360, mix(GOLD, BROWN, .4), 44 * s); arc(im, (x, y), 120 * s, 120 * s, 0, 360, GOLD, 34 * s); arc(im, (x, y), 128 * s, 128 * s, 200, 280, WHITE, 8 * s); [line(im, (x + 96 * s - a * s, y - 104 * s - b * s), (x + 96 * s + a * s, y - 104 * s + b * s), WHITE, (4 + 3 * abs(math.sin(t * 3))) * s) for a, b in ((34, 0), (0, 34))]
@lru_cache(2)
def _cratera(k=0):
    im = np.zeros((H, W, 3), np.uint8); g = np.linspace(0, 1, H)[:, None, None]; im[:] = np.repeat((np.array((120, 150, 160)) * (1 - g) + np.array((226, 190, 140)) * g).astype(np.uint8), W, 1); r = np.random.RandomState(4)
    for i in range(46): x = i * 44 - 20; h = r.randint(60, 120); ell(im, (x, 400 - h * .3), 54, h, mix((24, 84, 56), (44, 120, 76), r.rand()))
    rrect(im, 0, 390, W, H, 0, LAMA)
    for _ in range(420): p = (r.randint(0, W), r.randint(400, H)); ell(im, p, r.randint(6, 30), r.randint(2, 7), mix(LAMA, INK if r.rand() < .5 else (220, 170, 110), r.uniform(.1, .3)))
    for x, y, a, b, c in ((420, 560, 330, 74, (196, 140, 72)), (1330, 520, 380, 70, (150, 132, 84)), (880, 730, 420, 90, (206, 150, 80)), (1640, 760, 300, 80, (176, 130, 76)), (180, 800, 260, 70, (160, 120, 76))): ell(im, (x, y), a + 26, b + 18, mix(LAMA, INK, .35)); ell(im, (x, y + 6), a, b, c); ell(im, (x - a * .2, y - b * .2), a * .5, b * .22, mix(c, WHITE, .22))
    for x, y in ((90, 520), (760, 480), (1010, 560), (1800, 560), (1180, 660), (560, 690)): rrect(im, x - 12, y - 60, x + 12, y, 3, (84, 56, 40)); ell(im, (x, y - 60), 13, 5, (170, 124, 84))
    return im
def cratera(im): im[:] = _cratera()
def balsa_(im, x, y, s=1.0, t=0.0):
    """balsa de garimpo com motor e mangueira"""
    y += 5 * s * math.sin(t * 1.7); pline(im, [(x + 190 * s, y - 20 * s), (x + 290 * s, y + 10 * s), (x + 330 * s, y + 130 * s)], (60, 60, 66), 20 * s); rrect(im, x - 230 * s, y - 24 * s, x + 230 * s, y + 24 * s, 8 * s, (110, 74, 48)); [circ(im, (x + (-180 + 90 * k) * s, y + 30 * s), 24 * s, (64, 84, 110)) for k in range(5)]
    [line(im, (x + a * s, y - 24 * s), (x + a * s, y - 170 * s), (90, 62, 42), 11 * s) for a in (-190, 40)]; poly(im, [(x - 230 * s, y - 164 * s), (x + 80 * s, y - 164 * s), (x + 50 * s, y - 206 * s), (x - 200 * s, y - 206 * s)], (60, 120, 170)); rrect(im, x + 90 * s, y - 96 * s, x + 200 * s, y - 24 * s, 8 * s, (196, 70, 50)); smoke(im, x + 150 * s, y - 100 * s, .6 * s, t, (70, 70, 76))
def pexe(im, x, y, s=1.0, c=ORANGE, n=0, d=1):
    """peixe com pontinhos de mercúrio (n)"""
    peixe(im, x, y, s, c, d); r = np.random.RandomState(3); [circ(im, (x + r.uniform(-40, 26) * s, y + r.uniform(-17, 17) * s), max(4, 5 * min(s, 1.6)), HGC) for _ in range(n)]
def indig(im, x, y, s=1.0, t=0.0, i=0, act='parado', d=1, mood='neutro'):
    """pessoa indígena de hoje, corpo inteiro (pés em y); act: parado | aponta | abraca | reza"""
    k = ((168, 104, 66), (150, 90, 58), (184, 118, 78))[i % 3]; c = ((214, 66, 54), (40, 132, 110), (236, 176, 60), (60, 110, 180), (240, 232, 214))[i % 5]; b = ((60, 66, 92), (110, 74, 48), (44, 90, 80))[i % 3]; f = lambda a, b_: (x + d * a * s, y + b_ * s); z = math.sin(t * 3 + i)
    [rrect(im, x + (a - 11) * s, y - 80 * s, x + (a + 11) * s, y, 9 * s, k) for a in (-17, 17)]; rrect(im, x - 36 * s, y - 116 * s, x + 36 * s, y - 52 * s, 12 * s, b); rrect(im, x - 40 * s, y - 212 * s, x + 40 * s, y - 96 * s, 22 * s, c); line(im, f(0, -226), f(0, -206), mix(k, INK, .14), 22 * s)
    A = {'aponta': [f(34, -192), f(74, -206), f(112, -234 + 5 * z)], 'abraca': [f(34, -190), f(56, -150), f(24, -128)], 'reza': [f(34, -190), f(48, -160), f(8, -166)]}.get(act, [f(38, -190), f(50, -146), f(44, -104)]); B = [f(-38, -190), f(-50, -146), f(-44, -104)] if act != 'reza' else [f(-34, -190), f(-48, -160), f(-8, -166)]
    [(pline(im, P_, mix(k, INK, .06), 18 * s), circ(im, P_[-1], 11 * s, k), line(im, P_[0], lp2(P_[0], P_[1], .45), c, 26 * s)) for P_ in (B, A)]
    H_ = f(0, -258); ell(im, H_, 40 * s, 42 * s, (24, 18, 22)); circ(im, (H_[0], H_[1] + 5 * s), 33 * s, k); poly(im, [(H_[0] + 37 * s * math.cos(a), H_[1] - 2 * s + 38 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 14)] + [(H_[0] + 34 * s, H_[1] - 4 * s), (H_[0] - 34 * s, H_[1] - 4 * s)], (24, 18, 22)); [circ(im, (H_[0] + e * 12 * s, H_[1] + 8 * s), 4 * s, INK) for e in (-1, 1)]
    arc(im, (H_[0], H_[1] + (18 if mood != 'triste' else 28) * s), 10 * s, 6 * s, 15 if mood != 'triste' else 200, 165 if mood != 'triste' else 340, mix(k, INK, .55), 4 * s)
def shabono(im, x, y, s=1.0):
    """casa coletiva circular, com o centro aberto (inspirada nas casas yanomami)"""
    p = (190, 148, 88); ell(im, (x, y), 330 * s, 120 * s, mix(p, INK, .45)); ell(im, (x, y - 26 * s), 330 * s, 118 * s, p); [line(im, (x + 330 * s * math.cos(a), y - 26 * s + 118 * s * math.sin(a)), (x + 172 * s * math.cos(a), y - 20 * s + 56 * s * math.sin(a)), mix(p, BROWN, .4), 5 * s) for a in np.linspace(0, 6.283, 46)]; ell(im, (x, y - 14 * s), 172 * s, 56 * s, mix(p, INK, .55)); ell(im, (x, y - 4 * s), 160 * s, 46 * s, (206, 160, 104)); [circ(im, (x + a * s, y + b * s), 7 * s, c) for a, b, c in ((-60, 0, RED), (-20, 14, YELLOW), (40, -6, CYAN), (80, 8, GREEN))]
def corpoh(im, x, y, s=1.0, t=0.0, hl=(), c=(70, 110, 150)):
    """silhueta humana; hl: cerebro, nervos, olhos, rins, bebe"""
    f = lambda a, b: (x + a * s, y + b * s); circ(im, f(0, -330), 62 * s, c); rrect(im, x - 82 * s, y - 250 * s, x + 82 * s, y - 20 * s, 44 * s, c); [pline(im, [f(e * 70, -220), f(e * 126, -120), f(e * 120, -10)], c, 40 * s) for e in (-1, 1)]; [pline(im, [f(e * 38, -40), f(e * 46, 110), f(e * 46, 230)], c, 54 * s) for e in (-1, 1)]; line(im, f(0, -280), f(0, -240), c, 44 * s)
    if 'nervos' in hl: q = .6 + .4 * math.sin(t * 6); n = mix(c, YELLOW, q); pline(im, [f(0, -320), f(0, -40)], n, 9 * s); [pline(im, [f(0, -230), f(e * 70, -210), f(e * 124, -110), f(e * 120, 0)], n, 7 * s) for e in (-1, 1)]; [pline(im, [f(0, -50), f(e * 44, 90), f(e * 46, 230)], n, 7 * s) for e in (-1, 1)]
    if 'cerebro' in hl: cerebro(im, x, y - 344 * s, .33 * s * (1 + .05 * math.sin(t * 6)))
    if 'bebe' in hl: ell(im, f(10, -110), 62 * s, 66 * s, mix(c, WHITE, .35)); circ(im, f(2, -134), 24 * s, SKINS[1]); ell(im, f(16, -96), 30 * s, 24 * s, SKINS[1], 20)
def ultrap(im, x, y, s=1.0): [(rrect(im, x + a * s - 44 * s, y - h * s, x + a * s + 44 * s, y, 8 * s, c), rrect(im, x + a * s - 34 * s, y - h * s * .72, x + a * s + 34 * s, y - h * s * .36, 4 * s, WHITE)) for a, h, c in ((-104, 150, RED), (0, 190, YELLOW), (104, 130, (60, 140, 220)))]
@lru_cache(2)
def _riomapa(k=0):
    im = np.zeros((H, W, 3), np.uint8); im[:] = (22, 84, 58); r = np.random.RandomState(9)
    for _ in range(1500): p = (r.randint(0, W), r.randint(0, H)); q = r.randint(14, 34); c = mix((18, 70, 50), (62, 136, 82), r.rand()); circ(im, (p[0] + 4, p[1] + 5), q, mix(c, INK, .35)); circ(im, p, q, c); circ(im, (p[0] - q * .3, p[1] - q * .3), q * .45, mix(c, WHITE, .12))
    P_ = [(x, 640 + 120 * math.sin((x - 100) / 290 * math.pi)) for x in range(-40, W + 60, 12)]; pline(im, P_, (170, 140, 92), 104); pline(im, P_, (40, 126, 160), 84); pline(im, [(a, b - 14) for a, b in P_], (90, 170, 196), 6); return im
def riox(k): x = 245 + 290 * k; return x, 640 + 120 * math.sin((x - 100) / 290 * math.pi)
def riomapa(im): im[:] = _riomapa()
# ===== insetos aquáticos e riacho temporário (Ciclo de vida dos insetos) =====
@lru_cache(4)
def _pedras(sd, y0, y1, seco=0):
    r = np.random.RandomState(sd); o = []
    for k in range(120):
        y = y0 + (y1 - y0) * (k / 120) ** .9; w = r.randint(34, 84) * (.7 + .6 * k / 120); o.append((r.randint(-20, W + 20), y, w, w * r.uniform(.5, .7), mix(mix((150, 140, 128), (112, 96, 84), r.rand()), (206, 176, 130), .35 * seco * r.rand())))
    return o
def pedrasf(im, y0=800, y1=1080, sd=4, seco=0):
    for x, y, w, h, c in _pedras(sd, y0, y1, seco): ell(im, (x, y + 5), w, h, mix(c, INK, .4)); ell(im, (x, y), w, h, c); ell(im, (x - w * .25, y - h * .35), w * .4, h * .26, mix(c, WHITE, .3))
def arvcer(im, x, y, s=1.0, seco=0, sd=1):
    """árvore torta do Cerrado"""
    b = (104, 74, 54); L_ = mix((92, 150, 74), (196, 150, 74), seco); pline(im, [(x, y), (x + 14 * s, y - 70 * s), (x - 22 * s, y - 130 * s), (x + 10 * s, y - 200 * s)], b, 20 * s); pline(im, [(x - 14 * s, y - 118 * s), (x - 80 * s, y - 160 * s), (x - 96 * s, y - 206 * s)], b, 12 * s); pline(im, [(x + 2 * s, y - 170 * s), (x + 74 * s, y - 196 * s), (x + 96 * s, y - 236 * s)], b, 12 * s)
    r = np.random.RandomState(sd); [circ(im, (x + (cx + r.randint(-34, 34)) * s, y + (cy + r.randint(-20, 20)) * s), r.randint(20, 40) * s * (1 - .35 * seco), mix(L_, INK if j % 2 else WHITE, .12)) for cx, cy in ((-98, -222), (10, -230), (98, -254)) for j in range(7)]
@lru_cache(4)
def _riac(seco):
    im = np.zeros((H, W, 3), np.uint8); a, b = ((120, 190, 228), (226, 240, 232)) if not seco else ((236, 178, 104), (250, 228, 176)); g = np.linspace(0, 1, H)[:, None, None]; im[:] = (np.array(a) * (1 - g) + np.array(b) * g).astype(np.uint8)
    poly(im, [(0, 430), (260, 350), (620, 410), (1010, 330), (1400, 400), (W, 340), (W, 560), (0, 560)], mix((120, 160, 130), (206, 156, 104), seco)); gc = mix((112, 164, 84), (206, 164, 92), seco); poly(im, [(0, 470), (W, 450), (W, 620), (0, 620)], gc); [arvcer(im, x, y, z, seco, k + 1) for k, (x, y, z) in enumerate(((150, 490, 1.0), (520, 480, .7), (1420, 474, .8), (1760, 486, 1.05)))]
    r = np.random.RandomState(5); [line(im, (x, 512), (x + r.randint(-12, 12), 512 - r.randint(16, 40)), mix(gc, INK, .2), 4) for x in range(10, W, 22)]
    e = mix((112, 82, 60), (176, 124, 78), seco); poly(im, [(0, 510), (W, 505), (W, H), (0, H)], e); [poly(im, [(0, 560 + 60 * k), (W, 556 + 60 * k), (W, H), (0, H)], mix(e, INK, .07 * (k + 1))) for k in range(4)]; pedrasf(im, 830, 1090, 4, seco)
    if seco: [pline(im, [(x, 590), (x + r.randint(-30, 30), 640), (x + r.randint(-40, 40), 700), (x + r.randint(-60, 60), 760)], mix(e, INK, .45), 5) for x in range(60, W, 130)]
    return im
def riac(im, t=0.0, n=1.0, seco=None):
    """riacho em corte: n = nível da água (0 seco, 1 cheio)"""
    im[:] = _riac(int(n < .05 if seco is None else seco)); y = lerp(1060, 540, n)
    if n > .03:
        P_ = [(x, y + 7 * math.sin(x * .012 + t * 2) + 4 * math.sin(x * .03 - t * 3)) for x in range(0, W + 40, 40)]; layer(im, .72, lambda v: poly(v, P_ + [(W, H), (0, H)], (26, 134, 184))); pline(im, P_, (206, 240, 246), 7); [arc(im, ((x0 + 60 * t) % (W + 300) - 150, y + 60 + 50 * k), 80, 12, 200, 340, (120, 200, 220), 5) for k, x0 in enumerate((200, 900, 1500, 600)) if y + 60 + 50 * k < 900]
def chuvaz(im, t, n=90, a=.7): r = np.random.RandomState(8); layer(im, a, lambda v: [line(v, (x, y), (x - 10, y + 46), (190, 226, 244), 4) for x, y in ((r.uniform(0, W), (r.uniform(0, 900) + t * 1300) % 960 - 40) for _ in range(n))])
@lru_cache(2)
def _fundag(k=0):
    im = np.zeros((H, W, 3), np.uint8); g = np.linspace(0, 1, H)[:, None, None]; im[:] = (np.array((58, 152, 184)) * (1 - g) + np.array((12, 62, 96)) * g).astype(np.uint8); pedrasf(im, 850, 1090, 9); return im
def fundag(im, t=0.0, plan=True):
    im[:] = _fundag(); layer(im, .12, lambda v: [poly(v, [(200 + 420 * k + 30 * math.sin(t * .5 + k), 0), (330 + 420 * k + 30 * math.sin(t * .5 + k), 0), (560 + 420 * k, 860), (260 + 420 * k, 860)], WHITE) for k in range(4)])
    [circ(im, (60 + 97 * k % W, (900 - (t * (24 + 5 * (k % 4)) + 131 * k)) % 860), 5 + k % 4, (170, 220, 234)) for k in range(14)] if plan else None
def olhin(im, p, r, s=1.0): circ(im, p, r, INK); circ(im, (p[0] - r * .3, p[1] - r * .3), max(1.5, r * .32), WHITE)
def patas(im, f, xs, y, l, c, s, t=0.0, w=6): [pline(im, [f(a, y), f(a + 14 * e, y + l * .55), f(a + (24 + 5 * math.sin(t * 5 + a)) * e, y + l)], c, w * s) for a, e in xs]
def libn(im, x, y, s=1.0, t=0.0, d=1, bote=0.0):
    """filhote (náiade) de libélula: predador, com a máscara que se estica"""
    c = (150, 126, 70); k = mix(c, INK, .3); f = lambda a, b: (x + d * a * s, y + b * s); patas(im, f, ((40, 1), (10, 1), (-20, -1)), 14, 64, k, s, t, 8); [ell(im, f(-60 - 26 * j, 4 - j), (30 - 3 * j) * s, (30 - 3 * j) * s, mix(c, INK, .08 * (j % 2))) for j in range(5)]; [poly(im, [f(-176, -4 + e * 4), f(-206, -14 + e * 16), f(-180, 8 + e * 4)], k) for e in (-1, 0, 1)]
    ell(im, f(6, 0), 54 * s, 34 * s, c); [poly(im, [f(10, -20), f(-60 - 10 * j, -34 + 14 * j), f(-50, -8 + 8 * j)], mix(c, YELLOW, .25)) for j in range(2)]; line(im, f(74, 18), f(74 + 80 * bote, 26), k, 11 * s) if bote > .02 else None; poly(im, [f(74 + 80 * bote, 14), f(100 + 80 * bote, 10), f(104 + 80 * bote, 34), f(74 + 80 * bote, 36)], k) if bote > .02 else None
    ell(im, f(66, -2), 32 * s, 28 * s, mix(c, WHITE, .1)); olhin(im, f(80, -14), 13 * s); arc(im, f(76, 8), 12 * s, 6 * s, 10, 170, INK, 4 * s)
def liba(im, x, y, s=1.0, t=0.0, d=1, c=(60, 170, 200)):
    """libélula adulta"""
    f = lambda a, b: (x + d * a * s, y + b * s); z = 10 * math.sin(t * 30); layer(im, .75, lambda v: [ell(v, f(10 + 16 * e, -64 - z * e * .3), 20 * s, 92 * s, (222, 240, 246), d * (16 * e + 4)) for e in (-1, 1)] + [ell(v, f(10 + 18 * e, 50 + z * e * .3), 16 * s, 72 * s, (206, 230, 240), d * (-20 * e)) for e in (-1, 1)])
    [rrect(im, min(f(-34 - 34 * j, 0)[0], f(-4 - 34 * j, 0)[0]), y - 9 * s, max(f(-34 - 34 * j, 0)[0], f(-4 - 34 * j, 0)[0]), y + 9 * s, 7 * s, mix(c, INK, .2 * (j % 2))) for j in range(6)]; ell(im, f(16, 0), 34 * s, 24 * s, c); circ(im, f(56, 0), 22 * s, mix(c, INK, .2)); [circ(im, f(62, b), 13 * s, (196, 60, 60)) for b in (-12, 12)]
def mosl(im, x, y, s=1.0, t=0.0):
    """larva de mosquito, pendurada na superfície pelo sifão"""
    c = (196, 170, 120); z = 8 * math.sin(t * 5); pts = [(x + 26 * s, y - 120 * s), (x + 10 * s, y - 84 * s), (x + z * s, y - 40 * s), (x - (6 - z) * s, y + 6 * s)]; pline(im, pts, c, 24 * s); [circ(im, lp2(pts[k], pts[k + 1], .5), 14 * s, mix(c, INK, .12)) for k in range(3)]; line(im, (x + 14 * s, y - 100 * s), (x + 44 * s, y - 158 * s), mix(c, INK, .4), 9 * s); circ(im, (x - (6 - z) * s, y + 22 * s), 26 * s, c); h = (x - (6 - z) * s, y + 58 * s); circ(im, h, 22 * s, mix(c, INK, .2)); [olhin(im, (h[0] + e * 13 * s, h[1]), 6 * s) for e in (-1, 1)]; [line(im, (h[0] + e * 8 * s, h[1] + 18 * s), (h[0] + (e * 18 + 4 * math.sin(t * 12)) * s, h[1] + 38 * s), WHITE, 4 * s) for e in (-1, 1)]
def pupm(im, x, y, s=1.0, t=0.0):
    """pupa de mosquito, em forma de vírgula"""
    c = (170, 120, 80); circ(im, (x, y), 46 * s, c); circ(im, (x + 10 * s, y - 8 * s), 40 * s, mix(c, WHITE, .12)); pline(im, [(x - 28 * s, y + 24 * s), (x - 20 * s, y + 70 * s), (x + 18 * s, y + 88 * s), (x + 52 * s, y + 70 * s)], c, 22 * s); [line(im, (x + e * 14 * s, y - 40 * s), (x + e * 24 * s, y - 70 * s), mix(c, INK, .4), 8 * s) for e in (-1, 1)]; olhin(im, (x + 20 * s, y + 4 * s), 10 * s)
def mosa(im, x, y, s=1.0, t=0.0):
    f = 14 * math.sin(t * 36); [ell(im, (x - 6 * s, y - 46 * s), 78 * s, 17 * s, (190, 210, 226), e * 26 - 60 + f) for e in (-1, 1)]; [pline(im, [(x + (-20 + 20 * k) * s, y + 8 * s), (x + (-60 + 50 * k) * s, y + 60 * s), (x + (-50 + 60 * k) * s, y + 116 * s)], (150, 150, 170), 5 * s) for k in range(4)]; ell(im, (x - 46 * s, y + 8 * s), 74 * s, 17 * s, (120, 100, 110), 8); [line(im, (x - (24 + 26 * k) * s, y - 8 * s), (x - (26 + 26 * k) * s, y + 24 * s), WHITE, 6 * s) for k in range(4)]; circ(im, (x + 24 * s, y), 26 * s, (100, 84, 96)); circ(im, (x + 56 * s, y + 12 * s), 17 * s, (80, 66, 80)); line(im, (x + 66 * s, y + 20 * s), (x + 116 * s, y + 66 * s), (170, 160, 180), 6 * s)
def efen(im, x, y, s=1.0, t=0.0, d=1):
    """filhote de efeméride: brânquias dos lados e três caudas"""
    c = (120, 152, 84); k = mix(c, INK, .35); f = lambda a, b: (x + d * a * s, y + b * s); [pline(im, [f(-110, 0), f(-160, e * 14), f(-214, e * (34 + 4 * math.sin(t * 4)))], k, 5 * s) for e in (-1, 0, 1)]; patas(im, f, ((46, 1), (22, 1), (-6, -1)), 14, 50, k, s, t, 7); [ell(im, f(-20 - 18 * j, 0), 22 * s, (24 - 3 * j) * s, mix(c, INK, .1 * (j % 2))) for j in range(6)]; [ell(im, f(-26 - 18 * j, -24 + 2 * j), 9 * s, 17 * s, mix(c, WHITE, .45), d * (24 + 8 * math.sin(t * 9 + j))) for j in range(5)]
    ell(im, f(22, 0), 42 * s, 28 * s, c); poly(im, [f(10, -22), f(-34, -34), f(-24, -8)], mix(c, YELLOW, .25)); ell(im, f(66, 2), 25 * s, 24 * s, mix(c, WHITE, .12)); olhin(im, f(74, -8), 9 * s); [pline(im, [f(84, 8), f(106, 14 + 10 * e), f(126, 8 + 20 * e)], k, 4 * s) for e in (-1, 1)]
def efea(im, x, y, s=1.0, t=0.0, d=1):
    c = (196, 160, 96); f = lambda a, b: (x + d * a * s, y + b * s); [pline(im, [f(-90, -4), f(-140, -30 + 12 * e), f(-196, -76 + 26 * e)], mix(c, INK, .3), 4 * s) for e in (-1, 1)]; layer(im, .8, lambda v: (poly(v, [f(20, -10), f(14, -80), f(-14, -148 + 8 * math.sin(t * 8)), f(-46, -156 + 8 * math.sin(t * 8)), f(-72, -132), f(-70, -90), f(-44, -40), f(-10, -8)], (232, 240, 236)), poly(v, [f(-10, -8), f(-66, -66), f(-60, -14)], (212, 226, 224)))); pline(im, [f(20, 0), f(-50, -2), f(-94, -8)], c, 20 * s); patas(im, f, ((30, 1), (10, -1)), 8, 54, mix(c, INK, .4), s, 0, 5); circ(im, f(36, -2), 18 * s, mix(c, INK, .1)); circ(im, f(56, -4), 14 * s, c); olhin(im, f(60, -8), 8 * s)
def perc(im, x, y, s=1.0, t=0.0, d=1):
    """percevejo aquático com 'remos'"""
    c = (120, 82, 60); f = lambda a, b: (x + d * a * s, y + b * s); z = 16 * math.sin(t * 5); [pline(im, [f(-10, e * 20), f(-50 - z, e * 62), f(-100 - z * 1.6, e * 84)], mix(c, INK, .3), 9 * s) for e in (-1, 1)]; [pline(im, [f(40, e * 18), f(76, e * 40), f(98, e * 18)], mix(c, INK, .3), 9 * s) for e in (-1, 1)]; ell(im, (x, y), 78 * s, 44 * s, c); poly(im, [f(30, 0), f(4, -34), f(-70, 0), f(4, 34)], mix(c, YELLOW, .28)); line(im, f(4, 0), f(-76, 0), mix(c, INK, .4), 5 * s); ell(im, f(66, 0), 24 * s, 28 * s, mix(c, INK, .15)); [olhin(im, f(74, e * 18), 8 * s) for e in (-1, 1)]
def mega(im, x, y, s=1.0, t=0.0, d=1):
    """larva de megalóptero, com mandíbulas grandes"""
    c = (92, 70, 62); f = lambda a, b: (x + d * a * s, y + b * s + 6 * s * math.sin(t * 3 + a * .03)); [line(im, f(-24 - 24 * j, 0), f(-34 - 24 * j, e * 44), mix(c, WHITE, .25), 6 * s) for j in range(7) for e in (-1, 1)]; [ell(im, f(-20 - 24 * j, 0), 20 * s, (24 - 1.6 * j) * s, mix(c, WHITE, .12 * (j % 2))) for j in range(7)]; patas(im, f, ((44, 1), (22, 1), (4, -1)), 14, 46, mix(c, INK, .2), s, t, 7); [rrect(im, min(f(a, 0)[0], f(a + 24, 0)[0]), y - 24 * s, max(f(a, 0)[0], f(a + 24, 0)[0]), y + 24 * s, 7 * s, mix(c, ORANGE, .2)) for a in (0, 26, 52)]
    ell(im, f(96, 0), 28 * s, 27 * s, mix(c, ORANGE, .35)); z = 6 * math.sin(t * 4); [pline(im, [f(116, e * 14), f(144, e * (22 + z)), f(150, e * (4 + z * .5))], INK, 9 * s) for e in (-1, 1)]; olhin(im, f(100, -12), 7 * s)
def tric(im, x, y, s=1.0, t=0.0, d=1, q=1.0):
    """larva de tricóptero dentro da casinha de areia e pedaços de planta (q = quanto já construiu)"""
    f = lambda a, b: (x + d * a * s, y + b * s); c = (206, 178, 120); patas(im, f, ((66, 1), (82, 1)), 8, 44, mix(c, INK, .4), s, t, 7); ell(im, f(70, 0), 34 * s, 19 * s, c); circ(im, f(104, 0), 21 * s, (140, 92, 56)); olhin(im, f(112, -6), 7 * s); r = np.random.RandomState(4); n = int(90 * q); ell(im, f(-20, 0), 60 * s, 14 * s, c) if q < 1 else None
    G_ = sorted([(r.uniform(-116, 58), r.uniform(-1, 1), r.uniform(9, 17), r.randint(0, 5)) for _ in range(90)]); [ell(im, f(a, b * (20 + 12 * (a + 116) / 174)), z * s, z * .8 * s, ((186, 160, 120), (150, 126, 100), (214, 190, 146), (104, 134, 74), (128, 92, 66))[k]) for a, b, z, k in G_[90 - n:]]
def trica(im, x, y, s=1.0, t=0.0, d=1): c = (160, 116, 74); f = lambda a, b: (x + d * a * s, y + b * s); [pline(im, [f(52, -8), f(100, -40 + 14 * e), f(160, -56 + 34 * e)], mix(c, INK, .3), 4 * s) for e in (-1, 1)]; patas(im, f, ((30, 1), (0, -1)), 14, 46, mix(c, INK, .4), s, 0, 6); poly(im, [f(50, -18), f(-20, -54), f(-116, 6), f(-100, 26), f(20, 20)], c); [line(im, f(30, -14), f(-90 + 10 * k, -6 + 12 * k), mix(c, INK, .3), 4 * s) for k in range(3)]; circ(im, f(54, 0), 20 * s, mix(c, INK, .2)); olhin(im, f(62, -6), 7 * s)
def ovosz(im, x, y, s=1.0, n=14): r = np.random.RandomState(1); [(circ(im, (x + a * s, y + b * s), 15 * s, (226, 214, 170)), circ(im, (x + a * s - 4 * s, y + b * s - 5 * s), 5 * s, WHITE)) for a, b in ((r.uniform(-60, 60), r.uniform(-30, 30)) for _ in range(n))]
BICHOS = {'lib': libn, 'mos': mosl, 'efe': efen, 'per': perc, 'meg': mega, 'tri': tric}
def bolsaz(im, x, y, s=1.0, q=1.0, n=0, t=0.0):
    """habitat artificial: bolsa de malha de nylon com pedrinhas; n = insetos dentro"""
    r = np.random.RandomState(6); poly(im, [(x - 150 * s, y - 100 * s), (x + 150 * s, y - 100 * s), (x + 178 * s, y + 90 * s), (x + 130 * s, y + 130 * s), (x - 130 * s, y + 130 * s), (x - 178 * s, y + 90 * s)], (60, 88, 100)); P_ = sorted([(r.uniform(-140, 140), r.uniform(-60, 104), r.uniform(26, 40), r.rand()) for _ in range(44)], key=lambda p: p[1])
    [(ell(im, (x + a * s, y + b * s), z * s, z * .72 * s, mix((160, 150, 138), (120, 100, 86), k)), ell(im, (x + (a - 8) * s, y + (b - 7) * s), z * .4 * s, z * .22 * s, (206, 200, 190))) for a, b, z, k in P_[:int(44 * q)]]
    [(efen, libn, perc)[k % 3](im, x + (-90 + 90 * (k % 3)) * s, y + (-50 + 70 * (k // 3)) * s, .34 * s, t + k, 1 if k % 2 else -1) for k in range(n)]
    layer(im, .55, lambda v: [(line(v, (x + (-150 + 25 * k) * s, y - 100 * s), (x + (-150 + 25 * k - 28) * s, y + 126 * s), (190, 236, 226), 3), line(v, (x + (-150 + 25 * k) * s, y - 100 * s), (x + (-150 + 25 * k + 28) * s, y + 126 * s), (190, 236, 226), 3)) for k in range(13)]); rrect(im, x - 160 * s, y - 116 * s, x + 160 * s, y - 88 * s, 10 * s, (236, 120, 60)); arc(im, (x, y - 112 * s), 56 * s, 56 * s, 180, 360, (236, 120, 60), 12 * s)
def gibi(im, x, y, s=1.0, q=1.0, u=0.0):
    """página de quadrinhos inventada: seis quadros com cenas próprias"""
    rrect(im, x - 196 * s, y - 266 * s, x + 196 * s, y + 266 * s, 6 * s, INK); rrect(im, x - 190 * s, y - 260 * s, x + 190 * s, y + 260 * s, 6 * s, (246, 242, 230)); C_ = ((120, 190, 228), (236, 178, 104), (36, 128, 170), (24, 92, 130), (236, 206, 150), (90, 70, 150))
    for k in range(6):
        if q * 6 <= k: break
        x0 = x + (-174 + 180 * (k % 2)) * s; y0 = y + (-244 + 168 * (k // 2)) * s; x1, y1 = x0 + 168 * s, y0 + 154 * s; rrect(im, x0, y0, x1, y1, 2, C_[k]); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        (lambda: (circ(im, (cx + 40 * s, cy - 36 * s), 18 * s, YELLOW), poly(im, [(x0, y1), (x0, cy + 20 * s), (x1, cy + 34 * s), (x1, y1)], (92, 150, 74))), lambda: [ell(im, (x0 + (26 + 38 * j) * s, y1 - 16 * s), 20 * s, 13 * s, (150, 126, 100)) for j in range(4)], lambda: efen(im, cx + 14 * s, cy, .42 * s, u), lambda: libn(im, cx + 14 * s, cy, .42 * s, u), lambda: pline(im, [(cx - 50 * s, cy + 50 * s), (cx, cy), (cx + 40 * s, cy - 46 * s)], (150, 110, 60), 8 * s), lambda: liba(im, cx + 10 * s, cy, .42 * s, 0))[k](); rrect(im, x0, y0, x1, y1, 2, INK, max(2, 5 * s))
@lru_cache(2)
def _paginona(k=0):
    im = np.zeros((H, W, 3), np.uint8); im[:] = (244, 238, 222); r = np.random.RandomState(2)
    for y in range(20, H, 26):
        for x in range(20 + 13 * ((y // 26) % 2), W, 26): circ(im, (x, y), 3 + 4 * (y / H), (232, 214, 182))
    return im
def paginona(im): im[:] = _paginona()
def qpos(k): return 330 + 630 * (k % 3), 560 + 265 * (k // 3)
# ===== A Divina Comédia (viagem de Dante) =====
@lru_cache(2)
def _selva(k=0):
    im = np.zeros((H, W, 3), np.uint8); g = np.linspace(0, 1, H)[:, None, None]; im[:] = (np.array((20, 34, 50)) * (1 - g) + np.array((40, 66, 70)) * g).astype(np.uint8); r = np.random.RandomState(4)
    for z, (n, c, w) in enumerate(((16, (34, 60, 68), 26), (12, (24, 44, 54), 42), (8, (12, 24, 34), 74))):
        for j in range(n):
            x = (j + r.uniform(.1, .9)) * W / n; b = r.uniform(-70, 70); y1 = 800 + 60 * z; pline(im, [(x, y1 + 200), (x + b * .3, 600), (x + b, 300), (x + b * .4, -20)], c, w); [pline(im, [(x + b * (.3 + .2 * i), 620 - 130 * i), (x + b + e * 90, 560 - 140 * i), (x + b + e * 170, 420 - 150 * i)], c, w * .34) for i in range(3) for e in (-1, 1)]
    poly(im, [(0, 860), (500, 820), (1000, 846), (1500, 815), (W, 850), (W, H), (0, H)], (10, 22, 28)); poly(im, [(820, H), (1100, H), (1010, 850), (960, 850)], (50, 66, 62)); return im
def selva(im, t=0.0, olhos=True):
    im[:] = _selva(); [[circ(im, (x + d * 15, y), 7, (240, 210, 90)) for d in (-1, 1)] for k, (x, y) in enumerate(((210, 520), (1690, 470), (1500, 640), (420, 650))) if olhos and math.sin(t * 1.7 + k * 2) > -.8]; layer(im, .10, lambda v: [ell(v, ((300 + 520 * k + 30 * t) % (W + 700) - 350, 760 + 30 * (k % 2)), 330, 40, (200, 220, 224)) for k in range(5)])
def _rob(im, x, y, s, c, sk, act, d, t, dob):
    f = lambda a, b: (x + d * a * s, y + b * s); z = math.sin(t * 2.4)
    [ell(im, f(a, -4), 22 * s, 9 * s, (70, 46, 34)) for a in (-16, 20)]; poly(im, [f(-32, -206), f(32, -206), f(50 + 2 * z, -8), f(-46 + 2 * z, -8)], c); [line(im, f(a, -150), f(a * 1.5, -14), mix(c, INK, .2), 4 * s) for a in (-14, 4, 20)]; line(im, f(-34, -140), f(36, -140), dob, 8 * s); line(im, f(0, -216), f(0, -200), sk, 20 * s)
    A = {'aponta': [f(30, -192), f(70, -200), f(116, -226 + 4 * z)], 'medo': [f(28, -192), f(56, -220), f(40, -256 + 4 * z)], 'livro': [f(30, -190), f(52, -154), f(24, -140)], 'reza': [f(30, -190), f(48, -164), f(12, -176)], 'cima': [f(28, -194), f(60, -240), f(78, -296 + 4 * z)]}.get(act, [f(30, -190), f(44, -150), f(38, -112)]); B = [f(-30, -190), f(-46, -150), f(-40, -112)] if act != 'medo' else [f(-28, -192), f(-56, -220), f(-40, -256 - 4 * z)]
    for P_ in (B, A): pline(im, P_, mix(c, INK, .12), 24 * s); circ(im, P_[-1], 12 * s, sk)
    if act == 'livro': rrect(im, min(f(6, 0)[0], f(44, 0)[0]), y - 172 * s, max(f(6, 0)[0], f(44, 0)[0]), y - 126 * s, 3, (150, 90, 50))
    return f
def _ros(im, f, sk, s, mood):
    circ(im, f(0, -248), 34 * s, sk); poly(im, [f(30, -254), f(44, -240), f(30, -236)], mix(sk, INK, .1)); [circ(im, f(a, -254), 4.4 * s, INK) for a in (4, 22)]; [line(im, f(a - 7, -266 + (3 if mood == 'medo' else 0)), f(a + 7, -266 - (3 if mood == 'medo' else 0)), mix(sk, INK, .5), 4 * s) for a in (4, 22)]
    if mood == 'riso': arc(im, f(14, -236), 10 * s, 7 * s, 10, 170, mix(sk, INK, .6), 4 * s)
    elif mood == 'medo': ell(im, f(14, -228), 7 * s, 8 * s, mix(sk, INK, .7))
    else: line(im, f(6, -230), f(22, -230), mix(sk, INK, .6), 4 * s)
def dantz(im, x, y, s=1.0, t=0.0, act='pe', d=1, mood='neutro'):
    """Dante de corpo inteiro: túnica e touca vermelhas (pés em y)"""
    c = (196, 48, 44); sk = (226, 180, 140); f = _rob(im, x, y, s, c, sk, act, d, t, (120, 26, 30)); _ros(im, f, sk, s, mood); poly(im, [f(-34, -238), f(-38, -270), f(-20, -300), f(12, -304), f(36, -284), f(36, -268), f(-14, -264), f(-20, -226)], c); poly(im, [f(-20, -266), f(-6, -266), f(-10, -222), f(-22, -226)], WHITE); line(im, f(-34, -268), f(36, -270), mix(c, INK, .35), 7 * s); poly(im, [f(-34, -300), f(-10, -312), f(-46, -276), f(-60, -262)], mix(c, INK, .2))
def virgz(im, x, y, s=1.0, t=0.0, act='pe', d=1, mood='neutro', a=1.0):
    """Virgílio: toga clara e coroa de louros"""
    def g(v):
        c = (214, 222, 236); sk = (206, 188, 180); f = _rob(v, x, y, s, c, sk, act, d, t, (90, 110, 170)); poly(v, [f(-32, -204), f(6, -204), f(46, -90), f(40, -50)], (90, 110, 170)); _ros(v, f, sk, s, mood); poly(v, [f(-34, -240), f(-37, -266), f(-14, -288), f(18, -286), f(35, -264), f(8, -270), f(-18, -262), f(-22, -238)], (150, 146, 150)); [ell(v, f(-32 + 13 * k, -274 - 8 * math.sin(k / 5 * math.pi)), 11 * s, 5.5 * s, (90, 170, 90), d * (-50 + 20 * k)) for k in range(6)]
    layer(im, a, g) if a < .99 else g(im)
def beatz(im, x, y, s=1.0, t=0.0, act='pe', d=1, mood='riso', luz=1.0):
    """Beatriz: véu branco, manto verde, vestido vermelho"""
    [layer(im, .10 * luz, lambda v, k=k: circ(v, (x, y - 170 * s), (150 + 40 * k + 6 * math.sin(t * 3)) * s, (255, 238, 180))) for k in range(3)] if luz > 0 else None
    sk = (232, 190, 152); f0 = lambda a, b: (x + d * a * s, y + b * s); poly(im, [f0(-46, -268), f0(-10, -296), f0(26, -286), f0(10, -200), f0(-40, -60), f0(-70, -60)], (244, 244, 238)); f = _rob(im, x, y, s, (206, 62, 66), sk, act, d, t, GOLD); poly(im, [f(-34, -206), f(-8, -206), f(-24, -8), f(-60, -8)], (60, 140, 96)); _ros(im, f, sk, s, mood); poly(im, [f(-34, -224), f(-40, -262), f(-16, -290), f(20, -288), f(36, -262), f(2, -276), f(-20, -258), f(-20, -216)], (244, 244, 238)); [ell(im, f(-22 + 13 * k, -282 - 5 * math.sin(k / 4 * math.pi)), 9 * s, 5 * s, (90, 160, 80), d * (-30 + 15 * k)) for k in range(5)]
def lobaz(im, x, y, s=1.0, t=0.0, d=1):
    c = (128, 126, 134); f = lambda a, b: (x + d * a * s, y + b * s); [pline(im, [f(a, -84), f(a + 6, -42), f(a - 2, 0)], mix(c, INK, .16 * (k % 2)), 19 * s) for k, a in enumerate((-94, -70, 66, 90))]; ell(im, f(0, -112), 118 * s, 46 * s, c); pline(im, [f(-108, -118), f(-160, -92), f(-176, -40 + 8 * math.sin(t * 3))], c, 24 * s); poly(im, [f(66, -146), f(120, -196), f(150, -180), f(120, -110), f(70, -90)], c); poly(im, [f(112, -196), f(160, -206), f(222, -172), f(218, -156), f(150, -148)], c); [poly(im, [f(a, -198), f(a + 8, -240), f(a + 28, -200)], mix(c, INK, .2)) for a in (112, 134)]; circ(im, f(164, -184), 7 * s, YELLOW); circ(im, f(220, -168), 8 * s, INK); [poly(im, [f(a, -154), f(a + 10, -154), f(a + 5, -138)], WHITE) for a in (180, 198)]; [line(im, f(a, -140), f(a + 6, -90), mix(c, INK, .25), 4 * s) for a in (-50, -30, -10, 10)]
NC = [(150, 160, 190), (200, 110, 150), (196, 140, 80), (210, 176, 70), (220, 110, 60), (214, 76, 50), (180, 40, 44), (110, 50, 100), (90, 170, 210)]
def funil(im, x, y, s=1.0, q=1.0, hl=-1, t=0.0, num=True):
    """inferno em forma de cone, com nove círculos; hl = círculo aceso (0 a 8)"""
    n = int(clamp(q) * 9 + .001); poly(im, [(x - 420 * s, y), (x + 420 * s, y), (x + 34 * s, y + 560 * s), (x - 34 * s, y + 560 * s)], (40, 22, 30))
    for k in range(n):
        w = (400 - 43 * k) * s; yy = y + 60 * k * s; c = NC[k]; c = c if hl in (-1, k) else mix(c, INK, .66); ell(im, (x, yy + 20 * s), w, w * .15 + 6 * s, mix(c, INK, .5)); ell(im, (x, yy), w, w * .15 + 6 * s, c); ell(im, (x, yy + 2 * s), w * .84, w * .11 + 3 * s, (40, 22, 30)); T(im, str(k + 1), x - w - 34 * s, yy, int(44 * s), c if hl in (-1, k) else GREY, 'anton') if num else None
def monte(im, x, y, s=1.0, q=1.0, hl=-1, t=0.0, num=True):
    """montanha do purgatório: sete terraços e jardim no alto (base em y)"""
    ell(im, (x, y + 6 * s), 520 * s, 46 * s, (60, 130, 170))
    for k in range(7):
        if q * 7 < k + .01: break
        w0, w1 = (400 - 46 * k) * s, (400 - 46 * (k + 1) + 22) * s; y0 = y - 66 * k * s; c = mix((150, 126, 112), (214, 190, 150), k / 6); c = c if hl in (-1, k) else mix(c, INK, .5); c = YELLOW if hl == k else c; poly(im, [(x - w0, y0), (x + w0, y0), (x + w1, y0 - 66 * s), (x - w1, y0 - 66 * s)], c); poly(im, [(x + w0 * .3, y0), (x + w0, y0), (x + w1, y0 - 66 * s), (x + w1 * .3, y0 - 66 * s)], mix(c, INK, .14)); line(im, (x - w1, y0 - 66 * s), (x + w1, y0 - 66 * s), mix(c, WHITE, .4), 6 * s); T(im, str(k + 1), x - w0 - 20 * s, y0 - 30 * s, int(42 * s), WHITE, 'anton') if num else None
    if q > .99: yt = y - 462 * s; ell(im, (x, yt), 104 * s, 16 * s, (90, 170, 90)); [(line(im, (x + a * s, yt), (x + a * s, yt - 50 * s), (110, 76, 50), 9 * s), circ(im, (x + a * s, yt - 70 * s), 32 * s, (80, 160 + 10 * (k % 2), 84))) for k, a in enumerate((-60, 0, 60))]
@lru_cache(4)
def _ceuz(luz):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((xx - 960) / 1.25) ** 2 + (yy - 330) ** 2) / 900; d = np.clip(d, 0, 1)[..., None]; a, b = np.array((255, 244, 206)), np.array((26, 44, 110)); k = np.clip((d - .06) / .8, 0, 1) ** (.45 + .35 * luz); im = (a * (1 - k) + b * k).astype(np.uint8); im = np.ascontiguousarray(im)
    for j in range(9): r_ = 120 + 92 * j; ell_ = mix((255, 236, 170), (120, 140, 210), j / 8); arc(im, (960, 330), r_ * 1.25, r_, 0, 360, ell_, 5)
    return im
def ceuz(im, t=0.0, luz=1, almas=60):
    im[:] = _ceuz(luz); r = np.random.RandomState(7)
    for _ in range(almas): j = r.randint(1, 9); a = r.uniform(0, 6.283) + t * .06 * (1 if j % 2 else -1); R_ = 120 + 92 * j; p = (960 + 1.25 * R_ * math.cos(a), 330 + R_ * math.sin(a)); circ(im, p, 6 + 3 * math.sin(t * 3 + j + a * 5), (255, 250, 226))
def estr(im, x, y, r, c=YELLOW, a=0.0, borda=None): P_ = [(x + (r if j % 2 == 0 else r * .44) * math.sin(j * math.pi / 5 + a), y - (r if j % 2 == 0 else r * .44) * math.cos(j * math.pi / 5 + a)) for j in range(10)]; poly(im, P_, c); poly(im, P_, borda, 6) if borda else None
@lru_cache(2)
def _noitez(k=0):
    im = np.zeros((H, W, 3), np.uint8); g = np.linspace(0, 1, H)[:, None, None]; im[:] = (np.array((18, 22, 62)) * (1 - g) + np.array((62, 44, 104)) * g).astype(np.uint8); r = np.random.RandomState(5); [circ(im, (r.randint(0, W), r.randint(0, 880)), r.randint(1, 4), mix((90, 100, 160), WHITE, r.rand())) for _ in range(260)]; poly(im, [(0, 900), (300, 850), (700, 890), (1200, 840), (1600, 880), (W, 850), (W, H), (0, H)], (14, 16, 40)); return im
def noitez(im): im[:] = _noitez()
def caront(im, x, y, s=1.0, t=0.0, almas=5, d=1):
    """barqueiro Caronte com as almas no barco"""
    y += 6 * s * math.sin(t * 2); f = lambda a, b: (x + d * a * s, y + b * s); [(ell(im, f(-150 + 52 * k, -66), 21 * s, 44 * s, (170, 184, 200)), circ(im, f(-150 + 52 * k, -118), 19 * s, (200, 208, 220)), [circ(im, f(-154 + 52 * k + 10 * e, -120), 3.4 * s, INK) for e in (0, 1)]) for k in range(almas)]; poly(im, [f(-260, -60), f(-210, 0), f(190, 0), f(260, -70), f(214, 40), f(-214, 40)], (86, 54, 40)); line(im, f(-214, 0), f(200, 0), (54, 34, 28), 6 * s); poly(im, [f(116, -170), f(170, -170), f(186, -10), f(100, -10)], (70, 60, 84)); circ(im, f(144, -196), 30 * s, (180, 150, 130)); poly(im, [f(122, -186), f(170, -186), f(150, -130)], WHITE); poly(im, [f(108, -186), f(120, -232), f(162, -236), f(180, -200), f(150, -214)], (70, 60, 84)); [circ(im, f(a, -200), 6 * s, (255, 130, 60)) for a in (138, 158)]; z = 24 * math.sin(t * 2.4); line(im, f(130, -210), f(230 + z, 90), (150, 110, 70), 12 * s)
def ventoz(im, t, y0=260, y1=820, c=(190, 200, 230), n=9): [layer(im, .5, lambda v, k=k: pline(v, [(x, lerp(y0, y1, k / (n - 1)) + 34 * math.sin(x * .006 + t * 3 + k)) for x in range(int((k * 330 + t * 900) % 2600) - 700, int((k * 330 + t * 900) % 2600), 40)], c, 9)) for k in range(n)]
def almaz(im, x, y, s=1.0, t=0.0, a=0, c=(214, 222, 240)): f = lambda p: xf([p], x, y, s, a)[0]; poly(im, [f((-26, -90)), f((26, -90)), f((34 + 6 * math.sin(t * 4), 40)), f((10, 16)), f((-8, 44)), f((-34, 18))], c); circ(im, f((0, -112)), 26 * s, c); [circ(im, f((e * 10, -114)), 4 * s, INK) for e in (-1, 1)]
def hqd(im, x, y, s=1.0, q=1.0, u=0.0):
    """página de HQ inventada por nós, com a viagem em seis quadros"""
    rrect(im, x - 196 * s, y - 266 * s, x + 196 * s, y + 266 * s, 6 * s, INK); rrect(im, x - 190 * s, y - 260 * s, x + 190 * s, y + 260 * s, 6 * s, (246, 242, 230)); C_ = ((30, 54, 62), (120, 40, 40), (90, 170, 210), (232, 170, 110), (36, 52, 120), (255, 236, 170))
    for k in range(6):
        if q * 6 <= k: break
        x0 = x + (-174 + 180 * (k % 2)) * s; y0 = y + (-244 + 168 * (k // 2)) * s; x1, y1 = x0 + 168 * s, y0 + 154 * s; rrect(im, x0, y0, x1, y1, 2, C_[k]); cx = (x0 + x1) / 2
        (lambda: ([line(im, (cx + a * s, y0), (cx + a * s, y1), (14, 30, 38), 13 * s) for a in (-66, -30, 50, 74)], dantz(im, cx, y1 - 6 * s, .4 * s, 0)), lambda: funil(im, cx, y0 + 30 * s, .19 * s, 1, -1, 0, False), lambda: almaz(im, cx, (y0 + y1) / 2 + 20 * s, .7 * s, 0), lambda: monte(im, cx, y1 - 10 * s, .19 * s, 1, -1, 0, False), lambda: (dantz(im, cx - 34 * s, y1 - 6 * s, .4 * s, 0), virgz(im, cx + 36 * s, y1 - 6 * s, .4 * s, 0, 'pe', -1)), lambda: estr(im, cx, (y0 + y1) / 2, 46 * s, (240, 170, 40)))[k](); rrect(im, x0, y0, x1, y1, 2, INK, max(2, 5 * s))
def mundoz(im, x, y, s=1.0, q=1.0, t=0.0):
    """corte do mundo de Dante: funil no hemisfério de cima, montanha no de baixo, céus em volta"""
    [arc(im, (x, y), (300 + 34 * k) * s, (300 + 34 * k) * s, 0, 360, mix((120, 140, 210), (255, 236, 170), k / 4), 5 * s) for k in range(5)]; circ(im, (x, y), 260 * s, (56, 130, 170)); arc(im, (x, y), 260 * s, 260 * s, 0, 360, WHITE, 5 * s); poly(im, [(x + 260 * s * math.cos(a), y - 260 * s * math.sin(a)) for a in np.linspace(.35, math.pi - .35, 30)], (150, 112, 76)); poly(im, [(x - 130 * s, y - 226 * s), (x + 130 * s, y - 226 * s), (x + 8 * s, y - 6 * s), (x - 8 * s, y - 6 * s)], (70, 24, 30)); [line(im, (x - (118 - 13 * k) * s, y + (-206 + 23 * k) * s), (x + (118 - 13 * k) * s, y + (-206 + 23 * k) * s), NC[k], 7 * s) for k in range(9)]; line(im, (x, y - 6 * s), (x, y + 236 * s), (240, 210, 120), 5 * s); poly(im, [(x - 90 * s, y + 244 * s), (x + 90 * s, y + 244 * s), (x + 22 * s, y + 372 * s), (x - 22 * s, y + 372 * s)], (214, 190, 150)); [line(im, (x - (80 - 9 * k) * s, y + (262 + 17 * k) * s), (x + (80 - 9 * k) * s, y + (262 + 17 * k) * s), (140, 112, 90), 4 * s) for k in range(6)]
# ===== dentro da Terra: camadas, placas, terremoto (O que tem debaixo da Terra?) =====
CAMT = [(112, 164, 84), (150, 104, 66), (206, 92, 44), (236, 140, 44), (250, 206, 90)]  # capim, crosta, manto, núcleo externo, interno
def terrac(im, x, y, R, hl=-1, t=0.0, corte=1.0, rot=0.0):
    """Terra com fatia aberta: 0 crosta, 1 manto, 2 núcleo externo, 3 núcleo interno (hl acende uma camada)"""
    globe(im, x, y, R, -50 + rot); L_ = ((1.0, (150, 104, 66)), (.965, (206, 84, 44)), (.55, (240, 150, 50)), (.22, (255, 226, 130))); a0, a1 = math.radians(-58), math.radians(-58 + 116 * corte)
    if corte < .03: return
    for k, (r, c) in enumerate(L_):
        c = c if hl in (-1, k) else mix(c, INK, .62); poly(im, [(x, y)] + [(x + R * r * math.cos(a), y + R * r * math.sin(a)) for a in np.linspace(a0, a1, 40)], c)
    [line(im, (x, y), (x + R * math.cos(a), y + R * math.sin(a)), (60, 34, 30), 5) for a in (a0, a1)]
    if hl in (-1, 1): [arc(im, (x, y), R * f, R * f, -40 + 26 * k + 8 * math.sin(t + k), -26 + 26 * k + 8 * math.sin(t + k), (246, 150, 90), 7) for k in range(4) for f in (.68, .84)]
def casat(im, x, y, s=1.0, c=(236, 200, 140), tr=0.0, t=0.0, luz=True):
    """casa simples; tr = força do tremor"""
    a = 5 * tr * math.sin(t * 34 + x); dx = 9 * tr * math.sin(t * 41 + x) * s; f = lambda P_: xf(P_, x + dx, y, s, a); poly(im, f([(-110, 0), (-110, -130), (110, -130), (110, 0)]), c); poly(im, f([(-134, -126), (0, -218), (134, -126)]), (190, 80, 56)); poly(im, f([(-26, 0), (-26, -86), (26, -86), (26, 0)]), (120, 76, 50)); [poly(im, f([(e * 72 - 24, -54), (e * 72 - 24, -100), (e * 72 + 24, -100), (e * 72 + 24, -54)]), (255, 230, 140) if luz else (90, 110, 140)) for e in (-1, 1)]; [line(im, *f([(e * 72, -54), (e * 72, -100)]), (120, 76, 50), 4 * s) for e in (-1, 1)]
@lru_cache(3)
def _bairro(k):
    im = np.zeros((H, W, 3), np.uint8); g = np.linspace(0, 1, H)[:, None, None]; a, b = ((126, 192, 232), (236, 240, 226)) if k == 0 else ((60, 60, 110), (236, 150, 110)); im[:] = (np.array(a) * (1 - g) + np.array(b) * g).astype(np.uint8); [poly(im, [(x, 620), (x + 340, 430), (x + 720, 620)], (126, 158, 150)) for x in (-140, 420, 980, 1500)]; r = np.random.RandomState(3)
    bgfill_(im, CAMT[0], 600, 640); 
    for j, (y0, c) in enumerate(((636, (146, 100, 64)), (740, (120, 80, 56)), (850, (96, 64, 50)), (960, (74, 48, 44)))): poly(im, [(0, y0)] + [(x, y0 + 10 * math.sin(x * .008 + j * 2)) for x in range(0, W + 60, 60)] + [(W, H), (0, H)], c); [ell(im, (r.randint(0, W), y0 + r.randint(30, 96)), r.randint(10, 26), r.randint(7, 16), mix(c, WHITE, .14)) for _ in range(26)]
    return im
def bairro(im, t=0.0, tr=0.0, k=0, n=5, casas=True):
    """rua com casas e o chão em corte"""
    im[:] = _bairro(k); [casat(im, 230 + 1460 * j / max(1, n - 1), 612, .95 + .1 * (j % 2), ((236, 200, 140), (160, 206, 214), (240, 176, 150), (206, 220, 160), (222, 196, 226))[j % 5], tr, t + j) for j in range(n)] if casas else None
def ondast(im, x, y, t, a=1.0, n=6, c=YELLOW, R=1100): layer(im, a, lambda v: [circ(v, (x, y), r, mix(c, RED, r / R), max(3, 14 * (1 - r / R))) for r in (((t * 340 + k * R / n) % R) for k in range(n)) if r > 20])
def sismog(im, x, y, w, h, t, amp=1.0, ini=0.0):
    """papel do sismógrafo com o traço"""
    rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 10, (248, 246, 236)); [line(im, (x - w / 2 + w * k / 12, y - h / 2 + 6), (x - w / 2 + w * k / 12, y + h / 2 - 6), (214, 224, 220), 3) for k in range(1, 12)]; [line(im, (x - w / 2 + 6, y - h / 2 + h * k / 6), (x + w / 2 - 6, y - h / 2 + h * k / 6), (214, 224, 220), 3) for k in range(1, 6)]
    P_ = []; r = np.random.RandomState(2); ph = r.uniform(0, 6, 5)
    for i in range(int(w / 5)):
        q = i / (w / 5); e = math.exp(-((q - .45) / .16) ** 2) + .55 * math.exp(-((q - .68) / .14) ** 2) + .03; P_.append((x - w / 2 + 14 + (w - 28) * q, y + h * .44 * amp * e * math.sin(i * 1.15 + ph[0]) * (.6 + .4 * math.sin(i * .37 + ph[1]))))
    n = max(2, int(len(P_) * clamp((t - ini) / 2.4))); pline(im, P_[:n], RED, 6); circ(im, P_[n - 1], 9, INK)
def placast(im, x, y, w, h, u, q=0.0, quebra=0.0, tr=0.0):
    """dois blocos de rocha que se empurram; q = quanto entortou; quebra = 0/1"""
    d = 5 * tr * math.sin(u * 40); C_ = ((112, 164, 84), (156, 112, 74), (128, 90, 62), (104, 72, 54))
    for e in (-1, 1):
        off = e * -46 * quebra
        for k, c in enumerate(C_):
            y0 = y + h * (0, .12, .42, .72)[k]; P_ = []; y1 = y + h
            for j in range(13): xx = x + e * w / 2 * (1 - j / 12) + e * 3; bend = -80 * q * (1 - quebra) * (j / 12) ** 2.2; P_.append((xx + d, y0 + bend + off * (1 if quebra else 0)))
            poly(im, P_ + [(x + e * 3 + d, y1 + off), (x + e * w / 2 + d, y1 + off)], c)
        line(im, (x + e * 3 + d, y + off - 80 * q * (1 - quebra)), (x + e * 3 + d, y + h + off), (50, 30, 30), 6)
def boom(im, x, y, r, s, c=YELLOW, a=0.0, size=None): n = 13; poly(im, [(x + r * (1.0 if j % 2 == 0 else .66) * 1.35 * math.cos(j * math.pi / n + a), y + r * (1.0 if j % 2 == 0 else .66) * math.sin(j * math.pi / n + a)) for j in range(2 * n)], INK); poly(im, [(x + (r - 12) * (1.0 if j % 2 == 0 else .66) * 1.35 * math.cos(j * math.pi / n + a), y + (r - 12) * (1.0 if j % 2 == 0 else .66) * math.sin(j * math.pi / n + a)) for j in range(2 * n)], c); T(im, s, x, y, int(size or r * .62), RED, 'anton')
def antonia(im, x, y, s=1.0, t=0.0, mood='neutro', d=1): cara(im, x, y, s, (236, 110, 90), SKINS[1], 'coque', mood, t)
def irmao_(im, x, y, s=1.0, t=0.0, mood='neutro'): cara(im, x, y, s, (70, 150, 200), SKINS[1], 'curto', mood, t)
def hqt(im, x, y, s=1.0, q=1.0, u=0.0):
    """página de HQ inventada por nós: descanso, tremor, vizinhos, pergunta, Terra, conta"""
    rrect(im, x - 196 * s, y - 266 * s, x + 196 * s, y + 266 * s, 6 * s, INK); rrect(im, x - 190 * s, y - 260 * s, x + 190 * s, y + 260 * s, 6 * s, (246, 242, 230)); C_ = ((170, 214, 236), (250, 206, 110), (190, 224, 180), (206, 190, 240), (40, 44, 84), (250, 240, 214))
    for k in range(6):
        if q * 6 <= k: break
        x0 = x + (-174 + 180 * (k % 2)) * s; y0 = y + (-244 + 168 * (k // 2)) * s; x1, y1 = x0 + 168 * s, y0 + 154 * s; rrect(im, x0, y0, x1, y1, 2, C_[k]); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        (lambda: casat(im, cx, y1 - 10 * s, .56 * s), lambda: boom(im, cx, cy, 62 * s, 'BUM', RED if 0 else (255, 240, 170), .1), lambda: [cara(im, cx + a * s, y1 - 62 * s, .3 * s, c, SKINS[i], h_, 'fala', 0) for a, c, i, h_ in ((-40, (236, 110, 90), 1, 'coque'), (40, (90, 160, 90), 0, 'curto'))], lambda: T(im, '?', cx, cy, int(130 * s), (120, 60, 170), 'anton'), lambda: (circ(im, (cx, cy), 58 * s, (60, 140, 190)), poly(im, [(cx, cy)] + [(cx + 58 * s * math.cos(a), cy + 58 * s * math.sin(a)) for a in np.linspace(-1, 1, 14)], (206, 84, 44)), circ(im, (cx, cy), 18 * s, YELLOW)), lambda: (line(im, (x0 + 24 * s, y1 - 24 * s), (x1 - 20 * s, y1 - 24 * s), INK, 5 * s), pline(im, [(x0 + 24 * s + 110 * s * j / 12, y1 - 28 * s - 4 * s * 1.36 ** j * .82) for j in range(11)], RED, 7 * s)))[k](); rrect(im, x0, y0, x1, y1, 2, INK, max(2, 5 * s))
@lru_cache(2)
def _estratos(k=0):
    im = np.zeros((H, W, 3), np.uint8); im[:] = (46, 34, 44); r = np.random.RandomState(8)
    for j, c in enumerate(((112, 160, 88), (156, 112, 74), (132, 88, 62), (172, 84, 52), (206, 92, 44), (240, 150, 50))):
        y0 = 440 + 74 * j; poly(im, [(0, y0)] + [(x, y0 + 7 * math.sin(x * .007 + j * 1.7)) for x in range(0, W + 60, 60)] + [(W, H), (0, H)], c); [ell(im, (r.randint(0, W), y0 + r.randint(24, 66)), r.randint(9, 24), r.randint(6, 12), mix(c, INK if r.rand() < .5 else WHITE, .16)) for _ in range(34)]
    return im
def estratos(im): im[:] = _estratos()
def capsula(im, x, y, s=1.0, t=0.0): rrect(im, x - 60 * s, y - 40 * s, x + 60 * s, y + 34 * s, 16 * s, YELLOW); rrect(im, x - 44 * s, y - 28 * s, x + 44 * s, y + 10 * s, 10 * s, (120, 200, 230)); circ(im, (x - 16 * s, y - 6 * s), 13 * s, SKINS[1]); circ(im, (x + 18 * s, y - 6 * s), 13 * s, SKINS[1]); poly(im, [(x - 40 * s, y + 34 * s), (x + 40 * s, y + 34 * s), (x + 4 * s, y + (70 + 4 * math.sin(t * 20)) * s), (x - 4 * s, y + (70 + 4 * math.sin(t * 20)) * s)], SILVER); [line(im, (x + (-28 + 14 * k + 6 * math.sin(t * 20)) * s, y + 40 * s), (x + (-20 + 10 * k) * s, y + 54 * s), GREY, 4 * s) for k in range(4)]
# ===== redes sociais, mundo líquido (Bauman) =====
def coracao(im, x, y, s=1.0, c=RED): [circ(im, (x + e * 26 * s, y - 14 * s), 30 * s, c) for e in (-1, 1)]; poly(im, [(x - 53 * s, y - 2 * s), (x + 53 * s, y - 2 * s), (x, y + 58 * s)], c)
def pfz(im, x, y, r, c=CYAN, m=0, apaga=0.0):
    """ícone de perfil: círculo com pessoa; m: 0 neutro, 1 riso, 2 bravo"""
    c = mix(c, GREY, apaga); circ(im, (x, y), r, WHITE); circ(im, (x, y), r * .92, mix(c, INK, .15)); f = (250, 226, 204) if m != 2 else (246, 196, 180); f = mix(f, GREY, apaga); ell(im, (x, y + r * .66), r * .52, r * .3, mix(c, WHITE, .55)); circ(im, (x, y - r * .14), r * .42, f); [circ(im, (x + e * r * .15, y - r * .18), max(2, r * .06), INK) for e in (-1, 1)]
    if m == 1: arc(im, (x, y - r * .06), r * .18, r * .13, 10, 170, INK, max(2, r * .05))
    elif m == 2: arc(im, (x, y + r * .12), r * .16, r * .1, 200, 340, INK, max(2, r * .05)); [line(im, (x + e * r * .26, y - r * .36), (x + e * r * .06, y - r * .28), INK, max(2, r * .06)) for e in (-1, 1)]
    else: line(im, (x - r * .13, y + r * .04), (x + r * .13, y + r * .04), INK, max(2, r * .05))
def fone(im, x, y, s=1.0, fn=None, a=0):
    """celular grande; fn(im, x0, y0, x1, y1) desenha a tela"""
    rrect(im, x - 190 * s, y - 370 * s, x + 190 * s, y + 370 * s, 46 * s, (20, 22, 34)); rrect(im, x - 172 * s, y - 346 * s, x + 172 * s, y + 346 * s, 30 * s, (238, 242, 250)); rrect(im, x - 50 * s, y - 340 * s, x + 50 * s, y - 318 * s, 11 * s, (20, 22, 34)); fn(im, x - 172 * s, y - 300 * s, x + 172 * s, y + 330 * s) if fn else None
def feed(im, x0, y0, x1, y1, t=0.0, m=1, cs=None):
    """linha do tempo rolando"""
    w = x1 - x0; h = w * .82; o = (t * 60) % h; r = [CYAN, ORANGE, GREEN, LILAC, YELLOW, RED]; dst = im; im = im.copy(); Y0, Y1, X0, X1 = max(0, int(y0)), min(H, int(y1)), max(0, int(x0)), min(W, int(x1))
    for k in range(-1, int((y1 - y0) / h) + 2):
        y = y0 + k * h - o + h; i = int((k + (t * 60) // h)) % 6
        rrect(im, x0 + w * .05, y, x1 - w * .05, y + h * .92, 14, WHITE); pfz(im, x0 + w * .16, y + h * .14, w * .07, (cs or r)[i % len(cs or r)], m); line(im, (x0 + w * .28, y + h * .14), (x0 + w * .66, y + h * .14), (170, 176, 196), max(3, w * .02)); rrect(im, x0 + w * .09, y + h * .28, x1 - w * .09, y + h * .74, 8, mix((cs or r)[(i + 1) % len(cs or r)], WHITE, .35)); coracao(im, x0 + w * .16, y + h * .83, w * .0011)
    dst[Y0:Y1, X0:X1] = im[Y0:Y1, X0:X1]
def notif(im, x, y, w, h, c, n, s, on=True, q=1.0):
    """cartão de notificação"""
    rrect(im, x - w / 2 + 5, y - h / 2 + 7, x + w / 2 + 5, y + h / 2 + 7, 20, (14, 14, 30)); rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 20, WHITE if on else (84, 84, 120)); circ(im, (x - w / 2 + h * .5, y), h * .34, c if on else (110, 110, 146)); T(im, n, x - w / 2 + h * .5, y, int(h * .42), INK, 'anton'); T(im, s, x - w / 2 + h * 1.02, y, int(h * .32), INK if on else (150, 150, 180), 'bold', 1, 'l', maxw=int(w - h * 1.2))
def solliq(im, x, y, s=1.0, q=0.0, t=0.0):
    """bloco sólido (q=0) que derrete até virar poça (q=1)"""
    c = (120, 200, 236); w = lerp(150, 330, q) * s; h = lerp(260, 34, q) * s; ell(im, (x, y), lerp(150, 400, q) * s, lerp(16, 46, q) * s, mix(c, INK, .2)); P_ = [(x - w, y)] + [(x + w * u, y - h * (1 + .10 * q * math.sin(u * 7 + t * 3)) * (1 - q * .55 * abs(u) ** 2)) for u in np.linspace(-1, 1, 24)] + [(x + w, y)]; poly(im, P_, c); poly(im, [(x - w * .7, y - h * .25), (x - w * .7, y - h * .82), (x - w * .45, y - h * .82), (x - w * .45, y - h * .25)], mix(c, WHITE, .5)) if q < .8 else None; [gota(im, x + a * s, y - h * .2 + ((t * 90 + 60 * k) % 120) * s, .16 * s, c) for k, a in enumerate((-170, 170, -120, 140))] if .05 < q < .95 else None
def pendz(im, x, y, L, a, s=1.0): px, py = x + L * math.sin(math.radians(a)), y + L * math.cos(math.radians(a)); line(im, (x, y), (px, py), SILVER, 12 * s); circ(im, (x, y), 22 * s, GREY); circ(im, (px, py), 74 * s, mix(GOLD, INK, .3)); circ(im, (px, py), 66 * s, GOLD); circ(im, (px - 20 * s, py - 22 * s), 18 * s, mix(GOLD, WHITE, .5)); return px, py
def volante(im, x, y, s=1.0, a=0.0): arc(im, (x, y), 150 * s, 150 * s, 0, 360, (40, 42, 60), 34 * s); circ(im, (x, y), 46 * s, (60, 64, 90)); [line(im, (x, y), (x + 140 * s * math.cos(math.radians(a + k)), y + 140 * s * math.sin(math.radians(a + k))), (60, 64, 90), 30 * s) for k in (0, 180, 90)]; circ(im, (x, y), 22 * s, YELLOW)
def rodaz(im, x, y, s=1.0, a=0.0): circ(im, (x, y), 120 * s, (30, 30, 40)); circ(im, (x, y), 74 * s, SILVER); [line(im, (x, y), (x + 70 * s * math.cos(a + k * 1.2566), y + 70 * s * math.sin(a + k * 1.2566)), GREY, 14 * s) for k in range(5)]; circ(im, (x, y), 20 * s, (30, 30, 40))
def pracaz(im, t=0.0, n=1.0, pl=True):
    """praça cheia de gente com cartazes"""
    im[:] = _pracaz(); r = np.random.RandomState(6)
    for k in range(int(66 * n)):
        row = k // 17 if k < 51 else 3; x = 60 + (k % 17) * 112 + r.randint(-24, 24) + 40 * (row % 2); y = 560 + 100 * row + r.randint(-10, 10); j = 8 * abs(math.sin(t * 5 + k * 1.7)); c = PCOLZ[(k * 5) % 6]; rrect(im, x - 34, y - j, x + 34, y + 120 - j, 18, c); circ(im, (x, y - 30 - j), 30, SKINS[(k * 3) % 5]); arc(im, (x, y - 38 - j), 28, 24, 180, 360, (34, 24, 26), 14)
        if pl and k % 7 == 3: line(im, (x + 30, y + 10 - j), (x + 44, y - 130 - j), (140, 100, 66), 8); rrect(im, x - 20, y - 210 - j, x + 108, y - 120 - j, 6, WHITE); (coracao(im, x + 44, y - 170 - j, .5) if k % 2 else T(im, 'JÁ!', x + 44, y - 166 - j, 54, RED, 'anton'))
        elif k % 5 == 2: line(im, (x + 26, y + 10 - j), (x + 40, y - 66 - j), SKINS[(k * 3) % 5], 14)
PCOLZ = [YELLOW, CYAN, GREEN, RED, ORANGE, LILAC]
@lru_cache(2)
def _pracaz(k=0):
    im = np.zeros((H, W, 3), np.uint8); g = np.linspace(0, 1, H)[:, None, None]; im[:] = (np.array((116, 176, 226)) * (1 - g) + np.array((250, 222, 180)) * g).astype(np.uint8)
    for j, (x, w, h, c) in enumerate(((0, 300, 420, (206, 150, 120)), (290, 260, 340, (224, 180, 136)), (540, 340, 460, (196, 136, 112)), (870, 240, 360, (226, 190, 150)), (1100, 330, 440, (204, 150, 124)), (1420, 250, 350, (222, 176, 136)), (1660, 270, 430, (198, 140, 116)))):
        rrect(im, x, 640 - h, x + w, 660, 0, c); [rrect(im, x + 30 + 62 * a, 660 - h + 30 + 84 * b, x + 62 + 62 * a, 660 - h + 84 + 84 * b, 3, mix(c, INK, .45)) for a in range(int((w - 40) // 62)) for b in range(int((h - 60) // 84))]
    poly(im, [(0, 640), (W, 640), (W, H), (0, H)], (190, 170, 160)); return im
def ratoz(im, x, y, s=1.0, q=0.0, isca='cor'):
    """ratoeira com coração (curtida) de isca; q = 1 fechada"""
    poly(im, [(x - 260 * s, y - 20 * s), (x + 260 * s, y - 20 * s), (x + 300 * s, y + 46 * s), (x - 300 * s, y + 46 * s)], (196, 146, 92)); poly(im, [(x - 300 * s, y + 46 * s), (x + 300 * s, y + 46 * s), (x + 300 * s, y + 74 * s), (x - 300 * s, y + 74 * s)], (150, 106, 64)); a = lerp(-165, -8, q); px = x + 0 * s; f = lambda r_, h_: (px + r_ * s * math.cos(math.radians(a)), y + h_ * s + r_ * s * math.sin(math.radians(a))); [circ(im, (px, y + b * s), 20 * s, GREY) for b in (0, 16)]; pline(im, [(px, y - 4 * s), f(230, -4), f(230, 22), (px, y + 22 * s)], SILVER, 13 * s); ell(im, (x + 150 * s, y + 14 * s), 52 * s, 14 * s, (120, 84, 50)); coracao(im, x + 150 * s, y - 36 * s, .74 * s) if isca == 'cor' else None
def bolhaz(im, x, y, r, c=CYAN, t=0.0): layer(im, .22, lambda v: circ(v, (x, y), r, c)); arc(im, (x, y), r + 5 * math.sin(t * 2), r - 5 * math.sin(t * 2), 0, 360, mix(c, WHITE, .5), 10); arc(im, (x, y), r * .84, r * .84, 200, 250, WHITE, 12)
def redez(im, x, y, R, t=0.0, n=9, cs=None, m=1, sai=(), q=0.0, r=52):
    """rede: você no centro e contatos em volta; sai = índices que são apagados (q)"""
    P_ = [(x + R * 1.25 * math.cos(6.283 * k / n + .1 * math.sin(t + k)), y + R * math.sin(6.283 * k / n + .1 * math.sin(t + k))) for k in range(n)]
    for k, p in enumerate(P_):
        a = 1 - q if k in sai else 1
        if a > .02: layer(im, a, lambda v, k=k, p=p: (line(v, (x, y), p, mix(WHITE, BG, .45), 6), pfz(v, *p, r, (cs or PCOLZ)[k % len(cs or PCOLZ)], (2 if k in sai else m))))
        if k in sai and .05 < q < 1: line(im, (p[0] - 44, p[1] - 44), (p[0] + 44, p[1] + 44), RED, 14); line(im, (p[0] + 44, p[1] - 44), (p[0] - 44, p[1] + 44), RED, 14)
    pfz(im, x, y, r * 1.4, YELLOW, 1)
def ecoz(im, x, y, t, c=CYAN, n=5, R=420): [layer(im, max(0, 1 - q) * .8, lambda v, q=q: arc(v, (x, y), R * q, R * q, 0, 360, c, 9)) for q in (((t * .35 + k / n) % 1) for k in range(n))]
# ===== Concílio de Clermont, 1095 (Urbano II) =====
MEDC = [(150, 60, 60), (70, 100, 150), (110, 130, 70), (190, 150, 80), (120, 90, 130), (170, 110, 70)]
@lru_cache(3)
def _clerm(k):
    """campo de Clermont: k 0 dia, 1 entardecer, 2 noite"""
    a, b = (((130, 184, 224), (240, 234, 206)), ((92, 70, 116), (246, 170, 110)), ((20, 24, 56), (70, 60, 100)))[k]; g = np.linspace(0, 1, H)[:, None, None]; im = np.zeros((H, W, 3), np.uint8); im[:] = (np.array(a) * (1 - g) + np.array(b) * g).astype(np.uint8); f = (0, .25, .6)[k]; M = lambda c: mix(c, (24, 20, 50), f)
    [poly(im, [(x, 620), (x + w * .5, 620 - h), (x + w, 620)], M((130, 150, 130))) for x, w, h in ((-100, 700, 210), (420, 620, 150), (1200, 860, 240))]; poly(im, [(0, 600), (W, 580), (W, H), (0, H)], M((128, 158, 84)))
    x = 1560; w_ = M((206, 190, 164)); rrect(im, x - 170, 380, x + 170, 640, 0, w_); [rrect(im, x + e * 150 - 46, 250, x + e * 150 + 46, 640, 0, mix(w_, INK, .06)) for e in (-1, 1)]; [poly(im, [(x + e * 150 - 56, 252), (x + e * 150, 150), (x + e * 150 + 56, 252)], M((120, 80, 70))) for e in (-1, 1)]; poly(im, [(x - 180, 384), (x, 290), (x + 180, 384)], M((120, 80, 70))); [poly(im, [(x + c - 15, 560), (x + c - 15, 470), (x + c, 444), (x + c + 15, 470), (x + c + 15, 560)], M((70, 60, 90))) for c in (-150, -64, 64, 150)]; poly(im, [(x - 30, 640), (x - 30, 550), (x, 510), (x + 30, 550), (x + 30, 640)], M((90, 60, 44))); line(im, (x, 290), (x, 230), M((90, 60, 44)), 7); line(im, (x - 18, 250), (x + 18, 250), M((90, 60, 44)), 7)
    return im
def clerm(im, k=0): im[:] = _clerm(k)
def povom(im, y0, n, t, linhas=3, bracos=0.0, cruz_=0.0, s=1.0, seed=3):
    """multidão medieval de costas/frente, com capuzes e elmos"""
    r = np.random.RandomState(seed)
    for l in range(linhas):
        for k in range(n):
            x = (k + .5 * (l % 2)) * (W + 100) / n - 20 + r.randint(-16, 16); y = y0 + 86 * l * s; c = MEDC[(k * 3 + l) % 6]; sk = SKINS[(k * 7 + l) % 5 if (k + l) % 3 else 3]; j = 6 * abs(math.sin(t * 5 + k * 1.3 + l)) * bracos; z = s * (.9 + .12 * l); tp = (k + l * 2) % 4
            poly(im, [(x - 40 * z, y + 130 * z), (x - 30 * z, y - j), (x + 30 * z, y - j), (x + 40 * z, y + 130 * z)], c); circ(im, (x, y - 26 * z - j), 25 * z, sk)
            if tp == 0: poly(im, [(x - 30 * z, y - 2 * z - j), (x - 28 * z, y - 40 * z - j), (x, y - 62 * z - j), (x + 28 * z, y - 40 * z - j), (x + 30 * z, y - 2 * z - j), (x + 18 * z, y - 30 * z - j), (x - 18 * z, y - 30 * z - j)], mix(c, INK, .3))
            elif tp == 1: poly(im, [(x - 27 * z, y - 30 * z - j), (x, y - 66 * z - j), (x + 27 * z, y - 30 * z - j)], (160, 168, 180)); line(im, (x, y - 34 * z - j), (x, y - 16 * z - j), (160, 168, 180), 6 * z)
            elif tp == 2: poly(im, [(x - 30 * z, y + 4 * z - j), (x - 26 * z, y - 50 * z - j), (x + 26 * z, y - 50 * z - j), (x + 30 * z, y + 4 * z - j), (x + 17 * z, y - 34 * z - j), (x - 17 * z, y - 34 * z - j)], (230, 226, 214))
            else: arc(im, (x, y - 32 * z - j), 22 * z, 19 * z, 180, 360, (90, 60, 40), 11 * z)
            if bracos > .1 and (k * 5 + l) % 3 == 0: line(im, (x + 24 * z, y + 14 * z - j), (x + 38 * z, y - 70 * z - j), c, 15 * z); circ(im, (x + 38 * z, y - 74 * z - j), 10 * z, sk)
            if cruz_ > (k * 7 % n) / n: line(im, (x, y + 18 * z - j), (x, y + 62 * z - j), RED, 9 * z); line(im, (x - 15 * z, y + 34 * z - j), (x + 15 * z, y + 34 * z - j), RED, 9 * z)
def urb(im, x, y, s=1.0, t=0.0, act='fala', d=1, mood='neutro'):
    """papa Urbano II de corpo inteiro: manto branco e vermelho, mitra (pés em y)"""
    f = lambda a, b: (x + d * a * s, y + b * s); z = math.sin(t * 2.6); sk = (224, 184, 150); poly(im, [f(-60, 0), f(-36, -210), f(36, -210), f(60, 0)], (240, 236, 224)); poly(im, [f(-74, 0), f(-46, -214), f(-10, -214), f(-34, 0)], (180, 44, 54)); poly(im, [f(74, 0), f(46, -214), f(10, -214), f(34, 0)], (180, 44, 54)); rrect(im, min(f(-11, 0)[0], f(11, 0)[0]), y - 200 * s, max(f(-11, 0)[0], f(11, 0)[0]), y - 40 * s, 3, GOLD); [line(im, f(-8, b), f(8, b), (180, 44, 54), 5 * s) for b in (-150, -100)]
    A = {'fala': [f(38, -196), f(84, -220), f(128, -262 + 8 * z)], 'pe': [f(38, -196), f(56, -150), f(44, -106)], 'aponta': [f(38, -196), f(96, -206), f(156, -214 + 4 * z)]}.get(act, [f(38, -196), f(84, -220), f(128, -262 + 8 * z)]); B = [f(-38, -196), f(-84, -224), f(-122, -270 - 8 * z)] if act == 'fala' else [f(-38, -196), f(-66, -150), f(-70, -110)]
    if act != 'fala': line(im, f(-74, 0), f(-74, -330), GOLD, 9 * s); arc(im, f(-60, -330), 16 * s, 22 * s, 0, 360, GOLD, 8 * s)
    for P_ in (B, A): pline(im, P_, (180, 44, 54), 30 * s); circ(im, P_[-1], 13 * s, sk)
    circ(im, f(0, -248), 36 * s, sk); poly(im, [f(-30, -240), f(30, -240), f(20, -196), f(0, -182), f(-20, -196)], (226, 222, 214)); ell(im, f(4, -232), 8 * s, (4 + 5 * abs(math.sin(t * 9))) * s if act != 'pe' else 3 * s, (120, 50, 50)); [circ(im, f(a, -254), 4.4 * s, INK) for a in (-8, 16)]; poly(im, [f(-36, -270), f(-32, -330), f(0, -372), f(32, -330), f(36, -270)], (246, 242, 230)); poly(im, [f(-36, -270), f(-36, -284), f(36, -284), f(36, -270)], GOLD); line(im, f(0, -286), f(0, -352), GOLD, 7 * s); line(im, f(-14, -322), f(14, -322), GOLD, 7 * s)
def cavm(im, x, y, s=1.0, t=0.0, d=1, c=(176, 52, 52), act='pe', cz=False):
    """cavaleiro a pé: cota de malha, elmo com nasal, escudo e espada"""
    f = lambda a, b: (x + d * a * s, y + b * s); z = math.sin(t * 5); m = (150, 158, 172); [pline(im, [f(a, -80), f(a + 3, 0)], (92, 98, 112), 24 * s) for a in (-17, 17)]; poly(im, [f(-42, -60), f(-36, -200), f(36, -200), f(42, -60)], m); poly(im, [f(-32, -50), f(-28, -190), f(28, -190), f(32, -50)], c); (line(im, f(0, -176), f(0, -110), WHITE, 11 * s), line(im, f(-20, -152), f(20, -152), WHITE, 11 * s)) if cz else None; line(im, f(-34, -108), f(34, -108), (90, 60, 40), 9 * s)
    a_ = {'pe': 14, 'luta': 40 + 34 * z, 'baixa': 160}[act]; h = {'pe': f(58, -130), 'luta': f(74, -200 + 18 * z), 'baixa': f(54, -112)}[act]; line(im, f(34, -186), h, m, 24 * s); espada(im, h[0], h[1], .62 * s, a_ * d); circ(im, h, 12 * s, (224, 184, 150))
    circ(im, f(0, -232), 32 * s, m); circ(im, f(4, -230), 23 * s, (224, 184, 150)); [circ(im, f(a, -234), 3.6 * s, INK) for a in (-4, 14)]; poly(im, [f(-32, -238), f(0, -286), f(34, -238)], (182, 190, 204)); line(im, f(5, -242), f(5, -220), (182, 190, 204), 7 * s); poly(im, [f(-78, -196), f(-18, -196), f(-22, -110), f(-48, -56), f(-74, -110)], mix(c, INK, .2)); poly(im, [f(-70, -188), f(-26, -188), f(-30, -114), f(-48, -74), f(-66, -114)], mix(c, WHITE, .25)); (line(im, f(-48, -180), f(-48, -96), WHITE, 9 * s), line(im, f(-66, -152), f(-30, -152), WHITE, 9 * s)) if cz else None
def alex(im, x, y, s=1.0, t=0.0): bizf(im, x, y, s, (110, 50, 120), GOLD, 'dama', 0, t) if 0 else (poly(im, [(x - 60 * s, y), (x - 40 * s, y - 214 * s), (x + 40 * s, y - 214 * s), (x + 60 * s, y)], (104, 44, 116)), rrect(im, x - 14 * s, y - 210 * s, x + 14 * s, y, 2, GOLD), [circ(im, (x, y - (30 + 40 * k) * s), 8 * s, (RED, (70, 160, 110))[k % 2]) for k in range(5)], circ(im, (x, y - 246 * s), 36 * s, (206, 160, 122)), poly(im, [(x - 30 * s, y - 240 * s), (x + 30 * s, y - 240 * s), (x + 18 * s, y - 196 * s), (x - 18 * s, y - 196 * s)], (60, 42, 36)), [circ(im, (x + e * 12 * s, y - 252 * s), 4.4 * s, INK) for e in (-1, 1)], rrect(im, x - 40 * s, y - 296 * s, x + 40 * s, y - 266 * s, 5, GOLD), [circ(im, (x + a * s, y - 281 * s), 6 * s, c) for a, c in ((-24, RED), (0, (70, 160, 110)), (24, RED))], [line(im, (x + e * 40 * s, y - 268 * s), (x + e * 44 * s, y - 224 * s), WHITE, 5 * s) for e in (-1, 1)], line(im, (x + 40 * s, y - 196 * s), (x + 84 * s, y - 150 * s), (104, 44, 116), 26 * s), circ(im, (x + 84 * s, y - 148 * s), 12 * s, (206, 160, 122)))
def pergm(im, x, y, w, h, q=1.0, selo=True, c=(240, 222, 178), fn=None):
    """pergaminho que se desenrola (q) com lacre de cera"""
    hh = h * max(.06, q); rrect(im, x - w / 2, y - hh / 2, x + w / 2, y + hh / 2, 4, c); rrect(im, x - w / 2 + 12, y - hh / 2, x - w / 2 + 20, y + hh / 2, 0, mix(c, BROWN, .3)); rrect(im, x + w / 2 - 20, y - hh / 2, x + w / 2 - 12, y + hh / 2, 0, mix(c, BROWN, .3)); fn(im) if fn and q > .95 else None; [(rrect(im, x - w / 2 - 22, y + e * hh / 2 - 17, x + w / 2 + 22, y + e * hh / 2 + 17, 16, mix(c, BROWN, .35)), rrect(im, x - w / 2 - 22, y + e * hh / 2 - 10, x + w / 2 + 22, y + e * hh / 2 - 3, 5, mix(c, WHITE, .3))) for e in (-1, 1)]; (circ(im, (x, y + hh / 2 + 16), 36, (150, 30, 40)), circ(im, (x, y + hh / 2 + 16), 25, (186, 50, 56)), cruzz(im, x, y + hh / 2 + 16, 15, (150, 30, 40), 6)) if selo else None
def cruzz(im, x, y, r, c=RED, w=14): line(im, (x, y - r), (x, y + r), c, w); line(im, (x - r * .7, y - r * .25), (x + r * .7, y - r * .25), c, w)
def jerus(im, x, y, s=1.0, c=(226, 196, 146)):
    """cidade murada com cúpula (Jerusalém)"""
    rrect(im, x - 260 * s, y - 110 * s, x + 260 * s, y, 0, c); [rrect(im, x + (-260 + 52 * k) * s, y - 134 * s, x + (-232 + 52 * k) * s, y - 104 * s, 0, c) for k in range(11)]; [(rrect(im, x + a * s - 34 * s, y - 190 * s, x + a * s + 34 * s, y, 0, mix(c, INK, .1)), [rrect(im, x + a * s + (-34 + 26 * j) * s, y - 208 * s, x + a * s + (-18 + 26 * j) * s, y - 186 * s, 0, mix(c, INK, .1)) for j in range(3)]) for a in (-240, 240)]; rrect(im, x - 74 * s, y - 210 * s, x + 74 * s, y - 100 * s, 0, (120, 170, 190)); poly(im, [(x + 80 * s * math.cos(a), y - 206 * s - 88 * s * math.sin(a)) for a in np.linspace(0, math.pi, 24)], GOLD); line(im, (x, y - 294 * s), (x, y - 320 * s), GOLD, 6 * s); [rrect(im, x + a * s, y - h * s, x + (a + 52) * s, y - 100 * s, 0, mix(c, WHITE, .2)) for a, h in ((-190, 170), (-130, 150), (92, 160), (150, 180))]; poly(im, [(x - 28 * s, y), (x - 28 * s, y - 50 * s), (x, y - 78 * s), (x + 28 * s, y - 50 * s), (x + 28 * s, y)], (90, 64, 50))
# ===== Krenak: paraquedas coloridos, mãe Terra, molde, fábrica (A humanidade que pensamos ser) =====
PQC = [((236, 84, 70), (255, 206, 64)), ((52, 160, 200), (250, 240, 214)), ((72, 176, 110), (255, 206, 64)), ((226, 110, 160), (250, 240, 214)), ((255, 140, 50), (90, 70, 170)), ((150, 110, 210), (120, 220, 220))]
def quedad(im, x, y, s=1.0, t=0.0, i=0, calma=False):
    """pessoa no ar, de braços abertos (x, y = peito)"""
    k = SKINS[(3, 1, 4, 2, 0, 3)[i % 6]]; c = PCOL_[(i + 1) % 6]; z = math.sin(t * (2 if calma else 9) + i); b = (60, 66, 96)
    if calma: [pline(im, [(x + e * 12 * s, y + 44 * s), (x + e * 15 * s, y + 86 * s), (x + e * (13 + 4 * z) * s, y + 126 * s)], b, 19 * s) for e in (-1, 1)]; [pline(im, [(x + e * 24 * s, y - 34 * s), (x + e * 46 * s, y - 66 * s), (x + e * 36 * s, y - 104 * s)], k, 14 * s) for e in (-1, 1)]
    else: [pline(im, [(x + e * 14 * s, y + 40 * s), (x + e * 40 * s, y + (78 + 6 * z) * s), (x + e * (52 + 8 * z) * s, y + 118 * s)], b, 19 * s) for e in (-1, 1)]; [pline(im, [(x + e * 24 * s, y - 30 * s), (x + e * 66 * s, y - (44 + 10 * z * e) * s), (x + e * 96 * s, y - (82 + 14 * z * e) * s)], k, 14 * s) for e in (-1, 1)]
    rrect(im, x - 29 * s, y - 46 * s, x + 29 * s, y + 52 * s, 16 * s, c); ell(im, (x, y - 80 * s), 31 * s, 33 * s, (30, 22, 26)); circ(im, (x, y - 75 * s), 26 * s, k); poly(im, [(x + 28 * s * math.cos(a), y - 80 * s + 28 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 12)], (30, 22, 26)); [circ(im, (x + e * 10 * s, y - 72 * s), 3.6 * s, INK) for e in (-1, 1)]
    arc(im, (x, y - 62 * s), 9 * s, 6 * s, 15, 165, INK, 4 * s) if calma else ell(im, (x, y - 58 * s), 6 * s, 8 * s, (110, 40, 44))
PCOL_ = [YELLOW, CYAN, GREEN, RED, ORANGE, (190, 170, 240)]
def paraq(im, x, y, s=1.0, i=0, t=0.0, q=1.0, gente_=True):
    """paraquedas colorido (x, y = topo do velame); q abre"""
    x += 10 * s * math.sin(t * 1.3 + i); R = 190 * s * (.18 + .82 * q); h = 150 * s * (.55 + .45 * q); a_, b_ = PQC[i % 6]; n = 7; yb = y + h; px, py = x, y + 400 * s
    for k in range(n + 1): line(im, (x - R + 2 * R * k / n, yb), (px + (-16 if k < n / 2 else 16) * s, py - 100 * s), (236, 232, 224), 3 * s)
    top = [(x + R * math.cos(a), yb - h * math.sin(a)) for a in np.linspace(math.pi, 0, 43)]
    for k in range(n):
        u0, u1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n; P0 = [(x + R * u0 * math.sin(v), yb - h * math.cos(v)) for v in np.linspace(math.pi / 2, 0, 12)]; P1 = [(x + R * u1 * math.sin(v), yb - h * math.cos(v)) for v in np.linspace(0, math.pi / 2, 12)]; m = (u0 + u1) / 2; w_ = R / n; poly(im, P0 + P1 + [(x + R * m + w_ * .5, yb + 12 * s), (x + R * m, yb + 20 * s), (x + R * m - w_ * .5, yb + 12 * s)], a_ if k % 2 == 0 else b_)
    if gente_: quedad(im, px, py, s * .95, t, i, True)
@lru_cache(4)
def _ceuq(k):
    a, b = (((40, 44, 104), (250, 150, 96)), ((84, 164, 220), (252, 232, 190)), ((14, 16, 46), (70, 50, 110)))[k]; g = np.linspace(0, 1, H)[:, None, None]; im = np.zeros((H, W, 3), np.uint8); im[:] = (np.array(a) * (1 - g) + np.array(b) * g).astype(np.uint8); return im
def fundoq(im, k): im[:] = _ceuq(k)
def ceuq(im, t, k=0, v=1.0):
    """céu do salto: as nuvens sobem (v = velocidade da queda)"""
    im[:] = _ceuq(k); c = ((236, 176, 160), (246, 248, 250), (70, 66, 120))[k]; [cloud(im, (160 + 397 * j) % W, (H + 160 - (t * 150 * v + 211 * j) % (H + 320)), .7 + .25 * (j % 3), mix(c, _ceuq(k)[H // 2, 0].tolist(), .25 * (j % 3))) for j in range(7)]
def molde(im, x, y, s=1.0, c=(196, 202, 214), th=-1, fundo=(70, 80, 116)):
    """molde de metal com um recorte em forma de gente (pés em y)"""
    rrect(im, x - 130 * s, y - 330 * s, x + 130 * s, y + 16 * s, 16 * s, c); rrect(im, x - 130 * s, y - 330 * s, x + 130 * s, y + 16 * s, 16 * s, mix(c, INK, .3), 6 * s); [circ(im, (x + e * 108 * s, y + b * s), 8 * s, mix(c, INK, .4)) for e in (-1, 1) for b in (-308, -6)]
    boneq(im, x, y, s, fundo)
def boneq(im, x, y, s=1.0, c=GREY):
    """silhueta simples de gente"""
    circ(im, (x, y - 262 * s), 38 * s, c); rrect(im, x - 46 * s, y - 214 * s, x + 46 * s, y - 100 * s, 22 * s, c); [rrect(im, x + (e * 26 - 17) * s, y - 130 * s, x + (e * 26 + 17) * s, y - 10 * s, 14 * s, c) for e in (-1, 1)]; [rrect(im, x + (e * 66 - 13) * s, y - 212 * s, x + (e * 66 + 13) * s, y - 112 * s, 12 * s, c) for e in (-1, 1)]
def maet(im, x, y, s=1.0, t=0.0, bebe=True, d=1, chora=False, vira=0.0):
    """Mãe Terra com um bebê no colo (busto; base em y)"""
    k = (150, 96, 62); v1, v2 = (44, 128, 84), (30, 98, 74); j = 5 * math.sin(t * 1.4) * s; dx = 34 * vira * s
    [circ(im, (x + dx * .6 + a * s, y - b * s + j * .4), r * s, v2) for a, b, r in ((-150, 330, 78), (150, 330, 78), (-176, 220, 74), (176, 220, 74), (-90, 440, 84), (90, 440, 84), (0, 480, 88), (-190, 110, 66), (190, 110, 66))]; [circ(im, (x + dx * .6 + a * s, y - b * s + j * .4), 9 * s, c) for a, b, c in ((-150, 390, YELLOW), (120, 480, RED), (-40, 520, (250, 160, 190)), (186, 260, YELLOW), (-196, 170, (250, 160, 190)), (60, 540, WHITE))]
    poly(im, [(x - 210 * s, y), (x - 196 * s, y - 110 * s), (x - 90 * s, y - 180 * s), (x + 90 * s, y - 180 * s), (x + 196 * s, y - 110 * s), (x + 210 * s, y)], (46, 118, 170)); [pline(im, [(x + (-190 + 16 * m) * s, y - (30 + 40 * q + 8 * math.sin(m * 1.1 + t * 2 + q)) * s) for m in range(24)], (120, 190, 220), 6 * s) for q in range(3)]
    line(im, (x + dx * .4, y - 170 * s), (x + dx * .7, y - 230 * s), mix(k, INK, .16), 56 * s); ell(im, (x + dx, y - 320 * s + j * .4), 92 * s, 108 * s, k); poly(im, [(x + dx - 94 * s, y - 330 * s), (x + dx - 70 * s, y - 420 * s), (x + dx, y - 446 * s), (x + dx + 70 * s, y - 420 * s), (x + dx + 94 * s, y - 330 * s), (x + dx + 50 * s, y - 388 * s), (x + dx - 50 * s, y - 388 * s)], v1)
    [arc(im, (x + dx * 1.3 + e * 36 * s, y - 322 * s + j * .4), 17 * s, 11 * s, 10, 170, INK, 6 * s) for e in (-1, 1)]; arc(im, (x + dx * 1.3, y - 276 * s + j * .4), 26 * s, 15 * s, 15, 165, (90, 40, 40), 6 * s); [circ(im, (x + dx * 1.3 + e * 58 * s, y - 290 * s + j * .4), 13 * s, mix(k, RED, .3)) for e in (-1, 1)]
    if bebe: bebez(im, x - 10 * s, y - 96 * s, .95 * s, t, chora); pline(im, [(x + 176 * s, y - 100 * s), (x + 120 * s, y - 34 * s), (x - 60 * s, y - 28 * s)], k, 46 * s); circ(im, (x - 70 * s, y - 32 * s), 26 * s, k)
def bebez(im, x, y, s=1.0, t=0.0, chora=False):
    """bebê enrolado na manta"""
    b = 3 * s * math.sin(t * (18 if chora else 2)); ell(im, (x + 50 * s, y + 16 * s), 124 * s, 54 * s, (250, 226, 150), 6); [arc(im, (x + 50 * s, y + 10 * s), (40 + 34 * q) * s, 40 * s, -60, 60, (226, 190, 110), 5 * s) for q in range(2)]; circ(im, (x - 58 * s, y + b), 54 * s, (200, 142, 100)); arc(im, (x - 58 * s, y - 44 * s + b), 16 * s, 14 * s, 180, 420, (50, 34, 30), 6 * s)
    if chora: [arc(im, (x - 58 * s + e * 20 * s, y - 4 * s + b), 10 * s, 7 * s, 190, 350, INK, 5 * s) for e in (-1, 1)]; ell(im, (x - 58 * s, y + 24 * s + b), 15 * s, 13 * s, (120, 40, 50)); [ell(im, (x - 58 * s + e * (40 + 40 * ((t * 1.6 + .5 * (e > 0)) % 1)) * s, y + (4 + 30 * ((t * 1.6 + .5 * (e > 0)) % 1)) * s), 6 * s, 9 * s, (120, 200, 240)) for e in (-1, 1)]
    else: [arc(im, (x - 58 * s + e * 20 * s, y - 2 * s + b), 10 * s, 6 * s, 10, 170, INK, 5 * s) for e in (-1, 1)]; arc(im, (x - 58 * s, y + 18 * s + b), 11 * s, 7 * s, 15, 165, INK, 4 * s)
def pangz(im, x, y, R, q=0.0):
    """planeta antigo: q 0 Pangeia, 1 continentes separados"""
    circ(im, (x, y), R, (46, 116, 176)); arc(im, (x, y), R, R, 0, 360, (150, 210, 240), 8); B = [((-.10, -.42, .34, .26), (-.42, -.42, .28, .24)), ((-.14, .04, .24, .34), (-.36, .24, .17, .34)), ((.12, .02, .27, .33), (.12, .06, .22, .34)), ((.22, -.40, .36, .26), (.38, -.42, .38, .24)), ((.30, .40, .20, .15), (.62, .36, .17, .13)), ((.02, .46, .26, .14), (.10, .80, .34, .09))]
    for k, (a, b) in enumerate(B): X, Y, rx, ry = (lerp(a[i], b[i], q) for i in range(4)); r = np.random.RandomState(k + 2); poly(im, [(x + R * (X + rx * (1 + .16 * r.rand()) * math.cos(v)), y + R * (Y + ry * (1 + .16 * r.rand()) * math.sin(v))) for v in np.linspace(0, 6.28, 26)[:-1]], (120, 160, 88))
def astroz(im, x, y, s=1.0, t=0.0):
    """astronauta genérico olhando a Terra"""
    y += 6 * s * math.sin(t * 1.2); rrect(im, x - 110 * s, y + 70 * s, x + 110 * s, y + 250 * s, 50 * s, (236, 110, 60)); rrect(im, x - 26 * s, y + 130 * s, x + 26 * s, y + 180 * s, 8 * s, (210, 214, 224)); circ(im, (x, y), 118 * s, (240, 242, 246)); circ(im, (x, y), 118 * s, (180, 186, 200), 8 * s); ell(im, (x, y + 4 * s), 88 * s, 78 * s, (40, 70, 110)); circ(im, (x, y + 14 * s), 54 * s, (232, 190, 158)); [circ(im, (x + e * 19 * s, y + 6 * s), 6 * s, INK) for e in (-1, 1)]; arc(im, (x, y + 24 * s), 17 * s, 11 * s, 15, 165, INK, 5 * s); arc(im, (x, y + 4 * s), 76 * s, 66 * s, 200, 250, WHITE, 9 * s)
def esteiraz(im, y, t, fn=None, x0=0, x1=W, n=5, on=1.0):
    """esteira de fábrica; fn(im, x, y, k) desenha cada produto"""
    rrect(im, x0, y, x1, y + 40, 18, (60, 66, 90)); [circ(im, (x, y + 20), 14, (130, 138, 166)) for x in range(int(x0) + 30, int(x1), 74)]; L_ = x1 - x0; [fn(im, x0 + (L_ * k / n + t * 110 * on) % L_, y, k) for k in range(n)] if fn else None
def produto(im, x, y, k):
    k %= 5; c = PCOL_[k]
    if k == 0: rrect(im, x - 46, y - 92, x + 46, y, 8, (196, 146, 92)); rrect(im, x - 10, y - 92, x + 10, y, 0, (230, 200, 150))
    elif k == 1: rrect(im, x - 32, y - 118, x + 32, y, 12, (24, 26, 40)); rrect(im, x - 26, y - 108, x + 26, y - 12, 6, c)
    elif k == 2: poly(im, [(x - 40, y), (x - 34, y - 90), (x + 34, y - 90), (x + 40, y)], c); arc(im, (x, y - 90), 18, 26, 180, 360, WHITE, 7)
    elif k == 3: rrect(im, x - 60, y - 48, x + 60, y - 14, 14, c); rrect(im, x - 34, y - 78, x + 34, y - 40, 12, c); [circ(im, (x + e * 34, y - 14), 15, INK) for e in (-1, 1)]
    else: rrect(im, x - 24, y - 76, x + 24, y, 10, c); rrect(im, x - 11, y - 102, x + 11, y - 74, 4, WHITE)
def etiqz(im, x, y, s, txt, c=YELLOW, a=0): P_ = xf([(-90, 0), (-56, -46), (96, -46), (96, 46), (-56, 46)], x, y, s, a); poly(im, P_, c); circ(im, xf([(-58, 0)], x, y, s, a)[0], 11 * s, INK); T(im, txt, x + 24 * s, y, int(54 * s), INK, 'anton', maxw=int(130 * s))
def encom(im, x, y, s=1.0, q=0.0, fn=None):
    """caixa de encomenda que abre (q); fn desenha o que sai"""
    if fn and q > .05: fn(im, x, y - (150 + 170 * q) * s, q)
    rrect(im, x - 170 * s, y - 210 * s, x + 170 * s, y, 8 * s, (202, 150, 96)); rrect(im, x - 22 * s, y - 210 * s, x + 22 * s, y, 0, (232, 200, 150)); [poly(im, [(x + e * 170 * s, y - 210 * s), (x, y - 210 * s), (x + e * (0 + 120 * q) * s, y - (210 + 70 * math.sin(q * math.pi / 2)) * s), (x + e * (170 + 90 * q) * s, y - (210 + 50 * q) * s)], (178, 126, 76)) for e in (-1, 1)]; rrect(im, x + 50 * s, y - 130 * s, x + 146 * s, y - 60 * s, 4 * s, WHITE); [line(im, (x + 60 * s, y - (112 - 20 * k) * s), (x + (134 - 24 * (k == 2)) * s, y - (112 - 20 * k) * s), GREY, 5 * s) for k in range(3)]
@lru_cache(3)
def _valez(k):
    im = np.zeros((H, W, 3), np.uint8); im[:] = _ceuq(1); m = mix; f = (0, .45)[k]; L_ = lambda c: m(c, (120, 84, 60), f); [poly(im, [(x, 640), (x + w * .5, 640 - h), (x + w, 640)], L_(c)) for x, w, h, c in ((-200, 900, 330, (86, 140, 120)), (420, 900, 260, (98, 154, 124)), (1050, 1100, 360, (80, 134, 112)))]; poly(im, [(0, 620), (W, 600), (W, H), (0, H)], L_((84, 150, 84))); return im
def valez(im, t, lama=0.0):
    """vale com rio (lama 0 a 1)"""
    im[:] = _valez(0); layer(im, lama, lambda v: v.__setitem__(slice(None), _valez(1))) if lama > .01 else None; c = mix((70, 160, 200), (150, 92, 52), lama); P_ = [(980 + 260 * math.sin(k * .42) * (.25 + k / 12), 604 + 42 * k) for k in range(13)]; Lf = [(p[0] - 24 - 24 * k, p[1]) for k, p in enumerate(P_)]; Rt = [(p[0] + 24 + 24 * k, p[1]) for k, p in enumerate(P_)]; poly(im, Lf + Rt[::-1], c); [arc(im, (P_[k][0] + 14 * math.sin(t * 2 + k), P_[k][1]), 14 + 9 * k, 5 + k, 200, 340, mix(c, WHITE, .45), 5) for k in range(2, 12, 2)]
def viruz(im, x, y, s=1.0, t=0.0, c=(150, 200, 90)): [line(im, (x, y), (x + 44 * s * math.cos(a + t), y + 44 * s * math.sin(a + t)), c, 7 * s) for a in np.linspace(0, 6.28, 9)[:-1]]; circ(im, (x, y), 28 * s, c); [circ(im, (x + 44 * s * math.cos(a + t), y + 44 * s * math.sin(a + t)), 8 * s, c) for a in np.linspace(0, 6.28, 9)[:-1]]; circ(im, (x - 8 * s, y - 6 * s), 7 * s, mix(c, INK, .4))
# ===== Lélia Gonzalez: trança de fios, letras que trocam, máscara, espelho partido (amefricanidade) =====
ACZ = 'ÁÉÍÓÚÂÊÔÃÕÇ'
FIOZ = [(255, 200, 60), (70, 190, 200), (90, 190, 110), (232, 80, 72), (250, 140, 60), (190, 160, 236)]
def tranca(im, x0, x1, y, n=6, amp=60, th=34, t=0.0, q=1.0, per=430, cs=FIOZ):
    """trança horizontal de n fios (q = quanto já foi trançado)"""
    xe = x0 + (x1 - x0) * q; st = 26; xs = np.arange(x0, xe, st); f = lambda x, k: y + (amp * math.sin(2 * math.pi * (x - x0) / per + 2 * math.pi * k / n + .15 * math.sin(t)) if n > 1 else 10 * math.sin(x / 90 + t)); z = lambda x, k: math.cos(4 * math.pi * (x - x0) / per + 4 * math.pi * k / n)
    for x in xs:
        a, b = x, min(xe, x + st + 7)
        for k in sorted(range(n), key=lambda k: z(x + st / 2, k)): p, r = (a, f(a, k)), (b, f(b, k)); line(im, p, r, mix(cs[k % 6], INK, .45), th + 9); line(im, p, r, cs[k % 6], th); line(im, (p[0], p[1] - th * .2), (r[0], r[1] - th * .2), mix(cs[k % 6], WHITE, .4), max(2, th * .16))
def ladr(im, x, y, w, s, c=(250, 240, 220), tc=INK, a=0): P_ = xf([(-w / 2, -w * .56), (w / 2, -w * .56), (w / 2, w * .56), (-w / 2, w * .56)], x, y, 1, a); poly(im, [(p[0] + 6, p[1] + 9) for p in P_], mix(c, INK, .55)); poly(im, P_, c); T(im, s, x, y + (w * .07 if s in ACZ else 0), int(w * (.8 if s in ACZ else .95)), tc, 'anton')
def palz(im, s, x, y, w=120, troca=None, q=0.0, hi=(), gap=10, c2=YELLOW):
    """palavra em azulejos; troca = {índice: letra nova} gira com q"""
    X0 = x - (len(s) - 1) * (w + gap) / 2
    for i, ch in enumerate(s):
        if ch == ' ': continue
        xx = X0 + i * (w + gap)
        if troca and i in troca: h = abs(math.cos(math.pi * q)); n_ = q > .5; ww = max(8, w * h); rrect(im, xx - ww / 2, y - w * .56, xx + ww / 2, y + w * .56, 6, c2 if n_ else (250, 240, 220)); T(im, troca[i] if n_ else ch, xx, y, int(w * .95), INK, 'anton', 1.0 if h > .55 else 0.0)
        else: ladr(im, xx, y, w, ch, c2 if i in hi else (250, 240, 220))
def dispz(im, x, y, s=1.0, q=0.0, t=0.0):
    """rosto sombrio atrás de uma máscara sorridente; q afasta a máscara"""
    circ(im, (x, y), 150 * s, (34, 26, 44)); [poly(im, [(x + e * 74 * s, y - 36 * s), (x + e * 26 * s, y - 14 * s), (x + e * 70 * s, y + 2 * s)], RED) for e in (-1, 1)]; pline(im, [(x + (-60 + 20 * k) * s, y + (62 if k % 2 else 78) * s) for k in range(7)], RED, 9 * s)
    mx, my = x + 330 * q * s, y + 10 * math.sin(t * 2) * s; line(im, (mx, my + 150 * s), (mx + 20 * s, my + 290 * s), BROWN, 16 * s); ell(im, (mx, my), 152 * s, 164 * s, (250, 236, 206)); arc(im, (mx, my), 152 * s, 164 * s, 0, 360, GOLD, 9 * s); [arc(im, (mx + e * 58 * s, my - 26 * s), 34 * s, 26 * s, 190, 350, INK, 11 * s) for e in (-1, 1)]; arc(im, (mx, my + 34 * s), 74 * s, 56 * s, 10, 170, RED, 15 * s); [circ(im, (mx + e * 92 * s, my + 30 * s), 24 * s, (246, 190, 170)) for e in (-1, 1)]
def espq(im, x, y, s=1.0, q=0.0, fn=None):
    """espelho oval que se parte (q)"""
    espelho_(im, x, y, s, fn); r = np.random.RandomState(4)
    if q > .02:
        for k in range(9):
            a = k * .7 + .2; P_ = [(x + 10 * s, y - 20 * s)]
            for j in range(1, 5): P_.append((x + (10 + 40 * j * q * math.cos(a) + r.randint(-12, 12)) * s, y + (-20 + 50 * j * q * math.sin(a) + r.randint(-12, 12)) * s))
            pline(im, P_, (240, 248, 255), 6 * s); pline(im, P_, (90, 110, 140), 2 * s)
def ameriz(im, clon=-72, clat=6, k=8.2, hl=(), a=1.0):
    """mapa das Américas; hl = [(lon, lat, cor, raio)]"""
    afmap(im, clon, clat, k); [layer(im, a, lambda v, p=afp(lo, la, clon, clat, k): (circ(v, p, r + 9, WHITE), circ(v, p, r, c))) for lo, la, c, r in hl]
def livrz(im, x, y, s, c, tit): rrect(im, x - 130 * s, y - 180 * s, x + 130 * s, y + 180 * s, 8 * s, c); rrect(im, x - 130 * s, y - 180 * s, x - 102 * s, y + 180 * s, 4 * s, mix(c, INK, .35)); rrect(im, x - 84 * s, y - 140 * s, x + 112 * s, y - 40 * s, 4 * s, (250, 240, 220)); T(im, tit, x + 14 * s, y - 90 * s, int(50 * s), INK, 'anton', maxw=int(176 * s)); [line(im, (x - 60 * s, y + (20 + 34 * j) * s), (x + 90 * s, y + (20 + 34 * j) * s), mix(c, WHITE, .4), 7 * s) for j in range(4)]
def portz(im, x, y, w, h, placa, c=(120, 80, 54), pc=WHITE): rrect(im, x - w / 2 - 14, y - h - 14, x + w / 2 + 14, y, 4, mix(c, INK, .4)); rrect(im, x - w / 2, y - h, x + w / 2, y, 2, c); [rrect(im, x - w / 2 + 24, y - h + 30 + (h - 30) / 2 * j, x + w / 2 - 24, y - h + (h - 30) / 2 * (j + 1), 4, mix(c, INK, .18)) for j in range(2)]; circ(im, (x + w / 2 - 26, y - h * .46), 11, GOLD); rrect(im, x - w / 2 - 20, y - h - 100, x + w / 2 + 20, y - h - 28, 8, pc); T(im, placa, x, y - h - 64, 48, INK, 'anton', maxw=int(w + 10))
def gentem(im, xs, y, s=1.0, t=0.0, mood='neutro', q=99): [cara(im, x, y + 8 * math.sin(t * 2 + k), s, FIOZ[(k + 2) % 6], SKINS[(0, 4, 2, 0, 4, 2)[k % 6]], ('cacho', 'coque', 'curto', 'cacho', 'careca', 'longo')[k % 6], mood, t + k) for k, x in enumerate(xs) if k < q]
# ===== Rio São Francisco: rio visto de cima, barragem em corte, grão de quartzo, foz, dunas =====
AREIA = (222, 190, 130); AGUAZ = (40, 140, 190)
SFR = [(-46.4, -20.3), (-45.5, -19.4), (-45.0, -18.0), (-44.9, -17.2), (-44.5, -16.0), (-44.3, -15.4), (-43.7, -14.3), (-43.4, -13.2), (-43.3, -12.0), (-43.0, -11.0), (-42.4, -10.3), (-41.4, -9.6), (-40.5, -9.4), (-39.6, -8.8), (-38.9, -8.7), (-38.2, -9.4), (-37.8, -9.7), (-37.0, -10.1), (-36.4, -10.5)]
def suave(P_, n=3):
    for _ in range(n): P_ = [P_[0]] + [q for p, r in zip(P_, P_[1:]) for q in ((p[0] * .75 + r[0] * .25, p[1] * .75 + r[1] * .25), (p[0] * .25 + r[0] * .75, p[1] * .25 + r[1] * .75))] + [P_[-1]]
    return P_
def mapasf(im, clon=-42.5, clat=-14, k=52, q=1.0, th=20, c=(70, 180, 230)):
    """mapa da região com o São Francisco (q = quanto já correu); devolve função lon,lat -> tela"""
    afmap(im, clon, clat, k); A = lambda lo, la: afp(lo, la, clon, clat, k); P_ = suave([A(a, b) for a, b in SFR]); n = max(2, int(len(P_) * q)); pline(im, P_[:n], (20, 70, 120), th + 8); pline(im, P_[:n], c, th); return A
@lru_cache(3)
def _planz(k):
    im = np.zeros((H, W, 3), np.uint8); im[:] = ((128, 166, 92), (196, 172, 112), (104, 150, 96))[k]; r = np.random.RandomState(6 + k); [ell(im, (r.randint(0, W), r.randint(0, H)), r.randint(90, 260), r.randint(50, 130), mix(((128, 166, 92), (196, 172, 112), (104, 150, 96))[k], ((150, 180, 104), (212, 186, 126), (84, 132, 84))[k], .6)) for _ in range(26)]
    for _ in range((150, 60, 210)[k]): x, y, s = r.randint(0, W), r.randint(0, H), r.randint(12, 26); circ(im, (x + 5, y + 7), s, mix((60, 96, 54), INK, .3)); circ(im, (x, y), s, ((66, 128, 70), (120, 136, 70), (50, 112, 66))[k]); circ(im, (x - s * .3, y - s * .3), s * .45, ((96, 158, 88), (150, 160, 90), (80, 142, 86))[k])
    return im
def rioz(im, modo='curva', t=0.0, q=1.0, k=0, y=470, larg=1.0):
    """rio visto de cima: curva (meandro), tranca (entrelaçado) ou reto; q abre o desenho"""
    im[:] = _planz(k); xs = np.arange(-40, W + 60, 24); L_ = 84 * larg
    if modo == 'curva':
        f = lambda x: y + 190 * q * math.sin(x / 150) * (1 + .25 * math.sin(x / 410)); P_ = [(x - 96 * q * math.sin(2 * x / 150), f(x)) for x in np.arange(-60, W + 80, 14)]; pline(im, P_, AREIA, L_ + 34); pline(im, P_, AGUAZ, L_); [arc(im, P_[int((j * 19 + t * 14) % (len(P_) - 2)) + 1], 26, 9, 200, 340, (150, 214, 238), 5) for j in range(8)]
    elif modo == 'tranca':
        pline(im, [(x, y + 20 * math.sin(x / 300)) for x in xs], AREIA, 330 * (.5 + .5 * q)); r = np.random.RandomState(3); [pline(im, [(x, y + 20 * math.sin(x / 300) + (120 * q) * math.sin(x / (150 + 24 * j) + j * 1.7)) for x in xs], AGUAZ, 40 - 3 * j) for j in range(5)]; [arc(im, ((300 * j + t * 120) % W, y + 90 * math.sin(j * 2.2)), 26, 8, 200, 340, (150, 214, 238), 5) for j in range(7)]
    else: P_ = [(x, y + 30 * math.sin(x / 260)) for x in xs]; pline(im, P_, AREIA, L_ + 40); pline(im, P_, AGUAZ, L_); [arc(im, ((300 * j + t * 160) % W, y + 30 * math.sin(((300 * j + t * 160) % W) / 260)), 30, 9, 200, 340, (150, 214, 238), 5) for j in range(7)]
def ferrad(im, x, y, s=1.0, c=(96, 150, 150)): arc(im, (x, y), 110 * s, 90 * s, 150, 390, AREIA, 60 * s); arc(im, (x, y), 110 * s, 90 * s, 155, 385, c, 40 * s)
def grao(im, x, y, s=1.0, luz=0.0, t=0.0):
    """grão de quartzo; luz = brilho guardado"""
    layer(im, .5 * luz, lambda v: circ(v, (x, y), (190 + 12 * math.sin(t * 3)) * s, (255, 230, 130))) if luz > .02 else None
    P_ = [(-60, -120), (20, -150), (96, -84), (120, 30), (60, 124), (-50, 134), (-124, 50), (-112, -60)]; poly(im, [(x + a * s, y + b * s) for a, b in P_], (226, 214, 226)); [poly(im, [(x + a * s, y + b * s) for a, b in Q_], c) for Q_, c in (([(-60, -120), (20, -150), (0, -20)], (244, 238, 246)), ([(20, -150), (96, -84), (0, -20)], (206, 196, 214)), ([(120, 30), (60, 124), (0, -20)], (190, 178, 202)), ([(-50, 134), (-124, 50), (0, -20)], (214, 202, 220)), ([(-124, 50), (-112, -60), (0, -20)], (236, 226, 238)))]; [circ(im, (x + a * s, y + b * s), 11 * s, mix((226, 214, 226), (255, 190, 60), luz)) for a, b in ((-20, 50), (44, 30), (10, 88), (-60, -10), (50, -60))]
def barrag(im, t=0.0, q=1.0, areia=1.0, fome=0.0):
    """barragem em corte: lago à esquerda, rio à direita"""
    im.__setitem__(slice(None), _ceuq(1)); poly(im, [(0, 420), (300, 330), (640, 400), (900, 360), (1300, 430), (1700, 350), (W, 400), (W, H), (0, H)], (150, 160, 110)); yl = lerp(700, 430, q); poly(im, [(0, yl), (900, yl), (900, 900), (0, 900)], AGUAZ); [arc(im, ((230 * j + 30 * t) % 860, yl + 40 + 50 * (j % 3)), 50, 10, 200, 340, (150, 214, 238), 5) for j in range(6)]; poly(im, [(0, 850), (400, 830 - 60 * areia), (880, 840 - 190 * areia), (880, 960), (0, 960)], AREIA); [circ(im, (40 + (k * 97) % 830, 880 - 26 * (k % 3) - 90 * areia * ((k * 97) % 830) / 830), 7, mix(AREIA, BROWN, .4)) for k in range(40)]
    rrect(im, 0, 900, W, H, 0, (124, 92, 66)); poly(im, [(870, 360), (980, 360), (1090, 910), (850, 910)], (176, 182, 190)); [line(im, (884, 440 + 90 * k), (996 + 18 * k, 440 + 90 * k), (150, 156, 166), 5) for k in range(5)]; rrect(im, 850, 330, 1000, 366, 4, (204, 210, 218)); rrect(im, 1080, 790 - 0, W, 900, 0, AGUAZ); [arc(im, (1100 + (180 * j + 90 * t) % 820, 830 + 30 * (j % 2)), 44, 9, 200, 340, (150, 214, 238), 5) for j in range(5)]
    poly(im, [(1056, 760), (1110, 770), (1150, 800), (1080, 850), (1070, 800)], (220, 240, 250)); [circ(im, (1100 + 20 * j + 8 * math.sin(t * 9 + j), 800 + 10 * math.cos(t * 7 + j)), 15, WHITE) for j in range(4)]
    if fome > .02: rrect(im, 1180, 890, W, 890 + 90 * fome, 0, AGUAZ); [circ(im, (1220 + 90 * j, 900 + 90 * fome), 20, AGUAZ) for j in range(8)]
def torrez(im, x, y, s=1.0): [line(im, (x + e * 60 * s, y), (x + e * 14 * s, y - 260 * s), (90, 98, 112), 9 * s) for e in (-1, 1)]; [line(im, (x - (60 - 11 * k) * s, y - 62 * k * s), (x + (49 - 11 * k) * s, y - 62 * (k + 1) * s), (90, 98, 112), 6 * s) for k in range(4)]; [line(im, (x - 90 * s, y - h * s), (x + 90 * s, y - h * s), (90, 98, 112), 8 * s) for h in (200, 250)]
def barquz(im, x, y, s=1.0, t=0.0):
    """barco do Velho Chico com carranca na proa"""
    y += 8 * s * math.sin(t * 1.8); poly(im, [(x - 260 * s, y - 60 * s), (x + 230 * s, y - 60 * s), (x + 290 * s, y - 130 * s), (x + 310 * s, y - 110 * s), (x + 230 * s, y + 40 * s), (x - 220 * s, y + 40 * s)], (176, 76, 56)); rrect(im, x - 250 * s, y - 36 * s, x + 232 * s, y - 20 * s, 0, (250, 220, 130)); rrect(im, x - 190 * s, y - 160 * s, x + 110 * s, y - 60 * s, 6 * s, (240, 232, 210)); [rrect(im, x + (-160 + 70 * k) * s, y - 136 * s, x + (-116 + 70 * k) * s, y - 92 * s, 4 * s, (90, 150, 180)) for k in range(4)]; rrect(im, x - 210 * s, y - 180 * s, x + 130 * s, y - 156 * s, 6 * s, (60, 130, 110))
    cx, cy = x + 318 * s, y - 170 * s; poly(im, [(cx - 60 * s, cy + 70 * s), (cx - 70 * s, cy - 30 * s), (cx - 20 * s, cy - 78 * s), (cx + 50 * s, cy - 60 * s), (cx + 74 * s, cy - 10 * s), (cx + 40 * s, cy + 50 * s)], (236, 226, 206)); poly(im, [(cx - 74 * s, cy + 40 * s), (cx - 104 * s, cy - 40 * s), (cx - 40 * s, cy - 104 * s), (cx + 30 * s, cy - 92 * s), (cx - 24 * s, cy - 60 * s), (cx - 60 * s, cy - 10 * s)], (30, 24, 28)); circ(im, (cx + 18 * s, cy - 26 * s), 17 * s, WHITE); circ(im, (cx + 24 * s, cy - 24 * s), 9 * s, INK); line(im, (cx - 4 * s, cy - 50 * s), (cx + 40 * s, cy - 44 * s), INK, 9 * s); rrect(im, cx - 10 * s, cy + 6 * s, cx + 62 * s, cy + 36 * s, 8 * s, RED); [rrect(im, cx + (-6 + 17 * j) * s, cy + 6 * s, cx + (7 + 17 * j) * s, cy + 20 * s, 2 * s, WHITE) for j in range(4)]
def copoz(im, x, y, s=1.0, n=.7, sal=0.0, t=0.0): P_ = lambda h: [(x - (90 - 24 * h) * s if 0 else x - (66 + 24 * h) * s, y - 260 * h * s), (x + (66 + 24 * h) * s, y - 260 * h * s)]; a, b = P_(0), P_(n); poly(im, [b[0], b[1], a[1], a[0]], mix((110, 200, 235), (150, 190, 170), sal)); [rrect(im, x + (a_ - 7) * s, y - (b_ + 7) * s, x + (a_ + 7) * s, y - (b_ - 7) * s, 2, WHITE) for a_, b_ in [(-40, 30), (12, 24), (44, 46), (-14, 62), (28, 84), (-48, 92), (50, 120), (0, 118), (-32, 138), (24, 152), (-54, 164), (-6, 172), (46, 176), (-24, 40), (36, 20), (6, 90)][:int(16 * sal)]]; c = P_(1); pline(im, [c[0], a[0], a[1], c[1]], (220, 236, 246), 12 * s)
def fozz(im, t=0.0, q=0.0):
    """foz vista de cima; q = quanto o mar entra no rio"""
    im[:] = _planz(0); M_ = (22, 74, 128); poly(im, [(1330 + 40 * math.sin(y / 90), y) for y in range(-10, H + 40, 40)] + [(W, H), (W, 0)], M_); pline(im, [(1350 + 40 * math.sin(y / 90), y) for y in range(-10, H + 40, 40)], AREIA, 40); P_ = [(x, 480 + 46 * math.sin(x / 190)) for x in range(-40, 1460, 24)]; Q_ = lambda x: 60 + 80 * max(0, (x - 800) / 600); [pline(im, [p, r], AREIA, Q_(p[0]) + 40) for p, r in zip(P_, P_[1:]) if p[0] < 1310]; [pline(im, [p, r], mix(AGUAZ, M_, clamp((p[0] - (1400 - 1000 * q)) / 260)), Q_(p[0])) for p, r in zip(P_, P_[1:])]; [arc(im, (1500 + 130 * (j % 3), 130 + 150 * j + 12 * math.sin(t * 2 + j)), 70, 14, 200, 340, (110, 170, 210), 6) for j in range(6)]
def dunaz(im, t=0.0, q=0.0):
    """dunas que avançam sobre casas (q)"""
    im[:] = _ceuq(1) if '_ceuq' in globals() else (170, 206, 220); poly(im, [(0, 640), (W, 610), (W, H), (0, H)], (206, 172, 110)); [casinha(im, 1130 + 260 * k, 800 + 10 * k, 1.5, ((236, 226, 200), (226, 170, 120), (180, 200, 190))[k]) for k in range(3)]; dx = 620 * q; f = lambda x, h, w: [(x + w * (u - .5), 900 - h * (math.sin(math.pi * u) ** 1.4)) for u in np.linspace(0, 1, 40)]; poly(im, f(360 + dx, 430, 1300) + [(1000 + dx, H), (-300 + dx, H)], (240, 212, 150)); poly(im, [(360 + dx, 470), (560 + dx, 600), (860 + dx, 800), (1010 + dx, 900), (560 + dx, 900), (430 + dx, 700)], (216, 184, 122)); rrect(im, 0, 896, W, H, 0, (232, 202, 140)); [line(im, (300 + dx + 60 * k + (t * 90) % 60, 480 + 14 * k), (350 + dx + 60 * k + (t * 90) % 60, 474 + 14 * k), (250, 232, 190), 5) for k in range(6)]
def cortez(im, t=0.0, q=0.0):
    """vale em corte: o rio cava o chão (q) e deixa terraços"""
    im[:] = _ceuq(1) if '_ceuq' in globals() else (170, 206, 220); yb = lerp(430, 700, q); E_ = (176, 124, 78); poly(im, [(0, 400), (620, 410), (640, 430 + 90 * q), (760, 440 + 90 * q), (780, yb), (1140, yb), (1160, 440 + 90 * q), (1280, 430 + 90 * q), (1300, 410), (W, 400), (W, H), (0, H)], E_); [poly(im, [(0, 500 + 90 * k), (W, 500 + 90 * k), (W, 520 + 90 * k), (0, 520 + 90 * k)], mix(E_, INK, .12 + .05 * k)) if 500 + 90 * k > yb + 20 else (poly(im, [(0, 500 + 90 * k), (630, 500 + 90 * k), (630, 520 + 90 * k), (0, 520 + 90 * k)], mix(E_, INK, .12 + .05 * k)), poly(im, [(1290, 500 + 90 * k), (W, 500 + 90 * k), (W, 520 + 90 * k), (1290, 520 + 90 * k)], mix(E_, INK, .12 + .05 * k))) for k in range(5)]; rrect(im, 0, 392, 620, 412, 0, (110, 150, 84)); rrect(im, 1300, 392, W, 412, 0, (110, 150, 84)); poly(im, [(776, yb - 44)] + [(776 + 23 * j, yb - 44 + 5 * math.sin(t * 3 + j)) for j in range(17)] + [(1144, yb), (1140, yb + 6), (780, yb + 6)], AGUAZ); [arvcer(im, x, 396, .8, 0, j + 1) for j, x in enumerate((160, 420, 1480, 1760))]
# ===== Monitoramento por satélite: satélite, órbita, mapas dos biomas, janela de imagem, computador =====
def satez(im, x, y, s=1.0, a=0.0, t=0.0, feixe=0.0, alvo=None):
    """satélite com painéis; feixe até alvo"""
    if feixe > .02 and alvo: layer(im, .3 * feixe, lambda v: poly(v, [(x - 10 * s, y + 30 * s), (x + 10 * s, y + 30 * s), (alvo[0] + alvo[2], alvo[1]), (alvo[0] - alvo[2], alvo[1])], (120, 230, 250)))
    f = lambda p: xf(p, x, y, s, a)
    for e in (-1, 1):
        line(im, *f([(e * 36, 0), (e * 66, 0)]), SILVER, 9 * s); poly(im, f([(e * 62, -38), (e * 190, -38), (e * 190, 38), (e * 62, 38)]), (38, 70, 150)); poly(im, f([(e * 62, -38), (e * 190, -38), (e * 190, 38), (e * 62, 38)]), (170, 200, 240), 4 * s); [line(im, *f([(e * (62 + 32 * k), -38), (e * (62 + 32 * k), 38)]), (120, 160, 220), 3 * s) for k in range(1, 4)]; line(im, *f([(e * 62, 0), (e * 190, 0)]), (120, 160, 220), 3 * s)
    poly(im, f([(-38, -48), (38, -48), (38, 44), (-38, 44)]), (236, 200, 96)); poly(im, f([(-38, -48), (38, -48), (38, -22), (-38, -22)]), (214, 170, 70)); poly(im, f([(-24, 44), (24, 44), (14, 66), (-14, 66)]), (70, 78, 100)); circ(im, f([(0, 66)])[0], 15 * s, (40, 44, 66)); circ(im, f([(0, 66)])[0], 8 * s, (120, 220, 250)); line(im, *f([(20, -48), (34, -84)]), SILVER, 5 * s); circ(im, f([(34, -88)])[0], 8 * s, RED if (t * 2) % 1 > .5 else (120, 40, 40))
@lru_cache(2)
def _espz(k=0):
    im = np.zeros((H, W, 3), np.uint8); g = np.linspace(0, 1, H)[:, None, None]; im[:] = (np.array((8, 10, 32)) * (1 - g) + np.array((26, 34, 84)) * g).astype(np.uint8); r = np.random.RandomState(9); [circ(im, (r.randint(0, W), r.randint(0, H)), r.randint(1, 4), mix((90, 100, 160), WHITE, r.rand())) for _ in range(300)]; return im
def espz(im, u=0.0, terra=True, y=1500, R=960):
    """espaço com a curva da Terra embaixo"""
    im[:] = _espz()
    if terra: globe(im, 960, y, R, -52 + 1.5 * u, -72)
BIOP = {'amz': [(-74, -8), (-70, -11), (-66, -10.5), (-60, -13.5), (-56, -13), (-51, -11), (-47.5, -6), (-45, -3.4), (-44, -2), (-48, -.5), (-50, 2), (-52, 4.5), (-60, 5.3), (-64, 3), (-67, 1.8), (-70, 0), (-70, -4), (-73, -6)], 'cer': [(-47.5, -6), (-45, -3.4), (-43, -5), (-44, -9), (-45, -13), (-43, -16), (-44, -20), (-48, -22.5), (-52, -21.5), (-55, -22), (-56.5, -19), (-55, -17.5), (-57, -16), (-60, -14.5), (-60, -13.5), (-56, -13), (-51, -11)], 'cat': [(-43, -5), (-41, -2.8), (-38, -3.8), (-35.8, -6), (-36.2, -9), (-39, -12), (-41, -14.8), (-43, -16), (-45, -13), (-44, -9)], 'mat': [(-35.8, -6), (-34.8, -7.5), (-37, -11.5), (-39, -15), (-39.6, -19), (-42, -23), (-48, -26), (-49.5, -29.5), (-53, -28.5), (-56, -28), (-54.5, -24), (-55, -22), (-52, -21.5), (-48, -22.5), (-44, -20), (-43, -16), (-41, -14.8), (-39, -12), (-36.2, -9)], 'pam': [(-49.5, -29.5), (-51, -31.5), (-53.4, -33.7), (-57.6, -30.2), (-56, -28), (-53, -28.5)], 'pan': [(-57, -16), (-55, -17.5), (-56.5, -19), (-55, -22), (-57.8, -22), (-58, -18), (-58.4, -16.4)]}
BIOC = {'amz': (40, 130, 80), 'cer': (226, 178, 70), 'cat': (232, 130, 70), 'mat': (110, 190, 110), 'pam': (180, 150, 220), 'pan': (80, 180, 210)}
def biomz(im, cx, cy, s, on=None, cor=None, a=1.0):
    """mapa simplificado dos 6 biomas; on = chaves acesas; cor = {chave: cor}"""
    p = lambda lo, la: (cx + (lo + 54) * s, cy - (la + 14) * s); m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(np.array([p(a_, b_) for a_, b_ in BR]) * SF).astype(np.int32)], 255, AA, SH); t = im.copy(); t[:] = (40, 130, 80)
    for k in ('amz', 'cer', 'cat', 'mat', 'pam', 'pan'):
        P_ = [p(*q) for q in BIOP[k]]; c0 = np.mean(P_, 0); P_ = [(c0[0] + (x - c0[0]) * 1.10, c0[1] + (y - c0[1]) * 1.10) for x, y in P_] if k in ("mat", "pam", "cat") else [(c0[0] + (x - c0[0]) * 1.03, c0[1] + (y - c0[1]) * 1.03) for x, y in P_]
        c = (cor or {}).get(k, BIOC[k]); poly(t, P_, c if on is None or k in on else mix(c, (60, 70, 90), .72))
    if on is not None and 'amz' not in on: q = m.copy(); g = np.all(t == (40, 130, 80), axis=2); t[g] = mix((40, 130, 80), (60, 70, 90), .72)
    al = (m[..., None] / 255.0) * a; im[:] = (im * (1 - al) + t * al).astype(np.uint8); poly(im, [p(a_, b_) for a_, b_ in BR], WHITE, 5); return p
def cenaz(w, h, corte=0.0, t=0.0, seed=2, nuv=0.0):
    """imagem de satélite: mata com clareiras (corte 0 a 1) e nuvens"""
    im = np.zeros((h, w, 3), np.uint8); im[:] = (34, 92, 54); r = np.random.RandomState(seed); [cv2.circle(im, (r.randint(0, w), r.randint(0, h)), r.randint(5, 13), tuple(int(v) for v in mix((28, 80, 48), (60, 128, 70), r.rand())), -1, AA) for _ in range(int(w * h / 420))]; P_ = np.array([(x, h * .7 + h * .09 * math.sin(x / 50)) for x in range(-20, w + 30, 12)], np.int32); cv2.polylines(im, [P_], False, (60, 130, 180), 15, AA)
    C_ = [(.10, .12, .22, .22), (.38, .10, .20, .28), (.64, .16, .25, .2), (.16, .42, .2, .16), (.5, .44, .26, .16), (.80, .44, .15, .2)]
    for k, (a, b, c, d) in enumerate(C_):
        q = clamp(corte * len(C_) - k)
        if q > .02: cv2.rectangle(im, (int(a * w), int(b * h)), (int((a + c * q) * w), int((b + d) * h)), (206, 176, 118), -1); [cv2.line(im, (int(a * w), int((b + d * j / 4) * h)), (int((a + c * q) * w), int((b + d * j / 4) * h)), (188, 156, 100), 2) for j in range(1, 4)]
    if nuv > .02: o = im.copy(); [cv2.circle(o, (int((r.rand() * 1.2 * w + 20 * t) % (w + 80)) - 40, r.randint(0, h)), r.randint(26, 60), (244, 246, 250), -1, AA) for _ in range(int(26 * nuv))]; im = cv2.addWeighted(o, .92, im, .08, 0)
    return im
def janz(im, x, y, w, h, corte=0.0, t=0.0, tit='', c=CYAN, seed=2, nuv=0.0, marca=0.0):
    """janela com imagem de satélite; marca = contorno vermelho na clareira"""
    x0, y0 = int(x - w / 2), int(y - h / 2); rrect(im, x0 - 12, y0 - 12, x0 + w + 12, y0 + h + 12, 10, c); f = im.shape[1] / W; sub = cenaz(int(w), int(h), corte, t, seed, nuv); blitz(im, sub, x0, y0)
    if marca > .02: [rrect(im, x0 + a * w - 8, y0 + b * h - 8, x0 + (a + c_) * w + 8, y0 + (b + d) * h + 8, 4, RED, 8) for a, b, c_, d in ((.10, .12, .22, .22), (.38, .10, .20, .28), (.64, .16, .25, .2))[:int(math.ceil(3 * marca))]]
    if tit: rrect(im, x0 - 12, y0 - 66, x0 - 12 + 34 * len(tit) + 40, y0 - 10, 8, c); T(im, tit, x0 + 8 + 17 * len(tit), y0 - 38, 44, INK, 'anton')
def blitz(im, sub, x0, y0):
    h, w = sub.shape[:2]; a, b = max(0, x0), max(0, y0); c, d = min(im.shape[1], x0 + w), min(im.shape[0], y0 + h)
    if c > a and d > b: im[b:d, a:c] = sub[b - y0:d - y0, a - x0:c - x0]
def notez(im, x, y, s=1.0, fn=None): rrect(im, x - 250 * s, y - 330 * s, x + 250 * s, y - 10 * s, 16 * s, (60, 66, 90)); rrect(im, x - 232 * s, y - 312 * s, x + 232 * s, y - 28 * s, 6 * s, (14, 30, 46)); fn(im) if fn else None; poly(im, [(x - 250 * s, y - 10 * s), (x + 250 * s, y - 10 * s), (x + 320 * s, y + 44 * s), (x - 320 * s, y + 44 * s)], (170, 178, 196)); rrect(im, x - 320 * s, y + 42 * s, x + 320 * s, y + 58 * s, 6 * s, (130, 138, 160))
def sirz(im, x, y, s=1.0, t=0.0): on = (t * 2.2) % 1 < .5; layer(im, .35, lambda v: circ(v, (x, y - 40 * s), 190 * s, RED)) if on else None; poly(im, [(x - 80 * s, y + 40 * s)] + [(x + 80 * s * math.cos(a), y - 40 * s - 90 * s * math.sin(a)) for a in np.linspace(math.pi, 0, 20)] + [(x + 80 * s, y + 40 * s)], RED if on else (170, 40, 46)); rrect(im, x - 110 * s, y + 36 * s, x + 110 * s, y + 80 * s, 10 * s, (70, 76, 100)); [line(im, (x + 130 * s * math.cos(a), y - 40 * s - 130 * s * math.sin(a)), (x + 180 * s * math.cos(a), y - 40 * s - 180 * s * math.sin(a)), YELLOW, 11 * s) for a in np.linspace(.2, math.pi - .2, 6)] if on else None
def calz(im, x, y, s, txt, c=RED): rrect(im, x - 110 * s, y - 120 * s, x + 110 * s, y + 120 * s, 14 * s, WHITE); rrect(im, x - 110 * s, y - 120 * s, x + 110 * s, y - 60 * s, 14 * s, c); [circ(im, (x + e * 55 * s, y - 118 * s), 11 * s, INK) for e in (-1, 1)]; T(im, txt, x, y + 32 * s, int(96 * s), INK, 'anton', maxw=int(196 * s))
def tocoz(im, x, y, s=1.0): poly(im, [(x - 40 * s, y), (x - 32 * s, y - 60 * s), (x + 32 * s, y - 60 * s), (x + 44 * s, y)], (120, 80, 50)); ell(im, (x, y - 60 * s), 33 * s, 12 * s, (216, 172, 116)); arc(im, (x, y - 60 * s), 18 * s, 6 * s, 0, 360, (160, 112, 70), 3 * s)
def sojaz(im, x, y, s=1.0, n=5): [(line(im, (x + (k - (n - 1) / 2) * 44 * s, y), (x + (k - (n - 1) / 2) * 44 * s, y - 90 * s), (70, 130, 60), 8 * s), [ell(im, (x + (k - (n - 1) / 2) * 44 * s + e * 16 * s, y - (34 + 26 * j) * s), 17 * s, 9 * s, (96, 170, 80), e * -25) for j in range(3) for e in (-1, 1)]) for k in range(n)]
# ---------- frutas do Cerrado e química dos antioxidantes (Roesler, 2007) ----------
FRUTAS = {'pequi': ((112, 150, 66), (238, 232, 204), (246, 190, 40)), 'araticum': ((156, 122, 70), (250, 232, 176), (58, 38, 32)), 'cagaita': ((248, 208, 62), (252, 236, 160), (150, 106, 62)), 'lobeira': ((140, 164, 84), (250, 232, 170), (74, 52, 40)), 'banha': ((236, 148, 44), (252, 246, 232), (66, 40, 34))}
def fruta(im, k, x, y, s=1.0, corte=False, hl=None, u=0.0):
    """fruta do Cerrado, inteira ou cortada; hl = casca | polpa | semente acende só essa parte. raio perto de 100*s"""
    c, p, sm = FRUTAS[k]; sm = mix(sm, YELLOW, .75) if hl == 'semente' else sm; ap = lambda z, n: z if hl in (None, n) else mix(z, DARK, .72); rx, ry = {'banha': (74, 112), 'araticum': (108, 100), 'pequi': (104, 98)}.get(k, (96, 96)); rx, ry = rx * s, ry * s
    if hl: aura(im, x, y, 112 * s, YELLOW, u, .45)
    line(im, (x, y - ry * .9), (x + 8 * s, y - ry - 34 * s), (112, 80, 54), 11 * s)
    if not corte:
        ell(im, (x, y), rx, ry, mix(c, INK, .22)); ell(im, (x - 5 * s, y - 5 * s), rx * .94, ry * .93, c)
        if k == 'araticum': [ell(im, (x + a * 38 * s + (b % 2) * 19 * s, y + b * 27 * s), 17 * s, 12 * s, mix(c, WHITE if (a + b) % 2 else INK, .16)) for a in range(-2, 3) for b in range(-2, 3) if (a * 38 + (b % 2) * 19) ** 2 + (b * 30) ** 2 < 82 ** 2]
        if k == 'pequi': [arc(im, (x + d * 30 * s, y), 34 * s, 80 * s, 110 if d < 0 else -70, 250 if d < 0 else 70, mix(c, INK, .16), 5 * s) for d in (-1, 1)]
        if k in ('lobeira', 'cagaita'): [ell(im, (x + 26 * s * math.cos(a), y - ry * .86 + 11 * s * math.sin(a)), 20 * s, 8 * s, (92, 120, 62), math.degrees(a)) for a in (0, .8, 2.3, 3.14)]
        ell(im, (x - rx * .42, y - ry * .46), rx * .20, ry * .13, mix(c, WHITE, .55), -35); return
    g = .60 if k == 'pequi' else .82; ell(im, (x, y), rx, ry, ap(c, 'casca')); ell(im, (x, y), rx * (g + .06), ry * (g + .06), ap(mix(c, WHITE, .45), 'casca')); ell(im, (x, y), rx * g, ry * g, ap(p, 'polpa'))
    if k == 'pequi': ell(im, (x, y), 52 * s, 48 * s, ap(sm, 'polpa')); ell(im, (x, y), 24 * s, 30 * s, ap((250, 236, 190), 'semente'))
    elif k == 'araticum': [ell(im, (x + r_ * s * math.cos(a), y + r_ * .9 * s * math.sin(a)), 8 * s, 14 * s, ap(sm, 'semente'), math.degrees(a) + 90) for r_, n in ((56, 9), (26, 4)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    elif k == 'cagaita': [ell(im, (x + d * 21 * s, y), 20 * s, 29 * s, ap(sm, 'semente'), d * 12) for d in (-1, 1)]
    elif k == 'lobeira': [ell(im, (x + r_ * s * math.cos(a), y + r_ * s * math.sin(a)), 5 * s, 7 * s, ap(sm, 'semente'), math.degrees(a)) for r_, n in ((56, 14), (36, 9), (15, 4)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    else: ell(im, (x, y + 6 * s), 30 * s, 48 * s, ap(sm, 'semente')); ell(im, (x - 9 * s, y - 10 * s), 7 * s, 13 * s, ap(mix(sm, WHITE, .35), 'semente'))
def casq(im, k, x, y, s=1.0, a=0):
    """pedaço de casca"""
    c = FRUTAS[k][0]; o = [(-90 + 180 * t, -62 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 16)]; i = [(70 - 140 * t, -26 * math.sin(math.pi * t) + 6) for t in np.linspace(0, 1, 16)]; poly(im, xf(o + i, x, y, s, a), mix(c, WHITE, .45)); poly(im, xf(o + [(q[0] * 1.18, q[1] - 12) for q in i], x, y, s, a), c)
def semt(im, k, x, y, s=1.0, a=0): c = FRUTAS[k][2]; ell(im, (x, y), 17 * s, 29 * s, mix(c, INK, .2), a); ell(im, (x - 4 * s, y - 5 * s), 10 * s, 20 * s, mix(c, WHITE, .16), a)
def lata(im, x, y, s=1.0, ab=0.0, c=(120, 134, 152)):
    """lata de lixo (base em y); ab levanta a tampa"""
    poly(im, [(x - 104 * s, y - 230 * s), (x + 104 * s, y - 230 * s), (x + 82 * s, y), (x - 82 * s, y)], c); [line(im, (x + d * 26 * s, y - 206 * s), (x + d * 21 * s, y - 22 * s), mix(c, INK, .28), 9 * s) for d in (-2, -1, 0, 1, 2)]
    t = xf([(-118, -14), (118, -14), (100, -40), (-100, -40)], x - 112 * s * ab * .6, y - 226 * s - 40 * s * ab, s, -48 * ab); poly(im, t, mix(c, WHITE, .3)); h = xf([(0, -50)], x - 112 * s * ab * .6, y - 226 * s - 40 * s * ab, s, -48 * ab)[0]; circ(im, h, 13 * s, mix(c, WHITE, .3))
def macac(im, x, y, s=1.0, q=0.0):
    """maçã mordida: q = quanto já escureceu"""
    [circ(im, (x + d * 48 * s, y), 84 * s, RED) for d in (-1, 1)]; ell(im, (x, y + 40 * s), 88 * s, 62 * s, RED); line(im, (x, y - 56 * s), (x + 12 * s, y - 122 * s), BROWN, 14 * s); ell(im, (x + 52 * s, y - 112 * s), 44 * s, 19 * s, LEAF, -25)
    c = mix((254, 246, 214), (142, 88, 42), q); [circ(im, (x + a * s, y + b * s), r * s, c) for a, b, r in ((92, -34, 46), (112, 10, 46), (88, 48, 42), (66, 6, 40))]; [circ(im, (x + a * s, y + b * s), 7 * s, mix(c, INK, .3 * q)) for a, b in ((72, -20), (96, 26), (112, -14))] if q > .3 else None
    ell(im, (x - 72 * s, y - 30 * s), 15 * s, 28 * s, mix(RED, WHITE, .5), 25)
def olhos_(im, x, y, s, mood, t=0.0):
    bl = .12 if t % 3.1 < .13 else 1
    for d in (-1, 1): ell(im, (x + d * 24 * s, y - 6 * s), 11 * s, 15 * s * bl, INK); line(im, (x + d * 10 * s, y - (24 if mood == 'raiva' else 32) * s), (x + d * 42 * s, y - (40 if mood == 'raiva' else 32) * s), INK, 7 * s) if mood == 'raiva' else None
    arc(im, (x, y + (38 if mood == 'raiva' else 14) * s), 22 * s, 15 * s, 200 if mood == 'raiva' else 20, 340 if mood == 'raiva' else 160, INK, 7 * s)
def radical(im, x, y, s=1.0, t=0.0, calmo=0.0):
    """radical livre: um elétron sozinho em órbita; calmo=1 ganhou o par e se acalma"""
    j = (1 - calmo) * 5 * s; x += j * math.sin(t * 31); y += j * math.cos(t * 27); c = mix((240, 74, 84), (92, 200, 128), calmo)
    if calmo < .5: [line(im, (x + 92 * s * math.cos(a), y + 92 * s * math.sin(a)), (x + (112 + 9 * math.sin(t * 9 + a * 3)) * s * math.cos(a), y + (112 + 9 * math.sin(t * 9 + a * 3)) * s * math.sin(a)), ORANGE, 8 * s) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]
    ell(im, (x, y), 0, 0, c); circ(im, (x, y), 134 * s, mix(c, WHITE, .35), max(2, 4 * s)); ball(im, (x, y), 78 * s, c); olhos_(im, x, y, s, 'raiva' if calmo < .5 else 'riso', t); a = t * 2.2; p = lambda b: (x + 134 * s * math.cos(b), y + 134 * s * math.sin(b)); ball(im, p(a), 19 * s, YELLOW)
    if calmo > .05: ball(im, p(a + .32), 19 * s * calmo, YELLOW)
    elif s > .5: circ(im, p(a + .34), 17 * s, WHITE, 3)
def vizinha(im, x, y, s=1.0, t=0.0): ball(im, (x, y), 66 * s, (96, 150, 226)); olhos_(im, x, y, .85 * s, 'riso', t); circ(im, (x, y), 112 * s, (170, 200, 240), max(2, 4 * s)); [ball(im, (x + 112 * s * math.cos(t * 1.7 + e), y + 112 * s * math.sin(t * 1.7 + e)), 16 * s, YELLOW) for e in (0, .32)]
def fenol(im, x, y, s=1.0, t=0.0, h=1.0, cara_=True, c=(84, 190, 118)):
    """composto fenólico amigo: anel + OH; h = 1 ainda segura o hidrogênio"""
    p = [(x + 88 * s * math.cos(a), y + 88 * s * math.sin(a)) for a in np.linspace(math.pi / 6, math.pi * 13 / 6, 7)[:-1]]; poly(im, p, mix(c, INK, .3)); poly(im, p, mix(c, WHITE, .2), 13 * s); circ(im, (x, y), 58 * s, mix(c, WHITE, .3), 6 * s)
    if cara_: olhos_(im, x, y, .9 * s, 'riso', t)
    o = (x + 168 * s, y - 58 * s); rod(im, (x + 78 * s, y - 44 * s), o, 15 * s, SILVER); ball(im, o, 32 * s, RED); T(im, 'O', *o, int(34 * s), WHITE, 'bold')
    if h > .02: hh = (o[0] + 62 * s, o[1] - 26 * s); ball(im, hh, 25 * s * h, WHITE); T(im, 'H', *hh, int(30 * s), INK, 'bold', h)
def hidro(im, x, y, s=1.0): ball(im, (x, y), 25 * s, WHITE); T(im, 'H', x, y, int(30 * s), INK, 'bold')
ROXO, AMAR = (128, 58, 196), (244, 216, 96)
def tubo(im, x, y, s=1.0, q=0.0, t=0.0, n=.72, c=None):
    """tubo de ensaio (fundo em y); q = 0 roxo (DPPH) a 1 amarelado"""
    c = c or mix(ROXO, AMAR, q); w, h = 44 * s, 330 * s; rrect(im, x - w, y - h, x + w, y, w, mix(BG, WHITE, .16)); y0 = y - h * n; rrect(im, x - w + 7 * s, y0, x + w - 7 * s, y - 7 * s, w - 7 * s, c); rrect(im, x - w + 7 * s, y0, x + w - 7 * s, y0 + 40 * s, 2, c); ell(im, (x, y0), w - 7 * s, 9 * s, mix(c, WHITE, .35))
    [circ(im, (x + 22 * s * math.sin(k * 2.4 + t), y - (.08 + .56 * ((t * .35 + k / 6) % 1)) * h * n / .72), (4 + k % 3 * 2) * s, mix(c, WHITE, .5)) for k in range(6)]; rrect(im, x - w, y - h, x + w, y, w, (224, 234, 250), max(3, 6 * s)); rrect(im, x - w - 12 * s, y - h - 12 * s, x + w + 12 * s, y - h + 12 * s, 10 * s, (224, 234, 250)); line(im, (x - 26 * s, y - h * .8), (x - 26 * s, y - h * .35), WHITE, 6 * s)
def lab(im, y=790):
    """laboratório: parede, prateleira com vidros e bancada"""
    im[:] = _lab(y)
@lru_cache(4)
def _lab(y):
    im = grad_((58, 40, 92), (104, 72, 116)); r = np.random.RandomState(3); rrect(im, 0, 232, W, 246, 2, (92, 68, 118)); CC = ((84, 190, 118), (246, 190, 40), (236, 110, 80), (96, 170, 226), (190, 130, 226))
    for k in range(15): x = 70 + k * 128; h = r.randint(56, 100); c = mix(CC[k % 5], (72, 50, 100), .82); rrect(im, x - 28, 232 - h, x + 28, 232, 9, c); rrect(im, x - 13, 232 - h - 22, x + 13, 232 - h, 4, (92, 70, 118))
    cv2.rectangle(im, (0, y), (W, H), (214, 200, 214), -1); cv2.rectangle(im, (0, y), (W, y + 16), (244, 236, 244), -1); return im
def coador(im, x, y, s=1.0, t=0.0, c=(150, 176, 70), q=1.0):
    """coador de pano sobre um copo de vidro (base em y)"""
    poly(im, [(x - 64 * s, y - 130 * s), (x + 64 * s, y - 130 * s), (x + 54 * s, y), (x - 54 * s, y)], mix(BG, WHITE, .25)); n = 100 * q; poly(im, [(x - (55 + 8 * n / 130) * s, y - n * s), (x + (55 + 8 * n / 130) * s, y - n * s), (x + 50 * s, y - 6 * s), (x - 50 * s, y - 6 * s)], c); pline(im, [(x - 66 * s, y - 132 * s), (x - 54 * s, y), (x + 54 * s, y), (x + 66 * s, y - 132 * s)], (224, 234, 250), 7 * s)
    poly(im, [(x - 110 * s, y - 330 * s), (x + 110 * s, y - 330 * s), (x + 12 * s, y - 160 * s), (x - 12 * s, y - 160 * s)], (246, 236, 214)); ell(im, (x, y - 330 * s), 110 * s, 24 * s, mix(c, INK, .25)); arc(im, (x, y - 330 * s), 112 * s, 25 * s, 0, 360, BROWN, 9 * s); [circ(im, (x, y - (158 - 60 * ((t * 1.6 + k / 3) % 1)) * s), 8 * s, c) for k in range(3)]
def pote(im, x, y, s=1.0, c=(150, 176, 70), t=0.0, frio=0.0):
    """pote com extrato em pó"""
    rrect(im, x - 90 * s, y - 210 * s, x + 90 * s, y, 24 * s, mix(BG, WHITE, .22)); poly(im, [(x - 82 * s, y - 8 * s), (x + 82 * s, y - 8 * s), (x + 82 * s, y - 72 * s), (x + 30 * s, y - 104 * s), (x - 24 * s, y - 92 * s), (x - 82 * s, y - 62 * s)], c); [circ(im, (x + 70 * s * math.sin(k * 2.1), y - (20 + (k * 13) % 54) * s), 5 * s, mix(c, WHITE, .45)) for k in range(14)]; rrect(im, x - 90 * s, y - 210 * s, x + 90 * s, y, 24 * s, (224, 234, 250), 6 * s); rrect(im, x - 98 * s, y - 246 * s, x + 98 * s, y - 206 * s, 9 * s, (178, 124, 72))
    if frio > .02: [T(im, '*', x + (150 + 14 * math.sin(t + k)) * s * math.cos(k * 1.05), y - 120 * s + 150 * s * math.sin(k * 1.05), int(70 * s), (190, 226, 250), 'bold', frio) for k in range(6)]
def prato(im, x, y, s=1.0, t=0.0):
    """arroz com pequi"""
    ell(im, (x, y), 200 * s, 56 * s, WHITE); ell(im, (x, y - 8 * s), 158 * s, 40 * s, SILVER); [ell(im, (x + 120 * s * math.sin(k * 2.4) * (1 - (k % 5) * .15), y - (24 + (k % 5) * 14) * s), 34 * s, 20 * s, (252, 226, 120) if k % 2 else (250, 236, 170)) for k in range(24)]; [ell(im, (x + a * s, y - b * s), 28 * s, 23 * s, (246, 180, 30)) for a, b in ((-62, 66), (12, 92), (74, 60))]; [pline(im, [(x + a * s + 13 * s * math.sin(j * .9 + t * 3), y - (130 + 13 * j) * s) for j in range(8)], (236, 226, 240), 7 * s) for a in (-60, 0, 60)]
def balancaf(im, x, y, s=1.0, a=0.0, fl=None, fr=None):
    """balança de dois pratos: fl/fr desenham sobre cada prato (v, x, y)"""
    rrect(im, x - 80 * s, y - 16 * s, x + 80 * s, y, 6, SILVER); rrect(im, x - 9 * s, y - 300 * s, x + 9 * s, y, 3, SILVER); L, R = xf([(-210, 0), (210, 0)], x, y - 300 * s, s, a); line(im, L, R, GOLD, 15 * s); circ(im, (x, y - 300 * s), 17 * s, GOLD)
    for p, f in ((L, fl), (R, fr)): b = (p[0], p[1] + 150 * s); [line(im, p, (b[0] + e * 88 * s, b[1]), GOLD, 4 * s) for e in (-1, 1)]; f(im, *b) if f else None; poly(im, [(b[0] - 100 * s, b[1]), (b[0] + 100 * s, b[1]), (b[0] + 60 * s, b[1] + 30 * s), (b[0] - 60 * s, b[1] + 30 * s)], GOLD)
def jaleco(im, x, y, s=1.0, t=0.0, sk=SKINS[1], cab='coque', hc=(36, 26, 28), mood='riso'):
    """pesquisadora genérica de jaleco e óculos de proteção (busto)"""
    cara(im, x, y, s, (244, 246, 250), sk, cab, mood, t, None, hc); hy = y - 92 * s + 3 * s * math.sin(t * 2.2); [circ(im, (x + d * 29 * s, hy - 4 * s), 25 * s, CYAN, max(2, 6 * s)) for d in (-1, 1)]; line(im, (x - 5 * s, hy - 4 * s), (x + 5 * s, hy - 4 * s), CYAN, 6 * s)
def muda(im, x, y, s=1.0, q=1.0, t=0.0): h = 130 * s * q; line(im, (x, y), (x + 4 * math.sin(t), y - h), LEAF, 10 * s); [ell(im, (x + d * 30 * s * q, y - h * f), 32 * s * q, 14 * s * q, mix(LEAF, WHITE, .15), -d * 28) for d, f in ((1, .55), (-1, .75), (1, .98))] if q > .1 else None
def soja_(im, x0, x1, y, s=1.0, t=0.0): [(line(im, (x, y), (x, y - 42 * s), (92, 130, 50), 6 * s), [circ(im, (x + d * 13 * s, y - h * s), 13 * s, (120, 172, 62)) for d, h in ((-1, 28), (1, 34), (0, 50))]) for x in np.arange(x0, x1, 46 * s)]
# ---------- direitos fundamentais: chaves, casa, juiz, mensagens (Constituição, art. 5º) ----------
def chave(im, x, y, s=1.0, c=GOLD, a=0, tx=None, tc=INK):
    """chave antiga com texto (número romano) na cabeça; origem no centro da cabeça, ponta para baixo quando a=0"""
    d = mix(c, INK, .32); f = lambda p: xf(p, x, y, s, a); poly(im, f([(-15, 60), (15, 60), (15, 270), (-15, 270)]), d); poly(im, f([(-9, 60), (15, 60), (15, 270), (-9, 270)]), c); [poly(im, f([(12, b), (12 + w, b), (12 + w, b + 26), (12, b + 26)]), c) for b, w in ((186, 40), (230, 56))]; poly(im, f([(-24, 74), (24, 74), (24, 92), (-24, 92)]), d)
    circ(im, (x, y), 76 * s, d); circ(im, (x, y), 68 * s, c); circ(im, (x, y), 50 * s, mix(c, WHITE, .72)); T(im, tx, x, y, int((62 if len(tx) < 3 else 48 if len(tx) < 4 else 38) * s), tc, 'anton') if tx and s > .12 else None
def molho(im, x, y, s=1.0, n=6, t=0.0, cs=None):
    """argola com seis chaves; as n primeiras estão acesas"""
    cs = cs or [RED, YELLOW, CYAN, LILAC, ORANGE, GREEN]; circ(im, (x, y), 96 * s, SILVER, 13 * s)
    for k in range(6): a = 62 - 24.8 * k + 3.5 * math.sin(t * 2 + k); r = math.radians(a + 90); chave(im, x + 150 * s * math.cos(r), y + 150 * s * math.sin(r), .62 * s, cs[k] if k < n else (92, 106, 126), a, str(k + 1) if k < n else None)
def cf88(im, x, y, s=1.0, a=0.0):
    """livro da Constituição (capa genérica)"""
    rrect(im, x - 170 * s, y - 226 * s, x + 178 * s, y + 234 * s, 10 * s, (246, 240, 222)); rrect(im, x - 180 * s, y - 236 * s, x + 168 * s, y + 224 * s, 12 * s, (20, 104, 78)); rrect(im, x - 180 * s, y - 236 * s, x - 142 * s, y + 224 * s, 6 * s, (12, 74, 56)); rrect(im, x - 118 * s, y - 206 * s, x + 144 * s, y + 194 * s, 6 * s, GOLD, max(2, 5 * s)); T(im, 'CONSTITUIÇÃO', x + 13 * s, y - 120 * s, int(50 * s), GOLD, 'anton', maxw=int(236 * s)); T(im, 'BRASIL', x + 13 * s, y - 62 * s, int(34 * s), WHITE, 'bold'); T(im, '1988', x + 13 * s, y + 98 * s, int(100 * s), GOLD, 'anton'); scale_(im, x + 13 * s, y + 36 * s, .22 * s)
def policia_(im, x, y, s=1.0, t=0.0, sk=SKINS[4]):
    """agente de polícia genérico, sem símbolo de corporação (busto)"""
    cara(im, x, y, s, (44, 62, 104), sk, 'curto', 'neutro', t); hy = y - 92 * s + 3 * s * math.sin(t * 2.2); poly(im, [(x - 82 * s, hy - 52 * s), (x + 82 * s, hy - 52 * s), (x + 96 * s, hy - 110 * s), (x, hy - 138 * s), (x - 96 * s, hy - 110 * s)], (34, 48, 84)); ell(im, (x, hy - 48 * s), 90 * s, 16 * s, (20, 28, 50)); circ(im, (x, hy - 92 * s), 15 * s, GOLD); poly(im, xf([(-20, -24), (20, -24), (20, 6), (0, 26), (-20, 6)], x - 66 * s, y + 92 * s, s, 0), GOLD)
def juiza_(im, x, y, s=1.0, t=0.0): cara(im, x, y, s, (34, 34, 46), SKINS[0], 'cacho', 'neutro', t, gola=False); poly(im, [(x - 40 * s, y + 8 * s), (x + 40 * s, y + 8 * s), (x + 22 * s, y + 110 * s), (x - 22 * s, y + 110 * s)], WHITE); [line(im, (x, y + (24 + 20 * k) * s), (x, y + (32 + 20 * k) * s), SILVER, 26 * s) for k in range(4)]
def oculto(im, x, y, s=1.0, t=0.0):
    """perfil anônimo: capuz sem rosto"""
    c = (70, 78, 104); poly(im, [(x + 150 * s * math.cos(a), y + 40 * s + 200 * s * math.sin(a) * (1 if math.sin(a) < 0 else .9)) for a in np.linspace(math.pi, 2 * math.pi, 30)] + [(x + 176 * s, y + 190 * s), (x - 176 * s, y + 190 * s)], c); ell(im, (x, y - 24 * s), 82 * s, 98 * s, (18, 22, 36)); T(im, '?', x, y - 20 * s + 5 * s * math.sin(t * 2), int(130 * s), (150, 164, 196), 'anton')
def balfala(im, x, y, w, h, tx, c=WHITE, tc=INK, lado=-1, size=48, q=1.0):
    if q <= .02: return
    def f(v): rrect(v, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 30, c); poly(v, [(x + lado * w * .18, y + h / 2 - 4), (x + lado * w * .36, y + h / 2 - 4), (x + lado * w * .42, y + h / 2 + 46)], c); T(v, tx, x, y, size, tc, 'bold', maxw=int(w - 44))
    layer(im, q, f)
def envel(im, x, y, s=1.0, c=(250, 240, 214), lacre=True): rrect(im, x - 150 * s, y - 96 * s, x + 150 * s, y + 96 * s, 8 * s, c); pline(im, [(x - 146 * s, y - 90 * s), (x, y + 22 * s), (x + 146 * s, y - 90 * s)], mix(c, INK, .35), 8 * s); (circ(im, (x, y + 14 * s), 30 * s, RED), circ(im, (x, y + 14 * s), 19 * s, mix(RED, INK, .25))) if lacre else None
def telef(im, x, y, s=1.0, a=-20): f = lambda p: xf(p, x, y, s, a); pline(im, f([(130 * math.cos(b), 40 + 96 * math.sin(b)) for b in np.linspace(math.pi * 1.06, math.pi * 1.94, 20)]), (232, 96, 84), 46 * s); [poly(im, f([(d * 160 - 44, 6), (d * 160 + 44, 6), (d * 160 + 40, 66), (d * 160 - 40, 66)]), (232, 96, 84)) for d in (-.8, .8)]
def telegr(im, x, y, s=1.0, t=0.0):
    """aparelho de telégrafo"""
    rrect(im, x - 150 * s, y - 34 * s, x + 150 * s, y, 8 * s, (120, 76, 46)); d = 9 * s * (math.sin(t * 9) > .2); line(im, (x - 100 * s, y - 70 * s), (x + 110 * s, y - 74 * s + d), GOLD, 15 * s); circ(im, (x + 112 * s, y - 86 * s + d), 24 * s, INK); [rrect(im, x + a * s, y - 80 * s, x + (a + 24) * s, y - 32 * s, 2, SILVER) for a in (-86, 20)]; T(im, '·  –  ·  ·', x, y - 140 * s, int(60 * s), YELLOW, 'bold')
def dadosz(im, x, y, s=1.0, t=0.0): rrect(im, x - 140 * s, y - 100 * s, x + 140 * s, y + 80 * s, 12 * s, (40, 54, 84)); rrect(im, x - 124 * s, y - 86 * s, x + 124 * s, y + 64 * s, 4, (12, 26, 40)); [T(im, ''.join('01'[int((k * 7 + j * 3 + int(t * 3)) % 5 > 2)] for j in range(9)), x, y + (-64 + 32 * k) * s, int(30 * s), GREEN, 'bold') for k in range(4)]; poly(im, [(x - 180 * s, y + 104 * s), (x + 180 * s, y + 104 * s), (x + 146 * s, y + 80 * s), (x - 146 * s, y + 80 * s)], SILVER)
def grades(im, x0, y0, x1, y1, n=8, c=(110, 120, 140)): [line(im, (lerp(x0, x1, k / (n - 1)), y0), (lerp(x0, x1, k / (n - 1)), y1), c, 14) for k in range(n)]; [line(im, (x0, y), (x1, y), c, 14) for y in (y0, y1)]
def casag(im, x, y, s=1.0, luz=True, ab=0.0, c=(238, 206, 150)):
    """casa grande com porta que abre (base em y)"""
    rrect(im, x - 250 * s, y - 250 * s, x + 250 * s, y, 4, c); poly(im, [(x - 296 * s, y - 244 * s), (x + 296 * s, y - 244 * s), (x, y - 430 * s)], (164, 70, 56)); w = (255, 226, 130) if luz else (60, 84, 116); [(rrect(im, x + d * 160 * s - 52 * s, y - 190 * s, x + d * 160 * s + 52 * s, y - 96 * s, 4, w), line(im, (x + d * 160 * s, y - 190 * s), (x + d * 160 * s, y - 96 * s), WHITE, 6 * s), line(im, (x + d * 160 * s - 52 * s, y - 143 * s), (x + d * 160 * s + 52 * s, y - 143 * s), WHITE, 6 * s)) for d in (-1, 1)]
    rrect(im, x - 58 * s, y - 200 * s, x + 58 * s, y, 3, (255, 236, 170) if ab > .1 else (92, 50, 40)); poly(im, [(x - 52 * s, y - 194 * s), (x + (52 - 78 * ab) * s, y - (194 + 14 * ab) * s), (x + (52 - 78 * ab) * s, y + 12 * ab * s), (x - 52 * s, y)], (128, 72, 50)); circ(im, (x + (36 - 74 * ab) * s, y - 94 * s), 8 * s, GOLD)
def plenario(im, y=640, t=0.0, n=20, rows=4):
    """plenário genérico em arquibancada"""
    for r in range(rows):
        yy = y + r * 62; rrect(im, 100, yy + 26, 1820, yy + 62, 4, mix((120, 82, 56), INK, .06 * (r % 2)))
        for k in range(n): x = 140 + 1640 * (k + .5 * (r % 2)) / n; i = (k * 7 + r * 3); circ(im, (x, yy - 18 + 3 * math.sin(t * 2 + i)), 19, SKINS[i % 5]); rrect(im, x - 26, yy + 2, x + 26, yy + 40, 14, ((52, 66, 104), (92, 98, 116), (120, 50, 60), (44, 92, 96), (84, 62, 110))[i % 5])

# ---------- o bioma no hospital: exames, raiz invertida, água no subsolo (O Cerrado está morrendo, Darcy 21) ----------
def batim(im, x0, x1, y, t, c=GREEN, amp=1.0, vivo=1.0, th=8):
    """traçado de batimentos que corre na tela; vivo 0 = linha reta"""
    P_ = []; w = x1 - x0
    for x in np.arange(x0, x1, 6):
        f = ((x - x0) / 230 - t * .55) % 1; h = 0
        if .42 < f < .47: h = -30 * (f - .42) / .05
        elif .47 <= f < .52: h = lerp(-30, 110, (f - .47) / .05)
        elif .52 <= f < .58: h = lerp(110, -46, (f - .52) / .06)
        elif .58 <= f < .63: h = lerp(-46, 0, (f - .58) / .05)
        P_.append((x, y - h * amp * vivo))
    pline(im, P_, c, th); circ(im, P_[-1], th * 1.3, WHITE)
def monitz(im, x, y, w, h, t, c=GREEN, vivo=1.0, tx='', num=None): rrect(im, x - w / 2 - 14, y - h / 2 - 14, x + w / 2 + 14, y + h / 2 + 14, 18, (196, 206, 214)); rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 8, (8, 26, 24)); batim(im, x - w / 2 + 14, x + w / 2 - (120 if num else 14), y + h * .10, t, c, h / 330, vivo, 6); T(im, tx, x - w / 2 + 22, y - h / 2 + 30, 30, c, 'bold', 1, 'lc') if tx else None; T(im, num, x + w / 2 - 62, y + 6, 66, c, 'anton', 1, maxw=104) if num else None
def leito(im, x, y, s=1.0, t=0.0, vivo=1.0):
    """o paciente é uma paisagem do Cerrado deitada na maca, sob o lençol (base das rodas em y)"""
    M = (190, 200, 210); [(circ(im, (x + d * 290 * s, y - 18 * s), 20 * s, INK), circ(im, (x + d * 290 * s, y - 18 * s), 8 * s, M), line(im, (x + d * 290 * s, y - 36 * s), (x + d * 250 * s, y - 128 * s), M, 13 * s)) for d in (-1, 1)]; rrect(im, x - 360 * s, y - 150 * s, x + 360 * s, y - 118 * s, 10 * s, M); rrect(im, x - 372 * s, y - 280 * s, x - 350 * s, y - 118 * s, 8 * s, M); rrect(im, x - 340 * s, y - 188 * s, x + 340 * s, y - 148 * s, 14 * s, WHITE); b = 5 * s * math.sin(t * 2.2)
    P_ = [(x - 220 * s, y - 180 * s)] + [(x + (-220 + 540 * q) * s, y - (184 + 92 * math.sin(math.pi * q) ** .7) * s - b * math.sin(math.pi * q)) for q in np.linspace(0, 1, 30)] + [(x + 320 * s, y - 180 * s)]; [torta(im, x + dx * s, y - (dy * s) - b, z * s, mix((96, 128, 54), (170, 130, 70), 1 - vivo)) for dx, dy, z in ((-110, 236, .62), (20, 268, .8), (160, 256, .66))]; poly(im, P_, (168, 118, 66)); poly(im, [(p[0], p[1] + 34 * s) if 0 < i < 31 else p for i, p in enumerate(P_)], (150, 206, 214)); rrect(im, x - 336 * s, y - 232 * s, x - 214 * s, y - 178 * s, 24 * s, (240, 246, 250)); [line(im, (x + a * s, y - (206 + 34 * (1 - abs(a - 50) / 270)) * s), (x + a * s, y - 184 * s), (124, 184, 194), 5 * s) for a in (-120, -20, 80, 180, 260)]
def pront(im, x, y, s=1.0, tit='PRONTUÁRIO', q=1.0):
    """prancheta de hospital"""
    rrect(im, x - 200 * s, y - 260 * s, x + 200 * s, y + 270 * s, 16 * s, (150, 100, 60)); rrect(im, x - 176 * s, y - 222 * s, x + 176 * s, y + 246 * s, 4, (252, 250, 244)); rrect(im, x - 64 * s, y - 284 * s, x + 64 * s, y - 226 * s, 12 * s, (150, 160, 172)); circ(im, (x, y - 268 * s), 11 * s, (70, 80, 92)); T(im, tit, x, y - 172 * s, int(46 * s), RED, 'anton', maxw=int(320 * s)); [(rrect(im, x - 146 * s, y + (-116 + 58 * k) * s, x - 118 * s, y + (-88 + 58 * k) * s, 4, (120, 130, 140), 4 * s), line(im, (x - 98 * s, y + (-102 + 58 * k) * s), (x + (146 - 46 * (k % 3)) * s, y + (-102 + 58 * k) * s), (170, 176, 184), 10 * s), pline(im, [(x - 142 * s, y + (-104 + 58 * k) * s), (x - 134 * s, y + (-94 + 58 * k) * s), (x - 114 * s, y + (-120 + 58 * k) * s)], GREEN, 8 * s) if q * 6 > k else None) for k in range(6)]
def esteto(im, x, y, s=1.0, c=(60, 90, 110)): pline(im, [(x - 60 * s, y - 190 * s), (x - 56 * s, y - 80 * s), (x, y - 30 * s), (x + 56 * s, y - 80 * s), (x + 60 * s, y - 190 * s)], c, 13 * s); pline(im, [(x, y - 30 * s), (x + 4 * s, y + 70 * s), (x + 60 * s, y + 120 * s), (x + 118 * s, y + 80 * s), (x + 116 * s, y + 20 * s)], c, 13 * s); circ(im, (x + 116 * s, y + 2 * s), 36 * s, SILVER); circ(im, (x + 116 * s, y + 2 * s), 22 * s, WHITE)
def raizes_(im, x, y, h, s=1.0, c=(150, 104, 66), q=1.0, sd=0):
    """raiz funda e ramificada; h = profundidade"""
    r = np.random.RandomState(sd); n = 16; P_ = [(x + 15 * s * math.sin(k * 1.1 + sd), y + h * q * k / n) for k in range(n + 1)]
    for k in range(n): line(im, P_[k], P_[k + 1], c, max(3, (24 - 20 * k / n) * s))
    for k in range(1, n):
        d = 1 if k % 2 else -1; L_ = (110 - 4 * k) * s * r.uniform(.7, 1.15) * min(1, q * 1.4); a = P_[k]; m = (a[0] + d * L_ * .55, a[1] + 26 * s); line(im, a, m, c, max(2, (10 - .4 * k) * s)); line(im, m, (a[0] + d * L_, a[1] + 74 * s), c, max(2, 6 * s)); line(im, m, (a[0] + d * L_ * .95, a[1] + 16 * s), c, max(2, 5 * s))
def solo_(im, y=430, t=0.0, agua=.7, chuva=0.0, mata=True, seco=False, escorre=0.0, rio=1.0):
    """corte do chão: vegetação com raiz funda, solo, aquífero e nascente que vira rio à direita"""
    im[:] = grad_(*(((150, 176, 190), (206, 216, 214)) if chuva > .1 else ((120, 186, 226), (240, 226, 190)))); E_ = (186, 118, 72); poly(im, [(0, y), (1380, y), (1520, y + 60), (1600, y + 170), (W, y + 180), (W, H), (0, H)], E_); [poly(im, [(0, y + a), (1500, y + a), (1500, y + a + 12), (0, y + a + 12)], mix(E_, INK, .13)) for a in (120, 230)]; r = np.random.RandomState(4); [ell(im, (r.randint(20, 1480), y + r.randint(40, 250)), r.randint(8, 22), r.randint(6, 14), mix(E_, INK, .2)) for _ in range(34)]
    ya = 850 - 170 * agua; poly(im, [(0, ya)] + [(x, ya + 7 * math.sin(x * .02 + t * 2)) for x in range(0, 1520, 40)] + [(1590, ya + 10), (1590, H), (0, H)], (52, 140, 196)); [circ(im, (r.randint(0, 1560), r.randint(int(ya) + 24, 1060)), r.randint(9, 20), (92, 176, 220)) for _ in range(30)]
    if rio > .04: poly(im, [(1596, y + 196 - 24 * rio)] + [(x, y + 196 - 24 * rio + 5 * math.sin(x * .05 + t * 4)) for x in range(1600, W + 30, 20)] + [(W, y + 196 + 60 * rio), (1610, y + 196 + 40 * rio)], (60, 160, 216))
    if mata: [(raizes_(im, x, y, h, .8, sd=k), torta(im, x, y + 6, sz, (104, 146, 62))) for k, (x, sz, h) in enumerate(((210, 1.1, 330), (560, 1.3, 390), (930, 1.05, 350), (1250, 1.2, 370)))]
    else: [tocoz(im, x, y + 4, .7) for x in (260, 640, 1000, 1290)]
    if chuva > .02: rain(im, t, 0, 0, 1900, y + 20, int(90 * chuva)); [line(im, (150 + 130 * k, y + 20 + 250 * ((t * .5 + k * .37) % 1)), (150 + 130 * k, y + 56 + 250 * ((t * .5 + k * .37) % 1)), (120, 206, 246), 8) for k in range(10)] if escorre < .5 else [arrow(im, (200 + 330 * k + 60 * ((t * .8) % 1), y - 26), (400 + 330 * k + 60 * ((t * .8) % 1), y - 26), (70, 160, 220), 13, 34) for k in range(4)]
def soloz(im, x0, y0, x1, y1, fn, a=1.0):
    """janela: desenha uma cena de tela cheia dentro de um retângulo"""
    t = np.zeros((H, W, 3), np.uint8); fn(t); x0, y0, x1, y1 = map(int, (x0, y0, x1, y1)); w, h = x1 - x0, y1 - y0; k = max(w / W, h / H); z = cv2.resize(t, (int(W * k) + 1, int(H * k) + 1), interpolation=cv2.INTER_AREA); oy, ox = (z.shape[0] - h) // 2, (z.shape[1] - w) // 2; im[y0:y1, x0:x1] = cv2.addWeighted(z[oy:oy + h, ox:ox + w], a, im[y0:y1, x0:x1], 1 - a, 0)
def brmap(im, cx, cy, s, on=1.0, t=0.0): biomz(im, cx, cy, s, None if on < .5 else ('cer',), {'cer': (246, 176, 60)}) if False else None
def usinah(im, x, y, s=1.0, t=0.0, q=1.0): poly(im, [(x - 170 * s, y), (x - 110 * s, y - 230 * s), (x + 110 * s, y - 230 * s), (x + 170 * s, y)], (176, 186, 194)); [rrect(im, x + (d - 24) * s, y - 190 * s, x + (d + 24) * s, y, 4, mix((90, 180, 226), WHITE, .3 * (k % 2)) if q > .3 else (120, 128, 134)) for k, d in enumerate((-64, 0, 64))]; [line(im, (x + (d + 14 * math.sin(k * 3)) * s, y - 180 * s + ((t * 190 + k * 47) % 170) * s), (x + (d + 14 * math.sin(k * 3)) * s, y - 160 * s + ((t * 190 + k * 47) % 170) * s), WHITE, 4 * s) for d in (-64, 0, 64) for k in range(3)] if q > .3 else None; rrect(im, x - 124 * s, y - 252 * s, x + 124 * s, y - 226 * s, 4, (140, 150, 160))
def pilula(im, x, y, s=1.0, a=30, c=GREEN): f = lambda p: xf(p, x, y, s, a); L_ = [(-60 + 38 * math.cos(b), 38 * math.sin(b)) for b in np.linspace(math.pi / 2, math.pi * 1.5, 16)]; poly(im, f(L_ + [(0, -38), (0, 38)]), WHITE); poly(im, f([(60 + 38 * math.cos(b), 38 * math.sin(b)) for b in np.linspace(-math.pi / 2, math.pi / 2, 16)] + [(0, 38), (0, -38)]), c); line(im, *f([(-50, -18), (40, -18)]), mix(c, WHITE, .6), 7 * s)

# ---------- epopeia de barro: tabuinhas cuneiformes, Uruk, Gilgamesh, Enkidu, monstros e dilúvio
LAPIS = (40, 74, 170); BARRO = (200, 148, 98); CEDRO = (36, 92, 70)
def cunha(im, x, y, s=1.0, a=0, c=(120, 78, 46)): poly(im, xf([(-13, -12), (13, -12), (3, 10), (3, 46), (-3, 46), (-3, 10)], x, y, s, a), c)
def tabz(im, x, y, w, h, q=1.0, c=BARRO, sd=0, fn=None, racha=False):
    """tabuinha de argila (centro x, y); q = quanto do texto em cunhas já foi escrito (marcas abstratas, não é texto real)"""
    r_ = min(w, h) * .16; rrect(im, x - w / 2 + 8, y - h / 2 + 12, x + w / 2 + 8, y + h / 2 + 12, r_, mix(c, INK, .55)); rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, r_, c); rrect(im, x - w / 2 + 10, y - h / 2 + 10, x + w / 2 - 10, y + h / 2 - 10, r_ * .8, mix(c, WHITE, .14)); r = np.random.RandomState(sd)
    if fn: fn(im); return
    k = max(.35, min(w, h) / 420); dy = 52 * k; n = int((h - 60 * k) / dy); m = int((w - 60 * k) / (30 * k)); tot = n * m
    for j in range(n):
        line(im, (x - w / 2 + 24 * k, y - h / 2 + 32 * k + dy * j), (x + w / 2 - 24 * k, y - h / 2 + 32 * k + dy * j), mix(c, INK, .16), 2)
        for i in range(m):
            a, z = r.choice((0, 0, -90, -45, 0)), r.uniform(.5, .8)
            if j * m + i < q * tot and r.uniform() < .84: cunha(im, x - w / 2 + (44 + 30 * i) * k, y - h / 2 + (46 + dy / k * j) * k, z * k, a, mix(c, INK, .5))
    if racha: pline(im, [(x - w * .2, y - h / 2), (x - w * .08, y - h * .2), (x - w * .2, y), (x + w * .02, y + h * .2), (x - w * .06, y + h / 2)], mix(c, INK, .6), 6)
def junco(im, x, y, s=1.0, a=30): f = lambda p: xf(p, x, y, s, a); poly(im, f([(-9, 0), (9, 0), (14, -260), (-14, -260)]), (214, 190, 110)); poly(im, f([(-9, 0), (9, 0), (0, 12)]), (150, 120, 60)); [line(im, *f([(-13, -b), (13, -b)]), (160, 134, 70), 4 * s) for b in (90, 180)]
def zigu(im, x, y, s=1.0, c=BARRO):
    """zigurate: templo em degraus"""
    for k, (w, h0) in enumerate(((330, 0), (250, 110), (170, 206), (96, 290))):
        h = (110, 96, 84, 76)[k]; poly(im, [(x - w * s, y - h0 * s), (x - (w - 22) * s, y - (h0 + h) * s), (x + (w - 22) * s, y - (h0 + h) * s), (x + w * s, y - h0 * s)], mix(c, INK, .06 * (3 - k))); [line(im, (x + a * s, y - h0 * s), (x + a * .97 * s, y - (h0 + h - 12) * s), mix(c, INK, .22), 7 * s) for a in range(-int(w) + 40, int(w) - 20, 52)]; rrect(im, x - (w - 20) * s, y - (h0 + h) * s, x + (w - 20) * s, y - (h0 + h - 11) * s, 2, mix(c, WHITE, .25))
    rrect(im, x - 26 * s, y - 356 * s, x + 26 * s, y - 296 * s, 4, LAPIS); poly(im, [(x - 34 * s, y), (x - 22 * s, y - 290 * s), (x + 22 * s, y - 290 * s), (x + 34 * s, y)], mix(c, WHITE, .3)); [line(im, (x - (34 - .04 * b) * s, y - b * s), (x + (34 - .04 * b) * s, y - b * s), mix(c, INK, .2), 3 * s) for b in range(14, 288, 18)]
def muralha(im, y=820, h=230, c=BARRO, x0=-40, x1=1960, porta=960, q=1.0):
    """muralha com torres e porta azul; q = quanto já subiu"""
    h = h * q; bgfill_(im, c, y - h, y, x0, x1) if h > 2 else None; [line(im, (x0, y - b), (x1, y - b), mix(c, INK, .13), 3) for b in range(24, int(h), 26)]; r = np.random.RandomState(3); [line(im, (x, y - 26 * j), (x, y - 26 * j - 24), mix(c, INK, .13), 3) for j in range(int(h / 26)) for x in range(int(x0) + 30 * (j % 2), int(x1), 62)]
    if q < .97: return
    [poly(im, [(x - 26, y - h), (x - 26, y - h - 18), (x - 13, y - h - 18), (x - 13, y - h - 36), (x + 13, y - h - 36), (x + 13, y - h - 18), (x + 26, y - h - 18), (x + 26, y - h)], c) for x in range(int(x0) + 30, int(x1), 74)]
    for x in range(int(x0) + 160, int(x1), 420):
        if porta is None or abs(x - porta) > 210: rrect(im, x - 62, y - h - 74, x + 62, y, 3, mix(c, WHITE, .12)); [rrect(im, x + d - 16, y - h - 104, x + d + 16, y - h - 72, 2, mix(c, WHITE, .12)) for d in (-46, 0, 46)]; [rrect(im, x + d - 7, y - h * .7, x + d + 7, y - h * .45, 6, mix(c, INK, .5)) for d in (-26, 26)]
    if porta is not None: rrect(im, porta - 170, y - h - 110, porta + 170, y, 4, LAPIS); [rrect(im, porta + d - 24, y - h - 146, porta + d + 24, y - h - 106, 2, LAPIS) for d in (-140, -47, 47, 140)]; [bgfill_(im, GOLD, y - h - b, y - h - b + 9, porta - 170, porta + 170) for b in (96, 40)]; circ(im, (porta, y - 150), 78, INK); bgfill_(im, INK, y - 150, y, porta - 78, porta + 78); arc(im, (porta, y - 150), 84, 84, 180, 360, GOLD, 12); [estr(im, porta + d, y - e, 24, GOLD) for d, e in ((-126, 60), (126, 60), (-126, 150), (126, 150), (-126, 240), (126, 240))]
@lru_cache(6)
def _uruk(k):
    im = grad_(*[((250, 190, 120), (246, 226, 180)), ((60, 40, 96), (236, 130, 74)), ((8, 14, 44), (44, 54, 112)), ((92, 170, 214), (232, 224, 190))][k]); c = [BARRO, (168, 104, 80), (74, 72, 112), (210, 164, 112)][k]
    if k == 2: r = np.random.RandomState(4); [circ(im, (r.uniform(0, W), r.uniform(0, 480)), r.uniform(1.5, 4), (220, 226, 250)) for _ in range(110)]; circ(im, (1800, 180), 56, (236, 236, 220)); circ(im, (1776, 170), 51, (12, 19, 54))
    else: circ(im, (1800, 200), 66, (255, 236, 170))
    zigu(im, 1180, 640, .95, mix(c, WHITE, .1)); [rrect(im, x, 600 - h, x + w, 700, 3, mix(c, INK, .05 + .07 * (j % 3))) or [rrect(im, x + a, 600 - h + 30, x + a + 14, 600 - h + 56, 2, mix(c, INK, .5)) for a in range(18, w - 20, 40)] for j, (x, w, h) in enumerate(((30, 150, 60), (170, 120, 130), (300, 160, 80), (480, 130, 150), (600, 150, 70), (1540, 140, 90), (1670, 120, 150), (1780, 160, 70)))]
    muralha(im, 820, 190, c); bgfill_(im, mix(c, INK, .25), 820); bgfill_(im, mix(c, INK, .12), 820, 832); return im
def uruk(im, t=0.0, k=0): im[:] = _uruk(k); [palmeira_(im, x, y, s, t) for x, y, s in ((90, 860, 1.25), (1840, 864, 1.35))]
MES = {'gil': (LAPIS, GOLD, SKINS[1], (30, 24, 30)), 'pele': ((206, 150, 84), (150, 90, 44), SKINS[1], (30, 24, 30)), 'enk': ((126, 80, 50), (92, 56, 36), SKINS[4], (74, 42, 28)), 'enk2': ((176, 74, 56), (240, 200, 120), SKINS[4], (74, 42, 28)), 'sham': ((206, 70, 110), GOLD, SKINS[1], (40, 26, 30)), 'uta': ((236, 232, 220), (120, 170, 190), SKINS[3], (236, 236, 236)), 'sid': ((60, 140, 120), YELLOW, SKINS[4], (34, 24, 28)), 'urs': ((140, 110, 80), CYAN, SKINS[0], (40, 34, 34)), 'sab': ((226, 196, 150), LAPIS, SKINS[4], (70, 60, 56)), 'ish': ((224, 62, 78), GOLD, SKINS[1], (30, 22, 40)), 'deus': ((240, 206, 110), (255, 246, 210), (246, 214, 150), (190, 140, 60)), 'dea': ((120, 90, 200), (240, 220, 150), SKINS[4], (40, 26, 50))}
def meso(im, x, y, s=1.0, quem='gil', act='pe', d=1, t=0.0, mood='neutro', rot=0, i=0):
    """gente da Mesopotâmia, corpo inteiro (~350*s), pés em (x, y). act: pe | aponta | fala | alto | chora | luta | carrega | rema | cruz ; mood: neutro | triste | medo | riso | dorme | raiva"""
    if quem == 'povo': c, fx, sk, hc = [((190, 110, 80), YELLOW), ((90, 140, 130), WHITE), ((214, 170, 90), RED), ((120, 90, 150), YELLOW), ((96, 124, 176), WHITE)][i % 5] + (SKINS[(i * 2 + 1) % 5], (36, 28, 28))
    else: c, fx, sk, hc = MES[quem]
    z = math.sin(t * 6 + i); f = lambda a, b: xf([(d * a, b)], x, y, s, rot)[0]; F = lambda L: [f(a, b) for a, b in L]; dk = mix(c, INK, .25); fem = quem in ('sham', 'sid', 'ish', 'dea') or (quem == 'povo' and i % 2); le = {'luta': 14, 'rema': 10, 'chora': 8}.get(act, 0)
    if quem in ('deus', 'ish', 'dea'): h_ = f(0, -300); aura(im, h_[0], h_[1], 70 * s, GOLD, t, .5)
    for e in (-1, 1): sw = 26 * e if act == 'luta' else 0; line(im, f(e * 17 + sw, -60), f(e * 20 + sw, -10), mix(sk, INK, .1), 20 * s); ell(im, f(e * 20 + sw + 8, -7), 20 * s, 9 * s, BROWN, rot)
    if fem or quem == 'uta': poly(im, F([(le - 48, -300), (le + 48, -300), (le + 52, -200), (le - 52, -200)]), hc)
    poly(im, F([(le * .5 - 33, -172), (le * .5 + 33, -172), (62, -34), (-62, -34)]), c)
    if quem == 'enk': [poly(im, F([(-60 + 15 * j, -36), (-48 + 15 * j, -36), (-54 + 15 * j, -18)]), c) for j in range(9)]; [line(im, f(-40 + 18 * (j % 5) + 6 * (j // 5), -60 - 26 * (j // 5)), f(-44 + 18 * (j % 5) + 6 * (j // 5), -44 - 26 * (j // 5)), fx, 5 * s) for j in range(20)]
    else: [[line(im, f(-(30 + .21 * (172 + yy)) + u_ * 2 * (30 + .21 * (172 + yy)), yy), f(-(30 + .21 * (172 + yy)) + u_ * 2 * (30 + .21 * (172 + yy)), yy + 15), fx, 4 * s) for u_ in np.linspace(.06, .94, 11)] for yy in (-50, -92, -134)]
    poly(im, F([(le - 44, -254), (le + 44, -254), (le * .5 + 36, -166), (le * .5 - 36, -166)]), c if quem != 'enk' else mix(c, sk, .3)); poly(im, F([(le - 44, -252), (le - 20, -254), (le * .5 + 38, -186), (le * .5 + 36, -166)]), fx if quem != 'enk' else dk); line(im, f(le * .5 - 36, -168), f(le * .5 + 36, -168), fx, 10 * s)
    hh = {'pe': ((-56, -166), (56, -166)), 'aponta': ((-52, -168), (124, -258)), 'fala': ((-62, -194), (84, -238 + 10 * z)), 'alto': ((-78, -346 + 5 * z), (78, -346 - 5 * z)), 'chora': ((-6, -286), (26, -284)), 'luta': ((96, -236), (104, -208)), 'carrega': ((58, -214), (66, -206)), 'rema': ((62, -210), (84, -184 + 10 * z)), 'cruz': ((30, -196), (-24, -190))}[act]; A, B = f(le - 40, -240), f(le + 40, -240); el = lambda p, q_, k: lp2(p, q_, .5) if act in ('aponta', 'luta', 'alto') else (lp2(p, q_, .5)[0] + k * 16 * s, lp2(p, q_, .5)[1] + 14 * s)
    def braco(p, h, cc, k): e = el(p, f(*h), k * d); line(im, p, e, cc, 20 * s); circ(im, e, 10 * s, cc); line(im, e, f(*h), cc, 18 * s); circ(im, f(*h), 12 * s, cc)
    braco(A, hh[0], mix(sk, INK, .16), -1); hy = -300 + 2 * z
    if act == 'chora': hy += 10
    line(im, f(le, -248), f(le, hy + 20), mix(sk, INK, .15), 22 * s); hx = le * 1.4; hd = lambda a, b: f(hx + a, hy + b)
    if not fem: [circ(im, hd(-34, 2 + 13 * k), 10 * s, hc) for k in range(4)]
    circ(im, hd(0, 0), 34 * s, sk); poly(im, [hd(36 * math.cos(a), min(-15, 36 * math.sin(a))) for a in np.linspace(math.pi, 2 * math.pi, 14)], hc) if quem not in ('sab',) else None
    if not fem and quem not in ('sab', 'urs') and not (quem == 'povo' and i % 4 == 0):
        bl = {'enk': 40, 'uta': 64}.get(quem, 52); poly(im, [hd(-33, 0), hd(-31, bl), hd(27, bl), hd(33, 0), hd(20, 12), hd(-12, 12)], hc); [[circ(im, hd(-24 + 12 * a, 22 + 12 * b), 7 * s, mix(hc, WHITE, .1 + .06 * ((a + b) % 2)) if quem != 'uta' else mix(hc, INK, .06 + .08 * ((a + b) % 2))) for a in range(5)] for b in range(int((bl - 14) / 12))]
    ec = INK
    if mood == 'dorme': [arc(im, hd(8 + e * 12, -4), 7 * s, 5 * s, 10, 170, ec, 4 * s) for e in (-1, 1)]
    else: [ell(im, hd(8 + e * 12, -2), 5 * s, (8 if mood == 'medo' else 6) * s, ec) for e in (-1, 1)]
    if mood in ('triste', 'medo', 'raiva'): [line(im, hd(8 + e * 6, -20 + (4 if mood == 'raiva' else -4)), hd(8 + e * 20, -20 + (-4 if mood == 'raiva' else 4)), hc if quem != 'uta' else GREY, 5 * s) for e in (-1, 1)]
    m = hd(8, 14); falando = act == 'fala' or mood == 'medo'
    if falando: ell(im, m, 9 * s, (4 + 4 * abs(z)) * s, (120, 40, 44))
    elif rot == 0: arc(im, (m[0], m[1] + (7 * s if mood in ('triste', 'raiva') else -4 * s)), 10 * s, 6 * s, *((200, 340) if mood in ('triste', 'raiva') else (20, 160)), (120, 40, 44), 4 * s)
    if quem == 'gil': poly(im, [hd(-38, -17), hd(-34, -60), hd(-14, -44), hd(0, -74), hd(14, -44), hd(34, -60), hd(38, -17)], GOLD); [circ(im, hd(a, -26), 6 * s, LAPIS) for a in (-20, 0, 20)]
    if quem == 'pele': poly(im, [hd(-44, 14), hd(-48, -34), hd(-20, -62), hd(24, -62), hd(48, -34), hd(40, -14), hd(-20, -22), hd(-30, 14)], (186, 120, 60)); [circ(im, hd(a, -58), 11 * s, (214, 160, 90)) for a in (-32, 34)]
    if quem in ('deus', 'ish', 'dea'): poly(im, [hd(-32, -18), hd(-24, -66), hd(24, -66), hd(32, -18)], GOLD); [pline(im, [hd(e * 20, -26 - 16 * k), hd(e * (42 - 5 * k), -32 - 16 * k), hd(e * (38 - 5 * k), -50 - 16 * k)], (255, 240, 200), 7 * s) for e in (-1, 1) for k in range(2)]
    if quem in ('enk2', 'urs', 'povo', 'uta', 'sid', 'sham'): line(im, hd(-34, -19), hd(34, -19), fx, 9 * s)
    braco(B, hh[1], sk, 1)
    if mood == 'triste': u_ = (t * .7) % 1; p = hd(20, 4 + 46 * u_); circ(im, p, 5 * s, CYAN)
    return f(*hh[1])
def zzz(im, x, y, s, t): [T(im, 'Z', x + (34 * k + 6 * math.sin(t * 2 + k)) * s, y - 40 * k * s, max(12, int((40 + 16 * k) * s)), CYAN, 'anton', .35 + .65 * ((t * .8 + k / 3) % 1)) for k in range(3)]
def gazela(im, x, y, s=1.0, t=0.0, d=1, corre=0.0):
    f = lambda a, b: (x + d * a * s, y + b * s); c = (214, 158, 96); [pline(im, [f(a, -80), f(a + 34 * corre * math.sin(t * 9 + p), -40), f(a + 54 * corre * math.sin(t * 9 + p), 0)], mix(c, INK, .12 * (p % 2)), 9 * s) for a, p in ((-46, 0), (38, 2), (-36, 3), (48, 5))]; ell(im, f(0, -98), 66 * s, 30 * s, c); ell(im, f(-2, -84), 54 * s, 15 * s, (246, 232, 210)); pline(im, [f(50, -108), f(80, -166)], c, 21 * s); ell(im, f(94, -174), 27 * s, 14 * s, c, 14 * d); circ(im, f(94, -178), 4 * s, INK); [pline(im, [f(84 + 6 * e, -184), f(78 + 6 * e, -210), f(88 + 9 * e, -236)], (70, 48, 36), 5 * s) for e in (0, 1)]; line(im, f(-64, -108), f(-78, -90), WHITE, 9 * s)
def cedroz(im, x, y, s=1.0, c=CEDRO, sw=0.0):
    poly(im, [(x - 17 * s, y), (x - 7 * s, y - 430 * s), (x + 7 * s, y - 430 * s), (x + 17 * s, y)], (96, 60, 42))
    for k in range(6): yy = y - (120 + 62 * k) * s; w = (190 - 27 * k) * s; o = sw * k * 2; poly(im, [(x - w + o, yy), (x - w * .5 + o, yy - 36 * s), (x + o, yy - 74 * s), (x + w * .5 + o, yy - 36 * s), (x + w + o, yy), (x + w * .5 + o, yy + 9 * s), (x + o, yy - 6 * s), (x - w * .5 + o, yy + 9 * s)], mix(c, WHITE, .035 * k))
@lru_cache(3)
def _cedros(k):
    im = grad_((26, 52, 66), (150, 176, 140)) if k == 0 else grad_((70, 52, 60), (214, 150, 100)); r = np.random.RandomState(5)
    for j, (yy, s, m) in enumerate(((640, .8, .45), (720, 1.05, .25), (830, 1.4, 0))): [cedroz(im, x + r.uniform(-30, 30), yy, s * r.uniform(.9, 1.12), mix(CEDRO, (150, 176, 140) if k == 0 else (200, 140, 100), m)) for x in range(60 - 50 * (j % 2), 1960, (190, 260, 420)[j]) if k == 0 or r.uniform() < (.5, .3, 0)[j]]
    bgfill_(im, (46, 62, 42) if k == 0 else (104, 78, 52), 820)
    if k: [(rrect(im, x - 24, 790, x + 24, 826, 4, (96, 60, 42)), ell(im, (x, 790), 24, 9, (226, 180, 124)), ell(im, (x, 790), 12, 4, (180, 130, 84))) for x in range(120, 1900, 190)]
    return im
def cedros(im, t=0.0, k=0): im[:] = _cedros(k)
def humb(im, x, y, s=1.0, t=0.0, q=1.0):
    """guardião da floresta (desenho nosso): rosto feito de raízes enroladas"""
    aura(im, x, y, 200 * s, (90, 190, 110), t, .4); c = (104, 74, 50)
    for e in (-1, 1): pline(im, spl([(x + e * 110 * s, y - 130 * s), (x + e * 190 * s, y - 210 * s), (x + e * 170 * s, y - 300 * s), (x + e * 240 * s, y - 340 * s)], 8), c, 26 * s); pline(im, spl([(x + e * 172 * s, y - 260 * s), (x + e * 250 * s, y - 240 * s), (x + e * 280 * s, y - 280 * s)], 8), c, 16 * s); [ell(im, (x + e * a * s, y - b * s), 26 * s, 13 * s, LEAF, e * 30) for a, b in ((250, 350), (290, 290), (140, 300), (212, 200))]
    ell(im, (x, y), 176 * s, 196 * s, mix(c, INK, .35))
    for k in range(5): r_ = (168 - 30 * k) * s; pline(im, [(x + (r_ + 7 * s * math.sin(6 * a + k + t)) * math.cos(a), y + (r_ * 1.1 + 7 * s * math.sin(5 * a - k)) * math.sin(a)) for a in np.linspace(0, 6.284, 60)], mix(c, (190, 140, 90), .16 * k), 19 * s)
    for e in (-1, 1): ell(im, (x + e * 64 * s, y - 44 * s), 40 * s, 31 * s, INK); ell(im, (x + e * 64 * s, y - 44 * s), 28 * s, 21 * s * (1 if math.sin(t * 1.3) > -.96 else .15), YELLOW); circ(im, (x + e * 64 * s + 5 * s * math.sin(t), y - 44 * s), 9 * s, RED); line(im, (x + e * 24 * s, y - 72 * s), (x + e * 110 * s, y - 100 * s), INK, 14 * s)
    o = (30 + 34 * abs(math.sin(t * 2.2)) * q) * s; ell(im, (x, y + 84 * s), 92 * s, o, INK); [poly(im, [(x + a * s - 13 * s, y + 84 * s - o * .8 * (1 - (a / 100) ** 2) ** .5), (x + a * s + 13 * s, y + 84 * s - o * .8 * (1 - (a / 100) ** 2) ** .5), (x + a * s, y + 84 * s - o * .8 * (1 - (a / 100) ** 2) ** .5 + 24 * s)], (250, 240, 210)) for a in (-60, -30, 0, 30, 60)]
def tourc(im, x, y, s=1.0, t=0.0, d=1, c=(48, 62, 150)):
    """Touro do Céu: corpo azul com estrelas"""
    f = lambda a, b: (x + d * a * s, y + b * s); P2 = lambda L: [f(a, b) for a, b in L]; dk = mix(c, INK, .3)
    [pline(im, P2([(a, -110), (a + 16 * math.sin(t * 5 + p), -54), (a + 6 + 22 * math.sin(t * 5 + p), -4)]), dk if p % 2 else c, 34 * s) for a, p in ((-130, 1), (84, 3), (-96, 0), (122, 2))]
    poly(im, spl(P2([(-180, -150), (-150, -236), (-20, -240), (70, -290), (150, -270), (178, -190), (120, -108), (-60, -92), (-160, -100), (-180, -150)]), 8), c); pline(im, spl(P2([(-176, -190), (-230, -170), (-236, -90)]), 8), dk, 12 * s); circ(im, f(-236, -84), 18 * s, GOLD)
    [pline(im, spl(P2([(190, -286), (214 + 16 * e, -350), (270 + 20 * e, -372), (286 + 26 * e, -416)]), 8), GOLD if e else mix(GOLD, INK, .25), 19 * s) for e in (0, 1)]
    poly(im, spl(P2([(140, -286), (210, -302), (262, -240), (280, -186), (236, -168), (180, -196), (140, -286)]), 8), mix(c, WHITE, .1)); ell(im, f(262, -184), 28 * s, 22 * s, (140, 130, 190)); circ(im, f(268, -188), 5 * s, INK); circ(im, f(212, -252), 12 * s, WHITE); circ(im, f(216, -252), 7 * s, RED); arc(im, f(272, -166), 15 * s, 15 * s, 0, 360, GOLD, 6 * s)
    [estr(im, *f(a, b), (13 + 5 * math.sin(t * 3 + a)) * s, YELLOW) for a, b in ((-130, -170), (-70, -200), (-10, -150), (50, -210), (90, -160), (-60, -140), (130, -230))]; [circ(im, f(300 + 40 * k + 20 * ((t * 1.5) % 1), -184 + 8 * k), (10 + 5 * k) * s, (220, 224, 240)) for k in range(2) if math.sin(t * 3) > 0]
def escorz(im, x, y, s=1.0, t=0.0, d=1):
    """guardião homem-escorpião"""
    c = (150, 84, 48); p = spl([(x - d * 20 * s, y - 60 * s), (x - d * 130 * s, y - 70 * s), (x - d * 180 * s, y - 220 * s), (x - d * 110 * s, y - 370 * s), (x - d * 30 * s, y - (400 + 8 * math.sin(t * 2)) * s)], 6); [circ(im, q, (34 - .7 * k) * s, mix(c, INK, .2 * (k % 2))) for k, q in enumerate(p[::2])]; q = p[-1]; poly(im, [(q[0], q[1] - 22 * s), (q[0] + d * 52 * s, q[1] + 26 * s), (q[0] - d * 4 * s, q[1] + 18 * s)], INK)
    [pline(im, [(x + a * s, y - 50 * s), (x + a * 1.9 * s, y - 80 * s), (x + a * 2.5 * s, y)], mix(c, INK, .3), 12 * s) for a in (-52, -34, 34, 52)]; meso(im, x, y, s, 'sab', 'cruz', d, t, 'raiva'); poly(im, [(x - 40 * s, y - 318 * s), (x, y - 392 * s), (x + 40 * s, y - 318 * s)], c)
def arcaz(im, x, y, s=1.0, t=0.0, c=(140, 92, 54)):
    """barco enorme do dilúvio"""
    y += 9 * math.sin(t * 1.4) * s; a = 1.6 * math.sin(t * 1.1); f = lambda L: xf(L, x, y, s, a); poly(im, f([(-330, -190), (330, -190), (270, 0), (-270, 0)]), c); [line(im, *f([(-330 + 13 * k, -190 + 40 * k), (330 - 13 * k, -190 + 40 * k)]), mix(c, INK, .28), 5 * s) for k in range(5)]; poly(im, f([(-230, -330), (230, -330), (250, -190), (-250, -190)]), mix(c, WHITE, .14)); poly(im, f([(-260, -330), (260, -330), (190, -390), (-190, -390)]), mix(c, INK, .35)); [poly(im, f([(k - 24, -290), (k + 24, -290), (k + 24, -232), (k - 24, -232)]), (255, 214, 120)) for k in (-165, -82, 0, 82, 165)]
def plantaz(im, x, y, s=1.0, t=0.0, c=(120, 230, 160)): aura(im, x, y - 110 * s, 110 * s, c, t, .55); pline(im, spl([(x, y), (x + 14 * s * math.sin(t), y - 90 * s), (x, y - 190 * s)], 8), mix(c, INK, .4), 11 * s); [(ell(im, (x + d * 42 * s, y - h * s), 46 * s, 16 * s, c, -d * 32), line(im, (x + d * 66 * s, y - (h + 22) * s), (x + d * 78 * s, y - (h + 40) * s), WHITE, 4 * s)) for d, h in ((-1, 60), (1, 84), (-1, 116), (1, 144))]; [ell(im, (x + 26 * s * math.cos(a), y + (-204 + 26 * math.sin(a)) * s), 20 * s, 12 * s, (255, 190, 220), math.degrees(a)) for a in np.linspace(0, 5.24, 6)]; circ(im, (x, y - 204 * s), 13 * s, YELLOW)
def paoz(im, x, y, s=1.0, v=0.0): c = mix((226, 164, 90), (120, 128, 100), v); ell(im, (x, y), 66 * s, 36 * s, mix(c, INK, .3)); ell(im, (x, y - 8 * s), 64 * s, 34 * s, c); [line(im, (x + a * s - 8 * s, y - 24 * s), (x + a * s + 8 * s, y + 6 * s), mix(c, INK, .3), 5 * s) for a in (-28, 0, 28)]; [circ(im, (x + a * s, y + b * s), 7 * s, (70, 110, 80)) for a, b in ((-36, -10), (12, -22), (34, 2), (-8, 8)) if v > .5]
EUF = [(38.8, 39.0), (38.3, 37.5), (38.0, 36.6), (39.0, 35.9), (40.2, 35.3), (41.0, 34.4), (42.8, 33.9), (43.9, 33.2), (44.4, 32.2), (45.3, 31.4), (46.3, 31.0), (47.4, 31.0), (48.3, 30.0)]; TIG = [(39.6, 38.4), (41.0, 37.6), (42.3, 37.1), (43.1, 36.4), (43.5, 35.4), (43.8, 34.3), (44.4, 33.3), (45.6, 32.6), (46.2, 31.9), (47.4, 31.0)]
@lru_cache(2)
def _mesop(): im = _afmap(47.5, 34, 74).copy(); v = im.copy(); [pline(v, spl([afp(a, b, 47.5, 34, 74) for a, b in R], 6), (110, 170, 90), 90) for R in (EUF, TIG)]; m = (im[..., :1] > 200); return np.where(m, cv2.addWeighted(v, .5, im, .5, 0), im)
def mesop(im, q=(1, 1)):
    """mapa da Mesopotâmia com o Tigre e o Eufrates (traçado simplificado); devolve a função lon, lat -> tela"""
    im[:] = _mesop(); [pline(im, spl([afp(a, b, 47.5, 34, 74) for a, b in R], 6)[:max(2, int(6 * len(R) * k))], (30, 110, 200), 15) for R, k in ((EUF, q[0]), (TIG, q[1])) if k > .03]; return lambda a, b: afp(a, b, 47.5, 34, 74)
def fundoz(im, t=0.0): im[:] = grad_((34, 120, 160), (6, 26, 62)); [circ(im, (120 + (k * 397) % 1700, 900 - (t * 90 + k * 131) % 900), 6 + k % 4 * 4, (170, 220, 236), 3) for k in range(16)]; poly(im, [(0, H), (0, 800)] + [(x, 800 + 26 * math.sin(x * .008)) for x in range(0, W + 60, 60)] + [(W, H)], (150, 130, 96)); [pline(im, [(x + 14 * math.sin(t * 1.5 + j * .7 + x), 830 - 26 * j) for j in range(6)], (40, 120, 90), 11) for x in range(80, W, 260)]
def barcm(im, x, y, s=1.0, t=0.0, c=(196, 160, 90)):
    """barco de junco"""
    y += 6 * math.sin(t * 1.7) * s; poly(im, spl([(x - 170 * s, y - 92 * s), (x - 110 * s, y - 34 * s), (x, y - 22 * s), (x + 110 * s, y - 34 * s), (x + 170 * s, y - 92 * s), (x + 120 * s, y + 22 * s), (x, y + 36 * s), (x - 120 * s, y + 22 * s), (x - 170 * s, y - 92 * s)], 6), c); [line(im, (x + a * s, y - 30 * s), (x + a * s, y + 26 * s), mix(c, INK, .35), 6 * s) for a in (-96, -48, 0, 48, 96)]
def jarra(im, x, y, s=1.0, c=(186, 110, 70)): ell(im, (x, y - 60 * s), 46 * s, 60 * s, c); rrect(im, x - 20 * s, y - 146 * s, x + 20 * s, y - 100 * s, 4, c); ell(im, (x, y - 146 * s), 28 * s, 9 * s, mix(c, INK, .4)); [line(im, (x - 43 * s, y - b * s), (x + 43 * s, y - b * s), mix(c, WHITE, .4), 5 * s) for b in (52, 70)]; arc(im, (x + 34 * s, y - 104 * s), 24 * s, 28 * s, -90, 90, c, 9 * s)

# ---------- corte medieval: trovador, dama, jogral, clérigo, castelo com jardim, salão, cadeados do segredo
VINHO = (150, 34, 66); ROSAZ = (236, 110, 140)
MDV = {'trov': ((46, 96, 150), GOLD, SKINS[3], (92, 58, 36)), 'donz': ((178, 44, 84), GOLD, SKINS[3], (150, 92, 44)), 'moca': ((70, 140, 110), (244, 226, 180), SKINS[1], (60, 38, 30)), 'jog': ((214, 104, 50), (70, 150, 100), SKINS[4], (50, 34, 28)), 'cler': ((92, 70, 58), (230, 220, 200), SKINS[3], (120, 84, 56)), 'nobre': ((120, 40, 60), (240, 236, 224), SKINS[3], (110, 80, 60)), 'rei': ((60, 60, 150), GOLD, SKINS[3], (130, 100, 70)), 'servo': ((150, 122, 84), (100, 78, 54), SKINS[1], (60, 42, 32)), 'bal': ((206, 60, 60), YELLOW, SKINS[4], (40, 26, 26)), 'demo': ((150, 30, 40), (60, 10, 20), (206, 66, 60), (60, 14, 20))}
def mdv(im, x, y, s=1.0, quem='trov', act='pe', d=1, t=0.0, mood='neutro', rot=0, i=0, alaude_=False):
    """gente medieval de corpo inteiro (~340*s), pés em (x, y). act: pe | aponta | fala | alto | chora | carrega | reza | joelho | peito | cochicho | cruz ; mood: neutro | triste | medo | riso | dorme | raiva"""
    if quem == 'povo': c, fx, sk, hc = [((170, 96, 60), (236, 220, 180)), ((80, 120, 90), YELLOW), ((90, 100, 150), WHITE), ((160, 70, 90), (240, 220, 170)), ((186, 150, 80), (120, 60, 50))][i % 5] + (SKINS[(3, 1, 4, 3, 0)[i % 5]], ((70, 44, 30), (40, 28, 26), (120, 84, 50))[i % 3])
    else: c, fx, sk, hc = MDV[quem]
    fem = quem in ('donz', 'moca', 'bal') or (quem == 'povo' and i % 2); z = math.sin(t * 6 + i); kn = 74 if act == 'joelho' else 0; f = lambda a, b: xf([(d * a, b + (kn if b < -40 else 0))], x, y, s, rot)[0]; F = lambda L: [f(a, b) for a, b in L]; dk = mix(c, INK, .28)
    if fem:
        w_ = 5 * math.sin(t * 1.6); poly(im, F([(-30, -176), (30, -176), (58, -90), (80 + w_, -6), (-80 + w_, -6), (-58, -90)]), c); poly(im, F([(-11, -172), (11, -172), (28, -6), (-28, -6)]), mix(c, WHITE, .2)); line(im, f(-80 + w_, -10), f(80 + w_, -10), fx, 9 * s)
        [pline(im, [f(e * 30, -300), f(e * 42, -240), f(e * 36, -170 + 4 * z)], hc, 17 * s) for e in (-1, 1)]; [circ(im, f(e * 36, -166 + 4 * z), 7 * s, fx) for e in (-1, 1)]
    elif quem in ('cler', 'rei', 'nobre'): poly(im, F([(-34, -178), (34, -178), (60, -8), (-60, -8)]), c); [ell(im, f(e * 20 + 6, -6), 20 * s, 8 * s, (60, 40, 32), rot) for e in (-1, 1)]; line(im, f(0, -170), f(0, -14), dk, 6 * s) if quem == 'cler' else poly(im, F([(-12, -174), (12, -174), (18, -8), (-18, -8)]), fx)
    else:
        L2 = (c, fx) if quem == 'jog' else (dk, dk)
        if act == 'joelho': pline(im, F([(-14, -110)]) + [xf([(d * -40, -14)], x, y, s, rot)[0], xf([(d * -92, -10)], x, y, s, rot)[0]], L2[0], 25 * s); pline(im, F([(14, -110)]) + [xf([(d * 58, -82)], x, y, s, rot)[0], xf([(d * 60, -12)], x, y, s, rot)[0]], L2[1], 25 * s); ell(im, xf([(d * 72, -7)], x, y, s, rot)[0], 24 * s, 9 * s, (70, 44, 34))
        else: [(line(im, f(e * 16, -104), f(e * 19, -14), L2[k], 25 * s), ell(im, f(e * 19 + 8, -7), 23 * s, 9 * s, (70, 44, 34), rot)) for k, e in enumerate((-1, 1))]
        if quem == 'trov': poly(im, F([(-34, -246), (18, -246), (-6, -110), (-74 - 4 * z, -62), (-60, -160)]), VINHO)
        poly(im, F([(-34, -178), (34, -178), (50, -92), (-50, -92)]), c); [line(im, f(-32 + 16 * k, -170), f(-46 + 23 * k, -96), dk, 4 * s) for k in range(1, 5)]
    poly(im, F([(-38, -252), (38, -252), (32, -170), (-32, -170)]), c)
    if quem == 'jog': poly(im, F([(0, -252), (38, -252), (32, -170), (0, -170)]), fx)
    line(im, f(-33, -172), f(33, -172), fx, 9 * s)
    if quem == 'cler': line(im, f(0, -250), f(0, -214), GOLD, 4 * s); cruzz(im, *f(0, -204), 14 * s, GOLD, 5 * s) if not rot else None
    hh = {'pe': ((-50, -162), (50, -162)), 'aponta': ((-48, -164), (120, -256)), 'fala': ((-58, -192), (80, -236 + 10 * z)), 'alto': ((-74, -344 + 5 * z), (74, -344 - 5 * z)), 'chora': ((-8, -284), (24, -282)), 'carrega': ((54, -212), (62, -204)), 'reza': ((30, -226), (38, -224)), 'joelho': ((40, -232), (96, -262 + 4 * z)), 'peito': ((-50, -162), (6, -214)), 'cochicho': ((-46, -166), (38, -280)), 'cruz': ((28, -196), (-22, -190))}[act]
    if alaude_: hh = ((30, -168 + 8 * z), (104, -236))
    def braco(p, h, cc, k): e = lp2(p, f(*h), .5); e = e if act in ('aponta', 'alto') or alaude_ else (e[0] + k * 15 * s, e[1] + 14 * s); line(im, p, e, cc, 21 * s); circ(im, e, 10.5 * s, cc); line(im, e, f(*h), cc, 18 * s); circ(im, f(*h), 11.5 * s, sk)
    A, B = f(-34, -238), f(34, -238)
    if not alaude_: braco(A, hh[0], dk, -d)
    hy = -300 + 2 * z; hd = lambda a, b: f(a, hy + b); line(im, f(0, -248), f(0, hy + 18), mix(sk, INK, .15), 21 * s)
    if quem == 'demo': [poly(im, F([(e * 12, hy - 26), (e * 34, hy - 22), (e * 36, hy - 66)]), (240, 224, 190)) for e in (-1, 1)]; pline(im, F([(-40, -120), (-86, -100), (-104, -150 + 8 * z)]), sk, 9 * s); q = f(-104, -150 + 8 * z); poly(im, [(q[0] - 14 * s, q[1] + 6 * s), (q[0], q[1] - 24 * s), (q[0] + 14 * s, q[1] + 6 * s)], sk)
    if fem: poly(im, [hd(40 * math.cos(a), 4 + 40 * math.sin(a)) for a in np.linspace(math.pi * .92, math.pi * 2.08, 16)], hc)
    circ(im, hd(0, 0), 33 * s, sk); poly(im, [hd(35 * math.cos(a), min(-14, 35 * math.sin(a))) for a in np.linspace(math.pi, 2 * math.pi, 14)], hc)
    if quem == 'cler': ell(im, hd(0, -30), 21 * s, 9 * s, sk, rot)
    if quem in ('rei', 'nobre'): poly(im, [hd(-31, 4), hd(-24, 36), hd(0, 46), hd(24, 36), hd(31, 4), hd(18, 14), hd(-14, 14)], hc)
    if quem in ('trov', 'nobre'): poly(im, F([(-42, hy - 18), (42, hy - 18), (32, hy - 44), (-30, hy - 50)]), VINHO if quem == 'trov' else (60, 30, 50)); pline(im, F([(-24, hy - 40), (-58, hy - 66), (-86, hy - 60)]), (246, 240, 226), 9 * s)
    if quem == 'jog': poly(im, F([(-38, hy - 16), (38, hy - 16), (0, hy - 50)]), c); [(line(im, hd(e * 20, -30), hd(e * 50, -44), (c, fx)[e > 0], 17 * s), circ(im, hd(e * 56, -38), 8 * s, GOLD)) for e in (-1, 1)]
    if quem in ('donz', 'rei'): line(im, hd(-34, -19), hd(34, -19), GOLD, 8 * s); circ(im, hd(4, -20), 6 * s, RED); [poly(im, F([(a - 11, hy - 20), (a, hy - 46), (a + 11, hy - 20)]), GOLD) for a in ((-22, 0, 22) if quem == 'rei' else ())]
    if quem in ('moca', 'bal') or (quem == 'povo' and i % 2): line(im, hd(-34, -19), hd(34, -19), fx, 9 * s)
    if quem in ('servo',) or (quem == 'povo' and i % 2 == 0): poly(im, F([(-36, hy - 14), (36, hy - 14), (20, hy - 44), (-22, hy - 42)]), fx)
    if mood == 'dorme': [arc(im, hd(7 + e * 11, -3), 7 * s, 5 * s, 10, 170, INK, 4 * s) for e in (-1, 1)]
    else: [ell(im, hd(7 + e * 11, -2), 4.6 * s, (7.5 if mood == 'medo' else 5.6) * s, INK) for e in (-1, 1)]
    if mood in ('triste', 'medo', 'raiva'): [line(im, hd(7 + e * 5, -14 + (4 if mood == 'raiva' else -3)), hd(7 + e * 18, -14 + (-3 if mood == 'raiva' else 4)), mix(hc, INK, .3), 4.5 * s) for e in (-1, 1)]
    m = hd(7, 16)
    if act == 'fala' or mood == 'medo' or alaude_: ell(im, m, 8 * s, (3.5 + 4 * abs(z)) * s, (130, 40, 48))
    elif not rot: arc(im, (m[0], m[1] + (6 * s if mood in ('triste', 'raiva') else -4 * s)), 10 * s, 6 * s, *((200, 340) if mood in ('triste', 'raiva') else (20, 160)), (130, 40, 48), 4 * s)
    if fem or quem == 'demo': [circ(im, hd(7 + e * 19, 10), 6 * s, mix(sk, RED, .25)) for e in (-1, 1)]
    if alaude_: p = f(8, -168); alaude(im, p[0], p[1], .72 * s, 62 * d); braco(A, hh[0], dk, -d)
    braco(B, hh[1], c if quem != 'jog' else fx, d)
    if mood == 'triste': u_ = (t * .7) % 1; circ(im, hd(18, 6 + 44 * u_), 5 * s, CYAN)
    return f(*hh[1])
def rosaz(im, x, y, s=1.0, c=ROSAZ, h=90): line(im, (x, y), (x, y - h * s), (56, 120, 70), 7 * s); ell(im, (x + 18 * s, y - h * .45 * s), 18 * s, 8 * s, (66, 136, 80), -30); yy = y - h * s; [circ(im, (x + 15 * s * math.cos(a), yy + 15 * s * math.sin(a)), 14 * s, mix(c, INK, .12 * (k % 2))) for k, a in enumerate(np.linspace(0, 5.03, 5))]; circ(im, (x, yy), 13 * s, mix(c, WHITE, .2)); arc(im, (x, yy), 7 * s, 7 * s, 20, 280, mix(c, INK, .35), 3 * s)
def torrem(im, x, y, w, h, c, teto=(120, 44, 66)):
    rrect(im, x - w / 2, y - h, x + w / 2, y, 0, c); [line(im, (x - w / 2 + 12 + 40 * (j % 2), y - 26 - 34 * j), (x - w / 2 + 44 + 40 * (j % 2), y - 26 - 34 * j), mix(c, INK, .16), 4) for j in range(int(h / 34) - 1)]; rrect(im, x - w / 2 - 12, y - h - 34, x + w / 2 + 12, y - h, 0, mix(c, WHITE, .1)); [rrect(im, x + a - 12, y - h - 58, x + a + 12, y - h - 32, 0, mix(c, WHITE, .1)) for a in np.linspace(-w / 2, w / 2, max(3, int(w / 46)))]
    if teto: poly(im, [(x - w / 2 - 6, y - h - 50), (x + w / 2 + 6, y - h - 50), (x, y - h - 60 - w * 1.05)], teto); line(im, (x, y - h - 58 - w * 1.05), (x, y - h - 110 - w * 1.05), (90, 70, 60), 5); poly(im, [(x, y - h - 110 - w * 1.05), (x + 52, y - h - 94 - w * 1.05), (x, y - h - 78 - w * 1.05)], GOLD)
@lru_cache(6)
def _castz(k):
    im = grad_(*[((52, 34, 92), (232, 120, 116)), ((10, 14, 44), (58, 46, 104)), ((126, 190, 226), (246, 226, 196)), ((92, 50, 96), (246, 176, 110))][k]); c = [(150, 116, 136), (70, 66, 112), (206, 194, 184), (176, 130, 124)][k]
    if k == 1: r = np.random.RandomState(5); [circ(im, (r.uniform(0, W), r.uniform(0, 520)), r.uniform(1.4, 3.8), (224, 226, 250)) for _ in range(120)]; circ(im, (130, 230), 56, (240, 236, 214)); [circ(im, (130 + a, 230 + b), r_, (222, 218, 200)) for a, b, r_ in ((-20, -10, 12), (18, 16, 16), (10, -26, 8))]
    else: circ(im, (130, 230), 62, (255, 236, 190))
    [poly(im, [(x - 420, 700), (x, 700 - h), (x + 420, 700)], mix(c, [(232, 120, 116), (58, 46, 104), (246, 226, 196), (246, 176, 110)][k], .62)) for x, h in ((120, 230), (640, 170), (1100, 210))]
    rrect(im, 1260, 440, 1920, 720, 0, c); [rrect(im, x, 412, x + 40, 442, 0, c) for x in range(1262, 1920, 74)]; torrem(im, 1330, 720, 130, 330, mix(c, WHITE, .06)); torrem(im, 1800, 720, 150, 310, mix(c, WHITE, .04)); torrem(im, 1570, 720, 190, 470, mix(c, WHITE, .1), None); [rrect(im, x - 13, y_ - 44, x + 13, y_, 12, (255, 214, 120) if k in (0, 1) else (70, 50, 80)) for x, y_ in ((1330, 520), (1800, 470), (1440, 560), (1690, 560))]
    circ(im, (1570, 360), 48, (44, 26, 54)); rrect(im, 1522, 360, 1618, 440, 0, (44, 26, 54)); rrect(im, 1498, 436, 1642, 458, 4, mix(c, WHITE, .3))
    g = [(66, 92, 72), (28, 44, 62), (118, 160, 88), (110, 116, 68)][k]; bgfill_(im, g, 700); [ell(im, (x, 712), 70, 40, mix(g, INK, .12 + .05 * (j % 2))) for j, x in enumerate(range(40, 1240, 96))]; bgfill_(im, mix(g, INK, .18), 800); poly(im, [(1500, 720), (1640, 720), (1000, 1080), (520, 1080)], mix(g, (220, 190, 150), .35)); return im
def castz(im, t=0.0, k=0, rosas=True):
    """castelo com jardim: k 0 entardecer, 1 noite, 2 dia, 3 pôr do sol dourado; a janela da torre fica em (1570, 400)"""
    im[:] = _castz(k); [rosaz(im, x + 3 * math.sin(t * 1.4 + x), 846, .95, (ROSAZ, (244, 230, 236), (226, 60, 90))[j % 3], 70 + 12 * (j % 3)) for j, x in enumerate((60, 130, 1700, 1772, 1846)) if rosas]
@lru_cache(2)
def _salam(k):
    im = grad_((60, 44, 58), (110, 78, 80)); [(line(im, (x + 40 * (j % 2), 70 * j), (x + 40 * (j % 2), 70 * j + 70), (74, 54, 66), 3)) for j in range(11) for x in range(0, W + 80, 120)]; [line(im, (0, 70 * j), (W, 70 * j), (74, 54, 66), 3) for j in range(11)]
    for x in (240, 960, 1680): circ(im, (x, 250), 92, (30, 26, 60)); rrect(im, x - 92, 250, x + 92, 520, 0, (30, 26, 60)); r = np.random.RandomState(x); [circ(im, (x + r.uniform(-80, 80), r.uniform(190, 510)), 2.4, WHITE) for _ in range(14)]; line(im, (x, 160), (x, 520), (120, 92, 92), 10); line(im, (x - 92, 340), (x + 92, 340), (120, 92, 92), 10); arc(im, (x, 250), 98, 98, 180, 360, (140, 108, 104), 14); [rrect(im, x + e * 98 - 7, 250, x + e * 98 + 7, 526, 0, (140, 108, 104)) for e in (-1, 1)]
    for j, x in enumerate((90, 1830)): c = (VINHO, (40, 80, 140))[j]; rrect(im, x - 74, 90, x + 74, 430, 0, c); poly(im, [(x - 74, 430), (x + 74, 430), (x, 500)], c); rrect(im, x - 86, 78, x + 86, 98, 6, GOLD); (rosaz(im, x, 330, 1.7, (246, 210, 120), 60) if j == 0 else coroa(im, x, 270, .7, GOLD))
    bgfill_(im, (92, 60, 50), 760); [line(im, (960 + (x - 960) * .7, 760), (960 + (x - 960) * 1.5, H), (74, 46, 42), 5) for x in range(-400, 2400, 190)]; bgfill_(im, (140, 98, 72), 752, 768); return im
def salam(im, t=0.0): im[:] = _salam(0); [chama_(im, x, 640, .55, t + x) or poly(im, [(x - 22, 640), (x + 22, 640), (x + 9, 700), (x - 9, 700)], (70, 60, 70)) for x in (420, 780, 1140, 1500)]
def cadz(im, x, y, s=1.0, q=0.0, c=GOLD, fn=None, t=0.0):
    """cadeado de coração; q = quanto já abriu"""
    a = -34 * q; up = 40 * q * s; P_ = [(-46, 0), (-46, -60), (-40, -86), (-20, -104), (0, -108), (20, -104), (40, -86), (46, -60), (46, 0)]; pline(im, [(p[0], p[1] - up) for p in xf(P_, x + 46 * s * (1 - math.cos(math.radians(a))), y - 40 * s, s, a)], SILVER, 24 * s)
    [circ(im, (x + e * 44 * s, y), 58 * s, mix(c, INK, .3)) for e in (-1, 1)]; poly(im, [(x - 98 * s, y + 20 * s), (x + 98 * s, y + 20 * s), (x, y + 132 * s)], mix(c, INK, .3)); [circ(im, (x + e * 42 * s, y - 2 * s), 48 * s, c) for e in (-1, 1)]; poly(im, [(x - 85 * s, y + 18 * s), (x + 85 * s, y + 18 * s), (x, y + 114 * s)], c); poly(im, [(x - 60 * s, y - 30 * s), (x + 60 * s, y - 30 * s), (x + 60 * s, y + 40 * s), (x - 60 * s, y + 40 * s)], c)
    if fn: fn(im)
    else: circ(im, (x, y + 4 * s), 19 * s, INK); poly(im, [(x - 9 * s, y + 8 * s), (x + 9 * s, y + 8 * s), (x + 15 * s, y + 56 * s), (x - 15 * s, y + 56 * s)], INK)
def ouvidoz(im, x, y, s=1.0, t=0.0): [arc(im, (x - 60 * s, y), (30 + 26 * k) * s, (40 + 30 * k) * s, 130, 230, YELLOW if (t * 2) % 3 > k else MID, 9 * s) for k in range(3)]
def versoz(im, x, y, w, linhas, a=1.0, h=64, cols=None, marca=None, z=40):
    """bloco de versos em barras coloridas pela rima: linhas = [(letra, palavra final)]"""
    for j, (l, p) in enumerate(linhas): c = (cols or {'a': RED, 'b': CYAN, 'c': YELLOW})[l]; q = a if not callable(a) else a(j); layer(im, q, lambda v: (rrect(v, x, y + h * j, x + w, y + h * j + h - 14, 12, mix(DARK, WHITE, .07)), rrect(v, x + 24, y + h * j + h / 2 - 12, x + w - 250 + 26 * ((j * 7) % 3), y + h * j + h / 2 - 2, 5, mix(DARK, WHITE, .32)), rrect(v, x + w - 200, y + h * j + 4, x + w - 8, y + h * j + h - 18, 10, c if marca is None or j in marca else mix(c, DARK, .72)), T(v, p, x + w - 104, y + h * j + h / 2 - 7, z, INK if marca is None or j in marca else GREY, 'bold'), circ(v, (x - 40, y + h * j + h / 2 - 7), 24, c), T(v, l, x - 40, y + h * j + h / 2 - 9, 34, INK, 'bold')))

# ---------- a noite que não acaba: quarto medieval, cama, lua que anda, noite que estica
def camam(im, x, y, s=1.0, c=(92, 60, 130)):
    """cama medieval, chão em y"""
    [rrect(im, x + a * s, y - h * s, x + (a + 26) * s, y, 4, (96, 62, 44)) for a, h in ((-330, 300), (304, 190))]; rrect(im, x - 320 * s, y - 250 * s, x - 296 * s, y - 60 * s, 4, (120, 80, 56)); rrect(im, x - 310 * s, y - 96 * s, x + 312 * s, y - 40 * s, 6, (120, 80, 56)); rrect(im, x - 304 * s, y - 130 * s, x + 306 * s, y - 86 * s, 18 * s, (226, 218, 210)); ell(im, (x - 238 * s, y - 146 * s), 66 * s, 28 * s, (244, 240, 236)); rrect(im, x - 120 * s, y - 138 * s, x + 306 * s, y - 56 * s, 16 * s, c); [line(im, (x + a * s, y - 136 * s), (x + a * s, y - 60 * s), mix(c, WHITE, .16), 5 * s) for a in range(-70, 300, 62)]
def deitada(im, x, y, s=1.0, t=0.0, mood='triste', c=(92, 60, 130)):
    """moça deitada na cama, coberta; y = chão da cama"""
    camam(im, x, y, s, c); hx, hy = x - 226 * s, y - 176 * s; ell(im, (hx - 8 * s, hy + 6 * s), 56 * s, 40 * s, (60, 38, 30)); circ(im, (hx, hy), 34 * s, SKINS[1]); poly(im, [(hx + 36 * s * math.cos(a), hy - 4 * s + 36 * s * math.sin(a)) for a in np.linspace(math.pi * 1.05, math.pi * 1.95, 12)], (60, 38, 30)); ab = 1 if mood != 'dorme' and math.sin(t * 1.3) > -.97 else .1; [ell(im, (hx + e * 12 * s, hy + 2 * s), 5 * s, 6 * s * ab, INK) for e in (-1, 1)]; [line(im, (hx + e * 6 * s, hy - 13 * s), (hx + e * 19 * s, hy - 9 * s), (40, 26, 24), 4 * s) for e in (-1, 1)] if mood == 'triste' else None; arc(im, (hx, hy + (22 if mood == 'triste' else 12) * s), 9 * s, 6 * s, *((200, 340) if mood == 'triste' else (20, 160)), (130, 40, 48), 4 * s)
    poly(im, [(hx + 26 * s, y - 132 * s), (hx + 60 * s, y - 176 * s), (x + 60 * s, y - (184 + 4 * math.sin(t * 1.6)) * s), (x + 250 * s, y - 158 * s), (x + 304 * s, y - 120 * s), (x + 304 * s, y - 66 * s), (hx + 30 * s, y - 66 * s)], c); [line(im, (hx + (92 + 74 * k) * s, y - (172 - 5 * k) * s), (hx + (80 + 74 * k) * s, y - 70 * s), mix(c, WHITE, .16), 5 * s) for k in range(5)]; line(im, (hx + 40 * s, y - 158 * s), (hx + 112 * s, y - 172 * s), (70, 140, 110), 19 * s); circ(im, (hx + 116 * s, y - 173 * s), 11 * s, SKINS[1])
@lru_cache(2)
def _quartom():
    im = grad_((46, 42, 76), (72, 56, 88)); [line(im, (0, 74 * j), (W, 74 * j), (38, 34, 64), 3) for j in range(11)]; [line(im, (x + 60 * (j % 2), 74 * j), (x + 60 * (j % 2), 74 * j + 74), (38, 34, 64), 3) for j in range(11) for x in range(0, W + 80, 130)]; bgfill_(im, (70, 48, 52), 780); [line(im, (960 + (x - 960) * .75, 780), (960 + (x - 960) * 1.5, H), (54, 38, 44), 5) for x in range(-400, 2400, 200)]; bgfill_(im, (110, 80, 74), 772, 786); return im
def quartom(im, t=0.0, h=0.0, jx=1420, jy=380, r=190):
    """quarto de pedra; h = hora da noite (0 lua nascendo, 1 amanhecendo); janela redonda-alta em (jx, jy)"""
    im[:] = _quartom(); d = clamp((h - .82) / .18); c1, c2 = mix((10, 14, 48), (90, 130, 200), d), mix((40, 40, 100), (250, 190, 140), d); m = np.zeros((H, W), np.uint8); cv2.circle(m, (jx, jy), r, 255, -1, AA); cv2.rectangle(m, (jx - r, jy), (jx + r, jy + r + 90), 255, -1); s = grad_(c1, c2).copy(); rr = np.random.RandomState(8)
    if d < .9: [circ(s, (jx + rr.uniform(-r, r), jy + rr.uniform(-r, r + 80)), rr.uniform(1.5, 4), mix(WHITE, c1, d)) for _ in range(46)]
    lx, ly = jx - r * .8 + 1.6 * r * h, jy + 60 - 190 * math.sin(math.pi * clamp(h * .9 + .06)); aura(s, lx, ly, 62, (240, 236, 200), t, .4); circ(s, (lx, ly), 44, (244, 240, 214)); [circ(s, (lx + a, ly + b), z, (224, 218, 196)) for a, b, z in ((-14, -8, 9), (12, 10, 11), (8, -18, 6))]
    if d > .1: circ(s, (jx + 40, jy + r + 96 - 60 * d), 50, (255, 214, 130))
    a_ = m[..., None] / 255.; im[:] = (im * (1 - a_) + s * a_).astype(np.uint8); f = (128, 100, 104); arc(im, (jx, jy), r + 6, r + 6, 180, 360, f, 20); [line(im, (jx + e * (r + 6), jy), (jx + e * (r + 6), jy + r + 96), f, 20) for e in (-1, 1)]; line(im, (jx, jy - r), (jx, jy + r + 90), f, 12); line(im, (jx - r, jy + 60), (jx + r, jy + 60), f, 12); rrect(im, jx - r - 36, jy + r + 88, jx + r + 36, jy + r + 116, 4, (150, 120, 118))
    layer(im, .10 + .05 * math.sin(t), lambda v: poly(v, [(jx - r, jy), (jx + r, jy), (jx + r - 420, 1080), (jx - r - 620, 1080)], mix((200, 210, 255), (255, 210, 150), d)))
def noiteb(im, x0, x1, y, h=150, t=0.0, lx=.5):
    """faixa de noite que estica entre x0 e x1"""
    if x1 - x0 < 30: return
    rrect(im, x0, y - h / 2, x1, y + h / 2, h / 2, (16, 20, 66)); rrect(im, x0, y - h / 2, x1, y + h / 2, h / 2, LILAC, 6); r = np.random.RandomState(3); [circ(im, (lerp(x0 + 40, x1 - 40, r.uniform()), y + r.uniform(-h * .36, h * .36)), 3 + 1.4 * math.sin(t * 3 + k), WHITE) for k in range(26)]; mx = lerp(x0 + h * .6, x1 - h * .6, lx); circ(im, (mx, y), h * .27, (244, 240, 214)); circ(im, (mx + h * .11, y - h * .05), h * .23, (16, 20, 66))
def horaz(im, x, y, r, h, t=0.0, c=YELLOW, rosto=True):
    """relógio de sol/lua: seis marcas; h = marca acesa (1 a 6)"""
    aura(im, x, y, r * 1.1, c, t, .35); circ(im, (x, y), r, (24, 28, 84)); circ(im, (x, y), r, LILAC, 9)
    for k in range(6): a = -math.pi / 2 + (k + 1) * math.pi / 3; p = (x + r * .74 * math.cos(a), y + r * .74 * math.sin(a)); circ(im, p, r * .16, c if k + 1 == h else mix(c, DARK, .55) if k + 1 < h else (60, 60, 120)); T(im, str(k + 1), p[0], p[1], max(12, int(r * .2)), INK if k + 1 <= h else LILAC, 'anton')
    a = -math.pi / 2 + (h - 1 + eo(clamp(t / 1.2))) * math.pi / 3; line(im, (x, y), (x + r * .5 * math.cos(a), y + r * .5 * math.sin(a)), c, r * .07); circ(im, (x, y), r * .09, c)
def celz(im, x, y, s=1.0, fn=None):
    """celular em pé"""
    rrect(im, x - 130 * s, y - 250 * s, x + 130 * s, y + 250 * s, 34 * s, INK); rrect(im, x - 116 * s, y - 230 * s, x + 116 * s, y + 230 * s, 20 * s, (34, 40, 96)); fn(im) if fn else None

# ---------- replay medieval: campo da Andaluzia, nobre fujão, genetes, bichos do curral
@lru_cache(4)
def _andal(k):
    im = grad_(*[((116, 184, 220), (250, 226, 170)), ((92, 40, 60), (248, 160, 84)), ((250, 206, 130), (252, 236, 200))][k]); circ(im, (1700, 210), 84, (255, 240, 190)); c = [(214, 172, 104), (170, 96, 60), (222, 178, 110)][k]
    [poly(im, [(x - 520, 720), (x - 180, 720 - h * .8), (x, 720 - h), (x + 240, 720 - h * .6), (x + 560, 720)], mix(c, (250, 226, 170) if k != 1 else (248, 160, 84), .45)) for x, h in ((260, 260), (1000, 200), (1640, 280))]
    f = mix(c, INK, .32); rrect(im, 1420, 380, 1700, 470, 0, f); [rrect(im, x, 340, x + 44, 470, 0, f) for x in (1410, 1530, 1666)]; [rrect(im, x + a, 326, x + a + 12, 344, 0, f) for x in (1410, 1530, 1666) for a in (0, 16, 32)]
    bgfill_(im, c, 700); bgfill_(im, mix(c, INK, .1), 800); r = np.random.RandomState(9); [ell(im, (r.uniform(0, W), r.uniform(720, 1060)), r.uniform(14, 44), r.uniform(4, 9), mix(c, INK, .2)) for _ in range(40)]; [(ell(im, (x, y - 30), 46, 40, (104, 128, 72)), rrect(im, x - 5, y - 6, x + 5, y + 18, 0, (90, 64, 44))) for x, y in ((90, 726), (560, 716), (1230, 720), (1860, 730))]; return im
def andal(im, t=0.0, k=0): im[:] = _andal(k)
def poeira(im, x, y, s=1.0, t=0.0, n=6, c=(236, 206, 156)): [circ(im, (x - (30 * k + 34 * ((t * 2 + k * .37) % 1)) * s, y - (8 + 16 * (k % 3) + 26 * ((t * 2 + k * .37) % 1)) * s), (14 + 18 * ((t * 2 + k * .37) % 1)) * s, c) for k in range(n)]
def fujao(im, x, y, s=1.0, t=0.0, d=1, act='corre', c=(150, 40, 60)):
    """nobre fujão de corpo inteiro: elmo torto, capa e bandeirola. act: corre | posa | treme"""
    z = math.sin(t * 13); j = 10 * abs(z) if act == 'corre' else 0; tr = 5 * math.sin(t * 46) if act == 'treme' else 0; le = 34 if act == 'corre' else 0; f = lambda a, b: (x + (d * a + tr) * s, y + (b - j) * s); m = (158, 166, 180)
    if act == 'corre': [pline(im, [f(-8 + 6 * e, -112), f(24 * e * z + 26, -66), f(58 * e * z - (26 if e * z < 0 else 0), -12 - (36 if e * z < 0 else 0))], (96, 102, 118), 25 * s) for e in (-1, 1)]; poly(im, [f(8, -246), f(-26, -240), f(-120 - 14 * z, -190 + 18 * z), f(-132, -120 - 16 * z), f(-30, -130)], c)
    else: [line(im, f(17 * e, -104), f(19 * e, -12), (96, 102, 118), 25 * s) for e in (-1, 1)]; [ell(im, f(19 * e + 8, -7), 23 * s, 9 * s, (60, 50, 50)) for e in (-1, 1)]; poly(im, [f(-34, -246), f(24, -246), f(-10, -80), f(-78, -50)], c)
    poly(im, [f(le - 40, -250), f(le + 38, -250), f(40, -96), f(-44, -96)], m); poly(im, [f(le - 22, -246), f(le + 26, -246), f(30, -84), f(-30, -84)], c); (line(im, f(le * .6 - 2, -226), f(6, -130), GOLD, 9 * s), line(im, f(le * .6 - 26, -186), f(le * .4 + 30, -186), GOLD, 9 * s)); line(im, f(-38, -112), f(40, -112), (90, 60, 40), 10 * s)
    if act == 'corre': H1, H2 = f(le + 60, -286 - 20 * z), f(-20, -300 + 20 * z)
    elif act == 'posa': H1, H2 = f(70, -346), f(-62, -170)
    else: H1, H2 = f(14, -268), f(-6, -262)
    line(im, f(le - 34, -236), H2, mix(m, INK, .2), 21 * s); circ(im, H2, 12 * s, SKINS[3]); hy = -300; hx = le * 1.5; circ(im, f(hx, hy), 34 * s, SKINS[3]); med = act != 'posa'
    [ell(im, f(hx + 8 + e * 12, hy - 2), (8 if med else 5) * s, (10 if med else 6) * s, WHITE if med else INK) for e in (-1, 1)]; [circ(im, f(hx + 10 + e * 12, hy - 2), 4 * s, INK) for e in (-1, 1) if med]; (ell(im, f(hx + 10, hy + 18), 11 * s, (7 + 5 * abs(z)) * s, (120, 36, 44)) if med else arc(im, f(hx + 8, hy + 10), 12 * s, 7 * s, 20, 160, (120, 36, 44), 4 * s)); pline(im, [f(hx - 8, hy + 8), f(hx + 9, hy + 5), f(hx + 26, hy + 8)], (110, 74, 48), 7 * s)
    a = (-16 + 6 * z) * d if act == 'corre' else 0; o = f(hx, hy); E_ = lambda L: xf([(d * p, q) for p, q in L], o[0], o[1], s, a); poly(im, E_([(-38, -10), (-30, -40), (0, -60), (30, -40), (38, -10)]), (184, 192, 206)); poly(im, E_([(-42, -14), (42, -14), (42, -4), (-42, -4)]), (140, 148, 164)); pline(im, E_([(0, -58), (-22, -92), (-62, -84)]), RED, 13 * s)
    line(im, f(le + 34, -236), H1, m, 21 * s); circ(im, H1, 12 * s, SKINS[3])
    if act == 'posa': espada(im, H1[0], H1[1], .72 * s, 14 * d)
    if med: [gota(im, f(hx - 40 - 26 * k - 30 * ((t * 2 + k * .4) % 1), 0)[0], f(0, hy - 30 + 22 * k)[1], .13 * s) for k in range(3)]
    if act == 'corre': poeira(im, f(-50, 0)[0], y, s * .9, t) if d > 0 else [circ(im, (x + (40 + 30 * k + 34 * ((t * 2 + k * .37) % 1)) * s, y - (8 + 16 * (k % 3)) * s), (14 + 18 * ((t * 2 + k * .37) % 1)) * s, (236, 206, 156)) for k in range(6)]
def genete(im, x, y, s=1.0, t=0.0, d=1, c=(240, 236, 224), cc=(120, 78, 50)):
    """cavaleiro africano leve (genete), a galope, com lança e escudo"""
    z = math.sin(t * 10); u = 8 * abs(z); f = lambda a, b: (x + d * a * s, y + (b - u) * s); [pline(im, [f(a, -96), f(a + q * (30 + 26 * z * e), -54), f(a + q * (64 + 34 * z * e), -14)], mix(cc, INK, .2 * (e < 0)), 15 * s) for a, q, e in ((-74, -1, 1), (-56, -1, -1), (70, 1, 1), (88, 1, -1))]
    poly(im, spl([f(-110, -130), f(-40, -148), f(50, -140), f(108, -138), f(108, -92), f(30, -80), f(-70, -84), f(-112, -100), f(-110, -130)], 5), cc); poly(im, [f(64, -140), f(116, -222), f(136, -236), f(196, -196), f(188, -174), f(146, -184), f(112, -100)], cc); poly(im, [f(60, -144), f(104, -226), f(122, -246), f(96, -210), f(50, -140)], (40, 28, 26)); circ(im, f(150, -206), 5 * s, INK); pline(im, [f(-108, -126), f(-160, -134 + 12 * z), f(-196, -104 + 16 * z)], (40, 28, 26), 17 * s); poly(im, [f(-34, -152), f(44, -150), f(34, -112), f(-28, -112)], (196, 60, 50))
    pline(im, [f(6, -160), f(36, -122), f(20, -78)], mix(c, INK, .1), 20 * s); poly(im, [f(-26, -150), f(32, -150), f(24, -246), f(-20, -246)], c); poly(im, [f(-22, -240), f(4, -244), f(-60 - 10 * z, -160), f(-86, -172 + 10 * z)], (60, 110, 130)); line(im, f(24, -174), f(-26, -172), (196, 60, 50), 9 * s); circ(im, f(4, -274), 29 * s, SKINS[0]); ell(im, f(2, -296), 36 * s, 19 * s, WHITE); ell(im, f(0, -308), 24 * s, 13 * s, (226, 226, 220)); [circ(im, f(10 + 11 * e, -272), 4 * s, INK) for e in (-1, 1)]; line(im, f(4, -262), f(26, -262), (60, 30, 26), 4 * s)
    line(im, f(-70, -236), f(190, -262), BROWN, 9 * s); poly(im, [f(190, -274), f(232, -264), f(190, -250)], SILVER); line(im, f(18, -232), f(56, -250), c, 17 * s); circ(im, f(58, -250), 10 * s, SKINS[0]); ell(im, f(-14, -196), 32 * s, 38 * s, (214, 160, 60)); ell(im, f(-14, -196), 12 * s, 15 * s, (150, 60, 40)); poeira(im, f(-120, 0)[0], y, .8 * s, t) if d > 0 else [circ(im, (x + (130 + 34 * k) * s, y - 14 * s), (18 + 10 * (k % 2)) * s, (236, 206, 156)) for k in range(4)]
def tavao(im, x, y, s=1.0, t=0.0):
    """mutuca: mosca grande"""
    a = 24 * math.sin(t * 40); [ell(im, (x - 12 * s, y - 22 * s), 34 * s, 13 * s, (210, 226, 236), e * 24 + a * e) for e in (-1, 1)]; ell(im, (x, y), 30 * s, 17 * s, (60, 50, 50)); [line(im, (x + b * s, y - 14 * s), (x + b * s, y + 14 * s), GOLD, 5 * s) for b in (-14, -2)]; circ(im, (x + 30 * s, y - 2 * s), 14 * s, (120, 40, 40)); line(im, (x - 30 * s, y), (x - 48 * s, y + 3 * s), INK, 5 * s)
def boiz(im, x, y, s=1.0, t=0.0, d=1, c=(150, 90, 54), bz=False):
    """boi (ou bezerro: bz) correndo"""
    z = math.sin(t * 12); f = lambda a, b: (x + d * a * s, y + (b - 8 * abs(z)) * s); [pline(im, [f(a, -80), f(a + 26 * z * e, -44), f(a + 48 * z * e, -8)], mix(c, INK, .22 * (e < 0)), 24 * s) for a, e in ((-76, 1), (-52, -1), (54, 1), (78, -1))]; poly(im, spl([f(-116, -130), f(-50, -168), f(60, -172), f(110, -150), f(104, -92), f(0, -70), f(-104, -82), f(-116, -130)], 6), c); ell(im, f(-30, -120), 34 * s, 24 * s, (240, 224, 200)); ell(im, f(140, -168), 46 * s, 33 * s, c, 18 * d); ell(im, f(172, -156), 22 * s, 19 * s, (236, 190, 166)); [circ(im, f(140 + 20 * e, -182), 9 * s, WHITE) for e in (0, 1)]; [circ(im, f(142 + 20 * e, -182), 5 * s, INK) for e in (0, 1)]
    if not bz: [arc(im, f(118 + 26 * e, -204), 24 * s, 26 * s, 180 if d > 0 else 270, 280 if d > 0 else 360, (240, 232, 210), 10 * s) for e in (0, 1)]
    [ell(im, f(110, -180), 24 * s, 11 * s, mix(c, INK, .2), -30 * d)]; pline(im, [f(-112, -134), f(-150, -196 + 12 * z), f(-138, -236 + 14 * z)], mix(c, INK, .2), 10 * s); circ(im, f(-138, -240 + 14 * z), 13 * s, INK); ell(im, f(178, -140), 9 * s, 7 * s, (120, 40, 44)); poeira(im, f(-120, 0)[0], y, .8 * s, t) if d > 0 else None
def caoz(im, x, y, s=1.0, t=0.0, d=1, c=(196, 150, 96)):
    z = math.sin(t * 13); f = lambda a, b: (x + d * a * s, y + (b - 10 * abs(z)) * s); [pline(im, [f(a, -60), f(a + q * 34 * abs(z) + 8, -30), f(a + q * 62 * abs(z), -4)], mix(c, INK, .2 * k), 14 * s) for a, q, k in ((-60, -1, 0), (-46, -1, 1), (44, 1, 0), (58, 1, 1))]; ell(im, f(0, -78), 78 * s, 29 * s, c); ell(im, f(82, -112), 34 * s, 26 * s, c); ell(im, f(112, -104), 20 * s, 12 * s, c); circ(im, f(130, -108), 7 * s, INK); [ell(im, f(64 - 14 * e, -112), 12 * s, 26 * s, mix(c, INK, .3), 40 * d) for e in (0, 1)]; circ(im, f(90, -118), 6 * s, INK); pline(im, [f(112, -94), f(118, -80)], (230, 110, 120), 10 * s); pline(im, [f(-70, -90), f(-112, -120 + 10 * z), f(-120, -150 + 14 * z)], c, 11 * s)
def replayz(im, u, tx='REPLAY', c=RED):
    """moldura de transmissão com selo de replay"""
    [pline(im, [(x, y + 90 * b), (x, y), (x + 90 * a, y)], WHITE, 8) for x, y, a, b in ((90, 120, 1, 1), (1830, 120, -1, 1), (90, 840, 1, -1), (1830, 840, -1, -1))]; (circ(im, (150, 170), 17, c) if int(u * 2) % 2 == 0 else None); T(im, tx, 184, 170, 46, WHITE, 'anton', anchor='lc')
def tendam(im, x, y, s=1.0, c=(170, 50, 60)): poly(im, [(x - 150 * s, y), (x - 118 * s, y - 130 * s), (x, y - 220 * s), (x + 118 * s, y - 130 * s), (x + 150 * s, y)], c); [poly(im, [(x + a * s, y), (x + a * .78 * s, y - 130 * s), (x, y - 220 * s), (x + b * .78 * s, y - 130 * s), (x + b * s, y)], (240, 226, 196)) for a, b in ((-94, -40), (40, 94))]; poly(im, [(x - 26 * s, y), (x, y - 120 * s), (x + 26 * s, y)], INK); line(im, (x, y - 216 * s), (x, y - 270 * s), BROWN, 6 * s); poly(im, [(x, y - 270 * s), (x + 50 * s, y - 254 * s), (x, y - 238 * s)], GOLD)

# ---------- a confissão suspeita: capela que se ilumina a cada vela, casa medieval, diabo abandonado
@lru_cache(1)
def _capelam():
    im = np.zeros((H, W, 3), np.uint8); im[:] = grad_((34, 74, 80), (18, 46, 56))
    for j in range(17): [line(im, (120 * k + 60 * (j % 2), 50 * j), (120 * k + 60 * (j % 2), 50 * j + 50), (28, 62, 70), 3) for k in range(17)]; line(im, (0, 50 * j), (W, 50 * j), (28, 62, 70), 3)
    for x, cs in ((330, ((230, 84, 84), (250, 200, 80))), (1590, ((80, 150, 230), (120, 210, 150)))):
        P_ = lambda r, x=x: [(x - r, 560), (x - r, 270)] + [(x - r * math.cos(a), 270 - r * 1.25 * math.sin(a)) for a in np.linspace(0, math.pi, 24)] + [(x + r, 560)]
        poly(im, P_(122), (92, 120, 120)); poly(im, P_(100), cs[0]); [poly(im, xf([(-46, 0), (0, -58), (46, 0), (0, 58)], x, 260 + 118 * k, 1, 0), cs[1]) for k in range(3)]; line(im, (x, 146), (x, 560), (40, 60, 66), 8); [line(im, (x - 100, y), (x + 100, y), (40, 60, 66), 8) for y in (300, 430)]
    rrect(im, 0, 800, W, H, 0, (70, 62, 66)); [line(im, (960 + 120 * k, 800), (960 + 330 * k, H), (54, 48, 54), 5) for k in range(-9, 10)]; [line(im, (0, y), (W, y), (54, 48, 54), 5) for y in (838, 892, 970)]
    for x in (30, 1890): rrect(im, x - 60, 0, x + 60, 820, 0, (104, 128, 126)); rrect(im, x - 84, 60, x + 84, 96, 4, (124, 148, 144)); rrect(im, x - 84, 796, x + 84, 830, 4, (124, 148, 144))
    return im
def capelam(im, t=0.0, n=6):
    """capela medieval; n = quantas das 6 velas já iluminam (0 a 6)"""
    im[:] = (_capelam() * (.42 + .097 * n)).astype(np.uint8); layer(im, .05 + .022 * n, lambda v: [poly(v, [(x - 90, 180), (x + 90, 180), (x + e * 330 + 200, 900), (x + e * 330 - 200, 900)], c) for x, e, c in ((330, 1, (255, 200, 150)), (1590, -1, (170, 220, 255)))])
def velam(im, x, y, s=1.0, t=0.0, on=True, c=YELLOW, h=170):
    """vela grossa em castiçal; on acende"""
    poly(im, [(x - 60 * s, y), (x + 60 * s, y), (x + 34 * s, y - 22 * s), (x - 34 * s, y - 22 * s)], mix(GOLD, INK, .15)); rrect(im, x - 30 * s, y - (22 + h) * s, x + 30 * s, y - 20 * s, 8 * s, (246, 236, 214) if on else (150, 156, 156)); ell(im, (x, y - (22 + h) * s), 30 * s, 9 * s, (255, 248, 228) if on else (170, 176, 176)); line(im, (x, y - (22 + h) * s), (x, y - (42 + h) * s), INK, 5 * s)
    if on: aura(im, x, y - (70 + h) * s, 70 * s, c, t + x, .8); chama_(im, x, y - (34 + h) * s, .62 * s, t + x)
def seisv(im, x0, x1, y, n, t=0.0, s=1.0, cs=None): [velam(im, lerp(x0, x1, k / 5), y, s, t, k < n, (cs or [YELLOW] * 6)[k]) for k in range(6)]
def aureola(im, x, y, r, t=0.0, a=1.0): layer(im, a, lambda v: (ell(v, (x, y + 4 * math.sin(t * 3)), r, r * .3, YELLOW), ell(v, (x, y + 4 * math.sin(t * 3)), r * .74, r * .17, DARK)))
def casam(im, x, y, s=1.0, luz=True, ab=0.0):
    """casa medieval de madeira e telhado inclinado; ab abre a porta"""
    rrect(im, x - 190 * s, y - 250 * s, x + 190 * s, y, 0, (224, 208, 176)); [line(im, (x + a * s, y - 250 * s), (x + b * s, y), (110, 72, 50), 13 * s) for a, b in ((-184, -184), (184, 184), (-184, -60), (184, 60))]; line(im, (x - 190 * s, y - 130 * s), (x + 190 * s, y - 130 * s), (110, 72, 50), 13 * s)
    poly(im, [(x - 236 * s, y - 240 * s), (x + 236 * s, y - 240 * s), (x + 96 * s, y - 430 * s), (x - 96 * s, y - 430 * s)], (150, 66, 60)); [line(im, (x - (206 - 34 * k) * s, y - (276 + 46 * k) * s), (x + (206 - 34 * k) * s, y - (276 + 46 * k) * s), (120, 50, 48), 6 * s) for k in range(3)]
    rrect(im, x - 46 * s, y - 128 * s, x + 46 * s, y, 8 * s, (255, 214, 130) if luz else INK); rrect(im, x - 46 * s, y - 128 * s, x + (46 - 74 * ab) * s, y, 8 * s, (120, 78, 52)); [rrect(im, x + e * 118 * s - 28 * s, y - 214 * s, x + e * 118 * s + 28 * s, y - 158 * s, 4, (255, 220, 140) if luz else INK) for e in (-1, 1)]
def fogom(im, x0, x1, y, t=0.0, s=1.0): [chama_(im, lerp(x0, x1, k / 7), y, s * (1.2 + .5 * (k % 3)), t + k) for k in range(8)]
def degrauz(im, x, y, w, h, c, tx, q=1.0): layer(im, q, lambda v: (rrect(v, x, y, x + w, 850, 6, mix(c, INK, .35)), rrect(v, x, y, x + w, y + 26, 4, c), T(v, tx, x + w / 2, y + 76, 50, WHITE, 'anton', maxw=int(w - 20))))
def crachaz(im, x, y, s=1.0, nm='', c=YELLOW, fn=None): rrect(im, x - 200 * s, y - 260 * s, x + 200 * s, y + 260 * s, 26 * s, PERG); rrect(im, x - 200 * s, y - 260 * s, x + 200 * s, y - 190 * s, 26 * s, c); rrect(im, x - 40 * s, y - 238 * s, x + 40 * s, y - 214 * s, 12 * s, INK); fn(im) if fn else None; rrect(im, x - 180 * s, y + 150 * s, x + 180 * s, y + 236 * s, 10 * s, INK); T(im, nm, x, y + 193 * s, 56 * s, c, 'anton', maxw=int(330 * s))

# ---------- seis flechas: Petrarca, Laura, Provença, coração alvejado, calendário, olhar que prende
def louro(im, x, y, r, s=1.0, c=(96, 170, 84)): [ell(im, (x + r * math.cos(a), y + r * math.sin(a)), 15 * s, 7 * s, c if k % 2 else mix(c, WHITE, .25), math.degrees(a) + 90 + (28 if k % 2 else -28)) for k, a in enumerate(np.linspace(math.pi * 1.04, math.pi * 1.96, 11))]
def petr(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro', i=0):
    """Petrarca: túnica e capuz vermelhos, coroa de louros"""
    r = mdv(im, x, y, s, 'petra', act, d, t, mood, 0, i); hy = y + (-300 + 2 * math.sin(t * 6 + i) + (74 if act == 'joelho' else 0)) * s; pline(im, [(x + 37 * s * math.cos(a), hy + 37 * s * math.sin(a)) for a in np.linspace(math.pi * .84, math.pi * 2.16, 22)], (176, 48, 56), 17 * s); louro(im, x, hy - 2 * s, 42 * s, s); return r
def laura(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro', i=0):
    """Laura: vestido verde e grinalda de flores"""
    r = mdv(im, x, y, s, 'laura', act, d, t, mood, 0, i); hy = y + (-300 + 2 * math.sin(t * 6 + i)) * s; [circ(im, (x + 35 * s * math.cos(a), hy + 35 * s * math.sin(a)), 8 * s, c) for a, c in zip(np.linspace(math.pi * 1.12, math.pi * 1.88, 7), (WHITE, (180, 130, 220), YELLOW, (240, 130, 160), WHITE, (180, 130, 220), YELLOW))]; return r
@lru_cache(3)
def _provz(k):
    c1, c2, m1, m2, g = (((110, 180, 226), (250, 226, 206), (150, 160, 200), (124, 170, 130), (150, 180, 96)), ((92, 48, 120), (255, 170, 120), (130, 84, 140), (104, 88, 120), (120, 110, 90)), ((18, 16, 58), (86, 58, 120), (52, 44, 96), (40, 50, 84), (38, 56, 70)))[k]
    im = grad_(c1, c2).copy(); r = np.random.RandomState(4)
    if k == 2: [circ(im, (r.uniform(0, W), r.uniform(0, 460)), r.uniform(1.4, 3.6), WHITE) for _ in range(110)]
    circ(im, (1800, 300), 58, ((255, 246, 200), (255, 226, 150), (244, 240, 214))[k])
    poly(im, [(0, 640)] + [(x, 560 - 90 * math.sin(x / 260) - 40 * math.sin(x / 97)) for x in range(0, W + 40, 40)] + [(W, 900), (0, 900)], m1); poly(im, [(0, 700)] + [(x, 660 - 46 * math.sin(x / 330 + 2)) for x in range(0, W + 40, 40)] + [(W, 960), (0, 960)], m2)
    for a, h in ((300, 90), (372, 130), (440, 76), (500, 104)): rrect(im, a, 640 - h, a + 66, 650, 0, mix((226, 200, 170), c1, (.05, .3, .6)[k])); poly(im, [(a - 6, 640 - h), (a + 72, 640 - h), (a + 33, 602 - h)], mix((180, 90, 70), c1, (.05, .3, .6)[k])); rrect(im, a + 26, 660 - h, a + 40, 682 - h, 3, (255, 220, 140))
    rrect(im, 0, 700, W, H, 0, g)
    for j in range(-11, 12): poly(im, [(960 + 46 * j, 704), (960 + 46 * j + 20, 704), (960 + 250 * j + 100, H), (960 + 250 * j, H)], mix((150, 104, 200), INK, (0, .22, .5)[k])); poly(im, [(960 + 46 * j + 4, 704), (960 + 46 * j + 9, 704), (960 + 250 * j + 44, H), (960 + 250 * j + 20, H)], mix((186, 144, 226), INK, (0, .22, .5)[k]))
    for x, h in ((90, 330), (176, 260), (1800, 350), (1716, 250)): poly(im, [(x + 34 * math.sin(a) * (1 - .3 * math.cos(a)), 760 - h / 2 - h / 2 * math.cos(a)) for a in np.linspace(0, 6.28, 30)], mix((46, 96, 70), INK, (0, .25, .5)[k])); rrect(im, x - 6, 756, x + 6, 790, 0, (84, 60, 46))
    return im
def provz(im, t=0.0, k=0): im[:] = _provz(k)
def corz(im, x, y, s, c=RED): poly(im, [(x + 16 * math.sin(a) ** 3 * 10 * s, y - (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * 10 * s) for a in np.linspace(0, 6.28, 60)], c)
FLP = ((-70, -60, 24), (72, -66, 152), (-104, -8, 6), (100, 4, 176), (-30, 44, -34), (36, 50, 214))
def coraf(im, x, y, s=1.0, n=0, t=0.0, cs=None):
    """coração alvejado: n flechas cravadas (0 a 6)"""
    b = 1 + .03 * math.sin(t * 5); corz(im, x, y, 1.12 * s * b, mix(RED, INK, .35)); corz(im, x, y, s * b, RED); ell(im, (x - 74 * s, y - 62 * s), 30 * s, 18 * s, (255, 150, 156), -35)
    for k in range(min(6, n)): a, bb, an = FLP[k]; flecha(im, (x + a * s, y + bb * s), an, 1.15 * s, (cs or [YELLOW] * 6)[k]); circ(im, (x + a * s, y + bb * s), 7 * s, mix(RED, INK, .5))
def calz(im, x, y, s=1.0, top='', tx='', c=RED, q=1.0): layer(im, q, lambda v: (rrect(v, x - 150 * s, y - 150 * s, x + 150 * s, y + 160 * s, 18 * s, WHITE), rrect(v, x - 150 * s, y - 150 * s, x + 150 * s, y - 76 * s, 18 * s, c), [rrect(v, x + e * 80 * s - 10 * s, y - 176 * s, x + e * 80 * s + 10 * s, y - 126 * s, 8 * s, SILVER) for e in (-1, 1)], T(v, top, x, y - 112 * s, int(40 * s), WHITE, 'bold'), T(v, tx, x, y + 40 * s, int(130 * s), INK, 'anton', maxw=int(260 * s))))
def olhosb(im, x, y, s=1.0, t=0.0, dx=0.0, c=(70, 150, 110)):
    """dois olhos bonitos, com cílios"""
    ab = .1 if t % 3.7 < .13 else 1
    for e in (-1, 1): X = x + e * 200 * s; [line(im, (X + 130 * s * math.cos(a), y - 74 * s * math.sin(a)), (X + 172 * s * math.cos(a), y - 122 * s * math.sin(a)), INK, 9 * s) for a in np.linspace(.35, 2.79, 7)]; olho(im, X, y, s, c, dx, ab); pline(im, [(X - 130 * s, y - 150 * s), (X, y - 190 * s), (X + 130 * s, y - 150 * s)], (150, 104, 60), 16 * s)
def cordaz(im, a, b, t=0.0, c=(214, 176, 110), n=26): P_ = [(lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n) + 40 * math.sin(math.pi * k / n) + 5 * math.sin(t * 4 + k)) for k in range(n + 1)]; pline(im, P_, c, 16); [line(im, (p[0] - 5, p[1] - 7), (p[0] + 5, p[1] + 7), mix(c, INK, .35), 4) for p in P_[1:-1]]
def folhav(im, x, y, s=1.0, a=0.0): poly(im, xf([(-60, -80), (60, -80), (60, 80), (-60, 80)], x, y, s, a), PERG); [line(im, *xf([(-42, -56 + 18 * k), (42 - 14 * (k % 3), -56 + 18 * k)], x, y, s, a), (150, 120, 100), 5 * s) for k in range(7)]

# ---------- o tempo que atualiza: Camões, quatro estações, barra de atualização, celular da expectativa
def camz(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro', i=0, lou=True):
    """Camões: gibão escuro, gola de rufos, barba ruiva, um olho fechado, louros"""
    r = mdv(im, x, y, s, 'camo', act, d, t, mood, 0, i); hy = y + (-300 + 2 * math.sin(t * 6 + i) + (74 if act == 'joelho' else 0)) * s; sk = SKINS[3]; hc = (122, 70, 40)
    poly(im, [(x + 36 * s * math.cos(a), hy + 6 * s + 38 * s * math.sin(a)) for a in np.linspace(.12, math.pi - .12, 18)] + [(x - 20 * s, hy + 12 * s), (x + 24 * s * d, hy + 8 * s)], hc); ell(im, (x + d * 7 * s, hy + 18 * s), 9 * s, (3.5 + (4 * abs(math.sin(t * 6 + i)) if act == 'fala' else 0)) * s, (130, 40, 48)); line(im, (x + d * 7 * s - 14 * s, hy + 10 * s), (x + d * 7 * s + 14 * s, hy + 10 * s), hc, 5 * s)
    ex = x + d * 18 * s; ell(im, (ex, hy - 2 * s), 8 * s, 9 * s, sk); arc(im, (ex, hy - 4 * s), 7 * s, 4 * s, 10, 170, INK, 4 * s)
    [ell(im, (x + a * s, hy + 44 * s), 11 * s, 13 * s, WHITE if k % 2 else (226, 230, 238)) for k, a in enumerate(range(-36, 37, 12))]
    if lou: louro(im, x, hy - 2 * s, 38 * s, .95 * s)
    return r
ESTC = (((168, 190, 214), (236, 242, 248), (238, 244, 250), (222, 232, 242)), ((118, 190, 232), (238, 240, 214), (112, 178, 88), (90, 156, 76)), ((70, 160, 226), (255, 230, 160), (196, 190, 90), (170, 168, 74)), ((196, 150, 120), (250, 214, 160), (190, 130, 70), (164, 104, 56)))
@lru_cache(4)
def _estac(k):
    c1, c2, g1, g2 = ESTC[k]; im = grad_(c1, c2).copy(); r = np.random.RandomState(6)
    if k: circ(im, (1660, 220), 64 + 14 * (k == 2), ((0, 0, 0), (255, 246, 190), (255, 236, 120), (255, 214, 140))[k])
    poly(im, [(0, 690)] + [(x, 610 - 70 * math.sin(x / 300 + .6) - 30 * math.sin(x / 110)) for x in range(0, W + 40, 40)] + [(W, H), (0, H)], mix(g1, c1, .4)); poly(im, [(0, 760)] + [(x, 730 - 30 * math.sin(x / 420 + 1)) for x in range(0, W + 40, 40)] + [(W, H), (0, H)], g1); rrect(im, 0, 860, W, H, 0, g2)
    tx, ty = 330, 800; tr = (96, 68, 52); pline(im, [(tx, ty), (tx + 6, ty - 150), (tx - 4, ty - 280)], tr, 40)
    B = [((tx, ty - 200), (tx - 130, ty - 330)), ((tx, ty - 220), (tx + 140, ty - 350)), ((tx - 4, ty - 270), (tx - 50, ty - 430)), ((tx - 4, ty - 270), (tx + 60, ty - 440)), ((tx - 70, ty - 270), (tx - 170, ty - 290)), ((tx + 80, ty - 290), (tx + 180, ty - 300))]; [line(im, a, b, tr, 17) for a, b in B]
    if k == 0: [line(im, (a[0], a[1] - 9), (b[0], b[1] - 9), WHITE, 8) for a, b in B]; [circ(im, (r.uniform(0, W), r.uniform(0, 860)), r.uniform(3, 7), WHITE) for _ in range(130)]
    else:
        L_ = ((0, 0, 0), (124, 190, 90), (64, 140, 70), (226, 130, 50))[k]
        for _ in range(170): a, q = r.uniform(0, 6.28), r.uniform(0, 1) ** .5; circ(im, (tx + 190 * q * math.cos(a), ty - 350 + 130 * q * math.sin(a)), r.uniform(18, 36), mix(L_, WHITE if r.rand() > .5 else INK, r.uniform(0, .2)))
        if k == 1: [circ(im, (tx + 180 * math.cos(a) * q, ty - 350 + 122 * math.sin(a) * q), 9, (255, 180, 210)) for a, q in zip(r.uniform(0, 6.28, 40), r.uniform(.1, 1, 40))]; [flor(im, r.uniform(0, W), r.uniform(790, 850), 15, c) for c in ((255, 180, 210), YELLOW, WHITE) * 9]
        if k == 3: [ell(im, (r.uniform(60, 700), r.uniform(790, 860)), 14, 7, (226, 130, 50), r.uniform(0, 180)) for _ in range(40)]
    return im
def estac(im, t=0.0, q=1.0):
    """paisagem que troca de estação: 0 inverno, 1 primavera, 2 verão, 3 outono (4 volta ao inverno)"""
    k = int(q) % 4; f = eio(ramp(q % 1, .55, .45)); im[:] = _estac(k) if f < .01 else cv2.addWeighted(_estac(k), 1 - f, _estac((k + 1) % 4), f, 0)
    if k == 0 and f < .6: [circ(im, ((j * 173 + 30 * math.sin(t + j)) % W, (j * 97 + t * 90) % 880), 4 + j % 4, WHITE) for j in range(46)]
def updz(im, x, y, w, q, tx='', c=GREEN):
    """barra de atualização"""
    rrect(im, x - w / 2, y - 24, x + w / 2, y + 24, 24, mix(DARK, WHITE, .18)); rrect(im, x - w / 2, y - 24, x - w / 2 + max(48, w * clamp(q)), y + 24, 24, c); T(im, tx or f'{int(100 * clamp(q))}%', x, y, 32, INK if q > .55 else WHITE, 'bold')
def setac(im, x, y, r, t=0.0, c=YELLOW): [(arc(im, (x, y), r, r, a, a + 130, c, r * .2), poly(im, [(x + r * math.cos(math.radians(a + 130)) + r * .32 * math.cos(math.radians(a + 130 + b)), y + r * math.sin(math.radians(a + 130)) + r * .32 * math.sin(math.radians(a + 130 + b))) for b in (0, 180)] + [(x + r * 1.0 * math.cos(math.radians(a + 162)), y + r * 1.0 * math.sin(math.radians(a + 162)))], c)) for a in (t * 90 % 360, t * 90 % 360 + 180)]

# ---------- o mundo quebrado: oficina, máquina do mundo, parafusos, vilão na boia, mar de contentamentos
@lru_cache(1)
def _oficina():
    im = grad_((58, 62, 78), (40, 42, 56)).copy()
    for x in range(0, W, 160): line(im, (x, 0), (x, 800), (50, 54, 68), 4)
    rrect(im, 90, 150, 560, 520, 12, (120, 84, 58)); [circ(im, (120 + 41 * i, 180 + 41 * j), 4, (90, 62, 44)) for i in range(11) for j in range(8)]
    line(im, (170, 210), (170, 400), (200, 60, 56), 26); line(im, (170, 400), (170, 480), SILVER, 12); martelo(im, 290, 230, .95, 0); [circ(im, (400, y), 34, SILVER, 14) for y in (240, 450)]; line(im, (400, 274), (400, 416), SILVER, 24)
    line(im, (500, 200), (500, 470), SILVER, 20); [line(im, (500, 215 + 22 * k), (522, 226 + 22 * k), SILVER, 7) for k in range(11)]
    rrect(im, 0, 800, W, 842, 0, (150, 100, 62)); rrect(im, 0, 842, W, H, 0, (112, 74, 48)); [line(im, (x, 842), (x, H), (96, 62, 40), 5) for x in range(120, W, 240)]
    poly(im, [(1640, 0), (1720, 0), (1700, 90), (1660, 90)], (70, 74, 90)); poly(im, [(1600, 150), (1760, 150), (1720, 80), (1640, 80)], (220, 170, 60)); return im
def oficina(im, t=0.0): im[:] = _oficina(); layer(im, .10 + .015 * math.sin(t * 9), lambda v: poly(v, [(1610, 150), (1750, 150), (2150, 900), (1100, 900)], (255, 230, 150)))
def paraf(im, x, y, s=1.0, a=0, c=SILVER, n=''):
    """parafuso com fenda; n = número na cabeça"""
    f = lambda L: xf(L, x, y, s, a); poly(im, f([(-15, 0), (15, 0), (15, 130), (0, 168), (-15, 130)]), mix(c, INK, .2)); [line(im, *f([(-21, 24 + 22 * k), (21, 14 + 22 * k)]), mix(c, WHITE, .3), 7 * s) for k in range(6)]; circ(im, f([(0, -14)])[0], 50 * s, mix(c, INK, .3)); circ(im, f([(0, -18)])[0], 46 * s, c)
    T(im, n, *f([(0, -18)])[0], int(58 * s), INK, 'anton') if n else line(im, *f([(-28, -18), (28, -18)]), INK, 9 * s)
def maqm(im, x, y, s=1.0, t=0.0, n=0, certo=False):
    """a máquina do mundo: globo com engrenagens; n = parafusos que já saltaram; certo = funcionando"""
    tr = 0 if certo else 5 * math.sin(t * 23) * (1 if t % 2.4 < .5 else .15); x += tr; g = t * (1.2 if certo else .9 * (1 if t % 2.4 > .5 else .1)); a = 0 if certo else 9
    engren(im, x - 250 * s, y + 130 * s, 92 * s, g, ORANGE); engren(im, x + 262 * s, y + 96 * s, 112 * s, -g * .8, (120, 170, 190)); engren(im, x + 190 * s, y - 190 * s, 66 * s, g * 1.3, YELLOW)
    pline(im, xf([(230 * math.cos(z), 230 * math.sin(z)) for z in np.linspace(-1.2, 1.9, 24)], x, y, s, a), GOLD, 20 * s); globe(im, x, y, 180 * s, -50 + t * (20 if certo else 7), -8 + a); rrect(im, x - 120 * s, y + 262 * s, x + 120 * s, y + 296 * s, 10 * s, (110, 74, 52)); line(im, xf([(0, 226)], x, y, s, a)[0], (x, y + 266 * s), GOLD, 22 * s)
    if not certo: smoke(im, x - 120 * s, y - 150 * s, .9 * s, t, (150, 150, 160)); pline(im, xf([(-60, -150), (-20, -90), (-70, -30), (-10, 30), (-50, 90)], x, y, s, 0), INK, 9 * s); [pline(im, xf([(0, 0), (12, 14), (0, 26), (14, 44)], x + 190 * s + 30 * k, y - 110 * s + 20 * k, s, 30 * k), YELLOW, 6 * s) for k in range(3) if t % 1.1 < .4]
    [paraf(im, x + (-330 + 132 * k) * s, y + 330 * s, .5 * s, 80 + 23 * k) for k in range(n)]
def vilao(im, x, y, s=1.0, t=0.0, suco=True):
    """o malandro: chapéu, bigode, óculos escuros, meio corpo"""
    sk = SKINS[3]; rrect(im, x - 70 * s, y - 120 * s, x + 70 * s, y, 26 * s, (92, 44, 96)); [line(im, (x - 60 * s, y - (100 - 26 * k) * s), (x + 60 * s, y - (100 - 26 * k) * s), (236, 226, 236), 9 * s) for k in range(4)]; hy = y - 170 * s; circ(im, (x, hy), 54 * s, sk); rrect(im, x - 76 * s, hy - 40 * s, x + 76 * s, hy - 26 * s, 6 * s, INK); rrect(im, x - 48 * s, hy - 92 * s, x + 48 * s, hy - 34 * s, 10 * s, INK); rrect(im, x - 48 * s, hy - 54 * s, x + 48 * s, hy - 40 * s, 0, RED)
    [rrect(im, x + e * 22 * s - 19 * s, hy - 18 * s, x + e * 22 * s + 19 * s, hy + 8 * s, 8 * s, INK) for e in (-1, 1)]; line(im, (x - 10 * s, hy - 8 * s), (x + 10 * s, hy - 8 * s), INK, 6 * s); [pline(im, [(x, hy + 20 * s), (x + e * 24 * s, hy + 26 * s), (x + e * 42 * s, hy + 10 * s)], INK, 10 * s) for e in (-1, 1)]; arc(im, (x, hy + 28 * s), 18 * s, 10 * s, 10, 170, (130, 40, 48), 6 * s)
    if suco: line(im, (x + 62 * s, y - 90 * s), (x + 120 * s, y - 130 * s), sk, 24 * s); poly(im, [(x + 96 * s, y - 210 * s), (x + 156 * s, y - 210 * s), (x + 144 * s, y - 120 * s), (x + 108 * s, y - 120 * s)], ORANGE); line(im, (x + 134 * s, y - 206 * s), (x + 156 * s, y - 256 * s), WHITE, 6 * s)
def boiav(im, x, y, s=1.0, t=0.0):
    """vilão boiando"""
    y += 12 * s * math.sin(t * 2); vilao(im, x, y + 20 * s, s, t); [ell(im, (x, y + 24 * s), 170 * s, 46 * s, (240, 90, 100)) , ell(im, (x, y + 14 * s), 96 * s, 20 * s, (92, 44, 96))]; [ell(im, (x + a * s, y + 34 * s), 24 * s, 26 * s, WHITE) for a in (-120, 0, 120)]
def ondam(im, y, t=0.0, c=(40, 130, 180)): [poly(im, [(0, H)] + [(q, y + 34 * k + 16 * math.sin(q / 90 + t * (1.6 - .3 * k) + k)) for q in range(0, W + 30, 30)] + [(W, H)], mix(c, WHITE, .24 - .12 * k)) for k in range(3)]
def boma(im, x, y, s=1.0, t=0.0, i=1, peso=True):
    """gente boa carregando o peso"""
    mdv(im, x, y, s, 'povo', 'alto', 1, t, 'triste', 0, i)
    if peso: b = 4 * math.sin(t * 7); poly(im, xf([(-120, 0), (-134, -70), (-70, -128), (50, -134), (128, -76), (116, 0)], x, y - 344 * s + b, s, 0), (120, 124, 136)); pline(im, xf([(-60, -100), (-30, -60), (-52, -24)], x, y - 344 * s + b, s, 0), (90, 94, 106), 7 * s)

# ---------- verão x pessoa amada: ringue, sol lutador, Shakespeare, a pessoa sem rosto, a Morte de capuz
def shk(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro', i=0):
    """Shakespeare em versão nossa: gibão vinho, gola lisa, testa alta, bigode e cavanhaque"""
    r = mdv(im, x, y, s, 'shak', act, d, t, mood, 0, i); hy = y + (-300 + 2 * math.sin(t * 6 + i)) * s; hc = (96, 62, 40); sk = SKINS[3]
    poly(im, [(x + 34 * s * math.cos(a), hy - 4 * s + 34 * s * math.sin(a)) for a in np.linspace(math.pi * 1.05, math.pi * 1.95, 16)], sk); [ell(im, (x + e * 34 * s, hy + 10 * s), 14 * s, 30 * s, hc) for e in (-1, 1)]; [pline(im, [(x + d * 7 * s, hy + 12 * s), (x + d * 7 * s + e * 14 * s, hy + 15 * s)], hc, 6 * s) for e in (-1, 1)]; ell(im, (x + d * 7 * s, hy + 31 * s), 7 * s, 9 * s, hc)
    poly(im, [(x - 46 * s, hy + 56 * s), (x - 30 * s, hy + 38 * s), (x + 30 * s, hy + 38 * s), (x + 46 * s, hy + 56 * s), (x, hy + 74 * s)], (246, 244, 238)); line(im, (x, hy + 46 * s), (x, hy + 72 * s), (206, 206, 214), 4 * s); circ(im, (x + 33 * s, hy + 26 * s), 5 * s, GOLD); return r
def luva_(im, x, y, s, c=RED, d=1): circ(im, (x, y), 34 * s, c); circ(im, (x - d * 20 * s, y - 16 * s), 16 * s, c); rrect(im, x - 26 * s, y + 24 * s, x + 26 * s, y + 46 * s, 6 * s, WHITE)
def solz(im, x, y, s=1.0, t=0.0, mood='riso', luva=False, d=1):
    """o sol como personagem; mood riso | raiva | triste | tonto"""
    [poly(im, xf([(-20, -118), (20, -118), (0, -176 - 10 * math.sin(t * 4 + k))], x, y, s, 30 * k + t * 14), (255, 176, 40)) for k in range(12)]; circ(im, (x, y), 112 * s, (255, 176, 40)); circ(im, (x, y), 100 * s, (255, 214, 80)); [circ(im, (x + e * 62 * s, y + 20 * s), 17 * s, (255, 170, 90)) for e in (-1, 1)]
    for e in (-1, 1):
        if mood == 'tonto': [line(im, (x + e * 36 * s - 14 * s, y - 22 * s + a * 14 * s), (x + e * 36 * s + 14 * s, y - 22 * s - a * 14 * s), INK, 8 * s) for a in (-1, 1)]
        else: ell(im, (x + e * 36 * s, y - 18 * s), 11 * s, 16 * s, INK); circ(im, (x + e * 36 * s + 4 * s, y - 24 * s), 4 * s, WHITE)
        if mood == 'raiva': line(im, (x + e * 14 * s, y - 40 * s), (x + e * 56 * s, y - 58 * s), INK, 9 * s)
    arc(im, (x, y + (24 if mood == 'riso' else 58) * s), 36 * s, 26 * s, *((10, 170) if mood == 'riso' else (195, 345)), INK, 9 * s)
    if luva: [luva_(im, x + e * 170 * s, y + (30 + 12 * math.sin(t * 6 + e)) * s, 1.25 * s, RED, e) for e in (-1, 1)]
def voce(im, x, y, s=1.0, t=0.0, luva=False, q=1.0, c=(255, 226, 150)):
    """a pessoa amada: silhueta clara, sem rosto, porque o poema não diz quem é"""
    aura(im, x, y - 190 * s, 170 * s, c, t, .5 * q); hy = y - 300 * s; poly(im, [(x - 46 * s, y - 236 * s), (x + 46 * s, y - 236 * s), (x + 70 * s, y - 120 * s), (x + 58 * s, y), (x - 58 * s, y), (x - 70 * s, y - 120 * s)], c); circ(im, (x, hy), 40 * s, c); [line(im, (x + e * 48 * s, y - 226 * s), (x + e * (92 if luva else 78) * s, y - (206 if luva else 130) * s), c, 24 * s) for e in (-1, 1)]; coracao(im, x, y - 186 * s, .52 * s, RED); T(im, '?', x, hy, int(52 * s), (170, 120, 50), 'anton')
    if luva: [luva_(im, x + e * 104 * s, y - (222 + 10 * math.sin(t * 6 + e)) * s, .8 * s, BLUE, e) for e in (-1, 1)]
def mortez(im, x, y, s=1.0, t=0.0, mood='neutro'):
    """a Morte de desenho animado: capuz, caveira simpática e foice"""
    y += 8 * s * math.sin(t * 2); c = (52, 44, 74); line(im, (x + 92 * s, y), (x + 92 * s, y - 380 * s), (120, 84, 56), 12 * s); poly(im, [(x + 92 * s, y - 384 * s), (x + 30 * s, y - 410 * s), (x - 60 * s, y - 388 * s), (x - 110 * s, y - 330 * s), (x - 40 * s, y - 358 * s), (x + 92 * s, y - 352 * s)], SILVER)
    poly(im, [(x - 60 * s, y - 250 * s), (x, y - 350 * s), (x + 60 * s, y - 250 * s), (x + 84 * s, y - 6 * s), (x + 48 * s, y - 24 * s), (x + 16 * s, y - 2 * s), (x - 16 * s, y - 24 * s), (x - 48 * s, y - 2 * s), (x - 84 * s, y - 20 * s)], c); ell(im, (x, y - 262 * s), 44 * s, 50 * s, mix(c, INK, .6)); circ(im, (x, y - 266 * s), 33 * s, (240, 238, 228)); rrect(im, x - 17 * s, y - 248 * s, x + 17 * s, y - 222 * s, 5 * s, (240, 238, 228)); [ell(im, (x + e * 13 * s, y - 268 * s), 8 * s, 10 * s, INK) for e in (-1, 1)]; [line(im, (x + a * s, y - 240 * s), (x + a * s, y - 226 * s), INK, 3 * s) for a in (-8, 0, 8)]
    if mood == 'raiva': [line(im, (x + e * 4 * s, y - 282 * s), (x + e * 26 * s, y - 292 * s), INK, 6 * s) for e in (-1, 1)]
    if mood == 'triste': [line(im, (x + e * 4 * s, y - 290 * s), (x + e * 26 * s, y - 280 * s), INK, 6 * s) for e in (-1, 1)]
    line(im, (x + 52 * s, y - 200 * s), (x + 92 * s, y - 180 * s), c, 26 * s); circ(im, (x + 92 * s, y - 180 * s), 13 * s, (240, 238, 228))
@lru_cache(1)
def _ringue():
    im = grad_((12, 28, 60), (40, 70, 120)).copy(); r = np.random.RandomState(8)
    for j in range(3): [circ(im, (x + r.uniform(-14, 14), 470 + 60 * j), 34, mix((26, 50, 92), INK, .15 * j)) for x in range(20, W, 78)]; rrect(im, 0, 490 + 60 * j, W, 560 + 60 * j, 0, mix((26, 50, 92), INK, .15 * j))
    for x in (420, 960, 1500): poly(im, [(x - 40, 0), (x + 40, 0), (x + 330, 760), (x - 330, 760)], mix((40, 70, 120), (255, 240, 190), .10))
    poly(im, [(250, 640), (1670, 640), (1920, 880), (0, 880)], (226, 232, 238)); rrect(im, 0, 880, W, H, 0, (180, 50, 56)); [line(im, (250, y), (1670, y), c, 10) for y, c in ((430, RED), (510, WHITE), (590, BLUE))]; [line(im, (x0, y), (x1, y + 60), c, 12) for x0, x1 in ((250, 0), (1670, 1920)) for y, c in ((430, RED), (510, WHITE), (590, BLUE))]; [rrect(im, x - 18, 380, x + 18, 660, 6, GOLD) for x in (250, 1670)]
    return im
def ringue(im, t=0.0): im[:] = _ringue()
def placar(im, a, b, x=960, y=120, q=1.0): layer(im, q, lambda v: (rrect(v, x - 420, y - 66, x + 420, y + 66, 20, INK), rrect(v, x - 420, y - 66, x + 420, y + 66, 20, GOLD, 6), T(v, 'VERÃO', x - 270, y, 62, ORANGE, 'anton'), T(v, str(a), x - 90, y, 92, ORANGE, 'anton'), T(v, 'x', x, y, 50, WHITE, 'bold'), T(v, str(b), x + 90, y, 92, YELLOW, 'anton'), T(v, 'VOCÊ', x + 270, y, 62, YELLOW, 'anton')))
def nuvz(im, x, y, s=1.0, c=WHITE): [circ(im, (x + a * s, y + b * s), r * s, c) for a, b, r in ((-80, 10, 50), (-20, -20, 66), (50, 0, 58), (100, 18, 40))]; rrect(im, x - 100 * s, y + 6 * s, x + 118 * s, y + 58 * s, 28 * s, c)

# ---------- carta de 1500: praia, frota, selos, escrivão, capitão do colar, gente da terra
def praiz(im, t=0.0, k=3, y=735): mar_(im, t, k, 500); c = (228, 206, 160) if k != 1 else (120, 116, 130); z = 8 * math.sin(t); poly(im, [(-10, H + 10)] + [(x, y + z + 14 * math.sin(x * .004 + 1)) for x in range(-20, W + 60, 40)] + [(W + 40, H + 10)], c); pline(im, [(x, y + z + 14 * math.sin(x * .004 + 1)) for x in range(-20, W + 60, 40)], WHITE, 9)
def nauz(im, x, y, s=1.0, t=0.0): y += 9 * s * math.sin(t * 1.6 + x); caravela(im, x, y, s); cruzz(im, x + 6 * s, y - 118 * s, 34 * s, RED, max(3, 11 * s))
def montez(im, t=0.0): praiz(im, t); poly(im, [(560, 540), (700, 470), (840, 330), (930, 268), (1010, 262), (1090, 320), (1230, 450), (1400, 540)], (60, 128, 96)); poly(im, [(180, 540), (420, 470), (640, 500), (760, 540)], (84, 150, 104)); poly(im, [(1240, 540), (1500, 460), (1800, 500), (1940, 540)], (84, 150, 104)); rrect(im, 0, 498, W, 552, 0, (70, 140, 92))
def tupz(im, x, y, s=1.0, t=0.0, act='parado', i=0, d=1, penas=True):
    """gente da terra em 1500: figura simples e digna, com faixa de penas"""
    originario(im, x, y, s, t, act, i, d); hy = y - (208 if act not in ('senta', 'moe') else 208) * s
    if penas: [poly(im, xf([(-7, -30), (0, -74), (7, -30)], x, hy, s, a), (RED, YELLOW, (40, 110, 200))[k % 3]) for k, a in enumerate(range(-60, 61, 24))]; pline(im, [(x + 34 * s * math.cos(a), hy - 4 * s + 34 * s * math.sin(a)) for a in np.linspace(math.pi * 1.1, math.pi * 1.9, 12)], (240, 232, 214), 9 * s)
def caminz(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro', papel=True):
    """Caminha, o escrivão: túnica verde, boina, papel e pena"""
    mdv(im, x, y, s, 'camin', act, d, t, mood); hy = y + (-300 + 2 * math.sin(t * 6) + (74 if act == 'joelho' else 0)) * s; ell(im, (x - d * 6 * s, hy - 30 * s), 46 * s, 17 * s, (34, 58, 54)); circ(im, (x - d * 20 * s, hy - 44 * s), 9 * s, GOLD)
    if papel: poly(im, xf([(-34, -44), (34, -44), (34, 44), (-34, 44)], x + d * 74 * s, y - 180 * s, s, 8 * d), (244, 232, 204)); [line(im, *xf([(-22, -26 + 17 * k), (20 - 9 * (k % 2), -26 + 17 * k)], x + d * 74 * s, y - 180 * s, s, 8 * d), (130, 110, 90), 4 * s) for k in range(4)]; pena(im, x + d * 96 * s, y - 184 * s, .34 * s, 20 * d + 6 * math.sin(t * 7))
def cabrz(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro', brilha=False):
    """o capitão com o colar de ouro"""
    mdv(im, x, y, s, 'cabra', act, d, t, mood); hy = y - 300 * s; ell(im, (x, hy - 30 * s), 52 * s, 15 * s, (26, 28, 58)); rrect(im, x - 28 * s, hy - 62 * s, x + 28 * s, hy - 30 * s, 8 * s, (26, 28, 58)); aura(im, x, y - 206 * s, 70 * s, GOLD, t, .7) if brilha else None; [circ(im, (x + 40 * s * math.cos(a), y - 236 * s + 48 * s * math.sin(a)), 9 * s, GOLD) for a in np.linspace(.15, math.pi - .15, 9)]; circ(im, (x, y - 178 * s), 13 * s, (255, 226, 120))
def seloz(im, x, y, s=1.0, c=YELLOW, fn=None, val='1500', q=1.0):
    """selo de carta com borda picotada; fn(im, x, y, s) desenha dentro"""
    w, h = 170 * s, 210 * s; rrect(im, x - w, y - h, x + w, y + h, 2, (250, 246, 234)); r = 13 * s; bg = mix(BG, BG2, .3)
    n = 9; [circ(im, (x + e * w, y - h + 2 * h * k / n), r, bg) for k in range(n + 1) for e in (-1, 1)]; n = 7; [circ(im, (x - w + 2 * w * k / n, y + e * h), r, bg) for k in range(n + 1) for e in (-1, 1)]
    rrect(im, x - w + 30 * s, y - h + 30 * s, x + w - 30 * s, y + h - 30 * s, 4, c); fn(im, x, y, s) if fn else None; T(im, val, x, y + h - 58 * s, int(46 * s), INK, 'anton')
def carimbz(im, x, y, s=1.0, a=-14, c=(120, 40, 60), q=1.0):
    """carimbo do correio: círculo e ondas"""
    if q <= 0: return
    layer(im, .8 * min(1, q * 2), lambda v: ([circ(v, (x, y), r * s, c, max(2, int(6 * s))) for r in (92, 66)], T(v, '1 MAIO', x, y - 14 * s, int(34 * s), c, 'anton'), T(v, '1500', x, y + 24 * s, int(40 * s), c, 'anton'), [pline(v, [(x + (100 + 12 * j) * s, y + (-36 + 24 * k) * s + 8 * s * math.sin(j * 1.1)) for j in range(18)], c, 6 * s) for k in range(4)]))
def gaitaz(im, x, y, s=1.0, t=0.0): ell(im, (x, y), 62 * s, (46 + 5 * math.sin(t * 5)) * s, (170, 50, 60), -12); [line(im, *xf(p, x, y, s, 0), (110, 74, 46), 11 * s) for p in ([(-20, -36), (-60, -130)], [(4, -42), (-8, -146)], [(30, 34), (60, 104)], [(48, -24), (92, -66)])]
def galz(im, x, y, s=1.0, t=0.0, d=1):
    """galinha simpática"""
    j = 5 * abs(math.sin(t * 6)) * s; X = lambda a: x + d * a * s; ell(im, (x, y - 60 * s - j), 70 * s, 50 * s, (240, 232, 214)); poly(im, [(X(-50), y - 80 * s - j), (X(-104), y - 126 * s - j), (X(-86), y - 50 * s - j)], (222, 206, 180)); circ(im, (X(56), y - 116 * s - j), 30 * s, (240, 232, 214)); poly(im, [(X(82), y - 120 * s - j), (X(108), y - 110 * s - j), (X(82), y - 102 * s - j)], ORANGE); circ(im, (X(64), y - 122 * s - j), 5 * s, INK); [circ(im, (X(44 + 13 * k), y - 148 * s - j), 10 * s, RED) for k in range(3)]; ell(im, (X(-8), y - 62 * s - j), 36 * s, 22 * s, (214, 196, 168)); [line(im, (X(a), y - 14 * s - j), (X(a), y), ORANGE, 7 * s) for a in (-14, 16)]

# ---------- tribunal barroco: Gregório de Matos, sala de luz e sombra, vela que derrete, cordeiro
def gregz(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro', velho=False):
    """Gregório de Matos em versão nossa: capa preta de advogado, cabelo comprido, bigode, gola branca"""
    hy = y + (-300 + 2 * math.sin(t * 6) + (74 if act == 'joelho' else 0)) * s; hc = (150, 140, 138) if velho else (78, 52, 40)
    [ell(im, (x + e * 34 * s, hy + 26 * s), 21 * s, 52 * s, hc) for e in (-1, 1)]; mdv(im, x, y, s, 'greg', act, d, t, mood)
    poly(im, [(x + 40 * s * math.cos(a), hy - 4 * s + 42 * s * math.sin(a)) for a in np.linspace(math.pi * .98, math.pi * 2.02, 20)] + [(x + 32 * s, hy - 14 * s), (x, hy - 24 * s), (x - 32 * s, hy - 14 * s)], hc); [ell(im, (x + e * 37 * s, hy + 18 * s), 12 * s, 40 * s, hc) for e in (-1, 1)]; [pline(im, [(x + d * 7 * s, hy + 11 * s), (x + d * 7 * s + e * 11 * s, hy + 11 * s), (x + d * 7 * s + e * 19 * s, hy + 5 * s)], hc, 6 * s) for e in (-1, 1)]
    poly(im, [(x - 32 * s, hy + 40 * s), (x + 32 * s, hy + 40 * s), (x + 24 * s, hy + 62 * s), (x + 6 * s, hy + 54 * s), (x, hy + 76 * s), (x - 6 * s, hy + 54 * s), (x - 24 * s, hy + 62 * s)], (246, 244, 238))
def velaz(im, x, y, s=1.0, t=0.0, q=1.0, pires=True):
    """vela que derrete: q 1 inteira, 0 no toco"""
    h = (40 + 250 * clamp(q)) * s; layer(im, .16, lambda v: circ(v, (x, y - h - 50 * s), (190 + 8 * math.sin(t * 9)) * s, (255, 206, 110))); layer(im, .22, lambda v: circ(v, (x, y - h - 50 * s), (110 + 6 * math.sin(t * 11)) * s, (255, 214, 130)))
    if pires: ell(im, (x, y), 110 * s, 26 * s, (176, 130, 60)); ell(im, (x, y - 6 * s), 92 * s, 19 * s, (206, 160, 84)); arc(im, (x + 118 * s, y - 12 * s), 28 * s, 24 * s, 0, 360, (176, 130, 60), 10 * s)
    rrect(im, x - 36 * s, y - h, x + 36 * s, y - 4 * s, 9 * s, (246, 236, 212)); [ell(im, (x + a * s, y - h + (30 + 26 * k) * s), 9 * s, (26 + 14 * k) * s, (255, 248, 230)) for k, a in enumerate((-32, 26, 34)) if h > 90 * s]; ell(im, (x, y - 6 * s), (46 + 26 * (1 - clamp(q))) * s, 13 * s, (246, 236, 212)); line(im, (x, y - h), (x, y - h - 18 * s), INK, 5 * s)
    z = 5 * math.sin(t * 8) * s; poly(im, [(x - 19 * s, y - h - 34 * s), (x + z, y - h - 100 * s), (x + 19 * s, y - h - 34 * s), (x + 11 * s, y - h - 13 * s), (x - 11 * s, y - h - 13 * s)], (255, 160, 50)); poly(im, [(x - 9 * s, y - h - 32 * s), (x + z * .6, y - h - 66 * s), (x + 9 * s, y - h - 32 * s), (x, y - h - 17 * s)], (255, 236, 150))
@lru_cache(3)
def _salaj(k):
    im = grad_((24, 12, 28), (86, 44, 40)).copy()
    for a, b in ((.10, 0), (.10, 90), (.10, 180)): layer(im, a, lambda v: poly(v, [(1400 - b, 0), (1620 + b, 0), (1240 + 2 * b, 900), (420 - 2 * b, 900)], (255, 214, 140)))
    rrect(im, 0, 780, W, H, 0, (58, 32, 30)); [line(im, (0, 806 + 60 * j), (W, 806 + 60 * j), (42, 22, 24), 5) for j in range(5)]
    for e, x0 in ((1, 0), (-1, W)): poly(im, [(x0, 0), (x0 + e * 330, 0), (x0 + e * 270, 120), (x0 + e * 190, 230), (x0 + e * 120, 420), (x0 + e * 110, 780), (x0, 780)], (120, 24, 40)); [pline(im, [(x0 + e * a, 0), (x0 + e * a * .7, 240), (x0 + e * a * .38, 780)], (90, 16, 32), 9) for a in (60, 130, 200, 270)]; poly(im, [(x0 + e * 60, 400), (x0 + e * 170, 330), (x0 + e * 190, 356), (x0 + e * 70, 440)], GOLD)
    if k: rrect(im, 1140, 560, 1700, 800, 10, (96, 52, 36)); rrect(im, 1110, 530, 1730, 572, 8, (126, 72, 46)); [rrect(im, 1180 + 172 * j, 610, 1310 + 172 * j, 770, 6, (78, 42, 32)) for j in range(3)]
    return im
def salaj(im, t=0.0, k=1):
    """sala de tribunal barroca, em luz e sombra; k=1 com a bancada do juiz e a cruz iluminada"""
    im[:] = _salaj(k)
    if k: aura(im, 1420, 350, 190, (255, 220, 150), t, .6); cruz(im, 1420, 530, 1.05, (150, 100, 60))
def cordz(im, x, y, s=1.0, t=0.0):
    """cordeiro manso"""
    j = 3 * math.sin(t * 2) * s; [rrect(im, x + a * s - 9 * s, y - 60 * s, x + a * s + 9 * s, y, 4 * s, (120, 96, 88)) for a in (-56, -26, 26, 54)]; [circ(im, (x + a * s, y + b * s + j), r * s, (248, 244, 234)) for a, b, r in ((-60, -100, 46), (-20, -122, 52), (30, -116, 50), (62, -92, 42), (0, -84, 52))]; ell(im, (x + 104 * s, y - 128 * s + j), 34 * s, 42 * s, (226, 206, 190), -14); circ(im, (x + 92 * s, y - 164 * s + j), 27 * s, (248, 244, 234)); ell(im, (x + 70 * s, y - 132 * s + j), 10 * s, 24 * s, (206, 180, 166), 24); arc(im, (x + 112 * s, y - 130 * s + j), 9 * s, 7 * s, 10, 170, INK, 4 * s); circ(im, (x + 118 * s, y - 108 * s + j), 6 * s, (150, 100, 100))
def autosz(im, x, y, s=1.0, tx='AUTOS', c=(170, 120, 70)): rrect(im, x - 130 * s, y - 170 * s, x + 130 * s, y + 170 * s, 8 * s, mix(c, INK, .3)); rrect(im, x - 118 * s, y - 182 * s, x + 142 * s, y + 158 * s, 8 * s, c); rrect(im, x - 78 * s, y - 120 * s, x + 102 * s, y - 40 * s, 5 * s, (246, 236, 212)); T(im, tx, x + 12 * s, y - 80 * s, int(48 * s), INK, 'anton', maxw=int(160 * s)); line(im, (x - 118 * s, y + 60 * s), (x + 142 * s, y + 60 * s), RED, 10 * s); circ(im, (x + 12 * s, y + 60 * s), 20 * s, RED)
def boca_(im, x, y, s=1.0, t=0.0): fire(im, x, y - 40 * s, 1.5 * s, t); ell(im, (x, y), 130 * s, 70 * s, (170, 30, 44)); ell(im, (x, y + 4 * s), 96 * s, 42 * s, (60, 10, 20)); rrect(im, x - 74 * s, y - 34 * s, x + 74 * s, y - 14 * s, 5 * s, WHITE); ell(im, (x, y + 30 * s), 50 * s, 17 * s, (236, 96, 100))

# ---------- batalha de rimas: palco de rua, microfone, plateia, hater, telhado de vidro, espelho
@lru_cache(2)
def _batz(k):
    im = grad_((26, 20, 58), (110, 40, 96)).copy(); r = np.random.RandomState(5); rrect(im, 0, 90, W, 720, 0, (92, 44, 74))
    for j in range(11):
        for i in range(-1, 17): rrect(im, i * 122 + (61 if j % 2 else 0) + 4, 94 + j * 57, i * 122 + (61 if j % 2 else 0) + 116, 145 + j * 57, 4, mix((108, 52, 84), INK, .12 * r.rand()))
    for x, c in ((330, YELLOW), (960, WHITE), (1590, CYAN)): layer(im, .13, lambda v: poly(v, [(x - 40, 0), (x + 40, 0), (x + 330, 800), (x - 330, 800)], c))
    rrect(im, 0, 720, W, H, 0, (40, 28, 62)); rrect(im, 0, 712, W, 732, 0, (255, 122, 48)); [rrect(im, x - 90, 470, x + 90, 716, 10, (26, 20, 40)) or circ(im, (x, 540), 46, (60, 50, 84)) or circ(im, (x, 540), 20, (26, 20, 40)) or circ(im, (x, 646), 58, (60, 50, 84)) or circ(im, (x, 646), 26, (26, 20, 40)) for x in (120, 1800)]
    return im
def batz(im, t=0.0, neon='', gente_=False):
    """palco da batalha de rimas; neon = letreiro; gente_ = plateia de costas"""
    im[:] = _batz(0); p = .5 + .5 * abs(math.sin(t * 5.6)); [circ(im, (x, 646), 26 + 9 * p, (90, 70, 120)) for x in (120, 1800)]
    if neon: layer(im, .30, lambda v: rrect(v, 960 - 24 * len(neon) - 50, 116, 960 + 24 * len(neon) + 50, 250, 40, (255, 60, 140))); T(im, neon, 960, 184, 104, (255, 210, 236), 'anton', .86 + .14 * p, maxw=1200)
    if gente_: platz(im, t)
def platz(im, t=0.0, y=850, n=13): [(lambda x, j: (circ(im, (x, y - 60 - j), 42, (16, 10, 30)), ell(im, (x, y + 40 - j), 78, 70, (16, 10, 30)), line(im, (x + 40, y - 10 - j), (x + 62, y - 120 - j), (16, 10, 30), 22) if k % 3 == 0 else None))(40 + 150 * k, 12 * abs(math.sin(t * 5.6 + k))) for k in range(n)]
def micz(im, x, y, s=1.0, a=0): f = lambda p: xf([p], x, y, s, a)[0]; line(im, f((0, 0)), f((0, 120)), (50, 46, 60), 24 * s); circ(im, f((0, -14)), 30 * s, (190, 194, 206)); [line(im, f((-24, -14 + b)), f((24, -14 + b)), (130, 134, 150), 3 * s) for b in (-12, 0, 12)]; line(im, f((-22, 14)), f((22, 14)), YELLOW, 7 * s)
def gregm(im, x, y, s=1.0, act='fala', d=1, t=0.0, mood='neutro'):
    """Gregório MC: com microfone na mão"""
    gregz(im, x, y, s, 'reza' if act == 'fala' else act, d, t, mood)
    if act == 'fala': hy = y - 300 * s; micz(im, x + d * 42 * s, hy + 44 * s, .62 * s, -26 * d)
def nescio(im, x, y, s=1.0, t=0.0, mood='raiva'):
    """o tolo que faz careta"""
    cara(im, x, y, s, GREEN, SKINS[3], 'curto', mood, t, None, (150, 100, 60))
def telhaz(im, x, y, s=1.0, trinca=0.0):
    """casa com telhado de vidro"""
    rrect(im, x - 150 * s, y - 190 * s, x + 150 * s, y, 4, (236, 214, 176)); rrect(im, x - 36 * s, y - 110 * s, x + 36 * s, y, 4, BROWN); [rrect(im, x + e * 98 * s - 30 * s, y - 140 * s, x + e * 98 * s + 30 * s, y - 80 * s, 4, (90, 140, 180)) for e in (-1, 1)]
    layer(im, .72, lambda v: poly(v, [(x - 190 * s, y - 188 * s), (x + 190 * s, y - 188 * s), (x + 110 * s, y - 320 * s), (x - 110 * s, y - 320 * s)], (170, 226, 246))); pline(im, [(x - 190 * s, y - 188 * s), (x + 190 * s, y - 188 * s), (x + 110 * s, y - 320 * s), (x - 110 * s, y - 320 * s), (x - 190 * s, y - 188 * s)], WHITE, 7 * s); [line(im, (x + a * 1.6 * s, y - 188 * s), (x + a * s, y - 320 * s), WHITE, 4 * s) for a in (-60, 0, 60)]; line(im, (x - 100 * s, y - 210 * s), (x - 60 * s, y - 296 * s), WHITE, 11 * s)
    if trinca: [pline(im, [(x + 40 * s, y - 250 * s), (x + 40 * s + 46 * s * math.cos(a), y - 250 * s + 30 * s * math.sin(a)), (x + 40 * s + 84 * s * math.cos(a + .3), y - 250 * s + 56 * s * math.sin(a + .3))], INK, 6 * s) for a in (0, 1.3, 2.5, 3.7, 5)]
def espez(im, x, y, s=1.0, fn=None, t=0.0):
    """espelho de corpo com moldura; fn(im) desenha o reflexo antes do brilho"""
    ell(im, (x, y), 210 * s, 300 * s, GOLD); ell(im, (x, y), 184 * s, 272 * s, (150, 190, 214)); fn(im) if fn else None; layer(im, .22, lambda v: poly(v, [(x - 130 * s, y - 60 * s), (x - 30 * s, y - 240 * s), (x + 30 * s, y - 240 * s), (x - 130 * s, y + 60 * s)], WHITE)); rrect(im, x - 90 * s, y + 296 * s, x + 90 * s, y + 326 * s, 8, GOLD)
def santof(im, x, y, s=1.0, t=0.0): mdv(im, x, y, s, 'nobre', 'reza', 1, t, 'riso'); aureola(im, x, y - 376 * s, 44 * s, t); [poly(im, [(x + e * 30 * s, y - 330 * s), (x + e * 52 * s, y - 368 * s), (x + e * 12 * s, y - 346 * s)], RED) for e in (-1, 1)]

# ---------- álbum de família: fotos antigas, figurino trocado, fidalgo, árvore genealógica, barro
def fotoz(im, x, y, w, h, fn=None, leg='', a=0.0, sep=True, q=1.0):
    """foto antiga de álbum: moldura creme, cantoneiras e legenda; fn(v, x, y) desenha dentro"""
    if q <= 0: return
    def g(v):
        rrect(v, x - w / 2 + 10, y - h / 2 + 12, x + w / 2 + 10, y + h / 2 + 12, 4, (60, 40, 30)); rrect(v, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 4, (250, 242, 222)); x0, y0, x1, y1 = int(x - w / 2 + 24), int(y - h / 2 + 24), int(x + w / 2 - 24), int(y + h / 2 - (92 if leg else 24)); rrect(v, x0, y0, x1, y1, 2, (214, 190, 146) if sep else (170, 206, 200))
        if fn:
            z = v.copy(); fn(z, x, y1); v[y0:y1, x0:x1] = z[y0:y1, x0:x1]
        if leg: T(v, leg, x, y + h / 2 - 48, 46, (90, 60, 40), 'it', maxw=int(w - 60))
        [poly(v, [(x + e * w / 2, y + f * h / 2), (x + e * (w / 2 - 46), y + f * h / 2), (x + e * w / 2, y + f * (h / 2 - 46))], (110, 70, 44)) for e in (-1, 1) for f in (-1, 1)]
    layer(im, q, g)
def albz(im, t=0.0):
    """mesa com álbum aberto"""
    im[:] = grad_((58, 34, 26), (108, 66, 42)); [line(im, (0, 130 + 180 * k), (W, 130 + 180 * k), (80, 46, 32), 6) for k in range(6)]; rrect(im, 110, 70, 1810, 860, 14, (92, 34, 38)); rrect(im, 136, 90, 954, 842, 6, (62, 58, 54)); rrect(im, 966, 90, 1784, 842, 6, (62, 58, 54)); [circ(im, (960, 150 + 104 * k), 11, GOLD) for k in range(7)]
def folhaz(im, x, y, L, a, c=(70, 150, 80)): poly(im, xf([(0, -7), (L * .5, -14), (L, 0), (L * .5, 14), (0, 7)], x, y, 1, a), c); line(im, *xf([(0, 0), (L, 0)], x, y, 1, a), mix(c, INK, .3), 3)
def figuz(im, x, y, s=1.0, t=0.0, d=1, saia=1, tinta=1, capa=1, arco=1, penacho=1, act='parado'):
    """indígena do poema, montado peça por peça: saia de palmeira, corpo pintado, manto de penas, arco e penacho"""
    if capa: [ell(im, (x + e * (30 + 8 * j) * s, y - (190 - 26 * j) * s), 20 * s, 40 * s, ((226, 60, 50), (250, 200, 50), (40, 110, 200))[(j + (e > 0)) % 3], 18 * e) for j in range(5) for e in (-1, 1)]
    originario(im, x, y, s, t, act, 0, d, (150, 96, 54)); k = (196, 58, 44)
    if tinta: layer(im, .74, lambda v: poly(v, [(x - 28 * s, y - 172 * s), (x + 28 * s, y - 172 * s), (x + 30 * s, y - 100 * s), (x - 30 * s, y - 100 * s)], k)); [line(im, (x - 22 * s, y - (112 + 18 * j) * s), (x + 22 * s, y - (120 + 18 * j) * s), (110, 24, 24), 4 * s) for j in range(3)]; line(im, (x - 18 * s, y - 196 * s), (x + 18 * s, y - 196 * s), k, 9 * s) if penacho >= 0 else None
    if saia: [folhaz(im, x + a * s, y - 104 * s, 72 * s, 90 + a * .5, (70, 150, 80) if j % 2 else (96, 172, 90)) for j, a in enumerate(range(-36, 37, 12))]; rrect(im, x - 40 * s, y - 112 * s, x + 40 * s, y - 98 * s, 4, (120, 84, 50))
    if penacho: [poly(im, xf([(-8, -26), (-3, -96), (6, -96), (8, -26)], x, y - 208 * s, s, a), ((232, 62, 50), (244, 96, 70))[j % 2]) for j, a in enumerate(range(-66, 67, 22))]; pline(im, [(x + 34 * s * math.cos(a), y - 212 * s + 34 * s * math.sin(a)) for a in np.linspace(math.pi * 1.1, math.pi * 1.9, 12)], (240, 232, 214), 9 * s)
    if arco: X = x + d * 62 * s; pline(im, [(X + d * 26 * s * math.cos(b), y - 130 * s + 130 * s * math.sin(b)) for b in np.linspace(-1.5, 1.5, 16)], (140, 96, 56), 9 * s); line(im, (X + d * 2 * s, y - 258 * s), (X + d * 2 * s, y - 2 * s), (240, 236, 220), 3 * s); line(im, (X - d * 14 * s, y - 40 * s), (X + d * 16 * s, y - 244 * s), (190, 160, 90), 5 * s)
def fidz(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='riso'):
    """fidalgo metido: roupa cara, corrente e nariz empinado"""
    mdv(im, x, y, s, 'nobre', act, d, t, mood); [circ(im, (x + 34 * s * math.cos(a), y - 236 * s + 40 * s * math.sin(a)), 7 * s, GOLD) for a in np.linspace(.2, math.pi - .2, 7)]
def arvz(im, x, y, s=1.0, q=1.0, c=(120, 82, 52)):
    """árvore genealógica: 7 molduras; devolve as posições (0 = raiz)"""
    P_ = [(0, 0), (-190, -230), (190, -230), (-300, -450), (-100, -450), (100, -450), (300, -450)]; [pline(im, [(x + P_[a][0] * s, y + P_[a][1] * s), (x + P_[a][0] * s, y + (P_[a][1] - 110) * s), (x + P_[b][0] * s, y + (P_[a][1] - 110) * s), (x + P_[b][0] * s, y + P_[b][1] * s)], c, 14 * s) for a, b in ((0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)) if q > .16 * b]; return [(x + a * s, y + b * s) for a, b in P_]
def barroz(im, x, y, s=1.0, t=0.0): ell(im, (x, y), 260 * s, 60 * s, (74, 42, 34)); [ell(im, (x + a * s, y - b * s), r * s, r * .7 * s, (92, 54, 42)) for a, b, r in ((-140, 26, 80), (0, 46, 110), (130, 30, 86))]; [ell(im, (x + a * s, y - b * s), 16 * s, 9 * s, (124, 78, 58)) for a, b in ((-120, 50), (-20, 84), (70, 60), (150, 52))]

# ---------- um dia inteiro: céu que anda, Maria, árvore que perde as folhas, story, mina
DIAZ = [(0, (92, 66, 130), (255, 176, 150)), (.18, (120, 170, 220), (255, 222, 190)), (.5, (60, 150, 224), (190, 230, 246)), (.74, (110, 100, 170), (255, 196, 130)), (.86, (90, 40, 100), (255, 130, 80)), (1, (12, 14, 46), (52, 40, 92))]
@lru_cache(64)
def _diaz(n):
    q = n / 60; k = max(i for i, d in enumerate(DIAZ[:-1]) if d[0] <= q); a, b = DIAZ[k], DIAZ[k + 1]; f = clamp((q - a[0]) / (b[0] - a[0])); im = grad_(mix(a[1], b[1], f), mix(a[2], b[2], f)).copy(); esc = clamp((q - .8) / .2) * .62 + clamp((.1 - q) / .1) * .3
    if q > .88: g = np.random.RandomState(6); [circ(im, (g.uniform(0, W), g.uniform(0, 480)), g.uniform(1.4, 3.6) * clamp((q - .86) * 9), WHITE) for _ in range(110)]
    return im, esc
def diaz(im, q, t=0.0, sol=True, rosto=False):
    """paisagem de jardim em um dia: q 0 aurora, .5 meio-dia, .86 pôr do sol, 1 noite"""
    q = clamp(q); b, esc = _diaz(int(round(q * 60))); im[:] = b; N_ = (18, 18, 48); x, y = lerp(170, 1750, q / .9), 690 - 500 * math.sin(math.pi * clamp(q / .9) * .92 + .12)
    if sol and q < .93: layer(im, .22, lambda v: circ(v, (x, y), 190 + 8 * math.sin(t * 2), (255, 226, 150))); solz(im, x, y, .72, t, 'riso' if q < .7 else 'triste') if rosto else circ(im, (x, y), 84, (255, 226, 120) if q < .7 else (255, 150, 80))
    if q > .93: circ(im, (1560, 220), 62, (240, 236, 214)); circ(im, (1540, 204), 12, (220, 214, 196))
    poly(im, [(0, 660)] + [(a, 610 - 70 * math.sin(a / 280 + 1)) for a in range(0, W + 40, 40)] + [(W, 900), (0, 900)], mix((120, 170, 130), N_, esc)); poly(im, [(0, 740)] + [(a, 730 - 30 * math.sin(a / 340)) for a in range(0, W + 40, 40)] + [(W, H), (0, H)], mix((86, 146, 96), N_, esc))
def mariab(im, x, y, s=1.0, q=0.0, t=0.0, sol=0.0, flor_=True):
    """Maria, retrato nosso: q 0 jovem, 1 idosa; sol acende os olhos"""
    hc = mix((242, 196, 84), (214, 214, 224), q); y += 4 * math.sin(t * 1.4) * s; f = lambda a, b: (x + a * s, y + b * s)
    [ell(im, f(e * 112, 60), 66 * s, 190 * s, mix(hc, INK, .12)) for e in (-1, 1)]; ell(im, f(0, -60), 158 * s, 150 * s, mix(hc, INK, .12)); poly(im, [f(-210, 330), f(-150, 220), f(-50, 196), f(50, 196), f(150, 220), f(210, 330)], (214, 84, 116)); rrect(im, x - 38 * s, y + 110 * s, x + 38 * s, y + 220 * s, 16 * s, (212, 160, 126)); ell(im, f(0, 214), 66 * s, 22 * s, (232, 184, 150)); ell(im, f(0, 10), 112 * s, 138 * s, (240, 194, 160))
    poly(im, [(x + 128 * s * math.cos(a), y + (-20 + 140 * math.sin(a)) * s) for a in np.linspace(math.pi, 2 * math.pi, 24)] + [f(112, 10), f(70, -76), f(0, -104), f(-70, -76), f(-112, 10)], hc); [pline(im, [f(e * (118 + 12 * math.sin(k * .9)), -10 + 26 * k) for k in range(9)], mix(hc, WHITE, .3), 9 * s) for e in (-1, 1)]
    [circ(im, f(e * 66, 52), 24 * s, mix((246, 150, 140), (236, 186, 156), q)) for e in (-1, 1)]
    for e in (-1, 1):
        if sol > 0: layer(im, .5 * sol, lambda v, e=e: circ(v, f(e * 44, 10), 40 * s, (255, 214, 90)))
        ell(im, f(e * 44, 10), 13 * s, 17 * s, INK); circ(im, f(e * 44 + 5, 3), (5 + 3 * sol) * s, (255, 230, 140) if sol else WHITE); arc(im, f(e * 44, -20), 26 * s, 12 * s, 200, 340, mix(hc, INK, .35), 7 * s)
        if q > .3: [arc(im, f(e * (78 + 5 * k), 14), 10 * s, 16 * s, 90 - 90 * e - 50, 90 - 90 * e + 50, (206, 150, 120), 4 * s) for k in range(2)]
    arc(im, f(0, 66), 30 * s, 20 * s, 20, 160, (190, 60, 70), 10 * s)
    if flor_: [circ(im, f(-96 + 20 * math.cos(a), -92 + 20 * math.sin(a)), 15 * s, (255, 250, 250)) for a in np.linspace(0, 5.03, 5)]; circ(im, f(-96, -92), 12 * s, YELLOW)
def arvt(im, x, y, s=1.0, q=1.0, t=0.0, neve_=False):
    """árvore: q 1 verde, 0 só tronco; as folhas caem"""
    c = (112, 76, 54); f = lambda a, b: (x + a * s, y + b * s); poly(im, [f(-34, 0), f(-20, -190), f(20, -190), f(36, 0)], c); g = np.random.RandomState(3)
    B = [((0, -170), (-130, -330), 20), ((0, -180), (120, -350), 20), ((0, -180), (-10, -410), 18), ((-72, -258), (-190, -290), 12), ((66, -266), (196, -300), 12), ((-6, -300), (-80, -420), 10), ((-8, -310), (70, -440), 10)]; [line(im, f(*a), f(*b), c, w * s) for a, b, w in B]
    P_ = [(float(np.clip(g.normal(0, 98), -190, 190)), -345 + float(np.clip(g.normal(0, 58), -110, 100)), g.uniform(24, 40), g.randint(3)) for _ in range(110)]; [circ(im, f(a, b), r * s, ((70, 160, 84), (96, 184, 96), (56, 138, 76))[k]) for j, (a, b, r, k) in enumerate(P_) if j < q * 110]
    if .02 < q < .98: [ell(im, f(a + 30 * math.sin(t * 2 + j), -300 + ((t * 120 + j * 53) % 300)), 13 * s, 7 * s, (196, 170, 70), j * 40 + t * 90) for j, (a, b, r, k) in enumerate(P_[:12])]
def storyz(im, x, y, s=1.0, q=.5, fn=None, tx=''):
    """story no celular com a barra do tempo correndo"""
    rrect(im, x - 170 * s, y - 320 * s, x + 170 * s, y + 320 * s, 36 * s, INK); rrect(im, x - 154 * s, y - 302 * s, x + 154 * s, y + 302 * s, 24 * s, (255, 170, 120)); fn(im) if fn else None; rrect(im, x - 136 * s, y - 284 * s, x + 136 * s, y - 274 * s, 5 * s, (255, 220, 200)); rrect(im, x - 136 * s, y - 284 * s, x + (-136 + 272 * clamp(q)) * s, y - 274 * s, 5 * s, WHITE); circ(im, (x - 112 * s, y - 238 * s), 24 * s, PURPLE); T(im, tx, x - 78 * s, y - 238 * s, int(30 * s), WHITE, 'bold', 1.0, 'l') if tx else None
def minaz(im, x, y, s=1.0, t=0.0):
    """mina de ouro e pedras"""
    f = lambda a, b: (x + a * s, y + b * s); poly(im, [f(-330, 0), f(-230, -190), f(-90, -300), f(60, -260), f(210, -160), f(330, 0)], (120, 92, 104)); poly(im, [f(-230, -190), f(-90, -300), f(-60, -120)], (146, 114, 124)); poly(im, [f(-110, 0), f(-96, -160), f(96, -160), f(110, 0)], (24, 16, 34)); [line(im, f(e * 108, 0), f(e * 92, -168), (160, 110, 66), 22 * s) for e in (-1, 1)]; line(im, f(-124, -168), f(124, -168), (160, 110, 66), 26 * s)
    [circ(im, f(a, b), r * s, GOLD) for a, b, r in ((-60, -16, 20), (-20, -24, 24), (26, -14, 20), (64, -20, 22), (4, -54, 18))]; [gema(im, *f(a, b), .34 * s, c, t + a) for a, b, c in ((-190, -60, CYAN), (180, -56, RED), (-250, -20, GREEN), (250, -14, LILAC))]

# ---------- mapa do pirata: Vieira, Alexandre, pirata, barca, armada, mapa com marcas, baú
def vieiz(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro'):
    """padre Antônio Vieira em versão nossa: batina preta, barrete e barba curta"""
    mdv(im, x, y, s, 'vieir', act, d, t, mood); hy = y + (-300 + 2 * math.sin(t * 6)) * s; poly(im, [(x + 34 * s * math.cos(a), hy + (6 + 36 * math.sin(a)) * s) for a in np.linspace(.15, math.pi - .15, 14)] + [(x - 24 * s, hy + 12 * s), (x + 24 * s, hy + 12 * s)], (74, 60, 52)); ell(im, (x + d * 7 * s, hy + 20 * s), 11 * s, 5 * s, (190, 90, 80)); poly(im, [(x - 36 * s, hy - 14 * s), (x + 36 * s, hy - 14 * s), (x + 44 * s, hy - 52 * s), (x + 14 * s, hy - 44 * s), (x, hy - 58 * s), (x - 14 * s, hy - 44 * s), (x - 44 * s, hy - 52 * s)], (26, 24, 32)); poly(im, [(x - 14 * s, hy + 46 * s), (x + 14 * s, hy + 46 * s), (x, hy + 58 * s)], (244, 242, 236))
def alexz(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro'):
    """Alexandre em versão nossa: capa vermelha, couraça dourada e louros"""
    z = math.sin(t * 2); poly(im, [(x - 36 * s, y - 250 * s), (x + 36 * s, y - 250 * s), (x + (78 + 8 * z) * s, y - 30 * s), (x - (78 - 8 * z) * s, y - 30 * s)], (150, 34, 40)); mdv(im, x, y, s, 'alexa', act, d, t, mood); poly(im, [(x - 36 * s, y - 250 * s), (x + 36 * s, y - 250 * s), (x + 32 * s, y - 172 * s), (x - 32 * s, y - 172 * s)], GOLD); [arc(im, (x + e * 15 * s, y - 226 * s), 15 * s, 12 * s, 10, 170, (176, 128, 40), 5 * s) for e in (-1, 1)]; [rrect(im, x + (-46 + 19 * k) * s, y - 172 * s, x + (-30 + 19 * k) * s, y - (112 - 4 * (k % 2)) * s, 3, mix(GOLD, BROWN, .35)) for k in range(5)]; louro(im, x, y + (-302 + 2 * math.sin(t * 6)) * s, 40 * s, s * .9, GOLD)
def pirz(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro'):
    """o pirata: lenço vermelho, tapa-olho e camisa listrada"""
    mdv(im, x, y, s, 'pirat', act, d, t, mood); hy = y + (-300 + 2 * math.sin(t * 6)) * s; [rrect(im, x - 34 * s, y + a * s, x + 34 * s, y + (a + 9) * s, 2, (236, 230, 214)) for a in (-240, -220, -200)]; poly(im, [(x + 36 * s * math.cos(a), hy + (-6 + 36 * math.sin(a)) * s) for a in np.linspace(math.pi, 2 * math.pi, 16)], (214, 60, 60)); [circ(im, (x + a * s, hy + b * s), 4 * s, WHITE) for a, b in ((-18, -22), (4, -30), (20, -18))]; poly(im, [(x - d * 32 * s, hy - 10 * s), (x - d * 66 * s, hy - 22 * s), (x - d * 58 * s, hy + 6 * s)], (214, 60, 60)); line(im, (x - 33 * s, hy - 8 * s), (x + 33 * s, hy + 2 * s), INK, 4 * s); ell(im, (x + d * 17 * s, hy), 11 * s, 11 * s, INK); arc(im, (x, hy + 14 * s), 24 * s, 15 * s, 30, 150, (40, 28, 26), 6 * s)
def barcaz(im, x, y, s=1.0, t=0.0, fn=None):
    """a barca do pirata, com vela remendada"""
    y += 7 * s * math.sin(t * 2); fn(im, x - 40 * s, y - 10 * s) if fn else None; line(im, (x + 40 * s, y), (x + 40 * s, y - 250 * s), (110, 76, 50), 10 * s); poly(im, [(x + 48 * s, y - 246 * s), (x + 48 * s, y - 60 * s), (x + (150 + 8 * math.sin(t * 2)) * s, y - 76 * s)], (232, 220, 190)); rrect(im, x + 62 * s, y - 130 * s, x + 92 * s, y - 100 * s, 2, (200, 120, 90)); poly(im, [(x - 160 * s, y - 46 * s), (x + 170 * s, y - 46 * s), (x + 116 * s, y + 30 * s), (x - 116 * s, y + 30 * s)], (138, 92, 58)); line(im, (x - 150 * s, y - 24 * s), (x + 156 * s, y - 24 * s), (104, 68, 44), 6 * s)
def armadz(im, x, y, s=1.0, t=0.0, n=5):
    """a armada: fileiras de navios grandes"""
    [argo(im, x + (-440 + 220 * k) * s + (110 * s if j else 0), y + 110 * s * j, (.62 + .18 * j) * s, t + k + j) for j in range(2) for k in range(n - j)]
def marz(im, t=0.0, k=0):
    """alto-mar em cores antigas"""
    im[:] = grad_(*(((250, 206, 140), (255, 236, 196)) if k == 0 else ((26, 40, 84), (110, 90, 130)))); circ(im, (1560, 200), 74, (255, 240, 190)); [poly(im, [(0, H), (0, 560 + 70 * j)] + [(a, 560 + 70 * j + 12 * math.sin(a / 80 + t * (1.2 - .2 * j) + j)) for a in range(0, W + 40, 40)] + [(W, H)], mix((60, 150, 170), (18, 74, 110), j / 4)) for j in range(5)]
XM = [(300, 640), (560, 330), (850, 600), (1110, 300), (1390, 560), (1650, 290)]
@lru_cache(1)
def _mapaz():
    im = np.zeros((H, W, 3), np.uint8); im[:] = (92, 60, 40); g = np.random.RandomState(4); P_ = [(70 + 22 * g.rand(), y) for y in range(60, 1000, 40)] + [(x, 990 + 20 * g.rand()) for x in range(90, 1840, 60)] + [(1830 + 22 * g.rand(), y) for y in range(990, 50, -40)] + [(x, 50 + 20 * g.rand()) for x in range(1830, 80, -60)]; poly(im, P_, (236, 212, 164)); c = (206, 176, 124)
    [poly(im, [(x + r * (1 + .22 * math.sin(3 * a + x)) * math.cos(a), y + r * .6 * (1 + .2 * math.cos(4 * a)) * math.sin(a)) for a in np.linspace(0, 6.28, 40)], (198, 178, 116)) for x, y, r in ((360, 660, 180), (600, 320, 130), (1120, 330, 170), (1480, 600, 200), (1660, 270, 110), (870, 640, 110))]; [pline(im, [(x + a, y + 9 * math.sin(a / 12)) for a in range(0, 90, 6)], c, 5) for x, y in ((200, 260), (860, 200), (1300, 780), (620, 780), (1640, 720), (330, 460))]; circ(im, (180, 820), 62, c, 6); [poly(im, [(180 + 70 * math.cos(a), 820 + 70 * math.sin(a)), (180 + 12 * math.cos(a + 1.57), 820 + 12 * math.sin(a + 1.57)), (180 + 12 * math.cos(a - 1.57), 820 + 12 * math.sin(a - 1.57))], (150, 90, 60)) for a in np.arange(0, 6.28, 1.5708)]; return im
def mapaz(im, t=0.0, q=6.0, hl=None):
    """mapa com seis marcas; q = até onde o caminho já foi feito"""
    im[:] = _mapaz(); P_ = XM
    for k in range(5):
        for j in range(12):
            if k + j / 12 < q - 1: a = lp2(P_[k], P_[k + 1], (j + .2) / 12); b = lp2(P_[k], P_[k + 1], (j + .7) / 12); line(im, a, b, (160, 60, 46), 9)
    for k, (x, y) in enumerate(P_):
        if k < q: r = 46 + (12 * math.sin(t * 5) + 12 if hl == k else 0); [line(im, (x - r, y - e * r), (x + r, y + e * r), (206, 44, 40), 20) for e in (-1, 1)]
def bauz(im, x, y, s=1.0, q=1.0, fn=None):
    """baú; q abre a tampa; fn desenha o que sai de dentro"""
    M, F_ = (140, 88, 50), GOLD; layer(im, .5 * q, lambda v: circ(v, (x, y - 170 * s), 210 * s, (255, 226, 140))) if q > 0 else None; poly(im, [(x - 170 * s, y - 130 * s), (x + 170 * s, y - 130 * s), (x + 150 * s, y - (130 + 120 * q) * s), (x - 150 * s, y - (130 + 120 * q) * s)], mix(M, INK, .3)); fn(im) if fn else None; rrect(im, x - 180 * s, y - 130 * s, x + 180 * s, y + 40 * s, 10, M); [rrect(im, x + a * s, y - 130 * s, x + (a + 24) * s, y + 40 * s, 2, F_) for a in (-150, 126)]; rrect(im, x - 28 * s, y - 116 * s, x + 28 * s, y - 60 * s, 6, F_); circ(im, (x, y - 92 * s), 8 * s, INK)
def pulpz(im, x, y, s=1.0, fn=None):
    """púlpito de madeira; fn(im, x, y) desenha quem prega"""
    M = (126, 80, 48); poly(im, [(x - 150 * s, y - 560 * s), (x + 150 * s, y - 560 * s), (x + 60 * s, y - 640 * s), (x - 60 * s, y - 640 * s)], M); fn(im, x, y - 150 * s) if fn else None; poly(im, [(x - 130 * s, y - 280 * s), (x + 130 * s, y - 280 * s), (x + 100 * s, y - 60 * s), (x - 100 * s, y - 60 * s)], M); rrect(im, x - 146 * s, y - 300 * s, x + 146 * s, y - 270 * s, 6, mix(M, WHITE, .2)); [rrect(im, x + a * s, y - 250 * s, x + (a + 50) * s, y - 90 * s, 4, mix(M, INK, .22)) for a in (-84, -25, 34)]; poly(im, [(x - 60 * s, y - 60 * s), (x + 60 * s, y - 60 * s), (x + 20 * s, y), (x - 20 * s, y)], mix(M, INK, .2))

# ---------- antes e depois: paisagem que muda, fonte, Cláudio Manuel, jogo das diferenças
def claudz(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='neutro', cajado=False):
    """Cláudio Manuel em versão nossa: casaca azul, peruca branca do século 18"""
    hy = y + (-300 + 2 * math.sin(t * 6) + (74 if act == 'joelho' else 0)) * s; ell(im, (x - d * 34 * s, hy + 34 * s), 13 * s, 34 * s, (226, 222, 214)); mdv(im, x, y, s, 'claud', act, d, t, mood); poly(im, [(x + 38 * s * math.cos(a), hy + (-6 + 40 * math.sin(a)) * s) for a in np.linspace(math.pi, 2 * math.pi, 18)] + [(x + 30 * s, hy - 16 * s), (x - 30 * s, hy - 16 * s)], (240, 236, 228)); [(circ(im, (x + e * 39 * s, hy + 2 * s), 11 * s, (240, 236, 228)), circ(im, (x + e * 39 * s, hy + 20 * s), 11 * s, (226, 222, 214))) for e in (-1, 1)]; poly(im, [(x - 12 * s, hy + 44 * s), (x + 12 * s, hy + 44 * s), (x + 18 * s, hy + 84 * s), (x, hy + 76 * s), (x - 18 * s, hy + 84 * s)], WHITE); [circ(im, (x + 22 * s, hy + (70 + 22 * k) * s), 4 * s, GOLD) for k in range(3)]
    if cajado: line(im, (x + d * 84 * s, y), (x + d * 84 * s, y - 330 * s), (140, 98, 60), 10 * s); arc(im, (x + d * 62 * s, y - 330 * s), 22 * s, 24 * s, 180, 360, (140, 98, 60), 10 * s)
def fontz(im, x, y, s=1.0, q=1.0, t=0.0):
    """fonte de pedra; q 1 com água, 0 seca"""
    P_ = mix((188, 180, 166), (130, 116, 100), 1 - q); ell(im, (x, y), 170 * s, 46 * s, P_); ell(im, (x, y - 8 * s), 144 * s, 34 * s, mix((90, 180, 210), (120, 100, 80), 1 - q)); rrect(im, x - 26 * s, y - 190 * s, x + 26 * s, y - 10 * s, 4, P_); ell(im, (x, y - 190 * s), 84 * s, 24 * s, P_); ell(im, (x, y - 195 * s), 66 * s, 16 * s, mix((90, 180, 210), (120, 100, 80), 1 - q))
    if q > .1: [pline(im, [(x + e * (14 + 90 * k / 10) * s, y - (200 + 60 * math.sin(math.pi * k / 10 * .8) - 190 * (k / 10) ** 2) * s) for k in range(11)], (170, 220, 240), max(2, 9 * s * q)) for e in (-1, 1)]; [circ(im, (x + e * 104 * s, y - 14 * s), (8 + 12 * ((t * 1.4 + e) % 1)) * s, (200, 236, 250), 3) for e in (-1, 1)]
    else: [line(im, (x - 60 * s + 40 * k * s, y - 8 * s), (x - 40 * s + 40 * k * s, y + 14 * s), (96, 84, 72), 4 * s) for k in range(4)]
@lru_cache(24)
def _antz(n):
    q = n / 20; c = lambda a, b: mix(a, b, q); im = grad_(c((120, 190, 230), (120, 122, 130)), c((240, 238, 206), (196, 180, 160))).copy(); circ(im, (330, 190), 74, c((255, 240, 180), (206, 200, 190)))
    h = 1 - q; poly(im, [(0, 700)] + [(x, 640 - 40 * math.sin(x / 300)) for x in range(0, W + 40, 40)] + [(W, 900), (0, 900)], c((140, 190, 150), (150, 140, 124))); poly(im, [(980, 680), (1180, lerp(690, 420, h)), (1360, lerp(740, 250, h)), (1540, lerp(700, 380, h)), (1800, 680)], c((110, 160, 140), (140, 126, 112)))
    poly(im, [(0, 760)] + [(x, 750 - 24 * math.sin(x / 260 + 1) + 90 * q * math.exp(-((x - 1360) / 260) ** 2)) for x in range(0, W + 40, 40)] + [(W, H), (0, H)], c((108, 176, 96), (150, 128, 96)))
    if q > .5: g = np.random.RandomState(2); [pline(im, [(a, b), (a + 50, b + 16), (a + 84, b + 6), (a + 130, b + 26)], (116, 96, 72), 5) for a, b in zip(g.uniform(60, 1760, 9), g.uniform(830, 1000, 9))]
    return im
def antz(im, q=0.0, t=0.0, fonte=True, arv=True):
    """o mesmo lugar: q 0 antes (fonte, monte, árvores em flor), 1 agora (seco, vale, sem troncos)"""
    q = clamp(q); im[:] = _antz(int(round(q * 20)))
    if arv and q < .97: [florez(im, x, y, s * (1 if q < .75 else 1 - (q - .75) * 4), 1 - q, t) for x, y, s in ((210, 830, .85), (560, 790, .7), (1740, 830, .85))]
    if fonte: fontz(im, 960, 850, .95, 1 - q, t)
def florez(im, x, y, s=1.0, q=1.0, t=0.0):
    """árvore em flor"""
    if s < .06: return
    arvt(im, x, y, s, q, t); g = np.random.RandomState(8); [circ(im, (x + float(np.clip(g.normal(0, 96), -180, 180)) * s, y + (-345 + float(np.clip(g.normal(0, 56), -100, 96))) * s), 11 * s, ((255, 170, 190), (255, 236, 160), (255, 250, 250))[j % 3]) for j in range(int(46 * q))]
def lupaz(im, x, y, r, fn=None, c=GOLD):
    """círculo do jogo das diferenças"""
    circ(im, (x, y), r, RED, 14)
def doisz(im, t=0.0, x=960, q0=0.0, q1=1.0):
    """antes à esquerda, agora à direita, com divisória"""
    A = im.copy(); antz(im, q0, t); antz(A, q1, t); im[:, int(x):] = A[:, int(x):]; rrect(im, x - 7, 0, x + 7, H, 0, WHITE); circ(im, (x, 480), 46, WHITE); [poly(im, [(x + e * 32, 480), (x + e * 10, 464), (x + e * 10, 496)], INK) for e in (-1, 1)]

# ---------- o rio de Minas: rio personagem, casario, sol que vira ouro, peneira e pepitas
@lru_cache(3)
def _minaz(k):
    im = grad_(*(((120, 186, 224), (250, 232, 190)), ((236, 150, 90), (255, 214, 140)), ((22, 26, 60), (74, 66, 110)))[k]).copy(); esc = (0, .12, .55)[k]; m = lambda c: mix(c, (24, 24, 56), esc)
    [poly(im, [(0, 760)] + [(x, b - a * abs(math.sin(x / l + f)) ** .8) for x in range(0, W + 40, 40)] + [(W, 760)], m(c)) for a, b, l, f, c in ((190, 560, 420, .4, (130, 164, 150)), (150, 600, 300, 1.6, (104, 146, 112)))]
    r = np.random.RandomState(7); cs = ((250, 246, 236), (246, 222, 170), (226, 190, 180), (240, 240, 230))
    for j in range(26): x = 60 + j * 72 + r.uniform(-14, 14); y = 610 - 46 * abs(math.sin(j * .5)) + r.uniform(-8, 8); rrect(im, x - 32, y - 58, x + 32, y + 40, 2, m(cs[j % 4])); poly(im, [(x - 40, y - 56), (x + 40, y - 56), (x + 26, y - 82), (x - 26, y - 82)], m((184, 92, 66))); [rrect(im, x + a - 8, y - 38, x + a + 8, y - 12, 1, m((70, 110, 150)) if k < 2 else (255, 214, 120)) for a in (-15, 15)]
    for x in (560, 1370): rrect(im, x - 60, 420, x + 60, 640, 2, m((250, 246, 236))); [(rrect(im, x + e * 66 - 24, 380, x + e * 66 + 24, 640, 2, m((250, 246, 236))), ell(im, (x + e * 66, 380), 28, 26, m((200, 170, 110)))) for e in (-1, 1)]; poly(im, [(x - 60, 424), (x + 60, 424), (x, 366)], m((250, 246, 236))); line(im, (x, 366), (x, 326), m((90, 70, 60)), 6); line(im, (x - 12, 342), (x + 12, 342), m((90, 70, 60)), 6); rrect(im, x - 18, 570, x + 18, 640, 18, m((110, 70, 50)))
    poly(im, [(0, 660)] + [(x, 648 + 12 * math.sin(x / 150)) for x in range(0, W + 40, 40)] + [(W, H), (0, H)], m((120, 150, 90))); return im
def cidmz(im, t=0.0, k=0, sono=0.0, ouro=0.0, claro=0.0, rosto=True, mood='neutro'):
    """rio de Minas com casario; rosto do rio na água; sono 1 dormindo; ouro 0..1 brilho; claro 1 = água limpa"""
    im[:] = _minaz(k); c = mix(mix((176, 132, 84), (70, 160, 200), claro), (24, 24, 56), (0, .1, .5)[k]); poly(im, [(0, 760)] + [(x, 744 + 12 * math.sin(x / 120 + t)) for x in range(0, W + 30, 30)] + [(W, H), (0, H)], c); [pline(im, [(a, 800 + 40 * j + 8 * math.sin(a / 70 + t * 1.4 + j)) for a in range((j * 230) % 400, W, 24) if (a // 240 + j) % 3], mix(c, WHITE, .22), 6) for j in range(6)]
    if ouro > 0: g = np.random.RandomState(5); [circ(im, ((x + t * 30) % W, y), 5 + 5 * abs(math.sin(t * 3 + x)), mix(c, (255, 222, 90), ouro)) for x, y in zip(g.uniform(0, W, 60), g.uniform(780, 860, 60))]
    if rosto: rostor(im, 960, 800, 1.0, t, sono, mood)
def rostor(im, x, y, s=1.0, t=0.0, sono=0.0, mood='neutro'):
    """o rosto do rio"""
    y += 6 * s * math.sin(t * 1.6)
    for e in (-1, 1):
        if sono > .5: arc(im, (x + e * 76 * s, y - 6 * s), 30 * s, 16 * s, 10, 170, INK, 9 * s)
        else: ell(im, (x + e * 76 * s, y), 30 * s, 34 * s, WHITE); circ(im, (x + e * 76 * s + 6 * math.sin(t) * s, y + 4 * s), 15 * s, INK)
    arc(im, (x, y + (24 if mood != 'triste' else 56) * s), 44 * s, 22 * s, *((15, 165) if mood != 'triste' else (200, 340)), INK, 9 * s)
    if sono > .5: [T(im, 'z', x + (130 + 46 * k) * s, y - (50 + 46 * k + 10 * math.sin(t * 2 + k)) * s, int((50 + 16 * k) * s), WHITE, 'bold') for k in range(3)]
def penez(im, x, y, s=1.0, t=0.0, num=None, n=9):
    """peneira de garimpo com pepitas"""
    x += 8 * math.sin(t * 5) * s; ell(im, (x, y), 230 * s, 96 * s, (120, 84, 54)); ell(im, (x, y - 10 * s), 204 * s, 78 * s, (176, 138, 92)); g = np.random.RandomState(4); [line(im, (x - 190 * s + 42 * k * s, y - 40 * s), (x - 190 * s + 42 * k * s, y + 26 * s), (150, 114, 74), 3) for k in range(10)]; [pepz(im, x + a * s, y - 14 * s + b * s, .34 * s, t + a) for a, b in zip(g.uniform(-140, 140, n), g.uniform(-34, 30, n))]
    if num: pepz(im, x, y - 40 * s, 1.0 * s, t); T(im, str(num), x, y - 42 * s, int(110 * s), BROWN, 'anton')
def pepz(im, x, y, s=1.0, t=0.0): poly(im, xf([(-90, 10), (-60, -56), (10, -76), (74, -44), (94, 20), (40, 66), (-44, 60)], x, y, s, 0), GOLD); poly(im, xf([(-56, -30), (6, -58), (40, -30), (-20, -6)], x, y, s, 0), (255, 226, 130)); k = .5 + .5 * math.sin(t * 4); poly(im, xf([(60, -80), (66, -58), (88, -52), (66, -46), (60, -24), (54, -46), (32, -52), (54, -58)], x, y, s * (.5 + .7 * k), 0), WHITE) if s > .3 else None
def raioz(im, x, y, q, t=0.0, y1=780):
    """raios do sol que entram na água e viram ouro"""
    [layer(im, .5, lambda v, k=k: poly(v, [(x - 16 + 10 * k, y), (x + 16 + 10 * k, y), (960 + 150 * k + 40, lerp(y, y1, q)), (960 + 150 * k - 40, lerp(y, y1, q))], (255, 226, 120))) for k in range(-3, 4)]
def despz(im, x, y, s=1.0, t=0.0):
    """despertador"""
    a = 6 * math.sin(t * 40); [circ(im, (x + e * 84 * s + a, y - 120 * s), 42 * s, RED) for e in (-1, 1)]; [line(im, (x + e * 70 * s, y + 90 * s), (x + e * 110 * s, y + 140 * s), RED, 18 * s) for e in (-1, 1)]; circ(im, (x + a * .5, y), 130 * s, RED); circ(im, (x + a * .5, y), 106 * s, WHITE); [line(im, (x + a * .5, y), (x + a * .5 + b * s, y + c * s), INK, 11 * s) for b, c in ((0, -74), (50, 24))]; circ(im, (x + a * .5, y), 10 * s, INK)

# ---------- o colar da peregrina: contas com símbolo, caminhante, tear, irmãos do céu, roda e quatro cantos
PZ = [(232, 176, 60), (232, 96, 60), (60, 150, 170), (120, 170, 80), (214, 60, 66), (150, 120, 200)]
def contaz(im, x, y, r, k=0, t=0.0, q=1.0):
    """conta grande do colar; k 0 caminho, 1 família, 2 memória, 3 quatro cantos, 4 grito, 5 vento"""
    if q <= .02: return
    r *= q; c = PZ[k % 6]; ell(im, (x + r * .06, y + r * .1), r * 1.03, r, mix(c, INK, .55)); circ(im, (x, y), r, c); circ(im, (x, y), r * .8, mix(c, INK, .22)); W_ = (255, 244, 222); lw = max(3, r * .085); f = lambda a, b: (x + a * r, y + b * r)
    if k == 0: pline(im, [f(-.5 + .1 * j, .42 - .085 * j + .16 * math.sin(j * 1.1)) for j in range(11)], W_, lw); [ell(im, f(*p), r * .07, r * .1, W_, 30) for p in ((-.42, -.05), (-.16, -.24), (.06, -.5))]
    if k == 1: circ(im, f(0, -.16), r * .24, W_); [line(im, f(.34 * math.cos(a), -.16 + .34 * math.sin(a)), f(.48 * math.cos(a), -.16 + .48 * math.sin(a)), W_, lw * .8) for a in np.linspace(math.pi, 2 * math.pi, 7)]; pline(im, [f(-.55 + .11 * j, .38 + .07 * math.sin(j * 1.3)) for j in range(11)], W_, lw)
    if k == 2: pline(im, [f(-.55, .2), f(-.2, -.34), f(.04, .04), f(.24, -.2), f(.55, .2)], W_, lw); [pline(im, [f(-.45 + .1 * j, .36 + .16 * m + .04 * math.sin(j * 1.4)) for j in range(10)], W_, lw * .8) for m in range(2)]
    if k == 3: [poly(im, [f(0, 0), f(.6 * math.cos(a - .34), .6 * math.sin(a - .34)), f(.6 * math.cos(a + .34), .6 * math.sin(a + .34))], cc) for a, cc in ((-math.pi / 2, (250, 206, 60)), (0, (226, 60, 50)), (math.pi / 2, (250, 248, 240)), (math.pi, (30, 24, 28)))]
    if k == 4: circ(im, f(-.3, 0), r * .16, W_); [arc(im, f(-.3, 0), r * (.34 + .22 * m), r * (.34 + .22 * m), -52, 52, W_, lw) for m in range(3)]
    if k == 5: pline(im, [f((.06 + .042 * j) * math.cos(j * .62), (.06 + .042 * j) * math.sin(j * .62)) for j in range(14)], W_, lw)
    ell(im, f(-.36, -.5), r * .2, r * .11, mix(c, WHITE, .6), -38); circ(im, f(0, -.93), r * .07, mix(c, INK, .7))
MIU = [(250, 206, 60), (226, 60, 50), (250, 248, 240), (40, 32, 36), (70, 170, 120), (60, 130, 190)]
def colaz(im, n=6.0, t=0.0, x=960, y=150, w=700, h=560, r=84, falta=True):
    """o colar inteiro, em U: contas miúdas no fio e seis pedras; n = quantas já entraram"""
    A = np.linspace(math.pi * .985, math.pi * .015, 121); P_ = [(x + w * math.cos(a), y + h * math.sin(a) + 5 * math.sin(t * 1.4 + a * 2)) for a in A]; pline(im, P_, (238, 214, 170), max(4, r * .09)); I = [11 + 19.6 * k for k in range(6)]; esp = 1.45 * r
    [circ(im, p, r * .17, MIU[j % 6]) for j, p in enumerate(P_[::3]) if all(math.hypot(p[0] - P_[int(i)][0], p[1] - P_[int(i)][1]) > r * 1.18 for i in I) and p[1] > y + 10]
    for k, i in enumerate(I):
        p = P_[int(i)]; q = clamp(n - k)
        if q < .98 and falta: circ(im, p, r * .92, mix(DARK, (238, 214, 170), .18)); arc(im, p, r * .92, r * .92, 0, 360, (238, 214, 170), 4)
        contaz(im, p[0], p[1] - (1 - q) * 130, r * 1.06, k, t, 1 if q > 0 else 0)
@lru_cache(4)
def _matz(k):
    im = np.ascontiguousarray(grad_(*(((250, 178, 110), (255, 226, 170)), ((60, 26, 48), (176, 78, 60)), ((20, 18, 50), (70, 44, 88)), ((214, 176, 140), (240, 214, 178)))[k])); N_ = (30, 16, 40); e = (0, .3, .58, 0)[k]; m = lambda c: mix(c, N_, e); r = np.random.RandomState(7)
    if k == 2: [circ(im, (r.randint(0, W), r.randint(0, 480)), r.uniform(1, 3.2), (246, 236, 220)) for _ in range(130)]
    poly(im, [(0, 760)] + [(a, 560 - 120 * abs(math.sin(a / 300 + .5)) ** .9) for a in range(0, W + 40, 40)] + [(W, 760)], m((186, 120, 100)))
    if k != 3: poly(im, [(0, 760)] + [(a, 640 - 26 * abs(math.sin(a / 62.))) for a in range(0, W + 16, 16)] + [(W, 760)], m((52, 120, 84))); poly(im, [(0, 780)] + [(a, 700 - 30 * abs(math.sin(a / 46. + 1))) for a in range(0, W + 16, 16)] + [(W, 780)], m((36, 96, 70)))
    else: [(rrect(im, a, 700 - h, a + 104, 760, 2, (150, 128, 122)), [rrect(im, a + 14 + 28 * i, 700 - h + 22 + 46 * j, a + 32 + 28 * i, 700 - h + 46 + 46 * j, 0, (206, 180, 156)) for i in range(3) for j in range(int((h - 20) / 46))]) for a, h in zip(range(10, W, 128), (180, 300, 240, 380, 210, 330, 270, 400, 230, 350, 200, 310, 260, 360, 220))]
    poly(im, [(0, H), (0, 750)] + [(a, 748 + 14 * math.sin(a / 260)) for a in range(0, W + 40, 40)] + [(W, H)], m((176, 92, 56) if k != 3 else (170, 150, 140))); poly(im, [(700, H), (900, 750), (1020, 750), (1300, H)], m((222, 150, 96) if k != 3 else (120, 110, 114)))
    return im
def matz(im, t=0.0, k=0):
    """terra e mata: 0 manhã, 1 entardecer de urucum, 2 noite, 3 cidade de concreto"""
    im[:] = _matz(k)
    if k == 0: circ(im, (1560, 210), 82, (255, 236, 150))
def canz(im, x, y, s=1.0, act='pe', d=1, t=0.0, mood='riso', i=0):
    """a peregrina: cabelo comprido, vestido, sacola e colar; act pe | anda | canta | tece | grita | abre | dor"""
    k = ((160, 98, 62), (146, 88, 56), (178, 114, 76))[i % 3]; v = ((206, 74, 48), (40, 120, 120), (222, 160, 60))[i % 3]; HC = (26, 18, 24); z = math.sin(t * (6 if act == 'anda' else 2.4)); y += (3 * z if act != 'anda' else -6 * abs(z)) * s * .6; f = lambda a, b: (x + d * a * s, y + b * s)
    poly(im, [f(-44, -372), f(30, -372), f(20, -190), f(-66, -176)], HC); L = 26 * z if act == 'anda' else 0; [(line(im, f(e * 17, -70), f(e * 19 + e * L, -8), k, 21 * s), ell(im, f(e * 19 + e * L + 8, -5), 21 * s, 10 * s, (92, 56, 40))) for e in (-1, 1)]
    poly(im, [f(-37, -286), f(37, -286), f(46, -190), f(84, -46), f(-84, -46), f(-46, -190)], v); [pline(im, [f(-80 + 16 * j, -62 - 9 * (j % 2)) for j in range(11)], (255, 226, 160), 6 * s)]; line(im, f(-44, -196), f(44, -196), mix(v, INK, .35), 10 * s)
    line(im, f(0, -304), f(0, -278), mix(k, INK, .14), 27 * s)
    A = {'canta': (f(36, -272), f(74, -300), f(112, -350 + 8 * z)), 'grita': (f(36, -272), f(66, -310), f(46, -352)), 'abre': (f(36, -272), f(92, -286), f(148, -326 + 8 * z)), 'tece': (f(36, -272), f(64, -214), f(30 + 10 * z, -206)), 'dor': (f(36, -272), f(56, -222), f(6, -246)), 'anda': (f(36, -272), f(66, -226), f(96, -236))}.get(act, (f(36, -272), f(56, -214), f(48, -160)))
    B = {'grita': (f(-36, -272), f(-66, -310), f(-40, -352)), 'abre': (f(-36, -272), f(-92, -286), f(-148, -326 - 8 * z)), 'tece': (f(-36, -272), f(-60, -214), f(-22 - 10 * z, -200))}.get(act, (f(-36, -272), f(-56, -214), f(-48, -160)))
    if act == 'anda': line(im, f(98, -340), f(102, -4), (120, 78, 48), 11 * s)
    H_ = f(0, -336); circ(im, f(-3, -344), 50 * s, HC); ell(im, H_, 39 * s, 44 * s, k); poly(im, [f(-41, -334), f(-40, -376), f(0, -394), f(40, -376), f(41, -346), f(26, -366), f(0, -372), f(-26, -364)], HC)
    [pline(im, [(x + w_ * s * math.cos(a), y - 292 * s + h_ * s * math.sin(a)) for a in np.linspace(.12, math.pi - .12, 14)], c, 7 * s) for w_, h_, c in ((26, 24, (250, 206, 60)), (32, 40, (250, 248, 240)), (38, 56, (60, 150, 170)))]
    [(pline(im, P_, k, 18 * s), circ(im, P_[-1], 12 * s, k), line(im, P_[0], lp2(P_[0], P_[1], .55), v, 27 * s)) for P_ in (B, A)]
    [(arc(im, f(e * 14 + 4, -338), 8 * s, 6 * s, 190, 350, INK, 4 * s) if act in ('canta', 'grita', 'dor') else circ(im, f(e * 14 + 4, -338), 5 * s, INK)) for e in (-1, 1)]; [line(im, f(e * 25 - 2, -326), f(e * 25 + 8, -326), (206, 50, 46), 5 * s) for e in (-1, 1)]
    if act in ('canta', 'grita'): ell(im, f(4, -312), 9 * s, (8 + 5 * abs(math.sin(t * 7))) * s + (5 * s if act == 'grita' else 0), (90, 24, 30))
    else: arc(im, f(4, -316 if mood == 'riso' else -304), 12 * s, 8 * s, *((20, 160) if mood == 'riso' else (200, 340)), (90, 34, 34), 5 * s)
    ell(im, f(-34, -372), 9 * s, 26 * s, (226, 60, 50), -28 * d)
def notaz(im, x, y, t=0.0, n=5, c=(255, 226, 150), dx=1): [layer(im, .95 * (1 - ((t * .3 + k / n) % 1)) ** .5, lambda v, k=k: contaz(v, x + dx * 420 * ((t * .3 + k / n) % 1), y - 170 * ((t * .3 + k / n) % 1) + 34 * math.sin(k * 2 + t * 2), 34, k, t)) for k in range(n)]
def luaz(im, x, y, s=1.0, t=0.0, mood='riso'):
    """irmã Lua"""
    layer(im, .2, lambda v: circ(v, (x, y), (128 + 5 * math.sin(t * 2)) * s, (236, 230, 255))); circ(im, (x, y), 96 * s, (240, 236, 226)); [circ(im, (x + a * s, y + b * s), r * s, (218, 212, 208)) for a, b, r in ((-50, -44, 17), (52, 42, 14), (48, -54, 10))]; [arc(im, (x + e * 30 * s, y - 8 * s), 13 * s, 9 * s, 190, 350, INK, 6 * s) for e in (-1, 1)]; arc(im, (x, y + 20 * s), 25 * s, 17 * s, 15, 165, (120, 60, 80), 6 * s); [circ(im, (x + e * 54 * s, y + 18 * s), 12 * s, (240, 180, 180)) for e in (-1, 1)]
def ventof(im, x, y, s=1.0, t=0.0, d=1):
    """irmão Vento: rosto feito de voltas de ar"""
    C_ = (206, 236, 240); [pline(im, [(x - d * (90 + 26 * m) * s + d * 14 * j * s, y + (-60 + 60 * m) * s + 16 * s * math.sin(j * .7 + t * 3 + m)) for j in range(-10, 1)], C_, 15 * s) for m in range(3)]; circ(im, (x, y), 104 * s, C_); pline(im, [(x + d * (112 - 9 * j) * s * math.cos(-1.4 + j * .42), y - 78 * s + (76 - 6 * j) * s * math.sin(-1.4 + j * .42)) for j in range(12)], mix(C_, (60, 150, 180), .4), 11 * s)
    [arc(im, (x + (d * 22 + e * 32) * s, y - 8 * s), 13 * s, 9 * s, 10, 170, INK, 6 * s) for e in (-1, 1)]; ell(im, (x + d * 40 * s, y + 40 * s), 15 * s, 17 * s, (70, 110, 130)); [pline(im, [(x + d * (70 + 24 * j) * s, y + (40 + 26 * (m - 1) * (1 + j * .12)) * s + 9 * s * math.sin(j + t * 6)) for j in range(9)], WHITE, 9 * s) for m in range(3)]
def tearz(im, x, y, w=560, h=420, q=1.0, t=0.0):
    """tear: moldura, urdidura e trama que cresce de baixo para cima"""
    c = (128, 82, 50); n = int(14 * clamp(q)); [line(im, (x - w / 2 + 30 + (w - 60) / 18 * j, y - h / 2), (x - w / 2 + 30 + (w - 60) / 18 * j, y + h / 2), (246, 230, 200), 4) for j in range(19)]; dy = (h - 50) / 14
    for r_ in range(n):
        yy = y + h / 2 - 34 - dy * r_; rrect(im, x - w / 2 + 24, yy - dy * .46, x + w / 2 - 24, yy + dy * .46, 6, PZ[(r_ // 2) % 6])
        if r_ % 2: [poly(im, [(x + (w - 90) / 8 * (j - 3.5) + a, yy + b) for a, b in ((-14, 0), (0, -dy * .4), (14, 0), (0, dy * .4))], (255, 244, 222)) for j in range(8)]
    if 0 < q < 1: yy = y + h / 2 - 34 - dy * n; X = x + (w / 2 - 80) * math.sin(t * 3); line(im, (x - w / 2 + 24, yy), (X, yy), PZ[(n // 2) % 6], 9); poly(im, [(X - 60, yy), (X, yy - 17), (X + 60, yy), (X, yy + 17)], (222, 168, 100))
    [rrect(im, x - w / 2 - 26, y + e * h / 2 - 15, x + w / 2 + 26, y + e * h / 2 + 15, 10, c) for e in (-1, 1)]; [rrect(im, x + e * w / 2 - 15, y - h / 2 - 40, x + e * w / 2 + 15, y + h / 2 + 44, 10, mix(c, INK, .2)) for e in (-1, 1)]
def rodaz(im, x, y, t=0.0, n=10, R=560, s=1.0, q=1.0):
    """círculo de gente em volta do fogo, dos velhos às crianças"""
    ell(im, (x, y), R * 1.06, R * .30, (206, 122, 74)); ell(im, (x, y), R * .8, R * .21, (186, 104, 62)); P_ = sorted(((x + R * math.cos(a), y + R * .27 * math.sin(a), k) for k, a in enumerate(np.linspace(0, 2 * math.pi, n + 1)[:-1] + t * .05)), key=lambda p: p[1]); fogo = [0]
    for a, b, k in P_:
        if b > y and fogo[0] == 0: fire(im, x, y + 20, 1.5 * s, t); fogo[0] = 1
        if k < n * q: indig(im, a, b + 40, (.62 if k % 3 == 2 else 1.0) * s * lerp(.86, 1.14, (b - y + R * .27) / (R * .54)), t, k, 'parado', 1 if a < x else -1, 'riso')
def dentez(im, x, y, s=1.0, q=0.0, t=0.0):
    """dente-de-leão que solta as sementes; q 0 inteiro, 1 vazio"""
    pline(im, [(x + 10 * s * math.sin(j * .4), y + 34 * j * s) for j in range(11)], (110, 160, 90), 12 * s); circ(im, (x, y), 20 * s, (150, 120, 80))
    for k in range(26):
        a = k * 2.4; r = (56 + 40 * ((k * 7) % 5) / 4) * s; p = (x + r * math.cos(a), y + r * math.sin(a)); u = clamp(q * 1.8 - k / 32)
        if u > 0: p = (p[0] + u * (500 + 34 * k) * s, p[1] - u * (150 - 14 * (k % 12)) * s + 24 * s * math.sin(t * 2 + k) * u)
        else: line(im, (x, y), p, (230, 224, 210), 3 * s)
        [line(im, p, (p[0] + 20 * s * math.cos(a + b), p[1] + 20 * s * math.sin(a + b)), WHITE, 4 * s) for b in (-.8, -.4, 0, .4, .8)]; circ(im, p, 5 * s, (150, 110, 70))
def cantoz(im, x, y, R, t=0.0, n=4, gira=0.0):
    """quatro cantos: norte, sul, leste e oeste nas quatro cores"""
    circ(im, (x, y), R * 1.1, (90, 50, 40)); circ(im, (x, y), R * 1.02, (238, 214, 170))
    for k, (c, nome) in enumerate((((250, 206, 60), 'N'), ((226, 60, 50), 'L'), ((250, 248, 240), 'S'), ((36, 28, 32), 'O'))):
        if k < n: a = -math.pi / 2 + k * math.pi / 2 + gira; poly(im, [(x, y)] + [(x + R * math.cos(a + b), y + R * math.sin(a + b)) for b in np.linspace(-.78, .78, 16)], c); a -= gira; T(im, nome, x + R * 1.36 * math.cos(a), y + R * 1.36 * math.sin(a), int(R * .46), WHITE, 'anton')
    circ(im, (x, y), R * .2, (238, 214, 170)); circ(im, (x, y), R * .13, (176, 92, 56))

# ---------- o caminho de Ogum: gente de hoje de corpo inteiro, Ogum, rota com seis paradas, escritório, casa e praia
CST = {'joao': (SKINS[0], (244, 190, 60), (52, 74, 120), (26, 20, 26)), 'mae': (SKINS[0], (248, 246, 238), (248, 246, 238), (240, 240, 250)), 'otavio': ((232, 190, 160), (92, 98, 116), (74, 80, 98), (180, 182, 190)), 'medica': (SKINS[2], (246, 250, 252), (110, 170, 180), (60, 40, 34))}
def genz(im, x, y, s=1.0, quem='joao', act='pe', d=1, t=0.0, mood='neutro'):
    """joao (narrador), mae (mãe de santo), otavio (patrão), medica; act pe | fala | peito | cruza | dor | anda | estende | cartas"""
    k, c, b, hc = CST[quem]; z = math.sin(t * (6 if act == 'anda' else 2.2)); f = lambda a, b_: (x + d * a * s, y + b_ * s); dk = mix(c, INK, .18); L = 24 * z if act == 'anda' else 0; h_ = f(4 if act != 'dor' else 12, -330 + 1.5 * z)
    if quem == 'mae':
        poly(im, [f(-40, -196), f(40, -196), f(92, -8), f(-92, -8)], b); [pline(im, [f(-88 + 16 * j + 0, -26 - 10 * (j % 2) - 52 * m) for j in range(12) if abs(-88 + 16 * j) < 88 - 18 * m], (206, 226, 236), 5 * s) for m in range(2)]; [ell(im, f(e * 26, -5), 20 * s, 9 * s, (170, 130, 90)) for e in (-1, 1)]
    else: [(line(im, f(e * 17, -170), f(e * 20 + e * L, -14), b, 32 * s), ell(im, f(e * 20 + e * L + 8, -8), 24 * s, 11 * s, (240, 240, 244) if quem == 'joao' else (40, 34, 40))) for e in (-1, 1)]
    if quem == 'joao': rrect(im, *sorted((f(-60, 0)[0], f(-26, 0)[0])), y - 280 * s, 0, 0, (0, 0, 0)) if 0 else rrect(im, min(f(-62, 0)[0], f(-22, 0)[0]), y - 276 * s, max(f(-62, 0)[0], f(-22, 0)[0]), y - 188 * s, 14 * s, (200, 74, 60))
    line(im, f(0, -300), f(0, -268), mix(k, INK, .16), 28 * s); rrect(im, x - 43 * s, y - 284 * s, x + 43 * s, y - 160 * s, 24 * s, c)
    if quem == 'otavio': poly(im, [f(-16, -284), f(16, -284), f(0, -220)], WHITE); poly(im, [f(-6, -274), f(6, -274), f(10, -214), f(0, -200), f(-10, -214)], (170, 50, 56)); line(im, f(0, -200), f(0, -164), dk, 4 * s)
    if quem == 'medica': poly(im, [f(-16, -284), f(16, -284), f(0, -240)], (110, 170, 180)); poly(im, [f(-46, -190), f(46, -190), f(56, -96), f(-56, -96)], c); pline(im, [f(-18, -280), f(-14, -236), f(6, -222), f(20, -240), f(18, -280)], (60, 70, 90), 5 * s)
    if quem == 'joao': line(im, f(-24, -282), f(-24, -190), (200, 74, 60), 9 * s)
    A = {'fala': (f(38, -262), f(78, -226), f(112, -262 + 10 * z)), 'peito': (f(38, -262), f(62, -206), f(8, -224)), 'cruza': (f(38, -262), f(60, -212), f(-22, -216)), 'dor': (f(38, -262), f(74, -286), f(40, -340)), 'estende': (f(38, -262), f(84, -232), f(136, -236)), 'cartas': (f(38, -262), f(70, -214), f(56, -196)), 'anda': (f(38, -262), f(60, -212), f(60 + 16 * z, -170))}.get(act, (f(38, -262), f(56, -208), f(50, -156)))
    B = {'cruza': (f(-38, -262), f(-60, -212), f(20, -204)), 'cartas': (f(-38, -262), f(-60, -210), f(-10, -196)), 'dor': (f(-38, -262), f(-58, -212), f(4, -196))}.get(act, (f(-38, -262), f(-56, -208), f(-50 - (16 * z if act == 'anda' else 0), -156)))
    [(pline(im, P_, dk if quem != 'mae' else (232, 236, 240), 25 * s), circ(im, P_[-1], 13 * s, k)) for P_ in (B, A)]
    hx, hy = h_; circ(im, (hx - d * 38 * s, hy + 4 * s), 9 * s, k); ell(im, h_, 40 * s, 46 * s, k)
    if quem == 'joao': [circ(im, (hx + 40 * s * math.cos(a), hy - 14 * s + 36 * s * math.sin(a)), 15 * s, hc) for a in np.linspace(math.pi * .98, math.pi * 2.02, 9)]; ell(im, (hx, hy - 34 * s), 34 * s, 18 * s, hc)
    if quem == 'otavio': [circ(im, (hx + e * 38 * s, hy - 10 * s), 13 * s, hc) for e in (-1, 1)]; ell(im, (hx, hy - 38 * s), 33 * s, 11 * s, hc)
    if quem == 'medica': poly(im, [(hx + 43 * s * math.cos(a), hy - 6 * s + 44 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 14)] + [(hx + 30 * s, hy - 22 * s), (hx - 30 * s, hy - 22 * s)], hc); circ(im, (hx - d * 34 * s, hy - 34 * s), 18 * s, hc)
    if quem == 'mae':
        poly(im, [(hx + 45 * s * math.cos(a), hy - 14 * s + 48 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)], WHITE); ell(im, (hx, hy - 60 * s), 30 * s, 20 * s, WHITE); [arc(im, (hx, hy - 14 * s), (45 - 12 * m) * s, (24 + 8 * m) * s, 190, 350, (200, 214, 226), 4 * s) for m in range(2)]
        [pline(im, [(x + w_ * s * math.cos(a), y - 278 * s + e_ * s * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 14)], cc, 7 * s) for w_, e_, cc in ((28, 50, (44, 90, 190)), (22, 34, (60, 160, 110)))]
    fch = mood == 'sereno'; [arc(im, (hx + (d * 5 + e * 14) * s, hy), 8 * s, 6 * s, 10, 170, INK, 4 * s) if fch else circ(im, (hx + (d * 5 + e * 14) * s, hy), (5 if mood != 'medo' else 7) * s, INK) for e in (-1, 1)]
    if mood in ('raiva', 'triste', 'medo'): [line(im, (hx + (d * 5 + e * 7) * s, hy + (-12 if mood == 'raiva' else -19) * s), (hx + (d * 5 + e * 22) * s, hy + (-19 if mood == 'raiva' else -12) * s), mix(hc, INK, .4) if quem != 'mae' else INK, 5 * s) for e in (-1, 1)]
    if quem == 'otavio': [arc(im, (hx + (d * 5 + e * 14) * s, hy), 12 * s, 11 * s, 0, 360, (50, 54, 70), 3 * s) for e in (-1, 1)]
    if act == 'fala': ell(im, (hx + d * 6 * s, hy + 24 * s), 10 * s, (4 + 5 * abs(math.sin(t * 7))) * s, (120, 40, 46))
    elif mood in ('raiva', 'triste', 'medo'): arc(im, (hx + d * 6 * s, hy + 30 * s), 11 * s, 7 * s, 200, 340, (120, 40, 46), 5 * s)
    else: arc(im, (hx + d * 6 * s, hy + (18 if mood in ('riso', 'sereno') else 21) * s), 12 * s, (8 if mood in ('riso', 'sereno') else 3) * s, 20, 160, (120, 40, 46), 5 * s)
def ogumz(im, x, y, s=1.0, act='pe', d=1, t=0.0):
    """Ogum: guerreiro sereno de azul e verde, espada; act pe | abre | vergonha | jura | luta"""
    k = (92, 58, 42); A1, A2, OU = (30, 78, 176), (40, 150, 110), (236, 196, 90); z = math.sin(t * 2); f = lambda a, b: (x + d * a * s, y + b * s); bx = 14 if act == 'vergonha' else 0; w_ = 10 * math.sin(t * 1.8)
    poly(im, [f(-36, -290), f(36, -290), f(78 + w_, -60), f(20, -34), f(-96 + w_, -40)], (22, 52, 118)); [(line(im, f(e * 20, -120), f(e * 24, -10), k, 25 * s), rrect(im, x + (e * 24 - 17) * s, y - 62 * s, x + (e * 24 + 17) * s, y - 16 * s, 7 * s, OU), ell(im, f(e * 24 + 7, -6), 24 * s, 10 * s, (70, 46, 34))) for e in (-1, 1)]
    poly(im, [f(-40, -186), f(40, -186), f(66, -84), f(-66, -84)], A1); [poly(im, [f(-60 + 30 * j, -84), f(-34 + 30 * j, -84), f(-47 + 30 * j, -60)], (A2, OU)[j % 2]) for j in range(5)]; rrect(im, x - 44 * s, y - 286 * s, x + 44 * s, y - 176 * s, 22 * s, A1); poly(im, [f(-44, -262), f(-20, -284), f(46, -196), f(38, -178)], A2); rrect(im, x - 46 * s, y - 192 * s, x + 46 * s, y - 174 * s, 6 * s, OU); circ(im, f(0, -183), 13 * s, OU)
    line(im, f(0, -304), f(0, -276), mix(k, INK, .2), 28 * s); hx, hy = f(bx, -336 + bx * 1.2)
    def esp(p, a): q = lambda L: xf(L, p[0], p[1], s, a); poly(im, q([(-10, -10), (-13, -170), (0, -200), (13, -170), (10, -10)]), (214, 224, 234)); line(im, *q([(0, -16), (0, -166)]), (160, 176, 194), 4 * s); poly(im, q([(-34, -14), (34, -14), (34, 0), (-34, 0)]), OU); line(im, *q([(0, 0), (0, 32)]), (90, 58, 40), 11 * s); circ(im, q([(0, 36)])[0], 9 * s, OU)
    A = {'abre': (f(40, -262), f(84, -292), f(108, -350 + 4 * z)), 'luta': (f(40, -262), f(92, -270), f(136, -250 + 14 * math.sin(t * 7))), 'vergonha': (f(40, -262), f(60, -210), f(22, -200)), 'jura': (f(40, -262), f(66, -206), f(8, -226))}.get(act, (f(40, -262), f(70, -210), f(78, -156))); B = {'vergonha': (f(-40, -262), f(-60, -212), f(-12, -196))}.get(act, (f(-40, -262), f(-66, -210), f(-62, -152)))
    if act == 'vergonha': esp(f(120, -14), 96 * d)
    if act == 'jura': esp(B[-1], 180 - 8 * d)
    if act in ('pe', 'abre', 'luta'): esp(A[-1], {'pe': 172, 'abre': 14 * d, 'luta': 58 * d}[act])
    [(pline(im, P_, k, 23 * s), circ(im, P_[-1], 14 * s, k), line(im, lp2(P_[1], P_[2], .3), lp2(P_[1], P_[2], .75), OU, 27 * s)) for P_ in (B, A)]; [circ(im, f(e * 42, -266), 21 * s, OU) for e in (-1, 1)]
    ell(im, (hx, hy), 40 * s, 46 * s, k); poly(im, [(hx + 45 * s * math.cos(a), hy - 10 * s + 48 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)], (190, 204, 218)); rrect(im, hx - 48 * s, hy - 20 * s, hx + 48 * s, hy - 6 * s, 5 * s, OU); [ell(im, (hx + e * 0, hy - (58 + 11 * j) * s), (22 - 4 * j) * s, 14 * s, (A1, A2, A1)[j]) for j in range(3) for e in (0,)]
    fe = act in ('vergonha', 'jura'); [arc(im, (hx + (d * 5 + e * 14) * s, hy + 8 * s), 8 * s, 6 * s, 10, 170, INK, 4 * s) if fe else circ(im, (hx + (d * 5 + e * 14) * s, hy + 8 * s), 5 * s, INK) for e in (-1, 1)]; arc(im, (hx + d * 5 * s, hy + (34 if act == 'vergonha' else 24) * s), 11 * s, 6 * s, *((200, 340) if act == 'vergonha' else (20, 160)), (46, 22, 22), 5 * s)
RT = [(180, 760), (330, 640), (250, 480), (430, 360), (640, 440), (700, 620), (880, 700), (1050, 580), (1010, 400), (1160, 270), (1360, 330), (1500, 460), (1660, 470)]
def _rt(n=160): P_ = np.array(RT, float); u = np.linspace(0, len(RT) - 1, n); i = np.minimum(u.astype(int), len(RT) - 2); f = u - i; g = lambda j: P_[np.clip(j, 0, len(RT) - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); f = f[:, None]; return [tuple(p) for p in .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)]
RQ = [.13, .29, .44, .60, .755, .93]
def rotaz(im, n=0.0, t=0.0, x0=0, k=1.0, noite_=False):
    """mapa do caminho até o mar com seis paradas; n = quantas já alcançadas"""
    im[:] = (118, 176, 128); r = np.random.RandomState(3); g = lambda p: (x0 + p[0] * k, p[1] * k + (1 - k) * 460 + 54); mx = x0 + 1690 * k; poly(im, [(mx + 40 * math.sin(yy / 90 + t), yy) for yy in range(0, H + 40, 40)] + [(W, H), (W, 0)], (240, 218, 160)); poly(im, [(mx + 70 + 30 * math.sin(yy / 90 + t), yy) for yy in range(0, H + 40, 40)] + [(W, H), (W, 0)], (40, 130, 180)); P_ = [g(p) for p in _rt()]
    pline(im, P_, (74, 78, 96), 58 * k); [line(im, P_[j], P_[j + 2], (250, 230, 150), 5 * k) for j in range(2, 156, 5)]; q = RQ[min(5, int(n) - 1)] if n >= 1 else 0; a = RQ[min(5, int(n) - 2)] if n >= 2 else 0
    for j, u in enumerate(RQ):
        p = P_[int(u * 159)]; on = n >= j + 1; c = PCOL_[j] if on else (150, 160, 170); y_ = p[1] - 92 * k - (6 * math.sin(t * 3) if int(n) == j + 1 else 0); poly(im, [(p[0] - 26 * k, y_ + 22 * k), (p[0] + 26 * k, y_ + 22 * k), (p[0], p[1] - 4)], mix(c, INK, .25)); circ(im, (p[0], y_), 48 * k, mix(c, INK, .25)); circ(im, (p[0], y_), 42 * k, c); T(im, str(j + 1), p[0], y_ + 2, int(62 * k), WHITE if j in (0, 4, 5) or not on else INK, 'anton')
PCOL_ = [(60, 120, 210), (250, 206, 60), (84, 200, 120), (250, 150, 70), (40, 160, 170), (190, 110, 210)]
@lru_cache(3)
def _escz(k):
    im = np.ascontiguousarray(grad_(*(((206, 214, 222), (232, 234, 236)), ((150, 96, 76), (214, 150, 110)), ((206, 232, 236), (238, 246, 248)))[k]))
    if k == 0:
        rrect(im, 1240, 120, 1780, 520, 6, (120, 84, 62)); rrect(im, 1260, 140, 1760, 500, 2, (150, 200, 226)); [rrect(im, 1270 + 96 * j, 500 - h, 1350 + 96 * j, 500, 0, (112, 140, 166)) for j, h in enumerate((170, 250, 200, 290, 150))]; rrect(im, 1502, 140, 1518, 500, 0, (120, 84, 62)); rrect(im, 120, 110, 720, 620, 4, (110, 74, 54)); r = np.random.RandomState(2)
        for j in range(3):
            rrect(im, 140, 130 + 162 * j, 700, 272 + 162 * j, 0, (82, 54, 42)); a = 150
            while a < 670: w_ = r.randint(24, 40); hh = r.randint(94, 130); rrect(im, a, 272 + 162 * j - hh, a + w_, 272 + 162 * j, 2, ((140, 50, 54), (50, 90, 110), (180, 140, 70), (70, 100, 80))[r.randint(4)]); a += w_ + 3
        rrect(im, 0, 760, W, H, 0, (134, 96, 74))
    if k == 1:
        rrect(im, 1330, 130, 1700, 470, 8, (246, 238, 220)); rrect(im, 1350, 150, 1680, 450, 2, (255, 206, 130)); poly(im, [(1330, 130), (1450, 130), (1370, 470), (1330, 470)], (60, 130, 130)); poly(im, [(1700, 130), (1580, 130), (1660, 470), (1700, 470)], (60, 130, 130)); rrect(im, 0, 780, W, H, 0, (104, 62, 50)); rrect(im, 160, 420, 620, 440, 4, (92, 56, 42)); [(rrect(im, 200 + 100 * j, 350, 250 + 100 * j, 420, 10, c), [folhaz(im, 225 + 100 * j, 352, 74, a, (70, 150, 90)) for a in (-130, -90, -50)]) for j, c in enumerate(((240, 236, 226), (60, 110, 190), (240, 236, 226), (60, 160, 120)))]
    if k == 2: [line(im, (a, 0), (a, 760), (222, 238, 242), 3) for a in range(0, W, 120)]; rrect(im, 0, 760, W, H, 0, (170, 206, 212)); rrect(im, 1500, 120, 1720, 340, 20, WHITE); rrect(im, 1588, 150, 1632, 310, 4, (220, 70, 76)); rrect(im, 1530, 208, 1690, 252, 4, (220, 70, 76))
    return im
def escz(im, k=0): im[:] = _escz(k)
def mesaz(im, x, y, w=300, c=(120, 78, 54)): rrect(im, x - w, y - 24, x + w, y, 8, c); [rrect(im, x + e * (w - 40) - 14, y, x + e * (w - 40) + 14, y + 190, 3, mix(c, INK, .2)) for e in (-1, 1)]
def cartz(im, x, y, s=1.0, a=0, k=0, v=1.0):
    """carta de baralho com desenho nosso: 0 espada, 1 onda, 2 sol, 3 caminho, 4 verso"""
    w_ = max(.06, abs(v)); g = lambda L: xf([(p * w_, q) for p, q in L], x, y, s, a); poly(im, g([(-62, -92), (62, -92), (62, 92), (-62, 92)]), (250, 246, 234)); poly(im, g([(-52, -82), (52, -82), (52, 82), (-52, 82)]), (232, 226, 206) if k != 4 else (50, 80, 150))
    if w_ < .4: return
    if k == 0: poly(im, g([(-9, 30), (-9, -46), (0, -64), (9, -46), (9, 30)]), (60, 100, 180)); poly(im, g([(-30, 30), (30, 30), (30, 40), (-30, 40)]), GOLD); line(im, *g([(0, 40), (0, 64)]), BROWN, 9 * s)
    if k == 1: [pline(im, g([(-44 + 8 * j, -30 + 30 * m + 9 * math.sin(j * 1.2)) for j in range(12)]), (40, 130, 180), 8 * s) for m in range(3)]
    if k == 2: circ(im, (x, y), 24 * s, GOLD); [line(im, *g([(32 * math.cos(b), 32 * math.sin(b)), (46 * math.cos(b), 46 * math.sin(b))]), GOLD, 7 * s) for b in np.linspace(0, 5.5, 8)]
    if k == 3: poly(im, g([(-12, -60), (12, -60), (40, 66), (-40, 66)]), (90, 94, 110)); line(im, *g([(0, -40), (0, 50)]), YELLOW, 5 * s)
    if k == 4: [poly(im, g([(-14 + p, q), (p, -18 + q), (14 + p, q), (p, 18 + q)]), (120, 160, 220)) for p in (-26, 0, 26) for q in (-50, 0, 50)]
def carroz(im, x, y, s=1.0, t=0.0, c=(200, 74, 60)): y += 2 * math.sin(t * 14) * s; poly(im, [(x - 190 * s, y - 40 * s), (x - 180 * s, y - 104 * s), (x - 110 * s, y - 116 * s), (x - 60 * s, y - 184 * s), (x + 70 * s, y - 184 * s), (x + 126 * s, y - 112 * s), (x + 196 * s, y - 96 * s), (x + 204 * s, y - 40 * s)], c); poly(im, [(x - 92 * s, y - 116 * s), (x - 52 * s, y - 170 * s), (x + 2 * s, y - 170 * s), (x + 2 * s, y - 116 * s)], (190, 226, 240)); poly(im, [(x + 14 * s, y - 116 * s), (x + 14 * s, y - 170 * s), (x + 62 * s, y - 170 * s), (x + 104 * s, y - 116 * s)], (190, 226, 240)); [(circ(im, (x + e * 120 * s, y - 34 * s), 40 * s, INK), circ(im, (x + e * 120 * s, y - 34 * s), 20 * s, SILVER), [line(im, (x + e * 120 * s, y - 34 * s), (x + e * 120 * s + 18 * s * math.cos(t * 9 + b), y - 34 * s + 18 * s * math.sin(t * 9 + b)), GREY, 4 * s) for b in (0, 2.1, 4.2)]) for e in (-1, 1)]; circ(im, (x + 190 * s, y - 76 * s), 13 * s, YELLOW)
def encz(im, t=0.0, luz=False):
    """encruzilhada vista de frente, fim de tarde"""
    im[:] = grad_((46, 60, 130), (240, 150, 110)); circ(im, (960, 470), 110, (255, 220, 150)); poly(im, [(0, H), (0, 520)] + [(a, 510 + 14 * math.sin(a / 160)) for a in range(0, W + 40, 40)] + [(W, H)], (60, 120, 96)); AS = (84, 88, 108); poly(im, [(920, 512), (1000, 512), (1420, H), (500, H)], AS); poly(im, [(0, 640), (W, 640), (W, 770), (0, 770)], AS); [line(im, (960, 530 + 60 * j * (1 + j * .12)), (960, 560 + 66 * j * (1 + j * .12)), (250, 230, 150), 5 + 2 * j) for j in range(7) if not 1 < j < 4]; [line(im, (a, 705), (a + 60, 705), (250, 230, 150), 8) for a in list(range(20, 620, 130)) + list(range(1300, 1900, 130))]
def camaz(im, x, y, s=1.0, t=0.0, mood='triste', on=True):
    """patrão na cama do hospital, com monitor"""
    k = CST['otavio'][0]; rrect(im, x - 330 * s, y - 60 * s, x + 330 * s, y - 20 * s, 10 * s, (150, 170, 184)); [rrect(im, x + e * 290 * s - 10 * s, y - 20 * s, x + e * 290 * s + 10 * s, y + 70 * s, 4 * s, GREY) for e in (-1, 1)]; rrect(im, x - 344 * s, y - 190 * s, x - 318 * s, y + 20 * s, 8 * s, GREY); rrect(im, x - 310 * s, y - 110 * s, x - 150 * s, y - 56 * s, 24 * s, WHITE); ell(im, (x - 220 * s, y - 124 * s), 50 * s, 44 * s, k); ell(im, (x - 256 * s, y - 136 * s), 24 * s, 30 * s, CST['otavio'][3]); poly(im, [(x - 180 * s, y - 130 * s), (x + 60 * s, y - 140 * s), (x + 300 * s, y - 90 * s), (x + 326 * s, y - 56 * s), (x - 180 * s, y - 56 * s)], (120, 180, 200)); arc(im, (x - 206 * s, y - 130 * s), 9 * s, 6 * s, 10, 170, INK, 4 * s); arc(im, (x - 194 * s, y - 104 * s), 11 * s, 6 * s, *((200, 340) if mood == 'triste' else (20, 160)), (120, 40, 46), 4 * s)
    rrect(im, x + 110 * s, y - 420 * s, x + 370 * s, y - 250 * s, 14 * s, (40, 50, 70)); pline(im, [(x + 126 * s + 12 * j * s, y - 335 * s - (0 if not on else (60 * (1 if (j + int(t * 12)) % 9 == 3 else -.5 if (j + int(t * 12)) % 9 == 4 else 0))) * s) for j in range(20)], GREEN if on else RED, 6 * s); rrect(im, x + 234 * s, y - 250 * s, x + 246 * s, y + 60 * s, 2, GREY)
