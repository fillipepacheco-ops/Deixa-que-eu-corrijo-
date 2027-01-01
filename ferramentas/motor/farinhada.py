# Desenhos de "Farinha" (Djavan, PAS 2): mandioca, cozinha e forró. Fundos: toal (toalha xadrez, 5 cores), coz (cozinha nordestina: manhã, tarde, noite), quint (quintal: dia, tarde, noite), casaf (casa de farinha), apto (apartamento na cidade, dia e noite), chao_ (corte do solo).
# macax (mandioca com rosto, braços e pernas: 6 humores, 7 poses, chapéu de palha ou de formatura), pem (pé de mandioca com raízes que crescem), folhm (folha), raizm (raiz inteira ou descascada), cuia e seisc (seis cuias de progresso), montef (monte de farinha), cai (farinha caindo), sacof (saco de pano),
# pacm (pacote com barbante e etiqueta), pratf (feijão com farinha), tigela (pirão, mingau), ralo, prensa, penei, forno, fogaob (fogão a lenha), corpof (corpo com farinha nas veias), nove (nove estados do Nordeste), gch (gente com chapéu de palha), trio_ (sanfona, zabumba e triângulo), sombf.
# Uso: from base import *; from farinhada import *. Servem para Histórias da fome, Comedores de batata, Jack Soul Brasileiro, obras de comida, roça, família, migração e Nordeste.
from base import *
import engine as _E
from defunto import gm, GM, placa, pl, balao, risca
CREME, PALHA, BARRO, TERRA, FOLHA, VINHO = (252, 240, 214), (238, 198, 122), (186, 88, 50), (98, 52, 36), (70, 146, 78), (94, 24, 44)
FAR, FAR2, CASCA, POLPA, ROSA = (252, 238, 198), (226, 196, 136), (140, 88, 56), (254, 246, 228), (250, 150, 180)
GM.update({
 'meni': dict(sk=(150, 98, 68), c=(250, 196, 64), pc=(58, 110, 150), hc=(30, 20, 22), hd=1.28, afro=1, mod=1, desc=1),
 'adu': dict(sk=(134, 86, 60), c=(226, 96, 62), pc=(52, 62, 96), hc=(28, 20, 24), afro=1, mod=1),
 'mae': dict(sk=(128, 82, 58), c=(214, 72, 110), pc=(214, 72, 110), hc=(50, 38, 42), saia=1, cq=1, col=1),
 'maev': dict(sk=(128, 82, 58), c=(214, 72, 110), pc=(214, 72, 110), hc=(206, 200, 204), saia=1, cq=1, xale=(252, 226, 180)),
 'tio': dict(sk=(160, 108, 76), c=(240, 226, 196), pc=(122, 88, 60), hc=(52, 38, 34), big=1, desc=1),
 'viz': dict(sk=(196, 140, 100), c=(64, 160, 150), pc=(64, 160, 150), hc=(70, 42, 34), saia=1, longo=1),
 'cabra': dict(sk=(140, 92, 64), c=(206, 190, 154), pc=(118, 98, 78), hc=(34, 26, 26), desc=1, rasg=1),
 'avo': dict(sk=(150, 100, 72), c=(120, 150, 92), pc=(120, 150, 92), hc=(220, 216, 218), saia=1, cq=1, xale=(240, 214, 170)),
 'cient': dict(sk=(222, 176, 140), c=(244, 246, 250), pc=(70, 84, 120), hc=(66, 46, 40), ocl=1, mod=1),
 'povo1': dict(sk=(96, 62, 44), c=(70, 130, 190), pc=(70, 70, 90), hc=(24, 18, 20), afro=1, mod=1), 'povo2': dict(sk=(226, 180, 146), c=(150, 90, 170), pc=(150, 90, 170), hc=(120, 70, 40), saia=1, longo=1)})
def halo_(im, x, y, r, a=.5, c=(255, 226, 150)): layer(im, a * .5, lambda v: circ(v, (x, y), r, c)); layer(im, a * .5, lambda v: circ(v, (x, y), r * .7, c))
def palha(im, x, y, s=1.0, a=0, c=PALHA): f = lambda p: xf(p, x, y, s, a); poly(im, f([(-34, 0), (-28, -34), (-12, -44), (12, -44), (28, -34), (34, 0)]), c); poly(im, f([(-78, 6), (-40, -8), (40, -8), (78, 6), (40, 14), (-40, 14)]), mix(c, INK, .12)); pline(im, f([(-33, -6), (0, -2), (33, -6)]), (150, 50, 40), 7 * s)
def gch(im, x, y, s=1.0, q='tio', pose='pe', t=0.0, mood='riso', d=1, **k): gm(im, x, y, s, q, pose, t, mood, d, **k); hd = GM[q].get('hd', 1); palha(im, x + 3 * d * s, y - (340 + 30 * (hd - 1)) * s + 1.8 * math.sin(t * 2.2 + x * .013) * s, s * 1.02 * hd)
# ---------- farinha ----------
@lru_cache(8)
def _gr(n, sd): r = np.random.RandomState(sd); return [(r.uniform(-1, 1), r.uniform(0, 1), r.randint(0, 3)) for _ in range(n)]
def montef(im, x, y, w, h, c=FAR, n=40):
    """monte de farinha: base em y"""
    if h < 2: return
    pts = [(x + w / 2 * k, y - h * (1 - abs(k) ** 1.6) ** .9) for k in np.linspace(-1, 1, 25)]; poly(im, pts, c); poly(im, [(x + w / 2 * k, y - h * (1 - abs(k) ** 1.6) ** .9) for k in np.linspace(.05, 1, 14)] + [(x + w * .16, y)], mix(c, FAR2, .55))
    for a, b, k in _gr(n, 3): yy = h * (1 - abs(a) ** 1.6) ** .9 * b; circ(im, (x + w / 2 * a * .94, y - yy * .94), 2 + k, (FAR2, WHITE, (206, 168, 104))[k])
