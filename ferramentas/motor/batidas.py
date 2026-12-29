# Desenhos de "O Pulso" (PAS 2): hospital e disco de rock. pap (papel de eletrocardiograma, 3 cores), noitep (fundo escuro com retícula de cartaz, 5 cores), traco (batimento que corre), seisp e monitp (monitor com seis picos de progresso),
# hrt (coração com rosto, braços e pernas; bate de verdade; 6 humores, 7 poses, curativo, máscara), vir e bac (vírus e bactéria), etq (etiqueta colada), punho (dois dedos no pulso), k7 (fita cassete), bulap (bula que desenrola), leitop (cama de hospital com gente ou cidade),
# seringa, gotav, bombo (bumbo com coração), ondav (onda de voz), microsc, xis (riscado), cadeadop, dics (sufixo em destaque), vaz (moldura vazia). Uso: from base import *; from batidas import *. Servem para Antivacina, A Casa dos Mortos, textos de saúde, canções e obras com lista.
from base import *
import engine as _E
from raiox import gm, GM, placa, mascz, _cp
VERM, CREME, ROSAP, TEAL, AZUL, VINHO, VERDE = (222, 44, 66), (254, 244, 234), (246, 196, 196), (0, 128, 138), (44, 84, 190), (74, 12, 40), (30, 150, 92)
PAPS = [((254, 244, 234), (246, 200, 196)), ((232, 248, 242), (172, 222, 206)), ((236, 242, 254), (184, 204, 240))]
@lru_cache(4)
def _pap(k):
    a, b = PAPS[k]; im = np.zeros((H, W, 3), np.uint8); im[:] = a
    for z in range(0, W, 24): line(im, (z, 0), (z, H), mix(a, b, .45 if z % 120 else 1), 1 if z % 120 else 3)
    for z in range(0, H, 24): line(im, (0, z), (W, z), mix(a, b, .45 if z % 120 else 1), 1 if z % 120 else 3)
    return im
def pap(im, u=0.0, k=0, tr=True, y=830): im[:] = _pap(k); layer(im, .45, lambda v: traco(v, -10, W + 10, y, 60, u, mix(PAPS[k][1], VERM, .6), 6)) if tr else None
NOI = [((40, 6, 30), (150, 26, 62)), ((10, 14, 48), (40, 60, 150)), ((26, 10, 58), (120, 44, 150)), ((4, 32, 42), (10, 112, 116)), ((56, 22, 14), (206, 96, 40))]
@lru_cache(6)
def _noi(k):
    a, b = NOI[k]; im = np.ascontiguousarray(np.array(grad(a, mix(a, b, .7))))
    for j, y in enumerate(range(20, H, 38)):
        r = 15 * (y / H) ** 1.5
        if r > 1: [circ(im, (x + 22 * (j % 2), y), r, mix(a, b, .62 + .3 * y / H)) for x in range(0, W + 40, 44)]
    return cv2.addWeighted(im, .8, np.ascontiguousarray(np.array(grad(a, mix(a, b, .7)))), .2, 0)
def noitep(im, u=0.0, k=0): im[:] = _noi(k)
_PX, _PY = (0, .18, .24, .30, .38, .42, .47, .53, .58, .68, .76, .84, 1), (0, 0, .13, 0, 0, -.14, 1, -.42, 0, 0, .22, 0, 0)
def pqrst(f): return float(np.interp(f, _PX, _PY))
def traco(im, x0, x1, y, amp, t, c=VERM, th=8, per=300, vivo=1.0):
    X = np.arange(x0, x1, 5); f = ((X - x0) / per - t * .8) % 1; pline(im, list(zip(X, y - amp * vivo * np.interp(f, _PX, _PY))), c, th)
def beat(t):
    p = (t * 1.2) % 1; return math.exp(-p / .09) + (.65 * math.exp(-(p - .24) / .09) if p > .24 else 0)
