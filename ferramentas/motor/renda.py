# Desenhos de "O caso da vara" (PAS 2): rosácea de renda que se tece (rosr), seis rosáceas de progresso ligadas por um fio (seisr), fundo de tecido com renda (tec), sala de Sinhá Rita em 3 horários (salar),
# marquesa (marq), almofada de renda com bilros (almof), gente fazendo renda (rend), gente ajoelhada (ajo), a vara (vara), prédio do seminário (semin), presente com etiqueta (presn), nó que aperta (noz),
# teia do favor (teiaf), balança de dois pratos com rótulo (balz), linha do tempo (tempo), mão que segura (maoz); mais gente em GM: damiao, srita, joaoc, paid, lucr, men1, men2, men3, viz1, viz2, mensag.
# Uso: from base import *; from defunto import *; from baralho import *; from renda import *. Regra: a vara nunca aparece batendo; a criança aparece com dignidade. Servem para Cancros Sociais, Maria Teresa, A escrava, Úrsula.
from base import *
from defunto import *
from baralho import medc, pensab, bilh, masc, CREME
import engine as _E
ANIL, RENDA, BARRO, LINHO = (30, 34, 84), (250, 242, 222), (196, 92, 58), (232, 214, 178)
PELE = (112, 72, 50)
GM.update({
 'damiao': dict(sk=(234, 188, 150), c=(44, 40, 60), pc=(44, 40, 60), hc=(78, 48, 38), saia=1, gola=1),
 'srita': dict(sk=(238, 196, 160), c=(206, 84, 62), pc=(206, 84, 62), hc=(44, 28, 30), saia=1, cq=1, xale=(248, 236, 208)),
 'joaoc': dict(sk=(230, 184, 148), c=(112, 82, 48), pc=(96, 84, 74), hc=(158, 146, 136), big=1, gr=(50, 122, 112)),
 'paid': dict(sk=(214, 166, 128), c=(66, 40, 58), pc=(58, 48, 60), hc=(58, 46, 46), barba=1, gr=(170, 44, 52)),
 'lucr': dict(sk=PELE, c=(222, 206, 172), pc=(222, 206, 172), hc=(26, 20, 22), saia=1, afro=1, hd=1.28),
 'men1': dict(sk=(150, 100, 72), c=(120, 150, 170), pc=(120, 150, 170), hc=(34, 24, 26), saia=1, afro=1, hd=1.2),
 'men2': dict(sk=(92, 58, 42), c=(196, 150, 110), pc=(196, 150, 110), hc=(24, 18, 20), saia=1, afro=1, hd=1.2),
 'men3': dict(sk=(232, 188, 152), c=(168, 180, 130), pc=(168, 180, 130), hc=(92, 58, 42), saia=1, cq=1, hd=1.2),
 'viz1': dict(sk=(236, 192, 156), c=(84, 120, 176), pc=(84, 120, 176), hc=(110, 70, 48), saia=1, cq=1, col=1),
 'viz2': dict(sk=(206, 156, 118), c=(150, 96, 160), pc=(150, 96, 160), hc=(40, 28, 32), saia=1, cq=1),
 'mensag': dict(sk=(104, 66, 46), c=(230, 220, 194), pc=(150, 132, 104), hc=(24, 18, 20), afro=1, desc=1)})
# ---------- renda ----------
def rosr(im, x, y, r, q=1.0, c=RENDA, n=12, giro=0.0, miolo=None):
    """rosácea de renda; q 0 a 1 = quanto já foi tecida"""
    if q <= .02 or r < 4: return
    w = max(1, r * .022); k = q * n; circ(im, (x, y), r * .10, c, max(2, w * 1.6))
    if miolo: circ(im, (x, y), r * .08, miolo)
    for i in range(n):
        z = clamp(k - i)
        if z <= 0: break
        a = giro + 2 * math.pi * i / n - math.pi / 2; b = math.pi / n; e = lambda R_, d=0: (x + r * R_ * math.cos(a + d), y + r * R_ * math.sin(a + d))
        line(im, e(.10), e(.10 + .52 * z), c, w); pline(im, [e(.2), e(.42, -b * .62), e(.62 * z + .001), e(.42, b * .62), e(.2)], c, w)
        if z > .5: arc(im, e(.70), r * .13, r * .13, math.degrees(a) - 200, math.degrees(a) + 200, c, w * 1.3); line(im, e(.62), e(.58, b * 2), c, w)
        if z > .9: arc(im, e(.86), r * .17, r * .15, math.degrees(a) - 105, math.degrees(a) + 105, c, w * 1.7); [circ(im, e(1.03, d), r * .022, c) for d in (-.10, 0, .10)]
