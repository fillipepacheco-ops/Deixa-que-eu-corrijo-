# Desenhos de "Matança" (PAS 2): árvore com rosto (arv, 9 espécies), floresta (matav, 4 climas), clareira com tocos (clar), anéis do tronco que acendem (aneis6), móveis de madeira (mov: poltrona armario porta mesa cadeira tamborete balcao),
# árvore que vira móvel (vira), motosserra (serra_m), placa de nome (plaq), chamada em cartões (chamada), retrato de família (retfam), dicionário aberto (dicab), palco de cantoria (palcoc), cantador de violão (cantad), Mata Atlântica e Amazônia no mapa (mapamz), folha com clorofila (folhac).
# Uso: from base import *; from mata_viva import *. Servem para Lei 10.639, O último tamoio, Dos canibais e textos de ecologia, biomas e música.
from base import *
import engine as _E
MAD = (164, 104, 60); MADC = (206, 150, 96); MADE = (104, 62, 38); PLACA = (6, 26, 24); CREME = (250, 240, 214)
def placa(im, s, x, y, size, c, u, at, maxw=1500):
    """título com placa escura, para ler sobre qualquer cenário"""
    q = P(u, at)
    if q <= .02: return
    sp = txt(s, 'anton', size, c); k = min(1, (maxw - 60) / sp.shape[1]); w = sp.shape[1] * k + 64; layer(im, q * .88, lambda v: rrect(v, x - w / 2, y - size * .68, x + w / 2, y + size * .68, 22, PLACA)); pop(im, s, x, y, size, c, u, at, maxw=maxw - 60)
def risca(im, x0, x1, y, q, c=RED, th=13): line(im, (x0, y + 8), (lerp(x0, x1, q), lerp(y + 8, y - 8, q)), c, th) if q > .02 else None
# ---------- cenários ----------
CEUS = (((120, 196, 206), (238, 240, 196)), ((92, 50, 96), (250, 150, 84)), ((10, 22, 50), (32, 84, 92)), ((94, 84, 92), (214, 160, 124)))
@lru_cache(8)
def _mata(k):
    im = np.array(grad(*CEUS[k])); r = np.random.RandomState(21); esc = (0, .25, .55, .2)[k]; f = lambda c: mix(c, (18, 16, 44), esc)
    circ(im, (1480, 220), 82, ((255, 248, 206), (255, 206, 120), (240, 240, 222), (240, 190, 150))[k])
    if k == 2: [circ(im, (r.uniform(0, W), r.uniform(0, 420)), r.uniform(1, 3), (220, 230, 240)) for _ in range(80)]
    for y, c, h, s, n in ((640, (96, 164, 126), 240, .7, 17), (700, (54, 130, 88), 330, .95, 12), (760, (28, 94, 62), 420, 1.25, 8)):
        [_E.gigante(im, W * (j + .5 + r.uniform(-.3, .3)) / n, y, h * r.uniform(.75, 1.12), s, f(mix(c, (130, 180, 80), r.uniform(0, .28))), f(mix(c, (50, 34, 30), .6))) for j in range(n)]; rrect(im, 0, y - 10, W, H, 0, f(mix(c, INK, .15)))
    im[760:] = np.repeat((np.array(f((58, 104, 58))) * (1 - np.linspace(0, 1, H - 760)[:, None, None]) + np.array(f((30, 52, 40))) * np.linspace(0, 1, H - 760)[:, None, None]).astype(np.uint8), W, 1)
    [ell(im, (r.uniform(0, W), r.uniform(790, H)), r.uniform(14, 34), r.uniform(4, 9), f(mix((96, 150, 70), (170, 120, 60), r.rand())), r.uniform(-30, 30)) for _ in range(90)]
    return im
def matav(im, t=0.0, k=0, bichos=True):
    """floresta: 0 dia, 1 fim de tarde, 2 noite, 3 fumaça"""
    im[:] = _mata(k)
    if k in (0, 1) and bichos: [_E.ave(im, (t * 55 + 430 * j) % (W + 240) - 120, 130 + 46 * (j % 3), .6, t + j, (40, 60, 60)) for j in range(4)]
    if k == 2: [circ(im, ((197 * j) % W + 30 * math.sin(t * .8 + j), 520 + (83 * j) % 260 + 14 * math.sin(t + 2 * j)), 4 + 2 * math.sin(t * 3 + j), (230, 240, 130)) for j in range(18)]
    [ell(im, ((271 * j + 34 * t) % (W + 80) - 40, (120 * j + 62 * t) % 860), 13, 6, mix((150, 200, 90), ORANGE, (j % 3) / 3), t * 60 + j * 50) for j in range(9)]
