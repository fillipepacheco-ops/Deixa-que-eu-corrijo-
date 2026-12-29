# Desenhos de "Judite decapitando Holofernes" (PAS 2): luz no escuro. dark (palco escuro com facho lateral, 5 tons), teneb (escurece qualquer cena, menos a zona de luz: tenebrismo), esq (esquema NOSSO da composição, sem sangue: 3 figuras, espada, lençol;
# lin = linhas dos braços, alvo = anel no centro, napoles = cores da 1ª versão), carq (esquema da cena de Caravaggio, com a criada só observando), suz (esquema de Suzana), galeria (parede de museu), atelie, cavl (cavalete), pale e seisp (paleta de seis tintas: progresso),
# pinc (pincel), espd (espada), betul (cidade cercada: noite, dia, tarde), tendai (tenda do general por dentro), dormg (general dormindo), academ, bracoz (braço com manga arregaçada), bracel (bracelete), parab (canhão e parábola), prova (folha de item), calma e tensa (Renascimento x Barroco), tel180.
# Regra: o golpe e o sangue nunca aparecem. Violência sexual só em palavras, com o Ligue 180. Uso: from tenebra import *. Servem para Folies-Bergère, Liszt, O último tamoio, Fascinação, teto de Ataíde e toda obra de pintura.
from luas import *
import engine as _E
from renda import tempo, balz, riscado, gh
from baralho import medc, pensab
from defunto import balao, cit
from tapajos_noite import halo
from defunto import pl
AMB = (255, 214, 140); BREU = (16, 10, 14); VINHO = (150, 34, 48); DOUR = (222, 170, 62); AZT = (60, 104, 168); LENC = (240, 234, 222); MAD = (120, 76, 48); PELE = (238, 196, 160)
GM.update({
 'judi': dict(sk=(242, 204, 172), c=DOUR, pc=DOUR, hc=(134, 78, 44), saia=1, cq=1, col=1), 'abra': dict(sk=(224, 176, 138), c=AZT, pc=AZT, hc=(66, 44, 38), saia=1, cq=1),
 'velhc': dict(sk=(206, 164, 130), c=(110, 92, 80), pc=(110, 92, 80), hc=(214, 210, 204), saia=1, cq=1, xale=(84, 66, 60)), 'arte': dict(sk=(240, 200, 166), c=(52, 122, 92), pc=(52, 122, 92), hc=(74, 44, 34), saia=1, cq=1),
 'holo': dict(sk=(206, 152, 112), c=(120, 126, 142), pc=(104, 40, 46), hc=(40, 28, 26), barba=1, faixa=1), 'oraz': dict(sk=(228, 180, 142), c=(92, 66, 50), pc=(60, 48, 44), hc=(140, 126, 116), barba=1, gr=(180, 60, 60)),
 'cara': dict(sk=(220, 170, 130), c=(34, 28, 36), pc=(44, 38, 46), hc=(26, 20, 22), barba=1, longo=1, gr=(150, 34, 48)), 'gali': dict(sk=(232, 188, 152), c=(66, 52, 84), pc=(50, 44, 62), hc=(206, 200, 194), barba=1, big=1, gr=(236, 236, 240)),
 'cosm': dict(sk=(232, 188, 152), c=(150, 34, 58), pc=(60, 40, 60), hc=(66, 44, 36), big=1, faixa=1, gr=(246, 240, 230)), 'juizt': dict(sk=(224, 178, 142), c=(120, 24, 40), pc=(120, 24, 40), hc=(190, 186, 184), saia=1, big=1, gr=(246, 240, 230)),
 'suzi': dict(sk=(242, 204, 172), c=LENC, pc=LENC, hc=(120, 70, 44), saia=1, longo=1), 'davi': dict(sk=(226, 178, 140), c=(214, 180, 120), pc=(150, 104, 66), hc=(96, 56, 36), desc=1, hd=1.2), 'goli': dict(sk=(196, 144, 106), c=(112, 116, 134), pc=(70, 62, 74), hc=(34, 26, 28), barba=1),
 'olim': dict(sk=(242, 206, 178), c=(70, 90, 170), pc=(70, 90, 170), hc=(226, 220, 214), saia=1, cq=1, col=1), 'moli': dict(sk=(230, 184, 148), c=(130, 60, 40), pc=(70, 50, 50), hc=(66, 44, 38), longo=1, big=1, gr=(250, 246, 236))})
# ---------- luz ----------
DK = [((14, 9, 14), (58, 32, 26)), ((20, 8, 16), (84, 24, 36)), ((8, 14, 26), (30, 52, 78)), ((12, 16, 12), (48, 58, 36)), ((22, 14, 8), (98, 62, 26))]
@lru_cache(10)
def _dark(k, lado):
    a, b = DK[k]; im = np.ascontiguousarray(np.array(grad(a, b))); lay = im.copy()
    for g in range(4): poly(lay, [(-60 if lado < 0 else W + 60, -90 + 30 * g), (-60 if lado < 0 else W + 60, 130 - 20 * g), ((1560 - 70 * g) if lado < 0 else (360 + 70 * g), H), ((420 + 70 * g) if lado < 0 else (1500 - 70 * g), H)], mix(b, AMB, .16 + .1 * g))
    lay = cv2.GaussianBlur(lay, (0, 0), 46); im = cv2.addWeighted(lay, .62, im, .38, 0); rrect(im, 0, 846, W, H, 0, mix(a, b, .35)); [line(im, (0, 876 + 48 * j), (W, 876 + 48 * j), mix(a, b, .15), 4) for j in range(5)]; return im
