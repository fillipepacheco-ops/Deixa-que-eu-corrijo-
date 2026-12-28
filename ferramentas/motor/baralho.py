# Desenhos de "A Cartomante" (PAS 2): baralho de seis cartas que viram (cartab, seisk), mesa de veludo (mesav), sótão da cartomante (sotao), escada escura (escur), casa de janelas fechadas (casac),
# rua com carroça tombada (carroc), tílburi com cavalo (tilb), repartição (repart), mar da Glória (gloria), casa com portão de ferro e porta que abre (portav), saleta escura sem ninguém (saletaz), mapa do trajeto (mapario),
# retrato redondo de qualquer personagem (medc), triângulo amoroso (tria), bilhete (bilh), bengala (beng), passas (passas), máscara (masc), orelha (orel), mais gente em GM: rita, camilo, vilela, cartom, hamlet, cocheiro.
# Uso: from base import *; from defunto import *; from baralho import *. Regra: o crime nunca aparece acontecendo, nem corpo, nem arma. Servem para O caso da vara, Cancros Sociais, Escola de Mulheres e contos do Realismo.
from base import *
from defunto import *
import defunto as _F, engine as _E
VINH, VELU, CREME, FUNDO = (110, 24, 58), (18, 84, 86), (250, 240, 216), (34, 12, 38)
GM.update({
 'rita': dict(sk=(240, 200, 168), c=(136, 46, 116), pc=(136, 46, 116), hc=(60, 34, 36), saia=1, cq=1, col=1),
 'camilo': dict(sk=(236, 192, 154), c=(40, 104, 124), pc=(208, 196, 166), hc=(94, 58, 40), gr=(226, 178, 70)),
 'vilela': dict(sk=(222, 176, 138), c=(44, 40, 54), pc=(56, 52, 68), hc=(46, 36, 36), barba=1, gr=(130, 32, 46)),
 'cartom': dict(sk=(206, 158, 120), c=(104, 34, 64), pc=(76, 34, 84), hc=(26, 18, 28), saia=1, longo=1, col=1, xale=(28, 128, 118)),
 'hamlet': dict(sk=(238, 206, 180), c=(28, 30, 44), pc=(40, 42, 60), hc=(206, 160, 90), longo=1, gola=1),
 'cocheiro': dict(sk=(150, 102, 74), c=(120, 84, 52), pc=(84, 70, 60), hc=(36, 28, 30), colete=1)})
# ---------- cartas ----------
CT = ['O RISO', 'O TRIÂNGULO', 'O SEGREDO', 'O BILHETE', 'A CONSULTA', 'A PORTA']
def masc(im, x, y, s=1.0, riso=True, c=(250, 206, 90), a=0):
    f = lambda p: xf(p, x, y, s, a); poly(im, f([(-80, -84), (0, -100), (80, -84), (78, 0), (46, 72), (0, 104), (-46, 72), (-78, 0)]), c); [poly(im, f([(e * 38 + 25 * math.cos(b), -24 + 13 * math.sin(b)) for b in np.linspace(0, 6.28, 16)]), INK) for e in (-1, 1)]
    poly(im, f([(44 * math.cos(b), (26 if riso else 58) + (34 if riso else -30) * math.sin(b)) for b in np.linspace(0, math.pi, 16)]), INK)
def bilh(im, x, y, s=1.0, a=-4, l=('Vem já, já...',), t=0.0):
    f = lambda p: xf(p, x, y, s, a); poly(im, f([(-150, -96), (150, -96), (150, 96), (-150, 96)]), CREME); poly(im, f([(-150, -96), (150, -96), (150, 96), (-150, 96)]), (214, 190, 146), 4 * s)
    for k, z in enumerate(l): T(im, z, *f([(0, (k - (len(l) - 1) / 2) * 46 - 14)])[0], max(10, int(40 * s)), TINTA, 'it', maxw=int(270 * s))
    pline(im, f([(30 + 11 * k, 66 + 9 * math.sin(k * 1.4)) for k in range(9)]), (150, 40, 60), 5 * s)
def _icone(v, k, x, y, s):
    if k == 0: masc(v, x, y, .95 * s)
    elif k == 1:
        p = [(x, y - 80 * s), (x + 92 * s, y + 70 * s), (x - 92 * s, y + 70 * s)]; poly(v, p, VINH, 9 * s); [circ(v, q, 30 * s, c) for q, c in zip(p, ((136, 46, 116), (44, 40, 54), (40, 104, 124)))]; coramor(v, x, y + 22 * s, .3 * s * 1.6)
    elif k == 2: _E.envel(v, x, y, .62 * s); T(v, '?', x + 62 * s, y - 62 * s, int(110 * s), VINH, 'anton')
    elif k == 3: bilh(v, x, y, .66 * s, -6)
    elif k == 4: olho(v, x, y, .62 * s, VELU); [line(v, (x + 92 * s * math.cos(a), y - 68 * s * math.sin(a)), (x + 118 * s * math.cos(a), y - 94 * s * math.sin(a)), OURO, 7 * s) for a in np.linspace(.3, 2.84, 7)]
    else: rrect(v, x - 60 * s, y - 104 * s, x + 60 * s, y + 96 * s, 8, (96, 56, 44)); rrect(v, x - 46 * s, y - 92 * s, x + 46 * s, y + 96 * s, 4, INK); poly(v, [(x - 46 * s, y - 92 * s), (x + 8 * s, y - 76 * s), (x + 8 * s, y + 112 * s), (x - 46 * s, y + 96 * s)], (140, 84, 58)); circ(v, (x - 6 * s, y + 14 * s), 6 * s, OURO)
