# Desenhos de "Sinfonia nº 40, 1º movimento" (Mozart, PAS 2). Fundos: viena (telhados com a torre da catedral, 3 horários), mundo (paisagem "menor" noturna ou "maior" ensolarada, em qualquer faixa da tela), temp (céu de tempestade com pauta torcida), sotaom (escritório à luz de vela).
# mot (o motivo como personagem: três notas com rosto, braços e pernas, 5 humores), seis_ (seis notas de progresso numa pauta), stops_ (abertura de parte), plan (planta da forma sonata com blocos e marcador), teclm (teclado com semitom aceso),
# naipe (músicos por instrumento em cartão), calh (folhinha com data), catal (catálogo Köchel), cartam (carta com lacre), busto18 (retrato com peruca), bloque (pedaços do tema que encolhem), tremo (chão que treme), onda40 (linha de volume piano/forte).
# Gente nova no GM: mozj, moz, hay, bee, puch, constz, schu, rosn, salz, vio1 a vio3, nob1, nob2. Uso: from base import *; from opera import *; from sonata import *. Servem para Escola de Mulheres, Olympe de Gouges, A dança do lundu, La Traviata e outras obras musicais.
from opera import *
import engine as _E
from engine import musico, turma, viol, arcada, flauta, clarinete, trompa, trompete, timpano, partitura, orquestra, maestro, cravo_, relogio, ouvido, setac
PER = (236, 232, 226)
AZ, DO, ANIL = (70, 104, 196), (246, 186, 70), (18, 20, 54)
GM.update({
 'mozj': dict(sk=(244, 208, 178), c=(196, 52, 70), pc=(240, 228, 206), hc=PER, per=1, hd=1.3, big=1, gr=(250, 240, 220)),
 'moz': dict(sk=(242, 202, 170), c=(190, 38, 58), pc=(236, 222, 196), hc=PER, per=1, big=1, gr=(250, 244, 230)),
 'hay': dict(sk=(222, 172, 136), c=(52, 84, 136), pc=(226, 214, 190), hc=(226, 224, 224), per=1, big=1, gr=(244, 240, 226)),
 'bee': dict(sk=(214, 160, 124), c=(44, 60, 52), pc=(74, 70, 78), hc=(74, 52, 44), crespo=1, gr=(222, 60, 60)),
 'puch': dict(sk=(232, 184, 148), c=(92, 74, 130), pc=(212, 198, 172), hc=(222, 218, 212), per=1, big=1, gr=(240, 226, 190)),
 'constz': dict(sk=(244, 208, 180), c=(70, 120, 160), pc=(70, 120, 160), hc=(78, 52, 44), saia=1, cq=1, xale=(206, 196, 220)),
 'schu': dict(sk=(236, 190, 156), c=(56, 62, 92), pc=(66, 66, 86), hc=(92, 64, 48), gr=(60, 130, 120)),
 'rosn': dict(sk=(230, 182, 148), c=(40, 42, 54), pc=(40, 42, 54), hc=(150, 148, 150), ocl=1, gr=(170, 40, 60)),
 'nob1': dict(sk=(240, 202, 170), c=(214, 150, 190), pc=(214, 150, 190), hc=PER, per=1, saia=1, cq=1, col=1),
 'nob2': dict(sk=(226, 178, 140), c=(80, 140, 120), pc=(230, 218, 190), hc=PER, per=1, big=1, gr=(250, 230, 180)),
 'rein': dict(sk=(238, 198, 166), c=(120, 60, 140), pc=(120, 60, 140), hc=PER, per=1, saia=1, cq=1, col=1)})
