# Desenhos de "Pintura do teto da Igreja São Francisco de Assis" (Mestre Ataíde, PAS 2). Esquema NOSSO do forro, nunca cópia da pintura.
# teto(partes) = forro inteiro em 2560x1600 (coordenadas 1600x1000; partes: m madeira, b fundo branco, a arquitetura, d doutores, r rocalhas, c céu, v Virgem, n anjos); cam (câmera que passeia pelo teto), nave (igreja por dentro; q leva do olhar de baixo ao teto em tela cheia),
# anjo (anjo músico, 8 instrumentos), virgem, doutor (4, no balcão vermelho), rostov (rosto grande: 'br' ou 'eu'), nuvm (nuvem), luaf (lua com rosto), opreto (Vila Rica em 3 horários), igr (fachada de São Francisco), andm e seisa (andaime de seis andares: progresso), buraco (teto sem fundo, à moda de Roma),
# camad (camadas da têmpera), pote (pigmentos), trilho, fundof (5 fundos), placag. Uso: from forro import *, com base.py, defunto.py e tenebra.py. Servem para obras barrocas, Aleijadinho, perspectiva, anjos, igrejas de Minas.
from tenebra import *
import engine as _E
CREM = (250, 240, 218); AZC = (132, 184, 222); AZF = (38, 84, 160); VERM = (196, 52, 48); OCR = (226, 178, 104); ROSC = (232, 168, 148); MADT = (150, 102, 64); PARD = (176, 118, 82)
GM.update({'atai': dict(sk=(228, 184, 148), c=(58, 96, 88), pc=(70, 62, 66), hc=(104, 78, 60), longo=1, gr=(240, 234, 220), colete=0), 'carmo': dict(longo=1, sk=(158, 102, 72), c=(222, 168, 62), pc=(222, 168, 62), hc=(34, 24, 26), saia=1, afro=1, col=1),
 'alei': dict(sk=(150, 100, 72), c=(60, 50, 76), pc=(50, 44, 56), hc=(38, 28, 30), barba=1, crespo=1, big=1), 'reij': dict(sk=(236, 194, 160), c=(44, 60, 130), pc=(236, 230, 214), hc=(150, 120, 90), big=1, faixa=1), 'poz': dict(sk=(232, 190, 154), c=(34, 30, 40), pc=(34, 30, 40), hc=(90, 70, 58), saia=1, barba=1),
 'irm1': dict(sk=(236, 194, 160), c=(84, 52, 60), pc=(64, 50, 56), hc=(196, 190, 186), big=1, gr=(244, 238, 226)), 'irm2': dict(sk=(232, 188, 152), c=(48, 64, 92), pc=(56, 52, 64), hc=(110, 80, 58), gr=(230, 190, 90)), 'dama1': dict(sk=(238, 198, 164), c=(120, 60, 96), pc=(120, 60, 96), hc=(86, 56, 42), saia=1, cq=1, col=1),
 'filh1': dict(sk=PARD, c=(240, 232, 214), pc=(120, 160, 190), hc=(40, 28, 28), hd=1.34, afro=1, desc=1), 'filh2': dict(sk=(190, 132, 96), c=(240, 200, 150), pc=(150, 110, 80), hc=(48, 32, 30), hd=1.38, afro=1, desc=1)})
# ---------- céu e nuvem ----------
def nuvm(im, x, y, s=1.0, c=(246, 240, 230), sb=None):
    sb = sb or mix(c, (150, 140, 170), .35)
    for dx, dy, r in ((-96, 8, 44), (-44, -16, 58), (20, -26, 64), (80, -2, 50), (124, 16, 30), (-20, 18, 50), (40, 20, 48)): circ(im, (x + dx * s, y + (dy + 12) * s), r * s, sb)
    for dx, dy, r in ((-96, 4, 42), (-44, -22, 54), (20, -34, 60), (80, -8, 46), (124, 12, 27)): circ(im, (x + dx * s, y + dy * s), r * s, c)
def luaf(im, x, y, s=1.0):
    """lua crescente deitada, com rosto de perfil"""
    a = np.linspace(.12, math.pi - .12, 30); poly(im, [(x + 150 * s * math.cos(t), y + 92 * s * math.sin(t)) for t in a] + [(x + 138 * s * math.cos(t), y + 34 * s * math.sin(t)) for t in a[::-1]], (252, 232, 160)); pline(im, [(x + 150 * s * math.cos(t), y + 92 * s * math.sin(t)) for t in a], (206, 158, 70), 5 * s)
    circ(im, (x - 26 * s, y + 56 * s), 5 * s, TINTA); pline(im, [(x - 44 * s, y + 48 * s), (x - 24 * s, y + 46 * s)], TINTA, 4 * s); pline(im, [(x - 4 * s, y + 48 * s), (x + 12 * s, y + 60 * s), (x - 2 * s, y + 66 * s)], (190, 140, 60), 5 * s); arc(im, (x - 16 * s, y + 70 * s), 14 * s, 8 * s, 10, 150, (170, 70, 60), 4 * s)
# ---------- anjo ----------
ROUP = [(214, 92, 74), (96, 150, 206), (240, 190, 96), (150, 196, 150), (232, 150, 160), (120, 110, 180), (236, 226, 206), (206, 120, 70)]
INS = ['harpa', 'violino', 'cello', 'alaude', 'flauta', 'trompa', 'clarim', 'triang']
def _cab(im, F, s, sk, hc, t=0.0, olh=1, inc=0):
    """cabeça de criança, cabelo cacheado"""
    dk = mix(sk, INK, .22); circ(im, F(0, -2), 50 * s, hc); [circ(im, F(50 * math.cos(a), -8 + 47 * math.sin(a)), 17 * s, hc) for a in np.linspace(math.pi * .9, math.pi * 2.1, 10)]; ell(im, F(0, 6), 42 * s, 42 * s, sk); [circ(im, F(-34 + 17 * k, -30 - 7 * (2 - abs(k - 2))), 13 * s, hc) for k in range(5)]
    for e in (-1, 1):
        (arc(im, F(e * 16, 5), 7 * s, 5 * s, 180, 360, INK, 4 * s) if t % 3.6 < .14 or olh == 2 else circ(im, F(e * 16, 4), 5.4 * s, INK)); circ(im, F(e * 26, 19), 9 * s, mix(sk, (226, 90, 80), .4)); line(im, F(e * 16 - 7, -8), F(e * 16 + 7, -9), hc, 4 * s)
    pline(im, [F(-1, 8), F(4, 15), F(-2, 17)], dk, 3.4 * s); arc(im, F(0, 22), 10 * s, 8 * s, 10, 170, (140, 44, 50), 4 * s)
