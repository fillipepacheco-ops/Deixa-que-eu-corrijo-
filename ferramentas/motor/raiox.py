# Desenhos de "Mal secreto" (PAS 2): raio X do sentimento. rxg (qualquer personagem do GM em raio X, com costelas, coração e o rosto de verdade), janx (janela de raio X que mostra o "por dentro" de qualquer cena),
# negat e seisx (negatoscópio com seis chapas de progresso), cor_ (coração: partido, fogo, chuva, vazio, bom, bicho), mascz (máscara sorridente na vareta), fx (fundo com luz, 5 climas), bicho_ (inimigo escondido, sem susto),
# leite (panela que espuma), casacor (coração com porta e janela), broto_ e bota_ (ilusão pisada), espinho_, mord_, maca_ (maçã linda com bicho por dentro), palcob (palco e bastidor), parnaso (montanha das musas), vaporz (navio de 1859),
# escada de rimas (rimaz), esque (soneto como caixa torácica), chaveo (chave de ouro), molduraf (foto de rede social), blocos (palavras que trocam de lugar), corred (corredor de escola), banco_ (dois amigos), fone188.
# Gente nova no GM: rai, raij (juiz), bil, alb, metas, faria, inf, atl, cris, ami. Uso: from base import *; from defunto import *; from raiox import *. Servem para Ismália, A Ironia dos Vermes, Amor de violeta, Escola de Mulheres e textos sobre aparência, redes sociais e emoções.
from base import *
import engine as _E, defunto as _D
from defunto import gm, GM, OURO, PAPEL, TINTA, NOITE, _ik
from baralho import medc
RX = (150, 228, 255); RXE = (10, 30, 70); VERDEI = (120, 210, 110); AZULP = (110, 170, 240); ROSA = (246, 132, 158)
GM.update({
 'rai': dict(sk=(230, 184, 148), c=(38, 58, 104), pc=(52, 58, 92), hc=(58, 42, 36), big=1, gr=(40, 130, 150)), 'raij': dict(sk=(230, 184, 148), c=(26, 24, 36), pc=(26, 24, 36), hc=(58, 42, 36), big=1, saia=1, gr=(236, 236, 240)),
 'bil': dict(sk=(222, 176, 140), c=(84, 44, 70), pc=(60, 44, 60), hc=(40, 30, 30), big=1, ocl=1, gr=(214, 90, 90)), 'alb': dict(sk=(226, 182, 148), c=(50, 84, 70), pc=(50, 60, 60), hc=(120, 100, 84), barba=1, gr=(220, 190, 90)),
 'metas': dict(sk=(238, 204, 176), c=(150, 50, 70), pc=(120, 90, 80), hc=(232, 232, 238), longo=1, gr=(250, 246, 236)), 'faria': dict(sk=(220, 174, 138), c=(80, 74, 90), pc=(60, 56, 70), hc=(80, 70, 66), big=1, ocl=1, gr=(90, 160, 120)),
 'inf': dict(sk=(236, 190, 156), c=(250, 110, 150), pc=(90, 70, 150), hc=(86, 48, 40), longo=1, mod=1), 'atl': dict(sk=(120, 78, 54), c=(64, 180, 224), pc=(40, 60, 110), hc=(26, 20, 22), afro=1, mod=1),
 'cris': dict(sk=(206, 152, 112), c=(255, 190, 70), pc=(70, 74, 110), hc=(34, 26, 28), mod=1), 'ami': dict(sk=(150, 100, 70), c=(120, 200, 140), pc=(60, 60, 100), hc=(30, 22, 24), afro=1, mod=1), 'ruiv': dict(sk=(244, 208, 180), c=(120, 110, 220), pc=(50, 56, 90), hc=(190, 96, 50), cq=1, mod=1)})
def placa(im, s, x, y, size, c, u, at, maxw=1500, fundo=(8, 16, 40)):
    q = P(u, at, .35)
    if q <= 0: return
    w = min(maxw, font('anton', size).getlength(s)); h = size * .74; layer(im, q * .88, lambda v: rrect(v, x - w / 2 - 34, y - h, x + w / 2 + 34, y + h, 18, fundo)); pop(im, s, x, y, size, c, u, at, maxw=maxw)
FX = [((8, 18, 46), (20, 84, 116)), ((38, 16, 66), (146, 54, 104)), ((58, 32, 96), (244, 142, 104)), ((8, 38, 50), (34, 132, 108)), ((16, 14, 36), (56, 52, 110))]
@lru_cache(6)
def _fx(k):
    a, b = FX[k]; im = np.ascontiguousarray(np.array(grad(a, b))); r = np.random.RandomState(k + 2); lay = im.copy()
    for j in range(9): x = j * 260 - 120; poly(lay, [(x, -10), (x + 90, -10), (x - 260, H + 10), (x - 420, H + 10)], mix(b, WHITE, .25))
    im = cv2.addWeighted(lay, .10, im, .90, 0); lay = im.copy(); [circ(lay, (r.uniform(0, W), r.uniform(0, H)), r.uniform(20, 90), mix(b, WHITE, .3)) for _ in range(16)]
    return cv2.addWeighted(lay, .12, im, .88, 0)
