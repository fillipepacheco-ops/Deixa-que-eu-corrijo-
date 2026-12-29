# Desenhos de "Ismália" (PAS 2): noite de duas luas. marz (céu e mar com lua e reflexo, 5 climas), torrei (torre em terra firme, janela acesa; nunca alguém no alto), quartoi (sala da torre por dentro, com janela de vitral fechada),
# ism (Ismália de corpo inteiro, cabelo ao vento, `asas` 0..1), asasz (asas de penas), fase e seisf (seis fases da lua: progresso), espm (palavras espelhadas no horizonte: opostos), quadras (5 quadras com rimas AB), silz (sílabas numeradas),
# sonho (palco de nuvens), minas (cidade mineira antiga), livroi (livro), almac (alma e corpo como duas luzes), ondap (palavras que voltam na onda), notasl (notas subindo), avatar (iniciais).
# Regra: tema sensível. A morte só aparece como duas luzes que se separam; nada de queda, beirada ou método. Uso: from luas import *. Servem para A Ondina, Amor de violeta, A Ironia dos Vermes, Povoada e poemas de noite, mar e sonho.
from raiox import *
import engine as _E
LUA = (250, 243, 216); PRATA = (206, 220, 250); NOITE = (8, 12, 38); VIOL = (150, 120, 226); AGUA = (92, 206, 226); CREME = (250, 240, 218); TINTA = (44, 32, 58)
GM.update({
 'isma': dict(sk=(240, 206, 180), c=(196, 204, 246), pc=(196, 204, 246), hc=(58, 38, 66), saia=1, longo=1), 'alp': dict(sk=(230, 186, 150), c=(40, 38, 60), pc=(50, 48, 70), hc=(46, 34, 36), big=1, gr=(116, 90, 180)),
 'cons': dict(sk=(238, 202, 172), c=(246, 206, 214), pc=(246, 206, 214), hc=(84, 54, 40), saia=1, cq=1, col=1), 'cru': dict(sk=(104, 66, 46), c=(70, 40, 92), pc=(56, 44, 70), hc=(26, 20, 22), crespo=1, big=1, gr=(240, 200, 90)),
 'ofe': dict(sk=(244, 210, 184), c=(150, 206, 160), pc=(150, 206, 160), hc=(196, 132, 74), saia=1, longo=1), 'parn': dict(sk=(222, 176, 140), c=(170, 150, 110), pc=(90, 80, 80), hc=(120, 110, 104), barba=1, ocl=1, gr=(180, 60, 60)),
 'zen': dict(sk=(220, 172, 136), c=(120, 160, 140), pc=(120, 160, 140), hc=(60, 42, 38), saia=1, cq=1), **{f'fi{k}': dict(sk=(232, 190, 154), c=c, pc=(90, 80, 110), hc=(66 + 12 * k, 44, 38), hd=1.28, gola=1) for k, c in enumerate(((226, 110, 100), (110, 160, 226), (240, 190, 90), (130, 190, 130)))}})
# ---------- céu e mar ----------
MZ = [((8, 12, 44), (58, 74, 150), (16, 34, 84), (8, 16, 46)), ((26, 12, 58), (142, 84, 168), (44, 30, 96), (18, 12, 48)), ((6, 26, 52), (56, 140, 160), (12, 58, 84), (6, 26, 44)), ((34, 24, 80), (236, 150, 160), (84, 56, 120), (34, 26, 70)), ((40, 40, 96), (255, 196, 140), (110, 90, 140), (50, 44, 90))]
@lru_cache(12)
def _marz(k, hz):
    a, b, c, d = MZ[k]; im = np.zeros((H, W, 3), np.uint8); im[:hz] = np.array(grad(a, b, H))[np.linspace(0, H - 1, hz).astype(int)][:, :W]; im[hz:] = np.array(grad(c, d, H))[np.linspace(0, H - 1, H - hz).astype(int)][:, :W]; r = np.random.RandomState(k + 5)
    [circ(im, (r.uniform(0, W), r.uniform(0, hz - 60) ** 1.0), r.uniform(1, 3.2), mix(b, WHITE, r.uniform(.4, .95))) for _ in range(210)]
    for j in range(7): x, y = r.uniform(-60, W), r.uniform(hz * .45, hz - 40); layer(im, .16, lambda v: [ell(v, (x + q * 90, y + 9 * (q % 2)), 130 - 22 * abs(q), 17, mix(b, WHITE, .4)) for q in range(-2, 3)])
    im = np.ascontiguousarray(im); layer(im, .5, lambda v: rrect(v, 0, hz - 2, W, hz + 3, 0, mix(b, WHITE, .35))); return im
