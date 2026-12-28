# Desenhos de "A Queda" (PAS 2): circo original nosso. tenda (lona em 4 climas), fig (gente articulada de corpo inteiro: mestre, art, noiva, bobo, vulto, juiz, p0..p5; mãos e pés por cinemática, gira com rot),
# corda (corda bamba), abismo, tunel (esgoto), fios (marionete com cruzeta), platc (plateia de costas: celular, ingresso, palmas), platf (plateia de frente), cel (celular com tela), coment (comentário), ingr (ingresso),
# cartaz (moldura com lâmpadas), caixinha (caixinha de música), megaf, holof, ciclo3, seisi (seis ingressos de progresso), teclas (terça maior e menor).
# Uso: from base import *; from picadeiro import *. Regra: a artista nunca é retratada; as figuras usam máscara. Servem para obras sobre fama, internet, teatro, circo e julgamento.
from base import *
import engine as _E
VINHO, VINHO2, CREME, OURO, NOITE, ROXO = (150, 22, 48), (92, 12, 36), (246, 230, 198), (240, 186, 74), (18, 10, 34), (70, 34, 104)
PLACA = (16, 8, 28)
def placa(im, s, x, y, size, c, u, at, maxw=1500):
    q = P(u, at)
    if q <= .02: return
    sp = txt(s, 'anton', size, c); k = min(1, (maxw - 60) / sp.shape[1]); w = sp.shape[1] * k + 64; h = size * k * .72; layer(im, q * .88, lambda v: rrect(v, x - w / 2, y - h, x + w / 2, y + h, 22, PLACA)); pop(im, s, x, y, size, c, u, at, maxw=maxw - 60)
def pl(im, s, x, y, size, c, u, at, f='bold', maxw=1500):
    """linha menor com placa"""
    q = P(u, at)
    if q <= .02: return
    sp = txt(s, f, size, c); k = min(1, (maxw - 50) / sp.shape[1]); w = sp.shape[1] * k + 50; h = size * k * .8; layer(im, q * .86, lambda v: rrect(v, x - w / 2, y - h, x + w / 2, y + h, 16, PLACA)); T(im, s, x, y, size, c, f, q, maxw=maxw - 50)
# ---------- lona ----------
CLIMA = [((158, 26, 50), (232, 204, 166), (44, 10, 34)), ((74, 36, 120), (150, 116, 190), (16, 10, 40)), ((196, 92, 34), (244, 214, 150), (66, 24, 22)), ((112, 14, 34), (60, 12, 34), (24, 6, 18))]
@lru_cache(6)
def _tenda(k):
    a, b, f = CLIMA[k]; im = np.array(grad(f, mix(f, a, .5))); r = np.random.RandomState(4); n = 18
    for j in range(n):   # parede
        x0, x1 = j * W / n, (j + 1) * W / n; bgfill(im, mix(mix(a, b, j % 2), f, .62), 250, 640, x0, x1)
    for j in range(-6, 24):   # teto em leque
        c = mix(a, b, j % 2); p = lambda i: (960 + (i - 9) * 150, 262 + 40 * abs((i - 9) / 9) ** 2 * -1); poly(im, [(960 + (j - 9) * 10, -190), (960 + (j - 8) * 10, -190), p(j + 1), p(j)], mix(c, f, .34 + .1 * (j % 2)))
        x0, y0 = p(j); x1, y1 = p(j + 1); m = (x0 + x1) / 2; poly(im, [(x0, y0)] + [(lerp(x0, x1, q), (y0 + y1) / 2 + 54 * math.sin(math.pi * q)) for q in np.linspace(0, 1, 10)] + [(x1, y1)], mix(c, f, .16)); circ(im, (m, (y0 + y1) / 2 + 60), 8, mix(OURO, f, .15))
    for l in range(4):   # arquibancada
        y = 470 + l * 64; bgfill(im, mix(f, (0, 0, 0), .25 + .08 * l), y + 26, y + 90)
        for j in range(34): x = j * 60 + (30 if l % 2 else 0) + r.uniform(-8, 8); c = mix(f, (120, 90, 140), r.uniform(.12, .3)); circ(im, (x, y + 8), 19, c); rrect(im, x - 25, y + 26, x + 25, y + 74, 16, c)
    bgfill(im, mix(f, (0, 0, 0), .3), 730, H); ell(im, (960, 930), 1080, 226, mix(a, INK, .3)); 
    for j in range(60):
        t0, t1 = 2 * math.pi * j / 60, 2 * math.pi * (j + 1) / 60; poly(im, [(960 + 1080 * math.cos(t0), 930 + 226 * math.sin(t0)), (960 + 1080 * math.cos(t1), 930 + 226 * math.sin(t1)), (960 + 1000 * math.cos(t1), 930 + 200 * math.sin(t1)), (960 + 1000 * math.cos(t0), 930 + 200 * math.sin(t0))], mix(CREME if j % 2 else a, f, .25))
    ell(im, (960, 930), 1000, 200, mix((206, 150, 92), f, .32)); [ell(im, (960 + 900 * math.cos(q) * z, 930 + 170 * math.sin(q) * z), 26, 5, mix((206, 150, 92), f, .45)) for q, z in zip(r.uniform(0, 6.28, 70), r.uniform(.1, 1, 70))]
    return im
