# Uso: base.py e mesa_fome.py na pasta da obra; criar sala.py com (echo "from base import *"; cat sala_1890.py) > sala.py; no scenes.py: from mesa_fome import *
# Desenhos de "Histórias da Fome no Brasil" (PAS 2): prato visto de cima que enche (pratov), toalha xadrez, canavial, navio cargueiro, silo, trator de lavoura, retirantes, cerca do campo, mapa das 5 áreas de Josué de Castro (br5), mapa da ONU (mapaf), cesta, bandeja da merenda, prédio, gráfico 1% x terra.
# Regra: gente com fome é mostrada com dignidade: nada de corpos magros nem de sofrimento gráfico.
import fazenda_1850 as FZ
from base import *
from fazenda_1850 import *
from sala import letreiro, fala, pensa
FZ.FG.update(rt1=(SKINS[4], (206, 186, 150), (112, 94, 76), (214, 180, 110)), rt2=(SKINS[1], (176, 92, 84), (150, 120, 96), None), rt3=(SKINS[4], (120, 150, 160), (100, 86, 80), None), rt4=(SKINS[0], (196, 160, 110), (96, 84, 78), (200, 166, 100)),
  agr=(SKINS[4], (84, 150, 90), (70, 84, 120), (226, 192, 112)), agr2=(SKINS[0], (232, 126, 72), (84, 92, 134), (226, 192, 112)), mae2=(SKINS[0], (120, 96, 190), (70, 74, 110), None), cri=(SKINS[0], (249, 190, 60), (70, 90, 140), None), cri2=(SKINS[3], (230, 90, 90), (70, 90, 140), None))
FZ.SAIA = FZ.SAIA + ('rt2',)
ARROZ, FEIJ, FOLHA, ABOB, TOM, OVO = (250, 246, 232), (104, 54, 40), (92, 176, 88), (244, 150, 52), (226, 70, 62), (252, 206, 70)
@lru_cache(6)
def _toalha(k):
    c1, c2 = (((78, 26, 40), (106, 38, 52)), ((26, 62, 58), (38, 84, 76)), ((92, 52, 26), (122, 74, 38)))[k]; im = np.zeros((H, W, 3), np.uint8); im[:] = c1; n = 120
    for i in range(0, W, 2 * n): bgfill(im, mix(c1, c2, .55), 0, H, i, i + n)
    for j in range(0, H, 2 * n): v = im[j:j + n]; v[:] = np.clip(v.astype(int) + np.array([c2[z] - c1[z] for z in range(3)]) * .6, 0, 255).astype(np.uint8)
    return im
def toalha(im, k=0): im[:] = _toalha(k)
def _porc(im, x, y, s, k, q):
    """uma porção de comida no prato (k = 0 a 5); q = 0 a 1"""
    if q <= .02: return
    a = math.radians(-90 + 60 * k); cx, cy = x + 88 * s * math.cos(a), y + 88 * s * math.sin(a); r = np.random.RandomState(k + 3); z = max(.05, back(q)); g = lambda n, R_: [(cx + R_ * s * z * math.sqrt(r.rand()) * math.cos(b), cy + R_ * s * z * math.sqrt(r.rand()) * math.sin(b)) for b in r.uniform(0, 6.28, n)]
    if k == 0: ell(im, (cx, cy), 52 * s * z, 44 * s * z, mix(ARROZ, GREY, .25)); [ell(im, p, 8 * s, 4 * s, ARROZ, int(r.randint(0, 180))) for p in g(46, 48)]
    elif k == 1: circ(im, (cx, cy), 48 * s * z, mix(FEIJ, INK, .3)); [ell(im, p, 11 * s, 7 * s, mix(FEIJ, (170, 90, 60), .35 * (i % 3)), int(r.randint(0, 180))) for i, p in enumerate(g(30, 42))]
    elif k == 2: [ell(im, p, 26 * s * z, 14 * s * z, mix(FOLHA, LEAF, .5 * (i % 3) / 2), int(r.randint(0, 180))) for i, p in enumerate(g(12, 34))]
    elif k == 3: [rrect(im, p[0] - 15 * s, p[1] - 13 * s, p[0] + 15 * s, p[1] + 13 * s, 5, mix(ABOB, (210, 104, 30), .5 * (i % 2))) for i, p in enumerate(g(12, 38))]
    elif k == 4: [(circ(im, p, 20 * s * z, TOM), circ(im, p, 13 * s * z, (244, 130, 110)), [circ(im, (p[0] + 7 * s * math.cos(b), p[1] + 7 * s * math.sin(b)), 2.6 * s, (255, 226, 150)) for b in (0, 2, 4)]) for p in g(7, 36)]
    else: ell(im, (cx, cy), 56 * s * z, 44 * s * z, WHITE, -20); circ(im, (cx + 3 * s, cy - 2 * s), 22 * s * z, OVO)