def tocog(im, x, y, s=1.0, c=MAD):
    """toco grande, com anéis"""
    poly(im, [(x - 84 * s, y + 8 * s), (x - 56 * s, y - 30 * s), (x - 54 * s, y - 96 * s), (x + 54 * s, y - 96 * s), (x + 56 * s, y - 30 * s), (x + 84 * s, y + 8 * s)], mix(c, INK, .35)); ell(im, (x, y - 96 * s), 54 * s, 20 * s, mix(c, INK, .2)); [ell(im, (x, y - 96 * s), a * s, b * s, mix(MADC, WHITE, .1 if j % 2 else .3)) for j, (a, b) in enumerate(((47, 16), (35, 12), (24, 8), (12, 4)))]
@lru_cache(3)
def _clar(k):
    im = np.array(grad(*((((150, 118, 104), (240, 186, 130)), ((34, 30, 56), (120, 74, 76)))[k]))); r = np.random.RandomState(4); circ(im, (420, 230), 84, ((250, 210, 150), (230, 220, 200))[k]); g = (((150, 104, 70), (92, 60, 44)), ((78, 56, 58), (38, 28, 38)))[k]
    [_E.gigante(im, 1980 - 62 * j, 620, 190 * r.uniform(.8, 1.1), .6, mix((58, 112, 78), (40, 30, 50), .5 * k)) for j in range(8)]
    z = np.linspace(0, 1, H - 610)[:, None, None]; im[610:] = np.repeat((np.array(g[0]) * (1 - z) + np.array(g[1]) * z).astype(np.uint8), W, 1)
    for y in range(660, 1100, 26):
        if r.rand() < .85: x = r.uniform(60, 1860); tocog(im, x, y, .28 + (y - 640) / 640, mix(MAD, (60, 40, 60), .4 * k))
    return im
def fumo(im, x, y, s, t, c=(150, 130, 126)): [layer(im, .34 * (1 - q), lambda v, q=q, j=j: circ(v, (x + 70 * s * q + 14 * math.sin(j * 2 + t), y - 230 * s * q), (18 + 52 * q) * s, c)) for j in range(5) for q in ((t * .2 + j / 5) % 1,)]
def clar(im, t=0.0, k=0): im[:] = _clar(k); fumo(im, 1500, 620, 1.3, t); fumo(im, 260, 660, .8, t + 2)
# ---------- árvore com rosto ----------
ESP = {'cedro': ((62, 138, 84), (150, 92, 62)), 'jacaranda': ((132, 96, 190), (96, 66, 60)), 'sucupira': ((156, 110, 196), (122, 94, 74)), 'ipe': ((246, 200, 56), (120, 88, 66)), 'jatoba': ((44, 122, 72), (134, 100, 76)), 'paubrasil': ((70, 146, 70), (176, 72, 56)), 'mogno': ((40, 110, 74), (128, 62, 46)), 'juazeiro': ((98, 158, 72), (112, 92, 76)), 'andiroba': ((34, 128, 98), (110, 82, 66))}
def rosto(im, x, y, s, mood, t, c):
    esc = mix(c, INK, .72); bl = (t + x * .01) % 3.7 < .13
    for e in (-1, 1):
        q = (x + e * 21 * s, y)
        if bl or mood == 'dorme': arc(im, q, 11 * s, 6 * s, 10, 170, esc, 5 * s)
        else: ell(im, q, 12 * s, 14 * s, WHITE); circ(im, (q[0] + (3 if mood == 'olha' else 0) * s, q[1] + (3 if mood == 'triste' else 1) * s), 7 * s, INK)
        a, b = {'triste': (6, -7), 'medo': (4, -9), 'raiva': (-9, 5)}.get(mood, (-2, -4)); line(im, (q[0] - 12 * s, q[1] - (20 + (b if e > 0 else a) * -1) * s), (q[0] + 12 * s, q[1] - (20 + (a if e > 0 else b) * -1) * s), esc, 5 * s)
    if mood in ('triste', 'medo'): arc(im, (x, y + 42 * s), 15 * s, 10 * s, 190, 350, esc, 6 * s)
    elif mood == 'fala': ell(im, (x, y + 34 * s), 12 * s, (5 + 8 * abs(math.sin(t * 8))) * s, esc)
    elif mood == 'raiva': line(im, (x - 13 * s, y + 35 * s), (x + 13 * s, y + 35 * s), esc, 6 * s)
    elif mood != 'dorme': arc(im, (x, y + 25 * s), 17 * s, 12 * s, 15, 165, esc, 6 * s)
    if mood == 'triste': q = (t * .55) % 1; gota_x = x - 21 * s; ell(im, (gota_x, y + (18 + 60 * q) * s), 5 * s, 8 * s, (150, 214, 240)) if q < .9 else None
