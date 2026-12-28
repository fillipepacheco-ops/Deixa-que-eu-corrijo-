# Desenhos de "A quadrilha de Jacob Patacho" (PAS 2): casa de palafita na beira do Tapajós (sitio: noite fechada, chuva, lua, dia abandonado), sala de taipa com candeia, rede e porta com tranca (salat), quarto com sombras na parede (quartot),
# candeia (cand) e seis candeias de progresso (seisl), canoa coberta (galeota), chapéu de palha (palha) e gente com ele (gp), homens entre as árvores (vultos), urutaí (urut), planta da casa (planta), porta com tranca (portat), mapa do Pará (mapapa), arquivo antigo (dossie), rosto na névoa (nevoa).
# Uso: from base import *; from defunto import *; from tapajos_noite import *. Regra: a luta nunca aparece (só porta, luz e sombra); pessoas indígenas e cabanas com dignidade. Servem para O último tamoio, Úrsula, Cancros Sociais e textos sobre Amazônia, Cabanagem e suspense.
from base import *
from defunto import *
from baralho import medc, pensab, CREME, orel
from renda import tempo, balz, riscado, gh
import engine as _E
FOGO, BARROE, PALHA, AGUA_ = (255, 178, 74), (92, 62, 50), (206, 164, 96), (26, 58, 84)
GM.update({
 'felix': dict(sk=(228, 178, 142), c=(236, 226, 206), pc=(92, 70, 60), hc=(176, 170, 164), barba=1, big=1, colete=1),
 'mariap': dict(sk=(232, 188, 154), c=(120, 62, 84), pc=(120, 62, 84), hc=(128, 112, 108), saia=1, cq=1, xale=(224, 204, 170)),
 'anica': dict(sk=(240, 200, 166), c=(74, 150, 160), pc=(74, 150, 160), hc=(92, 54, 36), saia=1, longo=1, col=1),
 'fil1': dict(sk=(230, 184, 148), c=(170, 112, 62), pc=(76, 74, 92), hc=(86, 54, 38)),
 'fil2': dict(sk=(230, 184, 148), c=(96, 132, 88), pc=(98, 78, 64), hc=(60, 40, 34)),
 'joaoq': dict(sk=(150, 100, 70), c=(150, 170, 186), pc=(128, 146, 162), hc=(28, 22, 26), desc=1),
 'manuelq': dict(sk=(150, 98, 68), c=(196, 178, 140), pc=(150, 132, 104), hc=(28, 22, 26), desc=1, big=1),
 'ingles': dict(sk=(224, 180, 146), c=(48, 44, 62), pc=(58, 54, 70), hc=(62, 46, 40), barba=1, gr=(40, 90, 110)),
 'narr': dict(sk=(222, 178, 142), c=(86, 74, 62), pc=(66, 60, 60), hc=(54, 40, 36), gr=(150, 60, 50)),
 'tioa': dict(sk=(222, 178, 142), c=(64, 84, 78), pc=(74, 62, 56), hc=(190, 186, 184), barba=1, big=1),
 'velha': dict(sk=(140, 92, 66), c=(214, 200, 170), pc=(150, 92, 88), hc=(206, 204, 202), saia=1, cq=1, xale=(96, 120, 150)),
 'cab1': dict(sk=(150, 98, 68), c=(206, 92, 60), pc=(206, 190, 150), hc=(26, 20, 24), desc=1),
 'cab2': dict(sk=(96, 62, 44), c=(232, 222, 196), pc=(150, 132, 104), hc=(24, 18, 20), afro=1, desc=1),
 'cab3': dict(sk=(170, 118, 84), c=(70, 128, 120), pc=(206, 190, 150), hc=(34, 24, 26), saia=1, longo=1),
 'cab4': dict(sk=(122, 78, 54), c=(230, 180, 80), pc=(120, 100, 84), hc=(24, 18, 20), crespo=1, desc=1),
 'sold': dict(sk=(150, 100, 72), c=(44, 74, 120), pc=(222, 214, 196), hc=(28, 22, 26), faixa=1)})
def palha(im, x, y, s=1.0, a=0, c=PALHA):
    f = lambda p: xf(p, x, y, s, a); poly(im, f([(-34, 0), (-28, -34), (-12, -44), (12, -44), (28, -34), (34, 0)]), c); poly(im, f([(-78, 6), (-40, -8), (40, -8), (78, 6), (40, 14), (-40, 14)]), mix(c, INK, .12)); pline(im, f([(-33, -6), (0, -2), (33, -6)]), (120, 50, 40), 7 * s)
