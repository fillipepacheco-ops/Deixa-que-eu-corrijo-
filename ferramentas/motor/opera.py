# Desenhos de "La Traviata – Brindisi" (Verdi, PAS 2). Fundos: teatro (casa de ópera com cortina que abre e cenário no palco), festa (salão com guirlandas), paris (telhados à noite ou no fim da tarde), veneza (canal com gôndola), campo (casa de campo), somf (fundo de pauta, 4 cores), penum (escurece tudo menos um foco).
# tacav (taça com rosto, braços e pernas; nível n de 0 a 1), copo (taça na mão), seist (seis taças de progresso), stopt (abertura de parte), camel (camélia), camh (camélia no cabo, que murcha), gente (personagem do gm com taça na mão e flor no cabelo), par_ (casal valsando), tres (três tempos da valsa), pulm_ (pulmões que escurecem), discom (gramofone), caminho (estrada com desvio), degr (degraus ou saltos da melodia), fila (gente em linha).
# Gente nova no GM: violeta, alfr, gast, barao, germ, verdi, piave, dumas, marie, strep, sop (soprano de 1854), rei, deusa, cv1 a cv6 (convidados). Uso: from base import *; from opera import *. Servem para Sinfonia nº 40, Escola de Mulheres, Olympe de Gouges, peças, óperas e festas do século 19.
from base import *
import engine as _E
from defunto import gm, GM, balao, salao, quartob, cama, casinha, coramor, cit, risca, moeda, nao
from baralho import medc, masc, pensab, canape
from tenebra import prova
from musicas import rolo
OURO, CREME, VINHO, NOITE, AMB, ROSA = (236, 190, 92), (252, 244, 224), (122, 24, 48), (28, 14, 40), (246, 176, 60), (240, 96, 130)
GM.update({
 'violeta': dict(sk=(244, 208, 178), c=(196, 34, 84), pc=(196, 34, 84), hc=(54, 30, 32), saia=1, cq=1, col=1),
 'alfr': dict(sk=(236, 192, 154), c=(38, 92, 158), pc=(62, 66, 96), hc=(112, 70, 42), gr=(246, 236, 214)),
 'gast': dict(sk=(150, 102, 74), c=(40, 128, 96), pc=(54, 60, 76), hc=(36, 26, 28), crespo=1, gr=(250, 206, 90)),
 'barao': dict(sk=(222, 176, 140), c=(70, 34, 84), pc=(46, 40, 58), hc=(122, 112, 112), barba=1, faixa=1),
 'germ': dict(sk=(226, 180, 144), c=(84, 66, 56), pc=(66, 54, 52), hc=(206, 204, 206), big=1, gr=(60, 50, 50)),
 'verdi': dict(sk=(226, 180, 144), c=(34, 36, 50), pc=(48, 48, 62), hc=(66, 48, 42), barba=1, gr=(20, 20, 30)),
 'piave': dict(sk=(230, 186, 150), c=(112, 74, 46), pc=(70, 62, 66), hc=(40, 30, 32), big=1, gr=(60, 120, 120)),
 'dumas': dict(sk=(196, 142, 106), c=(52, 84, 112), pc=(54, 54, 70), hc=(48, 34, 34), crespo=1, big=1, gr=(200, 60, 70)),
 'marie': dict(sk=(246, 214, 188), c=(244, 236, 230), pc=(244, 236, 230), hc=(40, 24, 28), saia=1, longo=1, col=1),
 'strep': dict(sk=(238, 196, 162), c=(36, 118, 116), pc=(36, 118, 116), hc=(70, 44, 38), saia=1, cq=1, col=1),
 'sop': dict(sk=(206, 152, 116), c=(232, 222, 236), pc=(232, 222, 236), hc=(34, 24, 28), saia=1, longo=1, col=1),
 'deusa': dict(sk=(240, 206, 174), c=(250, 248, 240), pc=(250, 248, 240), hc=(206, 160, 80), saia=1, longo=1),
 'rei': dict(sk=(228, 182, 146), c=(150, 30, 46), pc=(120, 26, 40), hc=(196, 190, 186), barba=1, faixa=1),
 'cv1': dict(sk=(236, 190, 152), c=(226, 158, 52), pc=(226, 158, 52), hc=(150, 84, 44), saia=1, cq=1, col=1),
 'cv2': dict(sk=(206, 156, 120), c=(60, 62, 88), pc=(60, 62, 88), hc=(40, 30, 32), big=1, gr=(200, 70, 90)),
 'cv3': dict(sk=(120, 78, 54), c=(70, 168, 160), pc=(70, 168, 160), hc=(26, 20, 22), saia=1, cq=1, col=1),
 'cv4': dict(sk=(232, 188, 152), c=(112, 52, 60), pc=(70, 54, 60), hc=(200, 196, 196), barba=1, gr=(240, 220, 160)),
 'cv5': dict(sk=(242, 204, 172), c=(128, 96, 190), pc=(128, 96, 190), hc=(210, 160, 80), saia=1, cq=1, col=1),
 'cv6': dict(sk=(226, 178, 140), c=(46, 104, 74), pc=(56, 60, 70), hc=(90, 60, 42), gr=(250, 210, 110))})