def fx(im, u=0.0, k=0): im[:] = _fx(k); [circ(im, ((197 * j + 22 * u * (1 + j % 3)) % W, (137 * j + 30 * math.sin(u * .7 + j)) % 860), 3 + j % 3, mix(FX[k][1], WHITE, .55)) for j in range(16)]
# ---------- raio X ----------
def _cp(x, y, s): return [(x + 16 * s * math.sin(a) ** 3, y - s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 2 * math.pi, 36)]
def cor_(im, x, y, s=1.0, tipo='partido', t=0.0, c=None):
    """coração de raio ~100 s. tipos: partido, fogo, chuva, vazio, bom, bicho, ferida"""
    k = 6 * s * (1 + .05 * math.sin(t * 5)); c = c or {'partido': AZULP, 'fogo': RED, 'chuva': AZULP, 'vazio': GREY, 'bom': (255, 120, 120), 'bicho': (150, 110, 200), 'ferida': (240, 130, 150)}[tipo]
    if tipo == 'fogo': [poly(im, [(x + (a - 26) * s, y - 40 * s), (x + (a + 8 * math.sin(t * 9 + a)) * s, y - (118 + 22 * math.sin(t * 7 + a)) * s), (x + (a + 26) * s, y - 40 * s)], ORANGE if j % 2 else YELLOW) for j, a in enumerate((-50, -16, 18, 50))]
    if tipo == 'bom': layer(im, .22, lambda v: circ(v, (x, y), (134 + 8 * math.sin(t * 5)) * s, YELLOW))
    if tipo == 'vazio': poly(im, _cp(x, y, k), c, 8 * s); return
    poly(im, _cp(x, y, k), c); poly(im, _cp(x, y, k), mix(c, WHITE, .45), 5 * s); arc(im, (x - 44 * s, y - 34 * s), 26 * s, 24 * s, 180, 270, mix(c, WHITE, .7), 8 * s)
    if tipo in ('partido', 'chuva'): pline(im, [(x + 2 * s, y - 40 * s), (x - 18 * s, y - 10 * s), (x + 14 * s, y + 16 * s), (x - 10 * s, y + 46 * s), (x + 2 * s, y + 80 * s)], RXE, 10 * s)
    if tipo == 'chuva': [circ(im, (x + a * s, y - (120 + b) * s), r * s, (190, 204, 224)) for a, b, r in ((-46, 0, 34), (0, 18, 44), (46, 0, 34))]; [line(im, (x + a * s, y - (84 - (t * 90 + 30 * j) % 70) * s), (x + (a - 5) * s, y - (66 - (t * 90 + 30 * j) % 70) * s), RX, 6 * s) for j, a in enumerate((-50, -20, 12, 44))]
    if tipo == 'bicho': bicho_(im, x, y + 8 * s, .42 * s, t)
    if tipo == 'ferida': layer(im, .45, lambda v: circ(v, (x + 14 * s, y), (44 + 8 * math.sin(t * 6)) * s, YELLOW)); circ(im, (x + 14 * s, y), 22 * s, (170, 40, 60)); [line(im, (x + 14 * s + 28 * s * math.cos(a), y + 28 * s * math.sin(a)), (x + 14 * s + 46 * s * math.cos(a), y + 46 * s * math.sin(a)), WHITE, 5 * s) for a in np.linspace(0, 6.28, 9)[:-1]]