def arv(im, x, y, s=1.0, k='cedro', mood='riso', t=0.0, h=1.0, braco=None, corte=0.0):
    """árvore com rosto; pés em y, cerca de 430*s de altura. mood: riso triste medo raiva fala dorme olha; corte = inclinação ao cair (0 a 1)"""
    cp, tr = ESP[k]; sw = 7 * math.sin(t * 1.3 + x * .01); H_ = 250 * h; ang = 84 * corte; R_ = lambda p: xf(p, x, y - 26 * s * (corte > .01), s, ang); ds = mix(tr, INK, .3)
    poly(im, xf([(-86, 6), (-44, -36), (44, -36), (86, 6)], x, y, s, 0), ds); poly(im, R_([(-46, -20), (-38, -H_), (38, -H_), (46, -20)]), tr); poly(im, R_([(14, -20), (16, -H_), (38, -H_), (46, -20)]), ds)
    [line(im, *R_([(a, -H_ * b), (a + 3, -H_ * b - 34)]), ds, 4 * s) for a, b in ((-26, .1), (-10, .28), (-30, .66), (4, .8), (-20, .88))]
    for e in (-1, 1):
        up = {'ceu': -86, 'abre': -20, 'boca': 0}.get(braco, 24); q = R_([(e * 34, -H_ * .74), (e * 92, -H_ * .74 + (up * .2 + 4 * math.sin(t * 2 + e))), (e * 132, -H_ * .74 + up - 20)]); pline(im, q, tr, 17 * s); [circ(im, (q[-1][0] + a * s, q[-1][1] + b * s), 17 * s, mix(cp, WHITE, .1 * (j % 2))) for j, (a, b) in enumerate(((0, -8), (-15, 5), (15, 4)))]
    r = np.random.RandomState(7); base = ((-104, 14, 66), (104, 16, 64), (-60, -50, 78), (62, -54, 80), (0, -92, 86), (0, -8, 78)); [circ(im, R_([(a + sw * .6, -H_ + b - 24)])[0], (z + 5) * s, mix(cp, INK, .3)) for a, b, z in base]; [circ(im, R_([(a + sw * .6, -H_ + b - 30)])[0], z * s, mix(cp, WHITE, .10 if b < -40 else 0) if a >= 0 else mix(cp, INK, .08)) for a, b, z in base]
    for j in range(26): a, d = r.uniform(0, 6.28), math.sqrt(r.rand()); p = R_([(128 * d * math.cos(a) + sw * .6, -H_ - 56 + 92 * d * math.sin(a))])[0]; circ(im, p, r.uniform(5, 10) * s, mix(cp, WHITE, .32) if j % 3 else mix(cp, INK, .22))
    f = R_([(0, -H_ * .52)])[0]; rosto(im, f[0], f[1], s * 1.12, mood, t, tr) if corte < .25 else None