def dark(im, u=0.0, k=0, lado=-1): im[:] = _dark(k, lado); [layer(im, .16 + .3 * abs(math.sin(u * .8 + j)), lambda v, j=j: circ(v, ((171 * j + 16 * u) % W, (133 * j + 22 * math.sin(u * .5 + j)) % 800), 2 + j % 3, AMB)) for j in range(9)]
@lru_cache(40)
def _mk(x, y, rx, ry, mn): yy, xx = np.mgrid[0:H:4, 0:W:4]; d = np.sqrt(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2); m = mn + (1 - mn) * np.clip(1.45 - d * .95, 0, 1) ** 1.4; return cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
def teneb(im, q=1.0, x=960, y=480, rx=560, ry=480, mn=.10):
    """tenebrismo: q = força; só a zona de luz fica clara"""
    if q <= .02: return
    m = 1 - (1 - _mk(int(x), int(y), int(rx), int(ry), mn)) * q; im[:] = np.clip(im * m * np.array((1 + .05 * q, 1.0, 1 - .07 * q), np.float32), 0, 255).astype(np.uint8)
# ---------- objetos do pintor ----------
def espd(im, x, y, L_=300, a=0.0, s=1.0, c=(214, 222, 234), br=0.0):
    """espada: (x, y) = punho; a = graus (0 aponta para baixo)"""
    F = lambda p: xf([p], x, y, 1, a)[0]; w = 15 * s; poly(im, [F((-w, 20 * s)), F((w, 20 * s)), F((w * .8, L_ * .88)), F((0, L_)), F((-w * .8, L_ * .88))], c); poly(im, [F((0, 20 * s)), F((w, 20 * s)), F((w * .8, L_ * .88)), F((0, L_))], mix(c, INK, .28)); line(im, F((0, 26 * s)), F((0, L_ * .82)), WHITE, 3 * s)
    line(im, F((-56 * s, 14 * s)), F((56 * s, 14 * s)), OURO, 17 * s); [circ(im, F((e * 58 * s, 14 * s)), 12 * s, OURO) for e in (-1, 1)]; line(im, F((0, 8 * s)), F((0, -62 * s)), (110, 50, 40), 18 * s); circ(im, F((0, -72 * s)), 17 * s, OURO)
    if br > .02: _E.estr(im, *F((0, L_ * (.15 + .7 * ((br * .5) % 1)))), 22 * s, WHITE, br)
def pinc(im, x, y, L_=300, a=0.0, c=RED, s=1.0):
    """pincel: (x, y) = ponta com tinta; a = graus (0 = cabo para cima)"""
    F = lambda p: xf([p], x, y, 1, a)[0]; poly(im, [F((-13 * s, -74 * s)), F((13 * s, -74 * s)), F((4 * s, -L_)), F((-4 * s, -L_))], MAD); rrect(im, *map(min, zip(F((-15 * s, -78 * s)), F((15 * s, -50 * s)))), *map(max, zip(F((-15 * s, -78 * s)), F((15 * s, -50 * s)))), 3, SILVER) if abs(a) < 8 else poly(im, [F((-15 * s, -80 * s)), F((15 * s, -80 * s)), F((15 * s, -48 * s)), F((-15 * s, -48 * s))], SILVER)
    poly(im, [F((-15 * s, -50 * s)), F((15 * s, -50 * s)), F((17 * s, -24 * s)), F((0, 4 * s)), F((-17 * s, -24 * s))], c)
PP = [(-.62, -.10), (-.36, -.46), (.02, -.60), (.40, -.46), (.64, -.08), (.42, .30)]
def pale(im, x, y, s=1.0, n=6, u=9.0, num=True, t=0.0):
    """paleta de madeira com seis tintas; n acesas, a última acende com u"""
    pts = [(x + (330 * math.cos(a) + 24 * math.cos(2 * a)) * s, y + (205 * math.sin(a) + 14 * math.sin(3 * a)) * s) for a in np.linspace(0, 2 * math.pi, 60)]; poly(im, [(a + 10 * s, b + 16 * s) for a, b in pts], (12, 8, 10)); poly(im, pts, (206, 152, 98)); pline(im, pts, (146, 98, 60), 8 * s); ell(im, (x - 70 * s, y + 108 * s), 46 * s, 32 * s, (30, 18, 20))
    for k, (a, b) in enumerate(PP):
        X, Y = x + a * 330 * s, y + b * 205 * s * 1.05; on = k < n; q = 1 if k < n - 1 else ramp(u, .8, .5); r = 46 * s; circ(im, (X, Y), r * .62, (150, 108, 72))
        if on and q > .02:
            z = back(q); layer(im, .25 * q, lambda v: circ(v, (X, Y), r * 1.6, PCOL[k])); [circ(im, (X + r * .5 * math.cos(j * 1.26 + k), Y + r * .5 * math.sin(j * 1.26 + k)), r * .62 * z, PCOL[k]) for j in range(5)]; circ(im, (X, Y), r * .8 * z, PCOL[k]); ell(im, (X - r * .3, Y - r * .35), r * .26 * z, r * .16 * z, mix(PCOL[k], WHITE, .6))
        if num: T(im, str(k + 1), X, Y, int(50 * s), INK if on else (206, 160, 116), 'anton')
def seisp(im, n, y=800, x=960, u=9.0, gap=130):
    for k in range(6):
        X = x + (k - 2.5) * gap; on = k < n; q = 1 if k < n - 1 else ramp(u, .8, .5); circ(im, (X, y), 40, (52, 36, 40)); circ(im, (X, y), 40, (110, 84, 76), 4)
        if on and q > .02: z = back(q); [circ(im, (X + 20 * math.cos(j * 1.26 + k), y + 20 * math.sin(j * 1.26 + k)), 24 * z, PCOL[k]) for j in range(5)]; circ(im, (X, y), 32 * z, PCOL[k])
        T(im, str(k + 1), X, y, 40, INK if on else (140, 116, 110), 'anton')