def rxg(im, x, y, s=1.0, q='inf', pose='pe', t=0.0, mood='triste', cor='partido', d=1, **k):
    """personagem do GM em raio X: rosto verdadeiro (mood), costelas e coração (cor)"""
    x0, x1, y0, y1 = max(0, int(x - 150 * s)), min(im.shape[1], int(x + 150 * s)), max(0, int(y - 440 * s)), min(im.shape[0], int(y + 24 * s))
    if x1 - x0 < 4 or y1 - y0 < 4: return
    v = np.zeros_like(im); v[:] = (1, 254, 3); gm(v, x, y, s, q, pose, t, mood, d, **k); r = v[y0:y1, x0:x1]; m = (np.abs(r.astype(np.int16) - np.array((1, 254, 3), np.int16)).sum(2) > 60).astype(np.float32); m[:, 0] = m[:, -1] = 0
    er = cv2.erode(m, np.ones((5, 5), np.uint8), iterations=max(1, int(1.6 * s))); ed = cv2.GaussianBlur(m - er, (5, 5), 0)[..., None]; m = cv2.GaussianBlur(m, (3, 3), 0)[..., None]; g = (cv2.cvtColor(r, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255)[..., None]
    col = np.array((14, 40, 96), np.float32) * (1 - g) + np.array((120, 200, 246), np.float32) * g; col = col * (1 - .7 * ed) + np.array((200, 244, 255), np.float32) * .7 * ed; R_ = im[y0:y1, x0:x1]; R_[:] = np.clip(R_ * (1 - .94 * m) + col * .94 * m, 0, 255).astype(np.uint8)
    b = (1.8 * math.sin(t * 2.2 + x * .013)); F = lambda a, c: (x + a * d * s, y + (c + b) * s); bc = (206, 240, 255); line(im, F(0, -270), F(0, -166), bc, 6 * s)
    for j in range(4): w = (24, 29, 29, 24)[j]; Y = -250 + 20 * j; [pline(im, [F(e * w * math.sin(a), Y + 13 * (1 - math.cos(a)) * .8) for a in np.linspace(0, 1.9, 9)], bc, 4 * s) for e in (-1, 1)]
    cor_(im, *F(6, -214), .27 * s, cor, t)
def janx(im, x, y, w, h, fn, t=0.0, c=RX, tag='RAIO X', q=1.0):
    """janela de raio X (centro x, y): mostra, dentro da moldura, o desenho fn(v)"""
    if q <= .03: return
    v = im.copy(); fn(v); w, h = w * q, h * q; x0, x1, y0, y1 = [int(z) for z in (max(0, x - w / 2), min(im.shape[1], x + w / 2), max(0, y - h / 2), min(im.shape[0], y + h / 2))]
    if x1 - x0 < 8 or y1 - y0 < 8: return
    im[y0:y1, x0:x1] = v[y0:y1, x0:x1]; Y = y0 + (y1 - y0) * (.5 + .5 * math.sin(t * 1.7)); layer(im, .35, lambda z: rrect(z, x0, Y - 5, x1, Y + 5, 2, c)); rrect(im, x - w / 2 - 8, y - h / 2 - 8, x + w / 2 + 8, y + h / 2 + 8, 20, (228, 236, 244), 16); rrect(im, x - w / 2 - 8, y - h / 2 - 8, x + w / 2 + 8, y + h / 2 + 8, 20, c, 5)
    for e in (-1, 1): rrect(im, x + e * (w / 2 + 28) - 14, y - 60, x + e * (w / 2 + 28) + 14, y + 60, 12, (60, 78, 104))
    if tag and q > .9: chip(im, tag, x, y - h / 2 - 8, (228, 236, 244), (20, 50, 90), 30)
def rxfundo(v): v[:] = _rxf()
@lru_cache(1)
def _rxf():
    im = np.ascontiguousarray(np.array(grad((6, 16, 44), (12, 46, 84)))); [line(im, (x, 0), (x, H), (16, 44, 84), 2) for x in range(0, W, 60)]; [line(im, (0, y), (W, y), (16, 44, 84), 2) for y in range(0, H, 60)]; return im
def _ico(v, k, x, y, s, t=0.0):
    if k == 0: cor_(v, x, y, .5 * s, 'partido', t)
    elif k == 1: mascz(v, x, y, .42 * s, cabo=False)
    elif k == 2: arrow(v, (x - 46 * s, y - 20 * s), (x + 46 * s, y - 20 * s), VERDEI, 11 * s, 30 * s); arrow(v, (x + 46 * s, y + 24 * s), (x - 46 * s, y + 24 * s), AZULP, 11 * s, 30 * s)
    elif k == 3: bicho_(v, x, y, .5 * s, t)
    elif k == 4: molduraf(v, x, y, .3 * s, GM['inf'], -4)
    else: line(v, (x, y - 52 * s), (x, y + 52 * s), RX, 8 * s); [arc(v, (x, y - (34 - 22 * j) * s), (44 - 3 * j) * s, 13 * s, a, a + 170, RX, 7 * s) for j in range(4) for a in (5, 185)]
def chapax(im, x, y, w, h, k, on, u=9.0, t=0.0):
    c = PCOL[k]; rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 10, (22, 58, 104) if on else (30, 38, 62))
    if on: layer(im, min(1, .15 + ramp(u, .2, .5)), lambda v: _ico(v, k, x, y - h * .04, h / 170, t))
    rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 10, c if on else (70, 84, 116), 5); T(im, str(k + 1), x + w / 2 - 20, y + h / 2 - 22, int(h * .16), c if on else (100, 112, 146), 'anton')
