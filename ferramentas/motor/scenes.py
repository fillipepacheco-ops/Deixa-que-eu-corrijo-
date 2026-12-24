from engine import *
import wave, unicodedata
from captions import QUIZ, CAPS
GAP, LEAD, TAIL = .55, .9, 1.5
def vdur(key): w = wave.open(f'voz/{key}.wav'); return w.getnframes() / w.getframerate()
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
@lru_cache(None)
def words(key): return [(norm(w['w']), w['t']) for w in json.load(open(f'voz/{key}.json'))]
@lru_cache(None)
def wt(key, word, n=0):
    k = [t for w, t in words(key) if w.startswith(norm(word))] or [t for w, t in words(key) if norm(word) in w]
    if len(k) <= n: raise KeyError(f'{key}: {word} {[w for w, _ in words(key)]}')
    return k[n]
class Scene:
    def __init__(self, key, tag, caps, vis, fixed=None, color=PURPLE):
        self.key, self.tag, self.caps, self.vis, self.color = key, tag, caps, vis, color; self.starts, self.voice = [], []; t = LEAD
        for i, c in enumerate(caps): self.starts.append(t); self.voice.append((t, f'{key}_{i}')); t += vdur(f'{key}_{i}') + GAP
        self.capend = t - GAP; self.dur = fixed if fixed else self.capend + TAIL
def shots(lst):
    def vis(fr, t, sc):
        for n, (i0, fn) in enumerate(lst):
            s = sc.starts[i0]; a0 = .1 if n == 0 else s - .1; e = sc.starts[lst[n + 1][0]] - .45 if n + 1 < len(lst) else sc.dur + 1; a = win(t, a0, e)
            if a > 0:
                w = lambda word, k=0, i0=i0: wt(f'{sc.key}_{i0}', word, k) - .08
                layer(fr, a, lambda im: fn(im, t - s, w))
    return vis
P = lambda u, a, d=.6: eo(ramp(u, a, d))
STOPS = ['O PLANETA COM FEBRE', 'O RISCO NA PORTA DE CASA', 'QUEM PAGA A CONTA?', 'DE ONDE VEM O CARBONO', 'TRÊS VERBOS PARA AGIR', 'DÁ PARA REVERTER?']
PCOL = [RED, CYAN, YELLOW, ORANGE, GREEN, LILAC]
SKY = (20, 34, 56)
def bgfill(im, c, y0=0, y1=H, x0=0, x1=W): cv2.rectangle(im, (int(x0), int(y0)), (int(x1), int(y1)), c, -1)
@lru_cache(8)
def grad(c1, c2, h=H): g = np.linspace(0, 1, h)[:, None, None]; return np.repeat((np.array(c1) * (1 - g) + np.array(c2) * g).astype(np.uint8), W, 1)
def sky(im, c1, c2): im[:] = grad(c1, c2)
def stop(num):
    def fn(im, u, w):
        u += .8; c = PCOL[num - 1]
        for k in range(4): q = (u * .45 + k / 4) % 1; circ(im, (960, 285), 120 + 620 * q, mix(c, BG, .35 + .65 * q), 6)
        rrect(im, 320, 380, 1600, 740, 40, DARK); rrect(im, 320, 380, 1600, 740, 40, c, 6)
        warn(im, 960 + (7 * math.sin(u * 45) if u % 1.5 < .4 else 0), 262, 1.2 * max(.05, back(ramp(u, .1, .5))), c)
        pop(im, f'ALERTA {num}', 960, 470, 84, c, u, .4); pop(im, STOPS[num - 1], 960, 610, 130, WHITE, u, .8, maxw=1200)
        for k in range(6): x = 710 + k * 100; circ(im, (x, 806), 20, PCOL[k] if k < num else MID); T(im, str(k + 1), x, 806, 24, INK if k < num else GREY)
    return fn
def head(im, s, u, at=0, color=WHITE, y=165, size=74): pop(im, s, 960, y, size, color, u, at, maxw=1700)
def card(im, x0, y0, x1, y1, c, q, fn=None, bw=5, fill=DARK):
    def f(v):
        rrect(v, x0, y0, x1, y1, 28, fill); rrect(v, x0, y0, x1, y1, 28, c, bw)
        if fn: fn(v)
    layer(im, q, f)
def cols(im, u, items, y0=270, y1=790, size=62, gap=36, x0=130, x1=1790, dy=62):
    """cartões lado a lado: (rótulo, instante, cor, desenho(v, x, meio), sub)"""
    n = len(items); wd = (x1 - x0 - gap * (n - 1)) / n
    for k, it in enumerate(items):
        x = x0 + wd / 2 + k * (wd + gap); q = P(u, it[1] - .15); sub = it[4] if len(it) > 4 else None; yy = y1 - (max(dy + 44, 76 + size * .68) if sub else dy)
        card(im, x - wd / 2, y0, x + wd / 2, y1, it[2], q, lambda v, it=it, x=x: it[3](v, x) if it[3] else None); T(im, it[0], x, yy, size, it[2], 'anton', q, maxw=int(wd - 40))
        if sub: T(im, sub, x, y1 - 50, 34, WHITE, 'med', q, maxw=int(wd - 36))
# ---------- abertura ----------
def v_intro(fr, t, sc):
    sky(fr, (16, 28, 46), (74, 34, 44)); [cloud(fr, x + 24 * math.sin(t * .4 + x), y, s, c) for x, y, s, c in ((1180, 130, 1.5, (70, 84, 104)), (1640, 110, 1.7, (58, 72, 92)), (1420, 70, 1.4, (84, 98, 118)))]
    if 2.2 < t % 4.2 < 2.42: bolt(fr, 1560, 300, 1.7); fr[:] = cv2.convertScaleAbs(fr, alpha=1.3, beta=14)
    comunidade(fr, 1440, 950, 1.05); water(fr, lerp(1010, 890, eio(ramp(t, 1, 8))), t); rain(fr, t, 760, 0, W, H, 170); x = 520
    pop(fr, 'CLIMA', x, 270, 250, WHITE, t, .5); pop(fr, 'DE RISCO', x, 520, 210, YELLOW, t, .9); T(fr, 'Eduardo Rajabally', x, 678, 54, WHITE, 'bold', P(t, 1.8)); T(fr, 'documentário  ·  Brasil, 2023', x, 744, 36, LILAC, 'med', P(t, 2.1)); chip(fr, 'PAS UnB  ·  1ª ETAPA  ·  AUDIOVISUAL', x, 830, PURPLE, size=32, alpha=P(t, 2.5))
# ---------- a pergunta ----------
def room(im, u, lvl, lift=0.0, dark=True):
    bgfill(im, (46, 58, 84)); bgfill(im, (70, 54, 52), 760); rrect(im, 1390, 130, 1750, 390, 6, (12, 22, 40)); v = im[130:390, 1390:1750]; rain(v, u, 0, 0, 360, 260, 40, v=900); rrect(im, 1390, 130, 1750, 390, 6, SILVER, 12); line(im, (1570, 130), (1570, 390), SILVER, 8)
    fridge(im, 1620, 770); sofa(im, 520, 770 - 190 * lift, 1.55); rrect(im, 1050, 660 - 190 * lift, 1360, 690 - 190 * lift, 5, BROWN); [rrect(im, x, 690 - 190 * lift, x + 18, 780 - 190 * lift, 2, BROWN) for x in (1070, 1322)]; tv(im, 1110, 520 - 190 * lift, 1300, 620 - 190 * lift, (60, 72, 92))
    if lift > .02: [(rrect(im, x, 776 - 190 * lift, x + 56, 780, 3, (186, 96, 66)), [line(im, (x, y), (x + 56, y), (120, 60, 44), 3) for y in range(int(790 - 190 * lift), 780, 26)]) for x in (350, 640, 1070, 1290)]
    water(im, lvl, u)
def p0(im, u, w):
    room(im, u, lerp(900, 765, eio(ramp(u, w('agua') - .3, 3.5)))); rrect(im, 160, 180, 440, 290, 16, INK); T(im, '03:00', 300, 236, 84, RED, 'anton', 1 if u % 1 < .7 else .5)
    pop(im, 'O QUE VOCÊ SALVA?', 760, 400, 124, YELLOW, u, w('salva') - .5)
def p1(im, u, w):
    room(im, u, 765 - 25 * ramp(u, 1, 6), eio(ramp(u, w('levantar') - .3, 1.6))); pop(im, 'NÃO É FILME: É ROTINA', 740, 215, 104, YELLOW, u, w('rotina') - .2)
def p2(im, u, w):
    q = P(u, 0); avatar(im, 560, 420, 200 * max(.05, back(ramp(u, .1, .5))), 'AC', GREEN); T(im, 'AMANDA COSTA', 1240, 270, 110, WHITE, 'anton', P(u, w('amanda') - .3)); pchip(im, 'ATIVISTA CLIMÁTICA', 1240, 420, GREEN, u, w('ativista'), 52); pchip(im, 'JOVEM EMBAIXADORA DA ONU', 1240, 545, CYAN, u, w('jovem'), 46)
    mic(im, 560, 740, .75); wavebars(im, 940, 1540, 700, u, 26, 90, GREEN)
def p3(im, u, w):
    tv(im, 440, 120, 1480, 640); v = im[120:640, 440:1480]; v[:] = cv2.resize(grad((20, 34, 56), (84, 44, 50)), (1040, 520)); comunidade(v, 760, 530, .72); [person(v, 150 + 110 * k, 480, 1.1, PCOL[k], SKINS[k]) for k in range(4)]; rain(v, u, 0, 0, 1040, 520, 60, v=900)
    pop(im, 'CLIMA DE RISCO', 810, 220, 100, WHITE, u, w('clima')); T(im, 'direção: Eduardo Rajabally', 810, 300, 34, YELLOW, 'bold', P(u, w('eduardo'))); pchip(im, 'OBRA AUDIOVISUAL DO PAS 1', 960, 770, PURPLE, u, w('obras'), 48, WHITE)
def p4(im, u, w):
    q = P(u, w('reverter'), 2.2); globe(im, 960, 440, 250, -50 + u * 14 * (1 if q < .1 else -1), hot=1 - q); a = -60 - 250 * q; arc(im, (960, 440), 330, 330, -60, a, YELLOW, 20); e = math.radians(a); p = (960 + 330 * math.cos(e), 440 + 330 * math.sin(e))
    if q > .05: d = (math.sin(e), -math.cos(e)); poly(im, [(p[0] + d[0] * 54, p[1] + d[1] * 54), (p[0] + math.cos(e) * 36, p[1] + math.sin(e) * 36), (p[0] - math.cos(e) * 36, p[1] - math.sin(e) * 36)], YELLOW)
    pop(im, 'DÁ PARA', 330, 370, 110, WHITE, u, w('reverter') - .3); pop(im, 'REVERTER?', 330, 510, 110, YELLOW, u, w('reverter')); pop(im, 'COMO?', 1590, 440, 170, WHITE, u, w('como'))