def luaz(im, x, y, r, u=0.0, c=LUA):
    if r < 2: return
    [layer(im, a, lambda v, z=z: circ(v, (x, y), r * (z + .03 * math.sin(u * 1.7)), c)) for z, a in ((2.1, .05), (1.65, .08), (1.3, .13))]; circ(im, (x, y), r, c); [circ(im, (x + a * r, y + b * r), z * r, mix(c, (170, 160, 190), .25)) for a, b, z in ((-.4, -.28, .2), (.34, .2, .25), (.05, .56, .13), (.4, -.48, .12), (-.48, .36, .13))]
def refl(im, x, y, r, u=0.0, c=LUA, q=1.0):
    """lua na água: faixas que balançam"""
    def f(v):
        for j in range(-6, 7):
            yy = y + j * r / 6.2; w = r * math.sqrt(max(0, 1 - (j / 6.6) ** 2)); dx = (4 + abs(j)) * math.sin(u * 2.1 + j * 1.3); rrect(v, x - w + dx, yy - r / 15, x + w + dx, yy + r / 15, r / 15, mix(c, (120, 180, 220), .12 + .04 * abs(j)))
    layer(im, .12 * q, lambda v: ell(v, (x, y), r * 1.7, r * 1.35, c)); layer(im, .92 * q, f)
def marz(im, u=0.0, k=0, lx=960, ly=240, r=86, hz=560, ry=None, q=1.0, rq=1.0):
    """noite no mar: lua no céu e reflexo na água; q e rq = opacidade de cada lua"""
    im[:] = _marz(k, hz); [circ(im, (137 * (j * 5 % 14) + 60, 60 + 61 * (j * 5 % 7)), 2 + 2.6 * abs(math.sin(u * 1.4 + j * 1.9)), WHITE) for j in range(14) if 60 + 61 * (j * 5 % 7) < hz - 30]
    [layer(im, .20, lambda v, j=j: line(v, ((j * 277 + 40 * u * (1 + j % 2)) % (W + 300) - 150, hz + 26 + 23 * j), ((j * 277 + 40 * u * (1 + j % 2)) % (W + 300) + 30 + 16 * j, hz + 26 + 23 * j), mix(MZ[k][1], WHITE, .4), 4)) for j in range(18)]
    if q > .02: layer(im, q, lambda v: luaz(v, lx, ly, r, u))
    if rq > .02: refl(im, lx, ry or hz + (hz - ly) * .52, r * .92, u, LUA, rq)