def pico(im, x, y, w, h, c, th=9, q=1.0): n = max(2, int(60 * q)); pline(im, [(x - w / 2 + w * k / 60, y - h * pqrst(k / 60)) for k in range(n)], c, th)
def monitp(im, x, y, w, h, n=0, u=9.0, t=0.0, num=True):
    """monitor de hospital: seis batimentos, n acesos"""
    rrect(im, x - w / 2 - 26, y - h / 2 - 26, x + w / 2 + 26, y + h / 2 + 46, 34, (214, 220, 230)); rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 16, (8, 24, 34)); [line(im, (x - w / 2 + w * j / 12, y - h / 2 + 4), (x - w / 2 + w * j / 12, y + h / 2 - 4), (14, 48, 56), 2) for j in range(1, 12)]; [line(im, (x - w / 2 + 4, y - h / 2 + h * j / 4), (x + w / 2 - 4, y - h / 2 + h * j / 4), (14, 48, 56), 2) for j in range(1, 4)]
    cw = (w - 30) / 6; b = y + h * .12
    for k in range(6):
        X = x - w / 2 + 15 + cw * (k + .5); on = k < n; q = eo(ramp(u, .4, .7)) if k == n - 1 else 1
        pico(im, X, b, cw, h * .12, (40, 84, 88), 5); (pico(im, X, b, cw, h * .42, PCOL[k], 10, q) if on and q > .04 else None)
        if num: circ(im, (X, y + h * .37), h * .085, PCOL[k] if on else (26, 60, 68)); T(im, str(k + 1), X, y + h * .37, int(h * .11), INK if on else (90, 130, 134), 'anton')
    [circ(im, (x - w / 2 + 40 + 44 * j, y + h / 2 + 22), 10, (VERDE, YELLOW, VERM)[j]) for j in range(3)]