def pratov(im, x, y, s=1.0, q=0.0, t=0.0, talher=True, hl=None):
    """prato visto de cima; q = quantas porções (0 a 6)"""
    if s <= .03: return
    circ(im, (x + 8 * s, y + 12 * s), 214 * s, (24, 14, 20)); circ(im, (x, y), 212 * s, (240, 238, 232)); circ(im, (x, y), 212 * s, (206, 200, 196), 4 * s); circ(im, (x, y), 158 * s, (224, 220, 214)); circ(im, (x, y), 154 * s, (248, 246, 242)); arc(im, (x, y), 184 * s, 184 * s, 200, 250, WHITE, 10 * s)
    for k in range(6): _porc(im, x, y, s, k, clamp(q - k))
    if talher:
        c = (206, 212, 222); X = x - 292 * s; line(im, (X, y - 60 * s), (X, y + 190 * s), c, 17 * s); [line(im, (X + d * s, y - 190 * s), (X + d * s, y - 100 * s), c, 9 * s) for d in (-30, -10, 10, 30)]; rrect(im, X - 34 * s, y - 110 * s, X + 34 * s, y - 50 * s, 22 * s, c)
        X = x + 292 * s; line(im, (X, y), (X, y + 190 * s), c, 17 * s); poly(im, [(X - 14 * s, y + 10 * s), (X + 14 * s, y + 10 * s), (X + 26 * s, y - 120 * s), (X - 6 * s, y - 194 * s), (X - 14 * s, y - 180 * s)], c)
def cana(im, x, y, h, t=0.0, c=(120, 176, 74)):
    sw = 7 * math.sin(t * 1.5 + x * .02); p = [(x + sw * (k / 5) ** 2, y - h * k / 5) for k in range(6)]; pline(im, p, mix(c, (190, 170, 80), .35), 11); [circ(im, a, 7, mix(c, INK, .25)) for a in p[1:-1]]
    for a, d in ((-62, 1), (-40, -1), (-20, 1), (-75, -1)): e = p[-1]; r = math.radians(a); L_ = 78; pline(im, [e, (e[0] + d * L_ * .55 * math.cos(r), e[1] + L_ * .75 * math.sin(r)), (e[0] + d * L_ * 1.05 * math.cos(r), e[1] + L_ * .55 * math.sin(r))], c, 8)
def canavial(im, t=0.0, y=820, x0=-20, x1=W + 40, h=250, st=54):
    for j, (dy, z) in enumerate(((-70, .75), (-30, .9), (0, 1.0))): [cana(im, x + 23 * j, y + dy, h * z * (.9 + .1 * ((i * 7) % 5) / 2), t + i, mix((120, 176, 74), INK, .32 - .14 * j)) for i, x in enumerate(range(int(x0), int(x1), st))]
def ceud(im, k=0): im[:] = grad(*(((112, 178, 214), (250, 226, 178)), ((250, 176, 92), (252, 220, 140)), ((40, 34, 70), (190, 96, 84)), ((60, 130, 170), (190, 224, 220)))[k])
def cargo(im, x, y, s=1.0, t=0.0, n=9, c=(176, 52, 56)):
    y += 6 * s * math.sin(t * 1.4); poly(im, [(x - 330 * s, y - 70 * s), (x + 360 * s, y - 70 * s), (x + 290 * s, y + 40 * s), (x - 290 * s, y + 40 * s)], c); poly(im, [(x - 306 * s, y - 6 * s), (x + 320 * s, y - 6 * s), (x + 290 * s, y + 40 * s), (x - 290 * s, y + 40 * s)], mix(c, INK, .4)); rrect(im, x - 300 * s, y - 210 * s, x - 190 * s, y - 70 * s, 4, WHITE); [rrect(im, x - (290 - 26 * j) * s, y - 190 * s, x - (274 - 26 * j) * s, y - 168 * s, 2, (70, 120, 160)) for j in range(4)]; rrect(im, x - 262 * s, y - 262 * s, x - 226 * s, y - 210 * s, 3, ORANGE)
    CS_ = [YELLOW, GREEN, ORANGE, CYAN, (200, 120, 70)]
    for k in range(int(n)): a, b = k % 5, k // 5; rrect(im, x + (-170 + 88 * a) * s, y - (122 + 54 * b) * s, x + (-88 + 88 * a) * s, y - (72 + 54 * b) * s, 3, CS_[(k * 2 + b) % 5]); [line(im, (x + (-156 + 88 * a + 18 * j) * s, y - (116 + 54 * b) * s), (x + (-156 + 88 * a + 18 * j) * s, y - (78 + 54 * b) * s), mix(CS_[(k * 2 + b) % 5], INK, .22), 4 * s) for j in range(4)]