def torrei(im, x, y, s=1.0, u=0.0, luz=1.0, canta=False, c=(84, 78, 124)):
    """torre em terra firme (base em y): colina larga, árvores e janela acesa"""
    c2 = mix(c, INK, .3); cl = mix(c, WHITE, .16); poly(im, [(x - 420 * s, y + 70 * s)] + [(x + a * s, y + 30 * s - 62 * s * math.cos(a / 430 * 1.55) + 6 * s * math.sin(a / 40)) for a in range(-420, 430, 20)] + [(x + 420 * s, y + 70 * s)], (24, 48, 62))
    poly(im, [(x - 88 * s, y), (x - 70 * s, y - 470 * s), (x + 70 * s, y - 470 * s), (x + 88 * s, y)], c); poly(im, [(x + 24 * s, y), (x + 20 * s, y - 470 * s), (x + 70 * s, y - 470 * s), (x + 88 * s, y)], c2)
    [rrect(im, x + (-62 + 46 * (j % 3) + 12 * (j % 2)) * s, y - (50 + 48 * j) * s, x + (-34 + 46 * (j % 3) + 12 * (j % 2)) * s, y - (36 + 48 * j) * s, 3, cl if j % 3 < 2 else c) for j in range(9)]
    rrect(im, x - 90 * s, y - 500 * s, x + 90 * s, y - 462 * s, 6 * s, cl); poly(im, [(x - 104 * s, y - 498 * s), (x + 104 * s, y - 498 * s), (x, y - 660 * s)], (96, 60, 130)); poly(im, [(x + 20 * s, y - 498 * s), (x + 104 * s, y - 498 * s), (x, y - 660 * s)], (72, 44, 104)); circ(im, (x, y - 664 * s), 9 * s, YELLOW)
    if luz > .05: layer(im, .16 * luz, lambda v: circ(v, (x, y - 370 * s), (120 + 6 * math.sin(u * 5)) * s, (255, 214, 130)))
    w = mix((40, 36, 66), (255, 220, 140), luz); rrect(im, x - 34 * s, y - 420 * s, x + 34 * s, y - 320 * s, 32 * s, mix(c, INK, .55)); rrect(im, x - 26 * s, y - 412 * s, x + 26 * s, y - 326 * s, 25 * s, w); line(im, (x, y - 412 * s), (x, y - 326 * s), mix(c, INK, .55), 5 * s); line(im, (x - 26 * s, y - 368 * s), (x + 26 * s, y - 368 * s), mix(c, INK, .55), 5 * s)
    rrect(im, x - 28 * s, y - 84 * s, x + 28 * s, y + 4 * s, 26 * s, (70, 46, 50)); [(rrect(im, x + a * s - 6 * s, y - 40 * s, x + a * s + 6 * s, y + 14 * s, 2, (60, 44, 54)), circ(im, (x + a * s, y - 66 * s), b * s, (34, 78, 84)), circ(im, (x + (a + 18) * s, y - 44 * s), b * .7 * s, (28, 66, 74))) for a, b in ((-190, 46), (180, 40), (-270, 30))]
    if canta: notasl(im, x + 60 * s, y - 390 * s, u, .9 * s)
def notasl(im, x, y, t, s=1.0, n=5, c=(255, 226, 150)):
    for k in range(n): z = (t * .22 + k / n) % 1; layer(im, .95 * math.sin(math.pi * min(1, z * 1.05)) ** .5 if z < .95 else 0, lambda v: _E.nota(v, x + (40 + 330 * z) * s, y - (190 * z - 26 * math.sin(k * 2 + t * 2)) * s, 1.25 * s, c if k % 2 else PRATA, 1, k % 2))
# ---------- fases da lua ----------
def fase(im, x, y, r, f, c=LUA, bg=(34, 40, 82)):
    """lua com fração f iluminada (0 a 1), crescente à direita"""
    circ(im, (x, y), r, bg); f = clamp(f); n = 24; A = [math.pi / 2 - math.pi * j / n for j in range(n + 1)]; k = 1 - 2 * f; pts = [(x + r * math.cos(a), y - r * math.sin(a)) for a in A] + [(x + r * k * math.cos(a), y - r * math.sin(a)) for a in A[::-1]]
    if f > .01: poly(im, pts, c)
    if f > .7: [circ(im, (x + a * r, y + b * r), z * r, mix(c, (170, 160, 190), .25)) for a, b, z in ((.34, .2, .24), (.05, .56, .13), (.4, -.48, .12))]