def seisx(im, n, y=720, x=960, u=9.0, t=0.0, w=130, h=150, gap=24, novo=True):
    """negatoscópio: caixa de luz com seis chapas; n acesas"""
    L = 6 * w + 5 * gap; layer(im, .16, lambda v: rrect(v, x - L / 2 - 50, y - h / 2 - 44, x + L / 2 + 50, y + h / 2 + 44, 40, RX)); rrect(im, x - L / 2 - 30, y - h / 2 - 26, x + L / 2 + 30, y + h / 2 + 26, 22, (214, 226, 236)); rrect(im, x - L / 2 - 16, y - h / 2 - 13, x + L / 2 + 16, y + h / 2 + 13, 12, (166, 220, 240))
    for k in range(6): chapax(im, x - L / 2 + w / 2 + k * (w + gap), y, w, h, k, k < n, u - 1.0 if novo and k == n - 1 else 9, t)
STX = ['A DOR QUE MORA DENTRO', 'A MÁSCARA DA FACE', 'INVEJA VIRA PIEDADE', 'O INIMIGO ESCONDIDO', 'FELIZ SÓ NA FOTO', 'O ESQUELETO DO SONETO']
def stopx(num):
    def fn(im, u, w):
        u += .8; c = PCOL[num - 1]; fx(im, u, 0); fl = max(0, 1 - abs(u - 1.0) / .22); pop(im, f'RAIO X {num}', 960, 220, 150, c, u, .3); placa(im, STX[num - 1], 960, 430, 128, WHITE, u, .6, 1660); seisx(im, num, 690, u=u, t=u)
        if fl > 0: layer(im, .5 * fl, lambda v: bgfill(v, (220, 244, 255)))
    return fn
# ---------- coisas ----------
def mascz(im, x, y, s=1.0, c=(250, 236, 214), riso=True, cabo=True, a=0, t=0.0):
    f = lambda p: xf(p, x, y, s, a)
    if cabo: line(im, *f([(70, 60), (120, 330)]), OURO, 15 * s); circ(im, f([(120, 332)])[0], 14 * s, OURO)
    B = [(-104 * math.cos(z) * (1 - .10 * (math.sin(z) > 0) * math.sin(z)), -10 + (128 if math.sin(z) > 0 else 104) * math.sin(z)) for z in np.linspace(0, 2 * math.pi, 44)]; poly(im, f([(p + 7, q + 8) for p, q in B]), mix(c, INK, .45)); poly(im, f(B), c); poly(im, f(B), OURO, 7 * s)
    for e in (-1, 1): poly(im, f([(e * 44 + 27 * math.cos(z), -24 + (13 if math.sin(z) > 0 else 24) * math.sin(z)) for z in np.linspace(0, 6.28, 20)]), (36, 22, 50)); pline(im, f([(e * 44 + 34 * math.cos(z), -52 + 16 * math.sin(z)) for z in np.linspace(math.pi * 1.1, math.pi * 1.9, 10)]), OURO, 8 * s); circ(im, f([(e * 62, 26)])[0], 17 * s, (246, 150, 150))
    pline(im, f([(0, -12), (9, 22), (-6, 26)]), mix(c, INK, .3), 6 * s)
    if riso: poly(im, f([(46 * math.cos(z), 48 + 34 * math.sin(z)) for z in np.linspace(0, math.pi, 16)]), (170, 40, 66))
    else: pline(im, f([(36 * math.cos(z), 82 - 24 * math.sin(z)) for z in np.linspace(0, math.pi, 12)]), (170, 40, 66), 11 * s)
    [circ(im, f([(z, -92 + abs(z) * .16)])[0], 7 * s, (120, 200, 230) if j % 2 else RED) for j, z in enumerate((-44, -22, 0, 22, 44))]
def bicho_(im, x, y, s=1.0, t=0.0, c=(86, 60, 140), olho=True):
    """o inimigo escondido: novelo escuro de olhos acesos (sem susto)"""
    P_ = [(x + (96 + 13 * math.sin(7 * a + t * 3)) * s * math.cos(a), y + (84 + 11 * math.sin(6 * a - t * 2.4)) * s * math.sin(a)) for a in np.linspace(0, 6.283, 46)]; poly(im, P_, c); poly(im, P_, mix(c, WHITE, .3), 5 * s); [arc(im, (x, y), r * s, r * .8 * s, t * 50 + r * 3, t * 50 + r * 3 + 210, mix(c, INK, .35), 7 * s) for r in (30, 52, 74)]
    if olho: [(ell(im, (x + e * 32 * s, y - 14 * s), 17 * s, (3 if t % 3.1 < .13 else 20) * s, YELLOW), circ(im, (x + e * 32 * s + 5 * s * math.sin(t), y - 12 * s), 7 * s, INK)) for e in (-1, 1)]