@lru_cache(32)
def _cart(k, tit=None):
    """k = -1 verso; 0 a 5 frente; devolve RGBA 440 x 640"""
    im = np.zeros((640, 440, 3), np.uint8); m = np.zeros((640, 440, 3), np.uint8); rrect(m, 2, 2, 437, 637, 34, (255, 255, 255))
    if k < 0:
        im[:] = VINH; rrect(im, 22, 22, 418, 618, 24, OURO, 7); rrect(im, 38, 38, 402, 602, 18, mix(VINH, INK, .25))
        for j in range(8):
            for i in range(5): X, Y = 76 + 72 * i, 76 + 70 * j; poly(im, [(X, Y - 30), (X + 30, Y), (X, Y + 30), (X - 30, Y)], OURO if (i + j) % 2 else (170, 50, 84), 5)
        circ(im, (220, 320), 78, OURO); circ(im, (220, 320), 66, VINH); poly(im, [(220 + (52 if i % 2 == 0 else 22) * math.sin(i * math.pi / 8), 320 - (52 if i % 2 == 0 else 22) * math.cos(i * math.pi / 8)) for i in range(16)], OURO)
    else:
        im[:] = CREME; rrect(im, 22, 22, 418, 618, 24, VINH, 7); rrect(im, 36, 36, 404, 604, 18, OURO, 3); T(im, ('I', 'II', 'III', 'IV', 'V', 'VI')[k], 220, 96, 74, VINH, 'anton'); circ(im, (220, 306), 150, mix(PCOL[k], CREME, .62)); _icone(im, k, 220, 306, 1.18); T(im, tit or CT[k], 220, 540, 74, TINTA, 'anton', maxw=350); [poly(im, [(X, 80), (X + 16, 96), (X, 112), (X - 16, 96)], PCOL[k]) for X in (76, 364)]
    return np.dstack([im, m[..., 0]])
@lru_cache(8)
def _cartx(s1, s2, c):
    im = np.zeros((640, 440, 3), np.uint8); m = np.zeros((640, 440, 3), np.uint8); rrect(m, 2, 2, 437, 637, 34, (255, 255, 255)); im[:] = CREME; rrect(im, 22, 22, 418, 618, 24, c, 9); T(im, s1, 220, 270, 92, c, 'anton', maxw=360); T(im, s2, 220, 384, 92, TINTA, 'anton', maxw=360); return np.dstack([im, m[..., 0]])
def cartab(im, x, y, h=420, k=0, ab=1.0, rot=0.0, sp=None, sombra=True):
    """carta de baralho com altura h; ab 0 = verso, 1 = frente, no meio está girando; sp = sprite próprio (_cartx)"""
    g = math.cos(math.pi * clamp(ab)); fr = sp if sp is not None and g < 0 else _cart(k if g < 0 else -1); z = h / 640; wd = max(6, int(440 * z * abs(g))); sp_ = cv2.resize(fr, (wd, int(h)), interpolation=cv2.INTER_AREA)
    if abs(rot) > .3:
        a = abs(math.radians(rot)); nw, nh = int(wd * math.cos(a) + h * math.sin(a)) + 4, int(h * math.cos(a) + wd * math.sin(a)) + 4; M = cv2.getRotationMatrix2D((wd / 2, h / 2), -rot, 1); M[0, 2] += (nw - wd) / 2; M[1, 2] += (nh - h) / 2; sp_ = cv2.warpAffine(sp_, M, (nw, nh), flags=cv2.INTER_LINEAR)
    if sombra: s2 = sp_.copy(); s2[..., :3] = 0; blit(im, s2, x + 12, y + 14, .38)
    blit(im, sp_, x, y)
def seisk(im, n, u=0.0, y=790, x=960, h=128):
    """progresso: seis cartas, as n primeiras abertas; a última vira na hora"""
    for k in range(6): cartab(im, x + (k - 2.5) * 124, y, h, k, 0 if k >= n else eio(ramp(u, 1.0, .6)) if k == n - 1 else 1)