# ---------- autoria ----------
def a0(im, u, w): u += .8; pop(im, 'QUEM FEZ?', 960, 200, 160, WHITE, u, .3); clapper(im, 960, 650, 1.3, max(0, 1 - ramp(u % 2.4, .9, .12)) if u > .4 else 1)
def a1(im, u, w):
    avatar(im, 480, 400, 190 * max(.05, back(ramp(u, .05, .5))), 'ER', ORANGE); T(im, 'EDUARDO RAJABALLY', 480, 680, 76, WHITE, 'anton', P(u, .4)); T(im, 'direção', 480, 750, 42, YELLOW, 'it', P(u, .4))
    for k, (s, c) in enumerate((('JORNALISTA', CYAN), ('ROTEIRISTA', YELLOW), ('DOCUMENTARISTA', GREEN))): pop(im, s, 1330, 210 + 115 * k, 88, c, u, w(s))
    pop(im, 'CERCA DE 3 MIL', 1330, 620, 112, WHITE, u, w('tres')); T(im, 'entrevistas', 1330, 725, 50, ORANGE, 'bold', P(u, w('entrevistas')))
CAPIT = [(-15.8, -47.9), (-23.5, -46.6), (-22.9, -43.2), (-19.9, -43.9), (-12.97, -38.5), (-8.05, -34.9), (-3.7, -38.5), (-1.45, -48.5), (-3.1, -60), (-30, -51.2), (-25.4, -49.3), (-27.6, -48.5), (-16.7, -49.3), (-15.6, -56.1), (-20.4, -54.6), (-2.5, -44.3), (-5.1, -42.8), (-5.8, -35.2), (-7.1, -34.9), (-9.6, -35.7), (-10.9, -37.1), (-20.3, -40.3), (-10.2, -48.3), (-8.8, -63.9), (-10, -67.8), (2.8, -60.7), (0, -51.1)]
def a2(im, u, w):
    brasil(im, 560, 465, 17.5)
    for k, (la, lo) in enumerate(CAPIT): p = bpt(la, lo, 560, 465, 17.5); pinm(im, *p, .42 * back(ramp(u, .7 + .07 * k, .35)) if u > .7 + .07 * k else 0, YELLOW)
    camera(im, 1400, 300, 1.25, u); pop(im, 'TODOS OS ESTADOS', 1400, 480, 92, WHITE, u, w('todos')); pchip(im, 'TEMAS HISTÓRICOS', 1400, 620, ORANGE, u, w('historicos'), 50); pchip(im, 'TEMAS SOCIOAMBIENTAIS', 1400, 735, GREEN, u, w('socioambientais'), 50)
def a3(im, u, w):
    head(im, 'CINEMA É EQUIPE', u)
    for k, (a, b, tw, c, fn) in enumerate((('ROTEIRO', 'Gui Stockler', 'gui', YELLOW, 0), ('MONTAGEM', 'Veri Ravizza', 'veri', CYAN, 1), ('PRODUÇÃO', 'Sylvio Rocha · Tocha Filmes', 'sylvio', ORANGE, 2))):
        x = 380 + k * 580; q = P(u, w(tw) - .3)
        def f(v, k=k, x=x, c=c):
            if k == 0: rrect(v, x - 80, 310, x + 80, 510, 8, WHITE); [line(v, (x - 56, 345 + 28 * j), (x + 56 - 30 * (j % 3 == 2), 345 + 28 * j), GREY, 7) for j in range(6)]
            elif k == 1:
                [(rrect(v, x - 190 + 130 * j, 350, x - 75 + 130 * j, 470, 6, [RED, GREEN, BLUE][j]), [rrect(v, x - 184 + 130 * j + 22 * i, 354, x - 172 + 130 * j + 22 * i, 364, 2, INK) for i in range(5)]) for j in range(3)]; xx = x - 190 + 375 * ((u * .3) % 1); line(v, (xx, 325), (xx, 495), YELLOW, 7)
            else: clapper(v, x, 400, .75, .6)
        card(im, x - 260, 260, x + 260, 760, c, q, f); T(im, a, x, 595, 72, c, 'anton', q); T(im, b, x, 685, 40, WHITE, 'bold', q, maxw=480)
def a4(im, u, w):
    q = P(u, 0); avatar(im, 460, 400, 190 * max(.05, back(ramp(u, .05, .5))), 'GA', (220, 60, 140)); [mus(im, 230 + 420 * k, 220 + 40 * k + 14 * math.sin(u * 3 + k), .9) for k in range(2)]; pop(im, 'GABY AMARANTOS', 460, 700, 86, WHITE, u, w('gaby'), maxw=720)
    pchip(im, 'APRESENTA', 460, 805, YELLOW, u, w('apresentadora'), 40) if u < w('narradora') else chip(im, 'APRESENTA E NARRA', 460, 805, YELLOW, INK, 40)
    b = P(u, w('belem') - 1); layer(im, b, lambda v: brasil(v, 1340, 465, 15.5)); p = bpt(-1.45, -48.5, 1340, 465, 15.5); pinm(im, *p, 1.1 * back(ramp(u, w('belem'), .5)) if u > w('belem') else 0, RED); pop(im, 'BELÉM', 1640, 250, 90, YELLOW, u, w('belem')); pchip(im, 'AMAZÔNIA', 1230, 330, GREEN, u, w('amazonia'), 40)
# ---------- ficha e contexto ----------
def c0(im, u, w):
    rrect(im, 300, 130, 1620, 820, 28, DARK); rrect(im, 300, 130, 1620, 820, 28, YELLOW, 4); T(im, 'FICHA TÉCNICA', 700, 220, 84, YELLOW, 'anton'); clapper(im, 1430, 270, .62, .5)
    for k, (l, v, tw) in enumerate((('Obra', '“Clima de Risco”', .5), ('Direção', 'Eduardo Rajabally', .9), ('Gênero', 'documentário', w('documentario')), ('Ano', '2023, Brasil', w('2023')), ('Duração', 'cerca de 60 minutos', w('60')))):
        q = P(u, tw); y = 350 + k * 92; T(im, l, 400, y, 40, ORANGE, 'bold', q, 'lc'); T(im, v, 680, y, 48, WHITE, 'med', q, 'lc'); layer(im, q, lambda z: line(z, (400, y + 44), (1520, y + 44), MID, 2))
def c1(im, u, w):
    pop(im, 'SOBREVIVÊNCIAS', 960, 170, 110, WHITE, u, .2); T(im, 'série com cinco episódios', 960, 265, 42, LILAC, 'it', P(u, .5))
    for k, (s, tw, c) in enumerate((('CLIMA DE RISCO', .9, RED), ('ALIMENTO CONECTA', w('alimento'), YELLOW), ('RE-HABITAR', w('re'), CYAN), ('TERRA QUE ALIMENTA', w('terra'), GREEN), ('VIVÊNCIAS CIRCULARES', w('vivencias'), ORANGE))):
        x = 290 + k * 335; q = P(u, tw); up = 14 * (k == 0)
        def f(v, k=k, x=x, c=c):
            if k == 0: warn(v, x, 490, .66, YELLOW)
            elif k == 1: circ(v, (x, 470), 72, WHITE); circ(v, (x, 470), 52, SILVER); ell(v, (x, 474), 34, 24, c); [line(v, (x + d * 95, 400), (x + d * 95, 545), SILVER, 9) for d in (-1, 1)]
            elif k == 2: house(v, x, 545, 1.2, c)
            elif k == 3: poly(v, [(x - 110, 545), (x + 110, 545), (x + 80, 500), (x - 80, 500)], BROWN); [(line(v, (x + d, 505), (x + d, 430), LEAF, 8), ell(v, (x + d + 16, 440), 20, 10, GREEN, -30), ell(v, (x + d - 16, 460), 20, 10, GREEN, 30)) for d in (-48, 0, 48)]
            else: cycle(v, x, 470, 66, u, c, 15)
        card(im, x - 150, 330 - up, x + 150, 740 + up, c, q, f, 9 if k == 0 else 4); T(im, f'EPISÓDIO {k + 1}', x, 375, 30, c, 'bold', q); a, b = s.rsplit(' ', 1) if ' ' in s else (s, ''); T(im, a, x, 625, 50, WHITE, 'anton', q, maxw=270); T(im, b, x, 685, 50, WHITE, 'anton', q, maxw=270)
def c2(im, u, w):
    a, b = w('sobreviver'), w('sobre', 1) if False else w('vivencias'); q = P(u, b - .4, .8); T(im, 'SOBRE', 960 - 330 - 25 * q, 280, 200, YELLOW, 'anton', P(u, .1), 'c'); T(im, 'VIVÊNCIAS', 960 + 252 + 25 * q, 280, 200, CYAN if q > .1 else WHITE, 'anton', P(u, .1))
    k = P(u, a); layer(im, k, lambda v: (water(v, 640, u, (44, 104, 150), .9, 220, 780, 760), circ(v, (500, 660 + 8 * math.sin(u * 2)), 74, RED, 34), person(v, 500, 640 + 8 * math.sin(u * 2), .9, ORANGE, SKINS[1]))); T(im, 'SOBREVIVER', 500, 480, 70, YELLOW, 'anton', k)
    k = P(u, w('experiencias')); layer(im, k, lambda v: [person(v, 1220 + 110 * j, 700, 1.05, PCOL[j], SKINS[j]) for j in range(5)]); T(im, 'EXPERIÊNCIAS DE VIDA', 1440, 480, 70, CYAN, 'anton', k)