def cai(im, x, w, y0, y1, t, n=46, v=520, c=FAR):
    """farinha caindo"""
    for a, b, k in _gr(n, 5): q = (b + t * v / max(1, y1 - y0) * (.8 + .2 * k)) % 1; circ(im, (x + a * w / 2 * (.6 + .4 * q), y0 + (y1 - y0) * q), 2.5 + 1.3 * k, (c, WHITE, FAR2)[k])
def cuia(im, x, y, s=1.0, q=1.0, c=(150, 82, 42), num=None, cn=YELLOW, a=1.0):
    """cuia de cabaça (boca em y)"""
    layer(im, .25, lambda v: ell(v, (x, y + 108 * s), 96 * s, 14 * s, INK)); ell(im, (x, y), 130 * s, 32 * s, mix(c, INK, .45))
    if q > .02: montef(im, x, y + 16 * s, 236 * s, 96 * s * q + 6 * s)
    poly(im, [(x + 130 * s * math.cos(z), y + (108 if math.sin(z) > 0 else 0) * s * math.sin(z) + 2) for z in np.linspace(0, math.pi, 30)], c); pline(im, [(x + 130 * s * math.cos(z), y + 32 * s * math.sin(z)) for z in np.linspace(0, math.pi, 24)], mix(c, WHITE, .3), 7 * s)
    [line(im, (x + (k - 3) * 30 * s - 8 * s, y + 46 * s + 5 * s * (3 - abs(k - 3))), (x + (k - 3) * 30 * s + 8 * s, y + 58 * s + 5 * s * (3 - abs(k - 3))), mix(c, WHITE, .35), 4 * s) for k in range(7)] if num is None else (circ(im, (x, y + 66 * s), 31 * s, cn), T(im, str(num), x, y + 66 * s, int(42 * s), INK, 'anton'))
def seisc(im, n, y=790, x=960, u=9.0, s=.50, gap=170):
    for k in range(6):
        on = k < n; q = eo(ramp(u, .9, .8)) if k == n - 1 else float(on); X = x + (k - 2.5) * gap
        if k == n - 1 and .7 < u < 1.9: cai(im, X, 60 * s, y - 130 * s - 40, y - 10, u, 18, 360)
        cuia(im, X, y, s, q, num=k + 1, cn=PCOL[k] if on else (150, 124, 110))
def stopc(num):
    def fn(im, u, w):
        u += .8; c = PCOL[num - 1]; toal(im, (1, 0, 3, 4, 2, 5)[num - 1]); rrect(im, 250, 150, 1670, 660, 46, (40, 18, 26)); rrect(im, 250, 150, 1670, 660, 46, c, 8); rrect(im, 272, 172, 1648, 638, 34, mix(c, INK, .5), 3)
        pop(im, f'CUIA {num}', 960, 275, 120, c, u, .3); pop(im, STOPS[num - 1], 960, 480, 150, WHITE, u, .7, maxw=1300); seisc(im, num, 755, 960, u)
    return fn
# ---------- planta ----------
def folhm(im, x, y, r, a=0, c=FOLHA):
    """folha de mandioca: sete dedos"""
    for k in range(7): z = math.radians(a - 90 + (k - 3) * 36); L = r * (1 - .08 * abs(k - 3)); px, py = -math.sin(z), math.cos(z); m = (x + L * .55 * math.cos(z), y + L * .55 * math.sin(z)); poly(im, [(x, y), (m[0] + px * r * .13, m[1] + py * r * .13), (x + L * math.cos(z), y + L * math.sin(z)), (m[0] - px * r * .13, m[1] - py * r * .13)], c if k % 2 else mix(c, WHITE, .12)); line(im, (x, y), (x + L * .85 * math.cos(z), y + L * .85 * math.sin(z)), mix(c, INK, .25), max(1, r * .03))