def leite(im, x, y, s, t, q):
    """panela no fogo: a espuma sobe (q) e transborda"""
    rrect(im, x - 210 * s, y + 6 * s, x + 210 * s, y + 40 * s, 8 * s, (54, 58, 78)); [poly(im, [(x + (a - 18) * s, y + 4 * s), (x + a * s, y - (34 + 12 * math.sin(t * 11 + a)) * s), (x + (a + 18) * s, y + 4 * s)], (90, 170, 255) if j % 2 else ORANGE) for j, a in enumerate(range(-100, 110, 34))]
    top = y - 250 * s; h = 96 * q * s; [circ(im, (x + a * s, top - h * (1 - (a / 170.) ** 2) + 6 * math.sin(t * 6 + a)), (36 + 9 * math.sin(t * 5 + a * 2)) * s, (255, 250, 242) if a % 80 else (244, 234, 220)) for a in range(-130, 140, 26)] if q > .02 else None
    rrect(im, x - 160 * s, top, x + 160 * s, y - 30 * s, 24 * s, (196, 74, 70)); rrect(im, x - 172 * s, top - 14 * s, x + 172 * s, top + 14 * s, 13 * s, (224, 108, 98)); [rrect(im, x + e * 194 * s - 36 * s, top + 40 * s, x + e * 194 * s + 36 * s, top + 66 * s, 12 * s, (54, 40, 50)) for e in (-1, 1)]
    if q > .6: z = (q - .6) / .4; [(rrect(im, x + a * s - 21 * s, top - 26 * s, x + a * s + 21 * s, top + b * z * s, 20 * s, (255, 250, 242))) for a, b in ((-140, 180), (-84, 110), (30, 90), (128, 200))]
def casacor(im, x, y, s, t, q=1.0, mood=True):
    """coração-casa: porta, janela e a dor lá dentro"""
    c = (214, 74, 96); poly(im, _cp(x, y, 21 * s), mix(c, INK, .3)); poly(im, _cp(x, y - 8 * s, 20 * s), c); rrect(im, x + 34 * s, y - 60 * s, x + 176 * s, y + 70 * s, 12 * s, (255, 222, 140)); bicho_(im, x + 105 * s, y + 10 * s, .58 * s, t, (70, 90, 170)); rrect(im, x + 34 * s, y - 60 * s, x + 176 * s, y + 70 * s, 12 * s, (110, 60, 44), 12 * s); line(im, (x + 105 * s, y - 60 * s), (x + 105 * s, y - 30 * s), (110, 60, 44), 8 * s)
    rrect(im, x - 150 * s, y - 80 * s, x - 36 * s, y + 120 * s, 10 * s, (92, 52, 44)); circ(im, (x - 56 * s, y + 24 * s), 8 * s, OURO); T(im, '1883', x - 93 * s, y - 50 * s, int(34 * s), OURO, 'anton'); poly(im, [(x - 210 * s, y - 150 * s), (x, y - 330 * s), (x + 210 * s, y - 150 * s), (x + 180 * s, y - 130 * s), (x, y - 286 * s), (x - 180 * s, y - 130 * s)], (120, 60, 56))
def broto_(im, x, y, s, q, amass=0.0):
    h = 210 * s * q * (1 - .86 * amass); line(im, (x, y), (x + 60 * amass * s, y - h), LEAF, 16 * s)
    for k, (d, z) in enumerate(((-1, .5), (1, .7), (-1, .95), (1, 1.0))): ell(im, (x + (d * 46 + 60 * amass * z) * s, y - h * z), 46 * s * q, 19 * s * q, GREEN if k % 2 else mix(GREEN, LEAF, .5), d * (-24 + 34 * amass))
    circ(im, (x + 60 * amass * s, y - h), 26 * s * q, YELLOW); circ(im, (x + 60 * amass * s, y - h), 12 * s * q, ORANGE)
def bota_(im, x, y, s, c=(74, 64, 110)): rrect(im, x - 60 * s, y - 330 * s, x + 70 * s, y - 60 * s, 22 * s, c); poly(im, [(x - 60 * s, y - 120 * s), (x + 70 * s, y - 120 * s), (x + 190 * s, y - 56 * s), (x + 200 * s, y - 16 * s), (x - 60 * s, y - 16 * s)], c); rrect(im, x - 70 * s, y - 24 * s, x + 206 * s, y, 8 * s, INK); [line(im, (x + 20 * s, y - (120 + 40 * k) * s), (x + 74 * s, y - (130 + 40 * k) * s), WHITE, 6 * s) for k in range(4)]; rrect(im, x - 70 * s, y - 340 * s, x + 80 * s, y - 304 * s, 10 * s, mix(c, WHITE, .25))
def espinho_(im, x, y, s, t, q):
    cor_(im, x, y, s, 'bom', t, (230, 70, 90))
    for k, a in enumerate(np.linspace(0, 6.283, 9)[:-1]): r = lerp(290, 118, eo(clamp(q * 1.6 - k * .08))) * s; ux, uy = math.cos(a + .2), math.sin(a + .2); p = (x + ux * r, y + uy * r * .92); poly(im, [(p[0] - ux * 40 * s, p[1] - uy * 40 * s), (p[0] + ux * 70 * s - uy * 17 * s, p[1] + uy * 70 * s + ux * 17 * s), (p[0] + ux * 70 * s + uy * 17 * s, p[1] + uy * 70 * s - ux * 17 * s)], (150, 220, 120))