def holof(im, x, y, x2, y2, w=200, c=(255, 236, 180), a=.2): layer(im, a, lambda v: (poly(v, [(x - 16, y), (x + 16, y), (x2 + w, y2), (x2 - w, y2)], c), ell(v, (x2, y2), w, w * .2, c)))
def tenda(im, t=0.0, k=0, luz=(960,), flash=False):
    im[:] = _tenda(k)
    for j, x in enumerate(luz): X = x + 24 * math.sin(t * .7 + j); holof(im, 960 + (x - 960) * .35, 40, X, 880, 210)
    for j in range(14):   # celulares acesos na arquibancada
        q = .5 + .5 * math.sin(t * 2.2 + j * 2.3); x, y = 70 + (j * 397) % 1800, 482 + 64 * (j % 4); rrect(im, x - 7, y - 4, x + 7, y + 20, 3, mix(CLIMA[k][2], (190, 220, 255), q))
        if flash and (t * 1.7 + j * .37) % 1 < .07: layer(im, .7, lambda v: star4(v, x, y, 46))
def star4(im, x, y, r, c=WHITE): poly(im, [(x + (r if j % 2 == 0 else r * .2) * math.cos(j * math.pi / 4), y + (r if j % 2 == 0 else r * .2) * math.sin(j * math.pi / 4)) for j in range(8)], c)
@lru_cache(4)
def _escuro(k): a, b = (((14, 8, 30), (56, 18, 52)), ((10, 10, 30), (30, 40, 82)), ((40, 8, 26), (110, 20, 44)), ((22, 14, 44), (84, 44, 104)))[k]; im = np.array(grad(a, b)); r = np.random.RandomState(9); [circ(im, (r.uniform(0, W), r.uniform(0, 760)), r.uniform(1, 3), mix(b, OURO, r.uniform(.2, .6))) for _ in range(90)]; return im
def escuro(im, k=0): im[:] = _escuro(k)
# ---------- gente articulada ----------
def _ik(a, b, l1, l2, bend):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = max(1e-3, math.hypot(dx, dy)); m = min(d, (l1 + l2) * .999); b = (a[0] + dx / d * m, a[1] + dy / d * m); c = clamp((l1 * l1 + m * m - l2 * l2) / (2 * l1 * m), -1, 1); an = math.atan2(dy, dx) + bend * math.acos(c); return (a[0] + l1 * math.cos(an), a[1] + l1 * math.sin(an)), b
GT = {'mestre': dict(sk=(248, 240, 226), c=VINHO, pc=(236, 226, 206), sh=(24, 16, 26), lv=WHITE), 'art': dict(sk=(248, 240, 226), c=(126, 60, 190), pc=(126, 60, 190), sh=OURO, lv=OURO), 'noiva': dict(sk=(238, 232, 240), c=(240, 236, 246), pc=(240, 236, 246), sh=(200, 190, 210), lv=(238, 232, 240)),
      'bobo': dict(sk=(250, 248, 246), c=(242, 240, 244), pc=(30, 26, 38), sh=(30, 26, 38), lv=(250, 248, 246)), 'vulto': dict(sk=(44, 30, 62), c=(34, 22, 50), pc=(28, 18, 42), sh=(20, 12, 32), lv=(44, 30, 62)), 'juiz': dict(sk=SKINS[4], c=(34, 30, 46), pc=(34, 30, 46), sh=INK, lv=SKINS[4]),
      'p0': dict(sk=SKINS[0], c=(70, 170, 200), pc=(50, 60, 100), sh=WHITE, h='cacho'), 'p1': dict(sk=SKINS[3], c=(236, 110, 90), pc=(60, 70, 90), sh=(60, 40, 40), h='longo'), 'p2': dict(sk=SKINS[1], c=(120, 190, 110), pc=(70, 60, 90), sh=WHITE, h='curto'), 'p3': dict(sk=SKINS[2], c=(240, 190, 80), pc=(80, 60, 110), sh=(230, 90, 80), h='coque'), 'p4': dict(sk=SKINS[4], c=(170, 120, 210), pc=(40, 60, 80), sh=WHITE, h='longo'), 'p5': dict(sk=SKINS[3], c=(90, 130, 220), pc=(60, 60, 80), sh=INK, h='oculos')}
POSE = {'pe': ((-44, -128), (44, -128), (-20, 0), (20, 0)), 'convida': ((-104, -196), (96, -292), (-24, 0), (26, 0)), 'aberto': ((-128, -236), (128, -236), (-20, 0), (20, 0)), 'cai': ((-104, -330), (104, -330), (-54, -20), (56, -36)), 'medo': ((-22, -262), (22, -262), (-16, 0), (16, 0)), 'cobre': ((26, -206), (-26, -190), (-16, 0), (16, 0)),
        'aponta': ((-40, -130), (124, -250), (-22, 0), (24, 0)), 'cel': ((-6, -206), (40, -214), (-20, 0), (20, 0)), 'ergue': ((-50, -130), (66, -352), (-20, 0), (20, 0)), 'forte': ((-62, -150), (62, -356), (-34, 0), (34, 0)), 'cint': ((-58, -150), (58, -150), (-34, 0), (34, 0)), 'puxa': ((-70, -320), (70, -320), (-26, 0), (26, 0)), 'pend': ((-96, -250), (96, -250), (-30, -6), (34, -16)), 'palma': ((-10, -230), (10, -230), (-20, 0), (20, 0)), 'reve': ((-90, -150), (50, -190), (-20, 0), (26, 0))}