def gp(im, x, y, s=1.0, q='manuelq', pose='pe', t=0.0, mood='neutro', d=1, **k):
    """gente com chapéu de palha"""
    gm(im, x, y, s, q, pose, t, mood, d, **k); hd = GM[q].get('hd', 1); palha(im, x + 3 * d * s, y - (340 + 30 * (hd - 1)) * s + 1.8 * math.sin(t * 2.2 + x * .013) * s, s * 1.02)
# ---------- candeia ----------
@lru_cache(2)
def _hal(k=0): yy, xx = np.mgrid[-1:1:240j, -1:1:240j]; a = np.clip(1 - np.sqrt(xx ** 2 + yy ** 2), 0, 1) ** 1.8; o = np.zeros((240, 240, 4), np.uint8); o[..., :3] = (255, 190, 100); o[..., 3] = a * 255; return o
def halo(im, x, y, r, a=.5): blit(im, _hal(), x, y, a, scale=r / 120)
def cand(im, x, y, s=1.0, t=0.0, on=1.0, c=(150, 96, 60), hl=.5):
    """candeia: lamparina de barro com bico e chama (base em y)"""
    if on > .05 and hl: halo(im, x + 40 * s, y - 100 * s, 210 * s * (1 + .03 * math.sin(t * 7)), hl * on)
    ell(im, (x, y - 4 * s), 34 * s, 10 * s, mix(c, INK, .4)); poly(im, [(x - 60 * s, y - 62 * s), (x + 70 * s, y - 66 * s), (x + 44 * s, y - 20 * s), (x + 16 * s, y - 4 * s), (x - 16 * s, y - 4 * s), (x - 44 * s, y - 24 * s)], c); ell(im, (x, y - 62 * s), 60 * s, 15 * s, mix(c, INK, .3)); ell(im, (x, y - 63 * s), 48 * s, 10 * s, (196, 150, 60)); arc(im, (x - 62 * s, y - 44 * s), 24 * s, 24 * s, 90, 280, c, 9 * s); line(im, (x + 46 * s, y - 70 * s), (x + 60 * s, y - 74 * s), INK, 6 * s)
    if on > .05:
        h = 58 * s * on * (1 + .10 * math.sin(t * 11) + .06 * math.sin(t * 17)); X, Y = x + 60 * s, y - 72 * s; z = 5 * s * math.sin(t * 6)
        for k, cc in ((1, (255, 132, 40)), (.66, (255, 214, 90)), (.34, (255, 250, 220))): poly(im, [(X - 17 * s * k, Y - h * .26 * k), (X - 9 * s * k, Y - h * .66 * k), (X + z * k, Y - h * k), (X + 11 * s * k, Y - h * .6 * k), (X + 16 * s * k, Y - h * .24 * k), (X, Y)], cc)
def seisl(im, n, y=830, x=960, u=0.0, s=.62):
    """progresso: seis candeias, n acesas"""
    for k in range(6): cand(im, x + (k - 2.5) * 150, y, s, u + k, 0 if k >= n else ramp(u, .8, .6) if k == n - 1 else 1, PCOL[k] if k < n else (74, 70, 96), .45)
# ---------- mata e rio ----------
def _paco(im, x, y, s, c, r):
    """pacoveira (bananeira)"""
    line(im, (x, y), (x + 6 * s, y - 150 * s), mix(c, (150, 130, 70), .3), 20 * s)
    for k in range(7):
        a = math.radians(-168 + 26 * k + r.uniform(-6, 6)); L_ = r.uniform(130, 180) * s; p = [(x + 6 * s + L_ * z * math.cos(a), y - 150 * s + L_ * z * math.sin(a) + 90 * s * z * z) for z in np.linspace(0, 1, 9)]; w = 26 * s
        up = [(px, py - w * math.sin(math.pi * min(1, .1 + i / 8.5))) for i, (px, py) in enumerate(p)]; dn = [(px, py + w * .7 * math.sin(math.pi * min(1, .1 + i / 8.5))) for i, (px, py) in enumerate(p)]; cc = mix(c, WHITE, .05 * (k % 3)); poly(im, up + dn[::-1], cc); pline(im, p, mix(cc, WHITE, .22), 3)