def silo(im, x, y, s=1.0, q=1.0):
    c = (196, 204, 214); rrect(im, x - 74 * s, y - 270 * s, x + 74 * s, y, 4, c); poly(im, [(x - 84 * s, y - 266 * s), (x, y - 336 * s), (x + 84 * s, y - 266 * s)], mix(c, INK, .25)); [line(im, (x - 74 * s, y - k * s), (x + 74 * s, y - k * s), mix(c, INK, .16), 4 * s) for k in range(30, 270, 40)]; rrect(im, x - 22 * s, y - 240 * s, x + 22 * s, y - 24 * s, 8 * s, (60, 48, 50)); rrect(im, x - 22 * s, y - 24 * s - 216 * s * clamp(q), x + 22 * s, y - 24 * s, 6 * s, OVO) if q > .03 else None
def tratorz(im, x, y, s=1.0, t=0.0, d=1, c=(60, 150, 90)):
    b = 2 * math.sin(t * 16) * s; f = lambda a, z: (x + d * a * s, y + z * s + b); poly(im, [f(-60, -70), f(-50, -190), f(40, -190), f(56, -70)], c); poly(im, [f(-38, -96), f(-32, -174), f(26, -174), f(36, -96)], (180, 220, 236)); poly(im, [f(40, -128), f(150, -118), f(150, -50), f(-60, -50), f(-60, -80), f(40, -80)], c); line(im, f(112, -120), f(112, -176), INK, 9 * s); poly(im, [f(-60, -196), f(54, -196), f(46, -186), f(-54, -186)], mix(c, INK, .3))
    for a, r in ((-36, 62), (122, 38)): p = (x + d * a * s, y - r * s); circ(im, p, r * s, (36, 30, 36)); circ(im, p, r * .55 * s, YELLOW); [line(im, p, (p[0] + r * .5 * s * math.cos(t * 3 * d + k * 2.1), p[1] + r * .5 * s * math.sin(t * 3 * d + k * 2.1)), mix(YELLOW, INK, .35), 5 * s) for k in range(3)]
    for k in range(3): q = (t * .8 + k / 3) % 1; layer(im, .5 * (1 - q), lambda v: circ(v, (x + d * (112 - 50 * q) * s, y - (182 + 70 * q) * s), (9 + 14 * q) * s, (180, 170, 176)))
def trouxap(im, x, y, s=1.0, c=(196, 96, 84)): circ(im, (x, y), 34 * s, c); poly(im, [(x - 12 * s, y - 28 * s), (x + 12 * s, y - 28 * s), (x + 26 * s, y - 56 * s), (x, y - 40 * s), (x - 26 * s, y - 56 * s)], mix(c, WHITE, .2)); [circ(im, (x + a * s, y + b * s), 5 * s, mix(c, WHITE, .5)) for a, b in ((-14, -6), (8, 8), (14, -12), (-6, 16))]
def retir(im, x, y, s=1.0, t=0.0, d=1, anda=True):
    """família de retirantes caminhando (pés em y)"""
    a = 'anda' if anda else 'pe'
    for k, (q, z, dx) in enumerate((('rt1', 1.0, 170), ('rt2', .96, 0), ('rt3', .66, -130), ('rt4', .98, -290))): X = x + d * dx * s; fg(im, X, y, s * z, q, a, d, t + k * .7, 'triste'); trouxap(im, X - d * 2 * s, y - 304 * s * z, s * .8, ((196, 96, 84), (84, 130, 150))[k % 2]) if q in ('rt2',) else None
    line(im, (x + d * 220 * s, y - 196 * s), (x + d * 100 * s, y - 250 * s), BROWN, 8 * s); trouxap(im, x + d * 92 * s, y - 232 * s, s * .8, (110, 140, 96))