def mord_(im, x, y, s, t, q, fundo):
    cor_(im, x, y, s, 'bom', t, (230, 70, 90)); n = int(q * 4.99)
    for k, (a, b) in enumerate(((84, -60), (70, 30), (-86, -44), (-30, 78))[:n]): [circ(im, (x + (a + 22 * math.cos(z)) * s, y + (b + 22 * math.sin(z)) * s), 25 * s, fundo) for z in (0, 1.6, 3.2, 4.8)]
def maca_(im, x, y, s, t=0.0, dentro=False):
    """maçã linda; dentro=True mostra o corte com o bicho"""
    c = (230, 44, 56); line(im, (x, y - 150 * s), (x + 24 * s, y - 232 * s), (110, 70, 44), 17 * s); ell(im, (x + 76 * s, y - 206 * s), 62 * s, 26 * s, LEAF, -22); [circ(im, (x + e * 62 * s, y - 40 * s), 122 * s, c) for e in (-1, 1)]; ell(im, (x, y + 24 * s), 142 * s, 130 * s, c)
    if not dentro: arc(im, (x - 78 * s, y - 60 * s), 66 * s, 74 * s, 170, 262, (255, 190, 190), 20 * s); circ(im, (x - 40 * s, y - 140 * s), 9 * s, (255, 210, 210)); return
    [circ(im, (x + e * 56 * s, y - 36 * s), 102 * s, (250, 236, 196)) for e in (-1, 1)]; ell(im, (x, y + 20 * s), 120 * s, 110 * s, (250, 236, 196)); pline(im, [(x + 118 * s, y - 60 * s), (x + 60 * s, y - 20 * s), (x + 30 * s, y + 40 * s), (x - 40 * s, y + 20 * s)], (120, 78, 60), 46 * s); circ(im, (x - 30 * s, y + 18 * s), 62 * s, (120, 78, 60)); _D.verme(im, x + 14 * s, y + 50 * s, .8 * s, t)
def molduraf(im, x, y, s, g=None, a=0, fn=None, c=WHITE, tx='', likes=None):
    """foto quadrada de rede social com coração embaixo"""
    f = lambda p: xf(p, x, y, s, a); poly(im, f([(-160, -180), (160, -180), (160, 210), (-160, 210)]), c); poly(im, f([(-140, -160), (140, -160), (140, 116), (-140, 116)]), (120, 204, 236)); 
    if fn: fn(im)
    else: X, Y = f([(0, 0)])[0]; circ(im, (X, Y - 16 * s), 66 * s, (g or GM['inf'])['sk']); arc(im, (X, Y - 34 * s), 64 * s, 56 * s, 180, 360, (g or GM['inf'])['hc'], 30 * s); [arc(im, (X + e * 24 * s, Y - 18 * s), 11 * s, 9 * s, 180, 360, INK, 6 * s) for e in (-1, 1)]; poly(im, [(X + 28 * s * math.cos(z), Y + 8 * s + 22 * s * math.sin(z)) for z in np.linspace(0, math.pi, 12)], (160, 40, 60))
    poly(im, _cp(*f([(-112, 160)])[0], 1.7 * s), RED); (T(im, tx, *f([(26, 160)])[0], int(38 * s), INK, 'bold', maxw=int(210 * s)) if tx else line(im, *f([(-70, 160), (110, 160)]), (180, 188, 204), 12 * s))
def chaveo(im, x, y, s, t=0.0): layer(im, .22, lambda v: circ(v, (x, y), (250 + 12 * math.sin(t * 4)) * s, YELLOW)); circ(im, (x - 130 * s, y), 84 * s, OURO, 34 * s); [circ(im, (x - 130 * s + 84 * s * math.cos(a), y + 84 * s * math.sin(a)), 22 * s, OURO) for a in (1.57, 3.14, 4.71)]; rrect(im, x - 52 * s, y - 17 * s, x + 220 * s, y + 17 * s, 8 * s, OURO); [rrect(im, x + a * s, y + 10 * s, x + (a + 34) * s, y + b * s, 4 * s, OURO) for a, b in ((130, 74), (182, 92))]; line(im, (x - 40 * s, y - 8 * s), (x + 200 * s, y - 8 * s), mix(OURO, WHITE, .5), 6 * s)
def esque(im, u, at, x=960, y0=190, dy=44, cor=None, passo=.16):
    """soneto como caixa torácica: 14 costelas em 4+4+3+3"""
    line(im, (x, y0 - 20), (x, y0 - 20 + (13 * dy + 3 * 26 + 40) * P(u, at, 1.4)), (206, 240, 255), 18); y = y0
    for k in range(14):
        if k in (4, 8, 11): y += 26
        q = P(u, at + passo * k); g = 0 if k < 4 else 1 if k < 8 else 2 if k < 11 else 3; c = (cor or [CYAN, CYAN, YELLOW, YELLOW])[g]; w = (330, 330, 250, 250)[g] * (1 - .05 * (k % 4)); [pline(im, [(x + e * (12 + w * q * z), y + 26 * z * z) for z in np.linspace(0, 1, 10)], c, 15) for e in (-1, 1)] if q > .03 else None; circ(im, (x, y), 15, WHITE) if q > .03 else None; T(im, str(k + 1), x, y, 18, INK, 'bold', q); y += dy