def seisf(im, n, y=760, x=960, u=9.0, t=0.0, r=48, gap=150):
    """seis fases: n acesas; a última acende com u"""
    line(im, (x - 2.5 * gap, y), (x + 2.5 * gap, y), (70, 80, 140), 4)
    for k in range(6):
        X = x + (k - 2.5) * gap; on = k < n; q = 1 if k < n - 1 else ramp(u, .8, .7)
        if on: layer(im, .20 * q, lambda v: circ(v, (X, y), r * 1.6, PCOL[k]))
        fase(im, X, y, r, (k + 1) / 6 * (eo(q) if on else 0)); circ(im, (X, y), r + 5, PCOL[k] if on else (78, 88, 146), 5)
        T(im, str(k + 1), X, y + r + 36, 34, PCOL[k] if on else (110, 118, 170), 'anton')
STL = ['DUAS LUAS', 'SUBIR OU DESCER?', 'PERTO E LONGE', 'AS ASAS', 'CORPO E ALMA', 'A MÚSICA DO POEMA']
def stopl(num):
    def fn(im, u, w):
        u += .8; c = PCOL[num - 1]; marz(im, u, (0, 1, 2, 1, 3, 0)[num - 1], 960, 215, 118, hz=690, rq=0); fase(im, 960, 215, 118, 0, LUA, MZ[(0, 1, 2, 1, 3, 0)[num - 1]][0]); fase(im, 960, 215, 118, num / 6 * eo(ramp(u, .2, 1)), LUA, (30, 34, 76))
        q = P(u, .15); layer(im, q * .82, lambda v: rrect(v, 330, 372, 1590, 656, 40, NOITE)); layer(im, q, lambda v: rrect(v, 330, 372, 1590, 656, 40, c, 6)); pop(im, f'LUA {num}', 960, 442, 70, c, u, .3); pop(im, STL[num - 1], 960, 560, 126, WHITE, u, .55, maxw=1180); seisf(im, num, 752, 960, u, u)
    return fn
# ---------- Ismália ----------
def asasz(im, x, y, s=1.0, q=1.0, t=0.0, c=(240, 244, 255)):
    """par de asas (raiz em x, y); q abre"""
    if q <= .03: return
    b = .10 * math.sin(t * 2.4)
    for e in (-1, 1):
        for k in range(9, -1, -1):
            a = lerp(1.35, -.62 + .19 * k + b, q); L_ = (262 - 15 * k) * s * (.45 + .55 * q); tx, ty = x + e * L_ * math.cos(a), y + L_ * math.sin(a); mx, my = x + e * L_ * .55 * math.cos(a - .16), y + L_ * .55 * math.sin(a - .16); d = (26 - k) * s * .8; nx, ny = -math.sin(a) * e, math.cos(a)
            poly(im, [(x + e * 14 * s, y), (mx - nx * d, my - ny * d), (tx, ty), (mx + nx * d, my + ny * d)], mix(c, (150, 170, 226), .05 * k)); line(im, (x + e * 14 * s, y), (lerp(x, tx, .9), lerp(y, ty, .9)), (170, 184, 226), 2.5 * s)
        for k in range(6): a = -.55 + .2 * k + b; circ(im, (x + e * (44 + 14 * k * .4) * s * (.4 + .6 * q) * math.cos(a), y + 80 * s * math.sin(a) * q), 26 * s, mix(c, WHITE, .5))
def ism(im, x, y, s=1.0, pose='pe', t=0.0, mood='neutro', d=1, asas=0.0, luar=.5, **k):
    """Ismália: cabelo longo ao vento, vestido prateado e luar em volta (pés em y)"""
    if luar: [layer(im, .07 * luar, lambda v, g=g: ell(v, (x, y - 190 * s), (130 + 34 * g) * s, (230 + 26 * g) * s, PRATA)) for g in range(4)]
    if asas > .03: asasz(im, x, y - 232 * s, s, asas, t)
    hc = GM['isma']['hc']
    for j in range(5): pline(im, [(x - d * (20 + 7 * j) * s, y - (350 - 12 * j) * s), (x - d * (52 + 9 * j) * s, y - (290 - 8 * j) * s), (x - d * (62 + 14 * j + 9 * math.sin(t * 1.6 + j * .7)) * s, y - (222 - 10 * j) * s), (x - d * (96 + 13 * j + 16 * math.sin(t * 1.6 + j * .7)) * s, y - (176 - 12 * j) * s)], mix(hc, VIOL, .10 * j), 20 * s)
    gm(im, x, y, s, 'isma', pose, t, mood, d, **k); [_E.estr(im, x + d * a * s, y - b * s, r * s, LUA, t * .4) for a, b, r in ((-14, 356, 11), (12, 360, 13), (-36, 338, 9))]