# ---------- cenários ----------
@lru_cache(3)
def _mesav(k):
    a, b = ((FUNDO, (92, 24, 66)), ((12, 26, 40), (20, 78, 88)), ((26, 10, 14), (96, 24, 34)))[k]; im = np.array(grad(a, b)); r = np.random.RandomState(3)
    for d, X in ((1, 0), (-1, W)):
        for j in range(5): c = mix(VINH, INK, .25 + .12 * (j % 2)); poly(im, [(X + d * 56 * j, 0), (X + d * 56 * (j + 1), 0), (X + d * (40 * (j + 1)), 700), (X + d * 34 * j, 700)], c)
    [circ(im, (r.uniform(280, W - 280), r.uniform(0, 620)), r.uniform(1, 3), mix(b, OURO, r.uniform(.3, .8))) for _ in range(70)]
    ell(im, (960, 1010), 1150, 250, mix(VELU, INK, .45)); ell(im, (960, 990), 1130, 236, VELU); arc(im, (960, 990), 1090, 214, 180, 360, OURO, 5); return im
def velaq(im, x, y, s, t): _E.velam(im, x, y, s, t)
def mesav(im, u=0.0, k=0, velas=True):
    im[:] = _mesav(k)
    if velas: [velaq(im, x, 830, .85, u) for x in (190, 1730)]
@lru_cache(2)
def _sotao():
    im = np.zeros((H, W, 3), np.uint8); im[:] = (62, 40, 58); [line(im, (0, y), (W, y), (54, 34, 52), 4) for y in range(60, 760, 64)]
    poly(im, [(0, 0), (W, 0), (W, 90), (1500, 40), (420, 40), (0, 330)], (36, 22, 36)); poly(im, [(W, 0), (W, 420), (1560, 40), (1500, 0)], (36, 22, 36)); [line(im, a, b, (78, 50, 44), 26) for a, b in (((-10, 336), (430, 40)), ((1550, 34), (W + 10, 424)), ((420, 44), (1560, 44)))]
    rrect(im, 780, 130, 1140, 400, 6, (94, 60, 50)); rrect(im, 800, 150, 1120, 380, 3, (232, 164, 110)); poly(im, [(800, 380), (800, 316), (880, 270), (960, 316), (1040, 262), (1120, 312), (1120, 380)], (150, 74, 60)); line(im, (960, 150), (960, 380), (94, 60, 50), 10); line(im, (800, 262), (1120, 262), (94, 60, 50), 10); layer(im, .12, lambda v: poly(v, [(800, 150), (1120, 150), (1420, 820), (560, 820)], (255, 200, 140)))
    bgfill(im, (70, 44, 42), 700, H); [line(im, (0, y), (W, y), (56, 34, 36), 4) for y in range(738, H, 46)]; rrect(im, 70, 470, 300, 800, 8, (92, 56, 48)); [(rrect(im, 88, y, 282, y + 86, 5, (112, 70, 56)), circ(im, (185, y + 43), 8, OURO)) for y in (490, 590, 690)]; return im
def passas(im, x, y, s=1.0): ell(im, (x, y), 74 * s, 22 * s, (222, 226, 236)); ell(im, (x, y - 4 * s), 60 * s, 15 * s, (246, 248, 250)); r = np.random.RandomState(1); [ell(im, (x + r.uniform(-42, 42) * s, y - 8 * s - r.uniform(0, 20) * s), 10 * s, 7 * s, mix((84, 34, 50), (120, 58, 60), r.uniform(0, 1))) for _ in range(18)]
def mesac(im, x=960, y=690, w=760):
    """mesa da consulta, com pano (tampo em y): cobre as pernas de quem está atrás"""
    poly(im, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + 40, y + 210), (x - w / 2 - 40, y + 210)], mix(VELU, INK, .2)); ell(im, (x, y), w / 2 + 6, 44, VELU); [poly(im, [(x - w / 2 - 36 + k * (w + 72) / 14, y + 206), (x - w / 2 - 36 + (k + 1) * (w + 72) / 14, y + 206), (x - w / 2 - 36 + (k + .5) * (w + 72) / 14, y + 236)], OURO) for k in range(14)]
def sotao(im, u=0.0, mc='fala', mm='medo', pc='peito', pm='pe', cartas=3, dish=True, dc=1, vazio=False, so_c=False):
    im[:] = _sotao(); passas(im, 185, 462, .9) if dish else None; layer(im, .16, lambda v: circ(v, (960, 640), 330 + 8 * math.sin(u * 5), (255, 190, 90)))
    if vazio: return
    gm(im, 1240, 900, 1.45, 'cartom', pc, u, mc, -1)
    if not so_c: gm(im, 640, 900, 1.45, 'camilo', pm, u + 1, mm, 1)
    mesac(im); velaq(im, 960, 700, .5, u); [cartab(im, 960 + (k - (cartas - 1) / 2) * 130 + (60 if k * 2 >= cartas else -60) * (cartas % 2 == 0), 700 + 6 * abs(k - 1), 88, 4, 0, (k - (cartas - 1) / 2) * 7) for k in range(cartas) if abs(k - (cartas - 1) / 2) > .2]
