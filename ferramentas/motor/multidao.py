# Desenhos de "Povoada" (Sued Nunes, PAS 2): perfil de mulher habitado por gente e casas (perfil), multidão leve (povo, gt), seis pessoas de progresso (seisg), tela de passo (stopg),
# terra em 4 horários (solo), cidade do Recôncavo à beira do rio (recon), tecido com barra geométrica (tec5), roda de gente (roda), coro (coro_), gente com turbante (gz), luzes de quem veio antes (luzes),
# raízes (raiz_), estrofe em barras (estro), disco (lp_), celular com contador (fonec). Uso: from multidao import *. A personagem é inventada: não é retrato da artista.
from farinhada import *
import engine as _E
from musicas import rolo
TERRA, TERRA2, OCRE, CREME_, MATA_, NOITEP = (172, 84, 52), (122, 54, 40), (238, 170, 66), (252, 242, 220), (40, 116, 84), (30, 16, 44)
PELES = [(92, 58, 42), (122, 78, 54), (150, 100, 72), (74, 46, 34), (170, 118, 84), (110, 68, 48)]
ROUP = [(238, 184, 60), (222, 84, 60), (60, 150, 130), (244, 240, 228), (74, 96, 180), (206, 70, 118), (240, 130, 50), (120, 170, 80)]
GM.update({
 'voz': dict(sk=(104, 64, 46), c=(244, 188, 56), pc=(244, 188, 56), hc=(34, 22, 26), saia=1, longo=0, col=1, tb=(214, 64, 58)),
 'vo1': dict(sk=(112, 72, 52), c=(246, 242, 232), pc=(246, 242, 232), hc=(214, 210, 212), saia=1, xale=(226, 196, 140), tb=(250, 248, 240)),
 'vo2': dict(sk=(92, 58, 42), c=(246, 242, 232), pc=(222, 212, 190), hc=(210, 206, 206), barba=1, desc=1),
 'mul1': dict(sk=(138, 90, 64), c=(52, 142, 128), pc=(52, 142, 128), hc=(30, 20, 24), saia=1, tb=(244, 160, 52)),
 'mul2': dict(sk=(86, 54, 40), c=(206, 66, 112), pc=(206, 66, 112), hc=(26, 18, 22), saia=1, afro=1),
 'hm1': dict(sk=(120, 76, 54), c=(74, 104, 190), pc=(56, 54, 78), hc=(26, 18, 22), afro=1, mod=1),
 'hm2': dict(sk=(160, 108, 78), c=(226, 104, 56), pc=(66, 74, 104), hc=(40, 26, 26), barba=1, mod=1),
 'cr1': dict(sk=(118, 76, 54), c=(120, 184, 96), pc=(70, 80, 130), hc=(28, 20, 22), hd=1.28, afro=1, mod=1),
 'cr2': dict(sk=(96, 60, 44), c=(250, 214, 96), pc=(250, 214, 96), hc=(28, 20, 22), hd=1.28, afro=1, saia=1),
 'homx': dict(sk=(150, 130, 150), c=(88, 78, 110), pc=(70, 62, 92), hc=(54, 46, 70), mod=1)})
GRUPO = ['vo1', 'hm1', 'mul2', 'cr1', 'mul1', 'vo2', 'hm2', 'cr2', 'mae', 'povo1', 'avo', 'adu']
def gz(im, x, y, s=1.0, q='voz', pose='pe', t=0.0, mood='riso', d=1, **k):
    gm(im, x, y, s, q, pose, t, mood, d, **k); tb = GM[q].get('tb')
    if not tb: return
    bob = 1.8 * math.sin(t * 2.2 + x * .013) * s; hx = x + (3 + k.get('dx', 0) * 4) * d * s; hy = y - 314 * s + bob; b2 = mix(tb, INK, .22)
    poly(im, [(hx + 46 * s * math.cos(a), hy - 14 * s + (46 if a > math.pi else 12) * s * math.sin(a)) for a in np.linspace(math.pi * .98, math.pi * 2.02, 20)], tb); [pline(im, [(hx - 42 * s, hy - (16 + 9 * j) * s), (hx, hy - (30 + 10 * j) * s), (hx + 42 * s, hy - (16 + 9 * j) * s)], b2, 3.4 * s) for j in range(3)]
    circ(im, (hx + 8 * s, hy - 62 * s), 20 * s, tb); circ(im, (hx - 16 * s, hy - 60 * s), 15 * s, b2); circ(im, (hx + 8 * s, hy - 62 * s), 9 * s, b2)
