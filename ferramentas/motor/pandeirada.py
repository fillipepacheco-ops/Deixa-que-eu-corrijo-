# Desenhos de "Jack Soul Brasileiro" (Lenine, PAS 2): pandeiro, rádio, estúdio e cartaz pop. Fundos: raios (cartaz com raios que giram, 6 cores), estud (estúdio de gravação), audit (auditório de rádio dos anos 50), cine (cinema com faroeste).
# pandg (pandeiro visto de cima, com seis platinelas que acendem), seisd (progresso), pand (pandeiro com rosto, braços e pernas: 6 humores, 7 poses), sapo, ema, banan e chicl (banana e chiclete com rosto), cartol (cartola com estrelas), tambz (tamborim), sampl (sampler com botões), compu (computador com onda), boom (aparelho de som),
# mic50 (microfone antigo), camada (etiqueta que se abre em sentidos), passos16 (ritmo em 16 passos com notas), globoz. Gente nova no GM: lena, pub1 a pub5, prod. Uso: from base import *; from pandeirada import *. Servem para canções, homenagens, cultura pop, globalização e intertextualidade.
from base import *
import engine as _E
from defunto import gm, GM, balao, risca
from farinhada import palha, gch, halo_, trio_
CREME, MAD, MADE, PELE_, OUROZ, ROSA_, NOITEZ = (254, 244, 222), (206, 130, 66), (150, 86, 44), (252, 236, 204), (240, 190, 70), (255, 110, 160), (24, 16, 52)
GM.update({
 'lena': dict(sk=(206, 152, 116), c=(40, 46, 78), pc=(34, 34, 54), hc=(70, 46, 36), longo=1, mod=1),
 'prod': dict(sk=(232, 188, 152), c=(70, 170, 160), pc=(50, 54, 84), hc=(54, 40, 36), ocl=1, mod=1),
 'pub1': dict(sk=(120, 78, 54), c=(255, 138, 72), pc=(54, 60, 100), hc=(26, 20, 22), afro=1, mod=1), 'pub2': dict(sk=(228, 180, 146), c=(84, 200, 140), pc=(84, 200, 140), hc=(150, 84, 44), saia=1, longo=1), 'pub3': dict(sk=(92, 58, 42), c=(250, 206, 80), pc=(250, 206, 80), hc=(26, 20, 22), saia=1, cq=1, col=1),
 'pub4': dict(sk=(190, 136, 98), c=(120, 120, 220), pc=(60, 60, 84), hc=(40, 30, 32), mod=1), 'pub5': dict(sk=(150, 100, 72), c=(230, 80, 110), pc=(70, 66, 90), hc=(200, 196, 200), big=1)})
def placa(im, s, x, y, size, c, u, at, maxw=1500, fundo=NOITEZ):
    q = P(u, at, .35)
    if q <= 0: return
    w = min(maxw, font('anton', size).getlength(s)); h = size * .74; layer(im, q * .9, lambda v: rrect(v, x - w / 2 - 34, y - h, x + w / 2 + 34, y + h, 18, fundo)); pop(im, s, x, y, size, c, u, at, maxw=maxw)