@lru_cache(2)
def _escur():
    im = np.array(grad((20, 10, 26), (54, 28, 50))); [line(im, (0, y), (W, y), (34, 18, 38), 4) for y in range(40, H, 60)]
    for k in range(9): x0, y0 = 240 + 170 * k, 900 - 74 * k; rrect(im, x0, y0, W + 10, H, 0, mix((92, 56, 48), INK, .5 - .04 * k)); rrect(im, x0 - 8, y0, W + 10, y0 + 14, 0, mix((140, 88, 66), INK, .42 - .04 * k))
    line(im, (300, 640), (1700, 30), (110, 66, 52), 16); [line(im, (330 + 170 * k, 626 - 74 * k), (330 + 170 * k, 860 - 74 * k), (84, 50, 44), 9) for k in range(8)]; layer(im, .22, lambda v: poly(v, [(W, 0), (1660, 0), (1180, 560), (W, 330)], (255, 200, 120))); return im
def escur(im, u=0.0, q=0.0, mood='medo'):
    """escada escura; q 0 a 1 = quanto o personagem já subiu"""
    im[:] = _escur(); k = lerp(.4, 6.0, q); n = math.floor(k); y = 900 - 74 * (n + eio(ramp(k - n, .55, .45))); gm(im, 240 + 170 * k + 90, y, .98, 'camilo', 'ergue', u, mood, 1, anda=.7 if 0 < q < 1 else 0, mD=(66, -250))
def casac(im, x, y, s=1.0, luz=0.0, ab=0.0, fechada=True):
    """casa da cartomante: sobrado estreito com as janelas fechadas (base em y)"""
    c = (150, 96, 116); f = lambda a: x + a * s; g = lambda b: y + b * s; rrect(im, f(-210), g(-640), f(210), y, 0, c); rrect(im, f(-226), g(-664), f(226), g(-630), 4, mix(c, WHITE, .3)); poly(im, [(f(-226), g(-660)), (f(226), g(-660)), (f(170), g(-730)), (f(-170), g(-730))], (120, 58, 56)); rrect(im, f(-210), g(-350), f(210), g(-334), 0, mix(c, INK, .25))
    for a, b in ((-110, -590), (110, -590), (110, -290)):
        rrect(im, f(a - 62), g(b - 10), f(a + 62), g(b + 200), 6, mix(c, WHITE, .4)); rrect(im, f(a - 50), g(b), f(a + 50), g(b + 190), 4, (54, 70, 74) if fechada else (255, 218, 130)); [line(im, (f(a - 44), g(b + 14 + 17 * k)), (f(a + 44), g(b + 14 + 17 * k)), (84, 106, 108), 6 * s) for k in range(11) if fechada]; line(im, (f(a), g(b)), (f(a), g(b + 190)), (34, 46, 50), 7 * s) if fechada else None
    rrect(im, f(-172), g(-300), f(-46), y, 6, mix(c, WHITE, .4)); rrect(im, f(-160), g(-288), f(-58), y, 3, mix((30, 16, 26), (255, 190, 90), luz)); w_ = 102 * (1 - .7 * ab); poly(im, [(f(-160), g(-288)), (f(-160 + w_), g(-288 + 16 * ab)), (f(-160 + w_), g(16 * ab)), (f(-160), y)], (76, 40, 44)); circ(im, (f(-160 + w_ - 16), g(-140)), 7 * s, OURO)
def cavalz(im, x, y, s=1.0, t=0.0, anda=1.0, c=(136, 84, 54)):
    """cavalo a trote, virado para a direita (cascos em y)"""
    ph = t * 9; b = 5 * abs(math.sin(ph)) * anda * s; F = lambda a, h: (x + a * s, y + h * s - b)
    for j, a in enumerate((-78, -56, 62, 84)): z = 26 * math.sin(ph + (0, 3.1, 3.1, 0)[j]) * anda; pline(im, [F(a, -96), F(a + z * .5 + 5, -52), (x + (a + z) * s, y - 10 * max(0, math.cos(ph + (0, 3.1, 3.1, 0)[j])) * anda * s)], mix(c, INK, .3 * (j % 2 == 0)), 19 * s)
    ell(im, F(0, -122), 112 * s, 44 * s, c); poly(im, [F(62, -148), F(120, -236), F(164, -214), F(110, -96)], c); ell(im, F(170, -218), 50 * s, 24 * s, c, 26); poly(im, [F(128, -236), F(136, -270), F(150, -236)], c); pline(im, [F(66, -154), F(96, -200), F(126, -244)], (44, 26, 26), 17 * s); circ(im, F(162, -228), 5 * s, INK); pline(im, [F(-106, -134), F(-140, -112), F(-142 + 8 * math.sin(ph), -62)], (44, 26, 26), 15 * s); pline(im, [F(196, -206), F(120, -196)], (60, 30, 30), 5 * s)