SK_ = (((14, 18, 40), (32, 44, 72)), ((16, 22, 42), (44, 56, 78)), ((18, 28, 66), (66, 104, 136)), ((250, 206, 150), (246, 232, 206)), ((60, 34, 74), (232, 120, 78)))
@lru_cache(6)
def _sit(k):
    a, b = SK_[k]; im = np.array(grad(a, b)); r = np.random.RandomState(4); esc = (.80, .80, .62, .08, .5)[k]; nt = (12, 18, 44)
    if k == 2: [circ(im, (r.uniform(0, W), r.uniform(0, 420)), r.uniform(1, 3), WHITE) for _ in range(90)]; halo(im, 800, 230, 330, .5); circ(im, (800, 230), 74, (246, 240, 214)); [circ(im, (800 + a_, 230 + b_), z, (226, 218, 190)) for a_, b_, z in ((-26, -18, 16), (24, 22, 20), (20, -34, 9))]
    if k in (3, 4): circ(im, (1500, 230), 70, (255, 244, 206))
    for y, c, h, s, n in ((640, (70, 130, 104), 250, .6, 18), (690, (40, 104, 74), 330, .85, 11)):
        c = mix(c, nt, esc); [_E.gigante(im, W * (j + .5 + r.uniform(-.3, .3)) / n, y, h * r.uniform(.75, 1.2), s, c, mix(c, INK, .4)) for j in range(n)]; rrect(im, 0, y - 16, W, y + 40, 0, mix(c, INK, .15))
    g = mix((96, 74, 50), nt, esc); poly(im, [(0, 716), (500, 700), (1200, 706), (W, 720), (W, 860), (0, 830)], g); w = mix((74, 128, 142), nt, esc * .92); gg = np.linspace(0, 1, H - 820)[:, None, None]; im[820:] = np.repeat((np.array(mix(w, WHITE, .1)) * (1 - gg) + np.array(mix(w, INK, .4)) * gg).astype(np.uint8), W, 1); pline(im, [(x, 822 + 6 * math.sin(x * .02)) for x in range(0, W + 40, 40)], mix(g, WHITE, .18), 7)
    [_paco(im, x, y, s, mix((70, 150, 82), nt, esc * .9), r) for x, y, s in ((90, 800, 1.35), (300, 760, 1.0), (1830, 806, 1.4), (1640, 760, .95))]
    return im
def casat(im, x, y, s=1.0, luz=1.0, porta=0.0, ruina=False, esc=.6, t=0.0):
    """casa de taipa e palha sobre estacas baixas (chão em y); luz nas janelas; porta 0 fechada, 1 aberta"""
    nt = (12, 18, 44); B, R_, M = [mix(c, nt, esc) for c in ((172, 122, 84), (150, 116, 70), (92, 60, 44))]; F = lambda a, b: (x + a * s, y + b * s); lz = mix((40, 26, 34), (255, 196, 96), luz)
    [rrect(im, *F(a - 10, -60), *F(a + 10, 0), 2, M) for a in range(-280, 300, 112)]; rrect(im, *F(-310, -72), *F(310, -50), 3, M); rrect(im, *F(-290, -270), *F(290, -66), 3, B); [line(im, F(a, -268), F(a, -70), mix(B, INK, .18), 3) for a in range(-262, 290, 44)]; [line(im, F(-290, b), F(290, b), mix(B, INK, .12), 3) for b in (-220, -170, -120)]
    rrect(im, *F(-50, -230), *F(50, -68), 3, M); poly(im, [F(-44, -224), F(44, -224), F(44, -68), F(-44, -68)], lz if porta > .02 else mix(M, WHITE, .10))
    if porta > .02: poly(im, [F(-44, -224), F(-44 + 88 * (1 - porta), -224 - 10 * porta), F(-44 + 88 * (1 - porta), -68 + 14 * porta), F(-44, -68)], mix(M, WHITE, .12))
    else: line(im, F(0, -222), F(0, -70), M, 4); circ(im, F(26, -146), 6 * s, OURO)
    for a in (-180, 180):
        rrect(im, *F(a - 46, -214), *F(a + 46, -128), 3, M); rrect(im, *F(a - 38, -206), *F(a + 38, -136), 2, lz); line(im, F(a, -206), F(a, -136), M, 7 * s)
        if ruina and a < 0: poly(im, [F(a - 46, -214), F(a + 40, -200), F(a + 60, -120), F(a - 30, -136)], mix(M, WHITE, .06))
    poly(im, [F(-360, -250), F(-210, -420), F(210, -420), F(360, -250)], R_); [line(im, F(-350 + 34 * k, -248), F(-205 + 20 * k, -418), mix(R_, INK if k % 2 else WHITE, .16), 4 * s) for k in range(21)]; [line(im, F(-356 + 18 * k, -252), F(-360 + 18 * k, -232), R_, 6 * s) for k in range(41)]
    if ruina: poly(im, [F(40, -420), F(130, -420), F(170, -330), F(90, -350)], (34, 30, 40)); [line(im, F(a, 0), F(a + 14, -50 - 16 * (k % 3)), (96, 140, 74), 6 * s) for k, a in enumerate(range(-300, 310, 40))]
    elif luz > .1: [halo(im, *F(a, -170), 130 * s, .35 * luz) for a in (-180, 180)]
