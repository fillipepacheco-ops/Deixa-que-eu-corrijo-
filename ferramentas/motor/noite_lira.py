# Desenhos de "Lembrança de morrer" (PAS 2): noite romântica (ceu, 4 climas), lua, constelação da Lira que acende estrela por estrela (lirac), lira dourada (lyra), quarto do poeta (quartop),
# gente de 1850 em busto (gl: alv, mae, pai, am1, am2, am3, byr, alu), caminhante do deserto (cam, dunas), sino que desfaz o pesadelo (pesad), visão feita de estrelas, sem rosto (visao), lousa com epitáfio (lousa),
# bosque que abre os ramos (bosque), pergaminho com versos (perg), sílabas (sil_), envelope de luz, fio que prende (fio_).
# Uso: from base import *; from noite_lira import *. Servem para Mal secreto, Ismália, A Ironia dos Vermes, Amor de violeta, A canção do africano e textos do Romantismo.
from base import *
import engine as _E
PLACA = (8, 10, 34); PAPEL = (248, 238, 214); TINTA = (46, 32, 44); VINHO = (128, 30, 52); PRATA = (214, 224, 246); LUZ = (255, 226, 150)
def placa(im, s, x, y, size, c, u, at, maxw=1500):
    q = P(u, at)
    if q <= .02: return
    sp = txt(s, 'anton', size, c); k = min(1, (maxw - 60) / sp.shape[1]); w = sp.shape[1] * k + 64; h = size * k * .72; layer(im, q * .86, lambda v: rrect(v, x - w / 2, y - h, x + w / 2, y + h, 22, PLACA)); pop(im, s, x, y, size, c, u, at, maxw=maxw - 60)
def risco(im, x0, x1, y, q, c=RED, th=13): line(im, (x0, y + 8), (lerp(x0, x1, q), lerp(y + 8, y - 8, q)), c, th) if q > .02 else None
# ---------- céus ----------
CEUS = [((10, 12, 46), (74, 52, 118)), ((46, 50, 118), (250, 168, 132)), ((12, 14, 52), (36, 34, 92)), ((8, 16, 44), (30, 70, 92))]
def _copa(im, x, y, r, c): [circ(im, (x + a * r, y + b * r), z * r, c) for a, b, z in ((-.6, .2, .6), (.6, .2, .62), (0, -.3, .78), (-.2, .35, .6), (.3, .3, .55))]
@lru_cache(5)
def _ceu(k):
    a, b = CEUS[k]; im = np.array(grad(a, b)); r = np.random.RandomState(11)
    if k != 1: [circ(im, (r.uniform(0, W), r.uniform(0, 700)), r.uniform(1, 3.2), mix(b, WHITE, r.uniform(.5, .95))) for _ in range(240)]
    if k in (0, 1, 3):
        for j, (y, amp, c) in enumerate(((640, 90, .36), (720, 60, .6), (800, 34, .82))):
            cc = mix(b, (12, 14, 40), c); poly(im, [(-10, H + 10)] + [(x, y + amp * math.sin(x / (260 + 70 * j) + j * 2) + .4 * amp * math.sin(x / 97 + j)) for x in range(-10, W + 40, 24)] + [(W + 10, H + 10)], cc)
            if j: [(_copa(im, X, y - 30 + amp * .2, 34 + 10 * j, mix(cc, (30, 80, 70), .25)), line(im, (X, y), (X, y + 50), mix(cc, INK, .3), 9)) for X in r.uniform(0, W, 9)]
    return im
def ceu(im, u=0.0, k=0):
    im[:] = _ceu(k)
    if k != 1: [circ(im, (137 * (j * 5 % 14) + 60, 90 + 83 * (j * 5 % 7)), 2 + 2.6 * abs(math.sin(u * 1.4 + j * 1.9)), WHITE) for j in range(14)]
