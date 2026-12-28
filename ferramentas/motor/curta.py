from render import *
from captions import CURTA
def al(fn, d, **kw): return lambda im, u, w: fn(im, u, lambda x, k=0: w(*(lambda y: y if isinstance(y, tuple) else (y, k))(d.get(x, x))), **kw)
def u0(im, u, w): room(im, u, lerp(850, 745, eio(ramp(u, .2, 4))), eio(ramp(u, w('moveis') - .5, 1.4))); pop(im, 'SALVE OS MÓVEIS!', 700, 190, 104, YELLOW, u, w('salvar')) if u < w('aquecimento') - .5 else pop(im, 'AQUECIMENTO GLOBAL?', 740, 190, 104, YELLOW, u, w('aquecimento') - .3)
def u1(im, u, w): p3(im, u, w); T(im, 'apresentação: Gaby Amarantos', 810, 348, 34, WHITE, 'bold', P(u, w('gaby')))
def u2(im, u, w):
    head(im, 'EM CINCO PASSOS', u, .1, YELLOW, 190, 110)
    for k, (s, c) in enumerate(zip(('A CAUSA', 'O EFEITO', 'A DESIGUALDADE', 'A AÇÃO', 'DOIS CAMINHOS'), (RED, CYAN, YELLOW, GREEN, LILAC))): q = P(u, .5 + .22 * k); x = 310 + 325 * k; card(im, x - 150, 360, x + 150, 690, c, q); T(im, str(k + 1), x, 480, 170, c, 'anton', q); T(im, s, x, 625, 54, WHITE, 'anton', q, maxw=270)
def u3(im, u, w):
    cx, cy = 640, 560; layer(im, P(u, w('cobertor') - .3), lambda v: blanket(v, cx, cy, 270, 3, (250, 170, 110), u)); globe(im, cx, cy, 215, -50 + u * 6); sun(im, 230, 250, 60, u); q = (u * .5) % 1; arrow(im, (300, 305), lp2((300, 305), (470, 420), .4 + .6 * q), YELLOW, 9, 30)
    if u > w('gas') - .2: [co2(im, cx + 330 * math.cos(a), cy + 330 * math.sin(a), .85 * P(u, w('gas') + .08 * j), math.degrees(a) + 90) for j, a in enumerate(np.linspace(-2.9, -.25, 7) + .03 * math.sin(u))]
    T(im, 'gás carbônico', 1370, 260, 50, WHITE, 'bold', P(u, w('gas'))); pop(im, 'COBERTOR', 1370, 370, 110, ORANGE, u, w('cobertor')); pop(im, 'EFEITO ESTUFA', 1370, 560, 120, YELLOW, u, w('efeito')); pchip(im, 'É NATURAL', 1370, 710, GREEN, u, w('natural'), 56)
def u5(im, u, w):
    head(im, 'EFEITOS MAIS SEVEROS', u, .1)
    def storm(v, x): cloud(v, x, 400, 1.15); rain(v, u, x - 130, 460, x + 130, 615, 30, v=800); bolt(v, x, 545, .9)
    def hot(v, x): sun(v, x - 40, 470, 78, u); thermo(v, x + 110, 350, 600, 17, .9)
    for k, (s, tw, c, fn) in enumerate((('SECAS', 'secas', YELLOW, lambda v, x: lug(v, 'int', x, 650, u, 1.35, True)), ('TEMPESTADES', 'tempestades', CYAN, storm), ('CALOR', 'calor', RED, hot))): x = 380 + 580 * k; q = P(u, w(tw) - .2); card(im, x - 250, 260, x + 250, 730, c, q, lambda v, fn=fn, x=x: fn(v, x)); T(im, s, x, 690, 66, c, 'anton', q)
    pchip(im, 'E A ENCHENTE DENTRO DE CASA', 960, 802, BLUE, u, w('enchente'), 48, WHITE)
def u6(im, u, w):
    layer(im, P(u, .1) * (1 - P(u, w('vida') - .4)), lambda v: (globe(v, 960, 400, 190, -50 + u * 8, hot=.6), T(v, 'NÃO É PROBLEMA DISTANTE', 960, 720, 104, WHITE, 'anton'))); head(im, 'A VIDA DE BRASILEIROS', u, w('vida') - .1)
    for k, (s, key, tw, c) in enumerate((('LITORAL', 'mar', 'litoral', CYAN), ('INTERIOR', 'int', 'interior', YELLOW), ('PERIFERIA', 'per', 'periferia', ORANGE), ('FLORESTA', 'flo', 'floresta', GREEN))): x = 330 + k * 420; q = P(u, w(tw) - .2); card(im, x - 190, 260, x + 190, 780, c, q, lambda v, key=key, x=x: lug(v, key, x, 650, u, 1.25)); T(im, s, x, 718, 64, c, 'anton', q)
def u8(im, u, w):
    comunidade(im, 1360, 800, .98); camera(im, 420, 330, 1.5, u); T(im, 'quem mora lá fala', 440, 500, 44, WHITE, 'it', P(u, w('moradores'))); pchip(im, 'PARAISÓPOLIS', 440, 620, ORANGE, u, w('paraisopolis'), 58); pchip(im, 'JARDIM COLOMBO', 440, 740, CYAN, u, w('jardim'), 58); pop(im, 'SÃO PAULO', 1360, 215, 110, YELLOW, u, w('sao'))