def raizm(im, x, y, s=1.0, a=0, L_=260, w=44, desc=0.0, corte=False):
    """raiz deitada a partir de (x,y); desc 0..1 descasca"""
    f = lambda p: xf(p, x, y, s, a); X = np.linspace(0, 1, 18); R = [w * (.45 + .55 * math.sin(min(1, z * 3.4) * math.pi / 2)) * (1 - max(0, z - .5) * 1.75) for z in X]; top = [(L_ * z, -r) for z, r in zip(X, R)]; bot = [(L_ * z, r) for z, r in zip(X, R)]; poly(im, f(top + bot[::-1]), CASCA); poly(im, f([(L_ * z, r * .35) for z, r in zip(X, R)] + bot[::-1]), mix(CASCA, INK, .18))
    [line(im, *f([(L_ * z, -w * .5), (L_ * z + 8, -w * .1)]), mix(CASCA, INK, .35), 3 * s) for z in (.2, .42, .6)]
    if desc > .03: n = max(2, int(18 * desc)); poly(im, f([(L_ * z, -r * .9) for z, r in zip(X[:n], R[:n])] + [(L_ * z, r * .9) for z, r in zip(X[:n], R[:n])][::-1]), POLPA)
    if corte: ell(im, f([(4, 0)])[0], 13 * s, w * .5 * s, POLPA, a); ell(im, f([(4, 0)])[0], 5 * s, w * .2 * s, (236, 214, 170), a)