def arvs(im, xs, y, s, mood='riso', t=0.0, ks=('cedro', 'jacaranda', 'ipe', 'jatoba', 'paubrasil', 'mogno'), braco=None): [arv(im, x, y + 10 * (j % 2), s, ks[j % len(ks)], mood, t + j * .7, 1.0, braco) for j, x in enumerate(xs)]
# ---------- anéis ----------
ANC = [GREEN, ORANGE, LILAC, CYAN, YELLOW, RED]
def aneis6(im, x, y, r, n, t=0.0, novo=1.0, num=True):
    """tronco cortado com seis anéis; n acesos (o último com progresso novo). O anel 1 é o de dentro."""
    g = np.random.RandomState(3); pt = [(x + (r * 1.13 + g.uniform(-6, 7)) * math.cos(a), y + (r * 1.13 + g.uniform(-6, 7)) * math.sin(a)) for a in np.linspace(0, 6.28, 60)[:-1]]; poly(im, [(a + 10, b + 14) for a, b in pt], (8, 14, 18)); poly(im, pt, MADE)
    for j in range(6, 0, -1):
        q = 1.0 if j < n else novo if j == n else 0.0; z = r * (.16 + .84 * j / 6); circ(im, (x, y), z, mix(mix(MADC, MAD, .3 * (j % 2)), ANC[j - 1], .82 * q)); circ(im, (x, y), z, MADE, 4)
    circ(im, (x, y), r * .16, mix(MADC, WHITE, .3)); [line(im, (x + r * .2 * math.cos(a), y + r * .2 * math.sin(a)), (x + r * b * math.cos(a), y + r * b * math.sin(a)), MADE, 4) for a, b in ((.5, .8), (2.6, .62), (4.4, .9))]
    if num:
        for j in range(1, 7):
            if j <= n: T(im, str(j), x + r * (.16 + .84 * (j - .5) / 6) * math.cos(-.75), y + r * (.16 + .84 * (j - .5) / 6) * math.sin(-.75), int(r * .115), INK, 'anton', novo if j == n else 1)
# ---------- móveis ----------
def veio(im, x0, y0, x1, y1, c=MAD, n=4): rrect(im, x0, y0, x1, y1, 5, c); [pline(im, [(lerp(x0, x1, k / 12), lerp(y0, y1, (j + .5) / n) + (y1 - y0) * .05 * math.sin(k * .8 + j * 2)) for k in range(1, 12)], mix(c, INK, .2), 3) for j in range(n)]
def mov(im, x, y, s=1.0, k='mesa', c=MAD, t=0.0, cara=False, mood='triste'):
    """móvel de madeira (chão em y)"""
    R = lambda a, b, d, e, cc=c, n=2: veio(im, x + a * s, y - b * s, x + d * s, y - e * s, cc, n); dk = mix(c, INK, .3); fy = 120
    if k == 'mesa': [R(a - 13, 150, a + 13, 0, dk, 1) for a in (-150, 150)]; R(-190, 182, 190, 146, c, 2); fy = 90
    elif k == 'cadeira': R(-66, 280, -44, 0, dk, 1); R(44, 280, 66, 0, dk, 1); R(-66, 282, 66, 238); R(-66, 214, 66, 178); R(-80, 136, 80, 108); [R(a - 11, 108, a + 11, 0, c, 1) for a in (-66, 66)]; fy = 200
    elif k == 'tamborete': [poly(im, xf([(a, -140), (a + 22 * (1 if a > 0 else -1), -140), (a + 40 * (1 if a > 0 else -1), 0), (a + 18 * (1 if a > 0 else -1), 0)], x, y, s, 0), dk) for a in (-44, 44)]; line(im, (x - 60 * s, y - 60 * s), (x + 60 * s, y - 60 * s), dk, 14 * s); ell(im, (x, y - 146 * s), 88 * s, 24 * s, dk); ell(im, (x, y - 154 * s), 88 * s, 24 * s, c); ell(im, (x, y - 154 * s), 54 * s, 14 * s, mix(c, WHITE, .14)); fy = 80
    elif k == 'armario': R(-130, 380, 130, 0, dk, 1); R(-120, 366, -4, 24, c, 3); R(4, 366, 120, 24, c, 3); [circ(im, (x + e * 18 * s, y - 196 * s), 9 * s, GOLD) for e in (-1, 1)]; [R(a - 12, 12, a + 12, 0, dk, 1) for a in (-110, 110)]; fy = 280
    elif k == 'porta': R(-104, 380, 104, 0, dk, 1); R(-88, 364, 88, 0, c, 4); [rrect(im, x - 60 * s, y - b * s, x + 60 * s, y - (b - 130) * s, 6, dk, 5) for b in (340, 180)]; circ(im, (x + 68 * s, y - 180 * s), 12 * s, GOLD); fy = 276
    elif k == 'poltrona': rrect(im, x - 120 * s, y - 290 * s, x + 120 * s, y - 60 * s, 40 * s, (150, 60, 62)); [rrect(im, x + e * 128 * s - 34 * s, y - 190 * s, x + e * 128 * s + 34 * s, y - 30 * s, 24 * s, dk) for e in (-1, 1)]; [rrect(im, x + e * 128 * s - 26 * s, y - 184 * s, x + e * 128 * s + 26 * s, y - 156 * s, 14 * s, c) for e in (-1, 1)]; rrect(im, x - 98 * s, y - 130 * s, x + 98 * s, y - 50 * s, 20 * s, (182, 84, 80)); [R(a - 12, 34, a + 12, 0, c, 1) for a in (-110, 110)]; fy = 220
    elif k == 'balcao': R(-230, 210, 230, 176, c, 1); R(-210, 176, 210, 0, dk, 1); [R(a, 160, a + 124, 16, c, 3) for a in (-198, -62, 74)]; [(rrect(im, x + a * s - 12 * s, y - 262 * s, x + a * s + 12 * s, y - 210 * s, 5, cc), rrect(im, x + a * s - 5 * s, y - 286 * s, x + a * s + 5 * s, y - 258 * s, 3, cc)) for a, cc in ((-150, (90, 170, 120)), (-108, (190, 120, 60)), (150, (110, 160, 190)))]; fy = 90
    if cara: rosto(im, x, y - fy * s, s * .8, mood, t, c)