def cercaz(im, x0, x1, y, h=190, c=(120, 84, 60), st=120): [line(im, (x0, y - h * z), (x1, y - h * z), (190, 190, 196), 5) for z in (.28, .55, .82)]; [rrect(im, x - 10, y - h, x + 10, y + 12, 3, c) for x in range(int(x0), int(x1) + 1, st)]; [line(im, (x - 7, y - h * z - 8), (x + 7, y - h * z + 8), (190, 190, 196), 4) for z in (.28, .55, .82) for x in range(int(x0) + 30, int(x1), 40)]
@lru_cache(3)
def _chao(y, c=(196, 134, 82)):
    h = H - y; v = np.zeros((h, W, 3), np.uint8); v[:] = c; r = np.random.RandomState(8); ys = [0]
    while ys[-1] < h: ys.append(ys[-1] + 26 + len(ys) * 15)
    G_ = [[(x * 1.0 + r.uniform(-.3, .3) * st, yy + r.uniform(-.3, .3) * (20 + 9 * j) * (j > 0)) for x in np.arange(-st, W + 2 * st, st)] for j, yy in enumerate(ys) for st in (74 + 26 * j,)]
    d = mix(c, INK, .42)
    for j in range(len(G_)): pline(v, G_[j], d, 2 + j * .7)
    for j in range(len(G_) - 1):
        for p in G_[j]: q = min(G_[j + 1], key=lambda k: abs(k[0] - p[0])); line(v, p, q, d, 2 + j * .7)
    return v
def chaos(im, y): im[int(y):] = _chao(int(y))
def seco(im, t=0.0, y=720): im[:] = grad((248, 170, 84), (252, 214, 130)); sun(im, 1660, 330, 70, t, (255, 240, 190)); poly(im, [(0, y - 40), (260, y - 190), (420, y - 190), (640, y - 60), (980, y - 90), (1180, y - 210), (1330, y - 210), (1600, y - 60), (W, y - 110), (W, y + 20), (0, y + 20)], (212, 132, 78)); chaos(im, y)
AR5 = [('AMAZÔNIA', (72, 176, 104)), ('NORDESTE AÇUCAREIRO', ORANGE), ('SERTÃO NORDESTINO', YELLOW), ('CENTRO-OESTE', (196, 120, 214)), ('EXTREMO SUL', CYAN)]
@lru_cache(4)
def _br5(cx, cy, k):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array([bpt(a[1], a[0], cx, cy, k) for a in BR]) * SF).astype(np.int32)], 255, AA, SH)
    (x0, y0), (x1, y1) = bpt(0, -60, cx, cy, k), bpt(-10, -50, cx, cy, k); lo = -60 + (np.arange(W)[None, :] - x0) * 10 / (x1 - x0); la = 0 - (np.arange(H)[:, None] - y0) * 10 / (y1 - y0); lo, la = np.broadcast_to(lo, (H, W)), np.broadcast_to(la, (H, W))
    z = np.full((H, W), 3); z[(la > -9.5 - (lo + 60) * .02) & (lo < -47)] = 0; z[(la > -13.8) & (lo < -59.8)] = 0; z[(lo >= -47) & (la > -15)] = 2; z[(la > -13.8) & (la < -5) & (lo > -37.0 - np.clip(-9 - la, 0, 9) * .55)] = 1; z[(la < -22.3) & (lo > -54.7)] = 4; z[(la < -20.2) & (lo > -52.4 + (la + 22.3) * .5) & (lo < -47.3)] = 4; z[la < -27] = 4; return m, z
def br5(im, cx, cy, k, on=(1, 1, 1, 1, 1)):
    m, z = _br5(cx, cy, k); a = (m / 255.)[..., None]; c = np.zeros((H, W, 3), np.float32)
    for j, (_, cc) in enumerate(AR5): c[z == j] = mix((96, 84, 90), cc, on[j])
    im[:] = (im * (1 - a) + c * a).astype(np.uint8); poly(im, [bpt(b[1], b[0], cx, cy, k) for b in BR[::2]], WHITE, 3)
def mapaf(im, x, y, w, h, c=RED, tit='MAPA DA FOME'):
    rrect(im, x - w / 2 + 10, y - h / 2 + 14, x + w / 2 + 10, y + h / 2 + 14, 10, (18, 10, 16)); rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 10, (246, 236, 214)); [rrect(im, x - w / 2 + w * k / 4, y - h / 2, x - w / 2 + w * (k + 1) / 4, y + h / 2, 0, (236, 224, 198)) for k in (1, 3)]; rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 10, c, 8); T(im, tit, x, y - h / 2 + 56, 64, c, 'anton'); T(im, 'ONU', x + w / 2 - 60, y + h / 2 - 38, 36, (120, 100, 90), 'bold')