def tilb(im, x, y, s=1.0, t=0.0, anda=1.0, mood='medo'):
    """tílburi: carro leve de duas rodas, um cavalo, um passageiro e o cocheiro"""
    m = (92, 34, 48); cx = x - 190 * s; j = 3 * math.sin(t * 14) * anda * s; line(im, (cx - 10 * s, y - 118 * s + j), (x + 210 * s, y - 128 * s), (70, 44, 36), 11 * s)
    gm(im, cx - 26 * s, y - 66 * s + j, .72 * s, 'camilo', 'cint', t, mood, 1); gm(im, cx + 60 * s, y - 52 * s + j, .68 * s, 'cocheiro', 'livro', t, 'neutro', 1, chapeu=True); poly(im, [(cx - 110 * s, y - 210 * s + j), (cx - 70 * s, y - 210 * s + j), (cx - 40 * s, y - 150 * s + j), (cx + 110 * s, y - 150 * s + j), (cx + 122 * s, y - 92 * s + j), (cx - 90 * s, y - 92 * s + j)], m); pline(im, [(cx - 104 * s, y - 206 * s + j), (cx - 116 * s, y - 330 * s + j), (cx - 40 * s, y - 366 * s + j), (cx + 60 * s, y - 356 * s + j)], (44, 24, 34), 22 * s)
    a0 = t * 6 * anda; circ(im, (cx, y - 82 * s), 82 * s, (52, 30, 32), 13 * s); [line(im, (cx, y - 82 * s), (cx + 78 * s * math.cos(a0 + k * .785), y - 82 * s + 78 * s * math.sin(a0 + k * .785)), (110, 70, 50), 6 * s) for k in range(8)]; circ(im, (cx, y - 82 * s), 15 * s, OURO); cavalz(im, x + 170 * s, y, s, t, anda); pline(im, [(cx + 74 * s, y - 196 * s + j), (x + 120 * s, y - 210 * s), (x + 300 * s, y - 206 * s)], (60, 30, 30), 4 * s)
def carroc(im, x, y, s=1.0, q=1.0, t=0.0):
    """carroça tombada, com sacos no chão; q = quanto já caiu"""
    a = 24 * eio(q); f = lambda p: xf(p, x, y - 80 * s, s, a); m = (156, 104, 62); poly(im, f([(-210, -70), (190, -70), (170, 20), (-190, 20)]), m); [line(im, *f([(-204, -70 + 30 * k), (186, -70 + 30 * k)]), mix(m, INK, .3), 5 * s) for k in (1, 2)]; line(im, *f([(180, -10), (340, 24)]), mix(m, INK, .25), 14 * s)
    for p, r in ((f([(-90, 40)])[0], 76), ((x + 150 * s, y - 24 * s), 72)): ell(im, p, r * s, (r if p[0] < x else 22) * s, (74, 46, 38)); ell(im, p, (r - 14) * s, ((r - 14) if p[0] < x else 12) * s, mix(m, WHITE, .1)); circ(im, p, 12 * s, (74, 46, 38)); [line(im, p, (p[0] + (r - 8) * s * math.cos(b), p[1] + (r - 8) * (1 if p[0] < x else .25) * s * math.sin(b)), (74, 46, 38), 6 * s) for b in np.linspace(0, 5.5, 8)]
    [saco(im, x + a_ * s, y + b_ * s, .7 * s, '') for a_, b_ in ((250, 10), (350, 22), (300, 40)) if q > .6]
@lru_cache(2)
def _repart():
    im = np.zeros((H, W, 3), np.uint8); im[:] = (74, 98, 92); bgfill(im, (92, 60, 46), 640, 700); bgfill(im, (112, 76, 56), 700, H); [line(im, (0, y), (W, y), (96, 64, 48), 4) for y in range(740, H, 44)]
    for x in (120, 1380): rrect(im, x, 110, x + 420, 640, 6, (98, 62, 46)); [(rrect(im, x + 18, y, x + 402, y + 110, 2, (62, 38, 34)), [rrect(im, x + 26 + 37 * k, y + 14 + (k * 7) % 20, x + 58 + 37 * k, y + 110, 2, ((190, 160, 110), (140, 60, 60), (210, 190, 150), (90, 110, 100))[k % 4]) for k in range(10)]) for y in (130, 256, 382, 508)]
    return im
def repart(im, u=0.0, rel=True):
    im[:] = _repart(); _E.relogio(im, 960, 210, 78, u * .5) if rel else None