def rimaz(im, pal, x, y0, dy, u, ats, cols_, w=430, letras=None, size=58):
    """fins de verso em etiquetas coloridas, com a letra da rima"""
    for k, (p, at) in enumerate(zip(pal, ats)):
        Y = y0 + dy * k; layer(im, .28, lambda v: rrect(v, x - w / 2, Y - dy * .4, x + w / 2, Y + dy * .4, 14, (150, 180, 210), 3)); q = P(u, at)
        if q > .02: layer(im, q, lambda v: rrect(v, x - w / 2, Y - dy * .4, x + w / 2, Y + dy * .4, 14, cols_[k])); T(im, p, x - 30, Y, size, INK, 'anton', q, maxw=w - 130); circ(im, (x + w / 2 - 44, Y), dy * .3, INK); T(im, letras[k], x + w / 2 - 44, Y, int(dy * .38), cols_[k], 'anton', q)
def blocos(im, bl, a, b, q, y, x0=170, x1=1750, h=130, gap=22, size=58):
    """blocos de palavras que trocam de lugar: a e b = ordens (listas de índices); q = 0 a 1"""
    n = len(bl); ln = [font('anton', size).getlength(s) + 56 for s, _ in bl]; k = min(1, (x1 - x0 - gap * (n - 1)) / sum(ln)); ln = [z * k for z in ln]
    def pos(o): X = (x0 + x1) / 2 - (sum(ln) + gap * (n - 1)) / 2; r = {}; [(r.__setitem__(i, X + sum(ln[j] for j in o[:p]) + gap * p + ln[i] / 2)) for p, i in enumerate(o)]; return r
    pa, pb = pos(a), pos(b); e = eio(q)
    for i, (s, c) in enumerate(bl): x = lerp(pa[i], pb[i], e); Y = y - (90 if i % 2 else -90) * math.sin(math.pi * e) * (pa[i] != pb[i]); rrect(im, x - ln[i] / 2, Y - h / 2, x + ln[i] / 2, Y + h / 2, 18, c); T(im, s, x, Y, size, INK, 'anton', maxw=int(ln[i] - 36))
# ---------- lugares ----------
@lru_cache(2)
def _palco(k=0):
    im = np.ascontiguousarray(np.array(grad((70, 14, 40), (120, 30, 60)))); 
    for x in range(0, 960, 80): poly(im, [(x, 0), (x + 40, 0), (x + 34, 700), (x + 6, 700)], (150, 34, 60))
    bgfill(im, (150, 96, 58), 690, H, 0, 960); [line(im, (0, y), (960, y), (120, 72, 44), 4) for y in range(730, H, 50)]; layer(im, .2, lambda v: poly(v, [(430, 0), (530, 0), (800, 800), (160, 800)], (255, 240, 190)))
    bgfill(im, (34, 34, 60), 0, 690, 960, W); [rrect(im, 960 + 160 * j, 40 + 90 * i, 1112 + 160 * j, 122 + 90 * i, 3, (42, 42, 72)) for j in range(6) for i in range(8)]; bgfill(im, (54, 46, 60), 690, H, 960, W); rrect(im, 1500, 220, 1780, 560, 14, (90, 66, 60)); rrect(im, 1522, 242, 1758, 538, 8, (120, 150, 180)); [circ(im, (x, y), 13, (255, 236, 170)) for x, y in [(1512, 250 + 56 * j) for j in range(6)] + [(1770, 250 + 56 * j) for j in range(6)]]; rrect(im, 1460, 580, 1820, 610, 6, (110, 78, 62)); rrect(im, 946, 0, 974, H, 0, (20, 14, 30)); return im