def asap(im, x, y, s, t=0.0, c=(250, 244, 236)):
    for e in (-1, 1):
        r = e * (10 * math.sin(t * 3.2) - 6)
        for k, (L_, a, w) in enumerate(((150, -38, 30), (140, -18, 28), (118, 2, 25), (90, 22, 20))): z = math.radians(a) + math.radians(r * e); p = (x + e * (26 + L_ * .5 * math.cos(z)) * s, y + L_ * .5 * math.sin(z) * s); ell(im, p, L_ * .58 * s, w * s, mix(c, (196, 170, 190), .12 * k), e * (a + r * e))
def anjo(im, x, y, s=1.0, t=0.0, inst='harpa', c=ROUP[0], sk=PARD, d=1, nuv=True, hc=(44, 30, 30)):
    """anjo criança sentado na nuvem; (x, y) = assento"""
    b = 3 * math.sin(t * 2.2 + x * .01); F = lambda a, q: (x + a * d * s, y + (q + b) * s); dk = mix(sk, INK, .14); asap(im, *F(0, -104), s, t)
    if nuv: nuvm(im, x, y + 34 * s, s * .98)
    if inst == 'cello': _E.viol(im, *F(64, -50), .66 * s, 10 * d, pin=True)
    if inst == 'harpa': _E.harpa(im, *F(84, -74), .62 * s, t)
    for e in (-1, 1): line(im, F(e * 20, -8), F(e * 40 + 10, 26), dk if e < 0 else sk, 30 * s); line(im, F(e * 40 + 10, 26), F(e * 36 + 18, 62), dk if e < 0 else sk, 24 * s); ell(im, F(e * 36 + 26, 68), 19 * s, 11 * s, dk if e < 0 else sk)
    poly(im, spl([F(-40, -106), F(40, -106), F(54, -50), F(66, 8), F(0, 22), F(-66, 8), F(-54, -50)], 5), c); pline(im, [F(-20, -96), F(-26, -40), F(-34, 8)], mix(c, INK, .22), 6 * s); pline(im, [F(14, -90), F(20, -40), F(28, 10)], mix(c, INK, .22), 6 * s); poly(im, [F(-40, -106), F(0, -84), F(52, -40), F(66, 2), F(30, -30), F(-44, -84)], mix(c, WHITE, .4))
    _cab(im, lambda a, q: F(a, q - 142), s, sk, hc, t); h = {'harpa': ((44, -60), (74, -92)), 'violino': ((-46, -96), (44, -66)), 'cello': ((66, -104), (52, -26)), 'alaude': ((-52, -74), (40, -36)), 'flauta': ((22, -112), (70, -104)), 'trompa': ((8, -84), (58, -60)), 'clarim': ((24, -108), (66, -126)), 'triang': ((60, -136), (88, -60)), 'canta': ((-30, -66), (40, -66)), 'reza': ((-5, -80), (7, -80))}[inst]
    if inst == 'violino': _E.viol(im, *F(-44, -84), .42 * s, -64 * d)
    if inst == 'alaude': _E.alaude(im, *F(8, -50), .5 * s, -62 * d)
    if inst == 'flauta': _E.flauta(im, *F(56, -106), .46 * s, 6 * d)
    if inst == 'trompa': _E.trompa(im, *F(44, -74), .46 * s)
    if inst == 'clarim': _E.trompete(im, *(F(86, -128)), .6 * s, -14 if d > 0 else 194)
    for k, e in enumerate((-1, 1)): m = (h[k][0], h[k][1] + (6 * math.sin(t * 7 + k) if inst != 'reza' else 0)); el = ((e * 42 + m[0]) / 2 + e * 14, (-90 + m[1]) / 2 + 14); pline(im, [F(e * 38, -90), F(*el)], c, 27 * s); circ(im, F(e * 38, -90), 14 * s, c); pline(im, [F(*el), F(*m)], sk, 20 * s); circ(im, F(*el), 11 * s, sk); circ(im, F(*m), 12 * s, sk)
    if inst == 'violino': z = 26 * math.sin(t * 5); line(im, F(-96 + z, -50), F(64 + z, -72), (110, 60, 40), 6 * s)
    if inst == 'triang': _E.triang(im, *F(66, -84), .42 * s, max(0, math.sin(t * 5)))
def querub(im, x, y, s=1.0, sk=PARD, t=0.0): asap(im, x, y + 14 * s, s * .5, t); _cab(im, lambda a, q: (x + a * s * .62, y + q * s * .62), s * .62, sk, (44, 30, 30), t + x)
# ---------- Virgem ----------
def coroae(im, x, y, r, t=0.0, n=12, q=1.0, a0=-205, a1=25):
    for k in range(n):
        if q * n > k: a = math.radians(lerp(a0, a1, k / (n - 1))); _E.estr(im, x + r * math.cos(a), y + r * .96 * math.sin(a), r * (.12 + .02 * math.sin(t * 4 + k)), (255, 246, 190))
def virgem(im, x, y, s=1.0, t=0.0, lua=True, nuv=True, est=1.0, sk=PARD, hl=None):
    """Maria sentada na nuvem, mãos postas; (x, y) = centro do colo; ~460 s de altura"""
    b = 3 * math.sin(t * 1.5); F = lambda a, q: (x + a * s, y + (q + b) * s); dk = mix(sk, INK, .2)
    if nuv: [nuvm(im, x + a * s, y + q * s, z * s, c) for a, q, z, c in ((-150, 150, 1.15, (236, 226, 226)), (160, 156, 1.15, (236, 226, 226)), (0, 196, 1.5, (250, 244, 236)))]
    if lua: luaf(im, *F(0, 150), s * 1.02)
    az = (44, 92, 170); poly(im, spl([F(-70, -150), F(-116, -60), F(-176, 90), F(-150, 158), F(0, 176), F(150, 158), F(176, 90), F(116, -60), F(70, -150)], 6), az); pline(im, spl([F(-70, -150), F(-116, -60), F(-176, 90), F(-150, 158), F(0, 176), F(150, 158), F(176, 90), F(116, -60), F(70, -150)], 6), OURO, 8 * s)
    poly(im, spl([F(-50, -130), F(-62, 0), F(-92, 130), F(0, 156), F(92, 130), F(62, 0), F(50, -130)], 6), (250, 246, 236)); [pline(im, spl([F(a * .3, -40), F(a * .8, 40), F(a, 140)], 5), (206, 204, 214), 6 * s) for a in (-66, -24, 24, 66)]; poly(im, spl([F(-120, 40), F(-20, 66), F(120, 20), F(170, 96), F(40, 120), F(-160, 110)], 6), az); pline(im, spl([F(-120, 40), F(-20, 66), F(120, 20)], 6), OURO, 6 * s)
    [pline(im, spl([F(-110 + 60 * j, 62 + 4 * j), F(-90 + 54 * j, 90), F(-120 + 66 * j, 112)], 5), mix(az, INK, .3), 6 * s) for j in range(4)]
    for e in (-1, 1): pline(im, [F(e * 62, -116), F(e * 86, -40), F(e * 14, -62)], VERM, 46 * s); [circ(im, F(*p), 23 * s, VERM) for p in ((e * 62, -116), (e * 86, -40))]; pline(im, [F(e * 78, -70), F(e * 70, -46)], mix(VERM, INK, .25), 6 * s)
    line(im, F(0, -140), F(0, -176), dk, 34 * s); circ(im, F(0, -236), 64 * s, (44, 30, 30)); [circ(im, F(62 * math.cos(a), -226 + 62 * math.sin(a)), 21 * s, (44, 30, 30)) for a in np.linspace(math.pi * .78, math.pi * 2.22, 12)]
    ell(im, F(0, -220), 48 * s, 54 * s, sk); [circ(im, F(-36 + 18 * k, -264 - 6 * (2 - abs(k - 2))), 15 * s, (44, 30, 30)) for k in range(5)]
    poly(im, spl([F(-74, -214), F(-60, -286), F(0, -310), F(60, -286), F(74, -214), F(96, -120), F(60, -112), F(66, -220), F(0, -284), F(-66, -220), F(-60, -112), F(-96, -120)], 5), (240, 200, 92))
    for e in (-1, 1): arc(im, F(e * 18, -218), 10 * s, 6 * s, 0, 180, INK, 4.4 * s); line(im, F(e * 18 - 10, -238), F(e * 18 + 10, -238), (44, 30, 30), 4.4 * s); circ(im, F(e * 30, -202), 10 * s, mix(sk, (220, 90, 80), .35))
    pline(im, [F(0, -220), F(6, -206), F(-3, -203)], dk, 4 * s); arc(im, F(0, -192), 12 * s, 7 * s, 10, 170, (150, 50, 54), 5 * s); poly(im, spl([F(-15, -30), F(-13, -96), F(0, -118), F(13, -96), F(15, -30)], 5), sk); line(im, F(0, -112), F(0, -36), dk, 3.4 * s)
    if est > .02: coroae(im, *F(0, -226), 104 * s, t, 12, est)