# ---------- o coração ----------
PH = {'pe': ((-104, 60), (104, 60)), 'vit': ((-118, -150), (118, -150)), 'fala': ((-104, 60), (136, -40)), 'cint': ((-62, 48), (62, 48)), 'boxe': ((-40, 66), (74, 34)), 'olha': ((-104, 60), (54, -86)), 'cai': ((-150, -30), (150, 20)), 'aponta': ((-104, 60), (160, -84))}
def hrt(im, x, y, s=1.0, mood='riso', t=0.0, pose='pe', c=VERM, cur=0, anda=0.0, luva=False, sombra=True, inc=0.0):
    """coração com rosto (pés em y + 175 s)"""
    b = 1 + .075 * beat(t); dk = mix(c, INK, .42); R_ = lambda p: xf([p], x, y, s, inc)[0]
    if sombra: layer(im, .22, lambda v: ell(v, (x, y + 176 * s), 110 * s, 15 * s, INK))
    for e in (-1, 1): a = 24 * math.sin(t * 7 + (e > 0) * math.pi) * anda; pline(im, [R_((e * 34, 66)), R_((e * 38 + a * .4, 118)), R_((e * 40 + a, 164))], dk, 17 * s); ell(im, R_((e * 40 + a + 12, 168)), 29 * s, 13 * s, INK, inc)
    def arm(k): e = (-1, 1)[k]; h = PH[pose][k]; h = (h[0], h[1] + 7 * math.sin(t * 4 + k)); m = ((e * 92 + h[0]) / 2 + e * 24, (4 + h[1]) / 2 + 18); pline(im, [R_((e * 82, 0)), R_(m), R_(h)], dk, 17 * s); circ(im, R_(h), (30 if luva else 17) * s, (250, 190, 60) if luva else WHITE); (circ(im, R_((h[0], h[1])), 30 * s, INK, 4 * s) if luva else None)
    arm(0); (arm(1) if pose != 'boxe' else None); K = 6.7 * s * b; P0 = [xf([(px - x, py - y)], x, y, 1, inc)[0] for px, py in _cp(x, y, K)]; poly(im, P0, c); poly(im, P0, mix(c, INK, .35), 6 * s); pline(im, [R_((-72, -34)), R_((-62, -62)), R_((-40, -74))], mix(c, WHITE, .65), 13 * s)
    if pose == 'boxe': arm(1)
    bl = t % 3.4 < .12
    for e in (-1, 1):
        q = (e * 30, -16)
        if bl or mood == 'dorme': pline(im, [R_((q[0] - 13, q[1])), R_((q[0], q[1] + 6)), R_((q[0] + 13, q[1]))], INK, 6 * s)
        else: ell(im, R_(q), 17 * s, (24 if mood == 'medo' else 21) * s, WHITE, inc); circ(im, R_((q[0] + 3 + 3 * math.sin(t * .9), q[1] + 2)), (7 if mood == 'medo' else 9.5) * s, INK)
        z = {'raiva': -e * 9, 'medo': e * 8, 'triste': e * 9, 'forte': -e * 6}.get(mood); (line(im, R_((q[0] - 17, q[1] - 32 - z * (1 if e < 0 else 1))), R_((q[0] + 17, q[1] - 32 + z)), INK, 7 * s) if z is not None else None)
        if mood == 'riso': circ(im, R_((e * 56, 8)), 11 * s, mix(c, WHITE, .4))
    if mood in ('riso', 'fala'): h_ = 22 if mood == 'riso' else 8 + 16 * abs(math.sin(t * 8)); poly(im, [R_((24 * math.cos(a), 18 + h_ * math.sin(a))) for a in np.linspace(0, math.pi, 14)], (90, 10, 26))
    elif mood == 'medo': ell(im, R_((0, 30)), 11 * s, 14 * s, (90, 10, 26))
    elif mood in ('triste', 'raiva'): pline(im, [R_((20 * math.cos(a), 38 - 14 * math.sin(a))) for a in np.linspace(0, math.pi, 12)], INK, 7 * s)
    else: pline(im, [R_((-18, 26)), R_((0, 32)), R_((20, 22))], INK, 7 * s)
    for j in range(cur): X, Y = ((52, -58), (-58, 30), (34, 58))[j]; [line(im, R_((X - 22, Y - 12 * e)), R_((X + 22, Y + 12 * e)), (250, 224, 186), 15 * s) for e in (-1, 1)]
def coram(im, x, y, r, t=0.0, c=VERM, brilho=True):
    """coração simples que bate"""
    if brilho: layer(im, .20, lambda v: circ(v, (x, y), r * (1.35 + .2 * beat(t)), mix(c, WHITE, .5)))
    k = r / 17 * (1 + .09 * beat(t)); poly(im, _cp(x, y, k), c); arc(im, (x - 7.5 * k, y - 6 * k), 4.4 * k, 4.2 * k, 180, 275, mix(c, WHITE, .7), r * .09)
# ---------- micróbios ----------
def vir(im, x, y, s=1.0, c=(120, 200, 90), t=0.0, cara=True):
    a0 = t * .5; r = 62 * s
    for a in np.linspace(0, 2 * math.pi, 13)[:-1]: ux, uy = math.cos(a + a0), math.sin(a + a0); line(im, (x + ux * r * .9, y + uy * r * .9), (x + ux * r * 1.42, y + uy * r * 1.42), mix(c, INK, .3), 9 * s); circ(im, (x + ux * r * 1.48, y + uy * r * 1.48), 12 * s, mix(c, INK, .2))
    circ(im, (x, y), r, c); circ(im, (x - 20 * s, y - 24 * s), 14 * s, mix(c, WHITE, .5))
    if cara: _car(im, x, y, s)