def c3(im, u, w):
    head(im, 'O CAMINHO DO FILME', u, .1); q = P(u, .1, 2.5); line(im, (260, 440), (lerp(260, 1660, q), 440), ORANGE, 10)
    for x, y, a, b, c, tw in ((400, '2023', 'estreia no cinema', 'São Paulo, dezembro', YELLOW, '2023'), (960, '2024', 'Mostra Ecofalante', 'festival de cinema ambiental', GREEN, '2024'), (1520, '2025', 'TV Cultura', 'TV aberta, janeiro', CYAN, '2025')):
        k = P(u, w(tw) - .3)
        if k > 0: circ(im, (x, 440), 24 * k, c); circ(im, (x, 440), 10 * k, WHITE); T(im, y, x, 325, 120, c, 'anton', k); T(im, a, x, 520, 44, WHITE, 'bold', k); T(im, b, x, 575, 34, GREY, 'med', k); {'2023': lambda: clapper(im, x, 710, .5, .5), '2024': lambda: (poly(im, [(x - 60, 640), (x + 60, 640), (x + 40, 770), (x - 40, 770)], RED), [circ(im, (x - 45 + 30 * j, 636 - 10 * (j % 2)), 22, (255, 236, 190)) for j in range(4)]), '2025': lambda: tv(im, x - 95, 645, x + 95, 755)}[y]()
def c4(im, u, w):
    q = P(u, w('1,55') - 1.5, 2); globe(im, 470, 460, 240, -50 + u * 8, hot=q); thermo(im, 850, 170, 640, 34, .35 + .6 * q); pop(im, '2024', 1370, 210, 130, WHITE, u, w('2024')); pop(im, '+1,55 °C', 1370, 420, 210, RED, u, w('1,55')); T(im, 'acima do período pré-industrial (1850 a 1900)', 1370, 560, 36, WHITE, 'med', P(u, w('acima'))); pchip(im, 'O MAIS QUENTE ATÉ ENTÃO', 1370, 680, YELLOW, u, w('ano'), 50); T(im, 'fonte: Organização Meteorológica Mundial', 1370, 775, 28, GREY, 'it', P(u, w('ano')))
def c5(im, u, w):
    phone(im, 480, 480, .92); y = 300 + 6 * math.sin(u * 40) * (u % 1.6 < .3); q = P(u, w('seis')); rrect(im, 335, y - 70, 625, y + 130, 20, YELLOW); warn(im, 480, y, .42, RED); T(im, 'ALERTA', 480, y + 88, 50, INK, 'anton'); cloud(im, 480, 570, .7); rain(im, u, 390, 620, 570, 780, 14, v=500)
    pop(im, 'SEIS ALERTAS', 1290, 190, 110, YELLOW, u, w('seis'))
    for k, s in enumerate(STOPS): a = P(u, w('seis') + .5 + .35 * k); y = 330 + 88 * k; circ(im, (840, y), 32 * a, PCOL[k]); T(im, str(k + 1), 840, y, 38, INK, 'anton', a); T(im, s, 900, y, 50, WHITE, 'anton', a, 'lc')
# ---------- alerta 1 ----------
def f11(im, u, w):
    q = P(u, w('temperaturas'), 3); thermo(im, 380, 170, 660, 44, .25 + .72 * q); globe(im, 760, 440, 200, u * 10, hot=q); heat(im, 640, 880, 215, u); pop(im, 'RECORDES', 1390, 250, 120, RED, u, w('recordes')); T(im, 'de temperatura', 1390, 350, 44, WHITE, 'bold', P(u, w('recordes')))
    k = P(u, w('fenomenos')); layer(im, k, lambda v: (cloud(v, 1390, 510, 1.1, (110, 124, 146)), bolt(v, 1390, 640, .9), rain(v, u, 1250, 570, 1530, 730, 22, v=800))); pop(im, 'MAIS SEVEROS', 1390, 790, 84, CYAN, u, w('severos') - .3)
def blanket(im, cx, cy, R, th, c, u):
    for k in range(int(th)): arc(im, (cx, cy), R + 26 * k, R + 26 * k, 180 - 8, 360 + 8, mix(c, BG, .14 * k), 20)
def ray(im, a, b, c, u, th=9): arrow(im, a, b, c, th, 30)
def f12(im, u, w):
    g = P(u, w('sem') - .2, 1); cx, cy = 700, 560; k = P(u, w('cobertor') - .3); layer(im, k * (1 - g), lambda v: blanket(v, cx, cy, 270, 3, (250, 170, 110), u)); globe(im, cx, cy, 215, -50 + u * 6)
    if g > .02: layer(im, .62 * g, lambda v: circ(v, (cx, cy), 217, (206, 230, 250))); [T(im, '*', cx + 310 * math.cos(j * 1.05), cy + 290 * math.sin(j * 1.05) * .9, 90, WHITE, 'bold', g) for j in range(6)]
    sun(im, 260, 230, 62, u); q = (u * .5) % 1; ray(im, (330, 290), lp2((330, 290), (530, 420), .4 + .6 * q), YELLOW, u)
    pop(im, 'EFEITO ESTUFA', 1400, 330, 110, YELLOW, u, w('efeito')); T(im, 'um cobertor natural de gases', 1400, 440, 42, WHITE, 'med', P(u, w('cobertor'))); pop(im, 'SEM ELE: GELADO', 1400, 640, 92, (190, 226, 250), u, w('sem'))
def f13(im, u, w, last=('SAI MENOS CALOR', 'sai')):
    cx, cy = 960, 600; n = 2 + 4 * P(u, w('mais'), 1.6); blanket(im, cx, cy, 235, n, (250, 140, 80), u); globe(im, cx, cy, 190, -50 + u * 6, hot=P(u, w('mais'), 3) * .9)
    a = P(u, w('queima')); b = P(u, w('desmatamento')); layer(im, a, lambda v: factory(v, 300, 620, 1.2, u)); T(im, 'COMBUSTÍVEIS FÓSSEIS', 350, 700, 52, ORANGE, 'anton', a); layer(im, b, lambda v: (stump(v, 1540, 610, 1.4), stump(v, 1610, 620, 1.4), tree(v, 1700, 610, 1.1), fire(v, 1460, 620, .8, u))); T(im, 'DESMATAMENTO', 1590, 700, 54, GREEN, 'anton', b)
    if u > w('gas'):
        for k in range(8): q = (u * .3 + k / 8) % 1; s = (330, 330) if k % 2 else (1560, 430); p = lp2(s, (960 + 60 * (k - 4), 330), q); co2(im, p[0], p[1] - 90 * math.sin(q * 3.1), .72, 20 * k)
        T(im, 'CO', 945, 120, 80, WHITE, 'anton', 1); T(im, '2', 1004, 146, 44, WHITE, 'anton', 1)
    pop(im, last[0], 960, 818, 60, YELLOW, u, w(last[1]))
def f14(im, u, w):
    head(im, 'NÃO CONFUNDA!', u, .1, YELLOW)
    for k, (s, d, c, tw, hot, n) in enumerate((('EFEITO ESTUFA', 'natural e necessário', GREEN, 'efeito', 0, 2), ('AQUECIMENTO GLOBAL', 'intensificação pela ação humana', RED, 'aquecimento', .9, 5))):
        x = 530 + 860 * k; card(im, x - 380, 250, x + 380, 810, c, P(u, w(tw)), lambda v, x=x, hot=hot, n=n: (blanket(v, x, 520, 135, n, (250, 160, 100), u), globe(v, x, 520, 108, u * 8 - 50, hot=hot))); T(im, s, x, 690, 74, c, 'anton', P(u, w(tw)), maxw=700); T(im, d, x, 765, 38, WHITE, 'med', P(u, w('natural' if k == 0 else 'intensificacao')))
def f15(im, u, w):
    a, b = P(u, w('tempo')), P(u, w('clima')); card(im, 170, 200, 900, 790, CYAN, a, lambda v: (cloud(v, 535, 350, 1.2), rain(v, u, 420, 420, 660, 560, 26, v=700))); T(im, 'TEMPO', 535, 640, 110, CYAN, 'anton', a); T(im, 'a chuva de hoje', 535, 735, 42, WHITE, 'med', a)
    def f(v):
        pts = [(1090 + 9.4 * k, 500 - k * 2.1 + 26 * math.sin(k * 1.1) + 14 * math.sin(k * 2.7)) for k in range(int(66 * P(u, w('clima'), 2.5)) + 2)]; line(v, (1080, 560), (1720, 560), GREY, 4); line(v, (1080, 280), (1080, 560), GREY, 4); pline(v, pts, ORANGE, 7)
        if u > w('muitos'): line(v, (1090, 520), (1710, 360), YELLOW, 6)
    card(im, 1020, 200, 1750, 790, ORANGE, b, f); T(im, 'CLIMA', 1385, 640, 110, ORANGE, 'anton', b); T(im, 'o padrão de muitos anos', 1385, 735, 42, WHITE, 'med', b)
def f16(im, u, w):
    q = .85 + .15 * math.sin(u * 6); warn(im, 480, 440, 2.3 * q, RED); pop(im, 'RISCO', 1270, 240, 210, YELLOW, u, w('risco')); T(im, 'o que a sinopse avisa:', 1270, 400, 42, WHITE, 'med', P(u, w('sinopse'))); pop(im, '“NOS EXTINGUIR”', 1270, 520, 120, RED, u, w('nos')); pchip(im, 'ALARME PROPOSITAL', 1270, 700, WHITE, u, w('alarme'), 56)
# ---------- alerta 2 ----------
def f21(im, u, w):
    sky(im, (84, 136, 178), (150, 196, 222)); water(im, 640, u, (40, 110, 160), 1, y1=H); poly(im, [(560, 660), (700, 560), (1240, 560), (1380, 665), (1250, 700), (680, 700)], (240, 246, 252)); bear(im, 940, 575 + 4 * math.sin(u * 2), 1.5); pop(im, 'LÁ LONGE?', 420, 230, 120, WHITE, u, w('longe')); pop(im, 'DOS OUTROS?', 1500, 230, 120, YELLOW, u, w('outros'))
def f22(im, u, w):
    camera(im, 470, 430, 2.0, u); poly(im, [(760, 400), (1040, 170), (1040, 760), (760, 470)], mix(YELLOW, BG, .8)); rrect(im, 1040, 170, 1760, 720, 20, (30, 50, 72)); v = im[170:720, 1040:1760]; [house(v, 120 + 170 * k, 470, 1.05, [ORANGE, CYAN, YELLOW, GREEN][k]) for k in range(4)]; bgfill(v, (70, 66, 70), 470, 550); [person(v, 130 + 150 * k + 12 * math.sin(u + k), 520, .75, PCOL[k + 1], SKINS[k]) for k in range(4)]; rrect(im, 1040, 170, 1760, 720, 20, YELLOW, 6)
    if u % 1 < .6: circ(im, (1090, 215), 14, RED)
    T(im, 'REC', 1150, 215, 34, WHITE); pop(im, 'O COTIDIANO', 1400, 780, 90, YELLOW, u, w('cotidiano')); T(im, 'câmera na mão', 470, 740, 52, WHITE, 'it', P(u, w('camera')))