# ---------- doutores ----------
DOU = [('GREGÓRIO', 'tiara', (226, 222, 214), 0), ('AMBRÓSIO', 'mitra', (150, 110, 84), 1), ('JERÔNIMO', 'chapeu', (236, 232, 226), 0), ('AGOSTINHO', 'mitra', (72, 52, 44), 1)]
def doutor(im, x, y, s=1.0, k=0, t=0.0, balc=True):
    """busto atrás do balcão vermelho; (x, y) = parapeito"""
    _, ch, hc, _ = DOU[k]; sk = (222, 176, 140); b = 2 * math.sin(t * 1.8 + k); F = lambda a, q: (x + a * s, y + (q + b) * s); cp = (VERM, (232, 184, 84), (176, 40, 56), (70, 110, 90))[k]
    poly(im, spl([F(-84, 20), F(-78, -70), F(-40, -104), F(40, -104), F(78, -70), F(84, 20)], 5), cp); poly(im, [F(-16, -104), F(16, -104), F(12, 20), F(-12, 20)], OURO); ell(im, F(0, -140), 40 * s, 46 * s, sk); poly(im, spl([F(-42, -140), F(-36, -96), F(0, -64), F(36, -96), F(42, -140), F(20, -124), F(-20, -124)], 5), hc)
    for e in (-1, 1): circ(im, F(e * 14, -148), 4.6 * s, INK); line(im, F(e * 14 - 9, -161), F(e * 14 + 9, -161), hc, 5 * s)
    pline(im, [F(0, -148), F(5, -134), F(-3, -132)], mix(sk, INK, .25), 3.6 * s); ell(im, F(0, -116), 9 * s, 4 * s, (130, 50, 50))
    if ch == 'mitra': poly(im, [F(-42, -170), F(-46, -214), F(0, -268), F(46, -214), F(42, -170)], CREM); poly(im, [F(-7, -170), F(7, -170), F(7, -258), F(0, -266), F(-7, -258)], OURO); rrect(im, *F(-44, -184), *F(44, -168), 3, OURO)
    elif ch == 'tiara': poly(im, spl([F(-42, -168), F(-44, -220), F(-20, -272), F(20, -272), F(44, -220), F(42, -168)], 5), CREM); [rrect(im, *F(-44 + 5 * j, -184 - 30 * j), *F(44 - 5 * j, -172 - 30 * j), 3, OURO) for j in range(3)]; circ(im, F(0, -280), 9 * s, OURO)
    else: ell(im, F(0, -176), 84 * s, 16 * s, (186, 40, 54)); poly(im, [F(-40, -178), F(40, -178), F(32, -212), F(-32, -212)], (206, 54, 66)); [pline(im, [F(e * 76, -172), F(e * 66, -120), F(e * 70, -84)], (186, 40, 54), 5 * s) for e in (-1, 1)]
    poly(im, [F(-60, -36), F(0, -26), F(60, -36), F(60, 14), F(0, 24), F(-60, 14)], (120, 74, 50)); poly(im, [F(-54, -40), F(0, -30), F(0, 16), F(-54, 8)], CREM); poly(im, [F(54, -40), F(0, -30), F(0, 16), F(54, 8)], mix(CREM, INK, .06)); [line(im, F(e * 12, -18 + 10 * j), F(e * 44, -24 + 10 * j), (170, 150, 130), 3 * s) for e in (-1, 1) for j in range(3)]
    if balc:
        poly(im, spl([(x - 120 * s, y + 8 * s), (x - 110 * s, y + 70 * s), (x - 50 * s, y + 116 * s), (x, y + 146 * s), (x + 50 * s, y + 116 * s), (x + 110 * s, y + 70 * s), (x + 120 * s, y + 8 * s)], 6), VERM); rrect(im, x - 130 * s, y - 2 * s, x + 130 * s, y + 20 * s, 8 * s, OCR); [arc(im, (x + e * 46 * s, y + 56 * s), 30 * s, 22 * s, 200 if e < 0 else -20, 380 if e < 0 else 160, OURO, 6 * s) for e in (-1, 1)]; circ(im, (x, y + 64 * s), 13 * s, OURO)
# ---------- rocalha ----------
def roca(im, x, y, s, a=0, c=VERM, c2=None):
    """concha de rocalha"""
    for k in range(7): z = math.radians(-78 + 26 * k); p = xf([(66 * math.sin(z), -66 * math.cos(z))], x, y, s, a)[0]; line(im, xf([(0, 14)], x, y, s, a)[0], p, mix(c, WHITE, .12 * (k % 2)), 17 * s); circ(im, p, 11 * s, c2 or mix(c, WHITE, .3))
    circ(im, xf([(0, 14)], x, y, s, a)[0], 17 * s, OURO)