def pem(im, x, y, s=1.0, t=0.0, q=1.0, raiz=1.0, nf=7):
    """pé de mandioca: caule na terra em y, raízes abaixo"""
    if raiz > .03: [raizm(im, x + 10 * s * (k - 2), y + 14 * s, s * .8 * raiz, a, L_=lg) for k, (a, lg) in enumerate(((152, 230), (122, 250), (88, 236), (58, 250), (28, 226)))]
    h = 330 * s * q; sw = 8 * s * math.sin(t * 1.3 + x)
    for d in (-1, 0, 1):
        tp = (x + d * 92 * s * q + sw, y - h * (1 - .16 * abs(d))); md = (x + d * 20 * s, y - h * .45); pline(im, [(x, y + 10 * s), md, tp], (126, 92, 62), 13 * s)
        for k in range(nf // 2 + (d == 0)): a = math.radians(-90 + d * 24 + (k - 1.2) * 62 + 5 * math.sin(t * 1.6 + k + d)); L = 96 * s * q; b = lp2(tp, md, .12 * k); p = (b[0] + L * math.cos(a), b[1] + L * math.sin(a)); line(im, b, p, (176, 70, 70), 5 * s); folhm(im, *p, 82 * s * q, math.degrees(a) + 90, mix(FOLHA, (36, 110, 70), (k % 3) / 2))
PM = {'pe': ((-96, 50), (96, 50)), 'vit': ((-112, -120), (112, -120)), 'fala': ((-96, 50), (120, -40)), 'cint': ((-62, 40), (62, 40)), 'aponta': ((-96, 50), (150, -70)), 'acena': ((-96, 50), (110, -130)), 'abraca': ((-130, 0), (130, 0))}
def macax(im, x, y, s=1.0, mood='riso', t=0.0, pose='pe', hat=None, anda=0.0, inc=0.0, folhas=True):
    """macaxeira com rosto (pés em y)"""
    y -= 176 * s; y += 5 * s * math.sin(t * 3); R_ = lambda p: xf([p], x, y, s, inc + 2 * math.sin(t * 1.7))[0]; dk = mix(CASCA, INK, .4)
    layer(im, .22, lambda v: ell(v, (x, y + 178 * s), 90 * s, 13 * s, INK))
    for e in (-1, 1): a = 22 * math.sin(t * 7 + (e > 0) * math.pi) * anda; pline(im, [R_((e * 22, 92)), R_((e * 26 + a * .4, 132)), R_((e * 28 + a, 168))], dk, 15 * s); ell(im, R_((e * 28 + a + 10, 171)), 26 * s, 11 * s, INK, inc)
    if folhas and not hat: [folhm(im, *R_((d * 44, -196 + 14 * abs(d))), 62 * s, d * 46 + 5 * math.sin(t * 2 + d)) for d in (-1, 1, 0)]; line(im, R_((0, -130)), R_((0, -190)), (126, 92, 62), 14 * s)
    def arm(k): e = (-1, 1)[k]; h = PM[pose][k]; h = (h[0], h[1] + 6 * math.sin(t * 4 + k) * (pose != 'pe')); pline(im, [R_((e * 56, -4)), R_(((e * 60 + h[0]) / 2 + e * 20, (0 + h[1]) / 2 + 16)), R_(h)], dk, 15 * s); circ(im, R_(h), 15 * s, POLPA)
    arm(0); arm(1); Y = np.linspace(-138, 122, 22); Wd = [66 * math.sin(min(1, (z + 150) / 90) * math.pi / 2) * (1 - max(0, z - 10) / 112 * .62) for z in Y]; B = [R_((-w, z)) for z, w in zip(Y, Wd)] + [R_((w, z)) for z, w in zip(Y[::-1], Wd[::-1])]; poly(im, B, CASCA); poly(im, [R_((w * .45, z)) for z, w in zip(Y, Wd)] + [R_((w, z)) for z, w in zip(Y[::-1], Wd[::-1])], mix(CASCA, INK, .16)); [line(im, R_((a, b)), R_((a + 22, b + 5)), mix(CASCA, INK, .36), 4 * s) for a, b in ((-50, 52), (-24, 84), (14, 62), (20, -112), (-44, -104))]
    ell(im, R_((0, -30)), 50 * s, 54 * s, POLPA, inc)
    bl = t % 3.4 < .12
    for e in (-1, 1):
        q = (e * 20, -40)
        if bl or mood == 'dorme': pline(im, [R_((q[0] - 10, q[1])), R_((q[0], q[1] + 5)), R_((q[0] + 10, q[1]))], INK, 5 * s)
        else: circ(im, R_((q[0] + 2 * math.sin(t * .9), q[1])), (11 if mood == 'medo' else 9) * s, INK); circ(im, R_((q[0] + 3, q[1] - 4)), 3.4 * s, WHITE)
        z = {'raiva': -e * 7, 'medo': e * 6, 'triste': e * 7}.get(mood); line(im, R_((q[0] - 12, q[1] - 20 - z)), R_((q[0] + 12, q[1] - 20 + z)), INK, 5 * s) if z is not None else None
        ell(im, R_((e * 36, -18)), 9 * s, 6 * s, (248, 176, 150)) if mood in ('riso', 'fala') else None
        if hat == 'prof': circ(im, R_(q), 18 * s, (40, 60, 120), 4 * s)
    if mood in ('riso', 'fala'): h_ = 16 if mood == 'riso' else 6 + 12 * abs(math.sin(t * 8)); poly(im, [R_((18 * math.cos(a), -16 + h_ * math.sin(a))) for a in np.linspace(0, math.pi, 14)], (120, 24, 34))
    elif mood == 'medo': ell(im, R_((0, -6)), 8 * s, 10 * s, (120, 24, 34))
    elif mood == 'neutro': line(im, R_((-10, -8)), R_((10, -8)), INK, 5 * s)
    else: pline(im, [R_((14 * math.cos(a), -2 - 9 * math.sin(a))) for a in np.linspace(0, math.pi, 12)], INK, 5 * s)
    if hat == 'palha': palha(im, *R_((0, -116)), s * 1.5, inc)
    elif hat == 'prof': poly(im, [R_(p) for p in ((-44, -128), (44, -128), (40, -96), (-40, -96))], (40, 44, 84)); poly(im, [R_(p) for p in ((-86, -136), (0, -166), (86, -136), (0, -108))], (54, 60, 110)); pline(im, [R_((0, -136)), R_((66, -126)), R_((68, -84 + 4 * math.sin(t * 4)))], YELLOW, 5 * s); circ(im, R_((68, -80)), 8 * s, YELLOW)
# ---------- objetos ----------
def sacof(im, x, y, s=1.0, tx='FARINHA', a=0, c=(240, 226, 196), sub=''):
    f = lambda p: xf(p, x, y, s, a); layer(im, .22, lambda v: ell(v, (x, y + 4 * s), 120 * s, 16 * s, INK)); poly(im, f([(-96, 0), (-118, -70), (-108, -170), (-40, -222), (40, -222), (108, -170), (118, -70), (96, 0)]), c); poly(im, f([(30, 0), (52, -100), (34, -222), (40, -222), (108, -170), (118, -70), (96, 0)]), mix(c, INK, .1)); poly(im, f([(-40, -222), (-72, -280), (-30, -268), (0, -292), (30, -268), (72, -280), (40, -222)]), mix(c, WHITE, .25)); pline(im, f([(-44, -222), (0, -214), (44, -222)]), (176, 62, 48), 13 * s); pline(im, f([(30, -218), (64, -190), (54, -166)]), (176, 62, 48), 6 * s)
    T(im, tx, x, y - 104 * s, int(58 * s), (150, 46, 40), 'anton', maxw=int(190 * s)) if tx else None; T(im, sub, x, y - 52 * s, int(28 * s), TERRA, 'bold', maxw=int(180 * s)) if sub else None
def pacm(im, x, y, s=1.0, q=0.0, t=0.0, l1='DE: MÃE', l2='ALAGOAS'):
    """pacote de papel pardo com barbante; q abre a tampa e mostra o saco"""
    c = (206, 156, 100); layer(im, .25, lambda v: ell(v, (x, y + 4 * s), 210 * s, 18 * s, INK))
    if q > .03: poly(im, [(x - 190 * s, y - 250 * s), (x + 190 * s, y - 250 * s), (x + 170 * s, y - 226 * s), (x - 170 * s, y - 226 * s)], mix(c, INK, .5)); sacof(im, x, y - (40 + 150 * q) * s, s * .95)
    rrect(im, x - 200 * s, y - 250 * s, x + 200 * s, y, 8 * s, c); rrect(im, x + 110 * s, y - 250 * s, x + 200 * s, y, 8 * s, mix(c, INK, .1))
    if q > .03: [poly(im, [(x + e * 200 * s, y - 250 * s), (x + e * 8 * s, y - 250 * s), (x + e * (8 + 250 * q) * s, y - (250 + 60 * q) * s), (x + e * (200 + 110 * q) * s, y - (250 + 46 * q) * s)], mix(c, WHITE, .15)) for e in (-1, 1)]
    line(im, (x - 200 * s, y - 92 * s), (x + 200 * s, y - 92 * s), (240, 226, 190), 7 * s); line(im, (x - 120 * s, y - 250 * s), (x - 120 * s, y), (240, 226, 190), 7 * s); [ell(im, (x - 120 * s + e * 26 * s, y - 92 * s - 10 * s), 24 * s, 12 * s, (240, 226, 190), e * 24) for e in (-1, 1)]; circ(im, (x - 120 * s, y - 92 * s), 9 * s, (214, 190, 150))
    rrect(im, x - 66 * s, y - 226 * s, x + 176 * s, y - 112 * s, 6 * s, WHITE); T(im, l1, x + 55 * s, y - 194 * s, int(44 * s), VINHO, 'anton', maxw=int(220 * s)); T(im, l2, x + 55 * s, y - 144 * s, int(38 * s), INK, 'anton', maxw=int(220 * s))
def pratf(im, x, y, s=1.0, q=1.0, t=0.0, chuva=False):
    """prato de feijão com farinha por cima"""
    layer(im, .25, lambda v: ell(v, (x, y + 52 * s), 190 * s, 20 * s, INK)); ell(im, (x, y + 14 * s), 220 * s, 62 * s, (214, 224, 232)); ell(im, (x, y), 220 * s, 60 * s, WHITE); ell(im, (x, y), 196 * s, 50 * s, (64, 124, 176), 0); ell(im, (x, y), 184 * s, 46 * s, WHITE); ell(im, (x, y - 2 * s), 168 * s, 40 * s, (92, 40, 30)); [ell(im, (x + a * 150 * s, y - 2 * s + (b - .5) * 52 * s * (1 - a * a) ** .5), 13 * s, 8 * s, (124, 58, 42) if k else (150, 76, 52), 40 * k) for a, b, k in _gr(34, 8)]
    if q > .02: montef(im, x + 20 * s, y + 10 * s, 210 * s * (.5 + .5 * q), 84 * s * q)
    if chuva: cai(im, x + 20 * s, 90 * s, y - 250 * s, y - 50 * s, t, 40)
def tigela(im, x, y, s=1.0, c=(222, 156, 66), t=0.0, cb=(60, 130, 170), vapor=True):
    layer(im, .25, lambda v: ell(v, (x, y + 112 * s), 90 * s, 14 * s, INK)); [layer(im, .35, lambda v, k=k: pline(v, [(x + (k - 1) * 46 * s + 13 * s * math.sin(z * 5 + t * 2.4 + k), y - 40 * s - 120 * s * z) for z in np.linspace(0, 1, 10)], WHITE, 9 * s)) for k in range(3)] if vapor else None
    poly(im, [(x + 136 * s * math.cos(z), y + 106 * s * math.sin(z)) for z in np.linspace(0, math.pi, 26)], cb); rrect(im, x - 50 * s, y + 98 * s, x + 50 * s, y + 114 * s, 5, mix(cb, INK, .3)); ell(im, (x, y), 136 * s, 34 * s, mix(cb, WHITE, .35)); ell(im, (x, y), 122 * s, 28 * s, c); [ell(im, (x + a * 84 * s, y + (b - .5) * 26 * s), 15 * s, 5 * s, mix(c, WHITE, .3)) for a, b, _ in _gr(9, 4)]; pline(im, [(x + 130 * s * math.cos(z), y + 40 * s + 34 * s * math.sin(z)) for z in np.linspace(.35, math.pi - .35, 16)], mix(cb, WHITE, .5), 6 * s)
def ralo(im, x, y, s=1.0, t=0.0):
    rrect(im, x - 150 * s, y - 60 * s, x + 150 * s, y, 8 * s, (140, 92, 56)); circ(im, (x - 30 * s, y - 120 * s), 92 * s, (160, 166, 178)); [circ(im, (x - 30 * s + 78 * s * math.cos(a + t * 5), y - 120 * s + 78 * s * math.sin(a + t * 5)), 5 * s, INK) for a in np.linspace(0, 6.28, 15)[:-1]]; circ(im, (x - 30 * s, y - 120 * s), 24 * s, (96, 100, 114)); line(im, (x - 30 * s, y - 120 * s), (x - 30 * s + 60 * s * math.cos(t * 5), y - 120 * s + 60 * s * math.sin(t * 5)), (96, 100, 114), 12 * s); raizm(im, x + 190 * s, y - 170 * s, .62 * s, 168, desc=1); cai(im, x + 62 * s, 50 * s, y - 110 * s, y - 10 * s, t, 20, 300, POLPA)
def prensa(im, x, y, s=1.0, t=0.0):
    d = 20 * s * (.5 + .5 * math.sin(t * 1.6)); [rrect(im, x + e * 130 * s - 16 * s, y - 250 * s, x + e * 130 * s + 16 * s, y, 4, (120, 76, 48)) for e in (-1, 1)]; rrect(im, x - 156 * s, y - 262 * s, x + 156 * s, y - 226 * s, 6, (150, 98, 60)); rrect(im, x - 15 * s, y - 226 * s, x + 15 * s, y - 130 * s + d, 3, (176, 182, 194)); rrect(im, x - 104 * s, y - 138 * s + d, x + 104 * s, y - 110 * s + d, 5, (150, 98, 60)); rrect(im, x - 96 * s, y - 112 * s + d, x + 96 * s, y - 34 * s, 16 * s, (238, 222, 188)); [line(im, (x - 90 * s, y - 92 * s + d + k * 18 * s), (x + 90 * s, y - 92 * s + d + k * 18 * s), (206, 184, 140), 4 * s) for k in range(3)]; rrect(im, x - 156 * s, y - 34 * s, x + 156 * s, y, 6, (120, 76, 48)); [ell(im, (x + (k - 1.5) * 44 * s, y + 8 * s + 30 * s * ((t * .9 + k * .27) % 1)), 5 * s, 9 * s, (246, 222, 110)) for k in range(4)]
def penei(im, x, y, s=1.0, t=0.0, a=None):
    """peneira de palha balançando"""
    X = x + 14 * s * math.sin(t * 7); cai(im, X, 190 * s, y + 20 * s, y + 150 * s, t, 40, 360); montef(im, x, y + 172 * s, 230 * s, 46 * s); ell(im, (X, y + 8 * s), 150 * s, 46 * s, (150, 96, 50)); ell(im, (X, y), 150 * s, 44 * s, (196, 138, 72)); ell(im, (X, y), 130 * s, 36 * s, (236, 200, 130)); [line(im, (X + k * 22 * s, y - 35 * s * (1 - (k / 6) ** 2) ** .5), (X + k * 22 * s, y + 35 * s * (1 - (k / 6) ** 2) ** .5), (186, 140, 80), 3 * s) for k in range(-5, 6)]; [line(im, (X - 126 * s * (1 - (k / 3.2) ** 2) ** .5, y + k * 11 * s), (X + 126 * s * (1 - (k / 3.2) ** 2) ** .5, y + k * 11 * s), (186, 140, 80), 3 * s) for k in range(-3, 4)]; montef(im, X, y + 10 * s, 150 * s, 34 * s)
def forno(im, x, y, s=1.0, t=0.0):
    """forno de torrar: tacho largo sobre o fogo, com rodo"""
    rrect(im, x - 170 * s, y - 120 * s, x + 170 * s, y, 14 * s, (176, 92, 60)); [line(im, (x - 166 * s, y - k * 30 * s), (x + 166 * s, y - k * 30 * s), (146, 70, 46), 4 * s) for k in (1, 2, 3)]; rrect(im, x - 62 * s, y - 84 * s, x + 62 * s, y, 30 * s, (40, 20, 22)); _E.fire(im, x, y - 8 * s, .9 * s, t); ell(im, (x, y - 124 * s), 200 * s, 40 * s, (70, 66, 76)); ell(im, (x, y - 128 * s), 180 * s, 32 * s, FAR2); montef(im, x, y - 116 * s, 300 * s, 40 * s); z = x + 90 * s * math.sin(t * 2.2); line(im, (z, y - 138 * s), (z + 120 * s, y - 320 * s), (150, 98, 60), 12 * s); rrect(im, z - 40 * s, y - 158 * s, z + 40 * s, y - 136 * s, 4, (150, 98, 60)); [layer(im, .28, lambda v, k=k: pline(v, [(x + (k - 1) * 90 * s + 14 * s * math.sin(q * 5 + t * 2 + k), y - 180 * s - 110 * s * q) for q in np.linspace(0, 1, 9)], WHITE, 10 * s)) for k in range(3)]
def fogaob(im, x, y, s=1.0, t=0.0): rrect(im, x - 190 * s, y - 200 * s, x + 190 * s, y, 12 * s, (232, 222, 206)); rrect(im, x - 204 * s, y - 222 * s, x + 204 * s, y - 192 * s, 8 * s, (182, 96, 66)); rrect(im, x - 80 * s, y - 140 * s, x + 80 * s, y - 10 * s, 50 * s, (44, 24, 26)); _E.fire(im, x, y - 14 * s, 1.15 * s, t); [(rrect(im, x + d * s - 62 * s, y - 300 * s, x + d * s + 62 * s, y - 222 * s, 20 * s, (70, 74, 90)), ell(im, (x + d * s, y - 300 * s), 62 * s, 12 * s, (112, 116, 134))) for d in (-98, 98)]; [layer(im, .3, lambda v, d=d: pline(v, [(x + d * s + 12 * s * math.sin(q * 5 + t * 2 + d), y - 316 * s - 90 * s * q) for q in np.linspace(0, 1, 9)], WHITE, 9 * s)) for d in (-98, 98)]
# ---------- fundos ----------
TOA = (((186, 44, 52), (236, 120, 100)), ((40, 110, 70), (104, 170, 110)), ((206, 140, 40), (244, 196, 90)), ((176, 78, 36), (234, 138, 72)), ((176, 60, 110), (238, 132, 170)), ((30, 96, 130), (84, 164, 194)))
@lru_cache(6)
def _toal(k):
    a, b = TOA[k]; im = np.zeros((H, W, 3), np.float32); z = 80; X = (np.arange(W) // z % 2)[None, :, None]; Y = (np.arange(H) // z % 2)[:, None, None]; m = (X + Y) / 2.; im[:] = np.array(a) * .62 * (1 - m) + np.array(b) * .74 * m; yy, xx = np.mgrid[0:H, 0:W]; v = 1 - .42 * np.clip(np.hypot((xx - 960) / 1100, (yy - 500) / 720), 0, 1.2) ** 2; im *= v[..., None]; return np.clip(im, 0, 255).astype(np.uint8)
def toal(im, k=0): im[:] = _toal(k)
COZ = (((96, 178, 196), (70, 146, 168)), ((244, 196, 104), (226, 162, 78)), ((58, 74, 120), (42, 52, 92)))
@lru_cache(3)
def _coz(k):
    im = np.array(grad(*COZ[k])); im = np.ascontiguousarray(im); ck = (1, .96, .6)[k]; D = lambda c: tuple(int(v * ck) for v in c)
    bgfill(im, D((186, 98, 66)), 850); [line(im, (x, 850), (960 + (x - 960) * 1.7, H), D((156, 76, 52)), 4) for x in range(-400, 2400, 120)]; line(im, (0, 940), (W, 940), D((156, 76, 52)), 4); bgfill(im, D((250, 240, 220)), 820, 850)
    rrect(im, 120, 200, 470, 520, 10, D((120, 76, 50))); v = im[216:504, 136:454]; v[:] = cv2.resize(grad(*(((140, 206, 236), (236, 244, 232)), ((250, 170, 96), (254, 226, 160)), ((16, 20, 56), (40, 50, 110)))[k], 288)[:, :1], (318, 288)); bgfill(v, D((96, 160, 90)), 210); circ(v, (230, 80), 34, ((255, 232, 130), (255, 210, 110), (250, 244, 214))[k]); _E.palmeira_(v, 80, 250, .8, 0); rrect(im, 120, 200, 470, 520, 10, D((120, 76, 50)), 16); line(im, (295, 200), (295, 520), D((120, 76, 50)), 10)
    rrect(im, 1330, 330, 1800, 352, 4, D((132, 84, 54))); [(rrect(im, x - w / 2, 330 - h, x + w / 2, 330, 12, D(c)), rrect(im, x - w / 2 + 6, 330 - h - 12, x + w / 2 - 6, 330 - h + 6, 4, D(mix(c, INK, .3)))) for x, w, h, c in ((1390, 74, 96, (210, 80, 60)), (1480, 66, 78, (240, 226, 196)), (1564, 80, 110, (70, 140, 110)), (1660, 62, 70, (236, 176, 70)), (1740, 70, 92, (90, 130, 180)))]; return im
def coz(im, k=0, t=0.0): im[:] = _coz(k)
@lru_cache(4)
def _quint(k, casa):
    im = np.ascontiguousarray(np.array(grad(*(((126, 200, 232), (240, 244, 222)), ((244, 140, 84), (254, 220, 150)), ((18, 20, 54), (70, 54, 104)))[k]))); ck = (1, .9, .5)[k]; D = lambda c: tuple(int(v * ck) for v in c); r = np.random.RandomState(3)
    if k == 2: [circ(im, (r.uniform(0, W), r.uniform(0, 420)), r.uniform(1, 2.6), WHITE) for _ in range(90)]; circ(im, (1560, 170), 58, (250, 244, 214))
    else: circ(im, (1560, 180), 66, (255, 236, 150))
    [ell(im, (x, 660), a, b, D(c)) for x, a, b, c in ((300, 560, 150, (120, 172, 110)), (1100, 760, 190, (98, 154, 100)), (1800, 520, 140, (126, 178, 112)))]; bgfill(im, D((196, 124, 76)), 640); [line(im, (x, y), (x + r.uniform(20, 60), y), D((166, 98, 60)), 4) for x, y in zip(r.uniform(0, W, 60), r.uniform(660, H, 60))]
    [(rrect(im, x, 540, x + 18, 660, 3, D((140, 96, 64))),) for x in range(-10, W, 92)]; [line(im, (0, y), (W, y), D((158, 110, 74)), 12) for y in (572, 622)]
    if casa: _E.casat(im, 330, 700, 2.0, D((244, 214, 160)), luz=(k > 0))
    return im
def quint(im, k=0, t=0.0, casa=True): im[:] = _quint(k, casa); [_E.cloud(im, (200 + 700 * j + 10 * t) % (W + 300) - 150, 130 + 60 * (j % 2), .8, ((250, 252, 252), (255, 214, 170), (70, 70, 120))[k]) for j in range(3)] if k < 2 else None
@lru_cache(2)
def _casaf():
    im = np.ascontiguousarray(np.array(grad((196, 140, 86), (232, 190, 128)))); [line(im, (x, 0), (x, 800), (176, 120, 72), 5) for x in range(0, W, 64)]; poly(im, [(0, 0), (W, 0), (W, 120), (960, 40), (0, 120)], (150, 104, 52)); [line(im, (x, 0), (x + 30 * (1 if x > 960 else -1), 150 - abs(x - 960) * .0), (190, 142, 74), 6) for x in range(0, W, 26)]; [rrect(im, x - 24, 60, x + 24, 800, 4, (112, 70, 44)) for x in (70, 1850)]; bgfill(im, (150, 92, 60), 790); return im
def casaf(im, t=0.0): im[:] = _casaf()
@lru_cache(2)
def _apto(k):
    im = np.ascontiguousarray(np.array(grad((94, 84, 128), (70, 60, 100)) if k else np.array(grad((210, 200, 220), (184, 172, 200))))); bgfill(im, (88, 62, 70) if k else (150, 112, 100), 850); rrect(im, 980, 130, 1780, 640, 12, (238, 238, 244)); v = im[152:618, 1002:1758]; v[:] = cv2.resize(grad(*(((18, 20, 52), (84, 60, 120)) if k else ((150, 196, 224), (226, 232, 236))), 466)[:, :1], (756, 466)); r = np.random.RandomState(6)
    for j in range(11):
        h = r.randint(150, 380); x = 70 * j - 8; c = mix((60, 64, 104) if k else (150, 164, 190), (40, 40, 76) if k else (116, 128, 158), r.uniform()); rrect(v, x, 466 - h, x + 62, 470, 2, c); [rrect(v, x + 9 + 18 * a, 466 - h + 14 + 30 * b, x + 19 + 18 * a, 466 - h + 30 + 30 * b, 1, ((255, 220, 120) if k else (214, 226, 240)) if r.uniform() < .6 else mix(c, INK, .2)) for a in range(3) for b in range(h // 30)]
    line(im, (1380, 130), (1380, 640), (238, 238, 244), 16); return im
def apto(im, k=0, t=0.0): im[:] = _apto(k)
def mesab(im, x0, x1, y=780, k=0): rrect(im, x0, y, x1, y + 34, 8, (150, 96, 60)); [poly(im, [(x0 + j * 60, y), (x0 + j * 60 + 60, y), (x0 + j * 60 + 30, y + 46)], TOA[k][j % 2]) for j in range(int((x1 - x0) // 60))]; rrect(im, x0, y - 8, x1, y + 8, 6, mix(TOA[k][1], WHITE, .4)); [rrect(im, x, y + 34, x + 26, H, 4, (126, 78, 48)) for x in (x0 + 40, x1 - 66)]
# ---------- ideias ----------
def corpof(im, x, y, s=1.0, t=0.0, q=1.0, c=(150, 98, 68)):
    """pessoa grande com farinha correndo nas veias (esquema)"""
    f = lambda a, b: (x + a * s, y + b * s); circ(im, f(0, -330), 88 * s, c); rrect(im, *f(-34, -260), *f(34, -200), 10 * s, c); rrect(im, *f(-150, -220), *f(150, 130), 70 * s, c); [pline(im, [f(e * 128, -160), f(e * 220, 0), f(e * 200, 130)], c, 62 * s) for e in (-1, 1)]; [circ(im, f(0, -330), 88 * s, mix(c, INK, .0))]
    V = [[(0, -110), (0, -180), (0, -236)], [(0, -110), (-110, -150), (-206, 0), (-196, 120)], [(0, -110), (110, -150), (206, 0), (196, 120)], [(0, -110), (-50, 20), (-60, 120)], [(0, -110), (50, 20), (60, 120)]]
    for v in V: pline(im, [f(*p) for p in v], mix(c, (190, 40, 50), .75), 20 * s)
    for j, v in enumerate(V):
        for k in range(7):
            z = ((k / 7 + t * .22) % 1) * (len(v) - 1); i = min(int(z), len(v) - 2); p = lp2(v[i], v[i + 1], z - i)
            if q > .03: circ(im, f(*p), (8 + 3 * (k % 2)) * s * q, FAR)
    b = 1 + .07 * abs(math.sin(t * 3.4)); poly(im, [(f(0, -110)[0] + 5 * s * b * 16 * math.sin(a) ** 3, f(0, -110)[1] - 5 * s * b * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 6.28, 40)], (232, 60, 74)); [circ(im, f(e * 30, -344), 9 * s, INK) for e in (-1, 1)]; pline(im, [f(26 * math.cos(a), -312 + 16 * math.sin(a)) for a in np.linspace(0, math.pi, 10)], INK, 7 * s)
NE = ('MA', 'PI', 'CE', 'RN', 'PB', 'PE', 'AL', 'SE', 'BA')
def trio_(im, x, y, s=1.0, t=0.0, tr=(1, 1, 1), zh=None, a=(1, 1, 1)):
    z = abs(math.sin(t * 4.6)) if zh is None else zh
    for k, (d, q, fn) in enumerate(((-360, 'tio', lambda X: _E.sanfona(im, X, y - 190 * s, .98 * s, .45 + .4 * math.sin(t * 2.3) * tr[0])), (0, 'cabra', lambda X: _E.zabumba(im, X, y - 170 * s, .92 * s, z * tr[1])), (360, 'adu', lambda X: _E.triang(im, X + 20 * s, y - 196 * s, .95 * s, z * tr[2])))):
        if a[k] > .05: X = x + d * s; gch(im, X, y - 8 * abs(math.sin(t * 4.6 + k)) * s * tr[k], s, q, 'peito', t, 'riso'); fn(X)
def notas(im, x, y, t, n=5, cs=(YELLOW, ROSA, CREME), sp=150):
    for k in range(n): q = (t * .32 + k / n) % 1; layer(im, math.sin(q * math.pi), lambda v, k=k, q=q: _E.mus(v, x + (k - n / 2) * sp * .5 + 30 * math.sin(q * 6 + k), y - 190 * q, .8, cs[k % 3]))