def lug(v, k, x, y, u, s=1.0, bad=False):
    if k == 'mar': water(v, y - (70 if bad else 34) * s, u, (40, 110, 160), 1, x - 140 * s, x + 140 * s, y, 5); house(v, x + 70 * s, y - 30 * s, .75 * s, YELLOW); line(v, (x - 70 * s, y - 24 * s), (x - 56 * s, y - 130 * s), BROWN, 9 * s); [ell(v, (x - 56 * s + 30 * s * math.cos(a), y - 134 * s + 14 * s * math.sin(a)), 34 * s, 9 * s, LEAF, math.degrees(a)) for a in (-.4, .4, 2.6, 3.6)]
    elif k == 'int': cracked(v, x - 140 * s, y - 46 * s, x + 140 * s, y) if bad else bgfill(v, (150, 120, 70), y - 46 * s, y, x - 140 * s, x + 140 * s); sun(v, x + 70 * s, y - 190 * s, 30 * s, u); cow(v, x - 20 * s, y - 42 * s, .8 * s)
    elif k == 'cid': [rrect(v, x + d * s, y - h * s, x + (d + 58) * s, y, 3, c) for d, h, c in ((-130, 170, (84, 110, 140)), (-62, 240, (110, 132, 160)), (6, 140, (74, 96, 126)), (72, 200, (96, 120, 150)))]; [rrect(v, x + (d + 10 + 22 * i) * s, y - (h - 20 - 30 * j) * s, x + (d + 22 + 22 * i) * s, y - (h - 36 - 30 * j) * s, 0, (255, 222, 130)) for d, h in ((-130, 170), (-62, 240), (6, 140), (72, 200)) for i in range(2) for j in range(3)]; water(v, y - 60 * s, u, (44, 104, 150), .85, x - 140 * s, x + 140 * s, y, 5) if bad else None
    elif k == 'per': bgfill(v, (70, 58, 52), y - 20 * s, y, x - 140 * s, x + 140 * s); [brick(v, x + dx * s, y - dy * s, .78 * s, HC[i % 6]) for i, (dx, dy) in enumerate(((-50, 146), (44, 146), (-90, 80), (0, 80), (90, 80), (-46, 14), (46, 14)))]
    elif k == 'flo': bgfill(v, (36, 84, 56), y - 30 * s, y, x - 140 * s, x + 140 * s); [tree(v, x + d * s, y - 26 * s, z * s) for d, z in ((-84, .8), (-32, 1.1), (30, .95), (82, .78))]; [fire(v, x + d * s, y - 20 * s, .7 * s, u + d) for d in (-60, 70)] if bad else None
def f23(im, u, w):
    head(im, 'ONDE O FILME PASSA', u, .1)
    for k, (s, key, tw, c) in enumerate((('LITORAL', 'mar', 'litoral', CYAN), ('INTERIOR', 'int', 'interior', YELLOW), ('CENTRO', 'cid', 'centro', SILVER), ('PERIFERIA', 'per', 'periferia', ORANGE), ('FLORESTA', 'flo', 'floresta', GREEN))): x = 290 + k * 335; q = P(u, w(tw) - .2); card(im, x - 155, 270, x + 155, 740, c, q, lambda v, key=key, x=x: lug(v, key, x, 620, u)); T(im, s, x, 685, 58, c, 'anton', q)
def f24(im, u, w):
    head(im, 'CADA LUGAR SENTE DE UM JEITO', u, .1)
    for k, (s, key, tw, c) in enumerate((('MAR AVANÇA', 'mar', 'mar', CYAN), ('SECA', 'int', 'seca', YELLOW), ('ENCHENTE', 'cid', 'enchente', BLUE), ('FOGO', 'flo', 'fogo', RED))): x = 330 + k * 420; q = P(u, w(tw) - .7); card(im, x - 190, 260, x + 190, 780, c, q, lambda v, key=key, x=x: lug(v, key, x, 650, u, 1.25, True)); T(im, s, x, 718, 64, c if c != BLUE else CYAN, 'anton', q)
def f25(im, u, w):
    k0 = 16.5; brasil(im, 520, 470, k0, (52, 84, 96), GREY); chip(im, 'FORA DO FILME: BRASIL, 2024', 1370, 170, PURPLE, WHITE, 44)
    for la, lo, tw, c, s, d, y, key in ((-30, -53, 'enchente', CYAN, 'ENCHENTE HISTÓRICA', 'Rio Grande do Sul', 640, 0), (-4, -62, 'seca', ORANGE, 'SECA EXTREMA', 'Amazônia', 360, 1)):
        q = P(u, w(tw)); p = bpt(la, lo, 520, 470, k0)
        if q > 0: [circ(im, p, (30 + 90 * ((u * .6 + j / 3) % 1)) * q, mix(c, (52, 84, 96), (u * .6 + j / 3) % 1), 6) for j in range(3)]; circ(im, p, 28 * q, c); line(im, p, lp2(p, (930, y), q), c, 5); T(im, s, 1370, y - 34, 90, c, 'anton', q); T(im, d, 1370, y + 50, 46, WHITE, 'bold', q)
def f26(im, u, w):
    a = P(u, w('global')); b = P(u, w('local')); globe(im, 480, 420, 220, u * 10 - 50, hot=.6); pop(im, 'PROBLEMA GLOBAL', 480, 740, 84, RED, u, w('global')); layer(im, b, lambda v: (poly(v, [(650, 360), (1190, 230), (1190, 640), (650, 440)], mix(YELLOW, BG, .82)), circ(v, (1430, 430), 235, (34, 54, 76)), house(v, 1430, 560, 1.9, ORANGE), rain(v, u, 1290, 210, 1580, 560, 34, v=900), circ(v, (1430, 430), 235, YELLOW, 12), line(v, (1600, 595), (1700, 700), YELLOW, 32))); pop(im, 'IMPACTO LOCAL', 1430, 780, 84, YELLOW, u, w('local'))
# ---------- alerta 3 ----------
def f31(im, u, w):
    sky(im, (26, 40, 62), (60, 66, 88)); [cloud(im, 200 + 330 * k + 18 * math.sin(u + k), 110 + 20 * (k % 2), 1.5, (96, 110, 132)) for k in range(6)]; bgfill(im, (58, 96, 70), 780); house(im, 330, 780, 1.6, SILVER, (90, 100, 124)); house(im, 640, 780, 1.6, YELLOW, (90, 100, 124)); tree(im, 480, 790, 1.4); tree(im, 800, 790, 1.2); comunidade(im, 1430, 860, .88); water(im, lerp(900, 800, P(u, 1, 5)), u, (110, 86, 66), .9, 980, W); rain(im, u, n=200); pop(im, 'MESMA CHUVA', 700, 320, 120, WHITE, u, .3); pop(im, 'PESO DIFERENTE', 700, 460, 120, YELLOW, u, w('igual') - .4)
def f32(im, u, w):
    head(im, 'VOZES DO DOCUMENTÁRIO', u, .1)
    for k, (i, n, d, c, tw) in enumerate((('GO', 'GILMARA OLIVEIRA', 'moradora de Paraisópolis', ORANGE, 'gilmara'), ('A', 'ANDREIA', 'moradora de Paraisópolis', CYAN, 'andreia'), ('IO', 'IVANILDO OLIVEIRA JR.', 'líder do Jardim Colombo', GREEN, 'ivanildo'))): x = 380 + 580 * k; q = P(u, w(tw) - .2); card(im, x - 265, 260, x + 265, 720, c, q, lambda v, x=x, i=i, c=c: (avatar(v, x, 420, 105, i, c), wavebars(v, x - 110, x + 110, 685, u + x, 12, 34, c, 6))); T(im, n, x, 580, 54, WHITE, 'anton', q, maxw=490); T(im, d, x, 638, 34, c, 'bold', q, maxw=490)
    pchip(im, 'COMUNIDADES DA CIDADE DE SÃO PAULO', 960, 800, YELLOW, u, w('sao', 0), 44)
def f33(im, u, w, lab='PERDA TOTAL'):
    bgfill(im, (34, 52, 74)); a = 60 * P(u, w('encosta'), .8); bgfill(im, (62, 100, 74), 720, 860, 0, 950); bgfill(im, (70, 74, 84), 740, 800, 0, 950); [tree(im, 130 + 270 * k, 726, 1.25) for k in range(3)]; house(im, 265, 726, 1.5, SILVER, (90, 100, 124)); house(im, 540, 726, 1.5, CYAN, (90, 100, 124)); [rrect(im, 420 + 14 * k, 806, 428 + 14 * k, 834, 2, INK) for k in range(6)]
    pop(im, 'TRANSTORNO', 480, 300, 100, WHITE, u, w('transtorno')); T(im, 'árvores e drenagem', 480, 390, 42, GREEN, 'bold', P(u, w('arvores')))
    q = P(u, w('encosta') - .3); s = eio(ramp(u, w('casa') - .2, 1.6))
    def f(v):
        bgfill(v, (40, 44, 58), 0, H, 970, W); poly(v, [(970, H), (970, 830), (1250, 760), (1700, 380), (W, 330), (W, H)], (96, 70, 54)); brick(v, 1790, 352, 1.15, HC[2]); brick(v, 1640, 440, 1.15, HC[3]); x = lerp(1480, 1290, s); y = lerp(572, 790, s); poly(v, xf([(-60, 0), (60, 0), (60, -86), (-60, -86)], x, y, 1.2, -28 * s), HC[0]); rrect(v, x - 30, y - 74, x + 10, y - 36, 2, (255, 226, 140)); [circ(v, (lerp(1470, 1180 + 40 * k, s), lerp(600, 810 - 12 * (k % 3), s)), (18 + 5 * (k % 3)) * s, (120, 86, 62)) for k in range(7)]; water(v, 818, u, (112, 88, 66), .95, 970, 1330, H)
    layer(im, q, f); rain(im, u, n=170); line(im, (960, 110), (960, 860), WHITE, 8); pop(im, lab, 1260, 230, 104, RED, u, w('casa')); T(im, 'encosta ou beira do córrego', 1265, 325, 36, YELLOW, 'bold', q)