def fior(im, pts, q=1.0, c=RENDA, th=5):
    if q <= 0: return
    n = max(2, int(q * (len(pts) - 1)) + 1); pline(im, pts[:n], c, th)
def seisr(im, n, y=800, x=960, u=0.0):
    fior(im, [(x - 300 + 6 * k, y + 14 * math.sin(k * .32)) for k in range(101)], (n - 1) / 5 if n else 0, mix(RENDA, INK, .15), 4)
    for k in range(6):
        X = x + (k - 2.5) * 120; circ(im, (X, y), 46, mix(PCOL[k], INK, .35) if k < n else (58, 54, 92)); circ(im, (X, y), 46, PCOL[k] if k < n else (92, 88, 130), 4); rosr(im, X, y, 40, 0 if k >= n else ramp(u, .9, 1.3) if k == n - 1 else 1, WHITE, 8)
@lru_cache(8)
def _tec(k):
    a, b = (((22, 24, 70), (52, 48, 116)), ((56, 14, 40), (120, 34, 58)), ((10, 48, 58), (24, 100, 100)), ((92, 40, 24), (176, 92, 48)), ((40, 22, 74), (92, 58, 130)), ((12, 12, 26), (38, 26, 52)))[k]
    im = np.array(grad(a, b)); x = np.arange(W); g = (np.sin(x * .9)[None, :, None] + np.sin(np.arange(H) * .9)[:, None, None]) * 2.6; im = np.clip(im.astype(np.float32) + g, 0, 255).astype(np.uint8); c = mix(mix(a, b, .5), WHITE, .16)
    rosr(im, 60, 960, 360, 1, c, 16); rosr(im, 1880, 180, 330, 1, c, 16)
    for d, X in ((1, 0), (-1, W)):
        for j in range(-1, 14): arc(im, (X, 46 + 84 * j), 44, 40, -90 if d > 0 else 90, 90 if d > 0 else 270, c, 5); circ(im, (X + d * 24, 46 + 84 * j), 7, c)
    return im