def volu(im, x, y, s, a=0, c=AZF, d=1): pline(im, xf([((10 + 9 * q) * math.cos(q) * d, (10 + 9 * q) * math.sin(q)) for q in np.linspace(0, 7.6, 26)] + [(d * (120), 60), (d * 190, 30)], x, y, s, a), c, 12 * s)
# ---------- o teto inteiro ----------
K = 1.6; TW, TH = 2560, 1600
POSA = [(500, 428, .50, 1), (462, 575, .46, 1), (648, 352, .44, 1), (600, 660, .50, 1), (952, 352, .44, -1), (1000, 660, .50, -1), (1100, 428, .50, -1), (1138, 575, .46, -1)]
def _bord(t, o=0): x0, y0, x1, y1 = 330, 222, 1270, 778; return x0, y0, x1, y1
@lru_cache(40)
def teto(p='mbadrcvn'):
    im = np.zeros((TH, TW, 3), np.uint8); z = lambda *a: [q * K for q in a]; Z = lambda a, b: (a * K, b * K); im[:] = MADT; r = np.random.RandomState(3)
    for j in range(20): y = j * 80; im[y:y + 80] = mix(MADT, (96, 60, 38) if j % 2 else (190, 138, 92), .12 + .2 * r.rand()); line(im, (0, y), (TW, y), (78, 48, 32), 5); [line(im, (r.uniform(0, TW), y + r.uniform(12, 70)), (r.uniform(0, TW), y + r.uniform(12, 70)), mix(MADT, INK, .18), 2) for _ in range(0)]; [pline(im, [(a + 60 * k, y + 20 + 12 * (k % 3) + b) for k in range(5)], mix(MADT, INK, .2), 3) for a, b in [(r.uniform(0, TW - 300), r.uniform(0, 20)) for _ in range(5)]]; [circ(im, (r.uniform(0, TW), y + 40), 9, (92, 58, 38)) for _ in range(2)]
    if 'b' in p: im[:] = (240, 234, 222); [line(im, (0, j * 80), (TW, j * 80), (222, 214, 200), 4) for j in range(20)]
    if 'a' in p:
        im[:] = AZC; [nuvm(im, *Z(a, b), 1.1 * K * c, (238, 244, 250)) for a, b, c in ((240, 70, .6), (700, 90, .5), (1150, 80, .6), (1440, 90, .5), (90, 420, .5), (110, 680, .55), (1500, 430, .5), (1480, 690, .55), (420, 910, .6), (900, 930, .5), (1260, 915, .6))]
        pd = mix(OCR, WHITE, .35); ou = [(20, 20), (1580, 20), (1580, 980), (20, 980)]; x0, y0, x1, y1 = _bord(0)
        def col(a, b, w0, w1):   # coluna de a (base, na borda) até b (capitel, no alto)
            dx, dy = b[0] - a[0], b[1] - a[1]; L_ = math.hypot(dx, dy); nx, ny = -dy / L_, dx / L_; q = lambda f, e, w: Z(a[0] + dx * f + nx * e * w, a[1] + dy * f + ny * e * w); W_ = lambda f: lerp(w0, w1, f)
            poly(im, [q(.06, -1, W_(.06)), q(.06, 1, W_(.06)), q(.94, 1, W_(.94)), q(.94, -1, W_(.94))], pd); poly(im, [q(.06, .25, W_(.06)), q(.06, 1, W_(.06)), q(.94, 1, W_(.94)), q(.94, .25, W_(.94))], mix(pd, (150, 84, 70), .42)); poly(im, [q(.06, -.7, W_(.06)), q(.06, -.4, W_(.06)), q(.94, -.4, W_(.94)), q(.94, -.7, W_(.94))], WHITE)
            for f0, f1, k_ in ((0, .13, 1.5), (.87, 1, 1.5)): poly(im, [q(f0, -k_, W_(f0)), q(f0, k_, W_(f0)), q(f1, k_, W_(f1)), q(f1, -k_, W_(f1))], OURO if f0 > .5 else ROSC)
        # arcos e guarda-corpo com flores
        for e, ya, yb in ((-1, 40, y0), (1, 960, y1)):
            for j in range(3): xa = 470 + 330 * j; xb = 490 + 310 * j; pts = [Z(lerp(xa, xb, q) + lerp(150, 120, q) * math.cos(a), lerp(ya, yb, q)) for q, a in ((0, math.pi), (.45, math.pi))] + [Z(xb - 120 * math.cos(a), lerp(ya, yb, .5) + (-e) * 62 * math.sin(a)) for a in np.linspace(0, math.pi, 16)] + [Z(lerp(xa, xb, q) + lerp(150, 120, q), lerp(ya, yb, q)) for q in (.45, 0)]; pline(im, pts, ROSC, 30 * K / 1.6); pline(im, pts, mix(ROSC, WHITE, .5), 8)
            rrect(im, *Z(300, ya - 14 if e < 0 else ya - 30), *Z(1300, ya + 30 if e < 0 else ya + 14), 6, ROSC); [circ(im, Z(330 + 34 * j, ya + 2), 11 * K, ((206, 60, 70), (250, 236, 226), (70, 130, 90))[j % 3]) for j in range(29)]
        for xa, xb in ((300, 360), (640, 655), (960, 945), (1300, 1240)): col((xa, 22), (xb, y0), 24, 17); col((xa, 978), (xb, y1), 24, 17)
        for ya, yb in ((330, 340), (670, 660)): col((22, ya), (x0, yb), 24, 17); col((1578, ya), (x1, yb), 24, 17)
        for e, xa in ((-1, 40), (1, 1560)): rrect(im, *Z(xa - 30 if e > 0 else xa - 14, 350), *Z(xa + 14 if e > 0 else xa + 30, 650), 6, ROSC); [circ(im, Z(xa, 372 + 32 * j), 11 * K, ((206, 60, 70), (250, 236, 226), (70, 130, 90))[j % 3]) for j in range(9)]
        rrect(im, 0, 0, TW, 30, 0, mix(ROSC, INK, .2)); rrect(im, 0, TH - 30, TW, TH, 0, mix(ROSC, INK, .2)); rrect(im, 0, 0, 30, TH, 0, mix(ROSC, INK, .2)); rrect(im, TW - 30, 0, TW, TH, 0, mix(ROSC, INK, .2))
        rrect(im, *Z(x0 - 30, y0 - 30), *Z(x1 + 30, y1 + 30), 60, mix(ROSC, (120, 60, 60), .25)); rrect(im, *Z(x0 - 20, y0 - 20), *Z(x1 + 20, y1 + 20), 54, pd); rrect(im, *Z(x0, y0), *Z(x1, y1), 46, mix(AZC, (70, 120, 190), .35)); [nuvm(im, *Z(a, b), K * .5, (226, 236, 248)) for a, b in ((400, 290), (1200, 290), (400, 730), (1210, 730))]
    if 'd' in p: [doutor(im, *Z(a, b), .88 * K, k) for k, (a, b) in enumerate(((165, 264), (1435, 264), (165, 836), (1435, 836)))]
    if 'r' in p:
        ell(im, Z(800, 500), 452 * K, 262 * K, CREM); ell(im, Z(800, 500), 438 * K, 250 * K, (236, 196, 110)); [volu(im, *Z(800 + e * 300, 500 + f * 214), 1.0 * K * .62, (8 if e * f > 0 else -8), (VERM, AZF)[(e > 0) ^ (f > 0)], e) for e in (-1, 1) for f in (-1, 1)]
        for j in range(20): a = j * math.pi / 10 + .157; roca(im, *Z(800 + 446 * math.cos(a), 500 + 256 * math.sin(a)), K * .42, math.degrees(math.atan2(math.sin(a) * 446, math.cos(a) * 256)) + 90, VERM if j % 2 else AZF)
        for a, b, g in ((800, 236, 0), (800, 764, 180), (350, 500, -90), (1250, 500, 90)): roca(im, *Z(a, b), K * .9, g, VERM, OURO)
    if 'c' in p:
        yy, xx = np.mgrid[0:TH, 0:TW]; d = np.sqrt(((xx - 1280) / (416 * K)) ** 2 + ((yy - 760) / (230 * K)) ** 2); m = (np.sqrt(((xx - 1280) / (412 * K)) ** 2 + ((yy - 800) / (228 * K)) ** 2) < 1); g = np.clip(d, 0, 1)[..., None]; im[m] = ((np.array((255, 244, 196)) * (1 - g) + np.array((236, 172, 88)) * g).astype(np.uint8))[m]
        for j in range(26): a = j * 2 * math.pi / 26; R1 = (1 if j % 2 else .84); line(im, Z(800, 440), Z(800 + 330 * R1 * math.cos(a), 470 + 180 * R1 * math.sin(a)), (255, 236, 170), 7)
    if 'n' in p: [nuvm(im, *Z(800 + 372 * math.cos(a), 506 + 186 * math.sin(a)), K * .55, (240, 224, 214)) for a in np.linspace(0, 6.28, 17)]; [anjo(im, *Z(a, b), c * K, 1.2 + .7 * k, INS[k], ROUP[k], (PARD, (196, 138, 100), (150, 98, 70))[k % 3], d) for k, (a, b, c, d) in enumerate(POSA)]; [querub(im, *Z(a, b), K * .62, PARD if a % 20 else (200, 144, 108), a) for a, b in ((800, 318), (632, 490), (968, 490))]
    if 'v' in p: virgem(im, *Z(800, 536), .60 * K, .4)
    return im