MULH = {'violeta', 'marie'}
def placa(im, s, x, y, size, c, u, at, maxw=1600, fundo=NOITE):
    q = P(u, at, .35)
    if q <= 0: return
    w = min(maxw, font('anton', size).getlength(s)); h = size * .74; layer(im, q * .9, lambda v: (rrect(v, x - w / 2 - 34, y - h, x + w / 2 + 34, y + h, 18, fundo), rrect(v, x - w / 2 - 34, y - h, x + w / 2 + 34, y + h, 18, mix(OURO, fundo, .35), 4))); pop(im, s, x, y, size, c, u, at, maxw=maxw)
def pl(im, s, x, y, size, c, u, at, f='bold', maxw=1600):
    q = P(u, at, .35)
    if q <= 0: return
    w = min(maxw, font(f, size).getlength(s)); layer(im, q * .88, lambda v: rrect(v, x - w / 2 - 24, y - size * .8, x + w / 2 + 24, y + size * .8, 16, NOITE)); T(im, s, x, y, size, c, f, q, maxw=maxw)
def gh(im, *bx): layer(im, .3, lambda v: [rrect(v, *b, 28, (236, 206, 190), 4) for b in bx])
# ---------- fundos ----------
@lru_cache(4)
def _tea(k):
    im = np.array(grad((74, 12, 32), (40, 8, 24))); dent = (((92, 62, 128), (196, 120, 120)), ((60, 120, 170), (236, 214, 160)), ((22, 26, 66), (84, 60, 112)), ((120, 34, 60), (214, 130, 90)))[k]
    im[120:770, 250:1670] = cv2.resize(np.array(grad(*dent)), (1420, 650)); x0, x1 = 250, 1670
    if k == 0:   # salão pintado no cenário
        for j in range(5): X = 390 + 285 * j; rrect(im, X - 78, 230, X + 78, 640, 70, mix(dent[0], WHITE, .18)); rrect(im, X - 62, 250, X + 62, 640, 58, (54, 48, 104)); line(im, (X, 250), (X, 640), mix(dent[0], WHITE, .18), 7); line(im, (X - 62, 430), (X + 62, 430), mix(dent[0], WHITE, .18), 7)
    if k == 1:   # templo antigo
        circ(im, (1420, 260), 60, (255, 240, 190)); poly(im, [(600, 330), (960, 200), (1320, 330)], (240, 230, 208)); rrect(im, 600, 330, 1320, 366, 0, (222, 210, 184)); [rrect(im, 640 + 120 * j, 366, 690 + 120 * j, 660, 0, mix((236, 226, 204), INK, .06 * (j % 2))) for j in range(6)]; rrect(im, 560, 656, 1360, 700, 0, (214, 200, 172))
    if k == 2: [circ(im, (300 + (j * 337) % 1330, 140 + (j * 97) % 330), 2 + j % 3, (220, 210, 250)) for j in range(50)]
    bgfill(im, (150, 92, 58), 690, 790, x0, x1); [line(im, (960 + (j - 8) * 84, 690), (960 + (j - 8) * 108, 790), (120, 70, 44), 3) for j in range(17)]
    # moldura dourada do palco
    for a, c in ((60, mix(OURO, INK, .35)), (44, OURO), (16, mix(OURO, INK, .3))): rrect(im, x0 - a, 120 - a, x1 + a, 130, 20, c); rrect(im, x0 - a, 100, x0, 800, 4, c); rrect(im, x1, 100, x1 + a, 800, 4, c)
    [circ(im, (x0 + 60 + 100 * j, 88), 13, (255, 232, 160)) for j in range(14)]
    for e in (0, 1):   # camarotes
        for r in range(3):
            X0 = 0 if e == 0 else 1730; y = 250 + 190 * r; rrect(im, X0, y - 110, X0 + 190, y, 6, (36, 8, 24)); [(circ(im, (X0 + 46 + 48 * j, y - 40), 20, mix(SKINS[(j + r) % 5], INK, .25)), rrect(im, X0 + 20 + 48 * j, y - 20, X0 + 72 + 48 * j, y + 6, 12, mix(PCOL[(j + r) % 6], INK, .45))) for j in range(3)]; rrect(im, X0, y, X0 + 190, y + 50, 6, (150, 40, 60)); rrect(im, X0, y - 4, X0 + 190, y + 8, 3, OURO); [arc(im, (X0 + 32 + 63 * j, y + 14), 26, 18, 0, 180, OURO, 4) for j in range(3)]
    bgfill(im, (28, 8, 22), 790, H); return im