def u11(im, u, w):
    b = w('brasil') - .4; layer(im, 1 - P(u, b, .3), lambda v: f41(v, u, w))
    if u > b: layer(im, P(u, b, .4), lambda v: al(f43, {'42': 'maior', 'mudanca': 'fonte'}, lab='mudança de uso da terra, 2024')(v, u, w))
def u12(im, u, w):
    q = P(u, w('causa') - .3); off = u > w('cortando') + .8; card(im, 190, 310, 900, 800, ORANGE, q, lambda v: (factory(v, 540, 660, 1.35, u, not off), T(v, 'ATACAR A CAUSA', 545, 740, 72, ORANGE, 'anton')))
    q = P(u, w('como') - .1); on = 1 - eio(ramp(u, w('torneira') - .4, 1)); card(im, 1020, 310, 1730, 800, CYAN, q, lambda v: (faucet(v, 1400, 460, 1.25, on, u, 120), T(v, 'FECHAR A TORNEIRA', 1375, 740, 72, CYAN, 'anton'))); pop(im, 'MITIGAÇÃO', 960, 185, 140, ORANGE, u, w('mitigacao'))
def u13(im, u, w):
    pop(im, 'ADAPTAÇÃO', 960, 185, 140, CYAN, u, w('adaptacao')); q = P(u, w('efeitos') - .3)
    def f(v):
        a, b, c = P(u, w('alerta')), P(u, w('drenagem')), P(u, w('moradia')); alertph(v, 300, 500, u, .34 * max(.05, a)) if a > .05 else None; layer(v, b, lambda z: (circ(z, (540, 510), 84, GREY), circ(z, (540, 510), 66, INK), water(z, 520, u, CYAN, 1, 486, 594, 560, 4))); house(v, 780, 600, 1.35 * max(.03, c), ORANGE) if c > .03 else None; T(v, 'LIDAR COM O EFEITO', 545, 740, 72, YELLOW, 'anton')
    card(im, 190, 310, 900, 800, YELLOW, q, f); q = P(u, w('como') - .1); s = ramp(u, w('secar'), 2.5)
    def g(v): x = 1360 + 90 * math.sin(u * 3); bgfill(v, (92, 98, 110), 660, 680, 1080, 1670); ell(v, (1375, 658), 230 * (1 - .75 * s), 15, CYAN); line(v, (x + 44, 400), (x, 620), BROWN, 12); poly(v, [(x - 48, 662), (x + 48, 662), (x + 20, 612), (x - 20, 612)], WHITE); person(v, x + 100, 570, 1.25, GREEN, SKINS[0]); T(v, 'SECAR O CHÃO', 1375, 740, 72, CYAN, 'anton')
    card(im, 1020, 310, 1730, 800, CYAN, q, g)
def u14(im, u, w): f26(im, u, w); pop(im, 'E DESIGUAL', 960, 170, 100, WHITE, u, w('desigual')); pchip(im, 'DÁ PARA AGIR', 960, 290, GREEN, u, w('agir'), 54)
def u15(im, u, w):
    pop(im, 'DOCUMENTÁRIO', 960, 175, 130, YELLOW, u, w('documentario')); T(im, 'trata do mundo real', 960, 285, 46, WHITE, 'it', P(u, w('mundo')))
    for k, (s, tw, c) in enumerate((('ESPECIALISTAS', 'especialistas', CYAN), ('MORADORES', 'moradores', ORANGE))): x = 590 + 740 * k; q = P(u, w(tw)); card(im, x - 320, 350, x + 320, 700, c, q, lambda v, k=k, x=x, c=c: [person(v, x - 120 + 120 * j, 540, 1.15, WHITE if k == 0 else PCOL[j + 1], SKINS[(j * 2 + k) % 5]) for j in range(3)]); T(im, s, x, 645, 68, c, 'anton', q)
    pchip(im, 'NÃO É NEUTRO: TEM PONTO DE VISTA', 960, 785, RED, u, w('neutro'), 52, WHITE)
CS = Scene('curta', 'CURTA', [s for _, s in CURTA], shots([(0, u0), (1, u1), (2, u2), (3, u3), (4, al(f13, {'mais': 'engrossa', 'gas': 'engrossa', 'desmatamento': 'desmatar'}, last=('AQUECIMENTO GLOBAL', 'aquecimento'))), (5, u5), (6, u6), (7, al(f33, {'transtorno': 'estrago', 'arvores': 'estrago', 'casa': 'mais'}, lab='MAIS RISCO')), (8, u8), (9, f35), (10, f51), (11, u11), (12, u12), (13, u13), (14, u14), (15, u15)]))
CS.starts = [x - .6 - .15 * i for i, x in enumerate(CS.starts)]; CS.voice = [(x, k) for x, (_, k) in zip(CS.starts, CS.voice)]; CS.dur -= 1.2 + .15 * (len(CS.starts) - 1)