STJ = ['A VIÚVA E O GENERAL', 'LUZ NO ESCURO', 'DUAS CONTRA UM', 'O CENTRO DE TUDO', 'A PINTORA NO TRIBUNAL', 'VINGANÇA OU PROFISSÃO?']
def stopj(num):
    def fn(im, u, w):
        u += .8; c = PCOL[num - 1]; dark(im, u, (4, 0, 1, 2, 3, 0)[num - 1], -1 if num % 2 else 1); q = P(u, .15)
        pale(im, 960, 236, .82, num, u, t=u); z = eo(ramp(u, .3, .6)); pinc(im, 960 + PP[num - 1][0] * 330 * .82 + 260 * (1 - z), 236 + PP[num - 1][1] * 205 * .86 - 120 * (1 - z), 250, 38, c, .9)
        layer(im, q * .86, lambda v: rrect(v, 330, 432, 1590, 716, 40, BREU)); layer(im, q, lambda v: rrect(v, 330, 432, 1590, 716, 40, c, 6)); pop(im, f'PINCELADA {num}', 960, 500, 70, c, u, .3); pop(im, STJ[num - 1], 960, 618, 126, WHITE, u, .55, maxw=1180); seisp(im, num, 788, 960, u)
    return fn
# ---------- quadros ----------
def _bust(v, X, Y, S, sk, c, hc, inc=0.0, t=0.0, mood=1, lenco=None):
    F = lambda p: xf([p], X, Y, S, inc)[0]; poly(v, [F(p) for p in ((-92, 150), (-86, 40), (-52, 6), (52, 6), (86, 40), (92, 150))], c); poly(v, [F(p) for p in ((-34, 6), (34, 6), (0, 46))], sk); line(v, F((0, 14)), F((0, -30)), mix(sk, INK, .18), 34 * S)
    circ(v, F((-6, -86)), 66 * S, hc); circ(v, F((30, -146)), 26 * S, hc) if not lenco else None; ell(v, F((-4, -66)), 48 * S, 57 * S, sk, inc); poly(v, [F((52 * math.cos(a) - 4, -80 + 50 * math.sin(a))) for a in np.linspace(math.pi, 2 * math.pi, 16)] + [F((30, -92)), F((-10, -108)), F((-44, -84))], lenco or hc)
    for e in (-1, 1): circ(v, F((-14 + e * 18, -58)), 5.5 * S, INK); line(v, F((-14 + e * 18 - 11, -72 + e * 2)), F((-14 + e * 18 + 11, -72 - e * 2)), mix(hc, INK, .4), 6 * S)
    pline(v, [F((-16, -52)), F((-22, -40)), F((-14, -38))], mix(sk, INK, .3), 4 * S); line(v, F((-24, -24)), F((-4, -25)), (150, 60, 60), 6 * S)
def _brc(v, pts, manga, sk, w): pline(v, pts[:2], manga, w * 1.55); [circ(v, p, w * .77, manga) for p in pts[:2]]; pline(v, [lp2(pts[0], pts[1], .72)] + list(pts[1:]), sk, w); [circ(v, p, w / 2, sk) for p in pts[1:]]
def moldq(im, x, y, w, h, c=OURO): rrect(im, x - w / 2 - 34, y - h / 2 - 34 + 14, x + w / 2 + 34 + 10, y + h / 2 + 34 + 14, 8, (8, 6, 8)); rrect(im, x - w / 2 - 34, y - h / 2 - 34, x + w / 2 + 34, y + h / 2 + 34, 8, mix(c, INK, .35)); rrect(im, x - w / 2 - 26, y - h / 2 - 26, x + w / 2 + 26, y + h / 2 + 26, 6, c); rrect(im, x - w / 2 - 10, y - h / 2 - 10, x + w / 2 + 10, y + h / 2 + 10, 4, mix(c, INK, .45))
def quad(im, x, y, w, h, fn, c=OURO, luz=0.0):
    """moldura dourada com desenho fn(v) recortado"""
    if luz > .02: halo(im, x, y, max(w, h) * 1.15, .34 * luz)
    moldq(im, x, y, w, h, c); v = im.copy(); fn(v); x0, x1, y0, y1 = [int(z) for z in (max(0, x - w / 2), min(im.shape[1], x + w / 2), max(0, y - h / 2), min(im.shape[0], y + h / 2))]; im[y0:y1, x0:x1] = v[y0:y1, x0:x1]
