# Desenhos de "Memórias póstumas de Brás Cubas" (PAS 2): gente de 1805 a 1881 de corpo inteiro (gm, 17 personagens, braços articulados), cemitério (cemit), salão (salao), quarto (quartob), rua do Rio com casario (rua),
# página de livro como fundo (papel), delírio com a Natureza gigante (delir), borboleta (borb) e as seis borboletas de progresso (seisb), caixão que abre (caixao), lápide (lapide), verme (verme), hipopótamo (hipo),
# emplasto (empl), saco de contos (saco), relógio de bolso (relb), colar (colr), casinha da Gamboa (casinha), jornal (jorn), sombra de cavalo na parede (sombcav), chicote abaixado (verg), balança, livro que fala (livf).
# Uso: from base import *; from defunto import *. Regra: pessoas escravizadas com dignidade; a violência nunca aparece acontecendo. Servem para A Cartomante, O caso da vara, Cancros Sociais, Maria Teresa e textos do Realismo.
from base import *
import engine as _E
OURO, PAPEL, TINTA, OSSO, NOITE = (236, 190, 92), (246, 236, 212), (40, 28, 40), (232, 226, 208), (26, 20, 48)
ROSA = (246, 132, 158)
def placa(im, s, x, y, size, c, u, at, maxw=1500, fundo=NOITE):
    q = P(u, at, .35)
    if q <= 0: return
    w = min(maxw, font('anton', size).getlength(s)); h = size * .74; layer(im, q * .86, lambda v: rrect(v, x - w / 2 - 34, y - h, x + w / 2 + 34, y + h, 18, fundo)); pop(im, s, x, y, size, c, u, at, maxw=maxw)
def pl(im, s, x, y, size, c, u, at, f='bold', maxw=1500):
    q = P(u, at, .35)
    if q <= 0: return
    w = min(maxw, font(f, size).getlength(s)); layer(im, q * .84, lambda v: rrect(v, x - w / 2 - 24, y - size * .8, x + w / 2 + 24, y + size * .8, 16, NOITE)); T(im, s, x, y, size, c, f, q, maxw=maxw)
# ---------- gente ----------
def _ik(a, b, l1, l2, bend):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = max(1e-3, math.hypot(dx, dy)); m = min(d, (l1 + l2) * .999); b = (a[0] + dx / d * m, a[1] + dy / d * m); c = clamp((l1 * l1 + m * m - l2 * l2) / (2 * l1 * m), -1, 1); an = math.atan2(dy, dx) + bend * math.acos(c); return (a[0] + l1 * math.cos(an), a[1] + l1 * math.sin(an)), b
_n = (92, 58, 42)
GM = {  # pele, roupa, calça/saia, cabelo, extras
 'bras': dict(sk=(206, 216, 214), c=(44, 40, 66), pc=(58, 54, 84), hc=(168, 172, 184), cart=1, big=1, flor=1, gr=(150, 40, 60)),
 'vivo': dict(sk=(232, 190, 152), c=(60, 52, 84), pc=(84, 76, 108), hc=(96, 72, 60), cart=0, big=1, gr=(150, 40, 60)),
 'jov': dict(sk=(236, 194, 156), c=(40, 104, 120), pc=(214, 200, 170), hc=(86, 54, 40), gr=(230, 180, 70)),
 'menino': dict(sk=(240, 200, 164), c=(186, 52, 62), pc=(240, 230, 206), hc=(104, 64, 40), hd=1.28, gola=1),
 'prudm': dict(sk=(120, 78, 54), c=(224, 212, 186), pc=(196, 182, 150), hc=(28, 20, 22), hd=1.28, afro=1, desc=1),
 'prud': dict(sk=(120, 78, 54), c=(66, 110, 92), pc=(70, 62, 60), hc=(28, 20, 22), afro=1, colete=1),
 'hom': dict(sk=(92, 58, 42), c=(226, 214, 188), pc=(190, 176, 146), hc=(24, 18, 20), afro=1, desc=1),
 'marcela': dict(sk=(238, 192, 152), c=(206, 54, 92), pc=(206, 54, 92), hc=(38, 26, 32), saia=1, col=1, cq=1),
 'eugenia': dict(sk=(240, 204, 172), c=(240, 236, 226), pc=(240, 236, 226), hc=(62, 40, 34), saia=1, longo=1),
 'virg': dict(sk=(242, 204, 170), c=(52, 120, 176), pc=(52, 120, 176), hc=(48, 32, 34), saia=1, cq=1, col=1),
 'lobo': dict(sk=(230, 184, 146), c=(30, 34, 46), pc=(56, 58, 74), hc=(52, 38, 34), barba=1, faixa=1),
 'plac': dict(sk=(206, 156, 118), c=(110, 100, 122), pc=(110, 100, 122), hc=(186, 182, 184), saia=1, cq=1, xale=(92, 74, 96)),
 'quinm': dict(sk=(222, 176, 138), c=(122, 104, 78), pc=(96, 84, 70), hc=(90, 72, 58), barba=1, rasg=1),
 'quin': dict(sk=(222, 176, 138), c=(102, 52, 124), pc=(66, 56, 80), hc=(90, 72, 58), barba=1, ocl=1, gr=(250, 200, 80)),
 'pai': dict(sk=(226, 178, 140), c=(96, 60, 44), pc=(70, 52, 46), hc=(200, 196, 192), big=1, gr=(236, 226, 206)),
 'mach': dict(sk=(150, 102, 74), c=(34, 32, 44), pc=(44, 42, 54), hc=(44, 36, 38), barba=1, ocl=1, crespo=1, gr=(240, 238, 230)),
 'aluno': dict(sk=SKINS[4], c=(240, 176, 60), pc=(54, 74, 120), hc=(30, 22, 24), afro=1, mod=1), 'aluna': dict(sk=SKINS[3], c=(84, 200, 160), pc=(60, 66, 110), hc=(70, 40, 34), longo=1, mod=1)}
PO = {'pe': ((-46, -142), (46, -142)), 'fala': ((-46, -142), (78, -232)), 'aberto': ((-96, -224), (96, -224)), 'aponta': ((-46, -142), (106, -250)), 'peito': ((-46, -142), (4, -216)), 'queixo': ((-10, -196), (16, -268)), 'cint': ((-32, -168), (32, -168)), 'ergue': ((-46, -142), (62, -346)),
      'triste': ((-26, -152), (26, -152)), 'cobre': ((-14, -286), (26, -290)), 'livro': ((-22, -196), (22, -196)), 'ombros': ((-84, -204), (84, -204)), 'baixa': ((-46, -142), (70, -160)), 'acena': ((-46, -142), (84, -318))}