def sitio(im, t=0.0, k=0, casa=True, luz=1.0, porta=0.0, x=1290, s=1.0, ruina=False):
    """margem do Tapajós com a casa: k 0 noite fechada, 1 chuva, 2 lua, 3 dia, 4 entardecer"""
    im[:] = _sit(k)
    if k < 2: [_E.cloud(im, (260 + 520 * j + t * 14) % (W + 500) - 250, 110 + 60 * (j % 2), 1.9, ((44, 52, 78), (38, 44, 68))[j % 2]) for j in range(4)]
    if casa: casat(im, x, 800, s, luz, porta, ruina, (.58, .58, .44, .04, .34)[k], t)
    [line(im, ((229 * j + 34 * t) % (W + 200) - 100, 856 + 30 * (j % 7)), ((229 * j + 34 * t) % (W + 200) - 10 + 30 * (j % 3), 856 + 30 * (j % 7)), mix(AGUA_, WHITE, .35 if k == 2 else .2 if k < 2 else .6), 3) for j in range(16)]
    if k == 1: _E.rain(im, t, n=130, color=(120, 150, 184))
    if k == 2: [line(im, (800 - 70 + 9 * (j % 5) + 6 * math.sin(t * 3 + j), 846 + 22 * j), (800 + 70 - 12 * (j % 4) + 6 * math.sin(t * 3 + j), 846 + 22 * j), (214, 222, 214), 5) for j in range(9)]
def galeota(im, x, y, s=1.0, t=0.0, gente=2, d=1, dorme=False, cachorro=False):
    """canoa grande com tolda de palha (linha da água em y); gente = remadores"""
    y += 5 * s * math.sin(t * 1.7); F = lambda a, b: (x + a * d * s, y + b * s); C_ = (112, 72, 50)
    ps = [(-210, 'joaoq'), (200, 'manuelq')][:gente]
    y0 = max(0, min(H - 1, int(y - 6 * s))); b_ = im[y0:].copy()
    for a, q in ps: gp(im, *F(a, 96), .62 * s, q, 'pe', t, 'neutro', d, mE=(-10, -150), mD=(40, -210))
    if cachorro: cao(im, *F(-230, 4), .5 * s, t, d, (150, 104, 70), 'neutro')
    im[y0:] = b_
    for a, q in ps: z = math.sin(t * 2.2 + a); line(im, F(a + 26, -46), F(a + 66 + 24 * z, 74), (150, 104, 66), 8 * s)
    poly(im, [F(-120, -20)] + [F(120 * math.cos(a), -34 - 96 * math.sin(a)) for a in np.linspace(math.pi, 0, 16)] + [F(120, -20)], (176, 138, 82)); [pline(im, [F(b + 12 * math.sin(z * 3), -34 - z * 90 * math.sqrt(max(0, 1 - (b / 124) ** 2))) for z in (0, .5, 1)], (136, 100, 58), 4 * s) for b in range(-100, 110, 25)]; ell(im, F(0, -26), 64 * s, 40 * s, (36, 26, 34))
    poly(im, [F(-340, -44), F(-300, -20), F(300, -20), F(350, -50), F(270, 40), F(-260, 40)], C_); pline(im, [F(-340, -44), F(-300, -20), F(300, -20), F(350, -50)], mix(C_, WHITE, .3), 8 * s); [pline(im, [F(-330 + 40 * k, 40 + 5 * math.sin(t * 3 + k)), F(-312 + 40 * k, 46 + 5 * math.sin(t * 3 + k))], (170, 200, 214), 4) for k in range(17)]
def vultos(im, t=0.0, q=1.0, n=17, y=800, x0=120, x1=960, alt=.62):
    """homens de chapéu entre as árvores, só silhueta"""
    r = np.random.RandomState(6)
    for j in range(n):
        z = P(q * n, j, 1) if q < 1 else 1; x = lerp(x0, x1, (j + .5) / n) + r.uniform(-16, 16); s = alt * r.uniform(.82, 1.1); c = (14, 14, 28)
        if z > .02: layer(im, z * .94, lambda v: (ell(v, (x, y - 214 * s), 48 * s, 60 * s, c), rrect(v, x - 46 * s, y - 200 * s, x + 46 * s, y + 6, 18 * s, c), circ(v, (x, y - 300 * s), 40 * s, c), palha(v, x, y - 326 * s + 1.5 * math.sin(t * 2 + j), s * 1.1, 0, (30, 28, 46))))