def esq(im, x, y, h=600, u=0.0, luz=1.0, lin=0.0, alvo=0.0, hl=None, napoles=False, mol=True, gui=0.0, mv=1.0):
    """esquema nosso da composição (largura .84 h). hl: 'judi', 'abra', 'holo', 'cor' ou None"""
    S = h / 700; w = h * .84; F = lambda a, b: (x + a * S, y + b * S); cj, ca = (AZT, (176, 48, 52)) if napoles else (DOUR, AZT); m = 3 * math.sin(u * 2.4) * mv
    pj, pc, pe = F(4, 34 + m), F(-34, 118 + m), F(20, -8 + m)
    def f(v):
        bgfill(v, (15, 10, 13), y - h / 2 - 2, y + h / 2 + 2, x - w / 2 - 2, x + w / 2 + 2); layer(v, .5, lambda z: poly(z, [F(-300, -360), F(-120, -360), F(330, 360), F(-160, 360)], (74, 46, 34)))
        poly(v, [F(-300, 120), F(-190, 84), F(-60, 130), F(110, 112), F(300, 150), F(300, 360), F(-300, 360)], LENC); [pline(v, [F(a, 150), F(a + 30, 230), F(a + 10, 350)], (206, 196, 184), 7 * S) for a in (-240, -120, 30, 150, 250)]
        poly(v, [F(-300, -30), F(-210, -40), F(-150, 40), F(-176, 150), F(-300, 190)], VINHO); [pline(v, [F(-290, 10 + 44 * j), F(-220, 16 + 40 * j), F(-176, 40 + 34 * j)], (112, 22, 36), 7 * S) for j in range(3)]
        _bust(v, *F(-52, -150), S * 1.02, (226, 180, 142), ca, (66, 44, 38), 6, u, 1, lenco=(222, 112, 88)); poly(v, [F(-150, 0), F(-140, -90), F(40, -90), F(44, 10)], ca)
        _brc(v, [F(-196, 168), F(-176, 40), F(-104, -20 + m)], VINHO, (206, 152, 112), 40 * S); _brc(v, [F(-60, 190), F(40, 170), F(-6, 90)], (206, 152, 112), (206, 152, 112), 38 * S)
        ell(v, F(-92, 176), 74 * S, 58 * S, (42, 30, 28), -14); [pline(v, [F(-150 + 22 * j, 150 + 6 * j), F(-140 + 24 * j, 196), F(-150 + 26 * j, 222)], (70, 50, 44), 6 * S) for j in range(5)]   # só o cabelo do general, de costas
        _bust(v, *F(168, -112), S * 1.08, PELE, cj, (134, 78, 44), -8, u, 1); poly(v, [F(84, 130), F(96, 0), F(150, -100), F(262, -70), F(300, 60), F(300, 170)], cj); [pline(v, [F(150 + 34 * j, 0), F(140 + 40 * j, 80), F(130 + 46 * j, 150)], mix(cj, INK, .22), 6 * S) for j in range(4)]
        _brc(v, [F(-126, -92), F(-128, 14), pc], ca, (226, 180, 142), 34 * S); _brc(v, [F(18, -92), F(28, 0), F(-58, 60 + m)], ca, (226, 180, 142), 34 * S)
        espd(v, *pj, 214 * S, 24, S * .92, br=u if mv else 0); poly(v, [F(-120, 232), F(60, 214), F(120, 300), F(-140, 320)], LENC); _brc(v, [F(118, -40), F(110, 52), pj], cj, PELE, 38 * S); _brc(v, [F(150, 20), F(74, 118), pc], cj, PELE, 36 * S); circ(v, pj, 25 * S, PELE); circ(v, pc, 23 * S, PELE); arc(v, F(66, 46), 20 * S, 26 * S, 0, 360, OURO, 7 * S)
        if luz < .99: layer(v, 1 - luz, lambda z: bgfill(z, (8, 5, 8), y - h / 2 - 2, y + h / 2 + 2, x - w / 2 - 2, x + w / 2 + 2))
        if hl in ('judi', 'abra', 'holo'): X, Y, R1, R2 = {'judi': (150, -90, 175, 210), 'abra': (-60, -130, 150, 190), 'holo': (-110, 140, 180, 130)}[hl]; o = v.copy(); teneb(v, .85, *F(X, Y), R1 * S * .9, R2 * S * .9, .15)
    quad(im, x, y, w, h, f, luz=luz) if mol else f(im)
    if gui > .02: layer(im, .8 * gui, lambda v: (dash(v, (x, y - h / 2), (x, y + h / 2), WHITE, 4), dash(v, (x - w / 2, y + 10 * S), (x + w / 2, y + 10 * S), WHITE, 4)))
    if lin > .02:
        C_ = F(-4, 40)
        for k, (a, c) in enumerate(((F(-190, 170), RED), (F(-126, -96), CYAN), (F(24, -96), CYAN), (F(140, -56), YELLOW), (F(196, 60), YELLOW))):
            q = eo(ramp(lin * 5 - k * .8, 0, 1)); (line(im, a, lp2(a, C_, q), BREU, 20 * S + 6), arrow(im, a, lp2(a, C_, q * .92), c, max(5, 11 * S), 34 * S)) if q > .05 else None
    if alvo > .02: z = 1 + .06 * math.sin(u * 5); [layer(im, a, lambda v, r=r: circ(v, F(-4, 40), r * S * z, WHITE, 9 * S)) for r, a in ((74 * alvo, 1), (110 * alvo, .5), (150 * alvo, .25))]