def gm(im, x, y, s=1.0, q='bras', pose='pe', t=0.0, mood='riso', d=1, mE=None, mD=None, chapeu=False, dx=0.0, anda=0.0, fant=False):
    """gente de corpo inteiro (pés em y, ~365 s de altura). mE/mD: mãos em coordenadas locais; mood: riso fala triste raiva medo ironia neutro dorme"""
    if fant:   # fantasma: aura fria e pés que somem em névoa
        layer(im, .16, lambda v: ell(v, (x, y - 190 * s), 150 * s, 230 * s, (150, 220, 230))); y -= (10 + 7 * math.sin(t * 1.8)) * s
    g = GM[q]; sk, c, pc, hc = g['sk'], g['c'], g['pc'], g['hc']; dk = mix(sk, INK, .2); lc = c if g.get('mono') else mix(c, INK, .28); hd = g.get('hd', 1.0); bob = 1.8 * math.sin(t * 2.2 + x * .013); ph = t * 6
    F = lambda a, b: (x + a * d * s, y + (b + (bob if b < -150 else 0)) * s)
    def LM(pts, col, w): pline(im, [F(*p) for p in pts], col, w * s); [circ(im, F(*p), w * s / 2, col) for p in pts]
    PLY = lambda pts, col: poly(im, [F(*p) for p in pts], col)
    if g.get('longo'): rrect(im, *F(-44 if d > 0 else 44, -352), *F(44 if d > 0 else -44, -238), 34 * s, hc)
    if g.get('saia'):
        z = 4 * math.sin(t * 1.6); [ell(im, F(e * 18, -2), 18 * s, 8 * s, INK) for e in (-1, 1)]; PLY([(-27, -178), (27, -178), (58, -96), (94 + z, -6), (-94 + z, -6), (-58, -96)], pc); PLY([(-94 + z, -6), (94 + z, -6), (89 + z, -24), (-89 + z, -24)], mix(pc, WHITE, .35)); [pline(im, [F(e * 10, -170), F(e * 30, -92), F(e * 46 + z, -26)], mix(pc, INK, .16), 4 * s) for e in (-1, 1)]
    else:
        for e in (-1, 1):
            a = 26 * math.sin(ph + (e > 0) * math.pi) * anda; k = (e * 16 + a * .5, -80); f = (e * 20 + a, -8 - (10 * max(0, math.cos(ph + (e > 0) * math.pi)) * anda)); LM([(e * 13, -158), k, f], mix(pc, INK, .12 * (e < 0)), 27); ell(im, F(f[0] + 9, f[1] + 4), 24 * s, 10 * s, dk if g.get('desc') else (26, 20, 26))
    h = [mE or PO[pose][0], mD or PO[pose][1]]; h[1] = (h[1][0], h[1][1] + (5 * math.sin(t * 3.4) if pose in ('fala', 'aponta', 'acena', 'ergue', 'aberto') else 0)); 
    def arm(k):
        e = (-1, 1)[k]; sh = (e * 33, -252); el, b = _ik(sh, h[k], 60, 60, (-1 if e > 0 else 1) * (1 if h[k][1] > -300 else -1)); LM([sh, el, b], lc, 23); circ(im, F(*b), 12.5 * s, sk)
        if g.get('gr') or g.get('cart'): circ(im, F(*lp2(b, el, .2)), 11 * s, WHITE); circ(im, F(*b), 11.5 * s, sk)
    arm(0)
    # tronco
    PLY([(-38, -262), (38, -262), (33, -200), (29 if g.get('saia') else 36, -150), (-29 if g.get('saia') else -36, -150), (-33, -200)], c); rrect(im, *(min(F(-40, 0)[0], F(40, 0)[0]), F(0, -270)[1]), *(max(F(-40, 0)[0], F(40, 0)[0]), F(0, -232)[1]), 18 * s, c)
    if g.get('gr'):
        PLY([(-15, -268), (15, -268), (8, -196), (-8, -196)], WHITE); PLY([(-17, -268), (-30, -262), (-10, -178), (-2, -190)], lc); PLY([(17, -268), (30, -262), (10, -178), (2, -190)], lc); [PLY([(0, -254), (e * 17, -263), (e * 17, -245)], g['gr']) for e in (-1, 1)]; pline(im, [F(4, -190), F(18, -178), F(32, -190)], OURO, 3.5 * s)
    if g.get('flor'): circ(im, F(-26, -238), 8 * s, WHITE); circ(im, F(-26, -238), 3.4 * s, OURO)
    if g.get('faixa'): LM([(-26, -258), (22, -160)], (232, 190, 70), 11); circ(im, F(20, -176), 9 * s, RED)
    if g.get('colete'): PLY([(-12, -266), (12, -266), (6, -160), (-6, -160)], (236, 226, 200)); PLY([(-12, -266), (12, -266), (0, -240)], sk)
    if g.get('desc'): PLY([(-15, -268), (15, -268), (0, -234)], sk)
    if g.get('gola'): [PLY([(0, -258), (e * 30, -268), (e * 26, -240)], WHITE) for e in (-1, 1)]
    if g.get('rasg'): rrect(im, F(-26, -210)[0] if d > 0 else F(-6, -210)[0], F(0, -210)[1], F(-6, -210)[0] if d > 0 else F(-26, -210)[0], F(0, -188)[1], 2, (176, 150, 96)); PLY([(6, -154), (18, -136), (26, -154)], pc)
    if g.get('mod'): PLY([(-14, -268), (14, -268), (0, -248)], sk)
    if g.get('xale'): PLY([(-44, -264), (44, -264), (30, -214), (0, -186), (-30, -214)], g['xale'])
    if g.get('saia') and not g.get('xale'): PLY([(-19, -270), (19, -270), (10, -246), (-10, -246)], sk); pline(im, [F(-29, -176), F(29, -176)], mix(c, INK, .3), 9 * s)
    if g.get('col'): [circ(im, F(20 * math.cos(a), -262 + 17 * math.sin(a)), 4.4 * s, OURO if q == 'marcela' else WHITE) for a in np.linspace(.15, math.pi - .15, 7)]
    LM([(0, -266), (0, -284)], dk, 20)
    # cabeça
    kx, ky = 3 + dx * 4, -314 - 8 * (hd - 1) * 4; r = 41 * hd; Z = lambda a, b: F(kx + a * hd, ky + b * hd); ZP = lambda pts, col: poly(im, [Z(*p) for p in pts], col); S = s * hd
    if g.get('cq'): circ(im, Z(-6, -46), 20 * S, hc); circ(im, Z(-6, -46), 13 * S, mix(hc, WHITE, .12))
    if g.get('afro') or g.get('crespo'): [circ(im, Z(38 * math.cos(a), -8 + 36 * math.sin(a)), 14 * S, hc) for a in np.linspace(math.pi * .95, math.pi * 2.05, 9)]
    circ(im, Z(-40, 3), 8 * S, dk); ell(im, Z(0, 0), 39 * S, 43 * S, sk)
    ZP([(41 * math.cos(a), -7 + 38 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 18)] + ([(34, -14), (6, -26), (-30, -16)] if not g.get('cq') and not g.get('longo') else [(38, -4), (26, -22), (0, -31), (-26, -22), (-38, -4)]), hc)
    if g.get('big') or g.get('flor'): [ell(im, Z(e * 36, 8), 8 * S, 19 * S, hc) for e in (-1, 1)]
    if g.get('mono'): arm(1); return
    ex = 5; bl = t % 3.8 < .12; Ec = INK
    for e in (-1, 1):
        cx = ex + e * 14 + dx * 3
        if bl or mood in ('riso', 'dorme'): p = [Z(cx + 7 * math.cos(a), 2 + (-6 if mood == 'riso' else 5) * math.sin(a)) for a in np.linspace(0, math.pi, 8)]; pline(im, p, Ec, 3.6 * S)
        else: circ(im, Z(cx, 0), (9 if mood == 'medo' else 7.6) * S, WHITE); circ(im, Z(cx + 2 + dx * 2, 1), 4.4 * S, Ec); (line(im, Z(cx - 9, -4), Z(cx + 9, -4), dk, 4 * S) if mood == 'ironia' else None)
        sl = {'raiva': (-e * 4), 'triste': (e * 4), 'medo': (e * 4), 'ironia': (6 if e > 0 else 0)}.get(mood, 0); line(im, Z(cx - 9, -15 - sl * (1 if mood != 'ironia' else 1)), Z(cx + 9, -15 + (sl if mood != 'ironia' else -sl)), hc if not g.get('cart') else (120, 124, 138), 4.6 * S)
    pline(im, [Z(ex + 2, 2), Z(ex + 9, 13), Z(ex + 1, 15)], dk, 3.4 * S); mx = ex + 1
    if g.get('barba'): ZP([(-38, 6), (-30, 10), (-14, 14), (mx, 17), (24, 14), (36, 8), (30, 38), (4, 54), (-26, 40)], hc); ell(im, Z(mx, 26), 10 * S, 5 * S, dk)
    if mood == 'fala': ell(im, Z(mx, 26), 9 * S, (2 + 6 * abs(math.sin(t * 9))) * S, (110, 30, 40))
    elif mood == 'medo': ell(im, Z(mx, 27), 6 * S, 8 * S, (110, 30, 40))
    elif mood in ('riso',): ZP([(mx + 13 * math.cos(a), 21 + 9 * math.sin(a)) for a in np.linspace(0, math.pi, 10)], (120, 34, 44))
    elif mood in ('triste', 'raiva'): pline(im, [Z(mx + 10 * math.cos(a), 31 - 6 * math.sin(a)) for a in np.linspace(0, math.pi, 8)], Ec, 3.4 * S)
    elif mood == 'ironia': pline(im, [Z(mx - 10, 27), Z(mx + 4, 28), Z(mx + 14, 20)], Ec, 3.6 * S)
    else: line(im, Z(mx - 8, 26), Z(mx + 8, 26), Ec, 3.4 * S)
    if g.get('big') and q != 'pai' and not g.get('per'): [ZP([(mx, 14), (mx + e * 12, 14), (mx + e * 25, 7), (mx + e * 14, 21), (mx, 19)], hc) for e in (-1, 1)]
    if g.get('ocl'): [circ(im, Z(ex + e * 14 + dx * 3, 0), 12 * S, OURO, 2.6 * S) for e in (-1, 1)]
    if g.get('mod') and q == 'aluno': rrect(im, *(min(F(-20, 0)[0], F(20, 0)[0]), F(0, -222)[1]), *(max(F(-20, 0)[0], F(20, 0)[0]), F(0, -190)[1]), 5, (250, 220, 130))
    if chapeu: ell(im, Z(0, -36), 58 * S, 10 * S, (24, 20, 34)); ZP([(-34, -38), (34, -38), (38, -104), (-38, -104)], (34, 28, 46)); ell(im, Z(0, -104), 38 * S, 8 * S, (52, 44, 66)); ZP([(-34, -40), (34, -40), (35, -54), (-35, -54)], (150, 40, 60))
    arm(1)
    if fant: [layer(im, .5, lambda v, k=k: ell(v, (x + (k - 2) * 34 * s, y + (2 + 5 * math.sin(t * 2 + k)) * s), 40 * s, 15 * s, (150, 200, 214))) for k in range(5)]