@lru_cache(2)
def _qti():
    im = np.zeros((H, W, 3), np.uint8); im[:] = np.array(grad((48, 40, 84), (84, 68, 116))); r = np.random.RandomState(4)
    for j in range(15):
        for i in range(-1, 14): c = mix((74, 62, 108), (54, 46, 88), r.uniform(0, 1)); rrect(im, i * 150 + 75 * (j % 2) + 4, j * 56 + 4, i * 150 + 75 * (j % 2) + 146, j * 56 + 52, 8, c)
    bgfill(im, (70, 46, 58), 800); [line(im, (0, 822 + 42 * j), (W, 822 + 42 * j), (54, 36, 48), 4) for j in range(7)]; ell(im, (700, 862), 560, 60, (112, 60, 108)); ell(im, (700, 862), 500, 48, (150, 84, 130)); return im
@lru_cache(1)
def _mjan():
    m = np.zeros((H, W), np.uint8); pts = [(1040, 720), (1040, 330)] + [(1340 + 300 * math.cos(a), 330 - 230 * math.sin(a)) for a in np.linspace(math.pi, 0, 40)] + [(1640, 720)]; cv2.fillPoly(m, [np.array([Q(p) for p in pts], np.int32)], 255, AA, SH); return m, pts
def quartoi(im, u=0.0, lx=1340, ly=250, r=62, k=0, vela=True, rq=1.0):
    """sala da torre por dentro: janela grande fechada, com lua e reflexo do lado de fora"""
    im[:] = _qti(); v = im.copy(); marz(v, u, k, lx, ly, r, hz=500, ry=616, rq=rq); m, pts = _mjan(); im[m > 0] = v[m > 0]; pline(im, pts + pts[:1], (120, 92, 120), 26); pline(im, pts + pts[:1], (176, 146, 150), 8); fr = (120, 92, 120); line(im, (1340, 100), (1340, 720), fr, 14); line(im, (1040, 400), (1640, 400), fr, 14); line(im, (1040, 560), (1640, 560), fr, 10); [line(im, (1340 + e * 160, 160), (1340 + e * 160, 720), fr, 10) for e in (-1, 1)]; rrect(im, 1000, 712, 1680, 750, 8, (150, 118, 130))
    layer(im, .10, lambda v: poly(v, [(1060, 720), (1620, 720), (1180, 940), (380, 940)], PRATA))
    if vela: _E.velaz(im, 1760, 716, .5, u, .7); rrect(im, 1690, 716, 1830, 812, 6, (92, 60, 60))
@lru_cache(5)
def _son(k):
    a, b = (((22, 16, 66), (120, 84, 170)), ((14, 30, 78), (90, 150, 200)), ((60, 40, 104), (246, 170, 160)), ((10, 14, 44), (48, 52, 112)), ((50, 60, 120), (255, 206, 160)))[k]; im = np.ascontiguousarray(np.array(grad(a, b))); r = np.random.RandomState(k + 9); [circ(im, (r.uniform(0, W), r.uniform(0, 780)), r.uniform(1, 3.4), mix(b, WHITE, r.uniform(.4, .95))) for _ in range(180)]; return im