def carq(im, x, y, h=560, u=0.0):
    """esquema nosso da cena de Caravaggio: Judite recua, a criada velha só observa"""
    w = h * 1.2; S = h / 560; F = lambda a, b: (x + a * S, y + b * S)
    def f(v):
        bgfill(v, (14, 10, 12), y - h / 2, y + h / 2, x - w / 2, x + w / 2); poly(v, [F(-340, -290), F(-60, -290), F(-20, -120), F(-120, -60), F(-340, -30)], VINHO); [pline(v, [F(-300 + 70 * j, -280), F(-280 + 66 * j, -160), F(-300 + 60 * j, -60)], (108, 20, 34), 9 * S) for j in range(4)]
        poly(v, [F(-340, 110), F(-100, 90), F(20, 150), F(20, 290), F(-340, 290)], LENC); ell(v, F(-120, 86), 60 * S, 50 * S, (42, 30, 28)); poly(v, [F(-330, 190), F(-240, 90), F(-120, 130), F(-90, 220)], (206, 152, 112)); _bust(v, *F(236, -60), S * .84, (206, 164, 130), (110, 92, 80), (214, 210, 204), -4, u, lenco=(196, 186, 170)); poly(v, [F(160, 60), F(320, 60), F(340, 290), F(140, 290)], (110, 92, 80))
        _bust(v, *F(96, -96), S * .92, (246, 214, 186), (236, 228, 214), (190, 130, 70), 10, u); poly(v, [F(20, 40), F(190, 40), F(200, 290), F(10, 290)], (170, 130, 80)); espd(v, *F(-20, 24), 160 * S, 66, S * .7); _brc(v, [F(40, -50), F(20, 10), F(-22, 24)], (236, 228, 214), (246, 214, 186), 26 * S); _brc(v, [F(130, -40), F(60, 50), F(-70, 54)], (236, 228, 214), (246, 214, 186), 26 * S)
    quad(im, x, y, w, h, f, luz=1)
def suz(im, x, y, h=560, u=0.0):
    """esquema nosso de "Suzana e os anciãos": ela se protege, eles cochicham atrás do muro"""
    w = h * .8; S = h / 560; F = lambda a, b: (x + a * S, y + b * S)
    def f(v):
        bgfill(v, (120, 170, 206), y - h / 2, y + h / 2, x - w / 2, x + w / 2)
        for a, hc, c in ((-50, (90, 84, 82), (150, 60, 50)), (62, (44, 32, 30), (84, 70, 96))): X, Y = F(a, -176); poly(v, [(X - 90 * S, Y + 130 * S), (X - 70 * S, Y + 40 * S), (X + 70 * S, Y + 40 * S), (X + 90 * S, Y + 130 * S)], c); circ(v, (X, Y - 6 * S), 46 * S, hc); ell(v, (X, Y + 4 * S), 36 * S, 42 * S, (214, 168, 132)); poly(v, [(X - 32 * S, Y + 14 * S), (X + 32 * S, Y + 14 * S), (X, Y + 62 * S)], hc); [circ(v, (X + e * 14 * S, Y), 5 * S, INK) for e in (-1, 1)]
        rrect(v, x - w / 2, F(0, -76)[1], x + w / 2, y + h / 2, 0, (176, 168, 158)); [line(v, F(-240, b), F(240, b), (150, 142, 134), 5 * S) for b in (-20, 60)]; rrect(v, x - w / 2, F(0, 130)[1], x + w / 2, y + h / 2, 0, (150, 142, 134)); gm(v, *F(0, 252), S * .98, 'suzi', 'pe', u, 'triste', 1, mE=(-20, -300), mD=(74, -300))
    quad(im, x, y, w, h, f, luz=1)
def calma(v, x, y, S, u=0.0):
    """Renascimento: triângulo estável, luz igual, paisagem"""
    bgfill(v, (150, 200, 224), y - 320 * S, y + 60 * S, x - 330 * S, x + 330 * S); bgfill(v, (120, 168, 112), y + 60 * S, y + 320 * S, x - 330 * S, x + 330 * S); [ell(v, (x + a * S, y + 70 * S), 170 * S, 60 * S, (96, 148, 110)) for a in (-230, 240)]; [gm(v, x + a * S, y + b * S, z * S, q, 'peito', u, 'neutro', d) for a, b, z, q, d in ((-150, 250, .9, 'zen', 1), (150, 250, .9, 'arte', -1), (0, 262, 1.24, 'virg', 1))]
def tensa(v, x, y, S, u=0.0): esq(v, x, y, 700 * S, u, mol=False)
# ---------- lugares ----------
@lru_cache(4)
def _gal(k):
    a, b = (((112, 36, 48), (92, 28, 40)), ((44, 72, 78), (36, 60, 66)), ((74, 60, 100), (62, 50, 86)))[k]; im = np.zeros((H, W, 3), np.uint8); im[:] = a; [rrect(im, x, 0, x + 60, 770, 0, b) for x in range(0, W, 120)]; bgfill(im, (226, 214, 194), 770, 800); bgfill(im, (128, 84, 58), 800); [line(im, (0, 834 + 40 * j), (W, 834 + 40 * j), (102, 64, 44), 4) for j in range(7)]; bgfill(im, OURO, 0, 26); bgfill(im, mix(OURO, INK, .4), 26, 34); return im
def galeria(im, u=0.0, k=0, xs=(960,)): im[:] = _gal(k); [layer(im, .15, lambda v, x=x: poly(v, [(x - 30, 34), (x + 30, 34), (x + 380, 770), (x - 380, 770)], AMB)) for x in xs]; [rrect(im, x - 46, 30, x + 46, 52, 6, (40, 30, 34)) for x in xs]
@lru_cache(2)
def _ate(k):
    im = np.ascontiguousarray(np.array(grad(((96, 66, 54), (56, 48, 70))[k], ((160, 112, 78), (96, 84, 104))[k]))); bgfill(im, (110, 72, 50), 800); [line(im, (0, 834 + 42 * j), (W, 834 + 42 * j), (86, 54, 38), 4) for j in range(6)]; rrect(im, 90, 90, 380, 520, 12, (74, 46, 34)); rrect(im, 112, 112, 358, 498, 6, (250, 222, 160)); line(im, (235, 112), (235, 498), (74, 46, 34), 12); line(im, (112, 300), (358, 300), (74, 46, 34), 12)
    layer(im, .16, lambda v: poly(v, [(112, 112), (358, 112), (1300, 860), (620, 860)], AMB)); rrect(im, 1500, 330, 1860, 350, 4, (74, 46, 34)); [rrect(im, 1530 + 62 * j, 330 - z, 1574 + 62 * j, 330, 8, PCOL[j]) for j, z in enumerate((70, 96, 60, 84, 72))]; return im