def lua(im, x, y, r, u=0.0, c=(246, 240, 220)): [layer(im, a, lambda v, z=z: circ(v, (x, y), r * (z + .03 * math.sin(u * 2)), c)) for z, a in ((1.7, .08), (1.35, .14))]; circ(im, (x, y), r, c); [circ(im, (x + a * r, y + b * r), z * r, mix(c, (150, 150, 190), .28)) for a, b, z in ((-.4, -.3, .2), (.35, .2, .24), (.05, .58, .13), (.4, -.5, .12), (-.5, .35, .12))]
LYR = [(.8, -3.5), (.65, -1.4), (-1.3, -.7), (-2.2, 3.5), (-.4, 2.8), (2.2, -2.6)]; LLN = [(0, 5), (1, 5), (0, 1), (1, 2), (2, 3), (3, 4), (4, 1)]
def lyra(im, x, y, s, q=1.0, u=0.0, c=GOLD, toca=False):
    """lira dourada: q = opacidade"""
    def f(v):
        for d in (-1, 1): pline(v, [(x + d * (52 + 78 * math.sin(k / 20 * 2.6) + (26 * (k / 20) ** 3)) * s, y + (190 - 390 * k / 20) * s) for k in range(21)], c, 21 * s); circ(v, (x + d * 120 * s, y - 214 * s), 20 * s, c)
        for j in range(6): X = x + (-50 + 20 * j) * s; z = 4 * s * math.sin(u * 26 + j) * (1 if toca and (u * 1.5) % 6 // 1 == j else 0); pline(v, [(X, y - 150 * s), (X + z, y), (X * .6 + x * .4, y + 176 * s)], (255, 240, 200), 4 * s)
        rrect(v, x - 122 * s, y - 166 * s, x + 122 * s, y - 142 * s, 10 * s, mix(c, WHITE, .2)); ell(v, (x, y + 206 * s), 86 * s, 42 * s, mix(c, INK, .25)); ell(v, (x, y + 194 * s), 80 * s, 34 * s, c)
    layer(im, q, f)
def lirac(im, x, y, s, n, u=0.0, novo=None, ins=0.0, nomes=False):
    """constelação da Lira com n estrelas acesas; novo = progresso da última; ins = desenho da lira por trás"""
    k = 92 * s; pt = [(x + a * k, y + b * k) for a, b in LYR]
    if ins > 0: lyra(im, x - .1 * k, y - .1 * k, 1.55 * s, ins, u)
    for a, b in LLN: on = max(a, b) < n; line(im, pt[a], pt[b], (150, 170, 240) if on else (64, 70, 130), (5 if on else 2.5) * s)
    for j, p in enumerate(pt):
        on = j < n; q = back(clamp(novo)) if novo is not None and j == n - 1 else 1
        if not on: circ(im, p, 15 * s, PLACA); circ(im, p, 15 * s, (120, 128, 190), 4 * s); continue
        c = PCOL[j]; layer(im, .3, lambda v: circ(v, p, (52 + 6 * math.sin(u * 3 + j)) * s * q, c)); _E.estr(im, *p, 34 * s * max(.05, q), c, .1 * math.sin(u * 1.5 + j)); circ(im, p, 10 * s * q, WHITE)
        if nomes: T(im, str(j + 1), p[0] + 48 * s, p[1] - 38 * s, int(34 * s), c, 'anton')
# ---------- gente ----------
GL = {'alv': ((236, 202, 174), (40, 36, 70), (52, 34, 32), 'onda', 'laco'), 'mae': ((226, 182, 148), (110, 44, 84), (84, 60, 54), 'coque', 'renda'), 'pai': ((216, 170, 134), (78, 58, 46), (112, 104, 104), 'barba', 'laco'), 'am1': ((166, 112, 76), (30, 84, 104), (32, 24, 26), 'crespo', 'laco'), 'am2': ((236, 198, 164), (92, 60, 110), (150, 92, 50), 'onda', 'laco'), 'am3': ((206, 154, 114), (60, 90, 62), (36, 28, 30), 'liso', 'laco'), 'byr': ((238, 206, 180), (30, 30, 46), (58, 38, 32), 'onda', 'gola'), 'alu': ((150, 100, 70), (84, 90, 210), (30, 24, 28), 'crespo', 'casaco'), 'ami': ((236, 198, 164), (60, 140, 110), (110, 66, 44), 'coque', 'casaco')}
def gl(im, x, y, s=1.0, quem='alv', mood='neutro', t=0.0, dx=0.0, dy=0.0, braco=None):
    """busto (base em y+230s). mood: neutro riso fala triste dorme pensa espanto; braco: 'pena' escreve, 'queixo' pensa, 'peito'"""
    sk, c, hc, est, gol = GL[quem]; dk = mix(sk, INK, .28); y += 2.5 * s * math.sin(t * 2 + ord(quem[1])); hx, hy = x + 10 * dx * s, y - 92 * s + 8 * dy * s
    if est == 'coque': circ(im, (hx, hy - 84 * s), 34 * s, hc); circ(im, (hx, hy - 84 * s), 34 * s, mix(hc, WHITE, .2), 4 * s)
    if est == 'onda': [circ(im, (hx + d * (58 + 6 * (k % 2)) * s, hy + (-30 + 30 * k) * s), 27 * s, hc) for d in (-1, 1) for k in range(3)]
    rrect(im, x - 134 * s, y + 4 * s, x + 134 * s, y + 270 * s, 72 * s, c); rrect(im, x - 28 * s, y - 40 * s, x + 28 * s, y + 30 * s, 12 * s, dk)
    if gol in ('laco', 'gola'):
        poly(im, [(x - 46 * s, y + 4 * s), (x + 46 * s, y + 4 * s), (x + 22 * s, y + 170 * s), (x - 22 * s, y + 170 * s)], (246, 240, 230)); [poly(im, [(x + e * 40 * s, y + 2 * s), (x + e * 88 * s, y + 18 * s), (x + e * 56 * s, y + 96 * s), (x + e * 14 * s, y + 178 * s)], mix(c, INK, .32)) for e in (-1, 1)]
        if gol == 'laco': [poly(im, [(x, y + 24 * s), (x + e * 38 * s, y + 4 * s), (x + e * 38 * s, y + 46 * s)], TINTA if quem != 'alv' else VINHO) for e in (-1, 1)]; circ(im, (x, y + 25 * s), 10 * s, INK)
        else: [poly(im, [(x, y + 40 * s), (x + e * 20 * s, y - 24 * s), (x + e * 66 * s, y + 10 * s)], WHITE) for e in (-1, 1)]
    if gol == 'renda': [circ(im, (x + 46 * s * math.cos(a), y + 12 * s + 30 * s * math.sin(a)), 13 * s, (246, 238, 226)) for a in np.linspace(0, math.pi, 8)]; circ(im, (x, y + 44 * s), 11 * s, GOLD); [poly(im, [(x + e * 134 * s, y + 60 * s), (x + e * 60 * s, y + 10 * s), (x + e * 14 * s, y + 250 * s), (x + e * 134 * s, y + 270 * s)], (70, 58, 96)) for e in (-1, 1)]
    if gol == 'casaco': arc(im, (x, y + 6 * s), 48 * s, 30 * s, 0, 180, mix(c, WHITE, .3), 13 * s); [line(im, (x + e * 16 * s, y + 30 * s), (x + e * 20 * s, y + 92 * s), WHITE, 5 * s) for e in (-1, 1)]
    [circ(im, (hx + e * 66 * s, hy + 6 * s), 14 * s, sk) for e in (-1, 1)] if est != 'onda' else None; ell(im, (hx, hy), 66 * s, 76 * s, sk)
    if est == 'barba': poly(im, [(hx + 66 * s * math.cos(a), hy + 8 * s + (78 + 14 * math.sin(a)) * s * math.sin(a)) for a in np.linspace(0, math.pi, 18)] + [(hx - 44 * s, hy + 22 * s), (hx, hy + 30 * s), (hx + 44 * s, hy + 22 * s)], hc)
    if est == 'crespo': [circ(im, (hx + 62 * s * math.cos(a), hy - 22 * s + 58 * s * math.sin(a)), 25 * s, hc) for a in np.linspace(math.pi, 2 * math.pi, 10)]
    elif est == 'onda': poly(im, [(hx + 72 * s * math.cos(a), hy - 10 * s + 74 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 20)] + [(hx + 58 * s, hy - 14 * s), (hx + 34 * s, hy - 44 * s), (hx - 16 * s, hy - 52 * s), (hx - 50 * s, hy - 16 * s)], hc); [circ(im, (hx + a * s, hy - b * s), 20 * s, hc) for a, b in ((-40, 72), (-8, 84), (26, 82), (52, 64))]
    else: poly(im, [(hx + 70 * s * math.cos(a), hy - 12 * s + 68 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 20)] + [(hx + 46 * s, hy - 36 * s), (hx, hy - 54 * s), (hx - 46 * s, hy - 36 * s)], hc)
    ey = hy + 2 * s; bl = t % 3.7 < .13
    for e in (-1, 1):
        cx = hx + e * 26 * s + 5 * dx * s
        if mood in ('dorme', 'riso') or bl: arc(im, (cx, ey + (7 * s if mood == 'riso' else 0)), 13 * s, 9 * s, *((180, 360) if mood == 'riso' else (0, 180)), INK, 5 * s)
        else: circ(im, (cx, ey), (17 if mood == 'espanto' else 13) * s, WHITE); circ(im, (cx + 5 * dx * s, ey + (3 * dy + (3 if mood == 'triste' else -3 if mood == 'pensa' else 0)) * s), 7.5 * s, INK)
        by = (-36 if mood == 'espanto' else -25) * s; sl = (-10 if mood == 'triste' else 0) * s; line(im, (cx - e * 15 * s, ey + by + sl), (cx + e * 15 * s, ey + by - sl * .5), hc, 6 * s)
    pline(im, [(hx + 4 * dx * s, hy + 4 * s), (hx + (10 + 4 * dx) * s, hy + 24 * s), (hx + (-2 + 4 * dx) * s, hy + 26 * s)], dk, 4 * s); my = hy + 47 * s
    if mood == 'fala': ell(im, (hx, my), 16 * s, (4 + 9 * abs(math.sin(t * 9))) * s, (130, 40, 50))
    elif mood == 'espanto': ell(im, (hx, my), 12 * s, 15 * s, (130, 40, 50))
    elif mood == 'riso': poly(im, [(hx + 24 * s * math.cos(a), my - 6 * s + 18 * s * math.sin(a)) for a in np.linspace(0, math.pi, 14)], (130, 40, 50))
    elif mood == 'triste': arc(im, (hx, my + 10 * s), 16 * s, 9 * s, 190, 350, INK, 5 * s)
    else: arc(im, (hx, my - 5 * s), 15 * s, 7 * s, 10, 170, INK, 5 * s)
    cm = mix(c, INK, .16)
    if braco == 'pena': z = 14 * math.sin(t * 5) * s; h = (x + 118 * s + z, y + 226 * s); pline(im, [(x + 110 * s, y + 70 * s), (x + 176 * s, y + 170 * s), h], cm, 46 * s); circ(im, h, 23 * s, sk); _E.pena(im, h[0] - 6 * s, h[1] + 20 * s, .55 * s, 30 + z * .2)
    if braco == 'queixo': h = (hx + 34 * s, hy + 82 * s); pline(im, [(x + 112 * s, y + 90 * s), (x + 150 * s, y + 190 * s), h], cm, 44 * s); circ(im, h, 23 * s, sk)
    if braco == 'peito': h = (x + 4 * s, y + 100 * s); pline(im, [(x + 116 * s, y + 80 * s), (x + 134 * s, y + 160 * s), h], cm, 44 * s); circ(im, h, 23 * s, sk)
def medal(im, x, y, r, quem, c, t=0.0, mood='neutro'):
    """retrato redondo"""
    v = im.copy(); circ(v, (x, y), r, mix(c, INK, .55)); gl(v, x, y + r * .3, r / 118 * .54, quem, mood, t); m = np.zeros(im.shape[:2], np.uint8); cv2.circle(m, I((x, y)), int(r), 255, -1); im[m > 0] = v[m > 0]; circ(im, (x, y), r, c, 8)
@lru_cache(2)
def _quartop(k=0):
    im = np.zeros((H, W, 3), np.uint8); im[:] = grad((36, 32, 70), (58, 44, 84))
    for x in range(0, W, 120): rrect(im, x, 0, x + 60, 800, 0, (42, 36, 76)); [ell(im, (x + 90, y), 9, 15, (66, 54, 104)) for y in range(60, 800, 110)]
    rrect(im, 1290, 110, 1770, 640, 12, (96, 62, 50)); v = im[134:616, 1314:1746]; v[:] = grad((12, 16, 60), (62, 56, 128), 482)[:, :432]; r = np.random.RandomState(3); [circ(im, (r.uniform(1320, 1740), r.uniform(140, 560)), r.uniform(1, 3.4), WHITE) for _ in range(46)]; line(im, (1530, 130), (1530, 620), (96, 62, 50), 13); line(im, (1310, 370), (1750, 370), (96, 62, 50), 13)
    rrect(im, 90, 180, 520, 610, 8, (92, 58, 46)); [rrect(im, 108, 196 + 140 * j, 502, 316 + 140 * j, 4, (40, 26, 40)) for j in range(3)]
    for j in range(3):
        X = 116
        while X < 474: w = r.randint(20, 40); hh = r.randint(74, 108); rrect(im, X, 316 + 140 * j - hh, X + w - 3, 316 + 140 * j, 3, ((150, 60, 70), (70, 100, 150), (196, 150, 80), (90, 120, 90), (130, 90, 150))[r.randint(5)]); X += w
    return im
def quartop(im, u=0.0, mesa=True, lx=1420, ly=250):
    """quarto de estudante: estante, janela com lua e mesa com vela"""
    im[:] = _quartop(); lua(im, lx, ly, 46, u); line(im, (1530, 130), (1530, 620), (96, 62, 50), 13); line(im, (1310, 370), (1750, 370), (96, 62, 50), 13)
def mesap(im, u=0.0, y=720, vela=1240): bgfill(im, (110, 68, 48), y); bgfill(im, (140, 90, 62), y - 14, y + 8); _E.velaz(im, vela, y + 40, .62, u, .7); _E.folhav(im, 1020, y + 50, .8, -76); [rrect(im, 560 + 12 * k, y - 26 - 30 * k, 760 - 9 * k, y + 2 - 30 * k, 4, c) for k, c in enumerate(((150, 60, 70), (70, 100, 150), (196, 150, 80)))]
# ---------- as três comparações ----------
@lru_cache(3)
def _dunas(k=0):
    im = np.array(grad((250, 176, 104), (255, 226, 170), H)) if k == 0 else np.array(grad((40, 30, 84), (196, 104, 96), H))
    for j, (y, c) in enumerate(((560, (222, 156, 96)), (660, (206, 136, 80)), (770, (180, 110, 64)))): c = c if k == 0 else mix(c, (40, 24, 70), .45); poly(im, [(-10, H + 10)] + [(x, y + 60 * math.sin(x / (250 + 60 * j) + 2 * j) + 18 * math.sin(x / 90 + j)) for x in range(-10, W + 40, 20)] + [(W + 10, H + 10)], c)
    return im
def dunas(im, u=0.0, k=0): im[:] = _dunas(k); [layer(im, .35, lambda v, j=j: ell(v, ((j * 271 + u * 150) % (W + 200) - 100, 620 + 37 * (j % 6) + 10 * math.sin(u + j)), 60, 5, (255, 236, 200))) for j in range(12)]
def cam(im, x, y, s=1.0, t=0.0, d=1, anda=1.0):
    """caminhante coberto de poeira: capa, chapéu e cajado; pés em y"""
    a = math.sin(t * 5) * anda; c = (120, 82, 74); po = (214, 176, 128); [(line(im, (x, y - 110 * s), (x + e * a * 42 * s, y - 6 * s), (70, 48, 50), 24 * s), ell(im, (x + e * a * 42 * s + 10 * d * s, y - 6 * s), 24 * s, 10 * s, (48, 34, 38))) for e in (-1, 1)]; line(im, (x + d * (74 + 16 * a) * s, y), (x + d * 66 * s, y - 280 * s), (100, 66, 44), 10 * s)
    poly(im, [(x - 40 * s, y - 262 * s), (x + 40 * s, y - 262 * s), (x + (70 + 8 * a) * s, y - 70 * s), (x - (86 + 10 * a) * s, y - 62 * s)], c); [circ(im, (x + e * s, y - f * s), g * s, mix(c, po, .7)) for e, f, g in ((-40, 90, 12), (20, 110, 9), (-10, 160, 8), (44, 84, 10), (-54, 130, 7))]; pline(im, [(x + 16 * d * s, y - 230 * s), (x + 50 * d * s, y - 190 * s), (x + 68 * d * s, y - 204 * s)], mix(c, INK, .2), 22 * s); circ(im, (x + 68 * d * s, y - 204 * s), 11 * s, SKINS[1])
    circ(im, (x + 4 * d * s, y - 292 * s), 38 * s, SKINS[1]); poly(im, [(x - 40 * s, y - 280 * s), (x + 42 * s, y - 280 * s), (x + 24 * s, y - 246 * s), (x - 24 * s, y - 246 * s)], (150, 60, 66)); ell(im, (x, y - 312 * s), 74 * s, 13 * s, (84, 56, 48)); rrect(im, x - 36 * s, y - 356 * s, x + 36 * s, y - 310 * s, 16 * s, (84, 56, 48)); circ(im, (x + 22 * d * s, y - 294 * s), 5 * s, INK)
    for j in range(5): q = (t * .8 + j / 5) % 1; layer(im, .5 * (1 - q) * anda, lambda v, q=q, j=j: circ(v, (x - d * (30 + 120 * q) * s, y - (6 + 30 * q + 8 * (j % 3)) * s), (10 + 22 * q) * s, po))
def pesad(im, x, y, s, t, q):
    """nuvem de pesadelo que se desfaz (q 0 inteira, 1 sumiu)"""
    if q >= .98: return
    def f(v):
        for k, (a, b, r) in enumerate(((-150, 10, 100), (-60, -60, 110), (60, -70, 112), (150, 0, 104), (0, 30, 130), (-90, 60, 90), (100, 60, 90))): e = q * 330; ang = math.atan2(b, a); circ(v, (x + (a + e * math.cos(ang)) * s, y + (b + e * math.sin(ang) + 6 * math.sin(t * 2 + k)) * s), r * s * (1 - .55 * q), mix((60, 34, 86), (104, 50, 110), k / 7))
        if q < .5: [poly(v, [(x + e * 40 * s, y - 34 * s), (x + e * 110 * s, y - 62 * s), (x + e * 96 * s, y - 14 * s), (x + e * 60 * s, y - 4 * s)], (255, 110, 90)) for e in (-1, 1)]; pline(v, [(x + (-90 + 22.5 * k) * s, y + (54 + 14 * (k % 2)) * s) for k in range(9)], (255, 110, 90), 9 * s)
    layer(im, 1 - q, f)
# ---------- visão, lousa e bosque ----------
def visao(im, x, y, s=1.0, t=0.0, q=1.0, d=1):
    """a moça sonhada: silhueta de véu e estrelas, sem rosto"""
    if q <= .02: return
    w = lambda k: 10 * math.sin(t * 1.4 + k * .5) * s
    def f(v):
        veu = [(x - 60 * s, y - 300 * s), (x, y - 336 * s), (x + 60 * s, y - 300 * s)] + [(x + (74 + 13 * k) * s + w(k), y + (-250 + 52 * k) * s) for k in range(11)] + [(x - (74 + 13 * k) * s + w(k + 3), y + (-250 + 52 * k) * s) for k in range(10, -1, -1)]; layer(v, .34, lambda z: poly(z, veu, (160, 186, 255))); pline(v, veu + veu[:1], (206, 220, 255), 4 * s)
        layer(v, .55, lambda z: (poly(z, [(x - 74 * s, y - 120 * s), (x + 74 * s, y - 120 * s), (x + 128 * s, y + 262 * s), (x - 128 * s, y + 262 * s)], (214, 224, 255)), rrect(z, x - 20 * s, y - 190 * s, x + 20 * s, y - 110 * s, 10 * s, (228, 234, 255)))); ell(v, (x, y - 232 * s), 50 * s, 60 * s, (232, 238, 255))
        R_ = [(0, -300), (52, -250), (44, -180), (90, -110), (118, 60), (142, 250), (0, 270), (-142, 250), (-118, 60), (-90, -110), (-44, -180), (-52, -250)]; pts = [(x + a * s, y + b * s) for a, b in R_]; [circ(v, p, (7 + 3 * math.sin(t * 3 + j)) * s, LUZ) for j, p in enumerate(pts)]
        [_E.estr(v, x + a * s, y + b * s, r * s, LUZ, t * .3 + a) for a, b, r in ((-36, -302, 14), (0, -318, 19), (36, -302, 14))]
    [layer(im, .07 * q, lambda v, g=g: ell(v, (x, y - 40 * s), (120 + 38 * g) * s, (240 + 26 * g) * s, (140, 160, 250))) for g in range(6)]; layer(im, q, f)
def lousa(im, x, y, s=1.0, lin=(), qs=(), prata=0.0, cz=True, fl=False):
    """pedra com epitáfio (base em y); lin = linhas, qs = opacidade de cada uma; prata = brilho da lua"""
    c = mix((112, 118, 146), PRATA, .55 * prata)
    if cz: rrect(im, x - 15 * s, y - 640 * s, x + 15 * s, y - 380 * s, 4, (118, 80, 60)); rrect(im, x - 84 * s, y - 582 * s, x + 84 * s, y - 554 * s, 4, (118, 80, 60))
    [layer(im, .06 * prata, lambda v, g=g: circ(v, (x, y - 200 * s), (260 + 36 * g) * s, PRATA)) for g in range(5)] if prata > .02 else None
    P_ = lambda g: [(x - (240 - g) * s, y)] + [(x + (240 - g) * s * math.cos(a), y - 260 * s - (150 - g) * s * math.sin(a)) for a in np.linspace(math.pi, 0, 24)] + [(x + (240 - g) * s, y)]; poly(im, P_(0), mix(c, INK, .35)); poly(im, P_(16), c); poly(im, P_(34), mix(c, INK, .12), 4 * s)
    n = len(lin); [T(im, l, x, y - (236 - (k - (n - 1) / 2) * 92) * s, int(74 * s), TINTA, 'anton', q, maxw=int(390 * s)) for k, (l, q) in enumerate(zip(lin, qs))]
    ell(im, (x, y + 6 * s), 300 * s, 26 * s, (24, 56, 52)); [line(im, (x + a * s, y + 8 * s), (x + (a + 8 * (-1) ** k) * s, y - (20 + 8 * (k % 3)) * s), (44, 104, 80), 6 * s) for k, a in enumerate(range(-280, 290, 36))]
    if fl: [(line(im, (x + a * s, y + 10 * s), (x + a * s, y - 50 * s), LEAF, 6 * s), _E.flor(im, x + a * s, y - 58 * s, 20 * s, cc, a)) for a, cc in ((-262, LILAC), (262, (240, 160, 190)), (-218, YELLOW))]
def bosque(im, u=0.0, ab=0.0, alto=True):
    """árvores escuras dos dois lados; ab 0 fecha o céu, 1 abre os ramos"""
    e = eio(ab)
    for d in (-1, 1):
        for k, (X, w) in enumerate(((880, 64), (640, 46))):
            x = 960 + d * (X + 30 * e); c = mix((16, 34, 46), (24, 56, 62), k * .6); line(im, (x, H), (x - d * 20, 200), mix(c, (40, 26, 34), .5), w)
            if alto:
                for j in range(3): tx = x - d * lerp(520 - 150 * j - 60 * k, 110 - 20 * j, e); ty = lerp(170 + 100 * j, 60 + 150 * j, e) + 6 * math.sin(u * 1.3 + j + k); pline(im, [(x, 420 + 90 * j), (lerp(x, tx, .5), ty + 70), (tx, ty)], mix(c, (40, 26, 34), .5), 20 - 4 * j); [_copa(im, lerp(x, tx, g), ty + 40 * (1 - g), 88 - 12 * j, mix(c, (40, 90, 84), .25 * g)) for g in (.45, 1)]
# ---------- papel e som dos versos ----------
def perg(im, x, y, w, h, lin, u, ats, size=44, hl=None, tit=None, q=None):
    """pergaminho com versos: lin linhas, ats instantes; hl = {linha: (instante, cor)}"""
    qq = P(u, .1) if q is None else q
    def f(v):
        rrect(v, x - w / 2 + 10, y - h / 2 + 12, x + w / 2 + 10, y + h / 2 + 12, 10, (6, 8, 28)); rrect(v, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 10, PAPEL); [rrect(v, x - w / 2 - 14, y + e * h / 2 - 15, x + w / 2 + 14, y + e * h / 2 + 15, 15, (214, 186, 132)) for e in (-1, 1)]
        if tit: T(v, tit, x, y - h / 2 + 52, 32, VINHO, 'bold')
    layer(im, qq, f); n = len(lin); lh = size * 1.55; y0 = y - (n - 1) * lh / 2 + (22 if tit else 0)
    for k, l in enumerate(lin):
        if not l: continue
        a = P(u, ats[k]) * qq
        if hl and k in hl: z = P(u, hl[k][0]); layer(im, .5 * z, lambda v, k=k: rrect(v, x - w / 2 + 30, y0 + k * lh - size * .72, x + w / 2 - 30, y0 + k * lh + size * .72, 10, hl[k][1]))
        T(im, l, x, y0 + k * lh, size, TINTA, 'med', a, maxw=w - 80)
def sil_(im, sil, x, y, u, at, passo=.22, w=128, sz=52, c=CYAN, fora=1):
    """caixas de sílabas poéticas numeradas; as últimas `fora` não contam"""
    n = len(sil) - fora; X = x - (len(sil) - 1) * w / 2
    for k, z in enumerate(sil):
        q = P(u, at + passo * k, .3)
        if q <= .02: continue
        ok = k < n; f = lambda v, k=k, z=z, ok=ok: (rrect(v, X + k * w - w * .46, y - 50, X + k * w + w * .46, y + 50, 14, c if ok else (70, 74, 110)), T(v, z, X + k * w, y, sz, INK if ok else GREY, 'bold', maxw=int(w * .84)), T(v, str(k + 1) if ok else 'x', X + k * w, y + 82, 38, c if ok else GREY, 'anton')); layer(im, q, f)
def fio_(im, a, b, u, q=1.0, c=LUZ): pline(im, [(lerp(a[0], b[0], k / 24 * q), lerp(a[1], b[1], k / 24 * q) + 46 * math.sin(math.pi * k / 24) + 5 * math.sin(u * 3 + k * .7)) for k in range(25)], c, 6) if q > .03 else None
def flecha(im, a, b, c, q, th=9): arrow(im, a, lp2(a, b, q), c, th, 30) if q > .05 else None