def mao_(x, y, s, d, h): return (x + h[0] * d * s, y + h[1] * s)
# ---------- cenários ----------
@lru_cache(6)
def _cem(k):
    a, b = (((20, 18, 60), (96, 66, 128)), ((44, 26, 66), (214, 110, 96)))[k]; im = np.array(grad(a, b, 700)); im = np.concatenate([im, np.zeros((H - 700, W, 3), np.uint8)]); r = np.random.RandomState(5)
    [circ(im, (r.uniform(0, W), r.uniform(0, 420)), r.uniform(1, 3.2), mix(b, WHITE, r.uniform(.3, .9))) for _ in range(110)]; circ(im, (1560, 220), 150, mix(b, a, .4)); circ(im, (1560, 220), 104, (246, 238, 212)); [circ(im, p, z, (226, 214, 190)) for p, z in (((1530, 190), 20), ((1590, 250), 26), ((1580, 180), 11))]
    poly(im, [(0, 700), (0, 560), (240, 500), (430, 560), (600, 480), (690, 380), (760, 392), (830, 520), (1100, 560), (1400, 520), (1700, 570), (W, 530), (W, 700)], mix(a, b, .35))
    for x, h in ((70, 420), (190, 330), (1760, 400), (1880, 460), (1330, 240)): ell(im, (x, 700 - h / 2), 40, h / 2, mix(a, INK, .35)); rrect(im, x - 6, 680, x + 6, 740, 0, INK)
    bgfill(im, mix((36, 54, 62), a, .25), 696, H); [ell(im, (r.uniform(0, W), r.uniform(720, H)), r.uniform(50, 160), 8, mix((52, 76, 80), a, .2)) for _ in range(40)]
    for x, y, z in ((330, 730, .55), (560, 716, .45), (1180, 716, .45), (1480, 736, .6)): lapide(im, x, y, z, c=mix((126, 124, 150), a, .35))
    return im