def vira(im, x, y, s, q, k='mesa', esp='cedro', t=0.0, mood='triste'):
    """árvore que vira móvel: q 0 árvore, 1 móvel"""
    if q < .5: arv(im, x, y, s, esp, 'medo' if q > .05 else mood, t, 1 - .2 * q)
    else: mov(im, x, y, s * 1.15 * back(ramp(q, .5, .5)), k, ESP[esp][1], t)
    if .2 < q < .95: g = np.random.RandomState(int(t * 14)); [circ(im, (x + g.uniform(-150, 150) * s, y - g.uniform(0, 330) * s), g.uniform(16, 46) * s * math.sin(math.pi * (q - .2) / .75), mix((236, 208, 160), MADC, g.rand())) for _ in range(20)]
def serra_m(im, x, y, s=1.0, t=0.0, a=0, on=1):
    """motosserra apontada para a esquerda"""
    x += on * 3 * math.sin(t * 60); f = lambda p: xf(p, x, y, s, a); poly(im, f([(-250, -20), (-40, -24), (-40, 24), (-250, 20), (-270, 0)]), SILVER); [poly(im, f([(-262 + 22 * k + (t * 120 * on) % 22, e * 20), (-250 + 22 * k + (t * 120 * on) % 22, e * 32), (-244 + 22 * k + (t * 120 * on) % 22, e * 20)]), GREY) for k in range(10) for e in (-1, 1)]
    poly(im, f([(-50, -54), (110, -54), (120, 46), (-50, 46)]), (232, 104, 40)); poly(im, f([(-20, -34), (60, -34), (60, 10), (-20, 10)]), (60, 60, 70)); pline(im, f([(-60, 20), (-66, -88), (10, -100), (40, -54)]), INK, 17 * s); pline(im, f([(110, -40), (176, -30), (176, 36), (110, 40)]), INK, 19 * s)
def plaq(im, s, x, y, c=CREME, q=1.0, w=250, h=78, z=44, tc=(70, 40, 26), risc=0.0):
    """placa de madeira com nome"""
    if q <= .02: return
    layer(im, min(1, q), lambda v: (rrect(v, x - w / 2 + 5, y - h / 2 + 7, x + w / 2 + 5, y + h / 2 + 7, 12, (8, 16, 18)), rrect(v, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 12, c), rrect(v, x - w / 2 + 6, y - h / 2 + 6, x + w / 2 - 6, y + h / 2 - 6, 8, mix(c, tc, .35), 3), T(v, s, x, y, z, tc, 'anton', maxw=int(w - 34)), risca(v, x - w / 2 + 20, x + w / 2 - 20, y, risc, RED, 9)))