def balcao(im, x=960, y=700, w=1100): rrect(im, x - w / 2, y, x + w / 2, y + 40, 8, (150, 98, 66)); rrect(im, x - w / 2 + 30, y + 40, x + w / 2 - 30, y + 230, 4, (118, 74, 52)); [rrect(im, x - w / 2 + 60 + k * 250, y + 66, x - w / 2 + 270 + k * 250, y + 200, 6, (134, 86, 60)) for k in range(int((w - 60) // 250))]; [rrect(im, x + w / 2 - 230, y - 14 - 13 * k, x + w / 2 - 90 + 6 * (k % 2), y - 2 - 13 * k, 2, mix(CREME, INK, .06 * (k % 2))) for k in range(6)]
@lru_cache(2)
def _gloria():
    im = np.concatenate([np.array(grad((74, 150, 200), (252, 214, 160), 520)), np.array(grad((60, 150, 176), (24, 96, 130), H - 520))]); layer(im, .3, lambda v: circ(v, (1360, 470), 170, (255, 244, 200))); circ(im, (1360, 470), 84, (255, 244, 206)); poly(im, [(0, 520), (120, 440), (260, 470), (380, 330), (450, 230), (520, 210), (590, 270), (640, 430), (760, 480), (900, 520)], (70, 104, 122)); poly(im, [(520, 520), (640, 470), (820, 460), (980, 520)], (60, 90, 104)); bgfill(im, (60, 150, 176), 518, 530); return im
def gloria(im, u=0.0):
    im[:] = _gloria(); [line(im, (1360 - 90 + 20 * math.sin(k * 2 + u * 2), 540 + 26 * k), (1360 + 90 + 20 * math.sin(k + u * 2), 540 + 26 * k), (255, 236, 190), 5) for k in range(8)]; [arc(im, (100 + 230 * k + 14 * math.sin(u + k), 600 + 40 * (k % 3)), 44, 9, 200, 340, (150, 210, 220), 5) for k in range(8)]
    [pline(im, [(x + 30 * u % 40 - 26, y - 8), (x + 30 * u % 40, y), (x + 30 * u % 40 + 26, y - 8)], WHITE, 5) for x, y in ((820, 200), (900, 250), (1660, 180))]; bgfill(im, (196, 178, 150), 760, H); bgfill(im, (228, 214, 190), 752, 776); [rrect(im, 40 + 150 * k, 690, 64 + 150 * k, 756, 4, (228, 214, 190)) for k in range(13)]; rrect(im, 0, 680, W, 698, 2, (228, 214, 190))
@lru_cache(2)
def _portav():
    im = np.array(grad((60, 60, 110), (196, 130, 120))); rrect(im, 520, 120, 1400, 760, 0, (222, 206, 186)); poly(im, [(490, 130), (1430, 130), (1350, 40), (570, 40)], (128, 66, 60)); [(rrect(im, x - 74, 260, x + 74, 560, 8, WHITE), rrect(im, x - 60, 274, x + 60, 552, 4, (64, 64, 90)), [line(im, (x - 60, y), (x + 60, y), WHITE, 6) for y in (366, 458)], line(im, (x, 274), (x, 552), WHITE, 6)) for x in (650, 1270)]
    for k in range(6): rrect(im, 780 - 26 * k, 620 + 34 * k, 1140 + 26 * k, 660 + 34 * k, 0, mix((206, 198, 190), INK, .05 * k)); line(im, (780 - 26 * k, 621 + 34 * k), (1140 + 26 * k, 621 + 34 * k), WHITE, 4)
    bgfill(im, (54, 88, 70), 822, H); bgfill(im, (54, 88, 70), 720, 822, 0, 640); bgfill(im, (54, 88, 70), 720, 822, 1280, W); [ell(im, (x, 730), 90, 70, (44, 100, 74)) for x in (60, 220, 400, 1530, 1700, 1870)]; return im
def portav(im, u=0.0, ab=0.0, vil=False, mood='raiva'):
    """casa de Vilela: seis degraus de pedra e porta (a porta abre com ab)"""
    im[:] = _portav(); rrect(im, 846, 250, 1074, 622, 8, WHITE); rrect(im, 862, 266, 1058, 622, 4, (20, 12, 24))
    if vil and ab > .2: layer(im, clamp(ab * 1.4 - .3), lambda v: gm(v, 960, 634, .92, 'vilela', 'aponta' if vil == 2 else 'pe', u, mood, 1))
    if ab < .98: w_ = 196 * (1 - .82 * ab); poly(im, [(862, 266), (862 + w_, 266 + 14 * ab), (862 + w_, 622 + 14 * ab), (862, 622)], (92, 44, 48)); [rrect(im, 862 + 18 * w_ / 196, y, 862 + w_ - 18 * w_ / 196, y + 130, 4, (112, 58, 58)) for y in (300, 460)]; circ(im, (862 + w_ * .88, 450), 8, OURO)
    for e in (-1, 1):
        for k in range(9): X = 960 + e * (330 + 74 * k); line(im, (X, 610), (X, 830), (28, 26, 40), 9); poly(im, [(X - 9, 612), (X + 9, 612), (X, 584)], (28, 26, 40))
        [line(im, (960 + e * 330, y), (960 + e * 960, y), (28, 26, 40), 8) for y in (650, 800)]
def canape(im, x, y, s=1.0, c=(96, 34, 56)): [rrect(im, x + e * 250 * s - 12 * s, y - 40 * s, x + e * 250 * s + 12 * s, y, 5, (74, 46, 38)) for e in (-1, 1)]; rrect(im, x - 290 * s, y - 250 * s, x + 290 * s, y - 60 * s, 60 * s, mix(c, INK, .25)); rrect(im, x - 290 * s, y - 130 * s, x + 290 * s, y - 34 * s, 24 * s, c); [rrect(im, x + e * 290 * s - 34 * s, y - 180 * s, x + e * 290 * s + 34 * s, y - 34 * s, 30 * s, mix(c, WHITE, .1)) for e in (-1, 1)]
def saletaz(im, u=0.0, luz=1.0):
    """saleta interior, escura e vazia: só o canapé, um xale caído e uma carta no chão"""
    im[:] = grad((14, 8, 20), (40, 20, 36)); [rrect(im, x, 0, x + 50, 700, 0, (24, 13, 30)) for x in range(0, W, 110)]; bgfill(im, (30, 17, 26), 700, H); layer(im, .16 * luz, lambda v: poly(v, [(300, 0), (520, 0), (1500, 900), (700, 900)], (220, 200, 220))); canape(im, 1080, 790, 1.15, (70, 26, 46)); poly(im, [(1010, 560), (1200, 580), (1230, 700), (1300, 800), (1150, 846), (1060, 740), (980, 690)], (136, 46, 116)); [line(im, (1150 + 22 * k, 842 - 7 * k), (1146 + 24 * k, 870 - 7 * k), (190, 110, 170), 4) for k in range(7)]; cartab(im, 700, 812, 104, 4, 0, 62)
def mapario(im, u=0.0, q=0.0, ats=(0, 0, 0, 0), sel=None):
    """trajeto da história no Rio, sem escala"""
    im[:] = (226, 208, 170); r = np.random.RandomState(5); [circ(im, (r.uniform(0, W), r.uniform(0, H)), r.uniform(1, 3), (206, 186, 146)) for _ in range(260)]; sea = [(W, 60), (1500, 150), (1290, 230), (1200, 360), (1270, 470), (1440, 540), (1560, 640), (1500, 760), (1620, 860), (W, 900)]; poly(im, sea, (112, 178, 190)); pline(im, sea[1:-1], (70, 130, 146), 7)
    [poly(im, [(x - 70 * s, y), (x, y - 100 * s), (x + 70 * s, y)], (150, 160, 110)) for x, y, s in ((180, 760, 1.2), (330, 800, 1), (700, 820, .8), (240, 360, .8))]; P_ = [(370, 510), (690, 530), (1060, 560), (1330, 730)]; pts = [lp2(P_[j], P_[j + 1], k / 14) for j in range(3) for k in range(14)] + [P_[-1]]; pts = [(x, y + 26 * math.sin(i * .45)) for i, (x, y) in enumerate(pts)]; n = int(q * (len(pts) - 1)) + 1; [circ(im, p, 8, (150, 40, 60)) for p in pts[:n]]
    for k, (nm, sb, dy) in enumerate((('RUA DOS BARBONOS', 'os encontros', -158), ('RUA DA GUARDA VELHA', 'a cartomante', 92), ('GLÓRIA', 'o mar', -158), ('BOTAFOGO', 'a casa de Vilela', 76))):
        z = P(u, ats[k]); x, y = pts[14 * k if k < 3 else -1]; _E.pinm(im, x, y, 1.0 * back(ramp(u, ats[k], .45)) if z > .02 else 0, PCOL[(0, 4, 1, 3)[k]]); layer(im, z, lambda v: rrect(v, x - 190, y + dy - 46, x + 190, y + dy + 50, 14, FUNDO)); T(im, nm, x, y + dy - 16, 38, WHITE, 'anton', z, maxw=350); T(im, sb, x, y + dy + 26, 28, OURO, 'it', z)
    T(im, 'mapa ilustrativo, sem escala', 1690, 150, 24, (60, 90, 100), 'it')
# ---------- gente e coisas ----------
def medc(im, x, y, r, q='rita', mood='neutro', t=0.0, c=OURO, bg=None, d=1, dx=0.0):
    """retrato redondo com o busto de qualquer personagem de GM"""
    R_ = int(r); cv = np.zeros((2 * R_, 2 * R_, 3), np.uint8); cv[:] = bg or mix(GM[q]['c'], CREME, .55); s = r / 78; gm(cv, R_, R_ + 300 * s, s, q, 'pe', t, mood, d, dx=dx); m = np.zeros((2 * R_, 2 * R_, 3), np.uint8); circ(m, (R_, R_), R_ - 2, (255, 255, 255)); blit(im, np.dstack([cv, m[..., 0]]), x, y); circ(im, (x, y), r, c, max(4, r * .07))
def tria(im, x, y, s=1.0, u=9.0, ats=(0, 0, 0), am=0.0, t=0.0, moods=('riso', 'neutro', 'riso'), nomes=True):
    """triângulo: Rita em cima, Vilela à esquerda, Camilo à direita"""
    p = [(x, y - 200 * s), (x - 330 * s, y + 170 * s), (x + 330 * s, y + 170 * s)]; q = [P(u, a) for a in ats]
    layer(im, min(q[0], q[1]), lambda v: line(v, p[0], p[1], OURO, 13 * s)); layer(im, min(q[1], q[2]), lambda v: line(v, p[1], p[2], (90, 180, 190), 13 * s)); a_ = min(q[0], q[2]) * P(u, am)
    if a_ > .02: dash(im, p[0], p[2], (240, 80, 120), 13 * s, 24, t * 40); coramor(im, (p[0][0] + p[2][0]) / 2, (p[0][1] + p[2][1]) / 2, .5 * s * (1 + .08 * math.sin(t * 6)))
    for k, (n, c) in enumerate((('rita', OURO), ('vilela', OURO), ('camilo', (90, 180, 190)))):
        if q[k] > .05: medc(im, *p[k], 118 * s * q[k], n, moods[k], t + k, c); (chip(im, n.upper(), p[k][0], p[k][1] + 128 * s, FUNDO, WHITE, int(40 * s), q[k]) if nomes else None)
    layer(im, min(q[0], q[1]), lambda v: T(v, 'casamento', (p[0][0] + p[1][0]) / 2 - 130 * s, (p[0][1] + p[1][1]) / 2 - 26 * s, int(34 * s), OURO, 'bold')); layer(im, min(q[1], q[2]), lambda v: T(v, 'amizade', x, y + 212 * s, int(34 * s), (150, 220, 226), 'bold'))
def beng(im, x, y, s=1.0, a=20): f = lambda p: xf(p, x, y, s, a); line(im, *f([(0, -150), (0, 170)]), (74, 40, 34), 15 * s); pline(im, f([(0, -150), (4, -186), (34, -200), (62, -184), (64, -160)]), OURO, 17 * s); line(im, *f([(0, -128), (0, -108)]), OURO, 19 * s); line(im, *f([(0, 156), (0, 176)]), OURO, 17 * s)
def orel(im, x, y, s=1.0, c=(236, 192, 154)):
    """orelha"""
    f = lambda P_: [(x + a * s, y + q * s) for a, q in P_]; dk = mix(c, INK, .38); ell(im, (x, y - 34 * s), 78 * s, 82 * s, c); poly(im, f([(-76, -20), (76, -14), (60, 40), (36, 78), (10, 100), (-20, 98), (-40, 70), (-60, 30)]), c); ell(im, (x - 8 * s, y + 78 * s), 36 * s, 34 * s, c)
    arc(im, (x + 2 * s, y - 34 * s), 52 * s, 56 * s, 190, 380, dk, 11 * s); pline(im, f([(51, -16), (44, 10), (24, 30), (12, 56)]), dk, 11 * s); arc(im, (x - 6 * s, y - 8 * s), 26 * s, 34 * s, 200, 400, dk, 10 * s)
def alian(im, x, y, r): circ(im, (x, y), r, OURO, r * .24); arc(im, (x, y), r * 1.02, r * 1.02, 200, 260, WHITE, r * .07)
def pensab(im, x, y, w, h, de, q, fn=None, c=(236, 232, 246)):
    """balão de pensamento com desenho dentro"""
    if q <= .02: return
    def f(v):
        ell(v, (x, y), w / 2, h / 2, c); [ell(v, (x + w * .42 * math.cos(a), y + h * .40 * math.sin(a)), w * .16, h * .19, c) for a in np.linspace(0, 5.6, 9)]; [circ(v, lp2((x, y + h * .5), de, z), r, c) for z, r in ((.25, 22), (.6, 14), (.9, 8))]
        if fn: fn(v)
    layer(im, q, f)
def ferrad_(im, x, y, s=1.0): arc(im, (x, y), 46 * s, 56 * s, 130, 410, (150, 160, 180), 20 * s)
def gatop(im, x, y, s=1.0): ell(im, (x, y), 44 * s, 36 * s, INK); circ(im, (x, y - 46 * s), 30 * s, INK); [poly(im, [(x + e * 26 * s, y - 56 * s), (x + e * 22 * s, y - 92 * s), (x + e * 4 * s, y - 70 * s)], INK) for e in (-1, 1)]; [circ(im, (x + e * 11 * s, y - 48 * s), 6 * s, YELLOW) for e in (-1, 1)]; pline(im, [(x + 40 * s, y + 20 * s), (x + 76 * s, y + 4 * s), (x + 72 * s, y - 40 * s)], INK, 11 * s)