def cemit(im, u=0.0, k=0): im[:] = _cem(k); [layer(im, .13, lambda v, j=j: ell(v, ((j * 420 + u * 26) % (W + 700) - 350, 742 + 26 * (j % 3)), 330, 30, (190, 190, 230))) for j in range(6)]
@lru_cache(6)
def _sal(k):
    a, b, m = (((36, 92, 88), (44, 104, 98), (112, 72, 52)), ((112, 42, 62), (124, 50, 70), (74, 46, 44)), ((62, 60, 112), (72, 70, 124), (96, 66, 56)))[k]; im = np.zeros((H, W, 3), np.uint8); im[:] = a
    for x in range(0, W, 120):
        rrect(im, x, 0, x + 60, 690, 0, b)
        for y in range(50, 680, 130): yy = y + (x // 120 % 2) * 65; [ell(im, (x + 90 + dx, yy + dy), 12, 7, mix(b, WHITE, .16), ro) for dx, dy, ro in ((-13, 0, 40), (13, 0, -40), (0, -14, 90))]; circ(im, (x + 90, yy), 6, mix(OURO, b, .3))
    bgfill(im, mix(m, WHITE, .14), 684, 700); bgfill(im, m, 700, 760); bgfill(im, mix(m, (180, 120, 74), .55), 760, H); [line(im, (0, y), (W, y), mix(m, (150, 96, 60), .5), 3) for y in range(800, H, 46)]
    ell(im, (960, 930), 900, 130, mix(a, (150, 40, 56), .7)); ell(im, (960, 930), 840, 112, mix(a, (190, 70, 76), .7))
    for d, x in ((1, 0), (-1, W)): poly(im, [(x, 0), (x + d * 210, 0), (x + d * 170, 330), (x + d * 60, 560), (x, 580)], (128, 28, 46)); poly(im, [(x, 0), (x + d * 90, 0), (x + d * 70, 330), (x + d * 20, 560), (x, 580)], (104, 20, 38)); rrect(im, min(x, x + d * 116), 540, max(x, x + d * 116), 566, 8, OURO)
    return im
def salao(im, u=0.0, k=0):
    im[:] = _sal(k); layer(im, .10, lambda v: circ(v, (960, 70), 330 + 6 * math.sin(u * 5), (255, 220, 140))); line(im, (960, 0), (960, 40), OURO, 6); arc(im, (960, 30), 150, 56, 0, 180, OURO, 7)
    for j in range(5): x = 810 + 75 * j; y = 30 + 56 * math.sqrt(max(0, 1 - ((x - 960) / 151) ** 2)); rrect(im, x - 6, y - 34, x + 6, y, 3, OSSO); ell(im, (x, y - 46 + math.sin(u * 9 + j)), 6, 13, (255, 206, 90))
@lru_cache(4)
def _rua(k):
    a, b = (((92, 176, 214), (250, 226, 180)), ((240, 140, 84), (252, 214, 140)))[k]; im = np.array(grad(a, b, 640)); im = np.concatenate([im, np.zeros((H - 640, W, 3), np.uint8)]); 
    poly(im, [(560, 640), (700, 560), (790, 400), (860, 330), (930, 372), (990, 540), (1080, 600), (1200, 640)], mix((74, 110, 116), b, .3)); poly(im, [(960, 640), (1060, 560), (1180, 540), (1330, 640)], mix((60, 100, 100), b, .15)); bgfill(im, (70, 150, 170), 610, 700)
    cs = [(238, 206, 150), (226, 130, 110), (150, 196, 190), (244, 232, 208), (240, 176, 92), (180, 160, 206), (232, 150, 130), (160, 200, 150)]
    for j, (x0, x1, y0) in enumerate(((-20, 200, 250), (200, 390, 320), (390, 560, 290), (1330, 1500, 300), (1500, 1720, 240), (1720, 1950, 310))):
        c = cs[j]; rrect(im, x0, y0, x1, 720, 0, c); poly(im, [(x0 - 8, y0), (x1 + 8, y0), (x1 - 10, y0 - 40), (x0 + 10, y0 - 40)], (176, 84, 58)); bgfill(im, mix(c, INK, .22), y0, y0 + 10, x0, x1); n = 2 if x1 - x0 < 200 else 3
        for i in range(n):
            wx = x0 + (i + .5) * (x1 - x0) / n
            for wy, hh in ((y0 + 50, 90), (y0 + 210, 110)): rrect(im, wx - 26, wy, wx + 26, wy + hh, 4, WHITE); rrect(im, wx - 20, wy + 6, wx + 20, wy + hh - 4, 3, mix((60, 110, 130), INK, .15 * (i % 2))); line(im, (wx, wy + 6), (wx, wy + hh - 4), WHITE, 3); arc(im, (wx, wy + 4), 26, 20, 180, 360, WHITE, 6)
            rrect(im, wx - 34, y0 + 142, wx + 34, y0 + 170, 2, mix(c, INK, .25), 4)
    bgfill(im, (206, 188, 160), 700, H); r = np.random.RandomState(3)
    for y in range(716, H, 34):
        for x in range(-20 + (y // 34 % 2) * 30, W, 62): ell(im, (x + r.uniform(-5, 5), y), 25, 12, mix((188, 166, 138), (222, 206, 180), r.uniform(0, 1)))
    return im
def rua(im, u=0.0, k=0): im[:] = _rua(k); [_E.cloud(im, (300 + 640 * j + u * 9) % (W + 300) - 150, 90 + 50 * (j % 2), .8, (252, 246, 236)) for j in range(3)]
@lru_cache(4)
def _pap(k): im = np.array(grad(*(((250, 242, 220), (228, 208, 168)), ((236, 226, 206), (206, 186, 150)))[k])); r = np.random.RandomState(2); [circ(im, (r.uniform(0, W), r.uniform(0, H)), r.uniform(1, 3), (216, 196, 158)) for _ in range(500)]; line(im, (150, 0), (150, H), (222, 150, 140), 4); return im
def papel(im, k=0): im[:] = _pap(k)
@lru_cache(2)
def _qto():
    im = np.array(grad((40, 34, 78), (76, 58, 100), 700)); im = np.concatenate([im, np.zeros((H - 700, W, 3), np.uint8)]); [rrect(im, x, 0, x + 40, 700, 0, (54, 46, 92)) for x in range(0, W, 100)]; bgfill(im, (92, 60, 58), 700, H); [line(im, (0, y), (W, y), (76, 48, 50), 3) for y in range(740, H, 44)]
    rrect(im, 1240, 120, 1600, 560, 10, (120, 80, 60)); rrect(im, 1262, 142, 1578, 538, 4, (36, 60, 120)); circ(im, (1490, 240), 46, (246, 238, 212)); line(im, (1420, 142), (1420, 538), (120, 80, 60), 12); line(im, (1262, 340), (1578, 340), (120, 80, 60), 12); return im
def quartob(im, u=0.0): im[:] = _qto()
def cama(im, x, y, s=1.0, t=0.0, q='vivo', mood='dorme'):
    """alguém doente na cama (chão em y)"""
    m = (112, 66, 48); rrect(im, x - 330 * s, y - 300 * s, x - 290 * s, y, 12 * s, m); rrect(im, x + 290 * s, y - 210 * s, x + 326 * s, y, 12 * s, m); rrect(im, x - 300 * s, y - 130 * s, x + 300 * s, y - 60 * s, 10 * s, mix(m, WHITE, .1)); rrect(im, x - 290 * s, y - 190 * s, x + 300 * s, y - 110 * s, 30 * s, WHITE); rrect(im, x - 286 * s, y - 236 * s, x - 150 * s, y - 160 * s, 26 * s, (230, 232, 244))
    g = GM[q]; hx, hy = x - 206 * s, y - 226 * s; ell(im, (hx, hy), 40 * s, 37 * s, g['sk']); [circ(im, (hx - 26 * s + 13 * s * k, hy - 30 * s + 5 * s * abs(k - 2)), 13 * s, g['hc']) for k in range(5)]; 
    for e in (0, 1): arc(im, (hx - 6 * s + 24 * s * e, hy), 7 * s, 5 * s, 0, 180, INK, 3.4 * s)
    line(im, (hx, hy + 18 * s), (hx + 14 * s, hy + 18 * s), INK, 3.4 * s); br = 6 * math.sin(t * 1.8) * s; poly(im, [(x - 160 * s, y - 206 * s - br), (x - 40 * s, y - 236 * s - br), (x + 220 * s, y - 206 * s), (x + 300 * s, y - 180 * s), (x + 300 * s, y - 100 * s), (x - 170 * s, y - 100 * s)], (150, 44, 66)); [line(im, (x + (-90 + 90 * k) * s, y - 218 * s), (x + (-90 + 90 * k) * s, y - 104 * s), (176, 70, 90), 6 * s) for k in range(4)]
@lru_cache(2)
def _del():
    im = np.array(grad((70, 40, 120), (240, 170, 190), 760)); im = np.concatenate([im, np.zeros((H - 760, W, 3), np.uint8)])
    # Natureza: rosto gigante feito de montanha
    c = (120, 86, 160); poly(im, [(1000, 760), (1080, 420), (1190, 170), (1330, 90), (1480, 120), (1620, 260), (1700, 480), (1800, 760)], mix(c, INK, .18)); ell(im, (1400, 400), 190, 246, mix(c, WHITE, .2)); [pline(im, [(1400 + e * 176, 260), (1400 + e * (250 + 24 * k), 470), (1400 + e * (230 + 60 * k), 760)], mix((70, 150, 120), INK, .1 * k), 44) for e in (-1, 1) for k in range(4)]; poly(im, [(1230, 330), (1270, 190), (1400, 140), (1530, 190), (1570, 330), (1480, 236), (1400, 220), (1320, 236)], (64, 140, 112))
    for x, y in ((1262, 226), (1330, 172), (1410, 150), (1490, 176), (1548, 236)): [circ(im, (x + 15 * math.cos(a), y + 15 * math.sin(a)), 11, (250, 220, 230)) for a in np.linspace(0, 5, 5)]; circ(im, (x, y), 8, OURO)
    pline(im, [(1400, 390), (1420, 450), (1392, 456)], mix(c, INK, .1), 8); poly(im, [(1340, 520), (1400, 506), (1460, 520), (1400, 544)], (160, 60, 110)); bgfill(im, (226, 236, 248), 740, H); poly(im, [(0, 760), (0, 700), (200, 730), (460, 690), (800, 740), (1000, 745), (1000, 760)], (240, 246, 252)); return im
def delir(im, u=0.0):
    im[:] = _del()
    for e in (-1, 1): x = 1400 + e * 78; (arc(im, (x, 370), 40, 16, 0, 180, INK, 7) if u % 4.4 < .2 else (poly(im, [(x + 44 * math.cos(a), 370 + 24 * math.sin(a)) for a in np.linspace(0, 6.28, 20)], WHITE), circ(im, (x - 14, 372), 18, (40, 130, 110)), circ(im, (x - 14, 372), 9, INK))); arc(im, (x, 336), 52, 22, 200, 340, (80, 52, 110), 9)
    for j in range(26): q = (u * .13 + j * .137) % 1; circ(im, ((j * 233 + 60 * math.sin(u + j)) % W, q * 900 - 40), 4 + j % 4, WHITE)
# ---------- coisas ----------
def borb(im, x, y, s=1.0, t=0.0, c=(36, 28, 44), a=0.0, b=OURO, voa=True):
    """borboleta vista de cima, asas que batem"""
    k = (.42 + .58 * abs(math.cos(t * 7))) if voa else .92 + .06 * math.sin(t * 2)
    for e in (-1, 1): poly(im, xf([(e * 5 * k, -8), (e * 40 * k, -56), (e * 84 * k, -58), (e * 88 * k, -26), (e * 58 * k, 2), (e * 6 * k, 6)], x, y, s, a), c); poly(im, xf([(e * 5 * k, 4), (e * 56 * k, 8), (e * 62 * k, 40), (e * 38 * k, 60), (e * 8 * k, 26)], x, y, s, a), mix(c, WHITE, .1)); [circ(im, xf([(e * p * k, q)], x, y, s, a)[0], r * s, b) for p, q, r in ((66, -40, 8), (44, 34, 7), (78, -28, 4))]; pline(im, xf([(e * 2, -26), (e * 12, -50), (e * 20, -58)], x, y, s, a), c, 3 * s)
    ell(im, (x, y), 7 * s, 32 * s, mix(c, INK, .4), a)
def seisb(im, n, y=806, x=960, u=0.0, cs=None):
    for k in range(6):
        X = x + (k - 2.5) * 112; circ(im, (X, y), 40, (cs or PCOL)[k] if k < n else (66, 58, 96)); circ(im, (X, y), 40, mix((cs or PCOL)[k], WHITE, .4) if k < n else (92, 84, 128), 4)
        if k < n: z = 1 if k < n - 1 else back(ramp(u, 1.0, .5)); borb(im, X, y - 60 * (1 - z), .48 * max(.1, z), u + k, voa=k == n - 1 and u < 2.4)
def lapide(im, x, y, s=1.0, l1='', l2='', c=(150, 150, 172)):
    rrect(im, x - 118 * s, y - 24 * s, x + 118 * s, y + 10 * s, 6 * s, mix(c, INK, .25)); rrect(im, x - 96 * s, y - 250 * s, x + 96 * s, y - 20 * s, 80 * s, c); rrect(im, x - 96 * s, y - 120 * s, x + 96 * s, y - 20 * s, 2, c); rrect(im, x - 78 * s, y - 232 * s, x + 78 * s, y - 36 * s, 66 * s, mix(c, WHITE, .15), 4 * s); rrect(im, x - 6 * s, y - 214 * s, x + 6 * s, y - 158 * s, 2, mix(c, INK, .3)); rrect(im, x - 22 * s, y - 198 * s, x + 22 * s, y - 186 * s, 2, mix(c, INK, .3))
    if l1: T(im, l1, x, y - 122 * s, int(34 * s), TINTA, 'anton', maxw=int(150 * s))
    if l2: T(im, l2, x, y - 78 * s, int(30 * s), TINTA, 'anton', maxw=int(150 * s))
def caixao(im, x, y, s=1.0, ab=0.0, fn=None, t=0.0):
    """caixão em pé, de frente (base em y); ab = tampa aberta (0 a 1); fn(im) desenha quem está dentro"""
    p = [(-86, -430), (86, -430), (132, -320), (92, 0), (-92, 0), (-132, -320)]; m = (108, 62, 46); poly(im, xf([(a * 1.1, b * 1.03 + 6) for a, b in p], x, y, s, 0), mix(m, INK, .3)); poly(im, xf(p, x, y, s, 0), (120, 34, 56)); [line(im, (x + (-70 + 35 * k) * s, y - 410 * s), (x + (-62 + 31 * k) * s, y - 12 * s), (142, 48, 70), 5 * s) for k in range(5)]
    if fn and ab > .15: fn(im)
    a = eio(ab); q = xf([(p_[0] * (1 - .55 * a) + 250 * a, p_[1]) for p_ in p], x, y, s, 0); poly(im, q, m); poly(im, q, mix(m, WHITE, .22), 6 * s); cx = x + 250 * a * s; k = 1 - .55 * a; rrect(im, cx - 9 * s, y - 370 * s, cx + 9 * s, y - 190 * s, 3, OURO); rrect(im, cx - 48 * k * s, y - 322 * s, cx + 48 * k * s, y - 304 * s, 3, OURO)
def verme(im, x, y, s=1.0, t=0.0, mood='riso'):
    for k in range(7, 0, -1): circ(im, (x - 34 * k * s, y - 12 * s * abs(math.sin(t * 3 + k * .8)) + 4 * s * math.sin(k)), (30 - 1.6 * k) * s, mix((240, 170, 150), (206, 120, 120), k % 2 * .6))
    hy = y - 26 * s - 6 * s * math.sin(t * 3); circ(im, (x, hy), 38 * s, (244, 178, 158)); [(circ(im, (x + e * 14 * s, hy - 8 * s), 11 * s, WHITE), circ(im, (x + e * 14 * s + 2 * s, hy - 7 * s), 5.5 * s, INK)) for e in (-1, 1)]; arc(im, (x, hy + 8 * s), 13 * s, 9 * s, 10, 170, INK, 4 * s); rrect(im, x - 24 * s, hy - 66 * s, x + 24 * s, hy - 36 * s, 3, (34, 28, 46)); rrect(im, x - 38 * s, hy - 42 * s, x + 38 * s, hy - 34 * s, 3, (34, 28, 46))
def hipo(im, x, y, s=1.0, t=0.0):
    """hipopótamo a galope (pés em y), virado para a direita"""
    c = (128, 116, 158); ph = t * 7; b = 10 * abs(math.sin(ph)) * s
    for k, a in enumerate((-120, -60, 60, 118)): z = 22 * math.sin(ph + k * 1.7); line(im, (x + a * s, y - 90 * s - b), (x + (a + z) * s, y - 14 * s - 10 * max(0, math.cos(ph + k * 1.7)) * s), mix(c, INK, .2 * (k % 2 == 0)), 54 * s)
    ell(im, (x, y - 150 * s - b), 190 * s, 104 * s, c); ell(im, (x - 10 * s, y - 120 * s - b), 150 * s, 66 * s, mix(c, (236, 190, 200), .35)); hx, hy = x + 210 * s, y - 196 * s - b; ell(im, (hx, hy), 88 * s, 70 * s, c); ell(im, (hx + 66 * s, hy + 26 * s), 74 * s, 54 * s, mix(c, WHITE, .1)); [ell(im, (hx + (60 + 34 * e) * s, hy - 2 * s), 10 * s, 7 * s, mix(c, INK, .5)) for e in (0, 1)]; pline(im, [(hx + 20 * s, hy + 52 * s), (hx + 70 * s, hy + 62 * s), (hx + 128 * s, hy + 44 * s)], mix(c, INK, .5), 6 * s); [circ(im, (hx + (-40 + 50 * e) * s, hy - 62 * s), 19 * s, c) for e in (0, 1)]; circ(im, (hx + 6 * s, hy - 34 * s), 14 * s, WHITE); circ(im, (hx + 9 * s, hy - 34 * s), 7 * s, INK); pline(im, [(x - 186 * s, y - 170 * s - b), (x - 216 * s, y - 150 * s - b)], c, 12 * s)
def empl(im, x, y, s=1.0, t=0.0, a=-8, q=1.0):
    """o emplasto Brás Cubas (rótulo inventado por nós)"""
    layer(im, .2, lambda v: circ(v, (x, y), (190 + 8 * math.sin(t * 4)) * s, (255, 226, 130))); f = lambda p: xf(p, x, y, s, a); poly(im, f([(-150, -90), (150, -90), (150, 90), (-150, 90)]), (226, 172, 116)); poly(im, f([(-96, -76), (96, -76), (96, 76), (-96, 76)]), PAPEL); [circ(im, f([(e * 124, -60 + 40 * k)])[0], 6 * s, (190, 132, 84)) for e in (-1, 1) for k in range(4)]
    T(im, 'EMPLASTO', x, y - 30 * s, int(44 * s), (150, 40, 60), 'anton'); T(im, 'BRÁS CUBAS', x, y + 26 * s, int(38 * s), TINTA, 'anton')
def saco(im, x, y, s=1.0, tx='CONTOS'):
    poly(im, [(x - 40 * s, y - 128 * s), (x + 40 * s, y - 128 * s), (x + 26 * s, y - 100 * s), (x - 26 * s, y - 100 * s)], (206, 160, 96)); ell(im, (x, y - 52 * s), 84 * s, 58 * s, (216, 172, 106)); rrect(im, x - 30 * s, y - 106 * s, x + 30 * s, y - 94 * s, 5 * s, (150, 40, 60)); T(im, tx, x, y - 50 * s, int(36 * s), TINTA, 'anton')
def moeda(im, x, y, r, k=1.0): ell(im, (x, y), max(2, r * abs(k)), r, mix(OURO, INK, .25)); ell(im, (x, y), max(1, r * abs(k) * .84), r * .84, OURO)
def pilha(im, x, y, n, r=34): [(ell(im, (x, y - 15 * k), r, r * .3, mix(OURO, INK, .3)), ell(im, (x, y - 15 * k - 5), r, r * .3, OURO)) for k in range(int(n))]
def relb(im, x, y, r, t=0.0, back_=False):
    circ(im, (x, y - r * 1.26), r * .2, OURO, max(3, r * .1)); circ(im, (x, y), r, mix(OURO, INK, .2)); circ(im, (x, y), r * .88, PAPEL); [line(im, (x + r * .74 * math.sin(a), y - r * .74 * math.cos(a)), (x + r * .84 * math.sin(a), y - r * .84 * math.cos(a)), TINTA, max(2, r * .05)) for a in np.linspace(0, 6.28, 13)]; v = -1 if back_ else 1; [line(im, (x, y), (x + r * l * math.sin(v * t * k), y - r * l * math.cos(v * t * k)), TINTA, max(2, r * w)) for l, k, w in ((.64, 2.2, .05), (.42, .18, .08))]; circ(im, (x, y), r * .07, (150, 40, 60))
def colr(im, x, y, s=1.0): [circ(im, (x + 74 * s * math.cos(a), y + 60 * s * math.sin(a)), 13 * s, mix(OURO, WHITE, .3 * (k % 2))) for k, a in enumerate(np.linspace(-.35, math.pi + .35, 13))]; poly(im, [(x, y + 104 * s), (x + 24 * s, y + 74 * s), (x, y + 54 * s), (x - 24 * s, y + 74 * s)], (220, 50, 90))
def casinha(im, x, y, s=1.0, luz=True, c=(248, 240, 222)):
    rrect(im, x - 170 * s, y - 190 * s, x + 170 * s, y, 4, c); poly(im, [(x - 200 * s, y - 180 * s), (x + 200 * s, y - 180 * s), (x + 150 * s, y - 270 * s), (x - 150 * s, y - 270 * s)], (186, 88, 62)); rrect(im, x - 34 * s, y - 130 * s, x + 34 * s, y, 4, (64, 120, 110)); circ(im, (x + 20 * s, y - 64 * s), 5 * s, OURO)
    for e in (-1, 1): rrect(im, x + e * 104 * s - 34 * s, y - 136 * s, x + e * 104 * s + 34 * s, y - 62 * s, 4, (64, 120, 110)); rrect(im, x + e * 104 * s - 25 * s, y - 128 * s, x + e * 104 * s + 25 * s, y - 70 * s, 2, (255, 214, 120) if luz else (70, 90, 120)); line(im, (x + e * 104 * s, y - 128 * s), (x + e * 104 * s, y - 70 * s), (64, 120, 110), 4 * s)
def jorn(im, x, y, s=1.0, tit='BRÁS CUBAS', a=-5, sub='O GÊNIO DO EMPLASTO'):
    f = lambda p: xf(p, x, y, s, a); poly(im, f([(-150, -110), (150, -110), (150, 110), (-150, 110)]), PAPEL); T(im, tit, *f([(0, -74)])[0], int(48 * s), TINTA, 'anton', maxw=int(270 * s)); T(im, sub, *f([(0, -30)])[0], int(24 * s), (150, 40, 60), 'anton', maxw=int(270 * s)); [line(im, *f([(-132 + 142 * j, 2 + 20 * k), (-12 + 142 * j, 2 + 20 * k)]), (170, 156, 136), 5 * s) for j in range(2) for k in range(5)]
def balao(im, s, x, y, w, u, at, tip, size=44, c=WHITE, f='bold'):
    q = ramp(u, at, .35)
    if q <= 0: return
    sp = rich(s, size, w - 60, f, TINTA, (170, 40, 70)); h = sp.shape[0] + 40; k = max(.3, back(q))
    def g(v): bx = clamp(tip[0], x - w / 2 + 56, x + w / 2 - 56); sg = 1 if tip[1] > y else -1; poly(v, [(bx - 24, y + sg * (h / 2 - 8)), (bx + 24, y + sg * (h / 2 - 8)), tip], c); rrect(v, x - w / 2 * k, y - h / 2 * k, x + w / 2 * k, y + h / 2 * k, 30, c)
    layer(im, clamp(q * 2), g); blit(im, sp, x, y, clamp(q * 2 - .6))
def cit(im, s, x, y, w, u, at, size=56, c=PAPEL, tc=TINTA, a2=(170, 40, 70), fonte=None):
    """citação em página de livro"""
    q = P(u, at)
    if q <= 0: return
    sp = rich(s, size, w - 90, 'bold', tc, a2); h = sp.shape[0] + 70 + (44 if fonte else 0)
    def g(v): rrect(v, x - w / 2 + 10, y - h / 2 + 12, x + w / 2 + 10, y + h / 2 + 12, 14, mix(NOITE, INK, .4)); rrect(v, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 14, c); rrect(v, x - w / 2 + 14, y - h / 2 + 18, x - w / 2 + 22, y + h / 2 - 18, 4, a2)
    layer(im, q, g); blit(im, sp, x + 8, y - (20 if fonte else 0), q)
    if fonte: T(im, fonte, x, y + h / 2 - 36, 30, mix(tc, WHITE, .3), 'it', q)
def livf(im, x, y, s=1.0, t=0.0, boca=True, c=(150, 40, 60)):
    """livro aberto que conversa"""
    z = 5 * math.sin(t * 2) * s; poly(im, [(x - 210 * s, y - 120 * s), (x, y - 96 * s), (x + 210 * s, y - 120 * s), (x + 210 * s, y + 120 * s), (x, y + 146 * s), (x - 210 * s, y + 120 * s)], c)
    for e in (-1, 1): poly(im, [(x, y - 104 * s), (x + e * 100 * s, y - 140 * s + z), (x + e * 196 * s, y - 122 * s), (x + e * 196 * s, y + 100 * s), (x + e * 100 * s, y + 84 * s + z), (x, y + 124 * s)], PAPEL if e > 0 else mix(PAPEL, INK, .07)); [line(im, (x + e * 34 * s, y + (62 + 18 * k) * s - 16 * s), (x + e * 168 * s, y + (54 + 18 * k) * s - 20 * s), (200, 184, 156), 5 * s) for k in range(2)]; circ(im, (x + e * 92 * s, y - 40 * s), 25 * s, WHITE); circ(im, (x + e * 92 * s, y - 40 * s), 25 * s, TINTA, 4 * s); circ(im, (x + (e * 92 + 7 * math.sin(t)) * s, y - 38 * s), 11 * s, INK)
    line(im, (x, y - 100 * s), (x, y + 124 * s), (196, 178, 150), 5 * s)
    if boca: ell(im, (x, y + 22 * s), 30 * s, (5 + 15 * abs(math.sin(t * 8))) * s, (130, 34, 50))
def sombcav(im, x, y, s=1.0, a=.5, t=0.0):
    """sombra de cavaleiro na parede"""
    def f(v):
        c = (14, 10, 26); b = 6 * abs(math.sin(t * 4)) * s; ell(v, (x, y - 170 * s - b), 170 * s, 68 * s, c); [line(v, (x + k * s, y - 140 * s - b), (x + (k + 12 * math.sin(t * 4 + k)) * s, y), c, 30 * s) for k in (-130, -86, 86, 130)]; poly(v, [(x + 110 * s, y - 210 * s - b), (x + 190 * s, y - 370 * s - b), (x + 300 * s, y - 330 * s - b), (x + 296 * s, y - 290 * s - b), (x + 226 * s, y - 280 * s - b), (x + 160 * s, y - 130 * s - b)], c); poly(v, [(x + 190 * s, y - 360 * s - b), (x + 200 * s, y - 410 * s - b), (x + 222 * s, y - 356 * s - b)], c); pline(v, [(x - 160 * s, y - 190 * s - b), (x - 230 * s, y - 120 * s - b)], c, 24 * s)
        rrect(v, x - 50 * s, y - 380 * s - b, x + 30 * s, y - 200 * s - b, 34 * s, c); circ(v, (x - 6 * s, y - 420 * s - b), 48 * s, c); pline(v, [(x + 14 * s, y - 330 * s - b), (x + 90 * s, y - 380 * s - b), (x + 110 * s, y - 470 * s - b)], c, 22 * s)
    layer(im, a, f)
def verg(im, h, s, t=0.0): pline(im, [(h[0] + 5 * k * s, h[1] + (18 * k) * s + 0) if k < 3 else (h[0] + (10 + 22 * (k - 2)) * s, h[1] + (36 + 34 * math.sin((k - 2) * .8 + .3 * math.sin(t * 2)) + 8 * (k - 2)) * s) for k in range(8)], (74, 46, 34), 9 * s)
def coroam(im, x, y, s=1.0): poly(im, [(x - 80 * s, y), (x - 92 * s, y - 80 * s), (x - 44 * s, y - 40 * s), (x, y - 100 * s), (x + 44 * s, y - 40 * s), (x + 92 * s, y - 80 * s), (x + 80 * s, y)], OURO); rrect(im, x - 82 * s, y - 6 * s, x + 82 * s, y + 20 * s, 6 * s, mix(OURO, INK, .15)); [circ(im, (x + a * s, y - b * s), 10 * s, c) for a, b, c in ((-92, 84, WHITE), (0, 106, RED), (92, 84, WHITE))]; [circ(im, (x + a * s, y + 7 * s), 7 * s, (220, 50, 90)) for a in (-50, 0, 50)]
def cadp(im, x, y, s=1.0): rrect(im, x - 80 * s, y - 250 * s, x + 80 * s, y - 70 * s, 26 * s, (150, 40, 60)); rrect(im, x - 80 * s, y - 250 * s, x + 80 * s, y - 70 * s, 26 * s, OURO, 7 * s); rrect(im, x - 98 * s, y - 104 * s, x + 98 * s, y - 66 * s, 12 * s, (176, 56, 76)); [rrect(im, x + e * 84 * s - 9 * s, y - 170 * s, x + e * 84 * s + 9 * s, y, 5, OURO) for e in (-1, 1)]; [circ(im, (x - 40 * s + 40 * k * s, y - 180 * s), 6 * s, OURO) for k in range(3)]
def coramor(im, x, y, s, c=(226, 50, 90)): poly(im, [(x + 6 * s * 16 * math.sin(a) ** 3, y - 6 * s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 6.28, 40)], c)
def predio(im, x, y, s=1.0, c=(236, 224, 196)):
    """universidade antiga com torre"""
    rrect(im, x - 230 * s, y - 170 * s, x + 230 * s, y, 3, c); rrect(im, x - 60 * s, y - 400 * s, x + 60 * s, y, 3, mix(c, WHITE, .2)); poly(im, [(x - 74 * s, y - 400 * s), (x + 74 * s, y - 400 * s), (x, y - 470 * s)], (170, 90, 66)); circ(im, (x, y - 330 * s), 36 * s, TINTA); circ(im, (x, y - 330 * s), 30 * s, WHITE); line(im, (x, y - 330 * s), (x, y - 352 * s), TINTA, 4 * s); line(im, (x, y - 330 * s), (x + 15 * s, y - 330 * s), TINTA, 4 * s); [rrect(im, x + a * s - 20 * s, y - 120 * s, x + a * s + 20 * s, y - 40 * s, 18 * s, (90, 110, 140)) for a in (-190, -130, 130, 190)]; rrect(im, x - 28 * s, y - 90 * s, x + 28 * s, y, 26 * s, (96, 60, 46))
def navio(im, x, y, s=1.0, t=0.0): _E.nauz(im, x, y, s, t) if hasattr(_E, 'nauz') else None
def risca(im, x0, x1, y, q, c=RED, th=13): line(im, (x0, y + 8), (lerp(x0, x1, q), lerp(y + 8, y - 8, q)), c, th) if q > .02 else None
def nao(im, x, y, r, q): (circ(im, (x, y), r * max(.1, back(q)), RED), [line(im, (x - e * r * .4, y - r * .4), (x + e * r * .4, y + r * .4), WHITE, r * .2) for e in (-1, 1)]) if q > .05 else None
def osso(im, x, y, s=1.0, a=20): p = xf([(-50, 0), (50, 0)], x, y, s, a); line(im, *p, OSSO, 16 * s); [circ(im, xf([(e * 54, f * 11)], x, y, s, a)[0], 13 * s, OSSO) for e in (-1, 1) for f in (-1, 1)]
def cao(im, x, y, s=1.0, t=0.0, d=1, c=(170, 112, 70), mood='raiva'):
    f = lambda a, b: (x + a * d * s, y + b * s); [line(im, f(a, -50), f(a + 6 * math.sin(t * 8 + a), 0), mix(c, INK, .15 * (a in (-50, 44))), 18 * s) for a in (-50, -34, 30, 44)]; ell(im, f(0, -74), 72 * s, 34 * s, c); pline(im, [f(-66, -86), f(-96, -126 + 8 * math.sin(t * 12))], c, 13 * s); ell(im, f(74, -112), 36 * s, 31 * s, c); ell(im, f(102, -100), 25 * s, 16 * s, mix(c, WHITE, .2)); circ(im, f(122, -106), 7 * s, INK); circ(im, f(80, -120), 5 * s, INK); poly(im, [f(56, -134), f(40, -100), f(66, -108)], mix(c, INK, .4)); line(im, f(70, -134), f(90, -128), INK, 5 * s)