def fig(im, x, y, s=1.0, q='mestre', pose='pe', t=0.0, mood='riso', d=1, rot=0, mE=None, mD=None, pE=None, pD=None, anda=0.0, mic_=False, hat=True, dx=0.0):
    """gente de corpo inteiro (pés em y, ~340 s de altura). mE/mD/pE/pD trocam mãos e pés (coordenadas locais); rot gira em torno do quadril"""
    g = GT[q]; c, pc, sk, sh = g['c'], g['pc'], g['sk'], g['sh']; lv = g.get('lv', sk); cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot)); yo = 2.4 * math.sin(t * 2.3 + x * .01)
    def F(a, b): a = a * d; b = b + 150; return (x + (a * cr - b * sr) * s, y - 150 * s + (a * sr + b * cr) * s)
    PL = lambda pts, col: poly(im, [F(*p) for p in pts], col)
    def LM(pts, col, w): pline(im, [F(*p) for p in pts], col, w * s); [circ(im, F(*p), w * s / 2, col) for p in pts]
    a, b, e, f = POSE[pose]; a, b, e, f = mE or a, mD or b, pE or e, pD or f
    if anda: z = math.sin(anda * 9); e = (-6 - 40 * z, -14 * max(0, z)); f = (6 + 40 * z, -14 * max(0, -z)); a = (-40 + 40 * z, -146); b = (40 - 40 * z, -146) if not mD else b
    dk = lambda k: mix(k, INK, .2); hp = -132; sy = -238 + yo; dr = q in ('noiva', 'juiz')
    # pernas
    if not dr:
        for (fx, fy), e_ in ((e, -1), (f, 1)):
            h = (e_ * 15, hp); k, z = _ik(h, (fx, fy - 10), 62, 64, -e_ if d == 1 else -e_); cc = pc if q != 'bobo' or e_ < 0 else (242, 240, 244); LM([h, k, z], dk(cc) if e_ < 0 and q != 'bobo' else cc, 27)
            if q in ('mestre', 'art'): LM([lp2(k, z, .15), z], sh, 28)
            ell(im, F(z[0] + 8, z[1] + 6), 22 * s, 10 * s, sh, rot)
    def braco(m, e_, atras):
        o = (e_ * 33, sy + 14); k, z = _ik(o, m, 58, 60, e_ * (1 if m[1] > -260 else -1) * 1); cc = c if q != 'bobo' or e_ > 0 else (30, 26, 38); LM([o, k, z], mix(cc, INK, .16 if atras else .07), 24); circ(im, F(*z), 12 * s, lv); return z
    zE = braco(a, -1, True)
    # tronco
    if q == 'noiva': PL([(-26, sy), (26, sy), (30, hp - 6), (92 + 5 * math.sin(t * 1.6), 0), (-92 + 5 * math.sin(t * 1.6), 0), (-30, hp - 6)], c); [LM([(k * 20, hp + 10), (k * 44, -10)], mix(c, (150, 130, 190), .35), 3) for k in (-1, 0, 1)]
    elif q == 'juiz': PL([(-36, sy), (36, sy), (74, 0), (-74, 0)], c); PL([(-10, sy), (10, sy), (14, sy + 60), (-14, sy + 60)], WHITE)
    elif q == 'mestre': PL([(-30, hp - 4), (30, hp - 4), (50, hp + 66), (22, hp + 40), (0, hp + 8), (-22, hp + 40), (-50, hp + 66)], mix(c, INK, .3))
    PL([(-38, sy + 8), (-26, sy - 4), (26, sy - 4), (38, sy + 8), (30, hp + 8), (-30, hp + 8)], c if q != 'noiva' else mix(c, WHITE, .5))
    if q == 'mestre': PL([(-13, sy - 4), (13, sy - 4), (4, hp - 20), (-4, hp - 20)], WHITE); [PL([(k * 12, sy - 4), (k * 26, sy + 6), (k * 5, hp - 22)], OURO) for k in (-1, 1)]; [circ(im, F(k * 16, hp - 12), 4.5 * s, OURO) for k in (-1, 1)]; PL([(-14, sy + 2), (0, sy + 10), (14, sy + 2), (14, sy + 18), (0, sy + 10), (-14, sy + 18)], (30, 20, 30)); [LM([(k * 36, sy + 2), (k * 50, sy + 8)], OURO, 9) for k in (-1, 1)]
    if q == 'art': [star4(im, *F(px, py), 9 * s, mix(OURO, WHITE, .5 + .5 * math.sin(t * 3 + px))) for px, py in ((-14, sy + 30), (12, sy + 50), (-8, sy + 76), (16, sy + 18))]; LM([(-30, hp), (30, hp)], OURO, 9)
    if q == 'bobo': PL([(0, sy - 4), (-26, sy - 4), (-38, sy + 8), (-30, hp + 8), (0, hp + 8)], (30, 26, 38)); [PL([(k * 15, sy + 20 + j * 34), (k * 15 + 9, sy + 34 + j * 34), (k * 15, sy + 48 + j * 34), (k * 15 - 9, sy + 34 + j * 34)], (242, 240, 244) if k < 0 else (30, 26, 38)) for k in (-1, 1) for j in range(2)]
    # cabeça
    hx, hy = 3 + 5 * dx, sy - 54; H = lambda a, b: F(hx + a, hy + b); hd = g.get('h'); hc = {'p0': (30, 22, 26), 'p1': (150, 84, 44), 'p2': (40, 28, 26), 'p3': (34, 24, 30), 'p4': (70, 40, 36), 'p5': (36, 30, 36), 'art': (90, 30, 96), 'juiz': (176, 172, 176)}.get(q, (40, 28, 40))
    if q == 'noiva': poly(im, [H(-46, -20), H(-30, -46), H(30, -46), H(46, -20), H(74, 120), H(-74, 120)], mix((226, 220, 240), im[int(clamp(y - 200 * s, 0, im.shape[0] - 1)), int(clamp(x, 0, im.shape[1] - 1))].tolist(), .35))
    if hd == 'longo': ell(im, H(0, 14), 43 * s, 54 * s, hc, rot)
    if hd == 'coque': circ(im, H(0, -44), 20 * s, hc)
    if hd == 'cacho': [circ(im, H(38 * math.cos(z), -8 + 38 * math.sin(z)), 16 * s, hc) for z in np.linspace(math.pi * .9, math.pi * 2.1, 9)]
    if q == 'art': [circ(im, H(40 * math.cos(z), -14 + 44 * math.sin(z)), 19 * s, hc) for z in np.linspace(math.pi * .75, math.pi * 2.25, 10)]; circ(im, H(0, -58), 25 * s, hc)
    LM([(0, sy), (hx, hy + 20)], dk(sk), 18); ell(im, H(0, 0), 35 * s, 40 * s, sk, rot)
    if hd or q == 'juiz': poly(im, [H(36 * math.cos(z), -6 + 37 * math.sin(z)) for z in np.linspace(math.pi, 2 * math.pi, 14)] + [H(24, -16), H(-4, -22), H(-27, -12)], hc)
    if q == 'art': poly(im, [H(36 * math.cos(z), -6 + 37 * math.sin(z)) for z in np.linspace(math.pi, 2 * math.pi, 14)] + [H(20, -22), H(0, -14), H(-20, -22)], hc); poly(im, [H(-33, -10), H(33, -10), H(27, 13), H(6, 8), H(0, 4), H(-6, 8), H(-27, 13)], OURO)
    if q == 'bobo':
        for k in (-1, 1): z = 6 * math.sin(t * 3 + k); poly(im, [H(k * 2, -36), H(k * 36, -8), H(k * (72 + z), -34 + z), H(k * (54 + z), -62), H(k * 20, -58)], (30, 26, 38) if k < 0 else (242, 240, 244)); circ(im, H(k * (74 + z), -30 + z), 9 * s, OURO)
        [poly(im, [F(j * 11 - 5, sy - 12), F(j * 11 + 6, sy - 12), F(j * 15, sy + 13)], (242, 240, 244) if j % 2 else (170, 166, 180)) for j in range(-4, 5)]
        poly(im, [H(-17, -4), H(-13, 8), H(-17, 26), H(-21, 8)], (30, 26, 38))
    if q == 'mestre' and hat: poly(im, [H(-50, -27), H(50, -27), H(48, -18), H(-48, -18)], (30, 18, 30)); poly(im, [H(-31, -26), H(-36, -92), H(36, -92), H(31, -26)], (30, 18, 30)); poly(im, [H(-32, -28), H(-33, -44), H(33, -44), H(32, -28)], OURO)
    # rosto
    bl = t % 3.7 < .12; E = INK if q != 'vulto' else (255, 226, 150)
    for k in (-1, 1):
        px, py = k * 13 + 4 * dx, 0
        if q == 'vulto': ell(im, H(px, py), 9 * s, 6 * s, E, rot + k * 18)
        elif q == 'mestre' or q == 'art':
            if q == 'mestre': poly(im, [H(px - 8, -5), H(px, -17), H(px + 8, -5), H(px, 16)], VINHO)
            circ(im, H(px, py), 5.4 * s, INK) if not bl else LM([(hx + px - 5, hy), (hx + px + 5, hy)], INK, 3)
        elif bl: LM([(hx + px - 5, hy), (hx + px + 5, hy)], INK, 3)
        else: circ(im, H(px, py), (6.6 if mood in ('medo',) else 5) * s, E)
        if q != 'vulto' and mood in ('medo', 'triste', 'raiva', 'mau'): z = {'medo': 5, 'triste': 5, 'raiva': -6, 'mau': -6}[mood]; LM([(hx + px - k * 9, hy - 15 - z * -.6), (hx + px + k * 9, hy - 15 + z * .9)], dk(sk) if q in ('mestre', 'art') else INK, 4)
    if hd == 'oculos': [circ(im, H(k * 13 + 4 * dx, 0), 11 * s, INK, 3 * s) for k in (-1, 1)]
    if q != 'vulto':
        M = lambda pts, w=4: pline(im, [H(*p) for p in pts], INK if q != 'noiva' else (120, 40, 70), max(2, w * s)); dx4 = 4 * dx
        if mood in ('riso', 'mau'): PB = [H(dx4 + 15 * math.cos(z), 15 + 11 * math.sin(z)) for z in np.linspace(0, math.pi, 12)]; poly(im, PB, (130, 26, 44)); pline(im, [H(dx4 - 15, 15), H(dx4 + 15, 15)], WHITE, max(2, 4 * s))
        elif mood == 'fala': ell(im, H(dx4, 19), 10 * s, (3 + 7 * abs(math.sin(t * 9))) * s, (130, 26, 44), rot)
        elif mood in ('triste', 'raiva'): M([(dx4 + 12 * math.cos(z), 26 + 8 * math.sin(z)) for z in np.linspace(math.pi, 2 * math.pi, 9)])
        elif mood == 'medo': ell(im, H(dx4, 21), 8 * s, 9 * s, (130, 26, 44), rot)
        else: M([(dx4 + 11 * math.cos(z), 13 + 7 * math.sin(z)) for z in np.linspace(0, math.pi, 9)])
    if q == 'noiva': [circ(im, H(-26 + 13 * k, -34 - 5 * math.sin(k * .8)), 7 * s, (200, 50, 80)) for k in range(5)]
    zD = braco(b, 1, False)
    if mic_: o = zD; line(im, F(o[0] - 2, o[1] + 14), F(o[0] + 4, o[1] - 16), (40, 34, 48), 11 * s); circ(im, F(o[0] + 6, o[1] - 25), 13 * s, SILVER)
    if q == 'noiva' and pose == 'pe': [circ(im, F(zD[0] - 40 + 12 * k, zD[1] + 10 * (k % 2)), 11 * s, (196, 40, 70)) for k in range(4)]
    return F(*zE), F(*zD), F(hx, hy)