# ---------- fundos ----------
RA = (((44, 24, 104), (72, 42, 150)), ((120, 48, 20), (168, 76, 30)), ((12, 74, 66), (20, 108, 92)), ((110, 20, 70), (154, 36, 100)), ((14, 62, 110), (24, 92, 150)), ((60, 30, 120), (96, 54, 170)))
@lru_cache(1)
def _ang(): yy, xx = np.mgrid[0:H:3, 0:W:3]; d = np.hypot(xx - 960, yy - 470); return np.arctan2(yy - 470, xx - 960), (1.06 - .5 * np.clip(d / 1150, 0, 1) ** 1.5)[..., None].astype(np.float32)
def raios(im, k=0, u=0.0):
    a, v = _ang(); z = np.clip(np.sin((a + u * .05) * 12) * 9 + .5, 0, 1)[..., None]; c1, c2 = np.array(RA[k][0], np.float32), np.array(RA[k][1], np.float32); im[:] = cv2.resize(np.clip((c1 * (1 - z) + c2 * z) * v, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
@lru_cache(1)
def _est():
    im = np.ascontiguousarray(np.array(grad((50, 44, 84), (34, 28, 62))))
    for j in range(8):
        for i in range(18): x, y = i * 110 - 20, j * 92; poly(im, [(x + 6, y + 6), (x + 104, y + 6), (x + 55, y + 46)], (64, 56, 104)); poly(im, [(x + 6, y + 6), (x + 55, y + 46), (x + 6, y + 86)], (44, 38, 76)); poly(im, [(x + 104, y + 6), (x + 55, y + 46), (x + 104, y + 86)], (54, 48, 90)); poly(im, [(x + 6, y + 86), (x + 104, y + 86), (x + 55, y + 46)], (38, 32, 66))
    bgfill(im, (70, 44, 52), 770); [line(im, (0, y), (W, y), (56, 34, 42), 4) for y in (830, 900, 980)]; return im
def estud(im, u=0.0, mesa=True):
    im[:] = _est()
    if mesa:
        poly(im, [(360, 740), (1560, 740), (1680, 880), (240, 880)], (40, 42, 58)); poly(im, [(360, 740), (1560, 740), (1572, 754), (348, 754)], (90, 94, 118))
        for k in range(20): x = 400 + k * 58; line(im, (x - (20 - k) * .4, 768), (x - (20 - k) * 1.2 + 4, 860), (20, 20, 30), 7); y = 800 + 34 * math.sin(u * 1.6 + k * 1.3); rrect(im, x - 17, y - 8, x + 15, y + 8, 3, PCOL[k % 6]); circ(im, (x, 764), 6, GREEN if math.sin(u * 7 + k * 2) > 0 else (60, 70, 70))
@lru_cache(1)
def _aud():
    im = np.ascontiguousarray(np.array(grad((120, 28, 44), (70, 14, 30))))
    for x in range(0, W, 84): poly(im, [(x, 0), (x + 44, 0), (x + 54, 800), (x - 8, 800)], (146, 38, 54)); line(im, (x + 62, 0), (x + 66, 800), (64, 12, 26), 10)
    [ell(im, (x, 20), 130, 84, (206, 150, 60)) or ell(im, (x, 4), 118, 70, (160, 40, 56)) for x in range(60, W, 240)]; bgfill(im, (110, 66, 40), 790); [line(im, (x, 790), (960 + (x - 960) * 1.5, H), (88, 50, 30), 4) for x in range(-200, 2200, 140)]; return im
def audit(im, u=0.0): im[:] = _aud(); on = u % 1.4 < 1; rrect(im, 1560, 120, 1830, 220, 16, (40, 14, 20)); rrect(im, 1560, 120, 1830, 220, 16, OUROZ, 6); T(im, 'NO AR', 1695, 172, 66, (255, 90, 80) if on else (120, 50, 50), 'anton')
def cine(im, x0, y0, x1, y1, u=0.0):
    """tela de cinema com faroeste: pôr do sol e vaqueiro em silhueta"""
    rrect(im, x0 - 18, y0 - 18, x1 + 18, y1 + 18, 10, (14, 12, 20)); v = im[int(y0):int(y1), int(x0):int(x1)]; h, w = v.shape[:2]; v[:] = cv2.resize(grad((236, 120, 60), (254, 214, 130)), (w, h)); circ(v, (w * .68, h * .5), h * .17, (255, 240, 190)); poly(v, [(0, h), (0, h * .62), (w * .12, h * .62), (w * .16, h * .42), (w * .3, h * .42), (w * .34, h * .64), (w, h * .68), (w, h)], (120, 56, 44)); bgfill(v, (84, 40, 36), int(h * .8)); _E.mandacaru(v, w * .86, h * .9, h / 520, (60, 34, 34))
    X, Y, s = w * .42, h * .93, h / 430; c = (40, 22, 28); line(v, (X - 18 * s, Y - 90 * s), (X - 26 * s, Y), c, 20 * s); line(v, (X + 18 * s, Y - 90 * s), (X + 26 * s, Y), c, 20 * s); rrect(v, X - 36 * s, Y - 190 * s, X + 36 * s, Y - 80 * s, 14 * s, c); [line(v, (X + e * 34 * s, Y - 176 * s), (X + e * 58 * s, Y - 104 * s), c, 15 * s) for e in (-1, 1)]; circ(v, (X, Y - 216 * s), 26 * s, c); ell(v, (X, Y - 232 * s), 62 * s, 10 * s, c); rrect(v, X - 28 * s, Y - 272 * s, X + 28 * s, Y - 230 * s, 10 * s, c); (layer(v, .10, lambda z: bgfill(z, WHITE)) if int(u * 9) % 7 == 0 else None); line(v, (w * .2 + (u * 170) % (w * .6), 0), (w * .2 + (u * 170) % (w * .6), h), (255, 244, 220), 2)
# ---------- pandeiro ----------
def pandg(im, x, y, r, n=6, u=9.0, t=0.0, num=True, face=False, hit=0.0):
    """pandeiro de cima; n platinelas acesas, a última entra com u"""
    r2 = r * (1 + .02 * hit); layer(im, .28, lambda v: circ(v, (x + 8, y + 14), r2 * 1.03, INK)); circ(im, (x, y), r2, MAD); circ(im, (x, y), r2, MADE, max(2, r * .03)); circ(im, (x, y), r2 * .80, MADE); circ(im, (x, y), r2 * .775, PELE_); layer(im, .5, lambda v: circ(v, (x, y), r2 * .5, (244, 214, 160)))
    for k in range(6):
        a = math.radians(-90 + 60 * k); q = eo(ramp(u, .8, .7)) if k == n - 1 else float(k < n); X, Y = x + r2 * .9 * math.cos(a), y + r2 * .9 * math.sin(a); z = r * .15; sh = 3 * math.sin(t * 40 + k) * hit; ell(im, (X, Y), z * 1.5, z * 1.12, (92, 50, 28), -90 + 60 * k + 90)
        if q > .05:
            (layer(im, .35 * q, lambda v: circ(v, (X, Y), z * 1.7, PCOL[k])) if k == n - 1 and n else None); circ(im, (X + sh, Y), z * lerp(.5, 1, q), PCOL[k]); circ(im, (X + sh, Y), z * .62 * lerp(.5, 1, q), mix(PCOL[k], WHITE, .45))
        else: circ(im, (X, Y), z * .9, (126, 116, 128)); circ(im, (X, Y), z * .55, (150, 142, 152))
        if num: T(im, str(k + 1), X, Y, int(z * 1.1), INK, 'anton')
def stopd(num):
    def fn(im, u, w):
        u += .8; c = PCOL[num - 1]; raios(im, num - 1, u); pandg(im, 430, 450, 300 * max(.1, back(ramp(u, .1, .5))), num, u, u, hit=max(0, 1 - abs(u - 1.3) * 2)); rrect(im, 790, 230, 1800, 690, 40, NOITEZ); rrect(im, 790, 230, 1800, 690, 40, c, 8)
        pop(im, f'PLATINELA {num}', 1295, 345, 104, c, u, .4); L = STOPS[num - 1].split(' '); n = len(L); cut = min(range(1, n), key=lambda i: abs(len(' '.join(L[:i])) - len(' '.join(L[i:])))) if len(STOPS[num - 1]) > 17 else 0
        if cut: pop(im, ' '.join(L[:cut]), 1295, 490, 116, WHITE, u, .7, maxw=900); pop(im, ' '.join(L[cut:]), 1295, 615, 116, WHITE, u, .85, maxw=900)
        else: pop(im, STOPS[num - 1], 1295, 550, 150, WHITE, u, .7, maxw=900)
    return fn
PP = {'pe': ((-150, 70), (150, 70)), 'vit': ((-170, -130), (170, -130)), 'fala': ((-150, 70), (190, -50)), 'cint': ((-96, 60), (96, 60)), 'aponta': ((-150, 70), (220, -80)), 'acena': ((-150, 70), (170, -150)), 'toca': ((-150, 40), (60, -10))}
def pand(im, x, y, s=1.0, mood='riso', t=0.0, pose='pe', hat='palha', anda=0.0, inc=0.0):
    """pandeiro com rosto (pés em y; cerca de 400 s de altura)"""
    y -= 190 * s; y += 7 * s * math.sin(t * 5); R_ = lambda p: xf([p], x, y, s, inc + 3 * math.sin(t * 2.5))[0]; dk = (70, 36, 30)
    layer(im, .22, lambda v: ell(v, (x, y + 192 * s), 120 * s, 15 * s, INK))
    for e in (-1, 1): a = 26 * math.sin(t * 7 + (e > 0) * math.pi) * anda; pline(im, [R_((e * 44, 100)), R_((e * 48 + a * .4, 142)), R_((e * 50 + a, 180))], dk, 17 * s); ell(im, R_((e * 50 + a + 12, 184)), 31 * s, 13 * s, INK, inc)
    def arm(k): e = (-1, 1)[k]; h = PP[pose][k]; h = (h[0], h[1] + 8 * math.sin(t * 5 + k) * (pose != 'pe')); pline(im, [R_((e * 108, 10)), R_(((e * 112 + h[0]) / 2 + e * 18, (10 + h[1]) / 2 + 20)), R_(h)], dk, 17 * s); circ(im, R_(h), 18 * s, WHITE)
    arm(0); arm(1); c = R_((0, 0)); circ(im, c, 126 * s, MAD); circ(im, c, 126 * s, MADE, 5 * s)
    for k in range(6): a = math.radians(-60 + 60 * k); p = R_((113 * math.cos(a), 113 * math.sin(a))); circ(im, p, 19 * s, (92, 50, 28)); circ(im, (p[0] + 2 * s * math.sin(t * 30 + k), p[1]), 15 * s, PCOL[k]); circ(im, (p[0] + 2 * s * math.sin(t * 30 + k), p[1]), 8 * s, mix(PCOL[k], WHITE, .5))
    circ(im, c, 97 * s, MADE); circ(im, c, 93 * s, PELE_); bl = t % 3.4 < .12
    for e in (-1, 1):
        q = (e * 32, -18)
        if bl or mood == 'dorme': pline(im, [R_((q[0] - 15, q[1])), R_((q[0], q[1] + 7)), R_((q[0] + 15, q[1]))], INK, 7 * s)
        else: circ(im, R_((q[0] + 3 * math.sin(t * .9), q[1])), (17 if mood == 'medo' else 14) * s, INK); circ(im, R_((q[0] + 5, q[1] - 6)), 5 * s, WHITE)
        z = {'raiva': -e * 9, 'medo': e * 8, 'triste': e * 9}.get(mood); line(im, R_((q[0] - 17, q[1] - 30 - z)), R_((q[0] + 17, q[1] - 30 + z)), INK, 7 * s) if z is not None else None; ell(im, R_((e * 58, 12)), 13 * s, 9 * s, (250, 176, 140)) if mood in ('riso', 'fala') else None
    if mood in ('riso', 'fala'): h_ = 28 if mood == 'riso' else 9 + 20 * abs(math.sin(t * 8)); poly(im, [R_((28 * math.cos(a), 14 + h_ * math.sin(a))) for a in np.linspace(0, math.pi, 14)], (130, 24, 40))
    elif mood == 'neutro': line(im, R_((-16, 30)), R_((16, 30)), INK, 7 * s)
    elif mood == 'medo': ell(im, R_((0, 34)), 13 * s, 16 * s, (130, 24, 40))
    else: pline(im, [R_((22 * math.cos(a), 42 - 15 * math.sin(a))) for a in np.linspace(0, math.pi, 12)], INK, 7 * s)
    if hat == 'palha': palha(im, *R_((0, -94)), s * 1.9, inc)
    elif hat == 'fone': arc(im, c, 128 * s, 128 * s, 200 + inc, 340 + inc, (40, 40, 60), 15 * s); [rrect(im, R_((e * 126, 0))[0] - 20 * s, R_((e * 126, 0))[1] - 40 * s, R_((e * 126, 0))[0] + 20 * s, R_((e * 126, 0))[1] + 40 * s, 14 * s, ROSA_) for e in (-1, 1)]
# ---------- bichos e objetos ----------
def sapo(im, x, y, s=1.0, t=0.0, canta=1.0):
    c = (96, 180, 84); d = mix(c, INK, .28); b = abs(math.sin(t * 3.4)) * canta; layer(im, .22, lambda v: ell(v, (x, y + 2), 150 * s, 15 * s, INK)); [ell(im, (x + e * 112 * s, y - 42 * s), 46 * s, 40 * s, d) for e in (-1, 1)]; [ell(im, (x + e * 124 * s, y - 8 * s), 52 * s, 12 * s, d) for e in (-1, 1)]; ell(im, (x, y - 76 * s), 118 * s, 76 * s, c); ell(im, (x, y - 50 * s), 84 * s, 48 * s, (214, 236, 160)); ell(im, (x, y - 84 * s), (54 + 34 * b) * s, (30 + 26 * b) * s, (240, 248, 196)) if b > .1 else None
    ell(im, (x, y - 138 * s), 96 * s, 54 * s, c); [(circ(im, (x + e * 52 * s, y - 184 * s), 30 * s, c), circ(im, (x + e * 52 * s, y - 186 * s), 21 * s, WHITE), circ(im, (x + e * 50 * s, y - 185 * s), 11 * s, INK)) for e in (-1, 1)]; pline(im, [(x + 66 * s * math.cos(a), y - 134 * s + (24 + 10 * b) * s * math.sin(a)) for a in np.linspace(.2, math.pi - .2, 14)], d, 8 * s); [ell(im, (x + e * 40 * s, y - 6 * s), 26 * s, 10 * s, c) for e in (-1, 1)]
def ema(im, x, y, s=1.0, t=0.0, d=1):
    c, k = (150, 128, 112), (96, 80, 72); w = 8 * math.sin(t * 2.4); layer(im, .22, lambda v: ell(v, (x, y + 2), 130 * s, 14 * s, INK)); [pline(im, [(x + e * 22 * s, y - 150 * s), (x + (e * 26 - 10 * d) * s, y - 76 * s), (x + e * 24 * s, y)], (206, 170, 110), 11 * s) or line(im, (x + e * 24 * s, y), (x + (e * 24 + 30 * d) * s, y + 2), (206, 170, 110), 10 * s) for e in (-1, 1)]; ell(im, (x, y - 206 * s), 124 * s, 80 * s, c, -6 * d); [ell(im, (x - d * (30 + 24 * j) * s, y - (176 + 20 * (j % 2)) * s), 60 * s, 24 * s, k if j % 2 else mix(c, WHITE, .2), 24 * d) for j in range(4)]
    hx, hy = x + d * (150 + w * .4) * s, y - (420 + w) * s; pline(im, [(x + d * 92 * s, y - 230 * s), (x + d * 150 * s, y - 300 * s), (x + d * 138 * s, y - 370 * s), (hx, hy)], c, 24 * s); ell(im, (hx + d * 8 * s, hy), 34 * s, 26 * s, c); o = (6 + 9 * abs(math.sin(t * 4))) * s; poly(im, [(hx + d * 34 * s, hy - 8 * s), (hx + d * 86 * s, hy - 2 * s), (hx + d * 34 * s, hy + 5 * s)], (236, 190, 90)); poly(im, [(hx + d * 32 * s, hy + 4 * s + o * .4), (hx + d * 76 * s, hy + 4 * s + o), (hx + d * 30 * s, hy + 14 * s + o * .4)], (206, 156, 70)); circ(im, (hx + d * 14 * s, hy - 6 * s), 8 * s, WHITE); circ(im, (hx + d * 16 * s, hy - 6 * s), 4.5 * s, INK)
def _face(im, R_, s, t, mood='riso'):
    for e in (-1, 1): circ(im, R_((e * 20, -12)), 10 * s, INK) if t % 3.1 > .12 else line(im, R_((e * 20 - 10, -12)), R_((e * 20 + 10, -12)), INK, 5 * s); circ(im, R_((e * 20 + 3, -16)), 3.5 * s, WHITE) if t % 3.1 > .12 else None
    poly(im, [R_((18 * math.cos(a), 8 + 16 * math.sin(a))) for a in np.linspace(0, math.pi, 12)], (130, 24, 40)) if mood == 'riso' else line(im, R_((-14, 16)), R_((14, 16)), INK, 5 * s)
def banan(im, x, y, s=1.0, t=0.0, d=1, mao_=None):
    """banana com rosto (pés em y)"""
    y -= 180 * s; y += 5 * s * math.sin(t * 4); R_ = lambda p: (x + p[0] * d * s, y + p[1] * s); dk = (90, 60, 30); [pline(im, [R_((e * 24, 100)), R_((e * 28, 172))], dk, 13 * s) or ell(im, R_((e * 28 + 9, 176)), 24 * s, 10 * s, INK) for e in (-1, 1)]
    h = mao_ or (118, 20 + 8 * math.sin(t * 4)); pline(im, [R_((52, 10)), R_((86, 44)), R_(h)], dk, 13 * s); pline(im, [R_((-50, 20)), R_((-92, 50)), R_((-100, 92))], dk, 13 * s); [circ(im, R_(p), 14 * s, WHITE) for p in (h, (-100, 92))]
    o = [(34 * math.sin(z * 1.5) - 64 + 0 * z, z * 150) for z in np.linspace(-1, 1, 20)]; L = [(-66 * (1 - z * z) ** .5 - 24 + 44 * z * z, 140 * z) for z in np.linspace(-1, 1, 24)]; R2 = [(70 * (1 - z * z) ** .6 - 4 + 44 * z * z - 20 * z * z, 140 * z) for z in np.linspace(1, -1, 24)]; poly(im, [R_(p) for p in L + R2], (252, 214, 72)); pline(im, [R_((p[0] * .2 - 30 + 30 * (p[1] / 140) ** 2, p[1] * .9)) for p in L], (226, 178, 44), 7 * s); poly(im, [R_(p) for p in ((6, -130), (34, -136), (40, -172), (16, -170))], (120, 84, 40)); ell(im, R_((18, 138)), 14 * s, 9 * s, (120, 84, 40)); _face(im, lambda p: R_((p[0] + 12, p[1] - 20)), s * 1.15, t)
def chicl(im, x, y, s=1.0, t=0.0, d=-1, mao_=None, tx='CHICLETE'):
    y -= 180 * s; y += 5 * s * math.sin(t * 4 + 1); R_ = lambda p: (x + p[0] * d * s, y + p[1] * s); dk = (70, 40, 70); [pline(im, [R_((e * 34, 100)), R_((e * 36, 172))], dk, 13 * s) or ell(im, R_((e * 36 + 9, 176)), 24 * s, 10 * s, INK) for e in (-1, 1)]
    h = mao_ or (134, 20 + 8 * math.sin(t * 4)); pline(im, [R_((78, 10)), R_((108, 44)), R_(h)], dk, 13 * s); pline(im, [R_((-76, 20)), R_((-112, 50)), R_((-118, 92))], dk, 13 * s); [circ(im, R_(p), 14 * s, WHITE) for p in (h, (-118, 92))]; [rrect(im, x + (k * 32 - 80) * s, y - (164 + 8 * (k % 2)) * s, x + (k * 32 - 54) * s, y - 90 * s, 4 * s, ((250, 214, 226), (214, 220, 230))[k % 2]) for k in range(5)]; rrect(im, x - 88 * s, y - 128 * s, x + 88 * s, y + 112 * s, 12 * s, ROSA_); rrect(im, x - 88 * s, y + 54 * s, x + 88 * s, y + 112 * s, 12 * s, WHITE); T(im, tx, x, y + 82 * s, int(40 * s), (200, 40, 100), 'anton', maxw=int(160 * s)); [circ(im, (x + e * 64 * s, y - 102 * s), 8 * s, WHITE) for e in (-1, 1)]; _face(im, lambda p: R_((p[0], p[1] - 26)), s * 1.2, t)
def cartol(im, x, y, s=1.0, a=0): f = lambda p: xf(p, x, y, s, a); poly(im, f([(-70, 0), (70, 0), (78, -150), (-78, -150)]), WHITE); [poly(im, f([(-70 + 40 * k, 0), (-50 + 40 * k, 0), (-56 + 44.5 * k, -150), (-78 + 44.5 * k, -150)]), (214, 50, 60)) for k in range(4)]; poly(im, f([(-72, -4), (72, -4), (74, -54), (-74, -54)]), (40, 62, 140)); [T(im, '*', *f([(-44 + 44 * k, -16)])[0], int(60 * s), WHITE) for k in range(3)]; ell(im, f([(0, 2)])[0], 122 * s, 17 * s, WHITE, a); ell(im, f([(0, -150)])[0], 78 * s, 13 * s, (236, 238, 244), a)
def tambz(im, x, y, s=1.0, hit=0.0): circ(im, (x, y), 84 * s, (200, 60, 70)); circ(im, (x, y), 72 * s, PELE_); [circ(im, (x + 79 * s * math.cos(a), y + 79 * s * math.sin(a)), 6 * s, (230, 232, 240)) for a in np.linspace(0, 6.28, 9)[:-1]]; z = -60 + 34 * hit; r = math.radians(z); line(im, (x + 170 * s * math.cos(r), y + 170 * s * math.sin(r) - 20 * s), (x + 24 * s, y - 10 * s), (226, 180, 110), 11 * s); [arc(im, (x, y), (100 + 22 * k) * s, (100 + 22 * k) * s, 130, 190, YELLOW, 7 * s) for k in range(2) if hit > .4]
def sampl(im, x, y, s=1.0, t=0.0, on=None):
    """sampler com 16 botões"""
    rrect(im, x - 190 * s, y - 210 * s, x + 190 * s, y + 210 * s, 22 * s, (196, 202, 216)); rrect(im, x - 160 * s, y - 186 * s, x + 60 * s, y - 110 * s, 8 * s, (20, 50, 54)); pline(im, [(x - 150 * s + 5 * k * s, y - 148 * s + 24 * s * math.sin(k * .7 + t * 6) * math.sin(k * .17)) for k in range(41)], (110, 250, 190), 4 * s); circ(im, (x + 120 * s, y - 148 * s), 32 * s, (80, 84, 104)); line(im, (x + 120 * s, y - 148 * s), (x + 120 * s + 26 * s * math.cos(t), y - 148 * s + 26 * s * math.sin(t)), WHITE, 5 * s)
    i = on if on is not None else int(t * 5.5) * 7 % 16
    for k in range(16): X, Y = x + (k % 4 - 1.5) * 84 * s, y + (k // 4 - 1.0) * 70 * s + 10 * s; rrect(im, X - 35 * s, Y - 28 * s, X + 35 * s, Y + 28 * s, 8 * s, PCOL[k % 6] if k in (i, (i + 5) % 16) else (88, 92, 116))
def compu(im, x, y, s=1.0, t=0.0, fn=None):
    rrect(im, x - 260 * s, y - 330 * s, x + 260 * s, y - 20 * s, 18 * s, (54, 58, 80)); rrect(im, x - 238 * s, y - 308 * s, x + 238 * s, y - 42 * s, 8 * s, (16, 22, 44)); poly(im, [(x - 300 * s, y + 24 * s), (x + 300 * s, y + 24 * s), (x + 260 * s, y - 20 * s), (x - 260 * s, y - 20 * s)], (170, 176, 196))
    for j in range(4):
        Y = y - (268 - 62 * j) * s; rrect(im, x - 222 * s, Y - 24 * s, x + 222 * s, Y + 24 * s, 5 * s, mix(PCOL[(j * 2 + 1) % 6], INK, .62)); [line(im, (x + (k * 9 - 214) * s, Y - 19 * s * abs(math.sin(k * .9 + j) * math.sin(k * .23 + j * 2))), (x + (k * 9 - 214) * s, Y + 19 * s * abs(math.sin(k * .9 + j) * math.sin(k * .23 + j * 2))), PCOL[(j * 2 + 1) % 6], 4 * s) for k in range(48)]
    X = x - 222 * s + 444 * s * ((t * .25) % 1); line(im, (X, y - 300 * s), (X, y - 50 * s), WHITE, 4 * s)
def boom(im, x, y, s=1.0, t=0.0):
    b = 1 + .08 * abs(math.sin(t * 6)); line(im, (x - 140 * s, y - 190 * s), (x - 140 * s, y - 240 * s), SILVER, 14 * s); line(im, (x + 140 * s, y - 190 * s), (x + 140 * s, y - 240 * s), SILVER, 14 * s); line(im, (x - 147 * s, y - 240 * s), (x + 147 * s, y - 240 * s), SILVER, 20 * s); rrect(im, x - 250 * s, y - 190 * s, x + 250 * s, y, 22 * s, (60, 64, 92)); [(circ(im, (x + e * 158 * s, y - 88 * s), 76 * s, (24, 24, 40)), circ(im, (x + e * 158 * s, y - 88 * s), 58 * s * b, ROSA_), circ(im, (x + e * 158 * s, y - 88 * s), 26 * s * b, (24, 24, 40))) for e in (-1, 1)]; rrect(im, x - 66 * s, y - 120 * s, x + 66 * s, y - 40 * s, 8 * s, (24, 24, 40)); [circ(im, (x + e * 30 * s, y - 80 * s), 17 * s, WHITE, 5 * s) for e in (-1, 1)]; [rrect(im, x + (k * 26 - 64) * s, y - (136 + 34 * abs(math.sin(t * 7 + k))) * s, x + (k * 26 - 46) * s, y - 132 * s, 2, PCOL[k]) for k in range(5)]
def mic50(im, x, y, s=1.0): line(im, (x, y), (x, y - 330 * s), (150, 154, 170), 13 * s); ell(im, (x, y), 90 * s, 17 * s, (110, 114, 130)); rrect(im, x - 62 * s, y - 520 * s, x + 62 * s, y - 330 * s, 58 * s, (206, 212, 224)); [line(im, (x - 50 * s, y - (500 - 26 * k) * s), (x + 50 * s, y - (500 - 26 * k) * s), (120, 124, 142), 9 * s) for k in range(1, 6)]; rrect(im, x - 66 * s, y - 436 * s, x + 66 * s, y - 412 * s, 4, (214, 60, 70))
def notas(im, x, y, t, n=5, cs=(YELLOW, ROSA_, CYAN), sp=150):
    for k in range(n): q = (t * .32 + k / n) % 1; layer(im, math.sin(q * math.pi), lambda v, k=k, q=q: _E.mus(v, x + (k - n / 2) * sp * .5 + 30 * math.sin(q * 6 + k), y - 190 * q, .8, cs[k % 3]))
def gh(im, *bx): layer(im, .3, lambda v: [rrect(v, *b, 28, (214, 200, 250), 4) for b in bx])