def placa(im, s, x, y, size, c, u, at, maxw=1600, fundo=NOITEP):
    q = P(u, at, .35)
    if q <= 0: return
    w = min(maxw, font('anton', size).getlength(s)); h = size * .74; layer(im, q * .92, lambda v: (rrect(v, x - w / 2 - 34, y - h, x + w / 2 + 34, y + h, 18, fundo), rrect(v, x - w / 2 - 34, y - h, x + w / 2 + 34, y + h, 18, mix(OCRE, fundo, .35), 4))); pop(im, s, x, y, size, c, u, at, maxw=maxw)
def pl(im, s, x, y, size, c, u, at, f='bold', maxw=1600):
    q = P(u, at, .35)
    if q <= 0: return
    w = min(maxw, font(f, size).getlength(s)); layer(im, q * .9, lambda v: rrect(v, x - w / 2 - 24, y - size * .8, x + w / 2 + 24, y + size * .8, 16, NOITEP)); T(im, s, x, y, size, c, f, q, maxw=maxw)
def gh(im, *bx): layer(im, .3, lambda v: [rrect(v, *b, 28, (240, 206, 170), 4) for b in bx])
# ---------- multidão ----------
def gt(im, x, y, s, j, t=0.0, lit=True):
    """pessoinha em busto (base em y, ~100 s de altura)"""
    sk, c = PELES[j * 5 % 6], ROUP[(j * 3 + j // 8) % 8]; hc = (30, 20, 24) if j % 5 else (214, 208, 206)
    if not lit: sk, c, hc = (74, 52, 84), (58, 40, 72), (52, 36, 64)
    y = y + 3 * s * math.sin(t * 2.4 + j * 1.7)
    rrect(im, x - 34 * s, y - 50 * s, x + 34 * s, y + 30 * s, 26 * s, c); circ(im, (x, y - 72 * s), 27 * s, hc) if j % 3 else ell(im, (x, y - 90 * s), 28 * s, 20 * s, c if lit else hc); circ(im, (x, y - 68 * s), 21 * s, sk)
    if lit and s > .5: [circ(im, (x + e * 8 * s, y - 70 * s), 2.6 * s, INK) for e in (-1, 1)]; pline(im, [(x - 7 * s, y - 60 * s), (x, y - 56 * s), (x + 7 * s, y - 60 * s)], INK, 2.6 * s)
def povo(im, x0, x1, y0, y1, s, t, q=1.0, apaga=True):
    """fileiras de pessoinhas; q = quanto da multidão já apareceu, de baixo para cima"""
    rows = max(1, int((y1 - y0) / (62 * s))); n = int((x1 - x0) / (66 * s)) + 1; tot = rows * n
    for r in range(rows):
        for k in range(n):
            j = (rows - 1 - r) * n + k; on = j < q * tot
            if on or apaga: gt(im, x0 + (k + .5 * (r % 2)) * 66 * s, y0 + (r + 1) * 62 * s + 30 * s, s, j + 3 * r, t, on)
# ---------- cenários ----------
@lru_cache(8)
def _solo(k):
    a, b, g, m = (((92, 60, 120), (250, 166, 110), TERRA, (96, 62, 96)), ((126, 206, 232), (232, 246, 236), (196, 104, 62), (82, 156, 104)), ((206, 78, 62), (252, 186, 90), (150, 70, 46), (110, 58, 62)), ((14, 12, 44), (70, 44, 104), (84, 42, 44), (34, 26, 62)))[k]
    im = np.array(grad(a, b, 640)); im = np.concatenate([im, np.zeros((H - 640, W, 3), np.uint8)]); r = np.random.RandomState(4)
    if k == 3: [circ(im, (r.uniform(0, W), r.uniform(0, 520)), r.uniform(1, 3.4), (255, 244, 214)) for _ in range(150)]
    sx, sy, sc = ((1480, 470, (255, 226, 150)), (1560, 190, (255, 232, 120)), (960, 560, (255, 232, 150)), (1560, 200, (250, 240, 212)))[k]; [circ(im, (sx, sy), z, mix(b, sc, w)) for z, w in ((170, .3), (132, .55), (96, 1))]
    for p, c, o in ((((0, 560), (300, 480), (620, 560), (900, 500), (1300, 580), (1650, 490), (W, 560)), m, .0), (((0, 620), (400, 570), (900, 630), (1400, 570), (W, 620)), mix(m, INK, .22), 0)): poly(im, [(0, 760)] + list(p) + [(W, 760)], c)
    bgfill(im, g, 640); [ell(im, (r.uniform(0, W), 660 + 400 * r.uniform() ** 1.4), r.uniform(20, 90), r.uniform(3, 8), mix(g, INK if r.uniform() < .6 else CREME_, .16)) for _ in range(90)]; bgfill(im, mix(g, CREME_, .16), 640, 648); return im
def solo(im, k=0, t=0.0): im[:] = _solo(k)
CASAS = [(238, 186, 72), (92, 170, 190), (226, 108, 84), (244, 232, 206), (134, 186, 120), (214, 130, 160), (240, 146, 70)]
def casa_(im, x, y, w, h, j, luz=False):
    c = CASAS[j % 7]; c = mix(c, (40, 30, 80), .45) if luz else c; rrect(im, x, y - h, x + w, y, 2, c); rrect(im, x - 6, y - h - 16, x + w + 6, y - h, 3, (150, 66, 48)); n = max(1, int(w // 62)); g = w / n
    for k in range(n):
        xx = x + g * (k + .5)
        for z in range(max(1, int(h // 96))):
            yy = y - h + 54 + 92 * z; por = z == max(1, int(h // 96)) - 1 and k % 2 == 0; rrect(im, xx - 15, yy - 24, xx + 15, y if por else yy + 24, 14, WHITE); rrect(im, xx - 11, yy - 20, xx + 11, y if por else yy + 20, 10, (255, 214, 110) if luz and (k + z + j) % 3 else (90, 56, 48) if por else (70, 96, 120))
@lru_cache(4)
def _rec(k):
    luz = k == 2; a, b = (((118, 200, 232), (236, 246, 236)), ((226, 96, 70), (255, 204, 120)), ((18, 16, 54), (92, 54, 116)))[k]; im = np.array(grad(a, b, 560)); im = np.concatenate([im, np.zeros((H - 560, W, 3), np.uint8)]); r = np.random.RandomState(7)
    if luz: [circ(im, (r.uniform(0, W), r.uniform(0, 360)), r.uniform(1, 3), CREME_) for _ in range(90)]
    circ(im, (360, 200), 70, (255, 236, 160)); m = mix((74, 150, 98), b, .25) if k < 2 else (36, 34, 70); poly(im, [(0, 620), (0, 420), (260, 350), (560, 430), (900, 330), (1300, 420), (1600, 340), (W, 420), (W, 620)], m); bgfill(im, mix(m, INK, .25), 600, 700)
    x = -20; j = 0
    while x < W: w = 110 + 26 * (j * 7 % 5); h = 130 + 46 * (j * 5 % 4); casa_(im, x, 690, w, h, j, luz); x += w + 8; j += 1
    tx = 1130; c = mix((246, 240, 226), (40, 30, 80), .4 if luz else 0); rrect(im, tx, 350, tx + 250, 690, 2, c); poly(im, [(tx, 350), (tx + 125, 250), (tx + 250, 350)], c); [(rrect(im, tx + e, 300, tx + e + 62, 690, 2, mix(c, INK, .06)), poly(im, [(tx + e - 4, 300), (tx + e + 31, 216), (tx + e + 66, 300)], (150, 66, 48)), rrect(im, tx + e + 20, 334, tx + e + 42, 374, 10, (70, 60, 90))) for e in (-40, 228)]; rrect(im, tx + 95, 560, tx + 155, 690, 28, (110, 66, 50)); line(im, (tx + 125, 210), (tx + 125, 252), (120, 80, 50), 6); line(im, (tx + 111, 224), (tx + 139, 224), (120, 80, 50), 6)
    w = ((84, 160, 180), (190, 104, 96), (36, 40, 92))[k]; bgfill(im, (176, 140, 104) if k < 2 else (70, 52, 74), 690, 716); bgfill(im, w, 716)
    for _ in range(130): yy = 726 + 330 * r.uniform(); xx = r.uniform(0, W); line(im, (xx, yy), (xx + r.uniform(40, 170), yy), mix(w, CREME_, r.uniform(.1, .4)), 4)
    return im
def recon(im, k=0, t=0.0): im[:] = _rec(k)
@lru_cache(8)
def _tec5(k):
    c1, c2 = (((78, 34, 60), (40, 18, 46)), ((22, 74, 76), (14, 34, 52)), ((130, 56, 40), (66, 26, 40)), ((44, 40, 104), (22, 18, 54)), ((30, 84, 60), (16, 38, 42)))[k]; im = np.array(grad(c1, c2)); cs = (OCRE, (222, 84, 60), (60, 150, 130), CREME_)
    for y0, d in ((0, 1), (1058, -1)):
        for j in range(33): x = j * 60; yy = y0; poly(im, [(x, yy), (x + 60, yy), (x + 30, yy + d * 22)], mix(cs[j % 4], c1, .25))
    for x0, d in ((0, 1), (W, -1)):
        for j in range(18): y = j * 62; poly(im, [(x0, y), (x0, y + 62), (x0 + d * 30, y + 31)], mix(cs[j % 4], c1, .35)); circ(im, (x0 + d * 46, y + 31), 5, mix(OCRE, c1, .4))
    for j in range(70): x, y = 90 + (j % 14) * 134, 120 + (j // 14) * 200; poly(im, [(x, y - 26), (x + 26, y), (x, y + 26), (x - 26, y)], mix(c1, CREME_, .05))
    return im
def tec5(im, k=0): im[:] = _tec5(k)
# ---------- perfil habitado ----------
_PF = [(-300, 430), (-286, 330), (-200, 262), (-104, 214), (-92, 150), (-140, 90), (-186, 10), (-196, -80), (-176, -150), (-20, -190), (112, -170), (130, -128), (128, -86), (126, -62), (150, -16), (168, 10), (158, 24), (138, 30), (148, 46), (154, 60), (138, 70), (150, 84), (144, 102), (130, 114), (136, 138), (122, 168), (70, 180), (36, 186), (30, 232), (80, 276), (190, 314), (236, 360), (250, 430)]
def _cr(p, n=6):
    o = []; m = len(p)
    for i in range(m - 1):
        a, b, c, d = (np.array(p[max(0, min(m - 1, i + e))], float) for e in (-1, 0, 1, 2))
        for k in range(n): u = k / n; o.append(tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    return o + [p[-1]]
PFS = _cr(_PF)
@lru_cache(8)
def _pmask(w, h, x, y, s):
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array([(x + a * s, y + b * s) for a, b in PFS], np.int32)], 255, AA); return cv2.merge([m, m, m]).astype(np.float32) / 255
def turb_(im, x, y, s, c=(214, 64, 58), t=0.0):
    f = lambda p: [(x + a * s, y + b * s) for a, b in p]; d = mix(c, INK, .25); poly(im, f(_cr([(-208, -60), (-236, -170), (-190, -290), (-70, -350), (60, -330), (140, -250), (150, -160), (134, -112), (40, -128), (-90, -96), (-208, -60)])), c)
    [pline(im, f(_cr([(-214 + 12 * j, -90 - 42 * j), (-80, -140 - 48 * j), (60, -166 - 42 * j), (142 - 8 * j, -140 - 32 * j)])), d, 7 * s) for j in range(4)]; [circ(im, *(f([(a, b)])[0], r * s), col) for a, b, r, col in ((-120, -350, 62, c), (-40, -384, 54, d), (-90, -372, 34, c))]
    [line(im, f([(-208 + 52 * j, -66 - 10 * j)])[0], f([(-176 + 52 * j, -74 - 10 * j)])[0], OCRE, 9 * s) for j in range(7)]
def perfil(im, x, y, s=1.0, fn=None, t=0.0, fundo=(54, 30, 60), turb=True, contorno=OCRE, brinco=True):
    """silhueta de mulher de perfil; fn(v) desenha o que mora dentro dela"""
    v = im.copy(); v[:] = fundo
    if fn: fn(v)
    m = _pmask(im.shape[1], im.shape[0], int(x), int(y), round(s, 2)); im[:] = (v * m + im * (1 - m)).astype(np.uint8); pline(im, [(x + a * s, y + b * s) for a, b in PFS], contorno, 7 * s)
    if turb: turb_(im, x, y, s, t=t)
    if brinco: circ(im, (x - 62 * s, y + 70 * s), 24 * s, OCRE, 7 * s)
def pcheio(im, x, y, s, t, q=1.0, casas=False, apaga=True, **k):
    def fn(v):
        v[:] = _solo(3); bgfill(v, (70, 34, 54))
        if casas: [casa_(v, x + (-250 + 96 * j) * s, y + (430 - 20 * (j % 2)) * s, 84 * s, (150 + 50 * (j * 3 % 3)) * s, j) for j in range(6)]; povo(v, x - 200 * s, x + 170 * s, y - 190 * s, y + 210 * s, .78 * s, t, q, apaga)
        else: povo(v, x - 290 * s, x + 250 * s, y - 180 * s, y + 420 * s, .86 * s, t, q, apaga)
    perfil(im, x, y, s, fn, t, **k)
# ---------- progresso ----------
def seisg(im, n, y=800, x=960, u=9.0, s=.72, gap=120):
    for k in range(6):
        xx = x + (k - 2.5) * gap; on = k < n; z = s * (1 + (.3 * math.sin(math.pi * clamp((u - .9) / .5)) if k == n - 1 else 0))
        if on: layer(im, .3, lambda v: circ(v, (xx, y - 34 * s), 66 * z, OCRE))
        gt(im, xx, y, z, k + 2, u, on)
def stopg(num):
    def fn(im, u, w=None):
        u += .5; c = PCOL[num - 1]; solo(im, (2, 0, 1, 3, 2, 0)[num - 1]); pcheio(im, 470, 440, .92, u, lerp((num - 1) / 6, num / 6, P(u, .5, 1.2)) + .01)
        rrect(im, 800, 250, 1830, 660, 40, NOITEP); rrect(im, 800, 250, 1830, 660, 40, c, 6); pop(im, f'PASSO {num}', 1315, 340, 84, c, u, .2); pop(im, STOPS[num - 1], 1315, 510, 150, WHITE, u, .45, maxw=940); seisg(im, num, 800, 1315, u)
    return fn
# ---------- gente ----------
def grupo(im, qs, x0, x1, y, s, t, mood='riso', pose='pe', q=1.0, **k):
    n = len(qs)
    for i, a in enumerate(qs):
        if q * n > i: gz(im, lerp(x0, x1, i / max(1, n - 1)), y + (14 * s if i % 2 else 0), s * (.72 if a in ('cr1', 'cr2', 'meni') else 1), a, pose, t + i * .7, mood, 1 if i < n / 2 else -1, **k)
def luzes(im, x0, x1, y, s, t, n=6, q=1.0, c=(255, 226, 160)):
    """quem veio antes: figuras de luz, sem rosto"""
    for i in range(n):
        a = clamp(q * n - i); x = lerp(x0, x1, i / max(1, n - 1)); yy = y - 10 * math.sin(t * 1.5 + i)
        if a > 0: [layer(im, a * al, lambda v, z=z: (circ(v, (x, yy - 290 * s), 44 * s * z, c), poly(v, [(x - 46 * s * z, yy - 236 * s), (x + 46 * s * z, yy - 236 * s), (x + 84 * s * z, yy - 20 * s), (x - 84 * s * z, yy - 20 * s)], c))) for z, al in ((1.35, .13), (1.0, .42))]
def raiz_(im, x, y, q, L_=200, c=OCRE, n=7):
    for j in range(n):
        a = math.pi * (.14 + .72 * j / (n - 1)); p = [(x + L_ * k / 8 * q * math.cos(a) + 12 * math.sin(k * 1.9 + j), y + L_ * k / 8 * q * math.sin(a) * .9) for k in range(9)]; pline(im, p, c, 11 - j % 2 * 3)
def roda(im, x, y, rx, ry, s, t, qs, atras=True, meio=None):
    """roda de gente, com profundidade"""
    n = len(qs); it = []
    for i, a in enumerate(qs): an = 2 * math.pi * i / n + t * .12; it.append((y + ry * math.sin(an), x + rx * math.cos(an), a, i))
    it.append((y, None, None, 0))
    for yy, xx, a, i in sorted(it, key=lambda z: z[0]):
        if xx is None: meio(im) if meio else None
        else: z = s * (.8 + .2 * (yy - y + ry) / (2 * ry)); gz(im, xx, yy, z * (.75 if a in ('cr1', 'cr2', 'meni') else 1), a, ('aberto', 'ergue')[i % 2], t * 1.3 + i, 'riso', 1 if xx < x else -1)
def coro_(im, x0, x1, y, s, t, qs, canta=True): grupo(im, qs, x0, x1, y, s, t, 'fala' if canta else 'riso', 'peito')
def lp_(im, x, y, r, t, l1='POVOADA', l2='SUED NUNES', c=TERRA):
    """capa inventada e disco saindo"""
    _E.vinil(im, x + r * .7, y, r * .94, t, OCRE); rrect(im, x - r, y - r, x + r, y + r, 12, c); circ(im, (x, y - r * .12), r * .56, OCRE); [gt(im, x + (k - 1.5) * r * .34, y + r * .5, r / 170, k + 2, t) for k in range(4)]; bgfill(im, NOITEP, y + r * .58, y + r - 4, x - r + 4, x + r - 4); T(im, l1, x, y + r * .72, int(r * .24), WHITE, 'anton', maxw=int(r * 1.8)); T(im, l2, x, y + r * .9, int(r * .12), OCRE)
def estro(im, x, y, w, u, ats, labs, cs, tit=None, h=82, gap=16, hl=None):
    """estrofe em barras: cada barra é um verso, com o assunto escrito (nunca o verso)"""
    if tit: T(im, tit, x + w / 2, y - 46, 40, OCRE, 'bold')
    for k, (l, c) in enumerate(zip(labs, cs)):
        yy = y + k * (h + gap); rrect(im, x, yy, x + w, yy + h, 18, (96, 62, 96), 4); q = P(u, ats[k] - .1); dim = hl is not None and k not in hl
        if q > 0: layer(im, q * (.28 if dim else 1), lambda v: rrect(v, x, yy, x + w * lerp(.3, 1, q), yy + h, 18, c)); T(im, l, x + w / 2, yy + h / 2, 42, INK, 'bold', q * (.5 if dim else 1), maxw=int(w - 40))
def folha_(im, x0, y0, x1, y1): rrect(im, x0 + 10, y0 + 12, x1 + 10, y1 + 12, 12, (20, 12, 28)); rrect(im, x0, y0, x1, y1, 12, CREME_)