def cela(im, p, s=1.0, a=0, c=(190, 224, 255)): poly(im, xf([(-15, -26), (15, -26), (15, 26), (-15, 26)], *p, s, a), (24, 22, 36)); poly(im, xf([(-11, -21), (11, -21), (11, 21), (-11, 21)], *p, s, a), c)
def ingr(im, x, y, s=1.0, a=0, c=OURO, tx='INGRESSO', sub='', rasg=0.0):
    f = lambda pts: xf(pts, x, y, s, a); w = 150; e = [(-w + 0, -62), (w, -62), (w, -18)] + [(w - 16 * math.cos(z), 18 * math.sin(z)) for z in np.linspace(-1.4, 1.4, 7)] + [(w, 62), (-w, 62)] + [(-w + 16 * math.cos(z), -18 * math.sin(z)) for z in np.linspace(-1.4, 1.4, 7)]
    poly(im, f([(p + 6, q + 9) for p, q in e]), mix(PLACA, c, .1)); poly(im, f(e), c); poly(im, f([(-w + 26, -48), (w - 26, -48), (w - 26, 48), (-w + 26, 48)]), mix(c, INK, .45), 4 * s); [circ(im, f([(w - 62, -36 + 18 * k)])[0], 4 * s, mix(c, INK, .45)) for k in range(5)]
    if abs(a) < 1: T(im, tx, x - 18 * s, y - (12 * s if sub else 0), int(46 * s), INK, 'anton', maxw=int(176 * s)); T(im, sub, x - 18 * s, y + 28 * s, int(22 * s), INK, 'bold', maxw=int(176 * s)) if sub else None
    else: sp = cv2.warpAffine(_ti(tx, int(44 * s)), *_rt(tx, int(44 * s), -a)); blit(im, sp, *f([(-18, 0)])[0])