def urut(im, x, y, s=1.0, t=0.0, canta=False):
    """urutaí: ave da noite, imóvel na ponta de um toco (base em y)"""
    c = (150, 128, 108); rrect(im, x - 44 * s, y - 150 * s, x + 44 * s, y, 10 * s, (84, 62, 54)); [line(im, (x + a * s, y - 140 * s), (x + (a + 6) * s, y - 10 * s), (62, 46, 44), 5 * s) for a in (-24, 2, 26)]
    f = lambda p: xf(p, x, y - 150 * s, s, 4); poly(im, f([(-40, 36), (-58, -90), (-52, -190), (-30, -238), (14, -246), (44, -214), (52, -120), (34, 34), (0, 110)]), c); r = np.random.RandomState(3); [line(im, *f([(a, b), (a + 5, b + 22)]), mix(c, INK, .45), 5 * s) for a, b in ((r.uniform(-42, 36), r.uniform(-180, 20)) for _ in range(30))]
    for e in (-1, 1): p = f([(e * 22 - 2, -200)])[0]; circ(im, p, 19 * s, (250, 206, 70)); circ(im, p, (9 if t % 3.4 > .15 else 17) * s, INK)
    if canta: poly(im, f([(-18, -178), (18, -180), (2, -146)]), (150, 40, 50)); [arc(im, f([(0, -170)])[0], (90 + 46 * j + 30 * (t % 1)) * s, (90 + 46 * j + 30 * (t % 1)) * s, -40, 30, mix(CYAN, WHITE, .3), 7 * s) for j in range(3)]
    else: poly(im, f([(-10, -184), (12, -186), (2, -168)]), (60, 44, 44))
# ---------- interior ----------
@lru_cache(4)
def _parede(k):
    a, b = (((104, 70, 56), (70, 46, 46)), ((84, 58, 62), (52, 38, 54)))[k]; im = np.array(grad(a, b)); r = np.random.RandomState(9 + k)
    [line(im, (x, 0), (x + r.uniform(-14, 14), 740), mix(b, INK, .22), 5) for x in range(30, W, 118)]; [line(im, (0, y), (W, y + r.uniform(-8, 8)), mix(b, INK, .14), 4) for y in range(70, 740, 96)]; [ell(im, (r.uniform(0, W), r.uniform(0, 720)), r.uniform(20, 70), r.uniform(8, 24), mix(a, WHITE, r.uniform(.02, .08))) for _ in range(40)]
    bgfill(im, (60, 40, 40), 736); [line(im, (0, y), (W, y), (44, 30, 34), 4) for y in range(770, H, 46)]; bgfill(im, (40, 28, 34), 730, 744)
    [line(im, (x, 0), (x, 40), (150, 116, 70), 9) for x in range(0, W, 18)]; bgfill(im, (56, 38, 36), 36, 56)
    return im