def sonho(im, u=0.0, k=0, nuvem=True):
    """palco de nuvens: o lugar do sonho"""
    im[:] = _son(k); b = _son(k)[-1, 0]; c = mix(tuple(int(z) for z in b), WHITE, .45); [_E.estr(im, (211 * j + 90) % W, 70 + (137 * j) % 520, 7 + 5 * abs(math.sin(u * 1.3 + j)), LUA, u * .2 + j) for j in range(11)]
    if nuvem: [layer(im, .28 + .2 * j, lambda v, j=j: [circ(v, (x + 30 * math.sin(u * .4 + j), 850 + 46 * j + 16 * math.sin(x / 90 + j)), 92 - 8 * j, mix(c, WHITE, .16 * j)) for x in range(-40, W + 80, 110)]) for j in range(3)]
# ---------- opostos, alma e corpo ----------
def espm(im, u, a, b, ta, tb, x=960, hz=500, size=150, ca=LUA, cb=AGUA, t2=''):
    """palavra em cima do horizonte e a oposta embaixo"""
    line(im, (x - 460 * P(u, .1), hz), (x + 460 * P(u, .1), hz), WHITE, 5); placa(im, a, x, hz - size * .98, size, ca, u, ta); placa(im, b, x, hz + size * .98, size, cb, u, tb)
def luzp(im, x, y, r, t, c):
    [layer(im, .10, lambda v, g=g: circ(v, (x, y), r * (1 + .42 * g) + 4 * math.sin(t * 3 + g), c)) for g in range(4)]; circ(im, (x, y), r * .62, mix(c, WHITE, .6))
def almac(im, u, q, x=960, y=500, t=0.0, vert=False, d=430):
    """alma e corpo: uma luz que se divide em duas, lado a lado"""
    e = eio(q); luzp(im, x - d * e, y, 74, t, LUA); luzp(im, x + d * e, y, 74, t + 1, AGUA)
# ---------- forma do poema ----------
QC = {'A': LUA, 'B': AGUA}
def quadras(im, u, at, y=500, w=286, gap=34, hl=None, letras=None, passo=.25, sc=1.0, let_at=None):
    """as cinco quadras em cartões; barras A e B alternadas; hl = índice em destaque; letras = instante das letras de rima"""
    n = 5; x0 = 960 - (n * w + (n - 1) * gap) / 2
    for k in range(n):
        q = P(u, at + passo * k); X = x0 + k * (w + gap); on = hl is None or hl == k; layer(im, .3, lambda v: rrect(v, X, y - 170 * sc, X + w, y + 170 * sc, 22, (170, 180, 230), 4))
        if q <= .03: continue
        def f(v):
            rrect(v, X, y - 170 * sc, X + w, y + 170 * sc, 22, (22, 26, 66)); rrect(v, X, y - 170 * sc, X + w, y + 170 * sc, 22, PCOL[k] if on else (90, 98, 150), 5)
            for j in range(4):
                c = QC['AB'[j % 2]] if letras and u > letras else (206, 212, 240); L_ = (w - 100) * (.98, .86, .94, .8)[(j + k) % 4]; Y = y + (-105 + 70 * j) * sc; rrect(v, X + 26, Y - 13, X + 26 + L_, Y + 13, 12, c)
                if letras and u > letras: T(v, 'AB'[j % 2], X + w - 40, Y, 46, c, 'anton')
        layer(im, q, f)
def silz(im, sil, ats, y, u, w=210, sz=70, x=960, c=LUA):
    n = len(sil)
    for k, z in enumerate(sil): X = x + (k - (n - 1) / 2) * w; on = P(u, ats[k], .2); rrect(im, X - w * .45, y - 74, X + w * .45, y + 74, 20, mix((34, 40, 86), c, on)); T(im, z, X, y, sz, TINTA if on > .5 else CREME, 'bold', maxw=int(w * .82)); T(im, str(k + 1), X, y + 124, 66, c, 'anton', on)