def f34(im, u, w):
    head(im, 'MORTES POR SECAS, ENCHENTES E TEMPESTADES', u, w('secas') - .3, size=58); q = P(u, w('15') - .2, 1.4); line(im, (300, 740), (1080, 740), SILVER, 6); rrect(im, 380, 706, 560, 740, 4, CYAN); rrect(im, 760, 740 - 510 * q, 940, 740, 4, RED); T(im, 'menos vulneráveis', 470, 790, 36, CYAN, 'bold'); T(im, 'mais vulneráveis', 850, 790, 36, RED, 'bold', q); T(im, '1', 470, 660, 70, CYAN, 'anton')
    pop(im, '15 VEZES', 1460, 400, 170, YELLOW, u, w('15')); pop(im, 'MAIS', 1460, 560, 130, YELLOW, u, w('15') + .3); T(im, 'fonte: IPCC, 2010 a 2020', 1460, 700, 38, WHITE, 'med', P(u, w('ipcc')))
def f35(im, u, w):
    a = 9 * (P(u, w('menos'), .8) - 0) ; L, R = scale_(im, 960, 780, 1.15, a * math.cos(u * .8) * .25 + a); qa, qb = P(u, w('menos')), P(u, w('mais', 0) if w('mais', 0) > w('menos') else w('menos') + 1)
    layer(im, qa, lambda v: (factory(v, L[0], L[1], .62, u), T(v, 'POLUI MAIS', L[0], L[1] + 90, 52, ORANGE, 'anton'))); layer(im, qb, lambda v: ([brick(v, R[0] + d, R[1], .75, HC[k]) for k, d in enumerate((-46, 46))], cloud(v, R[0], R[1] - 160, .8), rain(v, u, R[0] - 80, R[1] - 120, R[0] + 90, R[1] - 60, 16, v=400), T(v, 'SOFRE MAIS', R[0], R[1] + 90, 52, CYAN, 'anton'))); pop(im, 'JUSTIÇA CLIMÁTICA', 960, 230, 130, YELLOW, u, w('justica'))
def f36(im, u, w):
    pop(im, 'RACISMO AMBIENTAL', 960, 190, 130, YELLOW, u, w('racismo')); pchip(im, 'REPERTÓRIO PARA A REDAÇÃO', 960, 310, PURPLE, u, w('redacao'), 42, WHITE)
    for k, (s, tw, c) in enumerate((('NEGRAS', 'negras', ORANGE), ('INDÍGENAS', 'indigenas', GREEN), ('PERIFÉRICAS', 'perifericas', CYAN))): x = 420 + 540 * k; q = P(u, w(tw)); card(im, x - 230, 400, x + 230, 790, c, q, lambda v, k=k, x=x: (lug(v, 'flo', x, 665, u, .9), person(v, x, 640, 1.2, RED, SKINS[4])) if k == 1 else (lug(v, 'per', x, 665, u, .95)) if k == 2 else [person(v, x - 95 + 95 * j, 610, 1.15, PCOL[j + 1], SKINS[0 if j % 2 else 2]) for j in range(3)]); T(im, s, x, 730, 62, c, 'anton', q)