NOMES = ['ANDIROBA', 'ANGICO', 'AROEIRA', 'BARAÚNA', 'CANELA', 'CEREJEIRA', 'COPAÍBA', 'GAMELEIRA', 'IMBUIA', 'IPÊ', 'JATOBÁ', 'JEQUITIBÁ', 'JUAZEIRO', 'MOGNO', 'PAU-BRASIL', 'PAU-FERRO', 'PEROBA', 'SUCUPIRA']
def chamada(im, u, at, y0=330, passo=.16, hl=(), sai=None, nomes=None):
    """nomes em placas, um a um (ordem alfabética, seis por linha)"""
    ns = nomes or NOMES[:17] + ['UMBUZEIRO']
    for k, n in enumerate(ns):
        x = 295 + 266 * (k % 6); y = y0 + 132 * (k // 6); q = back(ramp(u, at + passo * k, .35)); f = 0 if sai is None else ramp(u, sai + .1 * k, .5) * (n not in hl); plaq(im, n, x, y + 40 * f, YELLOW if n in hl else CREME, q * (1 - .82 * f), 246, 92, 42)
def retfam(im, x, y, w, h, fn, q=1.0, c=GOLD, a=0):
    """retrato de família na parede"""
    layer(im, q, lambda v: (rrect(v, x - w / 2 + 8, y - h / 2 + 12, x + w / 2 + 8, y + h / 2 + 12, 8, (10, 14, 24)), rrect(v, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 8, mix(c, INK, .2)), rrect(v, x - w / 2 + 12, y - h / 2 + 12, x + w / 2 - 12, y + h / 2 - 12, 4, c, 5), _dentro(v, x - w / 2 + 24, y - h / 2 + 24, x + w / 2 - 24, y + h / 2 - 24, fn)))
def _dentro(im, x0, y0, x1, y1, fn):
    b = np.array(grad((214, 226, 196), (150, 184, 140))); fn(b); X0, Y0, X1, Y1 = map(int, (x0, y0, x1, y1)); im[Y0:Y1, X0:X1] = b[Y0:Y1, X0:X1]
@lru_cache(2)
def _sala(): im = np.array(grad((112, 74, 70), (142, 98, 82))); [rrect(im, x, 0, x + 34, 730, 0, (120, 82, 76)) for x in range(20, W, 96)]; bgfill(im, (88, 54, 42), 730); [line(im, (0, y), (W, y), (72, 44, 36), 4) for y in (800, 880, 980)]; rrect(im, 0, 712, W, 736, 0, (166, 120, 88)); return im
def sala(im): im[:] = _sala()
def dicab(im, x, y, s=1.0, pal='JACARANDÁ', q=1.0, t=0.0, luz=0.0, tx=('árvore da Mata Atlântica;', 'madeira escura e nobre.')):
    """dicionário aberto com um verbete"""
    if luz > 0: [layer(im, .12 * luz, lambda v, z=z: circ(v, (x, y), (z + 8 * math.sin(t * 3)) * s, (255, 230, 150))) for z in (470, 390)]
    poly(im, xf([(-380, -196), (380, -196), (396, 214), (-396, 214)], x, y, s, 0), (120, 40, 48))
    for e in (-1, 1): poly(im, xf([(0, -176), (e * 180, -204), (e * 364, -190), (e * 372, 188), (e * 180, 176), (0, 202)], x, y, s, 0), CREME if e > 0 else mix(CREME, INK, .06)); [line(im, (x + (e * 190 - 140) * s, y + b * s), (x + (e * 190 + (140 if k % 4 else 60)) * s, y + b * s), (196, 184, 158), 6 * s) for k, b in enumerate(range(-140, 160, 30)) if e < 0 or b > 60]
    line(im, (x, y - 176 * s), (x, y + 202 * s), (176, 160, 134), 6 * s); layer(im, q, lambda v: (T(v, pal, x + 190 * s, y - 118 * s, int(58 * s), (150, 40, 48), 'anton', maxw=int(310 * s)), [T(v, l, x + 190 * s, y + (-52 + 40 * j) * s, int(22 * s), (60, 44, 40), 'med', maxw=int(290 * s)) for j, l in enumerate(tx)])) if pal else None
# ---------- música ----------
@lru_cache(1)
def _palcoc():
    im = np.array(grad((34, 20, 30), (92, 44, 40))); [rrect(im, x, 0, x + 60, 800, 0, (84, 32, 38)) for x in range(-20, W, 120)]; im[:] = cv2.GaussianBlur(im, (0, 0), 9); bgfill(im, (108, 66, 44), 800); bgfill(im, (150, 98, 62), 790, 808); [line(im, (960 + (x - 960) * .8, 808), (960 + (x - 960) * 1.4, H), (92, 54, 38), 5) for x in range(-600, 2600, 150)]; return im
def palcoc(im, t=0.0, xs=(960,)):
    """palco de cantoria: cortina, chão de tábua e luz quente"""
    im[:] = _palcoc(); [layer(im, .16, lambda v, x=x: poly(v, [(x - 40, 0), (x + 40, 0), (x + 250, 830), (x - 250, 830)], (255, 224, 150))) for x in xs]; [layer(im, .25, lambda v, x=x: ell(v, (x, 850), 260, 44, (255, 224, 150))) for x in xs]
def cantad(im, x, y, s=1.0, t=0.0, i=0, canta=False, vio=True):
    """cantador num banquinho, sem rosto definido (chapéu na sombra), com violão (chão em y)"""
    c = ((226, 214, 190), (86, 128, 150), (170, 74, 60), (120, 140, 84))[i % 4]; sk = SKINS[(1, 4, 2, 0)[i % 4]]; b = 4 * math.sin(t * 2.4 + i) * s; dk = mix(sk, INK, .14)
    mov(im, x, y, .95 * s, 'tamborete'); [pline(im, [(x + e * 24 * s, y - 160 * s), (x + e * 74 * s, y - 146 * s), (x + e * 70 * s, y - 12 * s)], (52, 56, 84), 36 * s) for e in (-1, 1)]; [ell(im, (x + e * 78 * s, y - 8 * s), 30 * s, 13 * s, (70, 44, 34)) for e in (-1, 1)]
    rrect(im, x - 58 * s, y - 334 * s + b, x + 58 * s, y - 150 * s, 34 * s, c); rrect(im, x - 15 * s, y - 356 * s + b, x + 15 * s, y - 320 * s + b, 6, dk); circ(im, (x, y - 388 * s + b), 42 * s, sk); hy = y - 388 * s + b
    if canta: ell(im, (x + 2 * s, hy + 20 * s), 10 * s, (4 + 9 * abs(math.sin(t * 5.3))) * s, (100, 34, 38))
    else: arc(im, (x, hy + 14 * s), 12 * s, 7 * s, 20, 160, INK, 4 * s)
    [circ(im, (x + e * 15 * s, hy + 2 * s), 4.5 * s, INK) for e in (-1, 1)]; ell(im, (x, hy - 22 * s), 78 * s, 15 * s, (206, 168, 104)); poly(im, [(x - 42 * s, hy - 24 * s), (x - 32 * s, hy - 68 * s), (x + 32 * s, hy - 68 * s), (x + 42 * s, hy - 24 * s)], (206, 168, 104)); line(im, (x - 41 * s, hy - 30 * s), (x + 41 * s, hy - 30 * s), (120, 60, 44), 10 * s)
    if vio: _E.violao(im, x - 6 * s, y - 208 * s, 1.0 * s, 62); z = 10 * math.sin(t * 9 + i); pline(im, [(x - 52 * s, y - 304 * s + b), (x - 96 * s, y - 230 * s), (x - 40 * s, y - (204 + z) * s)], c, 26 * s); circ(im, (x - 36 * s, y - (203 + z) * s), 15 * s, dk); pline(im, [(x + 52 * s, y - 304 * s + b), (x + 112 * s, y - 250 * s), (x + 118 * s, y - 280 * s)], c, 26 * s); circ(im, (x + 120 * s, y - 284 * s), 15 * s, dk)
    else: [pline(im, [(x + e * 52 * s, y - 304 * s + b), (x + e * 104 * s, y - 250 * s), (x + e * (124 + 6 * math.sin(t * 2)) * s, y - 316 * s)], c, 26 * s) or circ(im, (x + e * (124 + 6 * math.sin(t * 2)) * s, y - 322 * s), 15 * s, dk) for e in (-1, 1)]
    if canta: line(im, (x + 40 * s, y - 4 * s), (x + 30 * s, hy + 44 * s), (40, 40, 50), 8 * s); circ(im, (x + 26 * s, hy + 36 * s), 14 * s, SILVER)
# ---------- mapa ----------
MA = ((-5.2, -35.3), (-7.5, -34.8), (-9.8, -35.8), (-13, -38.5), (-16, -39), (-19, -39.7), (-22, -41), (-23.2, -43.5), (-24.2, -46.5), (-26, -48.6), (-28.6, -48.9), (-29.9, -50.3), (-28.3, -53), (-27.4, -54.4), (-25.6, -54.5), (-23.8, -54.2), (-22, -53.6), (-21, -50.8), (-20.2, -47.6), (-20.4, -45), (-18, -43), (-16, -41.2), (-13.6, -40.4), (-10.6, -37.4), (-7.6, -35.9), (-5.4, -35.8))
AMZ = ((4.4, -60.2), (2, -56), (2, -51), (-1, -47.6), (-2.6, -44.8), (-6, -46.8), (-9, -50), (-12, -53), (-13.4, -58), (-12.6, -61.6), (-10.4, -65.2), (-10, -70), (-7.4, -73.4), (-4.4, -70), (1, -69.4), (1.6, -66), (.8, -63.6), (4, -64))
def mapamz(im, cx, cy, k, ma=1.0, am=1.0, res=0.0, t=0.0):
    """Brasil com a Amazônia e a Mata Atlântica (contornos aproximados); res = quanto da Mata já virou só fragmentos"""
    _E.brasil(im, cx, cy, k, (58, 72, 92), (150, 170, 190)); ip = [_E.bpt(a[1], a[0], cx, cy, k) for a in _E.BR[::2]]
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(ip, np.int32)], 255)
    for pts, c, q in ((AMZ, (46, 152, 92), am), (MA, (240, 150, 60), ma)):
        if q <= .02: continue
        z = np.zeros((H, W), np.uint8); cv2.fillPoly(z, [np.array([_E.bpt(a, b, cx, cy, k) for a, b in pts], np.int32)], 255); z = cv2.bitwise_and(z, m)
        if c[0] == 240 and res > .01: g = _frag(); z2 = cv2.bitwise_and(z, g); im[z > 0] = (np.array(im[z > 0]) * (1 - q) + np.array(mix(c, (92, 74, 70), res)) * q).astype(np.uint8); im[z2 > 0] = c
        else: im[z > 0] = (np.array(im[z > 0]) * (1 - q) + np.array(c) * q).astype(np.uint8)