def cam(im, u, p, x=800, y=500, z=1.2, x2=None, y2=None, z2=None, q=0.0, br=1.0):
    """câmera no teto: centro (x, y) em unidades do forro, z = pixels por unidade; q leva ao segundo enquadramento"""
    q = eio(q); x, y, z = lerp(x, x2 if x2 is not None else x, q), lerp(y, y2 if y2 is not None else y, q), lerp(z, z2 or z, q); z = max(z, W / 1600, H / 1000) * 1.0; hw, hh = W / 2 / z, H / 2 / z; x = clamp(x, hw, 1600 - hw); y = clamp(y, hh, 1000 - hh); f = z / K; M = np.array([[f, 0, W / 2 - x * z], [0, f, H / 2 - y * z]], np.float32); cv2.warpAffine(teto(p), M, (W, H), dst=im, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if br < .99: im[:] = cv2.convertScaleAbs(im, alpha=br)
    return lambda a, b: (W / 2 + (a - x) * z, H / 2 + (b - y) * z)
# ---------- igreja por dentro ----------
@lru_cache(1)
def _nav():
    im = np.zeros((H, W, 3), np.uint8); im[:] = (236, 224, 204); A, B, C_, D_ = (620, 300), (1300, 300), (1300, 760), (620, 760)
    poly(im, [(0, -60), A, D_, (0, H)], (226, 212, 192)); poly(im, [(W, -60), B, C_, (W, H)], (214, 198, 180)); poly(im, [D_, C_, (W + 500, H), (-500, H)], (150, 100, 72)); [line(im, (960 + 68 * k, 760), (960 + 300 * k, H), (118, 76, 56), 5) for k in range(-9, 10)]; [line(im, (0, y), (W, y), (118, 76, 56), 3) for y in (800, 860, 950)]
    rrect(im, 620, 300, 1300, 760, 0, (240, 228, 206)); pts = [(740, 760)] + [(960 - 220 * math.cos(a), 520 - 190 * math.sin(a)) for a in np.linspace(0, math.pi, 30)] + [(1180, 760)]; poly(im, pts, (120, 74, 60)); pline(im, pts, (176, 150, 120), 26); pline(im, pts, OURO, 6)
    rrect(im, 830, 430, 1090, 760, 90, (232, 222, 200)); [rrect(im, 840 + 210 * e, 470, 872 + 210 * e, 740, 8, OURO) for e in (0, 1)]; [rrect(im, 890, 690 - 34 * j, 1030, 724 - 34 * j, 4, mix(OURO, WHITE, .2 * (j % 2))) for j in range(4)]; circ(im, (960, 500), 46, OURO); circ(im, (960, 500), 32, (255, 240, 180)); [rrect(im, 905 + 30 * j, 560, 911 + 30 * j, 588, 2, WHITE) for j in range(4)]
    for e in (-1, 1):
        for k, (x, y0, y1, w) in enumerate(((470, 330, 560, 60), (250, 250, 560, 96))): X = 960 + e * (960 - x); poly(im, [(X - w * .5, y0 + e * -14), (X + w * .5, y0 + e * 14), (X + w * .5, y1), (X - w * .5, y1)], (176, 150, 120)); poly(im, [(X - w * .36, y0 + 20), (X + w * .36, y0 + 20), (X + w * .36, y1 - 14), (X - w * .36, y1 - 14)], (190, 226, 244))
        X = 960 + e * 470; rrect(im, X - 60, 560, X + 60, 690, 30, (150, 158, 150)); rrect(im, X - 70, 550, X + 70, 574, 6, (176, 182, 172)); circ(im, (X, 628), 22, (176, 182, 172))
    return im
QN = np.array([[-420, -230], [2340, -230], [1300, 300], [620, 300]], np.float32)
def nave(im, u=0.0, q=0.0, p='mbadrcvn', gent=True):
    """q = 0: a igreja vista de baixo; q = 1: só o teto, em tela cheia"""
    q = eio(q); im[:] = _nav(); im[:] = cv2.convertScaleAbs(im, alpha=1 - .7 * q) if q > .01 else im; F0 = np.array([[0, -60], [W, -60], [W, 1140], [0, 1140]], np.float32); d = QN * (1 - q) + F0 * q; M = cv2.getPerspectiveTransform(np.array([[0, 0], [TW, 0], [TW, TH], [0, TH]], np.float32), d.astype(np.float32)); w = cv2.warpPerspective(teto(p), M, (W, H), flags=cv2.INTER_LINEAR); m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.round(d * SF).astype(np.int32), 255, AA, SH); a = m[..., None] / 255.; im[:] = (w * a + im * (1 - a)).astype(np.uint8); [line(im, tuple(d[i]), tuple(d[j]), OURO, 12) for i, j in ((2, 3), (3, 0), (1, 2))] if q < .5 else None
    if gent and q < .6: layer(im, 1 - clamp(q * 2), lambda v: [gm(v, x, y, s, g, ps, u + x, 'medo' if k % 2 else 'riso', dd) for k, (x, y, s, g, ps, dd) in enumerate(((700, 1010, .74, 'aluno', 'aponta', 1), (1210, 1010, .74, 'aluna', 'aponta', -1)))])