def _car(im, x, y, s): [(circ(im, (x + e * 20 * s, y - 4 * s), 13 * s, WHITE), circ(im, (x + e * 20 * s + 2 * s, y - 2 * s), 6.5 * s, INK), line(im, (x + e * 34 * s, y - 27 * s), (x + e * 7 * s, y - 17 * s), INK, 6 * s)) for e in (-1, 1)]; pline(im, [(x - 17 * s, y + 25 * s), (x, y + 31 * s), (x + 17 * s, y + 25 * s)], INK, 6 * s)
def bac(im, x, y, s=1.0, c=(240, 150, 60), t=0.0, a=-18, cara=True):
    f = lambda p: xf([p], x, y, s, a)[0]; [pline(im, [f((-92 - 16 * j, dy + 10 * math.sin(t * 6 + j * .9 + dy))) for j in range(7)], mix(c, INK, .3), 6 * s) for dy in (-18, 18)]; line(im, f((-56, 0)), f((56, 0)), mix(c, INK, .35), 104 * s); line(im, f((-56, 0)), f((56, 0)), c, 92 * s); [circ(im, f(p), 8 * s, mix(c, WHITE, .4)) for p in ((-66, -14), (-44, 22), (62, 20))]
    if cara: _car(im, *f((8, 0)), s)
# ---------- etiquetas, papéis e coisas ----------
def etq(im, tx, x, y, size=64, c=WHITE, a=0.0, q=1.0, tc=INK, fita=True, maxw=None):
    """etiqueta colada (girada em a graus)"""
    if q <= .02: return
    fo = font('anton', size); w = min(maxw or 9999, fo.getlength(tx)) + size * .9; h = size * 1.5; z = lerp(1.35, 1, back(q)); f = lambda p: xf(p, x, y, z, a); B = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    def g(v):
        poly(v, [(px + 7, py + 9) for px, py in f(B)], (60, 40, 50)); poly(v, f(B), c); poly(v, f([(-w / 2, -h / 2), (-w / 2 + size * .16, -h / 2), (-w / 2 + size * .16, h / 2), (-w / 2, h / 2)]), mix(c, INK, .35))
        spr = txt(tx, 'anton', size, tc)
        if maxw and spr.shape[1] > maxw: spr = cv2.resize(spr, None, fx=maxw / spr.shape[1], fy=maxw / spr.shape[1], interpolation=cv2.INTER_AREA)
        if abs(a) > .3 or abs(z - 1) > .01: hh, ww = spr.shape[:2]; d = int(math.hypot(ww, hh) * z) + 6; M = cv2.getRotationMatrix2D((ww / 2, hh / 2), -a, z); M[0, 2] += d / 2 - ww / 2; M[1, 2] += d / 2 - hh / 2; spr = cv2.warpAffine(spr, M, (d, d), flags=cv2.INTER_LINEAR, borderValue=tc + (0,))
        blit(v, spr, x, y)
    layer(im, min(1, q * 1.3), g)
def xis(im, x, y, r, q=1.0, c=VERM, th=20):
    if q > .03: line(im, (x - r, y - r), (x - r + 2 * r * min(1, q * 2), y - r + 2 * r * min(1, q * 2)), c, th)
    if q > .5: line(im, (x + r, y - r), (x + r - 2 * r * (q * 2 - 1), y - r + 2 * r * (q * 2 - 1)), c, th)