def cabecas(im, y=870, t=0.0, n=17): [(circ(im, (40 + j * 115, y - 24 + 4 * math.sin(t * 2 + j)), 32, (16, 6, 18)), ell(im, (40 + j * 115, y + 46 + 4 * math.sin(t * 2 + j)), 54, 48, (16, 6, 18))) for j in range(n)]
def teatro(im, u=0.0, k=0, ab=1.0, fn=None, luz=True):
    """casa de ópera; ab = cortina aberta (0 a 1); fn(im) desenha o que está no palco (chão em y = 770)"""
    im[:] = _tea(k)
    if luz: layer(im, .16, lambda v: [poly(v, [(960 + e * 300 - 20, 110), (960 + e * 300 + 20, 110), (960 + e * 120 + 300 + 40 * math.sin(u * .7 + e), 780), (960 + e * 120 - 300 + 40 * math.sin(u * .7 + e), 780)], (255, 236, 180)) for e in (-1, 1)])
    if fn and ab > .02: fn(im)
    hw = lerp(712, 150, eio(ab))
    for e in (-1, 1):
        X = 960 + e * 710
        for j in range(8):
            a, b = X - e * hw * j / 8, X - e * hw * (j + 1) / 8; c = mix((184, 30, 54), INK, .22 * (j % 2) + .05); z = 5 * math.sin(u * 1.3 + j); rrect(im, min(a, b), 122, max(a, b), 776 + z, 6, c)
    poly(im, [(250, 120), (1670, 120)] + [(1670 - 1420 * j / 48, 186 + 30 * abs(math.sin(j / 48 * math.pi * 6))) for j in range(49)], (156, 24, 46)); pline(im, [(1670 - 1420 * j / 48, 186 + 30 * abs(math.sin(j / 48 * math.pi * 6))) for j in range(49)], OURO, 7)
    bgfill(im, OURO, 786, 796); cabecas(im, 866, u)
def festa(im, u=0.0, k=2):
    salao(im, u, k)
    for a, b in ((-20, 560), (560, 1360), (1360, 1940)):
        for j in range(13): q = j / 12; x, y = lerp(a, b, q), 112 + 74 * math.sin(q * math.pi); circ(im, (x, y), 9 + 2 * math.sin(u * 4 + j), (255, 226, 130) if j % 2 else (255, 160, 180))
def penum(im, a=.72, x=960, y=560, rx=330, ry=420):
    """escurece tudo, menos um foco macio"""
    yy, xx = np.mgrid[0:H:8, 0:W:8]; d = np.hypot((xx - x) / rx, (yy - y) / ry); m = 1 - a * np.clip((d - .75) / .6, 0, 1); m = cv2.resize(m.astype(np.float32), (W, H))[..., None]; im[:] = (im * m + np.array((10, 4, 24)) * (1 - m) * .6).astype(np.uint8)