# ---------- cidade ----------
SKO = [((96, 168, 222), (252, 228, 180)), ((84, 50, 110), (250, 156, 96)), ((14, 20, 62), (78, 66, 128))]
@lru_cache(3)
def _opr(k):
    a, b = SKO[k]; im = np.ascontiguousarray(np.array(grad(a, b))); r = np.random.RandomState(9); [circ(im, (r.uniform(0, W), r.uniform(0, 380)), r.uniform(1, 3), WHITE) for _ in range(80 * (k == 2))]; g = [(86, 138, 104), (120, 84, 96), (38, 50, 78)][k]
    poly(im, [(0, 520), (260, 430), (480, 470), (700, 380), (900, 430), (1120, 370), (1290, 390), (1350, 250), (1390, 300), (1410, 268), (1480, 380), (1700, 430), (W, 390), (W, H), (0, H)], mix(g, b, .4)); poly(im, [(0, 640), (300, 560), (700, 620), (1100, 560), (1500, 630), (W, 560), (W, H), (0, H)], mix(g, b, .12))
    for j in range(17): x = 40 + j * 116 + r.randint(-14, 14); y = 690 + 34 * math.sin(j * 1.1) + (j % 3) * 22; s = .58 + .1 * (j % 3); _w = mix((250, 244, 230), [WHITE, (240, 180, 130), (60, 60, 110)][k], [0, .3, .5][k]); rrect(im, x - 62 * s, y - 120 * s, x + 62 * s, y, 2, _w); poly(im, [(x - 76 * s, y - 116 * s), (x + 76 * s, y - 116 * s), (x + 52 * s, y - 168 * s), (x - 52 * s, y - 168 * s)], mix((184, 88, 60), INK, [0, .15, .4][k])); cc = ((60, 110, 170), (196, 70, 60), (70, 130, 90), (226, 170, 60))[j % 4]; [rrect(im, x + e * 30 * s - 14 * s, y - 92 * s, x + e * 30 * s + 14 * s, y - 50 * s, 2, (255, 214, 120) if k == 2 and (j + e) % 3 else cc) for e in (-1, 1)]; rrect(im, x - 12 * s, y - 42 * s, x + 12 * s, y, 2, cc)
    poly(im, [(0, 800), (500, 760), (1000, 800), (1500, 766), (W, 800), (W, H), (0, H)], mix((176, 150, 128), INK, [0, .2, .5][k])); [ell(im, (r.uniform(0, W), r.uniform(810, H)), 26, 9, mix((150, 126, 108), INK, [0, .2, .5][k])) for _ in range(90)]; return im
def opreto(im, u=0.0, k=0):
    im[:] = _opr(k); (_E.sun(im, 300, 150, 56, u) if k == 0 else luaz(im, 300, 150, 46, u) if k == 2 else circ(im, (1120, 360), 0, WHITE)); [layer(im, .5, lambda v, j=j: nuvm(v, (j * 760 + 18 * u) % (W + 400) - 200, 110 + 50 * j, .8, mix(SKO[k][1], WHITE, .5))) for j in range(3)]
def igr(im, x, y, s=1.0, q=1.0):
    """fachada de São Francisco em esquema próprio (base em y); q < 1: as paredes sobem"""
    PD, CAL = (176, 156, 134), (252, 248, 238); cut = y - 640 * s * q; v = im.copy() if q < .99 else im
    for e in (-1, 1): X = x + e * 236 * s; rrect(v, X - 74 * s, y - 440 * s, X + 74 * s, y, 30 * s, CAL); layer(v, .16, lambda z, X=X: rrect(z, X + 20 * s, y - 440 * s, X + 74 * s, y, 20 * s, INK)); [rrect(v, X - 80 * s, y - h * s, X + 80 * s, y - (h - 16) * s, 6, PD) for h in (452, 300)]; rrect(v, X - 22 * s, y - 410 * s, X + 22 * s, y - 324 * s, 20 * s, (70, 56, 60)); poly(v, spl([(X - 80 * s, y - 452 * s), (X - 70 * s, y - 500 * s), (X - 30 * s, y - 540 * s), (X, y - 590 * s), (X + 30 * s, y - 540 * s), (X + 70 * s, y - 500 * s), (X + 80 * s, y - 452 * s)], 5), PD); circ(v, (X, y - 600 * s), 9 * s, PD)
    rrect(v, x - 186 * s, y - 380 * s, x + 186 * s, y, 2, CAL); poly(v, spl([(x - 196 * s, y - 376 * s), (x - 150 * s, y - 430 * s), (x - 70 * s, y - 440 * s), (x, y - 520 * s), (x + 70 * s, y - 440 * s), (x + 150 * s, y - 430 * s), (x + 196 * s, y - 376 * s)], 7), CAL); pline(v, spl([(x - 196 * s, y - 376 * s), (x - 150 * s, y - 430 * s), (x - 70 * s, y - 440 * s), (x, y - 520 * s), (x + 70 * s, y - 440 * s), (x + 150 * s, y - 430 * s), (x + 196 * s, y - 376 * s)], 7), PD, 15 * s); rrect(v, x - 200 * s, y - 384 * s, x + 200 * s, y - 364 * s, 4, PD)
    for e in (-1, 1): rrect(v, x + e * 166 * s - 20 * s, y - 366 * s, x + e * 166 * s + 20 * s, y, 3, PD); circ(v, (x + e * 166 * s, y - 356 * s), 25 * s, mix(PD, WHITE, .25)); rrect(v, x + e * 96 * s - 26 * s, y - 320 * s, x + e * 96 * s + 26 * s, y - 226 * s, 4, PD); rrect(v, x + e * 96 * s - 18 * s, y - 312 * s, x + e * 96 * s + 18 * s, y - 234 * s, 2, (96, 130, 150))
    line(v, (x, y - 566 * s), (x, y - 510 * s), PD, 9 * s); line(v, (x - 20 * s, y - 548 * s), (x + 20 * s, y - 548 * s), PD, 9 * s); circ(v, (x, y - 410 * s), 42 * s, PD); circ(v, (x, y - 410 * s), 32 * s, mix(PD, WHITE, .3)); rrect(v, x - 56 * s, y - 180 * s, x + 56 * s, y, 8 * s, PD); rrect(v, x - 40 * s, y - 164 * s, x + 40 * s, y, 6 * s, (40, 110, 90)); line(v, (x, y - 164 * s), (x, y), (24, 70, 60), 4 * s); [roca(v, x + a * s, y - b * s, .5 * s, g, mix(PD, WHITE, .2), mix(PD, WHITE, .5)) for a, b, g in ((0, 236, 0), (-44, 204, -36), (44, 204, 36))]
    if q < .99: c = int(max(0, cut)); im[c:] = v[c:]; line(im, (x - 320 * s, cut), (x + 320 * s, cut), (150, 104, 62), 9)