def tit(im, s, u, at, c=YELLOW, y=185, size=104, maxw=1560, x=960): placa(im, s, x, y, size, c, u, at, maxw)
# ---------- fundos ----------
@lru_cache(4)
def _vie(k):
    a, b, m = (((108, 170, 222), (250, 226, 190), (120, 128, 168)), ((58, 34, 96), (244, 142, 104), (84, 54, 104)), ((8, 12, 40), (48, 56, 112), (26, 30, 66)))[k]; im = np.array(grad(a, b, 760)); im = np.concatenate([im, np.zeros((H - 760, W, 3), np.uint8)]); r = np.random.RandomState(11)
    if k == 2: [circ(im, (r.uniform(0, W), r.uniform(0, 420)), r.uniform(1, 3), mix(b, WHITE, .7)) for _ in range(120)]; circ(im, (1560, 190), 74, (244, 240, 220)); circ(im, (1592, 172), 64, mix(a, b, .2))
    else: circ(im, (1540, 250 if k == 0 else 470), 86, (255, 240, 196))
    poly(im, [(0, 620), (260, 540), (620, 600), (1000, 520), (1400, 590), (W, 530), (W, 760), (0, 760)], mix(b, m, .4))
    x = 1180; c = mix(m, INK, .15); rrect(im, x - 120, 470, x + 210, 720, 0, c); poly(im, [(x - 130, 470), (x + 220, 470), (x + 190, 350), (x - 60, 350)], mix(c, (190, 120, 90), .3)); rrect(im, x - 130, 300, x - 40, 720, 0, c); poly(im, [(x - 140, 310), (x - 30, 310), (x - 85, 60)], c); [line(im, (x - 85 - z, 310 - 2.27 * z * 1.9), (x - 85 + z, 310 - 2.27 * z * 1.9), mix(c, WHITE, .2), 4) for z in (14, 26, 38)]
    [poly(im, [(x - 60 + 54 * j, 470), (x - 20 + 54 * j, 470), (x - 40 + 54 * j, 430)], mix(c, WHITE, .15)) for j in range(5)]
    X = -30; j = 0
    while X < W:
        w = r.randint(150, 240); t = 560 + r.randint(0, 90); cc = mix(((236, 206, 160), (222, 170, 140), (206, 214, 200), (240, 226, 200))[j % 4], m, (.12, .5, .78)[k]); rrect(im, X, t, X + w, 800, 0, cc); poly(im, [(X - 8, t), (X + w + 8, t), (X + w - 24, t - 60), (X + 24, t - 60)], mix((176, 88, 66), m, (.1, .5, .7)[k])); rrect(im, X + w * .7, t - 92, X + w * .7 + 20, t - 40, 0, mix((140, 80, 66), m, .5))
        for i in range(int(w // 50)):
            for h in range(3): Y = t + 24 + 66 * h; on = k and r.uniform() < .55; rrect(im, X + 20 + 50 * i, Y, X + 44 + 50 * i, Y + 40, 4, (255, 216, 120) if on else mix(cc, (50, 70, 110), .6)); line(im, (X + 32 + 50 * i, Y), (X + 32 + 50 * i, Y + 40), mix(cc, WHITE, .4), 2)
        X += w + 3; j += 1
    bgfill(im, mix((196, 180, 160), m, (.1, .5, .75)[k]), 790, H); [line(im, (x0, 792), (960 + (x0 - 960) * 2.2, H), mix((170, 154, 136), m, (.1, .5, .75)[k]), 3) for x0 in range(0, W, 110)]; return im
def viena(im, u=0.0, k=0): im[:] = _vie(k); [_E.cloud(im, (260 + 680 * j + 11 * u) % 2240 - 150, 120 + 60 * (j % 2), .85, mix((250, 246, 240), _vie(k)[10, 10].tolist(), (.0, .45, .8)[k])) for j in range(3)]
@lru_cache(4)
def _mun(k):
    a, b = (((10, 14, 46), (62, 74, 140)), ((92, 184, 232), (255, 236, 180)))[k]; im = np.array(grad(a, b)); r = np.random.RandomState(3)
    if k == 0: [circ(im, (r.uniform(0, W), r.uniform(0, 420)), r.uniform(1, 3), (190, 200, 240)) for _ in range(90)]
    for j, (y, c) in enumerate(((620, (44, 54, 110)), (700, (28, 36, 82)), (790, (16, 22, 56))) if k == 0 else ((620, (150, 206, 140)), (700, (116, 186, 112)), (790, (84, 158, 94)))): poly(im, [(x, y + 60 * math.sin(x * .0052 + j * 2) + (26 * math.sin(x * .021 + j) if k == 0 else 0)) for x in range(-20, W + 40, 40)] + [(W + 20, H), (-20, H)], c)
    if k == 0:
        for x in (150, 520, 1010, 1340, 1790): line(im, (x, 790), (x + 8, 590), (10, 12, 34), 16); [line(im, (x + 4, 700 - 46 * j), (x + e * 74, 630 - 50 * j), (10, 12, 34), 9) for j, e in enumerate((1, -1, 1))]
    else:
        for x in (150, 520, 1010, 1340, 1790): rrect(im, x - 9, 660, x + 9, 790, 0, (126, 84, 54)); [circ(im, (x + dx, 640 + dy), 54, (70, 160, 92)) for dx, dy in ((-34, 0), (34, 4), (0, -42))]
        [circ(im, (r.uniform(0, W), r.uniform(810, H)), r.uniform(5, 10), PCOL[r.randint(6)]) for _ in range(90)]
    return im
def mundo(im, k, x0=0, x1=W, u=0.0, sol=None):
    """k = 0 mundo menor (noite, chuva), 1 mundo maior (dia, sol); só na faixa x0..x1"""
    x0, x1 = int(max(0, x0)), int(min(W, x1))
    if x1 - x0 < 4: return
    im[:, x0:x1] = _mun(k)[:, x0:x1]; v = im[:, x0:x1]; c = sol if sol is not None else (x0 + x1) / 2
    if k == 0: circ(v, (c - x0, 250), 64, (226, 232, 250)); circ(v, (c - x0 + 28, 234), 54, (24, 30, 74)); [line(v, ((j * 173) % (x1 - x0), (j * 97 + u * 620) % H), ((j * 173) % (x1 - x0) - 10, (j * 97 + u * 620) % H + 34), (120, 140, 210), 3) for j in range(int((x1 - x0) / 26))]
    else: [line(v, (c - x0 + 92 * math.cos(a + u * .3), 250 + 92 * math.sin(a + u * .3)), (c - x0 + 128 * math.cos(a + u * .3), 250 + 128 * math.sin(a + u * .3)), (255, 226, 110), 11) for a in np.linspace(0, 6.283, 13)[:-1]]; circ(v, (c - x0, 250), 74, (255, 226, 110))
@lru_cache(1)
def _tmp(): return np.array(grad((20, 14, 46), (76, 44, 96)))
def temp(im, u=0.0, f=1.0):
    im[:] = _tmp()
    if (u % 2.7) < .12: im[:] = cv2.addWeighted(im, .6, np.full_like(im, (190, 180, 240)), .4, 0)
    for g in range(3): [pline(im, [(x, 220 + 290 * g + 22 * j + f * (46 * math.sin(x * .006 + u * 1.5 + g) + 26 * math.sin(x * .017 - u * 2 + j * .5))) for x in range(-20, W + 60, 40)], (104, 74, 142), 4) for j in range(5)]
    for j in range(6): _E.cloud(im, (j * 380 + 60 * u) % 2300 - 190, 70 + 44 * (j % 2), 1.5, ((66, 48, 96), (88, 66, 120))[j % 2])
    if (u % 2.7) < .35: x = (330, 1560, 980)[int(u / 2.7) % 3]; pline(im, [(x, 120), (x - 44, 300), (x + 16, 290), (x - 40, 500)], (255, 240, 150), 12)
@lru_cache(1)
def _sot():
    im = np.array(grad((52, 34, 52), (30, 20, 36))); [bgfill(im, (64, 42, 58), 0, 720, x, x + 66) for x in range(0, W, 132)]; bgfill(im, (78, 50, 42), 720, H); [line(im, (0, y), (W, y), (60, 38, 34), 4) for y in range(770, H, 56)]
    rrect(im, 1330, 130, 1690, 560, 14, (110, 72, 50)); im[150:540, 1350:1670] = cv2.resize(_vie(2)[60:720, 900:1441], (320, 390)); line(im, (1510, 150), (1510, 540), (110, 72, 50), 14); line(im, (1350, 340), (1670, 340), (110, 72, 50), 12); return im
def velaq(im, x, y, s=1.0, t=0.0): layer(im, .20, lambda v: circ(v, (x, y - 130 * s), (210 + 8 * math.sin(t * 9)) * s, (255, 206, 110))); rrect(im, x - 18 * s, y - 96 * s, x + 18 * s, y, 4, CREME); ell(im, (x, y), 46 * s, 12 * s, OURO); ell(im, (x + 2 * math.sin(t * 8), y - 122 * s), 11 * s, 25 * s, (255, 200, 80)); ell(im, (x, y - 114 * s), 5 * s, 12 * s, WHITE)
def sotaom(im, u=0.0): im[:] = _sot()
def mesaq(im, x, y, w=620): rrect(im, x - w / 2, y, x + w / 2, y + 34, 6, (150, 96, 60)); [rrect(im, x + e * (w / 2 - 50) - 14, y + 34, x + e * (w / 2 - 50) + 14, y + 200, 3, (112, 70, 46)) for e in (-1, 1)]
# ---------- o motivo ----------
def _rosto(im, x, y, r, t, mood, c=INK):
    bl = (t + x * .01) % 3.3 < .12
    for e in (-1, 1):
        X = x + e * r * .42
        if bl or mood == 'dorme': line(im, (X - r * .18, y - r * .1), (X + r * .18, y - r * .1), c, r * .10)
        else: circ(im, (X, y - r * .12), r * .25, WHITE); circ(im, (X + r * .05, y - r * .08), r * .13, c)
        if mood in ('triste', 'medo'): line(im, (X - r * .2 * e, y - r * .58), (X + r * .24 * e, y - r * .42), c, r * .10)
    if mood == 'riso': poly(im, [(x + r * .32 * math.cos(a), y + r * .28 + r * .26 * math.sin(a)) for a in np.linspace(0, math.pi, 10)], (130, 28, 50))
    elif mood in ('medo', 'canta'): ell(im, (x, y + r * .42), r * .17, r * (.12 + .14 * abs(math.sin(t * 7))), (130, 28, 50))
    elif mood == 'triste': pline(im, [(x + r * .28 * math.cos(a), y + r * .56 - r * .2 * math.sin(a)) for a in np.linspace(0, math.pi, 8)], c, r * .10)
    else: line(im, (x - r * .2, y + r * .4), (x + r * .2, y + r * .4), c, r * .10)
def mot(im, x, y, s=1.0, t=0.0, mood='canta', cs=(CYAN, YELLOW, ORANGE), on=None, labs=False, q=(1, 1, 1), face=True, dy=34, anda=0.0):
    """três notas: duas curtas ligadas por uma barra e uma longa; y = linha do ré; on = nota que toca agora"""
    P3 = [(-150, -dy), (-20, 0), (150, 0)]; top = -210
    for k in range(3):
        if q[k] <= .03: continue
        px, py = P3[k]; jp = -16 * abs(math.sin(t * 5 + k)) * anda - (20 if on == k else 0); X, Y, r = x + px * s, y + (py + jp) * s, (48 if k < 2 else 56) * s * back(q[k]); c = cs[k]; z = (34 if k < 2 else 40) * s
        if face: a = 9 * math.sin(t * 8 + k) * anda; [pline(im, [(X + e * r * .4, Y + r * .6), (X + e * r * .5 + e * a, Y + r * 1.25), (X + e * r * .8 + e * a, Y + r * 1.28)], INK, 8 * s) for e in (-1, 1)]
        line(im, (X + z, Y), (X + z, y + (top + jp - (14 if k == 2 else 0)) * s), mix(c, INK, .25), 13 * s)
        if on == k: layer(im, .35, lambda v: circ(v, (X, Y), r * 1.6, c))
        ell(im, (X, Y), r, r * .84, c, -14)
        if k == 2 and not face: pass
        if face: _rosto(im, X, Y, r * .82, t + k, mood)
        if labs: T(im, ('mi bemol', 'ré', 'ré')[k], X, y + (px * 0 + 112) * s, int(38 * s), c, 'bold'); T(im, ('curta', 'curta', 'longa')[k], X, y + 162 * s, int(34 * s), WHITE, 'it')
    if q[1] > .6: a, b = x + (-150 + 34) * s, x + (-20 + 34) * s; poly(im, [(a - 6 * s, y + top * s), (b + 6 * s, y + top * s), (b + 6 * s, y + (top + 34) * s), (a - 6 * s, y + (top + 34) * s)], mix(cs[0], INK, .25))
def motd(d, q=.34, rep=3):
    """nota do motivo que soa no instante d (ou None)"""
    if d < 0: return None
    b = d / q; c = b % 2
    return None if b > 2 * rep + 2 else (0 if c < .5 else 1 if c < 1 else 2)
def seis_(im, n, y=806, x=960, u=9.0):
    [line(im, (x - 430, y - 36 + 18 * j), (x + 430, y - 36 + 18 * j), (150, 130, 180), 3) for j in range(5)]
    for k in range(6): X = x + (k - 2.5) * 140; q = 1 if k < n - 1 else (eio(ramp(u, .8, .6)) if k == n - 1 else 0); Y = y + (-18, -9, 9, 0, 18, -9)[k]; c = mix((84, 70, 112), PCOL[k], q); line(im, (X + 19, Y), (X + 19, Y - 78), c, 7); ell(im, (X, Y), 25, 19, c, -16)
STOPS = ['O SUSPIRO', 'O CHÃO QUE TREME', 'DOIS MUNDOS', 'A TEMPESTADE', 'A VOLTA DIFERENTE', 'A LENDA E OS FATOS']
def stops_(num):
    def fn(im, u, w):
        u += .8; c = PCOL[num - 1]
        [lambda: somf(im, 0, u), lambda: somf(im, 2, u), lambda: (mundo(im, 0, 0, 960, u), mundo(im, 1, 960, W, u)), lambda: temp(im, u), lambda: mundo(im, 0, 0, W, u, 1640), lambda: viena(im, u, 1)][num - 1]()
        mot(im, 440, 560, 1.25, u, ('triste', 'medo', 'riso', 'medo', 'triste', 'neutro')[num - 1], anda=1.0, q=[P(u, .3 + .15 * k) for k in range(3)])
        layer(im, P(u, .3) * .95, lambda v: (rrect(v, 790, 250, 1700, 660, 34, NOITE), rrect(v, 790, 250, 1700, 660, 34, c, 8)))
        pop(im, f'COMPASSO {num}', 1245, 350, 92, c, u, .5); L = STOPS[num - 1].split(' '); n = len(L)
        if n == 2: pop(im, STOPS[num - 1], 1245, 520, 150, WHITE, u, .75, maxw=840)
        else: cut = min(range(1, n), key=lambda i: abs(len(' '.join(L[:i])) - len(' '.join(L[i:])))); pop(im, ' '.join(L[:cut]), 1245, 462, 98, WHITE, u, .75, maxw=840); pop(im, ' '.join(L[cut:]), 1245, 580, 98, WHITE, u, .9, maxw=840)
        layer(im, .8 * P(u, .5), lambda v: rrect(v, 500, 722, 1420, 850, 24, NOITE)); seis_(im, num, 800, 960, u)
    return fn
# ---------- planta da forma ----------
SEC = [('EXPOSIÇÃO', 100, YELLOW), ('DESENVOLVIMENTO', 64, RED), ('REEXPOSIÇÃO', 135, GREEN)]
def plan(im, u, ats=(0, 0, 0), y=470, h=170, foco=None, pos=None, sub=True, x0=130, x1=1790, labs=None):
    """blocos no tamanho real de cada seção (100, 64 e 135 compassos); pos de 0 a 1 = marcador"""
    X = x0; wt_ = (x1 - x0 - 40) / 299; E_ = []
    for k, (s, n, c) in enumerate(SEC):
        w = n * wt_; q = P(u, ats[k]); a = q * (1 if foco in (None, k) else .35); E_.append((X, X + w))
        layer(im, .3, lambda v: rrect(v, X, y - h / 2, X + w, y + h / 2, 22, (190, 180, 230), 4))
        def f(v, X=X, w=w, c=c, s=s, k=k):
            rrect(v, X, y - h / 2, X + w * q, y + h / 2, 22, mix(c, NOITE, .25)); rrect(v, X, y - h / 2, X + w * q, y + h / 2, 22, c, 6)
            if q > .7 and w > 150: T(v, s, X + w / 2, y - (h * .18 if sub else 0), 66, WHITE, 'anton', maxw=int(w - 36)); T(v, (labs or ('apresenta', 'desmonta', 'traz de volta'))[k], X + w / 2, y + h * .24, 42, INK if k != 1 else WHITE, 'bold', maxw=int(w - 30)) if sub else None
        layer(im, a, f); X += w + 20
    if pos is not None: p = x0 + pos * (x1 - x0); poly(im, [(p, y - h / 2 - 8), (p - 26, y - h / 2 - 56), (p + 26, y - h / 2 - 56)], WHITE)
    return E_
# ---------- teclado ----------
def teclm(im, x0, y0, w=1180, h=330, on=(), a=1.0, n=10, first=0):
    """teclado a partir do dó: on = {semitom: cor}"""
    wh = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19][:n]; tw = w / n; on = dict(on)
    def f(v):
        rrect(v, x0 - 16, y0 - 16, x0 + w + 16, y0 + h + 16, 14, (30, 22, 40))
        for i, m in enumerate(wh): rrect(v, x0 + i * tw + 2, y0, x0 + (i + 1) * tw - 2, y0 + h + (8 if m in on else 0), 8, on.get(m, (250, 248, 240)))
        for i, m in enumerate(wh[:-1]):
            if wh[i + 1] - m == 2: rrect(v, x0 + (i + 1) * tw - tw * .3, y0, x0 + (i + 1) * tw + tw * .3, y0 + h * .6 + (8 if m + 1 in on else 0), 6, on.get(m + 1, (26, 22, 34)))
    layer(im, a, f); return lambda m: (x0 + (wh.index(m) + .5) * tw, y0 + h * .82) if m in wh else (x0 + (wh.index(m - 1) + 1) * tw, y0 + h * .42)
# ---------- objetos ----------
def calh(im, x, y, s, mes, dia, ano, c=RED, q=1.0, a=0):
    if q <= .03: return
    layer(im, q, lambda v: (rrect(v, x - 120 * s, y - 130 * s, x + 120 * s, y + 130 * s, 16 * s, (250, 246, 234)), rrect(v, x - 120 * s, y - 130 * s, x + 120 * s, y - 62 * s, 16 * s, c), T(v, mes, x, y - 96 * s, int(46 * s), WHITE, 'anton', maxw=int(210 * s)), T(v, dia, x, y + 20 * s, int(128 * s), INK, 'anton', maxw=int(212 * s)), T(v, ano, x, y + 106 * s, int(36 * s), (110, 90, 100), 'bold')))
def catal(im, x, y, s, u, q=1.0, hl='550'):
    """catálogo aberto, com a linha 550 destacada"""
    def f(v):
        poly(v, [(x - 400 * s, y - 230 * s), (x, y - 200 * s), (x, y + 240 * s), (x - 400 * s, y + 210 * s)], (246, 236, 212)); poly(v, [(x + 400 * s, y - 230 * s), (x, y - 200 * s), (x, y + 240 * s), (x + 400 * s, y + 210 * s)], (236, 224, 196)); line(v, (x, y - 200 * s), (x, y + 240 * s), (150, 110, 80), 6 * s); poly(v, [(x - 412 * s, y - 220 * s), (x - 400 * s, y + 224 * s), (x, y + 256 * s), (x + 400 * s, y + 224 * s), (x + 412 * s, y - 220 * s), (x + 400 * s, y + 210 * s), (x, y + 240 * s), (x - 400 * s, y + 210 * s)], VINHO)
        T(v, 'CATÁLOGO', x - 205 * s, y - 150 * s, int(54 * s), VINHO, 'anton'); T(v, 'KÖCHEL', x - 205 * s, y - 84 * s, int(66 * s), VINHO, 'anton'); [line(v, (x - 340 * s, y + (-10 + 40 * j) * s), (x - 70 * s, y + (-8 + 40 * j) * s), (190, 170, 150), 6 * s) for j in range(5)]
        for j, (n, t_) in enumerate((('543', 'Sinfonia 39'), ('550', 'Sinfonia 40'), ('551', 'Sinfonia 41'))): Y = y + (-120 + 110 * j) * s; rrect(v, x + 30 * s, Y - 42 * s, x + 370 * s, Y + 42 * s, 12 * s, YELLOW) if n == hl else None; T(v, 'K. ' + n, x + 100 * s, Y, int(48 * s), VINHO, 'anton'); T(v, t_, x + 265 * s, Y, int(34 * s), INK, 'bold')
    layer(im, q, f)
def cartam(im, x, y, s=1.0, a=-5, l1='', q=1.0):
    F = lambda p: xf(p, x, y, s, a); layer(im, q, lambda v: (poly(v, F([(-190, -130), (190, -130), (190, 130), (-190, 130)]), (246, 234, 206)), [line(v, *F([(-150, -70 + 34 * j), (150 - 60 * (j == 4), -70 + 34 * j)]), (150, 126, 120), 5 * s) for j in range(5)], circ(v, F([(130, 90)])[0], 32 * s, (186, 34, 52)), circ(v, F([(130, 90)])[0], 20 * s, (220, 70, 80)), T(v, l1, *F([(-60, -104)])[0], int(40 * s), VINHO, 'anton') if l1 else None))
def qmusi(im, x, y, s, k, u, i=0, toca=1.0): musico(im, x, y, s, k, u, i, toca)
INST = {'FLAUTA': (lambda v, x, y, s, u: flauta(v, x, y, s), 1), 'OBOÉS': (lambda v, x, y, s, u: [oboe(v, x + d * 42 * s, y, s, 72 + 8 * d) for d in (-1, 1)], 2), 'FAGOTES': (lambda v, x, y, s, u: [fagote(v, x + d * 52 * s, y, s) for d in (-1, 1)], 2), 'TROMPAS': (lambda v, x, y, s, u: trompa(v, x - 20 * s, y, s), 2), 'CORDAS': (lambda v, x, y, s, u: (viol(v, x, y + 30 * s, .9 * s, 14), arcada(v, (x - 110 * s, y + 60 * s), (x + 110 * s, y + 20 * s), .8 * s)), 0), 'CLARINETES': (lambda v, x, y, s, u: [clarinete(v, x + d * 42 * s, y, s, 66 + 10 * d) for d in (-1, 1)], 2)}
def oboe(im, x, y, s=1.0, a=72, c=(88, 52, 38)): f = lambda p: xf([p], x, y, s, a)[0]; line(im, f((-140, 0)), f((118, 0)), c, 16 * s); poly(im, [f((108, -9)), f((150, -20)), f((150, 20)), f((108, 9))], c); [circ(im, f((z, 0)), 5 * s, OURO) for z in range(-90, 100, 30)]; line(im, f((-140, 0)), f((-172, 0)), (230, 200, 140), 6 * s)
def fagote(im, x, y, s=1.0, c=(140, 66, 40)): line(im, (x, y - 160 * s), (x, y + 130 * s), c, 24 * s); line(im, (x + 22 * s, y - 60 * s), (x + 22 * s, y + 130 * s), mix(c, INK, .2), 20 * s); rrect(im, x - 16 * s, y + 118 * s, x + 36 * s, y + 146 * s, 8 * s, OURO); rrect(im, x - 15 * s, y - 168 * s, x + 15 * s, y - 148 * s, 4, CREME); pline(im, [(x + 24 * s, y - 60 * s), (x + 30 * s, y - 92 * s), (x + 64 * s, y - 100 * s)], SILVER, 7 * s)
def tremo(im, u, y=760, f=1.0, c=ORANGE): [pline(im, [(x, y + 26 * j + f * (12 - 2 * j) * math.sin(x * .05 + u * 26 + j)) for x in range(-10, W + 30, 14)], mix(c, NOITE, .2 * j), 9) for j in range(4)]
def bloque(im, x, y, n, s, c, u, mood='medo', on=None):
    """n notas de um tema, em bloquinhos com rosto"""
    hs = (0, -30, -30, 0, -30, -30, 0, -30, -30, 70, 60, 40)[:n]
    for i, h in enumerate(hs): X = x + (i - (n - 1) / 2) * 82 * s; rrect(im, X - 34 * s, y - (34 + h) * s + 6 * math.sin(u * 9 + i), X + 34 * s, y + (34 - h) * s + 6 * math.sin(u * 9 + i), 14 * s, WHITE if on == i else (CYAN, YELLOW, ORANGE)[i % 3] if c is None else c); _rosto(im, X, y - h * s + 6 * math.sin(u * 9 + i), 26 * s, u + i, mood)
def onda40(im, x0, x1, y, q, u, f=1.0):
    """linha de volume: baixinho e, de repente, forte"""
    n = 60; [rrect(im, lerp(x0, x1, i / n), y - z * f, lerp(x0, x1, i / n) + (x1 - x0) / n * .62, y + z * f, 5, c) for i in range(n) if i / n <= q for z, c in [((16 + 10 * abs(math.sin(i * 1.3 + u * 6)), CYAN) if i < n * .5 else (90 + 70 * abs(math.sin(i * 1.9 + u * 8)), ORANGE))]]
def sub_(im, s, u, at, y=800, size=46, x=960, c=WHITE): pl(im, s, x, y, size, c, u, at)