# ---------- alerta 4 ----------
def f41(im, u, w):
    q = P(u, w('menos'), 3); factory(im, 400, 740, 1.35, u, q < .9); pop(im, 'DESCARBONIZAR', 1010, 190, 150, GREEN, u, w('descarbonizar')); car(im, 780, 750, 1.1, RED)
    for k in range(18):
        if k >= 18 * q * .75: a = u * .5 + k; co2(im, 960 + (k % 6 - 2.5) * 150 + 20 * math.sin(a), 370 + 85 * (k // 6) + 14 * math.cos(a), .95, 14 * math.sin(a * 2))
    if u > w('menos'): arrow(im, (1650, 380), (1650, 380 + 340 * q), GREEN, 34, 90); T(im, 'MENOS CO', 1370, 760, 80, WHITE, 'anton', P(u, w('menos'))); T(im, '2', 1542, 790, 44, WHITE, 'anton', P(u, w('menos')))
def f42(im, u, w):
    globe(im, 960, 330, 175, u * 9, hot=.7); pop(im, 'COMBUSTÍVEIS FÓSSEIS', 960, 160, 84, ORANGE, u, w('combustiveis')) if False else T(im, 'NO MUNDO', 960, 330, 72, WHITE, 'anton')
    for k, (s, tw, c) in enumerate((('CARVÃO', 'carvao', SILVER), ('PETRÓLEO', 'petroleo', ORANGE), ('GÁS NATURAL', 'gas', CYAN))):
        x = 420 + 540 * k
        def f(v, k=k, x=x):
            if k == 0: [poly(v, xf([(-40, 0), (-24, -34), (18, -38), (42, -8), (26, 26), (-20, 28)], x + dx, 610 + dy, 1.15, 40 * j), (84 + 16 * j, 90 + 16 * j, 102 + 16 * j)) for j, (dx, dy) in enumerate(((-60, 20), (50, 24), (0, -30)))]
            elif k == 1: rrect(v, x - 62, 540, x + 62, 680, 10, RED); [line(v, (x - 62, y), (x + 62, y), INK, 6) for y in (585, 635)]; poly(v, [(x, 568), (x + 24, 618), (x - 24, 618)], INK); circ(v, (x, 624), 25, INK)
            else: rrect(v, x - 80, 650, x + 80, 680, 8, SILVER); [poly(v, [(x + d - 18, 650), (x + d + 18, 650), (x + d + 4 * math.sin(u * 9 + d), 560)], BLUE) for d in (-50, 0, 50)]
        card(im, x - 220, 510, x + 220, 800, c, P(u, w(tw)), f); T(im, s, x, 745, 64, c, 'anton', P(u, w(tw)))
    pop(im, 'COMBUSTÍVEIS FÓSSEIS', 440, 300, 68, ORANGE, u, w('combustiveis')); [factory(im, 1500, 440, 1.1, u)]
EM = (('MUDANÇA DE USO DA TERRA', 42, GREEN), ('AGROPECUÁRIA', 29, YELLOW), ('ENERGIA', 20, ORANGE), ('RESÍDUOS', 5, LILAC), ('INDÚSTRIA', 4, SILVER))
def donut(im, cx, cy, r, qs):
    a = -90
    for (s, p, c), q in zip(EM, qs):
        b = a + 3.6 * p
        if q > 0: n = max(4, int(3.6 * p * q / 3)); A = [math.radians(lerp(a + .8, lerp(a, b, q) - .8, k / n)) for k in range(n + 1)]; poly(im, [(cx + r * math.cos(z), cy + r * math.sin(z)) for z in A] + [(cx + r * .58 * math.cos(z), cy + r * .58 * math.sin(z)) for z in A[::-1]], c)
        a = b
def f43(im, u, w, lab='mudança de uso da terra'):
    q = P(u, w('42') - .3, 1.2); donut(im, 520, 470, 290, [q]); arc(im, (520, 470), 230, 230, 0, 360, MID, 3); brasil(im, 520, 470, 5.2); pop(im, '42%', 1330, 280, 240, GREEN, u, w('42')); T(im, lab, 1330, 430, 52, WHITE, 'bold', P(u, w('mudanca'))); k = P(u, w('desmatamento')); layer(im, k, lambda v: [(stump(v, 1080 + 90 * j, 690, 1.4) if j < 4 else tree(v, 1090 + 90 * j, 690, 1.1)) for j in range(6)]); T(im, 'DESMATAMENTO', 1330, 770, 80, ORANGE, 'anton', k); T(im, 'Brasil, 2024', 520, 805, 36, GREY, 'it')
def f44(im, u, w):
    a, b, c = P(u, w('29') - .4, .9), P(u, w('20') - .4, .9), P(u, w('dados'), .9); donut(im, 520, 470, 290, [1, a, b, c, c]); brasil(im, 520, 470, 5.2)
    for k, (s, p, col) in enumerate(EM): q = [1, a, b, c, c][k]; y = 200 + 118 * k; z = 1 if k < 3 else .62; rrect(im, 930, y - 38 * z, 930 + 76 * z, y + 38 * z, 10, col) if q > .5 else None; T(im, f'{p}%', 1130, y, int(92 * z), col, 'anton', q); T(im, s, 1240, y, int(54 * z), WHITE, 'anton', q, 'lc')
    cow(im, 1750, 350, .8) if a > .5 else None; T(im, 'fonte: SEEG, Observatório do Clima, 2024', 1330, 800, 34, GREY, 'it', c)
def f45(im, u, w):
    q = P(u, w('cairam') - .3, 1.2); line(im, (260, 730), (960, 730), SILVER, 6); rrect(im, 340, 250, 540, 730, 6, GREY); h = 480 * (1 - .167 * q); rrect(im, 680, 730 - h, 880, 730, 6, GREEN); T(im, '2023', 440, 785, 52, GREY, 'anton'); T(im, '2024', 780, 785, 52, GREEN, 'anton'); arrow(im, (780, 160), (780, 160 + 130 * q), GREEN, 16, 40); pop(im, '17% A MENOS', 1410, 340, 134, GREEN, u, w('17')); T(im, 'emissões brutas do Brasil em um ano', 1400, 470, 40, WHITE, 'med', P(u, w('emissoes'))); layer(im, P(u, w('desmatamento')), lambda v: [tree(v, 1130 + 135 * k, 730, 1.35, sw=4 * math.sin(u * 2 + k)) for k in range(5)])
def f46(im, u, w):
    sky(im, (24, 60, 74), (120, 150, 110)); sun(im, 1560, 230, 80, u); bgfill(im, (34, 84, 54), 740); [tree(im, 60 + 128 * k, 760 - 26 * (k % 2), 1.7 + .5 * ((k * 7) % 3) / 2, mix(LEAF, (30, 110, 60), (k % 3) / 2), 5 * math.sin(u * 1.4 + k)) for k in range(15)]
    for k in range(7): q = (u * .24 + k / 7) % 1; co2(im, 260 + 230 * k, lerp(480, 680, q), .9 * (1 - q * .7), 20 * k + u * 20)
    pop(im, 'FLORESTA EM PÉ', 960, 230, 150, WHITE, u, w('floresta')); pchip(im, 'DESCARBONIZA', 960, 390, YELLOW, u, w('descarbonizar'), 60)
# ---------- alerta 5 ----------
V3 = (('REDUZIR', CYAN), ('CONSUMIR', YELLOW), ('PRODUZIR', GREEN))
def verbo(v, k, x, y, u, s=1.0):
    if k == 0: cart(v, x, y, 1.1 * s, CYAN); arrow(v, (x + 130 * s, y - 90 * s), (x + 130 * s, y + 60 * s), WHITE, 14 * s, 40 * s)
    elif k == 1: circ(v, (x - 16 * s, y - 20 * s), 72 * s, YELLOW, 16 * s); line(v, (x + 36 * s, y + 32 * s), (x + 86 * s, y + 82 * s), YELLOW, 24 * s); shirt(v, x - 16 * s, y - 20 * s, .5 * s, WHITE)
    else: factory(v, x, y + 66 * s, .85 * s, u, False, (80, 150, 110)); tree(v, x + 120 * s, y + 68 * s, .7 * s); turbine(v, x - 130 * s, y + 68 * s, .55 * s, u)
def f51(im, u, w, at=None):
    e = 1 - P(u, w('tres') - .4); layer(im, e, lambda v: (warn(v, 960, 400, 1.6, RED), T(v, 'NÃO É SÓ ALARME', 960, 690, 110, WHITE, 'anton'))) if at is None else None; head(im, 'TRÊS PILARES', u, w('tres') if at is None else at)
    for k, (s, c) in enumerate(V3): x = 380 + 580 * k; q = P(u, w(s) - .15); card(im, x - 250, 270, x + 250, 780, c, q, lambda v, k=k, x=x: verbo(v, k, x, 480, u, 1.2)); T(im, s, x, 690, 100, c, 'anton', q)
def f52(im, u, w):
    pop(im, 'REDUZIR', 480, 190, 140, CYAN, u, 0); n = 9 - int(6 * ramp(u, w('diminuir'), 3)); [rrect(im, 250 + 165 * (k % 3), 640 - 130 * (k // 3), 400 + 165 * (k % 3), 760 - 130 * (k // 3), 8, mix(GOLD, BROWN, .3 * (k % 2))) for k in range(n)]; [rrect(im, 312 + 165 * (k % 3), 640 - 130 * (k // 3), 338 + 165 * (k % 3), 760 - 130 * (k // 3), 0, (240, 214, 160)) for k in range(n)]
    q = P(u, w('desperdicio')); bag(im, 960, 770, 1.5 * max(.03, q)); layer(im, q, lambda v: crossx(v, (960, 690), 90, RED, 18)); k = P(u, w('produto')); T(im, 'O PRODUTO MAIS LIMPO', 1470, 330, 72, WHITE, 'anton', k); T(im, 'é o que não precisou ser feito', 1470, 420, 42, YELLOW, 'bold', P(u, w('nao'))); layer(im, P(u, w('nao')), lambda v: (rrect(v, 1350, 520, 1590, 740, 14, GREY, 5), check(v, 1470, 630, 1.6)))
def f53(im, u, w):
    pop(im, 'CONSUMIR', 960, 180, 130, YELLOW, u, 0); shirt(im, 960, 510, 2.0, CYAN); line(im, (960, 380), (960, 350), WHITE, 6); rrect(im, 920, 300, 1000, 352, 6, WHITE)
    for k, (a, b, tw, c) in enumerate((('DE ONDE', 'isso veio?', 'veio', ORANGE), ('QUANTO VAI', 'durar?', 'durar', CYAN), ('PARA ONDE', 'vai depois?', 'depois', GREEN))): x, y = ((380, 460), (1540, 460), (960, 770))[k]; q = P(u, w(tw) - .5); card(im, x - (250 if k < 2 else 320), y - (100 if k < 2 else 62), x + (250 if k < 2 else 320), y + (100 if k < 2 else 62), c, q); T(im, a, x if k < 2 else x - 140, y - (36 if k < 2 else 0), 72 if k < 2 else 58, c, 'anton', q); T(im, b, x if k < 2 else x + 145, y + (46 if k < 2 else 0), 46 if k < 2 else 38, WHITE, 'bold', q)
def f54(im, u, w):
    pop(im, 'PRODUZIR', 960, 180, 130, GREEN, u, 0); bgfill(im, (40, 84, 62), 700, 716, 160, 1760)
    q = P(u, w('energia')); layer(im, q, lambda v: (turbine(v, 300, 700, 1.3, u), solar(v, 520, 700, 1.2))); T(im, 'ENERGIA LIMPA', 420, 780, 64, YELLOW, 'anton', q)
    q = P(u, w('residuo') - .3); layer(im, q, lambda v: ([bag(v, 860 + 100 * k, 700, 1.1 - .3 * k) for k in range(3)], arrow(v, (850, 470), (1060, 560), WHITE, 12, 34))); T(im, 'MENOS RESÍDUO', 960, 780, 64, CYAN, 'anton', q); q = P(u, w('reaproveitamento') - .3); layer(im, q, lambda v: cycle(v, 1500, 540, 115, u, GREEN, 26)); T(im, 'REAPROVEITAR', 1500, 780, 64, GREEN, 'anton', q)
def f55(im, u, w):
    a, b = P(u, w('compra')), P(u, w('oferece') - .6); person(im, 500, 520, 2.2, YELLOW, SKINS[1]); cart(im, 270, 600, .9); factory(im, 1480, 640, 1.7, u); T(im, 'QUEM COMPRA', 420, 730, 70, YELLOW, 'anton'); T(im, 'QUEM PRODUZ', 1480, 730, 70, ORANGE, 'anton')
    arc(im, (950, 460), 330, 210, 200, 200 + 140 * a, YELLOW, 16); arc(im, (950, 480), 330, 210, 20, 20 + 140 * b, ORANGE, 16)
    if a > .95: poly(im, [(1290, 420), (1232, 385), (1290, 352)], YELLOW); poly(im, [(1282, 430), (1236, 372), (1300, 366)], YELLOW)
    if b > .95: poly(im, [(618, 512), (614, 578), (674, 560)], ORANGE)
    pop(im, 'PUXA', 950, 190, 90, YELLOW, u, w('puxa')); pop(im, 'MOLDA', 950, 765, 90, ORANGE, u, w('molda')); pop(im, 'CICLO', 950, 470, 120, WHITE, u, w('ciclo'))
def f56(im, u, w):
    a, b = P(u, w('celular') - .2), P(u, w('roupa') - .2); globe(im, 960, 440, 200, u * 16, hot=P(u, w('aquece') - 2, 3)); T(im, 'CONSUMISMO', 960, 170, 110, ORANGE, 'anton', P(u, w('consumismo')))
    for k in range(5): q = clamp(a * 5 - k); phone(im, 200 + 85 * k, 640 - 85 * k * .9, .3 * max(.05, back(q)), [CYAN, YELLOW, GREEN, RED, LILAC][k]) if q > 0 else None; q = clamp(b * 5 - k); shirt(im, 1700 - 85 * k, 650 - 80 * k, .8 * back(q), [CYAN, YELLOW, GREEN, RED, LILAC][k]) if q > 0 else None
    pop(im, 'TAMBÉM AQUECE O PLANETA', 960, 760, 84, RED, u, w('aquece'))
# ---------- alerta 6 ----------
def f61(im, u, w):
    q = P(u, w('reverter'), 3); globe(im, 520, 440, 240, 60 - u * 12, hot=1 - .8 * q); cycle(im, 520, 440, 315, -u, YELLOW, 18, 2); pop(im, 'COMO REVERTER?', 1340, 230, 120, YELLOW, u, w('reverter')); k = P(u, w('tecnologias')); layer(im, k, lambda v: (bulb(v, 1340, 480, 1.7), T(v, 'TECNOLOGIAS', 1340, 690, 90, WHITE, 'anton'))); T(im, 'que reduzam a emissão de gás carbônico', 1340, 775, 38, CYAN, 'bold', P(u, w('reduzir')))
def trio(im, u, tit, sub, c, items):
    T(im, tit, 960, 165, 124, c, 'anton', P(u, items[0][3])); T(im, sub, 960, 298, 46, WHITE, 'bold', P(u, items[0][4]))
    for k, (s, tw, fn, *_) in enumerate(items): x = 380 + 580 * k; q = P(u, tw); card(im, x - 250, 350, x + 250, 800, c, q, lambda v, fn=fn, x=x: fn(v, x)); T(im, s, x, 740, 58, WHITE, 'anton', q, maxw=460)
def alertph(v, x, y, u, s=.42): phone(v, x, y, s); rrect(v, x - 62, y - 74, x + 62, y + 34, 10, YELLOW); warn(v, x, y - 20, .3, RED)
def dren(v, x, u): bgfill(v, (92, 98, 110), 470, 510, x - 200, x + 200); [rrect(v, x - 60 + 26 * k, 478, x - 46 + 26 * k, 504, 2, INK) for k in range(5)]; circ(v, (x, 600), 74, GREY); circ(v, (x, 600), 58, INK); water(v, 612, u, CYAN, 1, x - 48, x + 48, 640, 4); [line(v, (x - 30 + 20 * k, 505), (x - 30 + 20 * k, 505 + 40), CYAN, 5) for k in range(4)]; rain(v, u, x - 200, 370, x + 200, 465, 24, v=500)
def f62(im, u, w): e = 1 - P(u, items0 := w('mitigacao') - .4); layer(im, e, lambda v: (T(v, 'DUAS PALAVRAS', 960, 330, 130, WHITE, 'anton'), chip(v, '1', 780, 560, ORANGE, INK, 130), chip(v, '2', 1140, 560, CYAN, INK, 130))); trio(im, u, 'MITIGAÇÃO', 'atacar a causa', ORANGE, (('ENERGIA SOLAR', w('solar') - .4, lambda v, x: (solar(v, x, 690, 1.5), sun(v, x + 130, 440, 38, u)), w('mitigacao'), w('causa')), ('TRANSPORTE COLETIVO', w('transporte'), lambda v, x: bus(v, x, 640, 1.2)), ('REFLORESTAMENTO', w('reflorestamento'), lambda v, x: [tree(v, x - 140 + 95 * k, 680, .55 + .32 * k) for k in range(4)])))
def f63(im, u, w): trio(im, u, 'ADAPTAÇÃO', 'preparar-se para os efeitos', CYAN, (('ALERTA DE CHUVA', w('alerta'), lambda v, x: (alertph(v, x, 526, u, .36), None), w('adaptacao'), w('efeitos')), ('DRENAGEM', w('drenagem'), lambda v, x: dren(v, x, u)), ('MORADIA SEGURA', w('moradia'), lambda v, x: (house(v, x - 20, 690, 1.8, ORANGE), check(v, x + 130, 450, 1.1)))))
def f64(im, u, w):
    m = P(u, w('mitigar')); on = 1 - eio(ramp(u, w('fechar'), 1)); layer(im, m, lambda v: (faucet(v, 480, 390, 1.4, on, u, 180), rrect(v, 330, 740, 710, 770, 8, SILVER))); pop(im, 'MITIGAR', 480, 175, 110, ORANGE, u, w('mitigar')); T(im, 'fechar a torneira', 480, 810, 44, WHITE, 'bold', P(u, w('fechar')))
    a = P(u, w('adaptar')); s = ramp(u, w('secar'), 3)
    def f(v): bgfill(v, (92, 98, 110), 730, 760, 1060, 1800); ell(v, (1430, 728), 300 * (1 - .75 * s), 18 * (1 - .5 * s), CYAN); x = 1430 + 130 * math.sin(u * 3); line(v, (x + 60, 380), (x, 690), BROWN, 14); poly(v, [(x - 60, 735), (x + 60, 735), (x + 26, 680), (x - 26, 680)], WHITE); person(v, x + 130, 610, 1.7, GREEN, SKINS[0])
    layer(im, a, f); pop(im, 'ADAPTAR', 1430, 175, 110, CYAN, u, w('adaptar')); T(im, 'secar o chão', 1430, 810, 44, WHITE, 'bold', P(u, w('secar')))
def f65(im, u, w):
    q = P(u, w('acordo') - .2); card(im, 200, 190, 860, 790, YELLOW, q, lambda v: (rrect(v, 420, 250, 640, 460, 8, WHITE), [line(v, (450, 290 + 32 * k), (610 - 40 * (k == 4), 290 + 32 * k), GREY, 7) for k in range(5)], circ(v, (612, 448), 32, RED))); T(im, 'ACORDO DE PARIS', 530, 540, 80, YELLOW, 'anton', q); T(im, '2015', 530, 625, 60, WHITE, 'anton', P(u, w('2015'))); pop(im, 'LIMITE: 1,5 °C', 530, 722, 76, RED, u, w('1,5'))
    q = P(u, w('2025') - .2); card(im, 1000, 190, 1760, 790, GREEN, q, lambda v: brasil(v, 1205, 470, 9.6)); p = bpt(-1.45, -48.5, 1205, 470, 9.6); pinm(im, *p, 1.0 * P(u, w('belem')), RED); T(im, 'COP30', 1590, 330, 110, GREEN, 'anton', P(u, w('cop30'))); T(im, '2025', 1590, 440, 60, WHITE, 'anton', q); pop(im, 'BELÉM', 1590, 590, 100, YELLOW, u, w('belem')); T(im, 'terra da Gaby', 1590, 685, 40, WHITE, 'it', P(u, w('terra')))
def f66(im, u, w):
    q = P(u, .2); layer(im, q, lambda v: (poly(v, [(300, 420), (460, 420), (435, 690), (325, 690)], (170, 214, 236)), pline(v, [(400, 640), (420, 340), (490, 300)], RED, 20))); T(im, 'VOCÊ', 380, 760, 80, WHITE, 'anton', q)
    a, b = P(u, w('empresas')), P(u, w('governos')); layer(im, a, lambda v: factory(v, 940, 690, 1.5, u, False)); T(im, 'EMPRESAS', 940, 760, 80, ORANGE, 'anton', a); layer(im, b, lambda v: (poly(v, [(1330, 430), (1710, 430), (1520, 310)], SILVER), [rrect(v, 1356 + 84 * k, 440, 1400 + 84 * k, 650, 3, SILVER) for k in range(4)], rrect(v, 1330, 655, 1710, 690, 3, SILVER))); T(im, 'GOVERNOS', 1520, 760, 80, CYAN, 'anton', b)
    for x, z in ((640, a), (1250, b)): [rrect(im, x - 34 * z, 556, x + 34 * z, 572, 2, YELLOW), rrect(im, x - 8, 564 - 34 * z, x + 8, 564 + 34 * z, 2, YELLOW)] if z > .05 else None
    pop(im, 'MUDANÇA INDIVIDUAL + COLETIVA', 960, 190, 96, YELLOW, u, w('individual'))
# ---------- conclusão ----------
def k0(im, u, w): u += .8; [check(im, 460 + 200 * k, 330, 1.7 * back(ramp(u, .2 + .15 * k, .4)), PCOL[k]) for k in range(6) if u > .2 + .15 * k]; pop(im, 'ALERTAS CONFERIDOS', 960, 530, 130, WHITE, u, .8); pop(im, 'A GRANDE MENSAGEM', 960, 700, 90, YELLOW, u, w('grande') + .8)
def k1(im, u, w):
    sky(im, (30, 48, 70), (74, 60, 72)); bgfill(im, (58, 62, 74), 750); [house(im, 200 + 300 * k, 750, 1.6, [ORANGE, CYAN, YELLOW, GREEN, SILVER, RED][k]) for k in range(6)]; rain(im, u, n=130); water(im, 830, u); T(im, 'SÓ NO FUTURO', 500, 210, 84, GREY, 'anton', P(u, w('futuro'))); T(im, 'EM OUTRO LUGAR', 1420, 210, 84, GREY, 'anton', P(u, w('outro'))); pop(im, 'É AGORA', 500, 370, 150, YELLOW, u, w('presente')); pop(im, 'NA NOSSA RUA', 1420, 370, 130, YELLOW, u, w('nossa')); [layer(im, P(u, w(a) + .4), lambda v, x=x: line(v, (x - 270, 215), (x + 270, 205), RED, 12)) for a, x in (('futuro', 500), ('outro', 1420))]
def k2(im, u, w):
    [person(im, 290 + 190 * k, 400, 1.35, PCOL[k % 6], SKINS[k % 5]) for k in range(8)]; pop(im, 'ATINGE TODO MUNDO', 960, 190, 90, WHITE, u, w('todo')); q = P(u, w('nao')); [rrect(im, 230 + 190 * k, 485, 350 + 190 * k, 485 + (24 + 20 * k) * q, 4, mix(CYAN, RED, k / 7)) for k in range(8)] if q > .02 else None; T(im, 'MAS NÃO IGUAL', 480, 730, 90, RED, 'anton', P(u, w('igual') - .3)); k = P(u, w('caminhos')); layer(im, k, lambda v: (chip(v, 'E HÁ CAMINHOS PARA AGIR', 1370, 745, GREEN, INK, 56)))
def k3(im, u, w):
    a, b, c = w('global'), w('locais'), w('o', 0); globe(im, 420, 360, 170 * max(.1, P(u, .1)), u * 12, hot=.6); T(im, 'GLOBAL', 420, 590, 80, RED, 'anton', P(u, a)); q = P(u, b - .3)
    if q > .05: arrow(im, (640, 360), (640 + 200 * q, 360), WHITE, 14, 40); layer(im, q, lambda v: ([house(v, 1010 + 150 * k, 460, 1.0, [ORANGE, CYAN, YELLOW][k]) for k in range(3)], [person(v, 1010 + 150 * k, 500, .7, PCOL[k], SKINS[k]) for k in range(3)])); T(im, 'LOCAL', 1160, 590, 80, YELLOW, 'anton', q)
    layer(im, P(u, w('medo') - .3), lambda v: warn(v, 1610, 390, 1.1, RED)); T(im, 'MEDO', 1610, 590, 80, GREY, 'anton', P(u, w('medo') - .3)); layer(im, P(u, w('pergunta')), lambda v: line(v, (1510, 600), (1710, 580), RED, 14)); pop(im, 'O QUE A GENTE FAZ AGORA?', 960, 755, 120, WHITE, u, w('faz') - .4)
# ---------- gênero ----------
def g0(im, u, w): u += .8; q = P(u, .2); pts = [(960 + 260 * math.cos(a), 400 - 130 * math.sin(a) * q) for a in np.linspace(0, 6.28, 60)]; poly(im, pts, WHITE); ix = 960 + 70 * math.sin(u * 1.4); circ(im, (ix, 400), 100 * q, BLUE); circ(im, (ix, 400), 46 * q, INK); circ(im, (ix + 26, 374), 15 * q, WHITE); poly(im, pts, CYAN, 9); pop(im, 'OLHO NO PAS!', 960, 670, 150, YELLOW, u, .5)
def g1(im, u, w):
    pop(im, 'DOCUMENTÁRIO', 960, 180, 140, YELLOW, u, w('documentario')); camera(im, 360, 520, 1.45, u); T(im, 'o mundo real', 360, 730, 50, WHITE, 'it', P(u, w('mundo')))
    for k, (s, tw, c) in enumerate((('PESSOAS', 'pessoas', ORANGE), ('LUGARES', 'lugares', CYAN), ('FATOS', 'fatos', GREEN))): x = 850 + 390 * k; q = P(u, w(tw)); card(im, x - 175, 320, x + 175, 780, c, q, lambda v, k=k, x=x: [person(v, x - 60 + 120 * j, 560, 1.2, PCOL[j], SKINS[j]) for j in range(2)] if k == 0 else pinm(v, x, 620, 2.1, c) if k == 1 else (rrect(v, x - 85, 390, x + 85, 620, 6, WHITE), [line(v, (x - 60, 425 + 34 * j), (x + 60, 425 + 34 * j), GREY, 8) for j in range(6)])); T(im, s, x, 710, 64, c, 'anton', q)
def g2(im, u, w):
    pop(im, 'NÃO É NEUTRO', 960, 180, 140, RED, u, w('nao'))
    for k, (s, tw, c) in enumerate((('QUEM FALA', 'fala', ORANGE), ('O QUE MOSTRA', 'mostra', CYAN), ('COMO MONTA', 'monta', YELLOW))): x = 380 + 580 * k; q = P(u, w(tw)); card(im, x - 250, 300, x + 250, 680, c, q, lambda v, k=k, x=x, c=c: mic(v, x, 470, 1.1) if k == 0 else (rrect(v, x - 130, 360, x + 130, 540, 4, (40, 66, 90)), house(v, x, 530, 1.0), [pline(v, [(x + a * 160, 340 if b < 0 else 560), (x + a * 160, 340 if b < 0 else 560), (x + a * 160 - a * 50, 340 if b < 0 else 560)], WHITE, 9) or line(v, (x + a * 160, 340 if b < 0 else 560), (x + a * 160, 385 if b < 0 else 515), WHITE, 9) for a in (-1, 1) for b in (-1, 1)]) if k == 1 else ([rrect(v, x - 190 + 130 * j, 390, x - 75 + 130 * j, 510, 6, [RED, GREEN, BLUE][j]) for j in range(3)], line(v, (x - 60 + 130 * math.sin(u), 365), (x - 60 + 130 * math.sin(u), 535), WHITE, 7))); T(im, s, x, 618, 70, c, 'anton', q)
    pchip(im, 'EXISTE UM PONTO DE VISTA', 960, 775, YELLOW, u, w('ponto'), 60)
def g3(im, u, w):
    for k, (s, a, b, c, tw, ta, tb) in enumerate((('ESPECIALISTA', 'DADOS', 'ARGUMENTOS', CYAN, 'especialista', 'dados', 'argumentos'), ('MORADOR', 'TESTEMUNHO', 'EMOÇÃO', ORANGE, 'morador', 'testemunho', 'emocao'))):
        x = 530 + 860 * k; q = P(u, w(tw)); card(im, x - 380, 180, x + 380, 800, c, q, lambda v, k=k, x=x, c=c: (person(v, x, 500, 1.65, WHITE if k == 0 else c, SKINS[3 if k == 0 else 0]), (circ(v, (x - 20, 370), 16, INK, 4), circ(v, (x + 20, 370), 16, INK, 4)) if k == 0 else None)); T(im, s, x, 245, 74, c, 'anton', q); pchip(im, a, x, 640, c, u, w(ta), 50); pchip(im, b, x, 735, c, u, w(tb), 50)
    q = P(u, w('completam')); [rrect(im, 960 - 40, 482, 960 + 40, 502, 3, YELLOW), rrect(im, 950, 452, 970, 532, 3, YELLOW)] if q > .1 else None
def g4(im, u, w):
    head(im, 'FUNÇÕES DA LINGUAGEM', u, .1)
    for k, (s, d, c, tw, td) in enumerate((('REFERENCIAL', 'informa', CYAN, 'referencial', 'informa'), ('APELATIVA', 'convence você a agir', ORANGE, 'apelativa', 'convencer'))): x = 530 + 860 * k; q = P(u, w(tw)); card(im, x - 380, 260, x + 380, 790, c, q, lambda v, k=k, x=x, c=c: (rrect(v, x - 120, 330, x + 120, 550, 12, (30, 54, 76)), [rrect(v, x - 90 + 50 * j, 520 - 30 * (j + 1) - 10 * j, x - 55 + 50 * j, 520, 3, c) for j in range(4)]) if k == 0 else (poly(v, [(x - 110, 410), (x - 20, 410), (x + 90, 340), (x + 90, 560), (x - 20, 490), (x - 110, 490)], c), [arc(v, (x + 90, 450), 40 + 32 * j, 40 + 32 * j, -40, 40, WHITE if (u * 2) % 3 > j else MID, 10) for j in range(3)])); T(im, s, x, 640, 96, c, 'anton', q); T(im, d, x, 735, 46, WHITE, 'bold', P(u, w(td)))
def g5(im, u, w):
    head(im, 'COMO PODE CAIR?', u, 0, YELLOW)
    for k, (s, d, tw, c) in enumerate((('GEOGRAFIA', 'clima e cidade', 'geografia', CYAN), ('BIOLOGIA', 'ciclo do carbono', 'biologia', GREEN), ('QUÍMICA', 'gases e combustão', 'quimica', ORANGE), ('SOCIOLOGIA', 'desigualdade e consumo', 'sociologia', LILAC))): q = P(u, w(tw)); x, y = 540 + (k % 2) * 840, 380 + (k // 2) * 280; panel(im, x - 390, y - 115, x + 390, y + 115, DARK, q, 28, c, 5); T(im, s, x, y - 28, 84, c, 'anton', q); T(im, d, x, y + 58, 42, WHITE, 'med', q)
def g6(im, u, w):
    head(im, 'CONECTE AS OBRAS!', u, 0, YELLOW)
    for k, (s, d, at, c) in enumerate((('CLIMA DE RISCO', 'esta obra', .3, RED), ('ABUELA GRILLO', 'quem controla a água?', w('abuela'), CYAN), ('NEGO BISPO', 'a relação com a terra', w('nego'), GREEN))):
        q = P(u, at); x = 360 + k * 600; card(im, x - 260, 290, x + 260, 760, c, q, lambda v, k=k, x=x: warn(v, x, 470, 1.0, YELLOW) if k == 0 else (poly(v, [(x, 350), (x + 72, 490), (x - 72, 490)], CYAN), circ(v, (x, 505), 78, CYAN), arc(v, (x, 505), 50, 50, 30, 100, WHITE, 10)) if k == 1 else (poly(v, [(x - 150, 580), (x + 150, 580), (x + 110, 530), (x - 110, 530)], BROWN), line(v, (x, 535), (x, 420), LEAF, 13), ell(v, (x + 40, 430), 46, 20, GREEN, -30), ell(v, (x - 40, 460), 46, 20, GREEN, 30))); T(im, s, x, 650, 72, c, 'anton', q, maxw=470); T(im, d, x, 716, 36, WHITE, 'med', q)
        if k and q > 0: line(im, (x - 335, 515), (x - 335 + 70 * q, 515), WHITE, 8)
G = globals()
def seq(pre, a, b, first=None): return shots([(0, first)] * bool(first) + [(i, G[f'{pre}{i}']) for i in range(a, b)])
V = {'par': seq('p', 0, 5), 'aut': seq('a', 0, 5), 'ctx': seq('c', 0, 6), **{f'f{n}': shots([(0, stop(n))] + [(i, G[f'f{n}{i}']) for i in range(1, 7)]) for n in range(1, 7)}, 'conc': seq('k', 0, 4), 'gen': seq('g', 0, 7)}
# ---------- treino ----------
@lru_cache(4)
def stamp(ok):
    spr = txt('CERTO' if ok else 'ERRADO', 'anton', 120, GREEN if ok else RED); h, w = spr.shape[:2]; d = int(math.hypot(w, h)) + 4; big = np.zeros((d, d, 4), np.uint8); big[..., :3] = GREEN if ok else RED
    big[(d - h) // 2:(d - h) // 2 + h, (d - w) // 2:(d - w) // 2 + w] = spr; return cv2.warpAffine(big, cv2.getRotationMatrix2D((d / 2, d / 2), 8, 1), (d, d), flags=cv2.INTER_LINEAR)
COUNT = 5.0
def make_qplan():
    t = max(7.0, .6 + vdur('quiz_intro') + 1); plan, voice = [], [(.6, 'quiz_intro')]
    for k in range(len(QUIZ)): th = .4 + vdur(f'q{k}') + COUNT; rv = max(7.0, .5 + vdur(f'a{k}') + 2); plan.append((t, th, rv)); voice += [(t + .4, f'q{k}'), (t + th + .5, f'a{k}')]; t += th + rv
    return plan, voice, t + .3
QPLAN, QVOICE, QDUR = make_qplan()
def quiz_frame(fr, k, lt, th, rv, cx=960, top=170, wide=1520, qsize=50, wsize=42, label=None):
    q, ok, why = QUIZ[k]; a = win(lt, 0, th + rv - .45, .35); x0, x1 = cx - wide / 2, cx + wide / 2
    panel(fr, x0, top, x1, top + 390, DARK, a, 30, ORANGE); chip(fr, label or f'ITEM {k + 1} de {len(QUIZ)}', x0 + 160, top, YELLOW, INK, 34, a); blit(fr, rich(q, qsize, wide - 120), cx, top + 205, a)
    if lt < th:
        if lt >= th - COUNT:
            p = (lt - th + COUNT) / COUNT; layer(fr, a, lambda im: (circ(im, (cx, top + 550), 80, MID, 12), arc(im, (cx, top + 550), 80, 80, -90, -90 + 360 * (1 - p), YELLOW, 12)))
            T(fr, str(int(math.ceil(th - lt))), cx, top + 550, 80, WHITE, 'anton', a); T(fr, 'CERTO ou ERRADO?', cx, top + 670, 40, LILAC, 'bold', a)
    else:
        r = lt - th; s = P(r, 0, .3); blit(fr, stamp(ok), cx, top + 495, a * s, scale=lerp(1.6, 1, s)); b = a * P(r, .6, .4)
        panel(fr, x0 + 60, top + 590, x1 - 60, top + 840, INK, b, 24, GREEN if ok else RED); blit(fr, rich(why, wsize, wide - 200), cx, top + 715, b)
def v_quiz(fr, t, sc):
    qi = QPLAN[0][0]
    if t < qi:
        def f(im): pop(im, 'HORA DO TREINO', 960, 330, 160, YELLOW, t, .1); T(im, 'Julgue os itens em', 960, 500, 50, WHITE, 'med'); pchip(im, 'CERTO', 780, 610, GREEN, t, 1.8, 56); pchip(im, 'ERRADO', 1140, 610, RED, t, 2.5, 56, WHITE); T(im, 'pense antes da resposta aparecer!', 960, 740, 40, LILAC, 'it')
        layer(fr, win(t, .1, qi - .5), f); return
    k = max(i for i, p in enumerate(QPLAN) if p[0] <= t); s0, th, rv = QPLAN[k]
    if t - s0 <= th + rv: quiz_frame(fr, k, t - s0, th, rv)
OUT = [('PLANETA COM FEBRE', 'efeito estufa intensificado pela ação humana', 'planeta'), ('NA PORTA DE CASA', 'problema global, impacto local', 'risco'), ('JUSTIÇA CLIMÁTICA', 'quem menos polui é quem mais sofre', 'justica'), ('DESCARBONIZAÇÃO', 'no Brasil, passa pela floresta', 'descarbonizacao'), ('TRÊS VERBOS', 'reduzir, consumir e produzir', 'tres'), ('DOIS CAMINHOS', 'mitigação na causa, adaptação no efeito', 'mitigacao')]
OUT_V0 = .6
def v_out(fr, t, sc):
    t2 = OUT_V0 + wt('out', 'bons') - .2
    def f(im):
        pop(im, 'RESUMÃO', 960, 165, 110, WHITE, t, .1)
        for k, (h, s, tw) in enumerate(OUT): q = P(t, OUT_V0 + wt('out', tw) - .3); x, y = 400 + (k % 3) * 560, 410 + (k // 3) * 290; panel(im, x - 255, y - 115, x + 255, y + 115, DARK, q, 24, PCOL[k], 4); T(im, h, x, y - 52, 60, PCOL[k], 'anton', q, maxw=450); blit(im, rich(s, 34, 450), x, y + 42, q)
    layer(fr, win(t, .1, t2 - .3), f); a = win(t, t2, 99, .5)
    if a > 0:
        def g(im): globe(im, 960, 340, 200, t * 14, hot=max(0, .8 - (t - t2) * .3)); pop(im, 'BONS ESTUDOS E BOA PROVA NO PAS!', 960, 690, 100, YELLOW, t, t2 + .2); T(im, 'Obra: “Clima de Risco”  ·  direção de Eduardo Rajabally  ·  2023', 960, 805, 34, LILAC, 'med'); T(im, 'Ilustrações originais  ·  Narração: voz gerada por IA', 960, 865, 28, GREY, 'it')
        layer(fr, a, g)