# ---------- andaime (progresso) ----------
def andm(im, x, y, s, n, u=9.0, quem='aluno', num=True):
    """andaime de seis andares; n acesos; alguém sobe até o andar n. (x, y) = base"""
    M = (158, 110, 68); dh = 104 * s; w = 190 * s; [line(im, (x + e * w, y), (x + e * w, y - 6.5 * dh), M, 15 * s) for e in (-1, 1)]
    for k in range(6):
        Y = y - (k + 1) * dh; on = k < n; q = 1 if k < n - 1 else ramp(u, .8, .5); line(im, (x - w, Y + dh - 6), (x + w, Y + 6) if k % 2 == 0 else (x + w, Y + 6), mix(M, INK, .3), 6 * s); c = mix((96, 76, 66), PCOL[k], q if on else 0); rrect(im, x - w - 22 * s, Y - 11 * s, x + w + 22 * s, Y + 11 * s, 5, c)
        if num: circ(im, (x - w - 46 * s, Y), 27 * s, c); T(im, str(k + 1), x - w - 46 * s, Y, int(36 * s), INK if on else (170, 150, 140), 'anton')
    if quem: q = eio(ramp(u, .5, .9)); Y = y - lerp(max(0, n - 1), n, q) * dh - 11 * s; gm(im, x + 60 * s, Y, .30 * s * 1.0, quem, 'ergue', u, 'riso', -1, anda=1 if q < 1 else 0)
def seisa(im, n, y=800, x=960, u=9.0):
    for k in range(6): X = x + (k - 2.5) * 124; on = k < n; q = 1 if k < n - 1 else ramp(u, .8, .5); c = mix((84, 70, 74), PCOL[k], q if on else 0); rrect(im, X - 52, y - 24, X + 52, y + 24, 8, c); T(im, str(k + 1), X, y, 36, INK if on else (160, 146, 140), 'anton')
STF = ['O TETO QUE SOME', 'A SENHORA NO CENTRO', 'A ORQUESTRA DOS ANJOS', 'OS QUATRO SÁBIOS', 'UM CÉU COM A NOSSA CARA', 'BARROCO OU ROCOCÓ?']
FOC = [(800, 130, 1.3), (800, 480, 1.9), (560, 560, 2.3), (170, 230, 2.2), (800, 400, 3.0), (800, 760, 1.9)]
def stopf(num):
    def fn(im, u, w):
        u += .8; c = PCOL[num - 1]; a, b, z = FOC[num - 1]; cam(im, u, 'mbadrcvn', a, b, z, a + 30, b + 12, z * 1.06, ramp(u, 0, 6), .36); andm(im, 420, 842, 1.08, num, u); q = P(u, .15)
        layer(im, q * .9, lambda v: rrect(v, 740, 260, 1830, 660, 40, (26, 18, 30))); layer(im, q, lambda v: rrect(v, 740, 260, 1830, 660, 40, c, 7)); pop(im, f'ANDAR {num}', 1285, 352, 92, c, u, .3); pop(im, STF[num - 1], 1285, 520, 128, WHITE, u, .55, maxw=990)
    return fn
# ---------- perspectiva ----------
def buraco(im, x, y, w, h, u=0.0, n=7):
    """teto sem fundo, à moda de Roma: molduras que recuam até um céu infinito"""
    for k in range(n):
        f = .80 ** k; cx, cy = x, y; c = mix(mix(ROSC, (150, 90, 80), .3 * (k % 2)), (255, 240, 200), .09 * k); rrect(im, cx - w / 2 * f, cy - h / 2 * f, cx + w / 2 * f, cy + h / 2 * f, 20 * f, c); rrect(im, cx - w / 2 * f, cy - h / 2 * f, cx + w / 2 * f, cy + h / 2 * f, 20 * f, mix(c, INK, .35), max(2, 7 * f))
        for e in (-1, 1): [line(im, (cx + a * w / 2 * f, cy + e * h / 2 * f), (cx + a * w / 2 * f * .8, cy + e * h / 2 * f * .8), CREM, 12 * f) for a in (-.66, -.3, .3, .66)]; [line(im, (cx + e * w / 2 * f, cy + a * h / 2 * f), (cx + e * w / 2 * f * .8, cy + a * h / 2 * f * .8), CREM, 12 * f) for a in (-.5, .5)]
    f = .80 ** n; ell(im, (x, y), w * .42 * f * 1.5, h * .5 * f * 1.5, (150, 200, 236)); ell(im, (x, y), w * .26 * f * 1.5, h * .32 * f * 1.5, (255, 246, 206))
    for j in range(16): q = (u * .10 + j / 16) % 1; a = j * 2.4; circ(im, (x + w * .36 * (1 - q) * math.cos(a), y + h * .36 * (1 - q) * math.sin(a)), 12 * (1 - q) + 2, (255, 230, 190))
def olhar(im, x, y, tx, ty, q, c=YELLOW): dash(im, (x, y), lp2((x, y), (tx, ty), q), c, 6, 22) if q > .03 else None
def trilho(im, x, y, h, u=0.0, w=300, q=1.0):
    """trilhos que se encontram ao longe; (x, y) = ponto de fuga"""
    for j in range(12): z = ((j + u * .8) % 12) / 12; k = z ** 2.2; Y = y + h * k; line(im, (x - w * 1.25 * k, Y), (x + w * 1.25 * k, Y), (122, 82, 56), 3 + 20 * k)
    [poly(im, [(x, y), (x + e * w * 1.0, y + h), (x + e * w * .90, y + h)], (210, 214, 224)) for e in (-1, 1)]