@lru_cache(3)
def _par(k):
    a, b = (((14, 16, 52), (74, 58, 116)), ((236, 130, 100), (250, 214, 150)), ((8, 10, 30), (34, 34, 70)))[k]; im = np.array(grad(a, b)); r = np.random.RandomState(4)
    if k != 1: [circ(im, (r.uniform(0, W), r.uniform(0, 460)), r.uniform(1, 3), mix(b, WHITE, r.uniform(.3, .9))) for _ in range(110)]; circ(im, (1600, 190), 66, (250, 242, 214))
    else: circ(im, (1500, 400), 90, (255, 240, 196))
    for lay, (y0, h, c) in enumerate(((560, 150, mix(a, b, .45)), (660, 190, mix(a, INK, .2)))):
        x = -40
        while x < W:
            w = r.randint(130, 230); t = y0 - r.randint(0, h); rrect(im, x, t, x + w, H, 0, c); poly(im, [(x - 6, t), (x + w + 6, t), (x + w - 22, t - 66), (x + 22, t - 66)], mix(c, (60, 76, 110), .5)); rrect(im, x + 30, t - 104, x + 48, t - 50, 0, mix(c, (120, 60, 50), .4))
            for i in range(int(w // 46)):
                for j in range(5): on = r.uniform() < .5; X, Y = x + 20 + 46 * i, t + 26 + 66 * j; rrect(im, X, Y, X + 20, Y + 34, 3, (255, 214, 120) if on and lay else mix(c, INK, .25))
            x += w + 4
    return im
def paris(im, u=0.0, k=0): im[:] = _par(k)
@lru_cache(1)
def _ven():
    im = np.array(grad((70, 90, 160), (252, 186, 120))); im[640:] = cv2.resize(np.array(grad((206, 140, 110), (40, 70, 110))), (W, H - 640)); circ(im, (960, 520), 110, (255, 234, 180)); r = np.random.RandomState(7)
    ell(im, (960, 470), 120, 96, (176, 110, 110)); rrect(im, 850, 470, 1070, 640, 0, (190, 124, 112)); line(im, (960, 380), (960, 330), OURO, 6); rrect(im, 1180, 260, 1240, 640, 0, (184, 96, 84)); poly(im, [(1172, 260), (1248, 260), (1210, 170)], (96, 120, 120))
    for e in (-1, 1):
        x = 0 if e < 0 else W
        for j in range(4):
            w = 200 - 24 * j; c = ((226, 120, 90), (238, 190, 120), (206, 96, 96), (236, 160, 110))[j]; a, b = sorted((x, x + (w if e < 0 else -w))); t = 230 + 70 * j; rrect(im, a, t, b, 660, 0, mix(c, (250, 200, 150), .15 * j)); bgfill(im, mix(c, INK, .3), t, t + 12, a, b)
            for i in range(2):
                for h in range(3 if j < 2 else 2): X, Y = a + w * (.3 + .42 * i), t + 50 + 120 * h; rrect(im, X - 20, Y, X + 20, Y + 64, 18, (70, 50, 70)); rrect(im, X - 26, Y + 62, X + 26, Y + 72, 2, CREME)
            x += w if e < 0 else -w
    return im
def veneza(im, u=0.0):
    im[:] = _ven(); [layer(im, .35, lambda v, j=j: line(v, ((j * 271 + 30 * u) % 2100 - 100, 680 + (j * 53) % 340), ((j * 271 + 30 * u) % 2100 + 20 + j % 3 * 30, 680 + (j * 53) % 340), (255, 220, 170), 5)) for j in range(26)]
    x = 420 + 46 * u; y = 790 + 6 * math.sin(u * 1.4); poly(im, [(x - 230, y - 70), (x - 180, y - 10), (x + 170, y - 10), (x + 236, y - 96), (x + 246, y - 60), (x + 190, y + 34), (x - 180, y + 34)], (24, 20, 34)); line(im, (x - 120, y - 180), (x - 50, y + 90), (110, 70, 44), 9); rrect(im, x - 30, y - 60, x + 90, y - 6, 20, VINHO); gm(im, x - 130, y - 4, .5, 'cv6', 'pe', u, 'riso')
@lru_cache(1)
def _cam():
    im = np.array(grad((120, 190, 230), (252, 236, 200))); circ(im, (1560, 200), 74, (255, 232, 140)); ell(im, (400, 800), 760, 240, (128, 180, 120)); ell(im, (1500, 820), 800, 250, (104, 164, 110)); bgfill(im, (92, 152, 96), 760, H); r = np.random.RandomState(3)
    [circ(im, (r.uniform(0, W), r.uniform(780, H)), r.uniform(4, 9), PCOL[r.randint(6)]) for _ in range(90)]; [_E.tree(im, x, y, s, (60, 130, 80)) for x, y, s in ((150, 740, 1.5), (1780, 760, 1.8), (1640, 720, 1.1))]; casinha(im, 1260, 740, 1.35, True, (250, 236, 206)); return im
def campo(im, u=0.0): im[:] = _cam(); [_E.cloud(im, (200 + 700 * j + 14 * u) % 2200 - 140, 120 + 60 * (j % 2), .9, WHITE) for j in range(3)]
@lru_cache(5)
def _som(k): a, b = (((30, 18, 74), (70, 34, 104)), ((96, 20, 52), (48, 12, 50)), ((14, 64, 80), (18, 32, 72)), ((110, 60, 20), (70, 22, 44)), ((20, 20, 48), (40, 30, 70)))[k]; return np.array(grad(a, b))
def somf(im, k=0, u=0.0):
    b = _som(k); im[:] = b; c = tuple(int(z) for z in np.minimum(255, b[500, 0].astype(int) + 26))
    for g in range(3): [pline(im, [(x, 190 + 290 * g + 24 * j + 26 * math.sin(x * .0035 + u * .7 + g)) for x in range(-20, W + 60, 60)], c, 4) for j in range(5)]
# ---------- taça ----------
def _bolh(im, x, y, w, h, t, n=7, c=(255, 236, 190)): [circ(im, (x + w * .7 * math.sin(j * 2.4 + 1), y - h * ((t * .4 + j * .37) % 1)), 2 + w * .035 * (1 + j % 3), c) for j in range(n)]
def copo(im, x, y, s=1.0, n=.7, a=0, c=AMB, t=0.0):
    """taça pequena na mão: (x, y) é o meio da haste"""
    f = lambda p: xf(p, x, y, s, a); poly(im, f([(-22, -84), (22, -84), (16, -36), (5, -22), (-5, -22), (-16, -36)]), (226, 236, 250))
    if n > .05: z = lerp(-26, -76, n); w = lerp(7, 20, n); poly(im, f([(-w, z), (w, z), (14, -38), (4, -25), (-4, -25), (-14, -38)]), c)
    line(im, *f([(0, -24), (0, 30)]), (226, 236, 250), 5 * s); ell(im, f([(0, 32)])[0], 19 * s, 5 * s, (226, 236, 250), a); line(im, *f([(-14, -74), (-10, -44)]), WHITE, 4 * s)
TP = {'pe': ((-116, 20), (116, 20)), 'vit': ((-150, -150), (150, -150)), 'fala': ((-116, 20), (160, -60)), 'cint': ((-70, 10), (70, 10)), 'aponta': ((-116, 20), (196, -90)), 'pensa': ((-116, 20), (36, -26)), 'canta': ((-140, -40), (140, -40))}
def tacav(im, x, y, s=1.0, n=.75, t=0.0, mood='riso', pose='pe', c=AMB, face=True, a=0.0, cor=None):
    """taça em pé (base em y, ~430 s de altura); com face=True vira personagem"""
    y0 = y; y += 5 * s * math.sin(t * 3) * bool(face); R = lambda p: xf([p], x, y, s, a + (3 * math.sin(t * 2.2) if face else 0))[0]; V = lambda L, col: poly(im, [R(p) for p in L], col); gl = (214, 226, 246); dk = (58, 30, 54)
    layer(im, .25, lambda v: ell(v, (x, y0 + 4), 90 * s, 12 * s, INK))
    if face: [(pline(im, [R((e * 20, -12)), R((e * 30, 0))], dk, 12 * s)) for e in (-1, 1)]
    ell(im, R((0, -14)), 74 * s, 17 * s, mix(gl, INK, .12), a); line(im, R((0, -20)), R((0, -150)), gl, 18 * s)
    bow = lambda w0, w1, w2, yt: [(-w0, yt), (w0, yt), (w1, -260), (w1 * .8, -200), (w2, -146), (-w2, -146), (-w1 * .8, -200), (-w1, -260)]
    layer(im, .5, lambda v: poly(v, [R(p) for p in bow(104, 100, 14, -430)], gl))
    if n > .02:
        z = lerp(-170, -410, clamp(n)); w = np.interp(-z, [146, 200, 260, 430], [12, 72, 90, 95]); k = 5 * math.sin(t * 4); L = [(-w, z - k), (w, z + k)] + [(np.interp(-h, [146, 200, 260, 430], [10, 70, 90, 95]), h) for h in range(int(z) + 8, -150, 12)] + [(0, -150)]; L += [(-p[0], p[1]) for p in L[:1:-1]]; V(L, cor or c)
        ell(im, R((0, z)), w * s, 9 * s, mix(cor or c, WHITE, .45), a); [circ(im, R((60 * math.sin(j * 2.4 + 1) * min(1, .4 + n), lerp(-180, z + 14, (t * .35 + j * .37) % 1))), (4 + j % 3 * 2) * s, mix(cor or c, WHITE, .6)) for j in range(8)]
    pline(im, [R(p) for p in bow(104, 100, 14, -430)[1:7]] + [R((-100, -260)), R((-104, -430))], mix(gl, WHITE, .4), 6 * s); ell(im, R((0, -430)), 104 * s, 11 * s, mix(gl, WHITE, .5), a) if n < .97 else None; line(im, R((-82, -400)), R((-80, -290)), WHITE, 9 * s)
    if face:
        h = TP[pose];
        for k in (0, 1): e = (-1, 1)[k]; b = (h[k][0], h[k][1] - 260 + 8 * math.sin(t * 5 + k) * (pose != 'pe')); pline(im, [R((e * 98, -262)), R(((e * 98 + b[0]) / 2 + e * 22, (-262 + b[1]) / 2 + 24)), R(b)], dk, 14 * s); circ(im, R(b), 17 * s, WHITE)
        bl = t % 3.6 < .12
        for e in (-1, 1):
            q = (e * 34, -306)
            if bl: pline(im, [R((q[0] - 15, q[1])), R((q[0], q[1] + 7)), R((q[0] + 15, q[1]))], INK, 7 * s)
            else: circ(im, R(q), 20 * s, WHITE); circ(im, R((q[0] + 3, q[1] + 2)), 11 * s, INK); circ(im, R((q[0] + 7, q[1] - 3)), 4 * s, WHITE)
            if mood == 'triste': line(im, R((q[0] - 16, q[1] - 24 + e * 7)), R((q[0] + 16, q[1] - 24 - e * 7)), INK, 7 * s) if 0 else line(im, R((q[0] - 15 * e, q[1] - 32)), R((q[0] + 15 * e, q[1] - 22)), INK, 7 * s)
        if mood == 'riso': V([(24 * math.cos(z), -270 + 20 * math.sin(z)) for z in np.linspace(0, math.pi, 14)], (130, 28, 50))
        elif mood == 'fala': ell(im, R((0, -262)), 15 * s, (5 + 12 * abs(math.sin(t * 9))) * s, (130, 28, 50))
        elif mood == 'triste': pline(im, [R((18 * math.cos(z), -252 - 12 * math.sin(z))) for z in np.linspace(0, math.pi, 10)], INK, 7 * s)
        else: line(im, R((-14, -262)), R((14, -262)), INK, 7 * s)
def seist(im, n, y=800, x=960, u=9.0, gap=112, s=.20):
    for k in range(6):
        X = x + (k - 2.5) * gap; q = 1 if k < n - 1 else (eio(ramp(u, .8, .9)) if k == n - 1 else 0); tacav(im, X, y + 42, s, .85 * q, u + k, face=False, cor=PCOL[k])
STOPS = ['UMA FESTA, UM SEGREDO', 'QUEM PUXA O BRINDE?', 'DOIS JEITOS DE BRINDAR', 'A VALSA QUE GIRA', 'QUANDO A FESTA ACABA', 'UM ESCÂNDALO NO PALCO']
def stopt(num):
    def fn(im, u, w):
        u += .8; c = PCOL[num - 1]; teatro(im, u, (0, 0, 3, 2, 2, 1)[num - 1], .35 + .65 * eio(ramp(u, .1, 1.4)), lambda v: tacav(v, 560, 764, 1.18, .88 * eio(ramp(u, .7, 1.3)), u, 'riso' if num != 5 else 'triste', ('vit', 'canta', 'fala', 'vit', 'pe', 'aponta')[num - 1], cor=c))
        layer(im, P(u, .4), lambda v: (rrect(v, 800, 250, 1560, 640, 34, NOITE), rrect(v, 800, 250, 1560, 640, 34, c, 8)))
        pop(im, f'TAÇA {num}', 1180, 340, 96, c, u, .5); L = STOPS[num - 1].split(' '); n = len(L); cut = min(range(1, n), key=lambda i: abs(len(' '.join(L[:i])) - len(' '.join(L[i:]))))
        pop(im, ' '.join(L[:cut]), 1180, 460, 104, WHITE, u, .75, maxw=690); pop(im, ' '.join(L[cut:]), 1180, 568, 104, WHITE, u, .9, maxw=690)
        [(circ(im, (930 + 100 * k, 712), 30, PCOL[k] if k < num else (70, 50, 74)), T(im, str(k + 1), 930 + 100 * k, 712, 36, INK if k < num else GREY, 'anton')) for k in range(6)]
    return fn
# ---------- flor ----------
def camel(im, x, y, r, q=1.0, c=(248, 240, 244), m=0.0, t=0.0):
    """camélia de cima: q abre, m murcha (0 a 1)"""
    c = mix(c, (150, 110, 84), m * .85); q = max(.05, q)
    for j, (n, d, z) in enumerate(((8, .66, .40), (7, .44, .36), (5, .22, .30))): [ell(im, (x + r * q * d * math.cos(6.283 * i / n + j * .4), y + r * q * d * math.sin(6.283 * i / n + j * .4) + m * r * .1 * j), r * z * q, r * z * q * (1 - .3 * m), mix(c, (220, 120, 150), .10 + .10 * (i % 2) + .12 * j)) for i in range(n)]
    circ(im, (x, y), r * .15 * q, mix((250, 206, 90), (110, 80, 50), m))
def camh(im, x, y, h=420, m=0.0, t=0.0, c=(248, 240, 244), r=92, q=1.0):
    """camélia no cabo (base em y): murcha e curva com m"""
    h *= max(.1, q); p = [(x + 150 * m * z * z + 6 * math.sin(t * 1.4) * z, y - h * (z - .28 * m * z * z)) for z in np.linspace(0, 1, 12)]; g = mix((60, 150, 84), (120, 100, 56), m); pline(im, p, g, 13)
    for i, e in ((4, -1), (6, 1)): X, Y = p[i]; poly(im, [(X, Y), (X + e * 50, Y - 46 + 90 * m), (X + e * 116, Y - 40 + 130 * m), (X + e * 64, Y + 4 + 80 * m)], g)
    X, Y = p[-1]; camel(im, X, Y, r * (1 - .15 * m) * max(.1, q), 1, c, m, t)
    if m > .3: [ell(im, (x + 90 + 60 * j + 20 * math.sin(t + j), lerp(Y, y - 6, clamp((m - .3) * 2.2 - .2 * j))), 22, 12, mix(c, (150, 110, 84), .5), 30 * j) for j in range(3)]
# ---------- gente ----------
def gente(im, x, y, s=1.0, q='violeta', pose='pe', t=0.0, mood='riso', d=1, n=None, alto=1.0, **k):
    """gm com taça na mão (n = nível; alto = 0 taça no peito, 1 erguida) e flor no cabelo de Violetta"""
    if n is not None: z = lerp(-226, -334, alto) + 5 * math.sin(t * 3 + x); k['mD'] = (74, z)
    gm(im, x, y, s, q, pose, t, mood, d, **k)
    if n is not None: copo(im, x + 74 * d * s, y + (z - 16) * s, 1.15 * s, n, 8 * d, AMB, t)
    if q in MULH: camel(im, x - 30 * d * s, y - 352 * s, 21 * s, 1, (252, 244, 248))
def fila(im, qs, x0, x1, y, s, t, mood='riso', n=.7, alto=1.0, pose='pe'): [gente(im, lerp(x0, x1, i / max(1, len(qs) - 1)), y, s, q, pose, t + i * .7, mood, 1 if i < len(qs) / 2 else -1, n, alto) for i, q in enumerate(qs)]
def par_(im, x, y, s, t, a='alfr', b='violeta', m1='riso', m2='riso'):
    """casal valsando"""
    c = math.cos(t * 1.7); o = [(c, a, m1, 1), (-c, b, m2, -1)]; o.sort(key=lambda z: z[1] == b if math.sin(t * 1.7) > 0 else z[1] == a); yb = y - 10 * s * abs(math.sin(t * 5.1))
    for k, q, m, _ in o: d = 1 if k < 0 else -1; gm(im, x + 52 * k * s, yb, s, q, 'pe', t, m, d, mE=(30, -210), mD=(74, -262))
    if b in MULH: k = -c; camel(im, x + (52 * k - 30 * (1 if k < 0 else -1)) * s, yb - 352 * s, 21 * s, 1, (252, 244, 248))
# ---------- som ----------
def tres(im, x, y, b, s=1.0, a=1.0, labs=True):
    """três tempos da valsa: b = tempo corrido (0, 1, 2...), fração = brilho que se apaga"""
    k0 = int(b) % 3; f = 1 - b % 1
    def g(v):
        for k in range(3):
            on = f if k == k0 and b >= 0 else 0; X = x + (k - 1) * 330 * s; r = (112 if k == 0 else 72) * s; layer(v, .3 * on, lambda z: circ(z, (X, y), r * 1.42, OURO)); circ(v, (X, y - 26 * on * s), r * (1 + .1 * on), (RED if k == 0 else CYAN) if on > .05 else mix(RED if k == 0 else CYAN, NOITE, .5)); circ(v, (X, y - 26 * on * s), r * (1 + .1 * on), WHITE, 6); T(v, str(k + 1), X, y - 26 * on * s, int(r * 1.05), WHITE, 'anton')
            if labs: T(v, 'FORTE' if k == 0 else 'leve', X, y + 168 * s, int((62 if k == 0 else 50) * s), OURO if k == 0 else SILVER, 'anton')
    layer(im, a, g)
def degr(im, x0, y0, dx, hs, q, c, s=1.0, pulo=False):
    """bolinhas que sobem em degraus ou aos saltos; q de 0 a 1"""
    n = len(hs); P_ = [(x0 + dx * i, y0 - h) for i, h in enumerate(hs)]; k = q * (n - 1)
    for i, p in enumerate(P_): line(im, (p[0] - dx * .36, p[1] + 26 * s), (p[0] + dx * .36, p[1] + 26 * s), mix(c, NOITE, .2 if i <= k else .6), 10 * s)
    i = int(min(k, n - 2)); f = clamp(k - i); p = lp2(P_[i], P_[i + 1], eio(f)); z = math.sin(f * math.pi) * (60 if pulo else 22); circ(im, (p[0], p[1] - z), 26 * s, WHITE); circ(im, (p[0], p[1] - z), 19 * s, c)
def discom(im, x, y, s=1.0, t=0.0):
    rrect(im, x - 150 * s, y - 110 * s, x + 150 * s, y, 12 * s, (120, 70, 46)); rrect(im, x - 150 * s, y - 110 * s, x + 150 * s, y, 12 * s, OURO, 5 * s); ell(im, (x, y - 118 * s), 130 * s, 28 * s, INK); ell(im, (x, y - 118 * s), 44 * s, 10 * s, VINHO); pline(im, [(x + 90 * s, y - 120 * s), (x + 130 * s, y - 200 * s), (x + 60 * s, y - 230 * s)], OURO, 14 * s)
    poly(im, [(x + 70 * s, y - 250 * s), (x + 40 * s, y - 210 * s), (x - 130 * s, y - 250 * s), (x - 60 * s, y - 420 * s)], OURO); ell(im, (x - 100 * s, y - 336 * s), 46 * s, 98 * s, mix(OURO, INK, .45), 22); [arc(im, (x - 130 * s, y - 346 * s), (70 + 46 * j) * s, (70 + 46 * j) * s, 150, 240, mix(ROSA, WHITE, .2 * j), 9 * s) for j in range(3) if (t * 2.2) % 4 > j]
# ---------- outras ----------
def pulm_(im, x, y, s=1.0, q=0.0, t=0.0):
    """pulmões que respiram e escurecem (q)"""
    b = 1 + .035 * math.sin(t * 2.4); line(im, (x, y - 190 * s), (x, y - 70 * s), (244, 200, 190), 26 * s); [line(im, (x, y - 78 * s), (x + e * 66 * s, y - 34 * s), (244, 200, 190), 20 * s) for e in (-1, 1)]
    for e in (-1, 1): poly(im, [(x + e * p[0] * s * b, y + p[1] * s * b) for p in ((30, -96), (74, -150), (128, -110), (158, 0), (156, 116), (96, 128), (40, 96), (34, 0))], mix((240, 130, 150), (120, 80, 96), q)); [circ(im, (x + e * (96 + 34 * math.cos(j * 2.1)) * s, y + (10 + 78 * math.sin(j * 1.7)) * s), (8 + 9 * (j % 3)) * s * q, (62, 40, 62)) for j in range(7)] if q > .05 else None
def caminho(im, u, q=1.0):
    """estrada reta com um desvio (chão em perspectiva, de lado)"""
    im[:] = np.array(grad((52, 44, 96), (226, 150, 120))); bgfill(im, (70, 92, 84), 560, H); poly(im, [(-20, 640), (W + 20, 640), (W + 20, 760), (-20, 760)], (196, 170, 140)); [rrect(im, 60 + 200 * j, 694, 150 + 200 * j, 706, 3, CREME) for j in range(10)]
    poly(im, [(820, 640), (980, 640), (1240, 440), (1560, 330), (1540, 290), (1200, 390)], mix((206, 130, 110), (196, 170, 140), 1 - q))
def espelh(im, x, y, w, h, fn): rrect(im, x - w / 2 - 26, y - h / 2 - 26, x + w / 2 + 26, y + h / 2 + 26, 90, mix(OURO, INK, .2)); rrect(im, x - w / 2 - 12, y - h / 2 - 12, x + w / 2 + 12, y + h / 2 + 12, 80, OURO); v = im[int(y - h / 2):int(y + h / 2), int(x - w / 2):int(x + w / 2)]; v[:] = cv2.resize(np.array(grad((150, 180, 210), (90, 110, 160))), (v.shape[1], v.shape[0])); fn(v, v.shape[1] / 2, v.shape[0])
def livroz(im, x, y, s, l1, l2, c=VINHO, q=1.0): layer(im, q, lambda v: (rrect(v, x - 130 * s, y - 180 * s, x + 130 * s, y + 180 * s, 12 * s, mix(c, INK, .35)), rrect(v, x - 122 * s, y - 180 * s, x + 130 * s, y + 172 * s, 10 * s, c), rrect(v, x - 96 * s, y - 154 * s, x + 110 * s, y + 146 * s, 6 * s, OURO, 4 * s), T(v, l1, x + 6 * s, y - 96 * s, int(44 * s), CREME, 'anton', maxw=int(190 * s)), T(v, l2, x + 6 * s, y - 44 * s, int(44 * s), CREME, 'anton', maxw=int(190 * s)) if l2 else None))
def conf(im, u, n=34, y1=800): [rrect(im, (j * 157 + 40 * math.sin(u * 1.5 + j)) % W, (j * 83 + u * (90 + j % 5 * 22)) % y1, (j * 157 + 40 * math.sin(u * 1.5 + j)) % W + 11, (j * 83 + u * (90 + j % 5 * 22)) % y1 + 16, 3, PCOL[j % 6]) for j in range(n)]
def dinh(im, x, y, x2, y2, q, n=9): [(lambda f, j: moeda(im, lerp(x, x2, f) + 26 * math.sin(j * 2), lerp(y, y2, f * f) + 10 * math.cos(j * 3) - 90 * math.sin(f * math.pi), 20, math.cos(q * 12 + j)))(clamp(q * 1.5 - j * .05), j) for j in range(n) if q * 1.5 - j * .05 > 0]