def luzc(im, x, y, q=1.0, t=0.0, r=760):
    """luz de candeia: clareia perto da chama e escurece o resto"""
    g = _lz(int(x) // 40, int(y) // 40, int(r)); q *= 1 + .03 * math.sin(t * 9); im[:] = np.clip(im * (.30 + .95 * q * g * np.array((1.12, .92, .70), np.float32)), 0, 255).astype(np.uint8)
@lru_cache(16)
def _lz(a, b, r): yy, xx = np.mgrid[0:H:4, 0:W:4]; d = np.sqrt((xx - a * 40) ** 2 + (yy - b * 40) ** 2) / r; return cv2.resize(np.exp(-d ** 2 * 1.3).astype(np.float32), (W, H))[..., None]
def portat(im, x, y, s=1.0, ab=0.0, tr=1.0, fora=(20, 28, 62)):
    """porta da sala (chão em y): ab 0 fechada, 1 aberta; tr = tranca de pau posta"""
    F = lambda a, b: (x + a * s, y + b * s); M = (118, 76, 52); rrect(im, *F(-130, -440), *F(130, 0), 4, (62, 40, 38)); poly(im, [F(-112, -424), F(112, -424), F(112, 0), F(-112, 0)], fora if ab > .02 else M)
    if ab > .02: [circ(im, F(a, b), 3, WHITE) for a, b in ((-60, -360), (30, -390), (80, -300))]
    w = 224 * (1 - .82 * ab); q = [F(-112, -424), F(-112 + w, -424 - 26 * ab), F(-112 + w, 30 * ab), F(-112, 0)]; poly(im, q, M); [line(im, lp2(q[0], q[1], z), lp2(q[3], q[2], z), mix(M, INK, .3), 4 * s) for z in (.25, .5, .75)]
    if tr > .02 and ab < .02: X = lerp(300, 0, eio(tr)); rrect(im, *F(-150 + X, -236), *F(150 + X, -198), 6, (166, 116, 74)); [rrect(im, *F(e * 136 - 12, -254), *F(e * 136 + 12, -186), 3, (52, 36, 36)) for e in (-1, 1)]
def redet(im, x0, x1, y, t=0.0, q='manuelq', ronca=True, vazia=False, c=(214, 190, 150), fd=150):
    """rede armada, com alguém dormindo dentro"""
    m = (x0 + x1) / 2; z = 8 * math.sin(t * 1.3); L_ = x1 - x0; cur = [(lerp(x0 + 60, x1 - 60, k / 20) + z * math.sin(math.pi * k / 20), y + fd * math.sin(math.pi * k / 20)) for k in range(21)]; line(im, (x0, y - 60), cur[0], (190, 170, 140), 6); line(im, (x1, y - 60), cur[-1], (190, 170, 140), 6)
    if not vazia: g = GM[q]; ell(im, (cur[5][0], cur[5][1] - 28), 46, 42, g['hc'], -20); ell(im, (cur[5][0] + 10, cur[5][1] - 26), 38, 36, g['sk'], -20); pline(im, [(cur[5][0] + 16, cur[5][1] - 34), (cur[5][0] + 28, cur[5][1] - 30)], INK, 4); palha(im, cur[5][0] - 4, cur[5][1] - 58, .9, -14)
    poly(im, [(a, b - (26 if not vazia else 4) * math.sin(math.pi * k / 20)) for k, (a, b) in enumerate(cur)] + [(a, b + 74 * math.sin(math.pi * k / 20)) for k, (a, b) in list(enumerate(cur))[::-1]], c); [pline(im, [(a, b + w * math.sin(math.pi * k / 20)) for k, (a, b) in enumerate(cur)], mix(c, (170, 60, 50), .7), 6) for w in (14, 44)]; [line(im, (cur[k][0], cur[k][1] + 74 * math.sin(math.pi * k / 20)), (cur[k][0], cur[k][1] + 100 * math.sin(math.pi * k / 20)), c, 3) for k in range(3, 18)]
    if ronca and not vazia: [layer(im, 1 - ((t * .5 + j / 3) % 1), lambda v, j=j: T(v, 'Z', cur[5][0] - 60 - 50 * ((t * .5 + j / 3) % 1), cur[5][1] - 100 - 110 * ((t * .5 + j / 3) % 1), 40 + 16 * j, WHITE, 'anton')) for j in range(3)]
def mesat(im, x, y, w=420, t=0.0, ceia=True, on=1.0):
    """mesa com a candeia e a ceia (tampo em y)"""
    M = (120, 78, 52); [line(im, (x + e * w * .4, y + 20), (x + e * w * .44, y + 190), mix(M, INK, .3), 18) for e in (-1, 1)]; rrect(im, x - w / 2, y, x + w / 2, y + 26, 5, M)
    if ceia: ell(im, (x - w * .26, y - 6), 74, 16, (220, 210, 190)); ell(im, (x - w * .26, y - 18), 54, 16, (206, 150, 96)); poly(im, [(x - w * .26 + 44, y - 18), (x - w * .26 + 80, y - 34), (x - w * .26 + 76, y - 4)], (206, 150, 96)); ell(im, (x + w * .30, y - 8), 50, 14, (150, 96, 60)); [circ(im, (x + w * .30 + a, y - 20), 15, (240, 226, 206)) for a in (-22, 4, 26)]
    cand(im, x, y, .9, t, on)
def salat(im, t=0.0, luz=1.0, porta=0.0, tr=0.0, px=1600, mesa=True, ceia=True, mx=960, on=1.0):
    """sala da casa à noite: porta à direita, mesa e candeia no meio"""
    im[:] = _parede(0); portat(im, px, 800, 1.0, porta, tr)
    luzc(im, mx + 50, 560, luz, t, 900)
    if mesa: mesat(im, mx, 660, 430, t, ceia, on)
def sombrap(im, x, y, s, t, k=0, a=.42):
    """sombra que dança na parede: 0 homem de chapéu, 1 árvore, 2 mão, 3 casa em chamas"""
    c = (14, 8, 18); z = 1 + .05 * math.sin(t * 3 + k); w = 14 * math.sin(t * 2.3 + k)
    def f(v):
        if k == 0: ell(v, (x + w, y - 150 * s * z), 80 * s, 130 * s, c); circ(v, (x + w, y - 300 * s * z), 60 * s, c); poly(v, [(x + w - 130 * s, y - 330 * s * z), (x + w - 50 * s, y - 356 * s * z), (x + w - 34 * s, y - 420 * s * z), (x + w + 34 * s, y - 420 * s * z), (x + w + 50 * s, y - 356 * s * z), (x + w + 130 * s, y - 330 * s * z)], c)
        elif k == 1: pline(v, [(x, y), (x + w, y - 220 * s)], c, 26 * s); [pline(v, [(x + w, y - 200 * s), (x + w + e * 80 * s, y - (300 + 40 * j) * s), (x + w + e * 130 * s, y - (290 + 60 * j) * s)], c, 13 * s) for e in (-1, 1) for j in (0, 1)]
        elif k == 2: ell(v, (x + w, y - 120 * s), 60 * s, 70 * s, c); [line(v, (x + w + a * 24 * s, y - 150 * s), (x + w + a * 46 * s, y - (260 + 20 * (a % 2)) * s), c, 20 * s) for a in (-2, -1, 0, 1, 2)]
        else: poly(v, [(x - 110 * s, y), (x - 110 * s, y - 130 * s), (x + w * .3, y - 220 * s), (x + 110 * s, y - 130 * s), (x + 110 * s, y)], c); [poly(v, [(x + b * s - 26 * s, y - 160 * s), (x + b * s + w, y - (300 + 30 * math.sin(t * 6 + b)) * s), (x + b * s + 26 * s, y - 160 * s)], c) for b in (-70, 0, 70)]
    layer(im, a, f)
def quartot(im, t=0.0, luz=1.0, jan=0.0, sombras=(), cx=1540):
    """quartinho de Anica: cama, candeia num banco à direita, janela à esquerda (jan 0 fechada, 1 aberta para a lua)"""
    im[:] = _parede(1); [sombrap(im, *a) for a in sombras]; luzc(im, cx, 600, luz, t, 1000)
    rrect(im, 170, 190, 470, 540, 5, (64, 42, 42)); rrect(im, 188, 208, 452, 522, 2, (30, 48, 92))
    if jan > .02: circ(im, (380, 300), 44, (246, 240, 214)); [circ(im, p, 3, WHITE) for p in ((230, 250), (290, 330), (260, 400))]; [_E.gigante(im, 210 + 60 * j, 522, 120, .3, (16, 34, 50), (12, 20, 34)) for j in range(4)]
    for e in (-1, 1): X = 320 + e * 132; w = 132 * (1 - .8 * jan); poly(im, [(X, 208), (X - e * w, 208 - 20 * jan), (X - e * w, 522 + 20 * jan), (X, 522)], (112, 74, 54)); [line(im, (X - e * w * z, 214), (X - e * w * z, 516), (78, 50, 42), 4) for z in (.33, .66)]
    rrect(im, cx - 90, 690, cx + 90, 712, 4, (110, 72, 50)); [line(im, (cx + e * 70, 712), (cx + e * 78, 850), (78, 50, 42), 14) for e in (-1, 1)]; cand(im, cx - 20, 690, .9, t, 1)
def camat(im, x, y, t=0.0, mood='medo', act='cobre', s=1.0):
    """Anica sentada na cama (chão em y)"""
    rrect(im, x - 330 * s, y - 120 * s, x + 330 * s, y - 70 * s, 8, (112, 74, 52)); [rrect(im, x + e * 316 * s - 14 * s, y - 210 * s, x + e * 316 * s + 14 * s, y, 5, (92, 58, 44)) for e in (-1, 1)]; rrect(im, x - 310 * s, y - 160 * s, x + 310 * s, y - 104 * s, 20 * s, (214, 204, 190)); y0 = int(y - 150 * s); b = im[y0:].copy(); gm(im, x, y + 40 * s, 1.16 * s, 'anica', act, t, mood); im[y0:] = b
    poly(im, [(x - 200 * s, y - 104 * s), (x - 150 * s, y - 184 * s), (x, y - 206 * s), (x + 170 * s, y - 184 * s), (x + 310 * s, y - 150 * s), (x + 310 * s, y - 70 * s), (x - 200 * s, y - 70 * s)], (146, 84, 96)); [pline(im, [(x + a * s, y - 186 * s), (x + (a + 20) * s, y - 76 * s)], (122, 66, 82), 6 * s) for a in (-90, 0, 100)]
# ---------- ideias ----------
def planta(im, u=0.0, x=960, y=500, q=(1, 1, 1), cam=0.0):
    """planta da casa: quarto de Anica, sala com o bandido, quarto dos pais"""
    B = (236, 214, 172); rrect(im, x - 640, y - 220, x + 640, y + 220, 6, (52, 36, 44)); rrect(im, x - 640, y - 220, x + 640, y + 220, 6, B, 16)
    for k, (a, b, c, s) in enumerate(((-632, -220, (40, 92, 104), 'ANICA'), (-208, 208, (112, 44, 50), 'A SALA'), (220, 632, (66, 84, 60), 'OS PAIS'))): layer(im, q[k], lambda v: (rrect(v, x + a + (0 if k else 0), y - 212, x + b, y + 212, 3, c), T(v, s, x + (a + b) / 2, y - 160, 58, WHITE, 'anton')))
    for a in (-214, 214): rrect(im, x + a - 8, y - 220, x + a + 8, y + 220, 0, B); rrect(im, x + a - 10, y + 40, x + a + 10, y + 130, 0, (150, 90, 60))
    if q[0] > .2: medc(im, x - 430, y + 30, 84, 'anica', 'medo', u, CYAN)
    if q[1] > .2: redet(im, x - 190, x + 190, y + 30, u, ronca=False, fd=60)
    if q[2] > .2: medc(im, x + 360, y + 30, 74, 'felix', 'dorme', u, GREEN); medc(im, x + 500, y + 30, 74, 'mariap', 'dorme', u, GREEN)
    if cam > .02: dash(im, (x - 330, y + 150), (lerp(x - 330, x + 330, cam), y + 150), YELLOW, 9, 24, -u * 60); (_E.cadeado(im, x, y + 150, .0) if 0 else None)
PARA = ((2.3, -54.8), (1.0, -56), (1.8, -58.8), (-1.2, -58.4), (-2.2, -56.4), (-4.6, -56.2), (-6.9, -58.3), (-8.7, -57.7), (-9.5, -56.8), (-9.6, -50.2), (-7.0, -49.2), (-5.3, -48.2), (-4.5, -47.4), (-2.0, -46.2), (-.9, -46.1), (-.2, -48.4), (.3, -50.4), (-1.2, -52.0), (.2, -53.0))
def mapapa(im, cx, cy, k, u=0.0, on=1.0, rio=1.0, ats=(9, 9, 9), sz=40):
    """Brasil com o Pará aceso, rios Amazonas e Tapajós; pinos: Óbidos, Santarém, Belém (contornos aproximados)"""
    _E.brasil(im, cx, cy, k, (48, 62, 88), (120, 150, 176)); F = lambda a, b: _E.bpt(a, b, cx, cy, k)
    layer(im, on, lambda v: (poly(v, [F(*p) for p in PARA], (50, 132, 96)), poly(v, [F(*p) for p in PARA], (150, 220, 170), 4)))
    if rio > .02: A = [(-3.2, -60), (-2.6, -58), (-2.3, -56.4), (-1.9, -55.5), (-2.4, -54.6), (-2.1, -53.5), (-1.5, -52.2), (-.6, -51), (.2, -50)]; n = max(2, int(len(A) * rio)); pline(im, [F(*p) for p in A[:n]], (90, 180, 226), max(5, k * .26)); B = [(-2.4, -54.7), (-3.4, -55.2), (-4.3, -56), (-5.5, -57), (-7.3, -58.1)]; pline(im, [F(*p) for p in B[:max(2, int(5 * rio))]], (120, 206, 240), max(4, k * .2))
    for (a, b, s, c, dx, dy), at in zip(((-1.9, -55.5, 'ÓBIDOS', YELLOW, -30, -78), (-2.45, -54.7, 'SANTARÉM', ORANGE, 40, 60), (-1.45, -48.5, 'BELÉM', CYAN, 40, -78)), ats):
        q = back(ramp(u, at, .45))
        if q > .05: p = F(a, b); _E.pinm(im, *p, .9 * q, c); pl(im, s, p[0] + dx, p[1] + dy, sz, c, u, at + .1, 'anton')
def dossie(im, x, y, s=1.0, tit='JACOB PATACHO', u=0.0, at=0.0, lin=('soldado desertor', 'chefe de bando nos rios', 'Pará, anos 1830')):
    """ficha de arquivo com silhueta (sem rosto inventado)"""
    F = lambda a, b: (x + a * s, y + b * s); rrect(im, *F(-420, -270), *F(420, 270), 8, (176, 132, 84)); rrect(im, *F(-400, -300), *F(-120, -250), 10 * s, (176, 132, 84)); rrect(im, *F(-396, -246), *F(396, 250), 4, PAPEL); rrect(im, *F(-366, -210), *F(-126, 90), 3, (196, 180, 150)); ell(im, F(-246, 70), 88 * s, 90 * s, (52, 44, 56)); rrect(im, *F(-366, 90), *F(-126, 170), 0, PAPEL); circ(im, F(-246, -70), 52 * s, (52, 44, 56)); palha(im, *F(-246, -104), 1.1 * s, 0, (78, 64, 70)); T(im, '?', *F(-246, -56), int(80 * s), PAPEL, 'anton')
    T(im, tit, *F(130, -170), int(70 * s), TINTA, 'anton', maxw=int(480 * s)); [T(im, l, *F(130, -80 + 74 * j), int(38 * s), TINTA, 'med', P(u, at + .2 + .35 * j), maxw=int(490 * s)) for j, l in enumerate(lin)]
def espu(im, x, y, s=1.0, c=GREY):
    """balão de fala vazio, riscado: voz que falta"""
    rrect(im, x - 90 * s, y - 60 * s, x + 90 * s, y + 40 * s, 30 * s, c, 7); poly(im, [(x - 20 * s, y + 38 * s), (x + 20 * s, y + 38 * s), (x, y + 80 * s)], c); T(im, '...', x, y - 26 * s, int(70 * s), c, 'anton')