# ---------- tinta ----------
def camad(im, x, y, s, qs):
    """camadas separadas, em perspectiva: madeira, fundo branco, têmpera, verniz"""
    L_ = [(MADT, 'm'), ((246, 242, 232), 'b'), (None, 'mbadrcvn'), ((255, 232, 160), 'z')]
    for k, (c, p) in enumerate(L_):
        q = qs[k]
        if q <= .02: continue
        Y = y - 128 * k * s - 160 * (1 - eo(q)) * s; Q_ = [(x - 330 * s, Y), (x + 130 * s, Y - 120 * s), (x + 470 * s, Y + 24 * s), (x + 10 * s, Y + 160 * s)]
        def f(v):
            if p == 'z': poly(v, Q_, c); return
            M = cv2.getPerspectiveTransform(np.array([[0, 0], [TW, 0], [TW, TH], [0, TH]], np.float32), np.array(Q_, np.float32)); im2 = cv2.warpPerspective(teto(p), M, (W, H), flags=cv2.INTER_AREA); m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.round(np.array(Q_) * SF).astype(np.int32), 255, AA, SH); a = m[..., None] / 255.; v[:] = (im2 * a + v * (1 - a)).astype(np.uint8); poly(v, [Q_[3], Q_[2], (Q_[2][0], Q_[2][1] + 20 * s), (Q_[3][0], Q_[3][1] + 20 * s)], mix(MADT, INK, .35) if k == 0 else (200, 190, 176)); poly(v, [Q_[0], Q_[3], (Q_[3][0], Q_[3][1] + 20 * s), (Q_[0][0], Q_[0][1] + 20 * s)], mix(MADT, INK, .2) if k == 0 else (220, 210, 196))
        layer(im, min(1, q) * (.5 if p == 'z' else 1), f); pline(im, Q_ + [Q_[0]], OURO, 5) if p == 'z' else None
def pote(im, x, y, s, c, u=0.0):
    poly(im, spl([(x - 74 * s, y - 120 * s), (x - 96 * s, y - 50 * s), (x - 60 * s, y), (x + 60 * s, y), (x + 96 * s, y - 50 * s), (x + 74 * s, y - 120 * s)], 6), (206, 150, 104)); poly(im, spl([(x + 20 * s, y - 120 * s), (x + 40 * s, y - 50 * s), (x + 20 * s, y), (x + 60 * s, y), (x + 96 * s, y - 50 * s), (x + 74 * s, y - 120 * s)], 6), (176, 120, 80)); ell(im, (x, y - 122 * s), 82 * s, 24 * s, (226, 176, 130)); ell(im, (x, y - 122 * s), 66 * s, 17 * s, mix(c, INK, .25)); poly(im, [(x - 60 * s, y - 120 * s), (x - 20 * s, y - 166 * s), (x + 14 * s, y - 158 * s), (x + 60 * s, y - 120 * s)], c); ell(im, (x, y - 120 * s), 60 * s, 13 * s, c)
# ---------- rosto grande ----------
def rostov(im, x, y, s=1.0, k='br', t=0.0, hl=0.0):
    sk, hc, oc = (PARD, (40, 28, 30), (50, 32, 30)) if k == 'br' else ((250, 222, 200), (232, 190, 104), (70, 130, 190)); F = lambda a, q: (x + a * s, y + q * s); dk = mix(sk, INK, .2); rw, rh = (150, 152) if k == 'br' else (122, 166)
    if k == 'br': [circ(im, F(182 * math.cos(a), -30 + 176 * math.sin(a)), 50 * s, hc) for a in np.linspace(math.pi * .74, math.pi * 2.26, 17)]; circ(im, F(0, -40), 176 * s, hc)
    else: poly(im, spl([F(-150, 220), F(-176, 40), F(-130, -150), F(0, -206), F(130, -150), F(176, 40), F(150, 220)], 7), hc); [pline(im, spl([F(e * 120, -120), F(e * 158, 20), F(e * 130, 210)], 6), mix(hc, WHITE, .3), 8 * s) for e in (-1, 1)]
    poly(im, spl([F(-190, 330), F(-150, 240), F(-50, 200), F(50, 200), F(150, 240), F(190, 330)], 6), (44, 92, 170)); rrect(im, *F(-44, 110), *F(44, 250), 20 * s, dk); ell(im, F(0, 0), rw * s, rh * s, sk)
    if k == 'br': [circ(im, F(-112 + 32 * j, -132 - 12 * (3.5 - abs(j - 3.5))), 34 * s, hc) for j in range(8)]
    else: poly(im, spl([F(-122, -40), F(-90, -130), F(0, -160), F(90, -130), F(122, -40), F(60, -106), F(0, -122), F(-60, -106)], 6), hc)
    for e in (-1, 1):
        X = e * 56; bl = t % 4 < .14; ell(im, F(X, -6), 32 * s, (3 if bl else 20) * s, WHITE); circ(im, F(X, -4), 16 * s, oc) if not bl else None; circ(im, F(X, -4), 8 * s, INK) if not bl else None; arc(im, F(X, -6), 34 * s, 23 * s, 180, 360, INK, 7 * s); arc(im, F(X, -40), 40 * s, 18 * s, 200, 340, mix(hc, INK, .2), 9 * s); circ(im, F(e * 86, 46), 30 * s, mix(sk, (226, 90, 80), .22))
    w_ = 24 if k == 'br' else 14; pline(im, spl([F(4, -4), F(w_ * .7, 36), F(w_, 48), F(0, 58), F(-w_, 48)], 5), dk, 7 * s); b_ = (150, 64, 62) if k == 'br' else (206, 104, 104); m = 42 if k == 'br' else 30; poly(im, spl([F(-m, 90), F(-14, 80), F(0, 86), F(14, 80), F(m, 90), F(0, 112 if k == 'br' else 104)], 5), b_); line(im, F(-m + 4, 91), F(m - 4, 91), mix(b_, INK, .4), 5 * s)
    poly(im, spl([F(-214, 130), F(-206, -110), F(-110, -226), F(0, -252), F(110, -226), F(206, -110), F(214, 130), F(232, 320), F(176, 320), F(184, 0), F(96, -196), F(0, -218), F(-96, -196), F(-184, 0), F(-176, 320), F(-232, 320)], 6), (240, 200, 92) if k == 'br' else (236, 240, 248))
# ---------- fundos ----------
FD = [((30, 22, 50), (96, 54, 74)), ((16, 40, 72), (54, 110, 150)), ((70, 20, 34), (150, 60, 54)), ((38, 30, 24), (140, 98, 60)), ((20, 54, 56), (70, 130, 110))]
@lru_cache(5)
def _fund(k):
    a, b = FD[k]; im = np.ascontiguousarray(np.array(grad(a, b))); lay = im.copy(); [volu(lay, x, y, 1.5, r_, mix(b, WHITE, .5), d) for x, y, r_, d in ((180, 170, 0, 1), (1740, 170, 0, -1), (180, 760, 180, -1), (1740, 760, 180, 1), (960, 90, 20, 1), (700, 480, 60, 1), (1220, 480, -60, -1))]; [roca(lay, x, y, 1.3, g, mix(b, WHITE, .5)) for x, y, g in ((60, 480, 90), (1860, 480, -90), (960, 850, 0))]; return cv2.addWeighted(lay, .16, im, .84, 0)
def fundof(im, u=0.0, k=0): im[:] = _fund(k); [layer(im, .12 + .3 * abs(math.sin(u * .7 + j)), lambda v, j=j: circ(v, ((191 * j + 14 * u) % W, (137 * j) % 830), 2 + j % 3, AMB)) for j in range(9)]
def placag(im, s, x, y, size, c, u, at, maxw=1600): placa(im, s, x, y, size, c, u, at, maxw, (24, 16, 28))