def vaz(im, x0, y0, x1, y1, c=(120, 90, 110), al=.35): layer(im, al, lambda v: rrect(v, x0, y0, x1, y1, 26, c, 5))
def punho(im, x, y, s=1.0, t=0.0, q=1.0, sk=SKINS[1], sk2=SKINS[0]):
    """antebraço com a palma aberta e dois dedos da outra mão no pulso"""
    f = lambda a, b: (x + a * s, y + b * s); dk = mix(sk, INK, .22); d2 = mix(sk2, INK, .25)
    line(im, f(-640, 60), f(60, 30), dk, 150 * s); line(im, f(-640, 54), f(60, 24), sk, 138 * s); rrect(im, *f(-760, -50), *f(-430, 160), 30 * s, TEAL); rrect(im, *f(-470, -62), *f(-420, 172), 16 * s, mix(TEAL, WHITE, .3))
    for (a, b), (c, d), w in (((230, -34), (398, -70), 40), ((246, 10), (432, -4), 42), ((240, 54), (414, 66), 40), ((216, 92), (356, 122), 34), ((120, -40), (212, -140), 42)): line(im, f(a - 40, b), f(c, d), dk, (w + 10) * s); line(im, f(a - 40, b), f(c, d), sk, w * s)
    ell(im, f(150, 26), 122 * s, 94 * s, sk); pline(im, [f(70, -40), f(110, 10), f(100, 84)], dk, 6 * s); [line(im, f(20, -36 + 8 * k), f(26, 84 - 4 * k), mix(sk, dk, .6), 4 * s) for k in range(2)]
    b = beat(t); [layer(im, clamp(.75 - z) * q, lambda v, z=z: arc(v, f(-20, 20), (60 + 190 * z) * s, (60 + 190 * z) * s, 0, 360, VERM, 12 * s)) for z in ((t * 1.2) % 1, (t * 1.2 + .5) % 1)]
    h = -260 * (1 - q); [(line(im, f(a - 60, -330 + h), f(a, -26 + h + 5 * b), d2, 60 * s), line(im, f(a - 60, -330 + h), f(a, -26 + h + 5 * b), sk2, 50 * s), ell(im, f(a + 1, -28 + h + 5 * b), 15 * s, 20 * s, mix(sk2, WHITE, .45))) for a in (-54, 6)]; ell(im, f(-90, -352 + h), 104 * s, 76 * s, sk2, -10); line(im, f(-130, -380 + h), f(-300, -640 + h), sk2, 118 * s); line(im, f(-190, -470 + h), f(-300, -640 + h), AZUL, 150 * s)
def k7(im, x, y, s=1.0, t=0.0, tx='O PULSO', c=VERM, sub='1989 · lado A'):
    rrect(im, x - 260 * s, y - 165 * s, x + 260 * s, y + 165 * s, 24 * s, (34, 32, 46)); rrect(im, x - 226 * s, y - 138 * s, x + 226 * s, y + 70 * s, 14 * s, CREME); rrect(im, x - 226 * s, y - 138 * s, x + 226 * s, y - 66 * s, 14 * s, c); T(im, tx, x, y - 102 * s, int(56 * s), WHITE, 'anton', maxw=int(420 * s)); T(im, sub, x, y - 42 * s, int(27 * s), INK, 'bold'); rrect(im, x - 150 * s, y - 20 * s, x + 150 * s, y + 56 * s, 38 * s, (34, 32, 46))
    for e in (-1, 1): circ(im, (x + e * 100 * s, y + 18 * s), 30 * s, WHITE); [line(im, (x + e * 100 * s + 14 * s * math.cos(a + t * 3), y + 18 * s + 14 * s * math.sin(a + t * 3)), (x + e * 100 * s + 28 * s * math.cos(a + t * 3), y + 18 * s + 28 * s * math.sin(a + t * 3)), INK, 7 * s) for a in np.linspace(0, 6.283, 7)[:-1]]
    poly(im, [(x - 150 * s, y + 165 * s), (x - 120 * s, y + 92 * s), (x + 120 * s, y + 92 * s), (x + 150 * s, y + 165 * s)], (58, 56, 74)); [circ(im, (x + a * s, y + 134 * s), 9 * s, INK) for a in (-70, 70)]
def bulap(im, x, y0, w, h, q=1.0, tit='BULA'):
    """papel comprido que desenrola (q)"""
    y1 = y0 + h * q; rrect(im, x - w / 2 + 8, y0 + 10, x + w / 2 + 8, y1 + 10, 4, (120, 100, 110)); rrect(im, x - w / 2, y0, x + w / 2, y1, 4, WHITE); T(im, tit, x, y0 + 40, 44, VERM, 'anton') if q > .15 else None; [line(im, (x - w / 2 + 26, y), (x + w / 2 - 26 - (60 if j % 3 == 2 else 0), y), (188, 194, 210), 8) for j, y in enumerate(range(int(y0 + 84), int(y1 - 16), 30))]; ell(im, (x, y1), w / 2 + 6, 13, (222, 226, 236))