def ondap(im, u, y=560, ps=('céu', 'mar'), n=5, dy=0, vel=.35):
    """linha em onda com as palavras que voltam"""
    pline(im, [(x, y + 74 * math.sin(x / 180 + u * 1.2)) for x in range(-20, W + 40, 18)], AGUA, 10); pline(im, [(x, y + 40 + 74 * math.sin(x / 180 + u * 1.2)) for x in range(-20, W + 40, 18)], mix(AGUA, NOITE, .5), 6)
    for k in range(6): x = 210 + 300 * k; Y = y - 74 + 74 * math.sin(x / 180 + u * 1.2); q = P(u, .3 + .22 * k); circ(im, (x, Y), 74 * max(.05, back(q)), LUA if k % 2 == 0 else (40, 120, 160)) if q > .05 else None; T(im, ps[k % 2].upper(), x, Y, 54, TINTA if k % 2 == 0 else WHITE, 'anton', q)
# ---------- lugares e objetos ----------
@lru_cache(3)
def _minas(k):
    a, b = (((70, 120, 190), (250, 214, 170)), ((36, 34, 92), (232, 140, 120)), ((12, 16, 50), (66, 62, 120)))[k]; im = np.ascontiguousarray(np.array(grad(a, b))); nt = (0, .3, .55)[k]; r = np.random.RandomState(6)
    for j, (y, c) in enumerate(((470, (110, 130, 150)), (560, (86, 128, 110)), (650, (66, 108, 84)))): poly(im, [(-10, H)] + [(x, y + 70 * math.sin(x / (210 + 50 * j) + 2 * j) + 20 * math.sin(x / 70 + j)) for x in range(-10, W + 40, 24)] + [(W + 10, H)], mix(c, NOITE, nt))
    lz = (255, 224, 150) if k else (120, 150, 180)
    for x in list(range(20, 640, 150)) + list(range(1280, 1900, 150)):
        h = r.uniform(170, 250); w = 140; c = mix((250, 244, 230), NOITE, nt * .8); y = 800 - 20 * (x % 3); rrect(im, x, y - h, x + w, 830, 0, c); poly(im, [(x - 16, y - h), (x + w + 16, y - h), (x + w - 12, y - h - 56), (x + 12, y - h - 56)], mix((190, 92, 62), NOITE, nt * .8)); cc = mix(((60, 120, 190), (220, 170, 60), (60, 140, 100), (180, 70, 70))[int(r.uniform(0, 4))], NOITE, nt * .7)
        for i in range(2): rrect(im, x + 18 + 60 * i, y - h + 30, x + 62 + 60 * i, y - h + 100, 4, cc); rrect(im, x + 24 + 60 * i, y - h + 36, x + 56 + 60 * i, y - h + 94, 2, lz)
        rrect(im, x + 50, y - 74, x + 92, 830, 3, cc)
    X, Y = 960, 810; c = mix((252, 246, 234), NOITE, nt * .8); g = mix((214, 170, 90), NOITE, nt * .6)   # igreja de duas torres (tipo barroco mineiro, genérica)
    rrect(im, X - 150, Y - 330, X + 150, Y + 20, 0, c); poly(im, [(X - 150, Y - 330), (X - 70, Y - 420), (X, Y - 450), (X + 70, Y - 420), (X + 150, Y - 330)], c); pline(im, [(X - 150, Y - 330), (X - 70, Y - 420), (X, Y - 450), (X + 70, Y - 420), (X + 150, Y - 330)], g, 10); line(im, (X, Y - 450), (X, Y - 510), g, 9); line(im, (X - 22, Y - 490), (X + 22, Y - 490), g, 9); circ(im, (X, Y - 300), 40, g); circ(im, (X, Y - 300), 29, lz)
    for e in (-1, 1): rrect(im, X + e * 200 - 54, Y - 440, X + e * 200 + 54, Y + 20, 0, c); [line(im, (X + e * 200 + d * 54, Y - 440), (X + e * 200 + d * 54, Y + 20), g, 9) for d in (-1, 1)]; ell(im, (X + e * 200, Y - 440), 62, 52, mix((120, 80, 70), NOITE, nt * .6)); line(im, (X + e * 200, Y - 480), (X + e * 200, Y - 540), g, 8); rrect(im, X + e * 200 - 22, Y - 400, X + e * 200 + 22, Y - 320, 22, lz); rrect(im, X + e * 90 - 20, Y - 210, X + e * 90 + 20, Y - 130, 4, lz)
    rrect(im, X - 46, Y - 130, X + 46, Y + 20, 40, mix((70, 110, 90), NOITE, nt * .7)); bgfill(im, mix((160, 146, 140), NOITE, nt), 826); [ell(im, (r.uniform(0, W), r.uniform(840, H)), 40, 12, mix((190, 176, 168), NOITE, nt)) for _ in range(60)]; return im