def tec(im, k=0): im[:] = _tec(k)
# ---------- sala ----------
@lru_cache(4)
def _sal3(k):
    im = np.zeros((H, W, 3), np.uint8); im[:] = (226, 176, 120)
    for x in range(0, W, 160): [rosr(im, x + 80 * (y // 160 % 2) + 40, y, 34, 1, (236, 194, 142), 8) for y in range(60, 560, 160)]
    bgfill(im, (242, 238, 226), 560, 700)
    for x in range(0, W, 70): poly(im, [(x + 35, 574), (x + 66, 630), (x + 35, 686), (x + 4, 630)], (60, 104, 170), 5); circ(im, (x + 35, 630), 12, (60, 104, 170)); line(im, (x, 560), (x, 700), (206, 206, 206), 2)
    bgfill(im, (122, 72, 48), 548, 564); bgfill(im, (122, 72, 48), 694, 712); bgfill(im, (158, 98, 62), 712, H); [line(im, (0, y), (W, y), (134, 80, 52), 4) for y in range(756, H, 48)]
    # janela com rótula
    ceu = ((120, 196, 226), (250, 158, 92), (28, 32, 78))[k]; rrect(im, 120, 150, 430, 520, 6, (96, 56, 44)); rrect(im, 140, 170, 410, 500, 2, ceu)
    if k == 2: circ(im, (340, 240), 34, (246, 238, 212)); [circ(im, p, 3, WHITE) for p in ((180, 210), (230, 280), (270, 200), (380, 330))]
    else: poly(im, [(140, 500), (140, 400), (200, 360), (270, 410), (340, 370), (410, 420), (410, 500)], mix((170, 110, 90), ceu, .3))
    for j in range(-5, 9): line(im, (140, 170 + 48 * j + 130), (275, 170 + 48 * j), (64, 104, 84), 6) if 0 <= j < 5 else None; line(im, (140, 170 + 48 * j), (275, 170 + 48 * j + 130), (64, 104, 84), 6) if 0 <= j < 5 else None
    rrect(im, 140, 170, 275, 500, 2, (64, 104, 84), 9); line(im, (275, 170), (275, 500), (96, 56, 44), 12)
    # quadro com renda emoldurada
    rrect(im, 880, 170, 1060, 390, 8, (150, 96, 50)); rrect(im, 898, 188, 1042, 372, 4, (70, 44, 78)); rosr(im, 970, 280, 72, 1, RENDA, 10)
    ell(im, (900, 960), 820, 120, (150, 60, 58)); ell(im, (900, 960), 770, 104, (178, 82, 70)); 
    if k == 1: im = np.clip(im.astype(np.float32) * np.array((1.0, .88, .80), np.float32), 0, 255).astype(np.uint8)
    if k == 2:
        yy, xx = np.mgrid[0:H, 0:W]; g = np.exp(-(((xx - 960) / 900.) ** 2 + ((yy - 560) / 560.) ** 2) * 1.1)[..., None]; im = np.clip(im * (.20 + .46 * g) * np.array((1.0, .82, .78)) + np.array((6, 6, 26)), 0, 255).astype(np.uint8)
    return im
def marq(im, x=1600, y=850, s=1.0, k=0):
    """marquesa: canapé de palhinha"""
    m = mix((112, 62, 42), INK, .4 * (k == 2)); p = mix((226, 196, 140), INK, .42 * (k == 2)); [rrect(im, x + a * s - 10 * s, y - 80 * s, x + a * s + 10 * s, y, 4, m) for a in (-240, 240)]; rrect(im, x - 260 * s, y - 230 * s, x + 260 * s, y - 100 * s, 18 * s, m); rrect(im, x - 244 * s, y - 216 * s, x + 244 * s, y - 112 * s, 10 * s, p)
    [line(im, (x + (-236 + 40 * j) * s, y - 214 * s), (x + (-196 + 40 * j) * s, y - 114 * s), mix(p, m, .35), 3) for j in range(11)]; rrect(im, x - 270 * s, y - 110 * s, x + 270 * s, y - 70 * s, 12 * s, m); rrect(im, x - 256 * s, y - 104 * s, x + 256 * s, y - 92 * s, 6, p); [rrect(im, x + e * 262 * s - 14 * s, y - 176 * s, x + e * 262 * s + 14 * s, y - 70 * s, 12 * s, m) for e in (-1, 1)]
def vara(im, x, y, L_=300, a=0.0, w=11, c=(150, 98, 52)):
    """a vara: um galho fino com nós (centro em x, y)"""
    f = lambda p: xf(p, x, y, 1, a); pline(im, f([(-L_ / 2, 3), (-L_ * .2, -3), (L_ * .15, 4), (L_ / 2, -2)]), mix(c, INK, .45), w + 5); pline(im, f([(-L_ / 2, 3), (-L_ * .2, -3), (L_ * .15, 4), (L_ / 2, -2)]), c, w); [circ(im, f([(L_ * q, 0)])[0], w * .62, mix(c, WHITE, .2)) for q in (-.28, -.02, .24)]
def salar(im, u=0.0, k=0, mv=True, vr=True, hl=0.0):
    """sala de Sinhá Rita: k 0 dia, 1 tarde, 2 noite; mv marquesa; vr vara encostada nela; hl destaque na vara"""
    im[:] = _sal3(k)
    if mv: marq(im, 1610, 860, 1.0, k)
    if hl > .02: layer(im, .30 * hl, lambda v: ell(v, (1610, 726), 250, 84, (255, 226, 130)))
    if mv and vr: vara(im, 1610, 736, 380, -7)
    if k == 2: rrect(im, 640, 512, 760, 526, 4, (70, 40, 40)); poly(im, [(660, 526), (740, 526), (700, 560)], (58, 32, 36)); _E.velam(im, 700, 512, .55, u); layer(im, .14, lambda v: circ(v, (700, 440), 190 + 6 * math.sin(u * 6), (255, 210, 120)))
# ---------- trabalho ----------
def almof(im, x, y, s=1.0, t=0.0, q=.5, c=(196, 84, 70)):
    """almofada de renda (chão em y) com renda, alfinetes e bilros que balançam; q = quanto da renda está pronta"""
    [line(im, (x + e * 78 * s, y - 100 * s), (x + e * 96 * s, y), (110, 66, 44), 10 * s) for e in (-1, 1)]; rrect(im, x - 118 * s, y - 176 * s, x + 118 * s, y - 88 * s, 42 * s, c); [ell(im, (x + e * 112 * s, y - 132 * s), 15 * s, 42 * s, mix(c, INK, .25)) for e in (-1, 1)]; h = 26 + 40 * q
    rrect(im, x - 46 * s, y - 180 * s, x + 46 * s, y - (180 - h) * s, 4, RENDA); [circ(im, (x + (-34 + 17 * j) * s, y - (180 - h + 2) * s), 7 * s, RENDA) for j in range(5)]; [circ(im, (x + (-30 + 15 * j) * s, y - (172 - 14 * (j % 2)) * s), 3.4 * s, c) for j in range(5)]
    for j in range(6): z = 7 * math.sin(t * 5 + j * 1.3) * s; a = (x + (-40 + 16 * j) * s, y - (178 - h) * s); b = (x + (-62 + 25 * j) * s + z, y - (76 + 10 * (j % 2)) * s); line(im, a, b, WHITE, 2); rrect(im, b[0] - 5 * s, b[1] - 4 * s, b[0] + 5 * s, b[1] + 32 * s, 5 * s, (146, 92, 54)); circ(im, (b[0], b[1] + 34 * s), 7 * s, (146, 92, 54))
def rend(im, x, y, s=.8, q='men1', t=0.0, mood='neutro', d=1, pose=None, dx=0.0, pronta=.5, c=(196, 84, 70)):
    """menina sentada à almofada, fazendo renda (pés em y)"""
    k = 5 * math.sin(t * 6); a = dict(mE=(-24 + k, -182), mD=(24 - k, -182)) if pose is None else {}; gm(im, x, y - 14 * s, s, q, pose or 'livro', t, mood, d, dx=dx, **a); almof(im, x + 6 * d * s, y + 14 * s, s * 1.02, t if pose is None else 0, pronta, c)
def ajo(im, x, y, s=1.2, q='damiao', pose='ergue', t=0.0, mood='triste', d=1, **k):
    """gente ajoelhada: a barra da roupa se espalha no chão em y"""
    y0 = int(y); b = im[y0:].copy(); gm(im, x, y + 96 * s, s, q, pose, t, mood, d, **k); im[y0:] = b; c = GM[q]['pc']; X = lambda a, b: (x + a * d * s, y + b * s); poly(im, [X(30, -64), X(52, -20), X(58, 4), X(-120, 6), X(-148, -8), X(-96, -40), X(-30, -78)], c); pline(im, [X(56, 2), X(-60, 3), X(-140, -4)], mix(c, WHITE, .3), 7 * s); [pline(im, [X(-6 - 26 * j, -60 + 8 * j), X(-30 - 34 * j, -6)], mix(c, INK, .3), 4 * s) for j in range(3)]; ell(im, X(-146, 0), 26 * s, 11 * s, (26, 20, 26))
def semin(im, x, y, s=1.0, c=(238, 226, 200)):
    """seminário: prédio com torre, cruz e porta em arco"""
    rrect(im, x - 300 * s, y - 250 * s, x + 300 * s, y, 3, c); poly(im, [(x - 320 * s, y - 246 * s), (x + 320 * s, y - 246 * s), (x + 280 * s, y - 296 * s), (x - 280 * s, y - 296 * s)], (170, 82, 60)); rrect(im, x - 74 * s, y - 430 * s, x + 74 * s, y, 3, mix(c, WHITE, .35)); poly(im, [(x - 90 * s, y - 428 * s), (x + 90 * s, y - 428 * s), (x, y - 530 * s)], (170, 82, 60)); line(im, (x, y - 530 * s), (x, y - 600 * s), (90, 60, 50), 9 * s); line(im, (x - 24 * s, y - 576 * s), (x + 24 * s, y - 576 * s), (90, 60, 50), 9 * s)
    circ(im, (x, y - 350 * s), 44 * s, OURO); circ(im, (x, y - 350 * s), 36 * s, WHITE); an = math.radians(-30); line(im, (x, y - 350 * s), (x + 20 * s * math.sin(an), y - (350 + 20 * math.cos(an)) * s), TINTA, 6 * s); line(im, (x, y - 350 * s), (x, y - 382 * s), TINTA, 4 * s)
    rrect(im, x - 46 * s, y - 150 * s, x + 46 * s, y - 40 * s, 44 * s, (92, 54, 44)); bgfill(im, (92, 54, 44), y - 100 * s, y, x - 46 * s, x + 46 * s); [(rrect(im, x + a * s - 24 * s, y - 200 * s, x + a * s + 24 * s, y - 100 * s, 22 * s, (74, 92, 124)), line(im, (x + a * s, y - 196 * s), (x + a * s, y - 102 * s), c, 5 * s)) for a in (-240, -150, 150, 240)]
# ---------- ideias ----------
def presn(im, x, y, s=1.0, tx='FAVOR', c=(206, 60, 80), et=0.0, t=0.0):
    if s < .06: return
    rrect(im, x - 150 * s, y - 110 * s, x + 150 * s, y + 130 * s, 10 * s, c); rrect(im, x - 170 * s, y - 150 * s, x + 170 * s, y - 86 * s, 10 * s, mix(c, WHITE, .15)); rrect(im, x - 22 * s, y - 150 * s, x + 22 * s, y + 130 * s, 2, OURO); [ell(im, (x + e * 50 * s, y - 180 * s), 54 * s, 28 * s, OURO, e * -24) for e in (-1, 1)]; [ell(im, (x + e * 50 * s, y - 180 * s), 32 * s, 13 * s, mix(OURO, INK, .4), e * -24) for e in (-1, 1)]; circ(im, (x, y - 164 * s), 19 * s, OURO); rrect(im, x - 124 * s, y - 34 * s, x + 124 * s, y + 66 * s, 8, mix(c, INK, .4)); T(im, tx, x, y + 16 * s, int(74 * s), WHITE, 'anton')
    if et > .02:
        a = 6 * math.sin(t * 2); f = lambda p: xf(p, x + 168 * s, y - 60 * s, s * max(.1, back(et)), 14 + a); line(im, (x + 40 * s, y - 160 * s), f([(20, 0)])[0], WHITE, 4); poly(im, f([(0, 0), (36, -44), (210, -44), (210, 44), (36, 44)]), CREME); circ(im, f([(36, 0)])[0], 9 * s, c); T(im, 'PREÇO?', *f([(124, 0)])[0], int(50 * s), (170, 40, 60), 'anton')
def noz(im, x, y, s=1.0, q=0.0, c=RENDA, w=26):
    """nó simples que aperta: q 0 frouxo, 1 apertado"""
    k = lerp(1.0, .36, eio(q)); dk = mix(c, INK, .5); P0 = [(-900, 30), (-420, 26), (-200 * k - 30, 60 * k), (20 * k, 150 * k), (190 * k, 90 * k), (190 * k, -70 * k), (20 * k, -150 * k), (-150 * k, -70 * k), (-150 * k, 60 * k), (0, 60 * k), (110 * k, -20 * k), (260 * k + 40, -80 * k), (460, -20), (900, -26)]
    pts = []
    for i in range(1, len(P0) - 2):
        a, b, e, f = P0[i - 1:i + 3]
        for h in range(16): t = h / 16; pts.append(tuple(.5 * (2 * b[m] + (e[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * e[m] - f[m]) * t * t + (3 * b[m] - a[m] - 3 * e[m] + f[m]) * t ** 3) for m in (0, 1)))
    pts = [P0[0]] + pts + [P0[-1]]; pts = [(x + a * s, y + b * s) for a, b in pts]; n = len(pts)
    def tr(p): pline(im, p, dk, (w + 12) * s); pline(im, p, c, w * s); [line(im, (p[h][0] - 7 * s, p[h][1] - 7 * s), (p[h][0] + 7 * s, p[h][1] + 7 * s), mix(c, INK, .18), 3) for h in range(1, len(p) - 1, 3)]
    tr(pts); tr(pts[14:44]); tr(pts[112:142]); tr(pts[62:88])
NOD = {'damiao': 'DAMIÃO', 'srita': 'SINHÁ RITA', 'joaoc': 'JOÃO', 'paid': 'O PAI', 'lucr': 'LUCRÉCIA'}
def teiaf(im, u, ats, y=480, t=0.0, r=120, moods=('medo', 'raiva', 'medo', 'raiva'), xs=(330, 750, 1170, 1590)):
    """teia do favor: quem puxa quem"""
    k4 = ('damiao', 'srita', 'joaoc', 'paid')
    for j in range(3):
        q = P(u, ats[j + 1] - .1)
        if q > .02:
            a, b = xs[j] + r + 10, xs[j + 1] - r - 10; z = 7 * math.sin(t * 9 + j); pline(im, [(lerp(a, lerp(a, b, q), i / 10), y + (z + 10) * math.sin(math.pi * i / 10)) for i in range(11)], RENDA, 9); arrow(im, (lerp(a, b, .5) - 20, y - 46), (lerp(a, b, .5) + 34, y - 46), OURO, 9, 26) if q > .8 else None
    for j, n in enumerate(k4):
        q = back(ramp(u, ats[j], .4))
        if q > .1: medc(im, xs[j], y, r * q, n, moods[j], t + j, PCOL[(1, 3, 4, 0)[j]]); pl(im, NOD[n], xs[j], y + r + 56, 46, WHITE, u, ats[j] + .1, 'anton', 380)
def balz(im, x, y, s=1.0, a=0.0, fe=None, fd=None, le='', ld='', ce=CYAN, cd=ORANGE):
    """balança: a em graus, positivo pesa à direita; fe/fd(im, x, y) desenham sobre os pratos"""
    m = (206, 160, 84); rrect(im, x - 14 * s, y - 330 * s, x + 14 * s, y, 6, m); ell(im, (x, y), 130 * s, 24 * s, mix(m, INK, .2)); r = math.radians(a); L_ = 330 * s; p = [(x + e * L_ * math.cos(r), y - 330 * s + e * L_ * math.sin(r)) for e in (-1, 1)]; line(im, p[0], p[1], m, 18 * s); circ(im, (x, y - 330 * s), 24 * s, OURO)
    for e, (px, py), f, l, c in ((0, p[0], fe, le, ce), (1, p[1], fd, ld, cd)):
        b = py + 210 * s; [line(im, (px, py), (px + d * 128 * s, b), mix(m, WHITE, .2), 4) for d in (-1, 1)]
        if f: f(im, px, b)
        poly(im, [(px - 150 * s, b), (px + 150 * s, b), (px + 92 * s, b + 44 * s), (px - 92 * s, b + 44 * s)], m); (chip(im, l, px, b + 88 * s, c, INK, int(46 * s), f='anton') if l else None)
def tempo(im, u, itens, y=560, x0=190, x1=1730, q0=.1):
    """linha do tempo: itens = (fração, ano, texto, cor, instante, lado)"""
    q = P(u, q0, 1.0); line(im, (x0, y), (lerp(x0, x1, q), y), RENDA, 9)
    for f, an, tx, c, at, lado in itens:
        z = P(u, at - .15); x = lerp(x0, x1, f)
        if z <= .02: continue
        line(im, (x, y), (x, y + lado * 96 * z), c, 7); circ(im, (x, y), 26 * back(z), c); circ(im, (x, y), 12, INK); pop(im, an, x, y + lado * 160, 108, c, u, at); pl(im, tx, x, y + lado * 250, 38, WHITE, u, at + .1, maxw=430)
def maoz(im, x, y, s=1.0, sk=(234, 188, 150), manga=(44, 40, 60), d=1):
    """mão fechada, de lado, com a manga entrando pela lateral (d = 1: vem da esquerda)"""
    poly(im, [(x - d * 1300 * s, y - 76 * s), (x - d * 110 * s, y - 60 * s), (x - d * 110 * s, y + 60 * s), (x - d * 1300 * s, y + 90 * s)], manga); rrect(im, min(x - d * 128 * s, x - d * 84 * s), y - 68 * s, max(x - d * 128 * s, x - d * 84 * s), y + 68 * s, 8, WHITE); poly(im, [(x - d * 88 * s, y - 46 * s), (x - d * 6 * s, y - 56 * s), (x - d * 6 * s, y + 56 * s), (x - d * 88 * s, y + 46 * s)], sk); [rrect(im, min(x - d * 30 * s, x + d * 50 * s), y + (-58 + 30 * j) * s, max(x - d * 30 * s, x + d * 50 * s), y + (-32 + 30 * j) * s, 13 * s, mix(sk, INK, .07 * (j % 2))) for j in range(4)]; pline(im, [(x - d * 50 * s, y - 34 * s), (x - d * 6 * s, y - 80 * s), (x + d * 34 * s, y - 74 * s)], sk, 28 * s)
def riscado(im, s, x, y, size, c, u, at, at2):
    pop(im, s, x, y, size, c, u, at); w = font('anton', size).getlength(s) / 2 + 20; q = P(u, at2, .4); line(im, (x - w, y + 8), (lerp(x - w, x + w, q), y - 8), RED, 14) if q > .02 else None
def ha(im, x, y, u, t0=0.0, c=(120, 20, 50), n=4):
    for j in range(n): q = ((u * .55 + j / n) % 1); layer(im, math.sin(math.pi * q) if u > t0 else 0, lambda v: T(v, 'HA!', x + 70 * math.sin(j * 2.4 + 1), y - 150 * q, 48 + 14 * (j % 2), c, 'anton'))
def gh(im, *bx): layer(im, .3, lambda v: [rrect(v, *b, 28, (190, 170, 220), 4) for b in bx])