def palcob(im, u=0.0): im[:] = _palco()
@lru_cache(1)
def _corr():
    im = np.ascontiguousarray(np.array(grad((236, 220, 190), (250, 238, 214)))); bgfill(im, (176, 200, 210), 700, H); [rrect(im, 60 + 190 * j, 200, 230 + 190 * j, 690, 8, ((70, 150, 190), (90, 170, 150))[j % 2]) for j in range(10)]; [(rrect(im, 90 + 190 * j, 240 + 16 * i, 200 + 190 * j, 247 + 16 * i, 2, (40, 100, 130)), circ(im, (208 + 190 * j, 460), 8, WHITE)) for j in range(10) for i in range(4)]; [line(im, (0, y), (W, y), (150, 176, 190), 3) for y in range(760, H, 70)]; return im
def corred(im): im[:] = _corr()
@lru_cache(1)
def _parn():
    im = np.ascontiguousarray(np.array(grad((70, 90, 190), (255, 200, 150)))); circ(im, (1500, 250), 90, (255, 240, 200)); poly(im, [(200, H), (620, 480), (800, 300), (930, 210), (1010, 230), (1140, 380), (1330, 560), (1760, H)], (96, 104, 150)); poly(im, [(800, 300), (930, 210), (1010, 230), (1140, 380), (1040, 360), (980, 420), (900, 350)], (236, 240, 252)); poly(im, [(-10, H), (-10, 800), (300, 700), (700, 780), (1200, 720), (W, 810), (W, H)], (70, 130, 110)); [ell(im, (x, y), 130, 30, (252, 236, 226)) for x, y in ((420, 330), (1390, 400), (1600, 520))]; return im
def parnaso(im, u=0.0): im[:] = _parn(); _E.templo(im, 962, 300, .5)
def vaporz(im, x, y, s, t):
    """navio de 1859: velas e chaminé"""
    y += 8 * s * math.sin(t * 1.5); a = 2.2 * math.sin(t * 1.5); f = lambda p: xf(p, x, y, s, a); poly(im, f([(-260, -60), (280, -74), (220, 40), (-210, 40)]), (70, 48, 62)); poly(im, f([(-260, -60), (280, -74), (276, -56), (-256, -42)]), OURO); [circ(im, f([(-160 + 62 * k, -10)])[0], 11 * s, (255, 220, 130)) for k in range(6)]
    for X, h in ((-130, 330), (130, 300)): line(im, *f([(X, -60), (X, -h)]), (110, 74, 54), 12 * s); [poly(im, f([(X - w, -b), (X + w, -b), (X + w - 12, -b + 92), (X - w + 12, -b + 92)]), (250, 240, 222)) for w, b in ((84, 200), (64, h - 14))]
    poly(im, f([(-22, -64), (22, -64), (18, -190), (-18, -190)]), (196, 70, 70)); [layer(im, .5 * (1 - q), lambda v, q=q: circ(v, (x - (10 + 170 * q) * s, y - (210 + 150 * q) * s), (18 + 44 * q) * s, (226, 226, 240))) for q in (((t * .3 + k / 4) % 1) for k in range(4))]
def ondasz(im, y, t, c=(34, 92, 150)):
    for j in range(4): c2 = mix(c, (8, 20, 60), j * .2); poly(im, [(-10, H + 10)] + [(x, y + 64 * j + 15 * math.sin(x / 130 + t * (1.1 - .2 * j) + j * 2)) for x in range(-10, W + 40, 30)] + [(W + 10, H + 10)], c2)
def fone188(im, x, y, s, t): _E.fone(im, x, y, s, lambda v, x0, y0, x1, y1: (rrect(v, x0, y0 - 40 * s, x1, y1 + 10 * s, 26 * s, (24, 110, 120)), T(v, 'CVV', (x0 + x1) / 2, y0 + 90 * s, int(90 * s), WHITE, 'anton'), T(v, '188', (x0 + x1) / 2, y0 + 270 * s, int(190 * s), YELLOW, 'anton'), T(v, 'grátis · 24 horas', (x0 + x1) / 2, y0 + 420 * s, int(36 * s), WHITE, 'bold'), circ(v, ((x0 + x1) / 2, y0 + 545 * s), (52 + 5 * math.sin(t * 5)) * s, GREEN), T(v, 'LIGAR', (x0 + x1) / 2, y0 + 545 * s, int(32 * s), INK, 'anton')))
def multid(im, t, n=1.0, y0=560, cs=(('inf', 'riso'), ('atl', 'riso'), ('cris', 'riso'), ('ami', 'riso'), ('ruiv', 'riso'), ('aluna', 'riso')), nl=3, x0=60, x1=1880, s=.82):
    """multidão em fileiras"""
    k = 0; tot = nl * 9
    for j in range(nl):
        for i in range(9):
            if (i * 4 + j * 3) % 9 / 9 < n * 1.01: q, m = cs[(i * 5 + j) % len(cs)]; gm(im, lerp(x0, x1, (i + .5 * (j % 2) + .25) / 9), y0 + 130 * j, s, q, 'pe', t + i, m)