def minas(im, u=0.0, k=0): im[:] = _minas(k); luaz(im, 1560, 150, 52, u) if k else _E.sun(im, 1560, 150, 58, u)
def livroi(im, x, y, s=1.0, q=1.0, u=0.0, l=('PASTORAL', 'AOS CRENTES DO', 'AMOR E DA MORTE'), sub='1923', c=(74, 44, 112)):
    """capa inventada por nós"""
    def f(v):
        rrect(v, x - 200 * s + 14, y - 280 * s + 14, x + 200 * s + 14, y + 280 * s + 14, 10, (4, 6, 22)); rrect(v, x - 200 * s, y - 280 * s, x + 200 * s, y + 280 * s, 10 * s, c); rrect(v, x - 200 * s, y - 280 * s, x - 168 * s, y + 280 * s, 6 * s, mix(c, INK, .4)); rrect(v, x - 146 * s, y - 252 * s, x + 176 * s, y + 252 * s, 6 * s, OURO, 4 * s)
        [T(v, z, x + 15 * s, y - (176 - 62 * j - (14 if j else 0)) * s, int((62, 38, 38)[j] * s), CREME, 'anton', maxw=int(290 * s)) for j, z in enumerate(l)]; luaz(v, x + 15 * s, y + 80 * s, 56 * s, u); T(v, sub, x + 15 * s, y + 204 * s, int(52 * s), OURO, 'anton')
    layer(im, q, f)
def jorn_(im, x, y, s, q, nome='OFÉLIA', ano='1910', novo=0.0):
    def f(v):
        rrect(v, x - 270 * s, y - 250 * s, x + 270 * s, y + 250 * s, 6, (240, 232, 212)); T(v, f'JORNAL · {ano}', x, y - 200 * s, int(50 * s), TINTA, 'anton'); line(v, (x - 240 * s, y - 158 * s), (x + 240 * s, y - 158 * s), TINTA, 5 * s); [line(v, (x + a * s, y + (40 + 32 * j) * s), (x + (a + 200) * s, y + (40 + 32 * j) * s), (150, 140, 130), 7 * s) for a in (-240, 40) for j in range(6)]; T(v, '“Quando ', x - 236 * s, y - 84 * s, int(50 * s), TINTA, 'med', 1, 'lc'); T(v, nome, x + 10 * s, y - 84 * s, int(58 * s), (180, 40, 80), 'anton', 1, 'lc'); T(v, 'enlouqueceu”', x - 236 * s, y - 14 * s, int(50 * s), TINTA, 'med', 1, 'lc')
    layer(im, q, f)
def avatar(im, x, y, r, ini, c, q=1.0):
    if q > .05: r *= back(q); circ(im, (x, y), r, c); circ(im, (x, y), r, WHITE, 6); T(im, ini, x, y, int(r * .95), INK, 'anton')
def fecha(im, x0, y0, x1, y1, c, q): line(im, (x0, y0), (lerp(x0, x1, q), lerp(y0, y1, q)), c, 9) if q > .03 else None
def vela3(im, x, y, s, u): _E.velaz(im, x, y, s, u, .8)