@lru_cache(64)
def _ti(s, z): sp = txt(s, 'anton', max(8, z), INK); h, w = sp.shape[:2]; d = int(math.hypot(w, h)) + 4; o = np.zeros((d, d, 4), np.uint8); o[..., :3] = INK; o[(d - h) // 2:(d - h) // 2 + h, (d - w) // 2:(d - w) // 2 + w] = sp; return o
def _rt(s, z, a): d = _ti(s, z).shape[0]; return cv2.getRotationMatrix2D((d / 2, d / 2), a, 1), (d, d)
def seisi(im, n, y=806, x=960, u=0.0):
    for k in range(6): X = x + (k - 2.5) * 118; c = PCOL_[k] if k < n else (92, 78, 108); rrect(im, X - 46, y - 26, X + 46, y + 26, 7, c); [circ(im, (X + e * 46, y), 8, PLACA) for e in (-1, 1)]; T(im, str(k + 1), X, y, 34, INK if k < n else (150, 136, 166), 'anton')
PCOL_ = [YELLOW, (250, 130, 160), CYAN, (206, 160, 250), ORANGE, GREEN]
def bulbs(im, x0, y0, x1, y1, t, st=62, r=9):
    pts = [(x, y) for y in (y0, y1) for x in np.linspace(x0, x1, max(2, int((x1 - x0) / st)))] + [(x, y) for x in (x0, x1) for y in np.linspace(y0, y1, max(2, int((y1 - y0) / st)))[1:-1]]
    for k, p in enumerate(pts): circ(im, p, r, mix((130, 90, 40), (255, 240, 180), .5 + .5 * math.sin(t * 6 + k * 1.57)))
def cartaz(im, x0, y0, x1, y1, t, c=VINHO, fn=None): rrect(im, x0 - 16, y0 - 16, x1 + 16, y1 + 16, 34, mix(c, INK, .45)); rrect(im, x0, y0, x1, y1, 24, c); rrect(im, x0 + 16, y0 + 16, x1 - 16, y1 - 16, 16, OURO, 4); bulbs(im, x0 - 2, y0 - 2, x1 + 2, y1 + 2, t); fn(im) if fn else None
def corda(im, y, x0, x1, t=0.0, peso=None, plat=True):
    """corda bamba; peso = x de quem está em cima (a corda cede)"""
    sag = lambda x: (26 if peso else 8) * (1 - ((x - (peso or 960)) / (x1 - x0)) ** 2 * 4) if peso and x0 < x < x1 else 0
    if plat: [(rrect(im, x - 16, y - 6, x + 16, 900, 4, mix(OURO, INK, .35)), [line(im, (x - 16, yy), (x + 16, yy + 24), mix(OURO, INK, .6), 4) for yy in range(int(y) + 10, 880, 44)], rrect(im, x - 74, y - 16, x + 74, y + 8, 6, VINHO), rrect(im, x - 74, y + 4, x + 74, y + 14, 3, OURO)) for x in (x0, x1)]
    pline(im, [(x, y + max(0, sag(x)) + 2 * math.sin(x / 60 + t * 8)) for x in np.linspace(x0, x1, 40)], (238, 214, 160), 9); return y + (26 if peso else 0)
def abismo(im, x, y, rx, ry, t=0.0):
    for k in range(7): q = k / 7; ell(im, (x, y + 10 * k), rx * (1 - q * .86), ry * (1 - q * .86), mix((70, 20, 50), (6, 2, 12), q ** .6))
    [ell(im, (x, y + 10 * 6 * q), rx * (1 - q * .9), 3, mix((120, 40, 80), (6, 2, 12), q)) for q in (((t * .25 + k / 3) % 1) for k in range(3))]
@lru_cache(1)
def _tun():
    im = np.array(grad((8, 14, 20), (10, 26, 30))); cx, cy = 960, 420
    for k in range(9, 0, -1):
        q = (k / 9) ** 1.7; rx, ry = 1250 * q + 90, 760 * q + 70; ell(im, (cx, cy), rx, ry, mix((60, 84, 82), (8, 14, 18), 1 - q) if k % 2 else mix((44, 66, 68), (8, 14, 18), 1 - q)); [line(im, (cx + rx * math.cos(a), cy + ry * math.sin(a)), (cx + rx * .8 * math.cos(a), cy + ry * .8 * math.sin(a)), mix((24, 40, 42), (8, 14, 18), 1 - q), 6 * q + 1) for a in np.linspace(0, 6.28, 25)]
    ell(im, (cx, cy), 104, 82, (150, 190, 160)); ell(im, (cx, cy), 80, 62, (206, 230, 190)); poly(im, [(-10, H), (-10, 860), (860, 480), (1060, 480), (W + 10, 860), (W + 10, H)], (30, 50, 44)); poly(im, [(300, H), (900, 480), (1020, 480), (1620, H)], (58, 86, 58)); return im
def tunel(im, t=0.0):
    im[:] = _tun()
    for k in range(9): q = ((t * .22 + k / 9) % 1) ** 2; y = lerp(486, H, q); w = lerp(60, 640, q); line(im, (960 - w * .6 + 20 * math.sin(k * 7), y), (960 + w * .5, y), mix((58, 86, 58), (140, 176, 110), .5), 2 + 7 * q)
    for x, p in ((300, 0), (1560, .4), (1240, .7)): q = (t * .6 + p) % 1; ell(im, (x, lerp(120, 840, min(1, q * 1.3) ** 2)), 6, 11, (150, 190, 170)) if q < .77 else ell(im, (x, 850), 90 * (q - .75) * 4, 16 * (q - .75) * 4, (100, 140, 120))
def fios(im, x, y, pts, s=1.0, a=0.0, c=(255, 226, 150), k=1.0):
    """cruzeta de marionete em (x, y) com fios até pts; k<1 corta"""
    A = [xf([p], x, y, s, a)[0] for p in ((-110, 0), (110, 0), (-52, 6), (52, 6), (0, -34), (0, 40))]
    for j, p in enumerate(pts): o = A[j % len(A)]; q = lp2(o, p, k); pline(im, [o, ((o[0] + q[0]) / 2 + 5 * math.sin(x * .01 + j), (o[1] + q[1]) / 2), q], c, max(2, 4 * s))
    poly(im, xf([(-124, -11), (124, -11), (124, 11), (-124, 11)], x, y, s, a), (150, 94, 52)); poly(im, xf([(-11, -52), (11, -52), (11, 56), (-11, 56)], x, y, s, a), (178, 116, 66))
def platc(im, y, t=0.0, modo='cel', n=12, s=1.0, c=(20, 10, 34), alvo=None):
    """primeira fila de costas: cel | ing | pal | quieta"""
    for l in (1, 0):
        for k in range(n + l):
            x = (k + (.5 if l == 0 else 0)) * W / n + 14 * math.sin(k * 5.1); yy = y - 62 * s * l + 5 * math.sin(t * 2 + k * 1.7); cc = mix(c, (96, 60, 120), .2 * l + .1 * ((k * 7) % 3) / 2); rrect(im, x - 64 * s, yy + 28 * s, x + 64 * s, yy + 260 * s, 46 * s, cc); circ(im, (x, yy), 42 * s, cc); (k % 3 == 1) and circ(im, (x, yy - 46 * s), 19 * s, cc); (k % 4 == 2) and rrect(im, x - 47 * s, yy - 20 * s, x + 47 * s, yy + 60 * s, 26 * s, cc)
            if l == 0 and k % 2 == 0 and modo != 'quieta':
                b = 10 * math.sin(t * (9 if modo == 'pal' else 3) + k); X, Y = x + 60 * s, yy - 86 * s + (b if modo != 'pal' else 0); line(im, (x + 44 * s, yy + 60 * s), (X, Y), cc, 26 * s)
                if modo == 'cel': cela(im, (X, Y - 26 * s), 1.35 * s, 8 * math.sin(k))
                elif modo == 'ing': ingr(im, X + 6 * s, Y - 24 * s, .34 * s, 10 * math.sin(k) or 1.5, PCOL_[k // 2 % 6], '')
                else: line(im, (x - 44 * s, yy + 60 * s), (x + 10 * s - b, Y), cc, 26 * s); line(im, (x + 44 * s, yy + 60 * s), (x + 30 * s + b, Y), cc, 26 * s); circ(im, (x + 20 * s, Y), 20 * s, cc)
def platf(im, x0, x1, y, t=0.0, n=6, s=.8, mood='riso', pose='cel', it='cel', gap=0):
    for k in range(n):
        x = lerp(x0, x1, k / max(1, n - 1)); a, b, h = fig(im, x, y + gap * (k % 2), s, f'p{k % 6}', pose, t + k, mood, 1 if k % 2 else -1)
        if it == 'cel': cela(im, ((a[0] + b[0]) / 2, b[1] - 10 * s), 1.2 * s, 6)
        elif it == 'ing': ingr(im, b[0], b[1] - 16 * s, .36 * s, 12, PCOL_[k % 6], '')
def cel(im, x, y, s, fn=None, c=(24, 20, 40)):
    """celular; fn(im, x, y, w, h) desenha a tela (meias medidas)"""
    rrect(im, x - 178 * s + 8, y - 350 * s + 12, x + 178 * s + 8, y + 350 * s + 12, 44 * s, PLACA); rrect(im, x - 178 * s, y - 350 * s, x + 178 * s, y + 350 * s, 44 * s, (208, 210, 224)); rrect(im, x - 164 * s, y - 336 * s, x + 164 * s, y + 336 * s, 34 * s, c); fn(im, x, y, 164 * s, 336 * s) if fn else None; rrect(im, x - 40 * s, y - 326 * s, x + 40 * s, y - 308 * s, 9 * s, INK)
def coment(im, x, y, s, k, n=3, c=WHITE, bravo=True, a=1.0):
    """balão de comentário sem texto: rosto e linhas"""
    def f(v):
        rrect(v, x - 150 * s, y - 46 * s, x + 150 * s, y + 46 * s, 24 * s, c); _E.pfz(v, x - 108 * s, y, 30 * s, PCOL_[k % 6], 2 if bravo else 1)
        rrect(v, x - 66 * s, y - 24 * s, x + (110 - 30 * (k % 3)) * s, y - 8 * s, 8 * s, (170, 160, 186)); rrect(v, x - 66 * s, y + 6 * s, x + (70 - 40 * (k % 2)) * s, y + 22 * s, 8 * s, (196, 188, 208))
        if bravo: circ(v, (x + 128 * s, y - 34 * s), 22 * s, RED); T(v, '!', x + 128 * s, y - 35 * s, int(34 * s), WHITE, 'anton')
        else: coracao(v, x + 124 * s, y - 32 * s, .3 * s)
    layer(im, a, f)
def chuvac(im, u, at, x0, x1, y0, y1, n=8, s=.9, bravo=True, passo=.22):
    nc = max(1, int((x1 - x0) / (305 * s)) + 1); nr = int(math.ceil(n / nc))
    for k in range(n): i = (k * 5) % n if n % 5 else (k * 3) % n; l, c = i // nc, i % nc; q = back(ramp(u, at + passo * k, .4)); x = lerp(x0, x1, c / (nc - 1) if nc > 1 else .5) + 22 * math.sin(l * 2.6 + 1) * (1 if nc > 1 else 2); y = lerp(y0, y1, l / max(1, nr - 1)); coment(im, x + 5 * math.sin(u * 2 + k), y, s * max(.06, q), k, bravo=bravo) if q > .06 else None
def megaf(im, x, y, s=1.0, a=0, t=0.0, on=True): f = lambda p: xf(p, x, y, s, a); poly(im, f([(-60, -20), (-20, -24), (90, -74), (90, 74), (-20, 24), (-60, 20)]), VINHO); poly(im, f([(90, -74), (108, -78), (108, 78), (90, 74)]), OURO); poly(im, f([(-30, 22), (-8, 26), (-14, 70), (-36, 70)]), INK); [arc(im, f([(116, 0)])[0], 34 * s * (k + 1), 34 * s * (k + 1), a - 36, a + 36, mix(OURO, PLACA, .5 * ((t * 2 + k) % 2 > 1)), 8 * s) for k in range(3)] if on else None
def caixinha(im, x, y, s=1.0, t=0.0, ab=1.0, toca=1.0, c=VINHO):
    """caixinha de música com manivela e bailarina de fio de luz"""
    a = t * 3 * toca; poly(im, [(x - 200 * s, y - 130 * s), (x + 200 * s, y - 130 * s), (x + 230 * s, y - (130 + 190 * ab) * s), (x - 230 * s, y - (130 + 190 * ab) * s)], mix(c, INK, .3)); poly(im, [(x - 180 * s, y - 140 * s), (x + 180 * s, y - 140 * s), (x + 206 * s, y - (120 + 178 * ab) * s), (x - 206 * s, y - (120 + 178 * ab) * s)], (190, 160, 210)) if ab > .2 else None
    rrect(im, x - 210 * s, y - 130 * s, x + 210 * s, y + 60 * s, 14 * s, c); rrect(im, x - 194 * s, y - 112 * s, x + 194 * s, y + 44 * s, 8 * s, OURO, 5 * s); [star5(im, x + k * 90 * s, y - 34 * s, 26 * s, OURO) for k in (-1, 0, 1)]
    ell(im, (x, y - 134 * s), 130 * s, 20 * s, OURO); p = (x, y - 146 * s); w = 46 * s * abs(math.cos(a)) + 12 * s; line(im, p, (x, y - 200 * s), CREME, 8 * s); poly(im, [(x - w, y - 196 * s), (x + w, y - 196 * s), (x + 10 * s, y - 238 * s), (x - 10 * s, y - 238 * s)], (250, 130, 160)); circ(im, (x, y - 258 * s), 15 * s, CREME); [pline(im, [(x, y - 234 * s), (x + e * 34 * s * abs(math.cos(a)), y - 262 * s), (x + e * 6 * s, y - 296 * s)], CREME, 6 * s) for e in (-1, 1)]
    q = (x + 210 * s, y - 40 * s); m = (q[0] + 44 * s, q[1]); line(im, q, m, SILVER, 14 * s); e = (m[0] + 10 * s * math.cos(a), m[1] + 62 * s * math.sin(a)); line(im, m, e, SILVER, 12 * s); circ(im, e, 17 * s, RED)
def notas_(im, x, y, t, n=5, cs=(OURO, CREME, (250, 130, 160)), sp=150):
    for k in range(n): q = (t * .3 + k / n) % 1; layer(im, .95 * (1 - q) * min(1, q * 6), lambda v, k=k, q=q: mus(v, x + (k - n / 2) * sp * .5 + 40 * math.sin(q * 6 + k), y - 260 * q, .8, cs[k % len(cs)]))
def ciclo3(im, cx, cy, r, u, its, passo=.6, at=0.0, th=14):
    """its: (rótulo, cor, desenho(v, x, y)) em círculo com setas"""
    n = len(its)
    for k, (s, c, fn) in enumerate(its):
        a0 = -90 + 360 * k / n; q = P(u, at + passo * k); x, y = cx + r * 1.5 * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)); a = eio(ramp(u, at + passo * k + .3, passo))
        if a > .02: g = 26; arc(im, (cx, cy), r * 1.5, r, a0 + g, a0 + g + (360 / n - 2 * g) * a, c, th); e = math.radians(a0 + g + (360 / n - 2 * g) * a); p = (cx + 1.5 * r * math.cos(e), cy + r * math.sin(e)); d = (-1.5 * math.sin(e), math.cos(e)); L = math.hypot(*d); d = (d[0] / L, d[1] / L); poly(im, [(p[0] + d[0] * 40, p[1] + d[1] * 40), (p[0] - d[1] * 24, p[1] + d[0] * 24), (p[0] + d[1] * 24, p[1] - d[0] * 24)], c)
        layer(im, q, lambda v: fn(v, x, y)); 
        if s: pl(im, s, x, y + 104, 40, c, u, at + passo * k, 'anton')
def espir(im, x, y, r, t, c1=(226, 220, 232), c2=(34, 28, 44)):
    """piso em espiral preto e branco, visto de lado"""
    ell(im, (x, y), r, r * .22, c2)
    for k in range(8): a0 = k * math.pi / 4 + t * .5; pts = [(x + r * q * math.cos(a0 + q * 2.2), y + r * .22 * q * math.sin(a0 + q * 2.2)) for q in np.linspace(0, 1, 12)] + [(x + r * q * math.cos(a0 + q * 2.2 + .39), y + r * .22 * q * math.sin(a0 + q * 2.2 + .39)) for q in np.linspace(1, 0, 12)]; poly(im, pts, c1)
def teclas(im, x0, y0, w, h, on=(), novo=None, u=0.0):
    """uma oitava de piano a partir do lá (0..12); on = índices acesos (cor)"""
    BR = [0, 2, 3, 5, 7, 8, 10, 12]; PR = {1: 0, 4: 2, 6: 3, 9: 5, 11: 6}; kw = w / 8; on = dict(on)
    for i, n in enumerate(BR): c = on.get(n, (246, 244, 250)); rrect(im, x0 + i * kw + 3, y0, x0 + (i + 1) * kw - 3, y0 + h, 9, c)
    for n, i in PR.items(): X = x0 + (i + 1) * kw; rrect(im, X - kw * .3, y0, X + kw * .3, y0 + h * .62, 7, on.get(n, (26, 22, 36)))