def cesta(im, x, y, s=1.0, q=1.0):
    """caixa de doação com alimentos"""
    it = [lambda: saco(im, x - 66 * s, y - 96 * s, .62 * s), lambda: (rrect(im, x + 4 * s, y - 220 * s, x + 54 * s, y - 80 * s, 8 * s, OVO), rrect(im, x + 16 * s, y - 250 * s, x + 42 * s, y - 216 * s, 4 * s, RED)), lambda: (rrect(im, x + 62 * s, y - 180 * s, x + 122 * s, y - 80 * s, 6 * s, (200, 206, 214)), rrect(im, x + 62 * s, y - 156 * s, x + 122 * s, y - 110 * s, 0, RED)), lambda: [circ(im, (x + a * s, y - 104 * s), 22 * s, c) for a, c in ((-122, TOM), (-10, ABOB))]]
    [fn() for k, fn in enumerate(it) if q > (k + .5) / 4]; rrect(im, x - 160 * s, y - 100 * s, x + 160 * s, y, 5, (188, 132, 78)); rrect(im, x - 160 * s, y - 100 * s, x + 160 * s, y - 78 * s, 3, (160, 108, 62)); circ(im, (x, y - 42 * s), 25 * s, WHITE); coracao(im, x, y - 42 * s, .16 * s, RED)
def coracao(im, x, y, s, c=RED): p = [(x + 16 * 6 * s * math.sin(a) ** 3, y - 6 * s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 6.28, 40)]; poly(im, p, c)
def bandej(im, x, y, s=1.0):
    rrect(im, x - 210 * s, y - 130 * s, x + 210 * s, y + 130 * s, 26 * s, (110, 170, 210)); rrect(im, x - 210 * s, y - 130 * s, x + 210 * s, y + 130 * s, 26 * s, (70, 124, 166), 6 * s); [rrect(im, x + a * s, y + b * s, x + c * s, y + d * s, 16 * s, (150, 200, 230)) for a, b, c, d in ((-192, -112, -8, 112), (8, -112, 192, -8), (8, 8, 94, 112), (106, 8, 192, 112))]
    [_porc(im, x + a * s - 88 * z * s * math.cos(math.radians(-90 + 60 * k)), y + b * s - 88 * z * s * math.sin(math.radians(-90 + 60 * k)), z * s, k, 1) for a, b, k, z in ((-100, -54, 0, .95), (-100, 54, 1, .95), (100, -60, 2, .85), (51, 60, 3, .72))]; circ(im, (x + 149 * s, y + 62 * s), 30 * s, RED); line(im, (x + 149 * s, y + 36 * s), (x + 156 * s, y + 20 * s), BROWN, 6 * s)
def bldg(im, x, y, s=1.0, tx='ESCOLA', c=(238, 196, 110), hosp=False):
    rrect(im, x - 190 * s, y - 210 * s, x + 190 * s, y, 4, c); rrect(im, x - 204 * s, y - 226 * s, x + 204 * s, y - 200 * s, 4, mix(c, INK, .35)); [(rrect(im, x + (a - 26) * s, y + (b - 24) * s, x + (a + 26) * s, y + (b + 24) * s, 3, (120, 180, 210))) for a in (-136, -72, 72, 136) for b in (-66,)]; rrect(im, x - 32 * s, y - 96 * s, x + 32 * s, y, 3, (110, 62, 46)); rrect(im, x - 150 * s, y - 188 * s, x + 150 * s, y - 118 * s, 6, WHITE); T(im, tx, x + (18 * s if hosp else 0), y - 154 * s, int(54 * s), RED if hosp else (50, 80, 130), 'anton')
    if hosp: [rrect(im, x - 128 * s - a * s, y - 153 * s - b * s, x - 128 * s + a * s, y - 153 * s + b * s, 1, RED) for a, b in ((18, 6), (6, 18))]
def enxofe(im, x, y, s, u): fg(im, x, y, s, 'agr', 'enxada', 1, u)
def horta(im, x, y, n=5, s=1.0, t=0.0): [(ell(im, (x + 74 * k * s, y), 40 * s, 12 * s, (110, 70, 48)), [ell(im, (x + (74 * k + 17 * math.cos(a)) * s, y - 16 * s + 10 * math.sin(a) * s), 19 * s, 11 * s, mix(FOLHA, LEAF, .5 * (j % 2)), math.degrees(a)) for j, a in enumerate(np.linspace(math.pi, 2 * math.pi, 5))]) for k in range(n)]
def quad100(im, x, y, w, q, c, base=(96, 78, 84)):
    """100 quadrinhos; os q primeiros acesos"""
    z = w / 10
    for k in range(100): a, b = x + z * (k % 10), y + z * (k // 10); rrect(im, a + 3, b + 3, a + z - 3, b + z - 3, 5, c if k < q else base)
def riscaz(im, x0, x1, y, q, c=RED, th=12): line(im, (x0, y + 6), (lerp(x0, x1, q), y - 6), c, th) if q > .02 else None