@lru_cache(1)
def _frag(): g = cv2.GaussianBlur(np.random.RandomState(8).rand(H // 7 + 1, W // 7 + 1).astype(np.float32), (0, 0), 1.3); g = cv2.resize(g, (W, H)); return ((g > np.quantile(g, .76)) * 255).astype(np.uint8)
def folhac(im, x, y, s=1.0, t=0.0, q=1.0):
    """folha grande, com clorofila (bolinhas verdes) e nervuras"""
    p = [(x + a * 330 * s, y - math.sin(math.pi * (a + 1) / 2) ** .8 * 150 * s) for a in np.linspace(-1, 1, 30)] + [(x + a * 330 * s, y + math.sin(math.pi * (a + 1) / 2) ** .8 * 150 * s) for a in np.linspace(1, -1, 30)]; poly(im, p, (64, 160, 84)); line(im, (x - 420 * s, y), (x + 320 * s, y), (150, 214, 120), 11 * s); [line(im, (x + a * s, y), (x + (a + 70) * s, y + e * 104 * s * (1 - abs(a) / 420)), (120, 196, 104), 6 * s) for a in range(-230, 230, 76) for e in (-1, 1)]
    g = np.random.RandomState(2); [circ(im, (x + g.uniform(-235, 235) * s, y + g.uniform(-74, 74) * s + 3 * math.sin(t * 3 + j)), 12 * s * q, (30, 112, 58) if j % 2 else (164, 232, 110)) for j in range(30)] if q > .05 else None
VINHO, VINHO2, PAPEL, TINTA, OURO = (132, 40, 52), (104, 30, 42), (246, 236, 208), (70, 36, 30), (232, 188, 84)
def dic(im, x, y, s, u=0.0, aberto=False, brilho=0.0):
    """dicionário"""
    if brilho > 0: layer(im, .3 * brilho, lambda v: circ(v, (x, y), (250 + 10 * math.sin(u * 4)) * s, (255, 226, 130)))
    if aberto: livro(im, x, y, 1.5 * s, VINHO); return
    rrect(im, x - 120 * s, y - 160 * s, x + 128 * s, y + 160 * s, 12 * s, mix(VINHO, INK, .3)); rrect(im, x - 100 * s, y - 146 * s, x + 122 * s, y + 150 * s, 6 * s, PAPEL); rrect(im, x - 128 * s, y - 160 * s, x + 110 * s, y + 160 * s, 12 * s, VINHO); rrect(im, x - 128 * s, y - 160 * s, x - 96 * s, y + 160 * s, 10 * s, VINHO2); rrect(im, x - 74 * s, y - 96 * s, x + 92 * s, y - 14 * s, 6 * s, OURO); T(im, 'DICIO-', x + 9 * s, y - 74 * s, int(36 * s), TINTA, 'anton'); T(im, 'NÁRIO', x + 9 * s, y - 36 * s, int(36 * s), TINTA, 'anton'); T(im, 'A-Z', x + 9 * s, y + 80 * s, int(60 * s), OURO, 'anton')