def atelie(im, u=0.0, k=0): im[:] = _ate(k)
def cavl(im, x, y, s=1.0, fn=None, w=360, h=430):
    """cavalete com tela; (x, y) = chão"""
    [line(im, (x + a * s, y), (x + b * s, y - 660 * s), MAD, 18 * s) for a, b in ((-170, -30), (170, 30), (0, 0))]; rrect(im, x - 210 * s, y - 200 * s, x + 210 * s, y - 180 * s, 4, mix(MAD, WHITE, .15)); X, Y = x, y - (200 + h / 2) * s; rrect(im, X - w / 2 * s, Y - h / 2 * s, X + w / 2 * s, Y + h / 2 * s, 4, (238, 228, 206))
    if fn:
        v = im.copy(); fn(v, X, Y); x0, x1, y0, y1 = int(X - (w / 2 - 10) * s), int(X + (w / 2 - 10) * s), int(Y - (h / 2 - 10) * s), int(Y + (h / 2 - 10) * s); im[max(0, y0):y1, max(0, x0):x1] = v[max(0, y0):y1, max(0, x0):x1]
@lru_cache(3)
def _bet(k):
    a, b, m, g = (((16, 18, 56), (84, 66, 120), (124, 104, 126), (62, 56, 84)), ((96, 170, 214), (250, 224, 170), (226, 190, 140), (206, 166, 104)), ((112, 48, 74), (244, 160, 96), (190, 126, 102), (140, 84, 70)))[k]; im = np.ascontiguousarray(np.array(grad(a, b))); r = np.random.RandomState(3)
    if k == 0: [circ(im, (r.uniform(0, W), r.uniform(0, 420)), r.uniform(1, 3), WHITE) for _ in range(90)]
    poly(im, [(0, 640), (260, 560), (560, 590), (760, 470), (960, 420), (1180, 470), (1400, 600), (1700, 560), (W, 620), (W, H), (0, H)], mix(g, b, .25)); lz = (255, 220, 130) if k != 1 else mix(m, INK, .5)
    for x, y, w, h in ((770, 470, 90, 120), (850, 430, 110, 170), (960, 410, 90, 210), (1040, 440, 120, 150), (1130, 480, 70, 100)): rrect(im, x, y - h + 60, x + w, y + 80, 0, mix(m, WHITE, .12 * ((x // 10) % 3))); [rrect(im, x + 18 + 34 * j, y - h + 86, x + 34 + 34 * j, y - h + 116, 4, lz) for j in range(int(w / 40))]
    rrect(im, 690, 470, 1250, 610, 0, m); [rrect(im, 690 + 56 * j, 446, 724 + 56 * j, 480, 0, m) for j in range(10)]; [line(im, (690, y), (1250, y), mix(m, INK, .18), 3) for y in (510, 545, 580)]; [(rrect(im, x - 44, 400, x + 44, 616, 0, mix(m, INK, .1)), [rrect(im, x - 44 + 34 * j, 380, x - 24 + 34 * j, 410, 0, mix(m, INK, .1)) for j in range(3)]) for x in (690, 1250)]; rrect(im, 930, 520, 1010, 612, 38, mix(MAD, INK, .3)); bgfill(im, g, 660); [ell(im, (r.uniform(0, W), r.uniform(690, H)), r.uniform(40, 130), 8, mix(g, INK, .14)) for _ in range(34)]; return im
def tendaz(im, x, y, s=1.0, c=VINHO, luz=0.0):
    poly(im, [(x - 150 * s, y), (x - 120 * s, y - 120 * s), (x, y - 220 * s), (x + 120 * s, y - 120 * s), (x + 150 * s, y)], c); [poly(im, [(x + a * 150 * s, y), (x + a * 120 * s, y - 120 * s), (x, y - 220 * s), (x + (a + .2) * 120 * s, y - 120 * s), (x + (a + .2) * 150 * s, y)], mix(c, WHITE, .22)) for a in (-.9, -.5, .3, .7)]; poly(im, [(x - 40 * s, y), (x, y - 130 * s), (x + 40 * s, y)], mix((30, 16, 24), (255, 206, 120), luz)); line(im, (x, y - 220 * s), (x, y - 270 * s), MAD, 7 * s); poly(im, [(x, y - 270 * s), (x + 50 * s, y - 254 * s), (x, y - 238 * s)], OURO)
def betul(im, u=0.0, k=0, tendas=1.0):
    im[:] = _bet(k)
    if k == 0: luaz(im, 1600, 160, 54, u)
    for j, (x, y, s) in enumerate(((150, 740, .8), (430, 700, .6), (1500, 700, .6), (1790, 740, .85), (330, 840, 1.0), (1620, 840, 1.0))):
        q = back(ramp(tendas * 3, j * .35, .6)); tendaz(im, x, y, s * q, (VINHO, (96, 60, 110))[j % 2], .8 if k == 0 else 0) if q > .06 else None
@lru_cache(2)
def _tdi(k):
    im = np.zeros((H, W, 3), np.uint8); im[:] = (96, 26, 40); [poly(im, [(960, -260), (x, H), (x + 130, H)], (124, 38, 50)) for x in range(-400, W + 500, 260)]; bgfill(im, (78, 46, 44), 800); ell(im, (960, 900), 860, 90, (128, 70, 50)); ell(im, (960, 900), 780, 74, (150, 90, 58)); [rrect(im, x - 12, 0, x + 12, 830, 0, MAD) for x in (120, 1800)]; return im
def tendai(im, u=0.0, luz=1.0): im[:] = _tdi(0); line(im, (960, 0), (960, 90), OURO, 6); ell(im, (960, 110), 46, 26, OURO); layer(im, .5 * luz, lambda v: circ(v, (960, 104), 40, (255, 226, 150))); teneb(im, 1 - .45 * luz, 960, 420, 900, 620, .12)
def taca(im, x, y, s=1.0, q=1.0): poly(im, [(x - 30 * s, y - 80 * s), (x + 30 * s, y - 80 * s), (x + 16 * s, y - 36 * s), (x - 16 * s, y - 36 * s)], OURO); line(im, (x, y - 38 * s), (x, y - 6 * s), OURO, 9 * s); ell(im, (x, y - 4 * s), 26 * s, 7 * s, OURO); ell(im, (x, y - 80 * s), 30 * s, 8 * s, (120, 20, 50) if q > .3 else mix(OURO, INK, .4))
def dormg(im, x, y, s=1.0, t=0.0):
    """general dormindo no leito, só cabeça e manta"""
    rrect(im, x - 420 * s, y - 60 * s, x + 420 * s, y + 60 * s, 14, MAD); rrect(im, x - 440 * s, y - 200 * s, x - 400 * s, y + 90 * s, 10, mix(MAD, INK, .3)); rrect(im, x + 400 * s, y - 130 * s, x + 440 * s, y + 90 * s, 10, mix(MAD, INK, .3)); rrect(im, x - 400 * s, y - 100 * s, x + 400 * s, y - 20 * s, 30, LENC); ell(im, (x - 290 * s, y - 110 * s), 100 * s, 42 * s, WHITE); b = 7 * math.sin(t * 1.6) * s
    poly(im, spl([(x - 210 * s, y - 40 * s), (x - 190 * s, y - 130 * s - b), (x - 40 * s, y - 176 * s - b), (x + 160 * s, y - 136 * s), (x + 390 * s, y - 110 * s), (x + 396 * s, y - 20 * s), (x - 210 * s, y - 20 * s)], 6), VINHO); X, Y = x - 280 * s, y - 144 * s; circ(im, (X - 8 * s, Y - 6 * s), 50 * s, (40, 28, 26)); ell(im, (X, Y), 44 * s, 44 * s, (206, 152, 112)); poly(im, [(X - 34 * s, Y + 12 * s), (X + 44 * s, Y + 4 * s), (X + 40 * s, Y + 44 * s), (X, Y + 58 * s)], (40, 28, 26)); [arc(im, (X + a * s, Y - 6 * s), 11 * s, 8 * s, 0, 180, INK, 5 * s) for a in (-8, 24)]; _E.zzz(im, X + 70 * s, Y - 60 * s, s * 1.3, t)
spl = _E.spl
def florenca(im, u=0.0): sky(im, (110, 176, 216), (250, 226, 178)); [ell(im, (x, 760), r, 130, (120, 160, 120)) for x, r in ((200, 420), (1000, 560), (1750, 420))]; bgfill(im, (206, 176, 136), 800); [line(im, (0, 836 + 44 * j), (W, 836 + 44 * j), (184, 152, 114), 4) for j in range(6)]
def academ(im, x, y, s=1.0, c=(236, 220, 190)):
    """academia de arte de Florença (prédio genérico, com arcos)"""
    rrect(im, x - 420 * s, y - 360 * s, x + 420 * s, y, 0, c); rrect(im, x - 440 * s, y - 384 * s, x + 440 * s, y - 356 * s, 0, (190, 112, 74)); rrect(im, x - 420 * s, y - 200 * s, x + 420 * s, y - 188 * s, 0, (150, 140, 128))
    for j in range(5): X = x + (-320 + 160 * j) * s; rrect(im, X - 46 * s, y - 330 * s, X + 46 * s, y - 230 * s, 6, (150, 140, 128)); rrect(im, X - 34 * s, y - 320 * s, X + 34 * s, y - 230 * s, 4, (84, 110, 130)); pts = [(X - 52 * s, y), (X - 52 * s, y - 100 * s)] + [(X + 52 * s * math.cos(a), y - 100 * s - 52 * s * math.sin(a)) for a in np.linspace(math.pi, 0, 16)] + [(X + 52 * s, y)]; poly(im, pts, (70, 48, 50) if j != 2 else (255, 220, 140)); pline(im, pts, (150, 140, 128), 9 * s)
# ---------- detalhes ----------
def bracoz(im, x, y, s=1.0, sk=PELE, c=DOUR, u=0.0):
    """braço forte com manga arregaçada, punho fechado (cotovelo em x, y)"""
    m = 6 * math.sin(u * 3) * s; F = lambda a, b: (x + a * s, y + b * s); poly(im, spl([F(-330, 40), F(-200, -70), F(-60, -84 - m), F(40, -50), F(70, 30), F(40, 110), F(-120, 130), F(-330, 200)], 6), sk); poly(im, spl([F(-10, 100), F(-20, -20), F(30, -190), F(60, -300), F(130, -300), F(150, -190), F(120, -20), F(70, 110)], 6), sk); arc(im, F(-90, 10 - m), 110 * s, 74 * s, 200, 320, mix(sk, INK, .22), 8 * s)
    poly(im, [F(-520, -20), F(-330, -90), F(-250, -100), F(-220, 60), F(-250, 210), F(-520, 260)], c); [line(im, F(-300 + 30 * j, -94 + 4 * j), F(-290 + 30 * j, 200), mix(c, INK, .25), 11 * s) for j in range(3)]; rrect(im, *F(26, -420), *F(166, -290), 40 * s, sk); [rrect(im, *F(24, -414 + 32 * j), *F(100, -388 + 32 * j), 13 * s, mix(sk, INK, .08 + .05 * (j % 2))) for j in range(4)]; [pline(im, [F(56, -262 + 22 * j), F(96, -250 + 22 * j), F(136, -262 + 22 * j)], mix(sk, INK, .26), 6 * s) for j in range(3)]
def bracel(im, x, y, s=1.0, u=0.0, q=1.0):
    """bracelete com camafeu: lua e arco (símbolos de Ártemis)"""
    rrect(im, x - 640 * s, y - 96 * s, x + 1200 * s, y + 96 * s, 20 * s, PELE); layer(im, .16, lambda v: rrect(v, x - 400 * s, y + 52 * s, x + 1200 * s, y + 96 * s, 10, INK)); poly(im, [(x - 1200 * s, y - 150 * s), (x - 420 * s, y - 130 * s), (x - 390 * s, y), (x - 420 * s, y + 130 * s), (x - 1200 * s, y + 150 * s)], DOUR); [line(im, (x - (450 + 60 * j) * s, y - 118 * s), (x - (440 + 60 * j) * s, y + 118 * s), mix(DOUR, INK, .22), 9 * s) for j in range(3)]; rrect(im, x - 60 * s, y - 112 * s, x + 60 * s, y + 112 * s, 20 * s, OURO); [rrect(im, x + a * s - 34 * s, y - 106 * s, x + a * s + 34 * s, y + 106 * s, 14 * s, mix(OURO, INK, .12)) for a in (-104, 104)]
    ell(im, (x, y), 108 * s, 130 * s, OURO); ell(im, (x, y), 90 * s, 112 * s, (54, 70, 110)); c = (250, 244, 226); layer(im, q, lambda v: (fase(v, x - 8 * s, y - 52 * s, 28 * s, .3, c, (54, 70, 110)), arc(v, (x - 14 * s, y + 30 * s), 46 * s, 56 * s, -80, 80, c, 8 * s), line(v, (x - 6 * s, y - 25 * s), (x - 6 * s, y + 85 * s), c, 4 * s), arrow(v, (x - 50 * s, y + 30 * s), (x + 62 * s, y + 30 * s), c, 7 * s, 20 * s)))
def parab(im, x0, y0, x1, alt, u, q=1.0, c=YELLOW, n=13, canh=True):
    """canhão e bolas em arco"""
    L_ = x1 - x0; Y = lambda z: y0 - 4 * alt * z * (1 - z); k = int(n * q); [circ(im, (x0 + L_ * j / (n - 1), Y(j / (n - 1))), 17, mix(c, INK, .1 * (j % 2))) for j in range(k)]; z = (u * .4) % 1; circ(im, (x0 + L_ * z, Y(z)), 26, WHITE) if q > .95 else None
    if canh: poly(im, xf([(-90, -34), (80, -24), (80, 24), (-90, 34)], x0 - 40, y0 + 30, 1, -48), (70, 72, 92)); circ(im, (x0 - 60, y0 + 64), 50, MAD); circ(im, (x0 - 60, y0 + 64), 34, mix(MAD, WHITE, .2)); [line(im, (x0 - 60 - 40 * math.cos(a), y0 + 64 - 40 * math.sin(a)), (x0 - 60 + 40 * math.cos(a), y0 + 64 + 40 * math.sin(a)), MAD, 7) for a in (0, 1.05, 2.1)]
def prova(im, x, y, w, h, tit, tx, q=1.0, size=48, res=None, rq=0.0):
    """folha com o item; res 'ERRADO' ou 'CERTO' entra como carimbo com rq"""
    if q <= .02: return
    def f(v): rrect(v, x - w / 2 + 12, y - h / 2 + 14, x + w / 2 + 12, y + h / 2 + 14, 8, (8, 6, 10)); rrect(v, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 8, (250, 248, 240)); rrect(v, x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 76, 8, (70, 56, 130)); T(v, tit, x, y - h / 2 + 38, 44, WHITE, 'anton', maxw=int(w - 60)); blit(v, rich(tx, size, w - 90, 'med', INK, (176, 32, 60)), x, y + 34)
    layer(im, q, f)
    if res and rq > .02: r = clamp(rq); c = RED if res == 'ERRADO' else GREEN; z = lerp(1.5, 1, eo(r)); layer(im, r, lambda v: (rrect(v, x + w / 2 - 330 * z, y + h / 2 - 90 * z + 30, x + w / 2 + 40, y + h / 2 + 30, 14, c), T(v, res, x + w / 2 - 145 * z, y + h / 2 - 45 * z + 30, int(70 * z), WHITE, 'anton')))
def tel180(im, x, y, s=1.0, u=0.0, q=1.0):
    if q <= .05: return
    s *= max(.1, back(q)); a = 3 * math.sin(u * 14) * (u % 2 < .6); F = lambda p: xf(p, x, y, s, a); poly(im, F([(-130, -240), (130, -240), (130, 240), (-130, 240)]), (30, 26, 44)); poly(im, F([(-114, -214), (114, -214), (114, 206), (-114, 206)]), (110, 60, 160)); T(im, '180', x, y - 40 * s, max(10, int(130 * s)), WHITE, 'anton'); circ(im, (x, y + 120 * s), 44 * s, GREEN); pline(im, F([(-18, 106), (-8, 130), (18, 138)]), WHITE, 13 * s)