def leitop(im, x, y, s=1.0, t=0.0, quem='gente', mood='triste', q=1.0):
    """cama de hospital vista de lado (rodas em y); quem: gente ou cidade"""
    M = (176, 188, 204); [(line(im, (x + e * 330 * s, y - 24 * s), (x + e * 330 * s, y - 170 * s), M, 16 * s), circ(im, (x + e * 330 * s, y - 20 * s), 22 * s, INK), circ(im, (x + e * 330 * s, y - 20 * s), 9 * s, M)) for e in (-1, 1)]; rrect(im, x - 400 * s, y - 196 * s, x + 400 * s, y - 160 * s, 12 * s, M); rrect(im, x - 420 * s, y - 400 * s, x - 392 * s, y - 150 * s, 12 * s, M); rrect(im, x + 392 * s, y - 320 * s, x + 420 * s, y - 150 * s, 12 * s, M); rrect(im, x - 390 * s, y - 244 * s, x + 390 * s, y - 190 * s, 22 * s, WHITE)
    b = 7 * math.sin(t * 1.9) * s; ell(im, (x - 292 * s, y - 274 * s), 100 * s, 44 * s, (222, 234, 250), -8)
    if quem == 'gente':
        hx, hy = x - 280 * s, y - 318 * s; circ(im, (hx, hy), 58 * s, SKINS[1]); poly(im, [(hx + 60 * s * math.cos(a), hy - 6 * s + 60 * s * math.sin(a)) for a in np.linspace(math.pi * .8, math.pi * 1.75, 18)], (56, 36, 34)); [(circ(im, (hx + (16 + e * 17) * s, hy - 2 * s), 5.5 * s, INK) if mood != 'dorme' else line(im, (hx + (7 + e * 17) * s, hy), (hx + (25 + e * 17) * s, hy), INK, 5 * s)) for e in (-1, 1)]; arc(im, (hx + 18 * s, hy + (34 if mood == 'triste' else 18) * s), 15 * s, 9 * s, *((200, 340) if mood == 'triste' else (20, 160)), INK, 5 * s); line(im, (hx - 6 * s, hy - 34 * s), (hx + 44 * s, hy - 26 * s), WHITE, 17 * s)
        top = [(x + (-230 + 610 * z) * s, y - (244 + 86 * math.sin(math.pi * min(1, z * 1.25)) ** .6 * (1 if z < .8 else 1 - (z - .8) * 3)) * s - b * math.sin(math.pi * z)) for z in np.linspace(0, 1, 28)]
    else:
        for j, (dx, w, hh, c) in enumerate(((-300, 84, 150, (232, 120, 70)), (-212, 70, 210, (70, 130, 200)), (-136, 92, 170, (240, 190, 80)), (-46, 66, 236, (150, 100, 190)), (24, 90, 150, (80, 170, 140)), (112, 74, 196, (220, 90, 110)), (196, 88, 140, (100, 140, 210)))):
            X = x + dx * s; yy = y - 250 * s; rrect(im, X, yy - hh * s - b, X + w * s, yy + 30 * s, 5 * s, c); [rrect(im, X + (12 + 28 * i) * s, yy - (hh - 18 - 34 * k) * s - b, X + (28 + 28 * i) * s, yy - (hh - 38 - 34 * k) * s - b, 2, (255, 240, 170) if (i * 3 + k * 5 + j) % 4 else mix(c, INK, .4)) for i in range(int((w - 10) // 28)) for k in range(int(hh // 38))]
        X, Y = x - 91 * s, y - 392 * s - b; [circ(im, (X + e * 20 * s, Y), 11 * s, WHITE) for e in (-1, 1)]; [circ(im, (X + e * 20 * s + 2, Y + 2), 5 * s, INK) for e in (-1, 1)]; arc(im, (X, Y + 34 * s), 16 * s, 9 * s, 200, 340, INK, 6 * s); top = [(x + (-190 + 570 * z) * s, y - (238 + 62 * math.sin(math.pi * z) ** .5) * s - b * math.sin(math.pi * z)) for z in np.linspace(0, 1, 28)]
    poly(im, top + [(x + 384 * s, y - 206 * s), (top[0][0], y - 206 * s)], (120, 196, 206)); pline(im, top, (84, 160, 176), 8 * s); [circ(im, (x + (-150 + 100 * k) * s, y - (262 + 10 * (k % 2)) * s), 10 * s, (170, 226, 230)) for k in range(5)]
def seringa(im, x, y, s=1.0, a=-35, n=.6, c=(110, 210, 230)): f = lambda *p: xf(list(p), x, y, s, a); line(im, *f((0, 120), (0, 226)), SILVER, 7 * s); poly(im, f((-34, -110), (34, -110), (34, 110), (-34, 110)), (236, 244, 252)); poly(im, f((-28, 104 - 200 * n), (28, 104 - 200 * n), (28, 104), (-28, 104)), c); poly(im, f((-34, -110), (34, -110), (34, 110), (-34, 110)), (90, 110, 140), 6 * s); [line(im, *f((6, -80 + 36 * k), (32, -80 + 36 * k)), (90, 110, 140), 5 * s) for k in range(5)]; poly(im, f((-14, 110), (14, 110), (8, 134), (-8, 134)), (90, 110, 140)); line(im, *f((0, 100 - 200 * n), (0, -170)), (90, 110, 140), 13 * s); line(im, *f((-42, -172), (42, -172)), (90, 110, 140), 17 * s); line(im, *f((-58, -110), (58, -110)), (90, 110, 140), 14 * s)
def gotav(im, x, y, s=1.0, c=(120, 200, 240), cara=True): poly(im, [(x, y - 110 * s)] + [(x + 62 * s * math.cos(a), y + 62 * s * math.sin(a)) for a in np.linspace(-.5, math.pi + .5, 26)], c); circ(im, (x - 24 * s, y + 4 * s), 13 * s, WHITE); [circ(im, (x + e * 18 * s + 6 * s, y - 2 * s), 6 * s, INK) for e in (-1, 1)] if cara else None; arc(im, (x + 6 * s, y + 16 * s), 16 * s, 11 * s, 10, 170, INK, 5 * s) if cara else None
def bombo(im, x, y, s=1.0, hit=0.0, c=AZUL):
    [line(im, (x + e * 150 * s, y + 60 * s), (x + e * 210 * s, y + 190 * s), SILVER, 14 * s) for e in (-1, 1)]; circ(im, (x, y), 200 * s, c); circ(im, (x, y), (172 + 6 * hit) * s, mix(CREME, YELLOW, .5 * hit)); circ(im, (x, y), 186 * s, SILVER, 12 * s); [circ(im, (x + 196 * s * math.cos(a), y + 196 * s * math.sin(a)), 12 * s, SILVER) for a in np.linspace(.3, 6.58, 9)[:-1]]; poly(im, _cp(x, y + 4 * s, (5.4 + 1.3 * hit) * s), VERM)
    if hit > .05: [layer(im, .5 * hit, lambda v, j=j: circ(v, (x, y), (225 + 30 * j) * s, YELLOW, 7 * s)) for j in range(3)]
def ondav(im, x0, x1, y, amp, t, c=CYAN, n=44, on=1.0):
    d = (x1 - x0) / n; [rrect(im, x0 + k * d + d * .2, y - h, x0 + k * d + d * .8, y + h, d * .3, c) for k in range(n) for h in [6 + amp * on * abs(math.sin(k * .7 + t * 5) * math.sin(k * .23 - t * 3.1)) * math.sin(math.pi * (k + .5) / n)]]
def microsc(im, x, y, s=1.0): rrect(im, x - 130 * s, y - 26 * s, x + 130 * s, y, 12 * s, (60, 70, 110)); arc(im, (x - 10 * s, y - 150 * s), 116 * s, 124 * s, -60, 80, (60, 70, 110), 32 * s); rrect(im, x - 90 * s, y - 96 * s, x + 60 * s, y - 76 * s, 6 * s, (60, 70, 110)); f = lambda *p: xf(list(p), x - 20 * s, y - 220 * s, s, 18); poly(im, f((-32, -110), (32, -110), (32, 70), (-32, 70)), (210, 220, 236)); poly(im, f((-22, -160), (22, -160), (22, -110), (-22, -110)), INK); poly(im, f((-20, 70), (20, 70), (14, 112), (-14, 112)), (120, 130, 160))
def cadeadop(im, x, y, s=1.0, c=YELLOW): arc(im, (x, y - 40 * s), 52 * s, 62 * s, 180, 360, SILVER, 22 * s); rrect(im, x - 84 * s, y - 44 * s, x + 84 * s, y + 90 * s, 20 * s, c); circ(im, (x, y + 10 * s), 17 * s, INK); rrect(im, x - 8 * s, y + 10 * s, x + 8 * s, y + 52 * s, 4, INK)
def sufx(im, a, b, x, y, size, q, ca=WHITE, cb=YELLOW, u=9.0, fundo=(24, 16, 44)):
    """palavra com o fim em destaque: a + b"""
    if q <= .02: return
    fo = font('anton', size); wa, wb = fo.getlength(a), fo.getlength(b); w = wa + wb; x0 = x - w / 2
    def g(v): rrect(v, x0 - 34, y - size * .78, x0 + w + 34, y + size * .78, 18, fundo); rrect(v, x0 + wa - 6, y - size * .66, x0 + w + 14, y + size * .66, 12, cb); T(v, a, x0 - 4, y, size, ca, 'anton', 1, 'lc'); T(v, b, x0 + wa, y, size, INK, 'anton', 1, 'lc')
    layer(im, q, g)
def musicosp(im, y, t, n=8, x0=230, x1=1690, s=.92):
    """palco cheio: n músicos inventados, sem retratar ninguém"""
    cs = [(226, 170, 60), (190, 54, 54), (80, 150, 210), (240, 240, 240), (90, 180, 130), (190, 110, 200), (240, 130, 60), (60, 70, 120)]; ins = ['guitarra', 'voz', 'voz', 'baixo', 'voz', 'voz', 'voz', 'guitarra']
    for k in range(n): _E.musicor(im, lerp(x0, x1, k / max(1, n - 1)), y + (18 if k % 2 else 0), s, t, ins[k], cs[k], SKINS[(1, 3, 1, 4, 3, 1, 3, 1)[k]], k)
@lru_cache(3)
def _palcp(k):
    im = _noi(k).copy(); lay = im.copy(); [poly(lay, [(x, -10), (x + 50, -10), (x + d + 190, 800), (x + d - 190, 800)], c) for x, d, c in ((250, 200, YELLOW), (760, -120, (255, 120, 160)), (1110, 140, CYAN), (1620, -220, YELLOW))]; im = cv2.addWeighted(lay, .24, im, .76, 0); poly(im, [(0, 790), (W, 790), (W, H), (0, H)], (30, 14, 36)); bgfill(im, (250, 190, 70), 790, 799); [(rrect(im, x - 70, 560, x + 70, 790, 12, (26, 22, 34)), circ(im, (x, 720), 52, (60, 56, 76)), circ(im, (x, 720), 24, (20, 18, 28)), circ(im, (x, 620), 32, (60, 56, 76))) for x in (90, 1830)]; return im
def palcop(im, u=0.0, k=0): im[:] = _palcp(k)
