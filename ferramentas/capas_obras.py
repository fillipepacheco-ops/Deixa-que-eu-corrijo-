# Capas 16:9 das obras com a foto do professor (sem fundo e sem amarelo atrás dele).
# IDENTIDADE POR ETAPA (27/12/2026): PAS 1 = amarelo e roxo, foto à esquerda. PAS 2 = amarelo cheio, PAS 3 = coral: faixa lateral com o número gigante, moldura e foto à DIREITA (html2 e html2_v).
# Obra do PAS 2 ou 3: pôr etapa=2 (ou 3) no dicionário; 'z' = letra do título na largura de 520 px (10 letras cabem em 134). Desenhos do tema: entre x=240 e x=640, y=20 e y=390 na 'frente'; o chão ('frente') cobre x=620 a 1300, y>=640. 'frentev' (vertical) como no PAS 1.
# Uso: python3 capas_obras.py PASTA [chave ...]   -> PASTA/<chave>.jpg (1280x720, YouTube) <chave>-resumo.jpg (vídeo curto do YouTube), <chave>.webp (640x360, app) e <chave>-tiktok.jpg (1080x1920; faixa pela variável FAIXA)
# Obra nova: acrescentar em OBRAS (título em linhas, subtítulo, fundo, cenário SVG atrás e chão SVG na frente).
# O chão (frente) precisa cobrir o canto inferior esquerdo, onde a foto original era cortada em círculo.
import sys, os, math, random, base64
from playwright.sync_api import sync_playwright
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
b64 = lambda f: base64.b64encode(open(os.path.join(D, f), 'rb').read()).decode()
R = random.Random(4)
P = lambda d, f, x='': f'<path d="{d}" fill="{f}" {x}/>'
L = lambda d, c, w, x='': f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {x}/>'
C = lambda x, y, r, f, e='': f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" {e}/>'
G = lambda s, x, y, k=1, r=0: f'<g transform="translate({x} {y}) rotate({r}) scale({k})">{s}</g>'
estrelas = lambda n, c='#cfe0ff': ''.join(C(R.randint(0, 1280), R.randint(0, 560), round(R.uniform(.8, 2.4), 1), c, f'opacity="{R.uniform(.3, .9):.2f}"') for _ in range(n))

# ---------- desenhos ----------
sat = '<rect x="-20" y="-26" width="40" height="52" rx="7" fill="#e9eefb"/><rect x="-86" y="-17" width="58" height="34" rx="3" fill="#3f7bf0"/><rect x="28" y="-17" width="58" height="34" rx="3" fill="#3f7bf0"/>' + L('M-67-17V17M-47-17V17M47-17V17M67-17V17M-28 0H-20M20 0H28', '#cfe0ff', 3) + P('M-16 26 A16 16 0 0 0 16 26Z', '#9fb4dc') + C(0, 44, 5, '#ff5a5a')
globo = C(0, 0, 300, '#12479c') + ''.join(f'<ellipse cx="0" cy="0" rx="{r}" ry="300" fill="none" stroke="#6fb0ff" stroke-width="3" opacity=".5"/>' for r in (75, 150, 230)) + ''.join(L(f'M{-math.sqrt(300**2-y*y):.0f} {y} H{math.sqrt(300**2-y*y):.0f}', '#6fb0ff', 3, 'opacity=".5"') for y in (-200, -100, 0, 100, 200)) + C(0, 0, 300, 'none', 'stroke="#8fc4ff" stroke-width="6"')
pino = P('M0 0 C-14 -34 -46 -56 -46 -92 A46 46 0 0 1 46 -92 C46 -56 14 -34 0 0Z', '#ff4242', 'stroke="#fff" stroke-width="5"') + C(0, -92, 18, '#fff')
def cacto(c='#2f8a5b'):
    return L('M0 0V-190', c, 34) + L('M0 -70 H-46 V-130', c, 24) + L('M0 -96 H48 V-160', c, 24) + ''.join(L(f'M{x} {a}V{b}', '#8fd6ae', 2.5, 'opacity=".5"') for x, a, b in ((-6, -6, -186), (6, -6, -186), (-46, -76, -128), (48, -102, -158))) + C(0, -208, 8, '#ff7aa2') + C(48, -174, 6, '#ff7aa2')
taipa = P('M-90 0V-80H90V0Z', '#b5623c') + ''.join(L(f'M{x} 0V-80', '#8a4427', 3) for x in range(-70, 90, 28)) + L('M-90 -28H90M-90 -54H90', '#8a4427', 3) + P('M-112 -74 L-70 -132 H70 L112 -74Z', '#5d3a2e') + '<rect x="-18" y="-54" width="36" height="54" fill="#3a2019"/><rect x="42" y="-58" width="28" height="26" fill="#3a2019"/>'
def casa(c, t): return f'<rect x="-56" y="-86" width="112" height="120" fill="{c}"/>' + P('M-70 -82 L0 -136 L70 -82Z', t) + '<rect x="-38" y="-62" width="28" height="28" rx="2" fill="#ffe9b8"/><rect x="12" y="-62" width="28" height="28" rx="2" fill="#24334d"/>'
termo = '<rect x="-24" y="-230" width="48" height="220" rx="24" fill="#f4f7ff"/>' + C(0, 10, 44, '#f4f7ff') + C(0, 10, 31, '#f03a3a') + '<rect x="-10" y="-186" width="20" height="190" rx="10" fill="#f03a3a"/>' + L('M34 -190H54M34 -150H48M34 -110H54M34 -70H48', '#f4f7ff', 6)
nuvem = lambda c: C(-70, 0, 46, c) + C(-14, -28, 62, c) + C(56, -8, 50, c) + f'<rect x="-114" y="-4" width="218" height="50" rx="25" fill="{c}"/>'
caravela = P('M-110 0 H110 L78 52 H-80Z', '#6b3b22') + L('M-96 18H98', '#a8683f', 5) + L('M0 0V-170M-66 0V-116M62 0V-120', '#4a2817', 7) + P('M-44 -150 Q12 -112 -44 -52 H52 Q92 -104 52 -150Z', '#f2ead8') + P('M-98 -106 Q-64 -78 -98 -36 H-42 Q-18 -72 -42 -106Z', '#e3d8c0') + P('M38 -110 Q66 -80 38 -34 H90 Q112 -72 90 -110Z', '#e3d8c0') + L('M4 -140V-62M-26 -102H36', '#c8322f', 11) + P('M0 -170 L40 -182 L0 -194Z', '#c8322f')
oca = P('M-110 0 Q-104 -118 0 -126 Q104 -118 110 0Z', '#8d6a3b') + ''.join(L(f'M{x} 0 Q{x*.9:.0f} -80 0 -126', '#5f4524', 3) for x in range(-90, 100, 22)) + P('M-24 0 Q-24 -56 0 -58 Q24 -56 24 0Z', '#2b1c0e')
flecha = L('M0 0H170', '#d9c39a', 6) + P('M168 -13 L204 0 L168 13Z', '#e7ecf5') + P('M0 0 L-24 -15 H10 L30 0 L10 15 H-24Z', '#e0483e')
def palmeira(c='#0f5a3c'): return L('M0 0 Q10 -90 -4 -180', '#3c2a1b', 13) + ''.join(L(f'M-4 -180 Q{x*.6:.0f} {-180-40} {x} {y}', c, 15) for x, y in ((-96, -140), (-74, -196), (70, -200), (92, -142), (-52, -110), (50, -108)))
def arvore(c='#1f6b48'): return L('M0 0V-110', '#3c2219', 18) + C(-46, -130, 58, c) + C(46, -132, 60, c) + C(0, -186, 68, c)
mic = '<g>' + '<rect x="-17" y="0" width="34" height="150" rx="14" fill="#20283f"/><rect x="-24" y="-8" width="48" height="20" rx="8" fill="#8b97b8"/>' + C(0, -44, 46, '#c9d2e8') + ''.join(L(f'M{x} -84V-4', '#7584a8', 3) for x in (-24, -12, 0, 12, 24)) + ''.join(L(f'M-40 {y}H40', '#7584a8', 3) for y in (-68, -56, -44, -32, -20)) + '</g>'
piram = ''.join(f'<rect x="{-130+i*22}" y="{-26*(i+1)}" width="{260-44*i}" height="27" fill="{c}"/>' for i, c in enumerate(('#7c5a8f', '#8a679d', '#9975ac', '#a884ba', '#b793c8'))) + '<rect x="-24" y="-164" width="48" height="36" fill="#6b4a7e"/><rect x="-8" y="-150" width="16" height="22" fill="#2b1638"/><rect x="-14" y="-130" width="28" height="130" fill="#d7bfe3" opacity=".55"/>'
def bandeirinhas(y0, cs):
    s = L(f'M-10 {y0} Q640 {y0+70} 1290 {y0-6}', '#e8ecff', 3)
    for i in range(20):
        x = 20 + i * 66; t = (x + 10) / 1300; y = (1-t)**2*y0 + 2*t*(1-t)*(y0+70) + t*t*(y0-6); s += P(f'M{x} {y:.0f} h44 v36 l-22 -13 l-22 13Z', cs[i % len(cs)])
    return s
def chuva(n): return ''.join(L(f'M{x} {y} l-9 30', '#b9d4ff', 3, 'opacity=".45"') for x, y in ((R.randint(0, 1290), R.randint(60, 620)) for _ in range(n)))
onda = lambda y, c, a=12, w=90, f=0: P(f'M{-w+f} {y} ' + ''.join(f'q{w/4} {-a} {w/2} 0 t{w/2} 0 ' for _ in range(int(1500 / w) + 1)) + 'V740 H-100Z', c)

disco_plano = P('M-330 0 A330 300 0 0 1 330 0 A330 96 0 0 0 -330 0Z', '#9fd0ff', 'opacity=".2"') + L('M-330 0 A330 300 0 0 1 330 0', '#cfe8ff', 5) + P('M-300 40 L-190 150 L-30 190 L130 160 L300 40Z', '#5b4236') + '<ellipse cx="0" cy="16" rx="330" ry="98" fill="#a9bfdc"/><ellipse cx="0" cy="0" rx="330" ry="98" fill="#eef5ff"/><ellipse cx="0" cy="0" rx="296" ry="84" fill="#1f63b4"/>' + P('M-60 -40 Q10 -74 60 -44 Q96 -20 40 -6 Q-10 8 -48 -8 Q-90 -20 -60 -40Z', '#46b173') + P('M-230 -6 Q-180 -46 -130 -22 Q-110 10 -160 34 Q-210 40 -230 -6Z', '#46b173') + P('M90 26 Q160 -4 226 8 Q240 34 170 52 Q100 60 90 26Z', '#46b173') + C(-250, -96, 24, '#ffd34d')
balao_fake = P('M-100 -52 H100 Q124 -52 124 -28 V28 Q124 52 100 52 H-30 L-70 92 L-66 52 H-100 Q-124 52 -124 28 V-28 Q-124 -52 -100 -52Z', '#fff') + '<text x="0" y="24" text-anchor="middle" font-family="Anton" font-size="66" fill="#e5323e">FATO?</text>'

# guerreiro original (Xondaro): cocar, pintura no rosto, colares e microfone
def _pena(a, L, c): return f'<g transform="rotate({a})"><path d="M0 -62 L15 {-L*.62:.0f} L0 {-L} L-15 {-L*.62:.0f}Z" fill="{c}"/><path d="M0 -62V{-L*.9:.0f}" stroke="#0a1420" stroke-width="3" opacity=".4"/></g>'
def guerreiro(sk='#c48c64', extra=''):
    p = ''.join(_pena(-80 + 16 * k, 215 if k % 2 == 0 else 180, ('#ee4248', '#ffce40', '#3080dc')[k % 3]) for k in range(11))
    cont = ''.join(C(-120 + 21.6 * k, 30 + 14.8 * k, 8, ('#ee4248', '#fff', '#ffce40')[k % 3]) + C(120 - 21.6 * k, 30 + 14.8 * k, 8, ('#ee4248', '#fff', '#ffce40')[k % 3]) for k in range(11))
    return G(p, 0, -118) + '<rect x="-74" y="-136" width="148" height="132" rx="40" fill="#18121a"/>' + P('M-34 -26H34L60 6L150 34Q184 50 190 110L196 200H-196L-190 110Q-184 50 -150 34L-60 6Z', sk) + f'<rect x="-32" y="-60" width="64" height="76" rx="10" fill="{sk}"/><rect x="-32" y="-40" width="64" height="40" fill="#0a1420" opacity=".2"/><ellipse cx="0" cy="-96" rx="64" ry="78" fill="{sk}"/>' + L('M-62 -128A62 50 0 0 1 62 -128', '#18121a', 22) + L('M-66 -136A66 60 0 0 1 66 -136', '#f0e2c8', 12) + ''.join(f'<ellipse cx="{d*27}" cy="-98" rx="13" ry="8" fill="#fff"/>' + C(d*27+2, -98, 6, '#0a1420') + L(f'M{d*14} -115L{d*42} -119', '#18121a', 6) + L(f'M{d*22} -77L{d*56} -81M{d*22} -66L{d*51} -70', '#be2228', 6) for d in (-1, 1)) + L('M-18 -56Q0 -48 18 -56', '#7a4a34', 5) + cont + extra
_micr = L('M96 150L52 -20', '#28303e', 24) + C(46, -36, 26, '#ccd6e0') + C(84, 128, 30, '#d8a27a')

# máscara de teatro e Medeia originais (Medeia)
def mascara(c, hc, triste=True):
    cab = ''.join(C(round(126*math.cos(math.radians(a))), round(10+160*math.sin(math.radians(a))), 36, hc) for a in range(160, 382, 17)); olhos = ''.join(f'<ellipse cx="{d*47}" cy="-24" rx="31" ry="18" fill="#22101a" transform="rotate({d*(16 if triste else -16)} {d*47} -24)"/>' + f'<rect x="{d*47-38}" y="-68" width="76" height="12" rx="6" fill="#22101a" transform="rotate({d*(20 if triste else -20)} {d*47} -62)"/>' for d in (-1, 1))
    boca = P('M-52 108 A52 52 0 0 1 52 108 Q26 104 0 88 Q-26 104 -52 108Z', '#22101a') if triste else P('M-46 74 Q0 96 52 60 Q40 112 0 112 Q-34 108 -46 74Z', '#22101a')
    return cab + f'<ellipse cx="0" cy="0" rx="116" ry="152" fill="{c}"/>' + P('M0 -152 A116 152 0 0 1 0 152Z', '#22101a', 'opacity=".16"') + ''.join(C(round(92*math.cos(math.radians(a))), round(-60+88*math.sin(math.radians(a))), 25, hc) for a in range(180, 361, 22)) + olhos + '<rect x="-4" y="-12" width="8" height="42" rx="4" fill="#22101a"/>' + boca
def medeia():
    hc = '#22181a'
    return '<rect x="-94" y="-158" width="188" height="214" rx="62" fill="#22181a"/>' + ''.join(C(d*86, -126+44*k, 27, hc) for d in (-1, 1) for k in range(5)) + P('M-36 -20H36L70 8L146 34Q180 50 184 100L192 200H-192L-184 100Q-180 50 -146 34L-70 8Z', '#84307a') + P('M-146 34L-70 8L160 200H20Z', '#a25a98') + L('M-126 36L20 198M-92 40L64 198M-58 44L108 198', '#5c1f58', 4) + P('M-54 0H54L0 52Z', '#c48c64') + '<rect x="-32" y="-56" width="64" height="72" rx="10" fill="#a87350"/><ellipse cx="0" cy="-96" rx="64" ry="78" fill="#c48c64"/>' + ''.join(C(round(66*math.cos(math.radians(a))), round(-128+52*math.sin(math.radians(a))), 22, hc) for a in range(180, 361, 20)) + L('M-60 -132A62 40 0 0 1 60 -132', '#e8b23e', 11) + C(0, -162, 10, '#ee4248') + ''.join(f'<ellipse cx="{d*27}" cy="-98" rx="14" ry="9" fill="#fff"/>' + C(d*27, -97, 6.5, '#22101a') + L(f'M{d*13} -110L{d*43} -126', '#18101a', 8) for d in (-1, 1)) + L('M0 -94L-7 -74', '#8c5c3e', 5) + L('M-20 -48Q0 -62 20 -48', '#963a3a', 7) + C(-108, 32, 18, '#e8b23e')
templo = ''.join(f'<rect x="{-250-18*k}" y="{-36+12*k}" width="{500+36*k}" height="13" fill="{c}"/>' for k, c in enumerate(('#cfc9bd', '#b9b2a6', '#a29b90'))) + '<rect x="-226" y="-236" width="452" height="200" fill="#4c3a4a"/>' + ''.join(f'<rect x="{-226+82*k}" y="-226" width="36" height="190" fill="#ded8ca"/><rect x="{-234+82*k}" y="-236" width="52" height="14" fill="#efe9dc"/>' for k in range(6)) + '<rect x="-246" y="-262" width="492" height="30" fill="#d3ccbe"/>' + P('M-262 -262H262L0 -352Z', '#ded8ca') + P('M-180 -274H180L0 -336Z', '#a79f92')
carro_ = C(0, -70, 118, '#ffb036') + ''.join(L(f'M{140*math.cos(a):.0f} {-70+140*math.sin(a):.0f}L{180*math.cos(a):.0f} {-70+180*math.sin(a):.0f}', '#ffb036', 14) for a in [k*math.pi/6 for k in range(12)])

# barraca de mamulengo e bonecos originais (Auto da Virtude da Esperança)
def flor_(x, y, r, c): return ''.join(C(round(x + r * .6 * math.cos(k * 1.2566), 1), round(y + r * .6 * math.sin(k * 1.2566), 1), round(r * .42, 1), c) for k in range(5)) + C(x, y, round(r * .28, 1), '#ffe282')
def boneco(c, sk, chapeu, extra='', bigode=False):
    cab = {'cartola': '<rect x="-56" y="-238" width="112" height="92" fill="#341e4a"/><rect x="-56" y="-172" width="112" height="22" fill="#ffce40"/><rect x="-92" y="-156" width="184" height="18" rx="9" fill="#341e4a"/>', 'bone': P('M-70 -136A70 48 0 0 1 70 -136Z', '#fac846') + '<rect x="-4" y="-148" width="112" height="17" rx="8" fill="#c89f38"/>', 'flor': P('M-80 -60V-120A80 74 0 0 1 80 -120V-60H58V-110A58 40 0 0 0 -58 -110V-60Z', '#241a1c') + flor_(54, -158, 34, '#ffce40')}[chapeu]
    return L('M-54 30L-120 60L-150 -40M54 30L120 60L150 -40', c, 40) + C(-150, -52, 23, sk) + C(150, -52, 23, sk) + P('M-34 -24H34L74 -8L150 190H-150L-74 -8Z', c) + extra + f'<rect x="-26" y="-50" width="52" height="56" rx="10" fill="{sk}"/><ellipse cx="0" cy="-96" rx="73" ry="75" fill="{sk}"/>' + ''.join(C(d * 74, -92, 13, sk) + C(d * 42, -74, 15, '#e2544a', 'opacity=".75"') + f'<ellipse cx="{d*27}" cy="-100" rx="16" ry="15" fill="#fff"/>' + C(d * 27, -99, 7, '#0a141e') + L(f'M{d*13} -124L{d*43} -124', '#241a1c', 7) + L(f'M{d*24} -62V-28', '#0a141e', 4, 'opacity=".4"') for d in (-1, 1)) + C(0, -80, 13, '#d0705a') + (P('M0 -71L-22 -74L-44 -62L-20 -58L0 -61L20 -58L44 -62L22 -74Z', '#241a1c') if bigode else '') + '<rect x="-21" y="-53" width="42" height="16" rx="4" fill="#601c22"/><rect x="-17" y="-52" width="34" height="6" fill="#fff"/>' + cab
cheiroso_ = boneco('#783caa', '#c48c64', 'cartola', P('M-46 -14L0 6L46 -14V28L0 10L-46 28Z', '#ffce40') + C(0, 60, 8, '#ffce40') + C(0, 102, 8, '#ffce40'), True)
benedito_ = boneco('#d63430', '#7a4e34', 'bone', P('M-52 -10H52L0 44Z', '#ffce40'))
marieta_ = boneco('#288cbe', '#9e6846', 'flor', flor_(-60, 70, 26, '#fff') + flor_(6, 110, 26, '#ffce40') + flor_(66, 60, 26, '#ffaabe'))
def tolda_(dentro):
    ch = ''.join(flor_(-225 + 90 * i + 45 * (j % 2), -150 + 62 * j, 26, ('#ffce40', '#fff', '#ff96b4')[(i + j) % 3]) for i in range(6) for j in range(3) if -225 + 90 * i + 45 * (j % 2) < 250)
    return '<rect x="-270" y="-480" width="540" height="480" fill="#462a1e"/><rect x="-236" y="-432" width="472" height="252" fill="#241632"/>' + dentro + '<rect x="-270" y="-196" width="540" height="196" fill="#c4283c"/>' + ch + '<rect x="-284" y="-212" width="568" height="26" rx="6" fill="#e8b23e"/>' + P('M-270 -470H-230L-204 -320L-240 -212H-270ZM270 -470H230L204 -320L240 -212H270Z', '#a02034') + '<rect x="-270" y="-500" width="540" height="76" fill="#cf4138"/>' + ''.join(flor_(-225 + 90 * i, -464, 23, ('#ffce40', '#fff', '#ff96b4')[i % 3]) for i in range(6)) + ''.join(f'<ellipse cx="{-236+67.5*k}" cy="-424" rx="34" ry="17" fill="{("#ffce40", "#54c878")[k % 2]}"/>' for k in range(8)) + P('M-294 -496H294L0 -590Z', '#932030') + C(0, -596, 14, '#e8b23e')
def cortina_(w=150): return ''.join(f'<rect x="{x+w/7*k:.1f}" y="-20" width="{w/14+1:.1f}" height="780" fill="#7a1626"/><rect x="{x+w/7*k+w/14:.1f}" y="-20" width="{w/14+1:.1f}" height="780" fill="#b01c2c"/>' for x in (-20, 1300 - w) for k in range(7)) 

# cristal poroso (MOF), frasco, medalha e moléculas originais (Nobel de Química 2025)
_DEF = '<defs>' + ''.join(f'<radialGradient id="{i}" cx=".34" cy=".3" r=".75"><stop offset="0" stop-color="{a}"/><stop offset=".45" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></radialGradient>' for i, a, b, c in (('bm', '#d8ecff', '#4fa0f5', '#1c4f9c'), ('by', '#fff6c8', '#ffce40', '#a87410'), ('bv', '#f3dcff', '#b06af0', '#5a2496'), ('br', '#ffc9c4', '#ee4248', '#8a1620'), ('bw', '#fff', '#e6ebf5', '#96a2ba'), ('bc', '#aeb8d0', '#5c6888', '#2a3148'))) + '</defs>'
def mof_(s=120, ry=28, rx=-20, n=2, cheio=True):
    def pj(x, y, z):
        a, b = math.radians(ry), math.radians(rx); x, z = x*math.cos(a)+z*math.sin(a), -x*math.sin(a)+z*math.cos(a); y, z = y*math.cos(b)-z*math.sin(b), y*math.sin(b)+z*math.cos(b); k = 1/(1-.1*z); return x*s*k, y*s*k, z, k
    it = []; o = n/2; N = range(n+1)
    for i in N:
        for j in N:
            for k in N:
                p = pj(i-o, j-o, k-o); it.append((p[2], C(round(p[0]), round(p[1]), round(s*.17*p[3], 1), 'url(#bm)')))
                for d in ((1,0,0),(0,1,0),(0,0,1)):
                    if i+d[0] <= n and j+d[1] <= n and k+d[2] <= n:
                        q = pj(i-o+d[0], j-o+d[1], k-o+d[2]); m = ((p[0]+q[0])/2, (p[1]+q[1])/2); hx = 'M' + 'L'.join('%.0f %.0f' % pj(i-o+d[0]*(.5+.15*math.cos(g))+(0 if d[0] else .15*math.sin(g)), j-o+d[1]*(.5+.15*math.cos(g))+(.15*math.sin(g) if d[0] else 0), k-o+d[2]*(.5+.15*math.cos(g)))[:2] for g in [math.pi/3*h for h in range(6)]) + 'Z'
                        it.append(((p[2]+q[2])/2-.02, L(f'M{p[0]:.0f} {p[1]:.0f}L{q[0]:.0f} {q[1]:.0f}', '#7d89ab', round(s*.08, 1)) + f'<path d="{hx}" fill="#3a4464" stroke="#aab5d2" stroke-width="{s*.03:.1f}"/>'))
                if cheio and i < n and j < n and k < n: q = pj(i-o+.5, j-o+.5, k-o+.5); it.append((q[2], C(round(q[0]), round(q[1]), round(s*.27*q[3], 1), 'url(#bv)')))
    return _DEF + ''.join(v for _, v in sorted(it, key=lambda t: t[0]))
medalha_ = P('M-70 -230H-10L26 -90H-26Z', '#3080dc') + P('M70 -230H10L-26 -90H26Z', '#7db2f0') + C(0, 0, 122, 'url(#by)') + C(0, 0, 100, 'none', 'stroke="#9a6a12" stroke-width="6"') + P('M-40 40L-12 -14V-52H12V-14L40 40Z', '#ff7a30') + L('M-14 -54V-14L-44 42H44L14 -14V-54M-20 -56H20', '#fff', 7)
agua_ = C(-27, 21, 16, 'url(#bw)') + C(27, 21, 16, 'url(#bw)') + C(0, 0, 25, 'url(#br)')
co2_ = C(-36, 0, 21, 'url(#br)') + C(36, 0, 21, 'url(#br)') + C(0, 0, 25, 'url(#bc)')
o2_ = C(-15, 0, 23, 'url(#br)') + C(15, 0, 23, 'url(#br)'); h2_ = C(-12, 0, 17, 'url(#bw)') + C(12, 0, 17, 'url(#bw)')
def malha_(c='#8fb4ff'): return ''.join(L(f'M{x} {y}l104 60M{x} {y}l-104 60M{x} {y}v-120', c, 2, 'opacity=".16"') for x in range(0, 1400, 208) for y in range(60, 800, 240)) + ''.join(L(f'M{x} {y}l104 60M{x} {y}l-104 60M{x} {y}v-120', c, 2, 'opacity=".16"') for x in range(104, 1400, 208) for y in range(180, 800, 240))

# vitrais, rosácea, monja e flor originais (O Rubor Sanguinis)
def vitral_(cs, id_, w=150, h=290, ic=''):
    st = w / 5; p = ''.join(f'<path d="M{(i + .5 * (j % 2)) * st:.1f} {(j - 1) * st * .8:.1f}l{st/2:.1f} {st*.8:.1f}l{-st/2:.1f} {st*.8:.1f}l{-st/2:.1f} {-st*.8:.1f}Z" fill="{cs[R.randrange(len(cs))]}" stroke="#180c18" stroke-width="2.5"/>' for j in range(-1, int(h / st * 1.3) + 2) for i in range(7)); a = f'M0 {h}V{w/2}A{w/2} {w/2} 0 0 1 {w} {w/2}V{h}Z'
    return f'<g transform="translate({-w/2} {-h})"><clipPath id="{id_}"><path d="{a}"/></clipPath><g clip-path="url(#{id_})">{p}</g>' + (C(w/2, h*.52, w*.36, '#180c18') + C(w/2, h*.52, w*.33, '#e8b23e') + C(w/2, h*.52, w*.3, '#4a1030') + G(ic, w/2, h*.52, w/300) if ic else '') + f'<path d="{a}" fill="none" stroke="#120810" stroke-width="9"/></g>'
gota_ = P('M0 -120C30 -60 60 -34 60 6A60 60 0 0 1 -60 6C-60 -34 -30 -60 0 -120Z', '#ee4248') + L('M-36 20A38 38 0 0 0 -8 44', '#fff', 9)
rosa_ = L('M0 0Q14 -120 0 -240', '#3e8e54', 13) + '<ellipse cx="-44" cy="-96" rx="46" ry="18" fill="#54c878" transform="rotate(28 -44 -96)"/><ellipse cx="44" cy="-140" rx="46" ry="18" fill="#54c878" transform="rotate(-28 44 -140)"/>' + ''.join(f'<ellipse cx="{r}" cy="0" rx="{l}" ry="{w}" fill="{c}" transform="translate(0 -250) rotate({a0 + 360 / n * j})"/>' for n, r, l, w, c, a0 in ((8, 62, 52, 34, '#b8303c', 0), (8, 44, 42, 28, '#ee4248', 22), (5, 22, 28, 20, '#f6858a', 0)) for j in range(n)) + C(0, -250, 19, '#e8b23e')
def monja_(c='#36285c', v='#1e183a', sk='#e0b088'):
    return P('M-100 -100A100 98 0 0 1 100 -100L128 150H-128Z', v) + P('M-60 -8H60L142 38L178 96L190 190H-190L-178 96L-142 38Z', c) + '<ellipse cx="0" cy="8" rx="98" ry="52" fill="#ece6de"/><ellipse cx="0" cy="-88" rx="82" ry="98" fill="#faf6ee"/><ellipse cx="0" cy="-90" rx="58" ry="68" fill="' + sk + '"/>' + P('M-60 -130A60 42 0 0 1 60 -130Z', '#faf6ee') + L('M-90 -100A90 90 0 0 1 90 -100', v, 22) + L('M-78 -100A78 80 0 0 1 78 -100', '#e8b23e', 6) + ''.join(L(f'M{d*25-12} -94A12 7 0 0 0 {d*25+12} -94', '#0a141e', 5) + L(f'M{d*12} -116L{d*38} -112', '#5a3a2a', 5) + C(d * 38, -70, 11, '#f08a80') for d in (-1, 1)) + '<ellipse cx="0" cy="-52" rx="13" ry="14" fill="#5c1a24"/>' + L('M-52 28A54 48 0 0 0 52 28', '#e8b23e', 5) + '<rect x="-6" y="66" width="12" height="60" rx="3" fill="#e8b23e"/><rect x="-24" y="82" width="48" height="12" rx="3" fill="#e8b23e"/>'
rosacea_ = C(0, 0, 300, 'none', 'stroke="#f0b090" stroke-width="6"') + C(0, 0, 100, 'none', 'stroke="#f0b090" stroke-width="5"') + ''.join(L(f'M{100*math.cos(a):.0f} {100*math.sin(a):.0f}L{215*math.cos(a):.0f} {215*math.sin(a):.0f}', '#f0b090', 5) + C(round(255*math.cos(a)), round(255*math.sin(a)), 42, 'none', 'stroke="#f0b090" stroke-width="5"') for a in [k * math.pi / 6 for k in range(12)])
notas_ = lambda n, w, c='#ffd98a': ''.join(L(f'M0 {q*22}H{w}', '#e0b09a', 3, 'opacity=".7"') for q in range(4)) + ''.join(f'<rect x="{18+k*(w-40)/(n-1)-9:.0f}" y="{33-h*11-9}" width="18" height="18" rx="2" fill="{c}"/>' for k, h in enumerate((-3, 0, 2, 3, 2, 4, 3, 1, 2, 0, -1, -3)[:n]))
_VR = ('#a01828', '#d22c34', '#781028', '#e8783c'); _VB = ('#2454a0', '#3c82c8', '#5a46aa', '#78bedc'); _VG = ('#286e54', '#46a06e', '#be3246', '#6eb4dc'); _VO = ('#be8228', '#dca83c', '#783c82', '#3c5aaa')

# violino, lustre, partitura e músico barroco originais (Concerto Grosso, Corelli)
def xarv_(c='#1e1416', k='#f4e2ba'): return P('M-26 0L-9 -40L-8 -150H8L10 -40L30 0Z', c) + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}"/>' + ''.join(L(f'M{x+a*.28*math.cos(t):.0f} {y+b*.28*math.sin(t):.0f}L{x+a*.76*math.cos(t):.0f} {y+b*.76*math.sin(t):.0f}', k, 4) for t in (-2.7, -2.15, -1.6, -1.05, -.5)) for x, y, a, b in ((0, -200, 78, 62), (-62, -166, 56, 44), (62, -168, 56, 44)))
def vagao_(x): return f'<rect x="{x}" y="-150" width="190" height="114" rx="6" fill="#1e1416"/>' + ''.join(L(f'M{x+26+34*j} -136V-52', '#f4e2ba', 5) for j in range(5)) + ''.join(P(f'M{x+20+56*j} -148h42l-21 -42Z', '#ee4248') for j in range(3)) + ''.join(C(x + w, -24, 27, '#1e1416') + C(x + w, -24, 15, 'none', 'stroke="#f4e2ba" stroke-width="5"') for w in (48, 142))
dragao_ = vagao_(126) + vagao_(336) + '<rect x="-70" y="-210" width="188" height="170" rx="16" fill="#1e1416"/>' + P('M34 -206H70L82 -300H22Z', '#1e1416') + P('M-60 -206L-212 -188L-228 -132L-60 -112Z', '#1e1416') + P('M-60 -96L-216 -76L-198 -34L-60 -40Z', '#1e1416') + ''.join(P(f'M{-80-24*j} {-116-3*j}h-20l10 27Z', '#fff') + P(f'M{-80-24*j} {-90+3*j}h-20l10 -25Z', '#fff') for j in range(6)) + C(-98, -164, 22, '#ffce40') + C(-103, -164, 10, '#ee4248') + L('M-70 -196L-124 -180', '#f4e2ba', 7) + P('M-20 -208H-50L-8 -272Z', '#ee4248') + ''.join(L(f'M{100-26*j} -190V-62', '#f4e2ba', 5) for j in range(5)) + ''.join(C(x, -24, 34, '#1e1416') + C(x, -24, 20, 'none', 'stroke="#f4e2ba" stroke-width="6"') for x in (70, -24))
fogo_ = P('M-222 -112L-420 -150L-392 -106L-430 -72L-222 -82Z', '#ee4248') + P('M-222 -108L-350 -130L-330 -102L-356 -82L-222 -88Z', '#ff7a30') + P('M-222 -104L-290 -112L-280 -98L-292 -90L-222 -92Z', '#ffce40')
xsol_ = ''.join(f'<path d="M-9 -84L9 -84L0 -120Z" fill="#ee4248" transform="rotate({22.5*k})"/>' for k in range(16)) + C(0, 0, 74, '#ee4248') + C(-25, -10, 8, '#1e1416') + C(25, -10, 8, '#1e1416') + L('M-28 40Q0 14 28 40', '#1e1416', 8)
papel_ = lambda x, y, w, h: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f4e2ba"/><rect x="{x+14}" y="{y+14}" width="{w-28}" height="{h-28}" fill="none" stroke="#1e1416" stroke-width="7"/>'
chama_ = P('M-44 0 C-60 -50 -30 -70 -22 -58 C-24 -100 0 -130 6 -146 C14 -110 34 -92 32 -66 C44 -78 46 -88 44 -98 C66 -60 56 -20 44 0Z', '#ee4248') + P('M-28 0 C-38 -34 -14 -48 -8 -66 C4 -50 28 -40 28 0Z', '#ff7a30') + P('M-14 0 C-18 -20 0 -28 2 -40 C12 -26 16 -14 14 0Z', '#ffce40')
violino_ = '<rect x="-7" y="-190" width="14" height="184" fill="#14100f"/>' + C(0, -200, 13, '#5c2a16') + ''.join(L(f'M{d*20} {-182+14*k}H0', '#5c2a16', 6) for k, d in enumerate((-1, 1, -1, 1))) + C(0, -30, 43, '#6b3017') + C(0, 46, 55, '#6b3017') + P('M-31 -40H31L26 4L42 40H-42L-26 4Z', '#6b3017') + C(0, -30, 37, '#c06030') + C(0, 46, 48, '#c06030') + P('M-26 -40H26L21 4L36 40H-36L-21 4Z', '#c06030') + C(-14, -36, 13, '#d98a58', 'opacity=".6"') + C(-18, 54, 16, '#d98a58', 'opacity=".6"') + ''.join(L(f'M{d*17} -4Q{d*24} 8 {d*18} 14T{d*23} 28', '#14100f', 4) for d in (-1, 1)) + P('M-10 88H10L6 50H-6Z', '#14100f') + L('M-15 24H15', '#f0d6a0', 6) + ''.join(L(f'M{d} -186V56', '#f0e8d6', 1.6) for d in (-4, -1.4, 1.4, 4))
arco_ = L('M-230 0H230', '#f6eedc', 6) + L('M-230 -12Q0 -40 230 -12', '#7a4426', 9) + L('M-230 0V-14', '#14100f', 14) + L('M230 0V-14', '#7a4426', 8)
def vela_(x): return f'<rect x="{x-7}" y="-52" width="14" height="50" fill="#f6ecd6"/>' + C(x, -66, 26, '#ffd27a', 'opacity=".25"') + f'<ellipse cx="{x}" cy="-65" rx="6" ry="13" fill="#ffb64a"/>' + L(f'M{x-14} 0H{x+14}', '#e8b23e', 6)
lustre_ = L('M0 -300V10', '#e8b23e', 5) + ''.join(L(f'M{-x} 0Q{-x} 48 0 48Q{x} 48 {x} 0', '#e8b23e', 7) for x in (56, 104)) + C(0, 14, 14, '#e8b23e') + ''.join(vela_(x) for x in (-104, -56, 0, 56, 104))
folha_ = '<rect x="-130" y="-170" width="260" height="340" rx="4" fill="#f8eed4"/>' + ''.join(''.join(L(f'M-108 {-126+82*j+10*k}H108', '#8c7058', 2) for k in range(5)) + ''.join(f'<ellipse cx="{-84+34*i}" cy="{-106+82*j+[0,10,-6,14,4,-10][(i+j)%6]}" rx="8" ry="6" fill="#14100f"/>' + L(f'M{-77+34*i} {-106+82*j+[0,10,-6,14,4,-10][(i+j)%6]}v-34', '#14100f', 3) for i in range(6)) for j in range(4))
def nota_(c): return '<g>' + f'<ellipse cx="0" cy="0" rx="20" ry="15" fill="{c}" transform="rotate(-20)"/><ellipse cx="70" cy="-10" rx="20" ry="15" fill="{c}" transform="rotate(-20 70 -10)"/>' + L('M18 -4V-96M88 -14V-106', c, 7) + L('M18 -92L88 -102', c, 18) + '</g>'
def musico_(c, hc='#e8e2d8', sk='#e0b088'):
    return ''.join(C(d * 36, -96 + 24 * k, 21, hc) for d in (-1, 1) for k in range(4)) + f'<rect x="-62" y="-40" width="124" height="190" rx="38" fill="{c}"/>' + L('M0 -20V140', '#e8b23e', 5) + C(0, -78, 34, sk) + ''.join(C(x, -108 + abs(x) * .28, 19, hc) for x in (-26, -9, 9, 26)) + C(-12, -78, 4, '#14100f') + C(12, -78, 4, '#14100f') + L('M-10 -64Q0 -56 10 -64', '#963a3a', 4) + '<ellipse cx="0" cy="-24" rx="17" ry="14" fill="#fff"/><ellipse cx="0" cy="-36" rx="22" ry="13" fill="#fff"/>' + G(violino_, 36, -18, .6, 76) + G(arco_, 26, 0, .36, -68) + C(-4, 74, 15, sk)
parede_ = ''.join(f'<rect x="{x}" y="70" width="230" height="430" fill="#1b4450" stroke="#a98a48" stroke-width="5"/><rect x="{x+16}" y="86" width="198" height="398" fill="none" stroke="#6c6646" stroke-width="2"/>' for x in range(-20, 1300, 262)) + '<rect x="-20" y="0" width="1320" height="26" fill="#a98a48"/>'

# quermesse na garoa: diabinho sambista, barraca, alvo, flecha e prédios originais (Tiro ao Álvaro)
alvo_ = ''.join(C(0, 0, r, '#ee4248' if j % 2 == 0 else '#fff') for j, r in enumerate((100, 80, 60, 40, 20)))
flechac_ = L('M-190 0H-30', '#e2c496', 10) + ''.join(P(f'M{-200+k} 0H{-166+k}L{-186+k} {d*26}H{-220+k}Z', '#ee4248' if k else '#fff') for k in (0, 26) for d in (-1, 1)) + P('M0 30L-44 -8A25 25 0 0 1 0 -26A25 25 0 0 1 44 -8Z', '#ee4248', 'transform="translate(-14 0) rotate(-90)"')
pandeiro_ = C(0, 0, 78, '#b06e3c') + C(0, 0, 64, '#f6e8ce') + ''.join(C(round(72*math.cos(k*math.pi/3)), round(72*math.sin(k*math.pi/3)), 15, '#e8b23e') + C(round(72*math.cos(k*math.pi/3)), round(72*math.sin(k*math.pi/3)), 5, '#7a5234') for k in range(6))
def diabo_(c='#fff', inst=pandeiro_):
    return L('M110 170L156 130L142 70L166 24', '#8e2a34', 11) + P('M166 -6L190 36H144Z', '#8e2a34') + ''.join(P(f'M{d*28} -150L{d*62} -132L{d*70} -206Z', '#fae2b4') + P(f'M{d*60} -108L{d*106} -126L{d*62} -70Z', '#de3a3a') for d in (-1, 1)) + f'<rect x="-112" y="2" width="224" height="190" rx="56" fill="{c}"/>' + ''.join(L(f'M-98 {50+34*k}H98', '#10142e', 9, 'opacity=".13"') for k in range(4)) + '<rect x="-26" y="-34" width="52" height="56" rx="10" fill="#8e2a34"/><ellipse cx="0" cy="-92" rx="72" ry="74" fill="#de3a3a"/><ellipse cx="0" cy="-148" rx="92" ry="14" fill="#e2be6e"/><rect x="-48" y="-192" width="96" height="44" rx="7" fill="#f0d082"/><rect x="-48" y="-168" width="96" height="16" fill="#0a141e"/>' + ''.join(C(d*27, -100, 15, '#fff') + C(d*27, -99, 7, '#0a141e') + L(f'M{d*12} -120L{d*44} -130', '#0a141e', 7) for d in (-1, 1)) + P('M-32 -66H32Q26 -28 0 -28T-32 -66Z', '#60101e') + '<rect x="-24" y="-66" width="48" height="8" fill="#fff"/>' + G(inst, 6, 116, .85) + C(-72, 112, 21, '#de3a3a') + C(78, 112, 21, '#de3a3a')
violaoc_ = G(C(0, 40, 54, '#c47434') + C(0, -26, 40, '#c47434') + C(0, -4, 17, '#14100f') + '<rect x="-8" y="-190" width="16" height="176" fill="#f0d6a0"/><rect x="-13" y="-222" width="26" height="40" rx="4" fill="#14100f"/>' + L('M-22 62H22', '#14100f', 8), -14, 0, .95, 58)
def cidade_(y=430):
    o = ''; x = -20
    while x < 1300:
        w, h = R.randint(60, 110), R.randint(140, 330); o += f'<rect x="{x}" y="{y-h}" width="{w}" height="{h+300}" fill="#2a2450"/>' + ''.join(f'<rect x="{xx}" y="{yy}" width="9" height="13" fill="#ffd078" opacity=".55"/>' for xx in range(x+12, x+w-14, 22) for yy in range(y-h+16, y+200, 28) if R.random() < .28); x += w + R.randint(4, 18)
    return o
toldo_ = lambda n=13, w=100: ''.join(P(f'M{-20+w*k} -10H{-20+w*(k+1)}V44A{w/2} 30 0 0 1 {-20+w*k} 44Z', '#ee4248' if k % 2 == 0 else '#faf0e0') for k in range(n))

# garimpo ao entardecer: diamantes, bateia, serra, atabaque e cantador originais (O Canto dos Escravos)
def gema_(c, a, b): return P('M-60 -14L-34 -44H34L60 -14L0 62Z', c) + P('M-60 -14L-34 -44L-24 -14Z', a) + P('M-34 -44H34L24 -14H-24Z', '#fff', 'opacity=".72"') + P('M34 -44L60 -14H24Z', a, 'opacity=".6"') + P('M24 -14H60L0 62Z', b)
_G6 = (('#ee4248', '#f59a9c', '#a82a34'), ('#40c4e0', '#a4e2f0', '#2a8aa4'), ('#ffce40', '#ffe8a4', '#b88e20'), ('#ff7a30', '#ffba94', '#b45020'), ('#54c878', '#ace6bc', '#368a50'), ('#beb8f0', '#e0dcfa', '#8480b4'))
bateia_ = P('M-250 -110A250 110 0 0 0 250 -110Z', '#704428') + '<ellipse cx="0" cy="-110" rx="250" ry="62" fill="#b07446"/><ellipse cx="0" cy="-106" rx="222" ry="50" fill="#3c82a0"/>' + ''.join(G(gema_(*g), (k - 2.5) * 66, -126 - 8 * (k % 2), .62) for k, g in enumerate(_G6))
atabaque_ = P('M-62 -120H62L70 -40L40 130H-40L-70 -40Z', '#965832') + ''.join(L(f'M{d} -112L{(d+16)*.9:.0f} -16', '#eee2c8', 5) for d in (-56, -28, 0, 28, 50)) + L('M-67 -14H67M-50 76H50', '#e8b23e', 9) + '<ellipse cx="0" cy="-120" rx="64" ry="21" fill="#f4e8d0" stroke="#6e4026" stroke-width="6"/>'
def cantador_(c='#eee2c8', sk='#5c3a28'): return f'<rect x="-128" y="6" width="256" height="230" rx="70" fill="{c}"/><rect x="-30" y="-40" width="60" height="70" rx="12" fill="#45291c"/>' + P('M0 40L-46 2L-66 34L-30 62ZM0 40L46 2L66 34L30 62Z', '#fbf6ea') + C(-68, -86, 16, sk) + C(68, -86, 16, sk) + f'<ellipse cx="0" cy="-92" rx="68" ry="76" fill="{sk}"/><ellipse cx="0" cy="-136" rx="124" ry="22" fill="#c4a05c"/>' + P('M-66 -138L-54 -188L0 -202L54 -188L66 -138Z', '#d4b06a') + L('M-62 -148H62', '#96723e', 9) + ''.join(L(f'M{d*28-13} -98A14 9 0 0 0 {d*28+13} -98', '#1c120e', 5) + L(f'M{d*14} -116L{d*44} -120', '#1c120e', 7) for d in (-1, 1)) + '<ellipse cx="0" cy="-52" rx="15" ry="14" fill="#3a1418"/>'
def serra_(): return C(1010, 250, 120, '#ffd27a', 'opacity=".25"') + C(1010, 250, 84, '#ffd27a', 'opacity=".45"') + P('M-20 430L120 330L240 390L380 260L520 370L680 300L840 390L990 270L1140 370L1300 310V740H-20Z', '#5c364c') + P('M-20 520L200 440L420 510L640 440L880 510L1100 440L1300 500V740H-20Z', '#462c3a')

# céu de sinais: mãos abertas, tambor surdo, constelação e ondas de vibração originais (Libras)
def mao_(sk='#d8a07a', mg='#40c4e0'): 
    d = '#7a4e38'; return L('M0 60V210', mg, 84) + ''.join(L(a, d, 34) + L(a, sk, 28) for a in ('M-36 -10L-54 -108', 'M-13 -18L-18 -136', 'M12 -16L18 -126', 'M36 -6L50 -92', 'M38 44L92 -8')) + f'<rect x="-52" y="-32" width="104" height="112" rx="34" fill="{sk}"/>' + L('M-32 14Q0 0 32 14M-24 42Q4 30 24 44', d, 5)
surdao_ = P('M-120 -70V80A120 34 0 0 0 120 80V-70Z', '#2c6cc4') + ''.join(L(f'M{x} {-52+abs(16-abs(x)*.14):.0f}V{96-abs(x)*.1:.0f}', '#cfd8ea', 7) for x in (-84, -42, 0, 42, 84)) + L('M-120 78A120 34 0 0 0 120 78', '#cfd8ea', 14) + '<ellipse cx="0" cy="-70" rx="122" ry="36" fill="#f6ecd4" stroke="#cfd8ea" stroke-width="12"/>'
def vibra_(n=4, r=90, c='#40c4e0'): return ''.join(f'<ellipse cx="0" cy="0" rx="{r+46*k}" ry="{(r+46*k)*.34:.0f}" fill="none" stroke="{c}" stroke-width="7" opacity="{.85-.18*k:.2f}"/>' for k in range(n))
_LB = [(0, -130), (-112, -30), (96, -52), (-84, 104), (120, 86), (-150, 190)]
libra_ = ''.join(L(f'M{_LB[a][0]} {_LB[a][1]}L{_LB[b][0]} {_LB[b][1]}', '#ffe8a4', 5) for a, b in ((0, 1), (0, 2), (1, 2), (1, 3), (2, 4), (3, 5))) + ''.join(P(''.join(f'{"M" if i == 0 else "L"}{x+(24 if i%2==0 else 10)*math.sin(i*math.pi/5):.1f} {y-(24 if i%2==0 else 10)*math.cos(i*math.pi/5):.1f}' for i in range(10)) + 'Z', '#ffce40') for x, y in _LB)
def feixes_(): return ''.join(P(f'M{x-20} -10H{x+20}L{x+d+150} 740H{x+d-150}Z', c, 'opacity=".20"') for x, d, c in ((140, 60, '#40c4e0'), (520, -70, '#dc5ac8'), (860, 60, '#ffce40'), (1190, -40, '#40c4e0')))

# fio de contas e protetoras originais (Quatro Contas)
CT_ = ('#e8323e', '#ffc832', '#28a85c', '#f4f2ea')
def conta_(x, y, r, c): return C(x, y, r, c) + C(x, y, r, '#120a26', 'opacity=".18"') + C(round(x - r * .1, 1), round(y - r * .12, 1), round(r * .88, 1), c) + C(round(x - r * .34, 1), round(y - r * .36, 1), round(r * .26, 1), '#fff', 'opacity=".75"')
def fio_(x0, x1, y, h, n, r, cs=CT_):
    pt = lambda t: (round(x0 + (x1 - x0) * t, 1), round(y + h * math.sin(math.pi * t), 1)); return L('M' + ' L'.join(f'{a} {b}' for a, b in (pt(k / 40) for k in range(41))), '#e9dfc8', 4) + ''.join(conta_(*pt(k / (n - 1)), r, cs[k % len(cs)]) for k in range(n))
def protetora_(c, sk, folha=False):
    cab = ''.join(f'<g transform="translate(0 -40) rotate({a})">' + P('M-15 -84 Q0 -176 15 -84Z', '#3fbf6a' if k % 2 else '#239a50') + '</g>' for k, a in enumerate(range(-78, 79, 26))) if folha else P('M-92 -60 A94 100 0 0 1 92 -60 L78 -52 A78 78 0 0 0 -78 -52Z', c) + P('M0 -196 L18 -150 L0 -128 L-18 -150Z', '#ffe08a') + ''.join(C(round(86 * math.cos(math.radians(a))), round(-60 + 88 * math.sin(math.radians(a))), 8, '#ffe08a') for a in range(200, 341, 20) if a != 270)
    return '<rect x="-88" y="-130" width="176" height="210" rx="70" fill="#1c1420"/>' + P('M-30 20H30V70H-30Z', sk) + P('M-120 210 V130 Q-120 62 -44 58 Q0 92 44 58 Q120 62 120 130 V210Z', c) + f'<ellipse cx="0" cy="-34" rx="66" ry="76" fill="{sk}"/>' + P('M-68 -48 Q-54 -112 0 -112 Q54 -112 68 -48 Q30 -88 0 -90 Q-30 -88 -68 -48Z', '#1c1420') + cab + ''.join(f'<ellipse cx="{d * 25}" cy="-34" rx="12" ry="10" fill="#fff"/>' + C(d * 25, -33, 6.5, '#20141c') + L(f'M{d * 12} -54 Q{d * 25} -62 {d * 38} -53', '#1c1420', 5) for d in (-1, 1)) + P('M-22 8 Q0 34 22 8Z', '#fff', 'stroke="#8a2a34" stroke-width="4"') + fio_(-52, 52, 66, 62, 11, 8, ('#ffe08a', '#fff'))

# canteiro de obras (Sinfonia nº 2, Brasília)
capac_ = P('M-84 0 A84 78 0 0 1 84 0Z', '#ffce40') + '<rect x="-13" y="-86" width="26" height="82" rx="9" fill="#ffe59a"/><rect x="-106" y="-8" width="212" height="24" rx="11" fill="#d9a72e"/>'
def predio_(n): return ''.join(f'<rect x="{x}" y="{-58*(k+1)}" width="11" height="58" fill="#a8acb8"/>' for k in range(n) for x in (-75, -28, 17, 64)) + ''.join(f'<rect x="-90" y="{-58*(k+1)-6}" width="180" height="12" fill="#d4d6de"/>' for k in range(n))
grua_ = L('M-17 0V-470M17 0V-470', '#ffce40', 7) + ''.join(L(f'M{-17 if k%2 else 17} {-34*k} L{17 if k%2 else -17} {-34*(k+1)}', '#ffce40', 4) for k in range(14)) + L('M-140 -470H380', '#ffce40', 10) + L('M-140 -470 L0 -544 L360 -470M0 -470V-546', '#ffce40', 5) + '<rect x="-168" y="-470" width="58" height="42" fill="#d4d6de"/>' + L('M250 -470V-330', '#e6ebf5', 4) + '<rect x="200" y="-330" width="100" height="26" rx="4" fill="#d0673f"/>'
def oper_(c, sk, h='capacete'):
    ch = G(capac_, 0, -250, .46) if h == 'capacete' else '<ellipse cx="0" cy="-246" rx="64" ry="11" fill="#e2be6e"/>' + P('M-33 -246 L-25 -282 H25 L33 -246Z', '#f0d082')
    return L('M-15 -86 L-20 -8M15 -86 L20 -8', '#3e4668', 26) + L('M18 -164 L62 -196 L74 -258', sk, 20) + L('M74 -258 L40 -330', '#7a5234', 10) + L('M14 -320 L66 -342', '#ccd6e0', 29) + L('M-26 -164 L-52 -128 L-32 -98', sk, 20) + f'<rect x="-39" y="-194" width="78" height="118" rx="26" fill="{c}"/><circle cx="0" cy="-230" r="33" fill="{sk}"/>' + C(-6, -227, 4, '#0a141e') + C(16, -227, 4, '#0a141e') + L('M-4 -216 Q6 -207 16 -216', '#0a141e', 4) + ch
sol_ = C(0, 0, 90, '#ffd98a') + C(0, 0, 130, '#ffc46e', 'opacity=".25"') + C(0, 0, 180, '#ffc46e', 'opacity=".15"')
# mar, moça e pergaminho (Ondas do mar de Vigo)
def ondas_(y0, n, cs, esp=46): return ''.join(P(f'M-40 {y0+k*esp} ' + ''.join(f'q{75-4*k} {-20-3*k} {150-8*k} 0 t{150-8*k} 0 ' for _ in range(11)) + 'V760 H-40Z', cs[k % len(cs)], 'stroke="#d8f2fa" stroke-opacity=".55" stroke-width="4"') for k in range(n))
moca_ = P('M-10 -262 L-36 -236 L-84 -150 L-116 -92 L-54 -110 L-22 -190Z', '#ece2ce') + P('M-26 -196H26L34 -120L76 0H-80L-36 -120Z', '#b0304c') + P('M-9 -190H9L20 0H-20Z', '#c4506a') + L('M-32 -122H32', '#e8b23e', 9) + '<rect x="-9" y="-214" width="18" height="28" fill="#c39a78"/>' + L('M22 -184 L78 -198 L132 -226', '#962840', 20) + C(134, -228, 11, '#e0b088') + L('M-22 -184 L-38 -150 L2 -164', '#962840', 20) + C(-5, -244, 38, '#ece2ce') + C(5, -240, 29, '#e0b088') + P('M-23 -246 A29 29 0 0 1 33 -246 L20 -256 L-6 -262Z', '#5c3824') + L('M-26 -264H32', '#e8b23e', 7) + C(-1, -240, 4, '#0a141e') + C(20, -240, 4, '#0a141e') + '<ellipse cx="11" cy="-224" rx="6" ry="8" fill="#782830"/>'
def folha7_(n=3): return P('M-150 -110 L-40 -106 L60 -114 L150 -108 L147 60 L150 112 L30 106 L-148 110Z', '#f0deb2') + ''.join(''.join(L(f'M{x} {y+7*k}H{x+76}', '#c43c32', 1.6) for k in range(5)) + ''.join(f'<rect x="{x+6+11*k}" y="{y+(k*13)%24}" width="6" height="8" fill="#0a141e"/>' for k in range(6)) + ''.join(L(f'M{x} {y+44+12*k}H{x+76-(k*17)%30}', '#50403a', 4) for k in range(4)) for x in (-134, -40, 54) for y in (-92, 8))
# quilombo, livro e reggae (Palmares 1999)
livro9_ = P('M-210 -96 H210 L216 106 H-216Z', '#7c2c28') + P('M0 -92 L-204 -106 L-208 94 L0 102Z', '#efe4c8') + P('M0 -92 L204 -106 L208 94 L0 102Z', '#f7eed6') + ''.join(L(f'M{x} {-66+24*k}h{130-(k%3==2)*46}', '#786c60', 5) for x in (-170, 38) for k in range(6)) + L('M0 -92V102', '#beac8c', 5)
palho_ = '<rect x="-62" y="-74" width="124" height="74" fill="#aa7042"/>' + ''.join(L(f'M{x} -74V0', '#845432', 4) for x in range(-50, 60, 20)) + P('M-92 -66H92L24 -158H-24Z', '#d6b062') + ''.join(L(f'M{a*.3:.0f} -154L{a} -68', '#b08a46', 4) for a in (-70, -36, 0, 36, 70)) + '<rect x="-18" y="-54" width="36" height="54" fill="#462a1e"/>'
morros_ = P('M-20 470 Q160 330 330 430 T660 400 T980 420 T1300 360 V740 H-20Z', '#4c8a68') + P('M-20 560 Q240 470 480 540 T960 520 T1300 540 V740 H-20Z', '#2c6448')
cerca_ = lambda y: ''.join(P(f'M{x} {y+100}V{y+10-(k%3)*5}L{x+16} {y-12-(k%3)*5}L{x+32} {y+10-(k%3)*5}V{y+100}Z', ('#845634', '#744c2e')[k % 2]) for k, x in enumerate(range(-20, 1310, 35)))
def punho_(c, sk): return L('M-15 -90 L-20 -8M15 -90 L20 -8', '#e2d6bc', 26) + L('M26 -166 L62 -192 L58 -262', sk, 20) + C(58, -276, 18, sk) + L('M-30 -164 L-50 -126 L-42 -90', sk, 20) + f'<rect x="-38" y="-194" width="76" height="116" rx="24" fill="{c}"/>' + ''.join(C(round(28 * math.cos(math.radians(a))), round(-242 + 28 * math.sin(math.radians(a))), 15, '#1e1618') for a in range(176, 366, 24)) + C(0, -233, 32, sk) + P('M-33 -240 A33 32 0 0 1 33 -240Z', '#1e1618') + C(-6, -231, 4, '#0a141e') + C(16, -231, 4, '#0a141e') + L('M-4 -220 Q6 -211 16 -220', '#0a141e', 4)
def toron_(x, y): return P(f'M{x+4} {y+4}l22 30l-8 2l-22 -30Z', '#8a583a') + C(x, y, 7, '#56382a') + C(x + 4, y - 3, 6, '#7c543a')
def cone7_(x, y, w, h): return P(f'M{x-w} {y}Q{x-w*.5} {y-h*.6} {x} {y-h}Q{x+w*.5} {y-h*.6} {x+w} {y}Z', '#dca468') + P(f'M{x} {y}V{y-h}Q{x+w*.5} {y-h*.6} {x+w} {y}Z', '#b47a4c')
def torre7_(): return P('M-150 0L-74 -560H74L150 0Z', '#dca468') + P('M42 0L20 -560H74L150 0Z', '#b47a4c') + ''.join(cone7_(x, -556, w, h) for x, w, h in ((-46, 28, 62), (46, 28, 62), (0, 36, 96))) + ''.join(toron_(round((-.72 + .46 * j) * (150 - 76 * v)), round(-560 * v)) for v in (.14, .29, .44, .59, .74, .88) for j in range(4))
def sankore_():
    muro = lambda a, b, h, c: P(f'M{a-8} 0L{a+4} {-h}H{b-4}L{b+8} 0Z', c) + ''.join(cone7_(round(a + 24 + (b - a - 48) * k / 7), -h + 3, 20, 48) for k in range(8))
    arco = lambda x, w, h: P(f'M{x-w/2} 0V{-h+w/2}A{w/2} {w/2} 0 0 1 {x+w/2} {-h+w/2}V0Z', '#4a2c22')
    return muro(-640, 640, 170, '#c88c58') + G(torre7_(), -60, -40, 1) + muro(-420, 420, 215, '#d69e66') + ''.join(P(f'M{x-30} 0L{x-18} -250H{x+18}L{x+30} 0Z', '#e6b67e') for x in (-420, -250, 250, 420)) + ''.join(toron_(x, -150) for x in (-360, -310, -190, -60, 60, 190, 310, 360)) + ''.join(arco(x, 62, 118) for x in (-150, 0, 150)) + ''.join(arco(x, 50, 90) for x in (-540, 540))
def manus_(n=2): return f'<rect x="-96" y="-130" width="192" height="260" rx="6" fill="#f4e4bc" stroke="#b89a68" stroke-width="5"/><rect x="-72" y="-106" width="144" height="212" fill="none" stroke="#b84636" stroke-width="5"/>' + ''.join(L(f'M56 {y} ' + ''.join('q-6 9 -13 0t-13 0 ' if (k + y) % 4 else 'm-10 0 ' for k in range(4)), '#5a2e26' if y > -80 else '#b03028', 6) for y in range(-80, 90, 27)) + C(84, -60, 13, '#e8b23e') + C(84, -60, 7, '#3a5a96')
def casas7_(y): return ''.join(f'<rect x="{x}" y="{y-h}" width="112" height="{h+60}" fill="{c}"/><rect x="{x-5}" y="{y-h-8}" width="122" height="14" fill="#d09a68"/><rect x="{x+26}" y="{y-44}" width="24" height="46" rx="12" fill="#4a2c22"/>' for x, h, c in zip(range(-20, 1300, 108), (74, 96, 66, 104, 80, 92, 70, 100, 76, 90, 68, 98, 82), ('#a8683e', '#b4744a') * 7))
TN_ = '#1e1416'
def fig_(c, sk='#a86e48', inst='', mulher=False, chap=True, braco=''):
    """figura popular de contorno grosso (corpo inteiro, pés em 0)"""
    S = f'stroke="{TN_}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"'
    o = (f'<path d="M-30 -190H30L78 -34H-78Z" fill="{c}" {S}/>' + ''.join(C(x, y, 6, '#faf0d8') for x, y in ((-46, -60), (-14, -56), (20, -60), (48, -52), (-24, -100), (10, -100))) + ''.join(f'<rect x="{x-8}" y="-32" width="16" height="32" rx="7" fill="{sk}" {S}/>' for x in (-20, 20))) if mulher else ''.join(f'<rect x="{x-14}" y="-118" width="28" height="118" rx="6" fill="#3a3e62" {S}/>' for x in (-18, 18))
    o += f'<path d="M-34 -232H34L38 {-180 if mulher else -108}H-38Z" fill="{c}" {S}/>' + braco + f'<rect x="-11" y="-250" width="22" height="22" fill="{sk}" {S}/>' + f'<circle cx="0" cy="-272" r="37" fill="{sk}" {S}/>' + C(0, -276, 5, TN_) + C(20, -276, 5, TN_) + f'<path d="M0 -260q12 12 24 0" fill="none" stroke="{TN_}" stroke-width="5" stroke-linecap="round"/>'
    o += (f'<path d="M-38 -276A38 38 0 0 1 38 -276Z" fill="{TN_}"/>' + C(-34, -262, 20, TN_) + C(-36, -234, 15, TN_) + flor_(-24, -302, 13, '#ffce40')) if mulher else f'<path d="M-62 -288H62L50 -302H-50Z" fill="#f0c86e" {S}/><path d="M-32 -302L-26 -334H26L32 -302Z" fill="#f0c86e" {S}/>' if chap else ''
    return o + inst
def brac_(c, a, b): return ''.join(f'<path d="{p}" fill="none" stroke="{TN_}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/><path d="{p}" fill="none" stroke="{c}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>' for p in (a, b))
def sanf_(w=120): S = f'stroke="{TN_}" stroke-width="6" stroke-linejoin="round"'; return ''.join(f'<path d="M{-w+2*w*k/7:.0f} -62L{-w+2*w*(k+.5)/7:.0f} -74L{-w+2*w*(k+1)/7:.0f} -62V62L{-w+2*w*(k+.5)/7:.0f} 74L{-w+2*w*k/7:.0f} 62Z" fill="{"#faf0d8" if k % 2 else "#e85048"}" {S}/>' for k in range(7)) + ''.join(f'<path d="M{d*w} -78L{d*(w+58)} -70V70L{d*w} 78Z" fill="#e23e34" {S}/>' for d in (-1, 1)) + ''.join(f'<rect x="{w+34}" y="{-60+15*k}" width="20" height="12" fill="#fff" stroke="{TN_}" stroke-width="2"/>' for k in range(8)) + ''.join(C(-w - 18 - 20 * j, -46 + 23 * k, 6, '#ffce40') for j in range(2) for k in range(5))
def zab_(): S = f'stroke="{TN_}" stroke-width="7"'; return f'<rect x="-88" y="-46" width="176" height="92" fill="#2878be" {S}/>' + ''.join(L(f'M{-76+42*k} -42l20 84', '#faf0d8', 6) for k in range(4)) + ''.join(f'<rect x="{x-11}" y="-64" width="22" height="128" rx="8" fill="#fadc96" {S}/>' for x in (-88, 88))
def tri7_(): return f'<path d="M-34 46H-58L0 -58L58 46H-20" fill="none" stroke="{TN_}" stroke-width="20" stroke-linejoin="round"/><path d="M-34 46H-58L0 -58L58 46H-20" fill="none" stroke="#d6dee6" stroke-width="9" stroke-linejoin="round"/>'
def sanfoneiro_(c='#2878be'): return fig_(c, braco=brac_(c, 'M-32 -220L-84 -190L-100 -160', 'M32 -220L84 -190L100 -160'), inst=G(sanf_(), 0, -160, .72))
def zabumbeiro_(c='#f6ba2c'): return fig_(c, '#784c32', braco=brac_(c, 'M-32 -220L-90 -190L-92 -160', 'M32 -220L92 -196L96 -170'), inst=G(zab_(), 0, -146, .9))
def triangueiro_(c='#2c925c'): return fig_(c, braco=brac_(c, 'M-32 -220L-10 -186L34 -204', 'M32 -220L84 -200L96 -224'), inst=G(tri7_(), 46, -186, .76))
def casal7_(a='#e23e34', b='#96469f'): return G(fig_(a, braco=brac_(a, 'M-32 -220L-62 -250L-86 -290', 'M32 -220L62 -200L84 -204')), -46, 0, 1, -5) + G(fig_(b, '#ce966a', mulher=True, braco=brac_(b, 'M32 -220L62 -250L84 -290', 'M-32 -220L-60 -196L-80 -200')), 52, 0, .95, 5)
def morros7_(y): return ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" stroke="{TN_}" stroke-width="8"/>' for x, a, b, c in ((170, 330, 190, '#60965c'), (640, 400, 230, '#488060'), (1130, 360, 200, '#60965c')))
def folh7_(c, i): return f'<rect x="-70" y="-96" width="140" height="192" fill="{c}" stroke="{TN_}" stroke-width="7"/>' + L('M-46 -70H46M-46 -52H22', TN_, 7) + i
def rup_(pose='danca', c='#aa2e1e'):
    """figura humana de pintura rupestre (criação nossa)"""
    K = {'danca': ('M-5 16L-14 30L-30 62', 'M5 16L30 26L26 60', 'M-7 -34L-26 -28L-40 -58', 'M7 -34L28 -30L42 -62'), 'corre': ('M-5 16L-26 34L-52 40', 'M5 16L34 22L44 52', 'M-7 -34L-20 -26L-34 -8', 'M7 -34L26 -24L40 -44')}[pose]
    return f'<ellipse cx="0" cy="-52" rx="13" ry="15" fill="{c}"/>' + P('M-9 -40H9L15 8L10 20H-10L-14 8Z', c) + ''.join(L(k, c, 9) for k in K)
def rveado_(c='#aa2e1e'): return P('M-66 -20L-30 -30L30 -28L58 -52L70 -80L96 -78L88 -62L74 -50L58 -8L30 8L-30 10L-62 2Z', c) + ''.join(L(k, c, 8) for k in ('M-54 0L-67 30L-88 60', 'M-42 0L-43 30L-52 60', 'M38 0L54 30L62 60', 'M48 0L74 30L92 60')) + ''.join(L(k, c, 6) for k in ('M76 -80L58 -104L40 -126M58 -104L70 -118', 'M76 -80L86 -104L92 -126M86 -104L98 -118', 'M-64 -16L-80 -30'))
def rema_(c='#aa2e1e'): return f'<ellipse cx="0" cy="-30" rx="42" ry="28" fill="{c}"/>' + L('M30 -40L46 -74L40 -108L74 -108', c, 9) + L('M-10 -8L-4 24L-12 56L4 58M12 -8L20 24L10 56L26 58', c, 7) + L('M-34 -34L-62 -38M-34 -24L-62 -22M-34 -14L-62 -6', c, 6)
def pedra7_(y0=0): return ''.join(P(f'M-420 {y0+k*92} Q{-60+70*(k%3)} {y0+k*92+(18 if k%2 else -16)} 420 {y0+k*92+6} T1700 {y0+k*92} V{y0+k*92+140} H-420Z', c) for k, c in enumerate(('#b9774c', '#c98a5c', '#b06f46', '#cf9264', '#bd7c50', '#a9683f', '#c48456', '#b27248', '#9f6039')))
# Egito Antigo (Ourives trabalhando): figuras originais, cabeça e pernas de perfil, olho e ombros de frente
friso7_ = lambda y, x0=-420, x1=1700: f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="30" fill="#221c20"/>' + ''.join(f'<rect x="{x0+k*56+4}" y="{y+5}" width="48" height="20" fill="{("#2462a6", "#e2ac42", "#3aaca0", "#b2442c")[k % 4]}"/>' for k in range((x1 - x0) // 56))
gesso7_ = lambda y0, y1: f'<rect x="-420" y="{y0}" width="2120" height="{y1-y0}" fill="#eed6a6"/>' + ''.join(L(f'M{x} {y0+30} l18 40 l-22 34 l30 46', '#d4bc90', 3) for x in range(-380, 1650, 210)) + friso7_(y0)
def rosto7_(per=True): return C(0, 0, 28, '#ac5c3a') + P('M6-28L24-17L26-7L39 5L29 10L32 15L27 19L26 28L12 33L-8 28L-16 10Z', '#ac5c3a') + (P('M18-22L8-34L-10-36L-27-26L-36-6L-40 26L-38 40L-8 40L-6 8L2-8Z', '#221c20') if per else '') + P('M2-4L8-12L16-12L23-4L15 1L7 1Z', '#fff') + C(13, -5, 5, '#221c20') + L('M23-4L16-12L8-12L-9-3M3-20L22-19', '#221c20', 3.4) + L('M20 17H30', '#5a2c1c', 3)
chama7_ = P('M-42 0L-34-50L6-124L34-50L42 0Z', '#ec5428') + P('M-28 0L-22-38L4-90L22-38L28 0Z', '#fa9630') + P('M-15 0L-12-24L2-56L12-24L15 0Z', '#ffe278')
soprador7_ = P('M-44-88H44V-74H-44Z', '#ce9c60') + L('M-34-74L-40 0M34-74L40 0M-36-34H36', '#a47848', 11) + L('M0-90L62-86L64-8', '#ac5c3a', 24) + P('M53-12L74-16L100-5V0H51Z', '#ac5c3a') + G(chama7_, 192, -62) + P('M130-72H254L238-26L216-18L226 0H158L168-18L146-26Z', '#964a30') + L('M38-188L88-160L82-180', '#94502f', 19) + P('M-46-198H46L50-184L25-118L24-86H-24L-25-118L-50-184Z', '#ac5c3a') + '<rect x="-10" y="-216" width="20" height="26" fill="#94502f"/>' + P('M-26-102L26-104L72-102L74-72L-28-68Z', '#faf6ea') + G(rosto7_(), 4, -240) + L('M44-222L172-96', '#b08c54', 10) + L('M-38-188L26-138L96-108', '#6e3a24', 24) + L('M-38-188L26-138L96-108', '#ac5c3a', 19) + C(82, -180, 11, '#ac5c3a') + L('M96-108L166-94', '#221c20', 6)
balanca7_ = '<rect x="-60" y="-14" width="120" height="14" fill="#704228"/><rect x="-9" y="-320" width="18" height="310" fill="#ce9c60"/>' + L('M-150-300H150', '#221c20', 15) + L('M-150-300H150', '#e2ac42', 10) + C(0, -300, 12, '#b2442c') + ''.join(L(f'M{x}-300L{x-62}-150M{x}-300L{x+62}-150', '#221c20', 3) + P(f'M{x-66}-150A66 28 0 0 0 {x+66}-150Z', '#e2ac42') for x in (-150, 150)) + ''.join(f'<ellipse cx="{-150+e*28}" cy="{-160-14*k}" rx="26" ry="12" fill="{("#a87c28", "#f0c050")[k % 2]}"/>' for e in (-1, 1) for k in range(5)) + P('M124-206H176L164-158L150-150L136-158Z', '#96603e') + L('M128-206L112-216L114-238M172-206L188-216L186-238', '#faf6ea', 8) + C(138, -190, 4, '#221c20') + C(162, -190, 4, '#221c20')
usekh7_ = ''.join(C(round(r * math.cos(a), 1), round(r * .78 * math.sin(a), 1), 9.5, c) for r, c in ((148, '#f0bc48'), (130, '#2462a6'), (110, '#3aaca0'), (90, '#b2442c'), (70, '#f0bc48')) for n in [int(r / 5.2)] for a in [-.12 + (math.pi + .24) * k / (n - 1) for k in range(n)]) + P('M-156-24H-62V2H-150Z', '#e8b23e') + P('M156-24H62V2H150Z', '#e8b23e')
# Laocoonte: cavalo de madeira, serpente e cabeça de mármore (desenhos nossos, não copiam a escultura)
cavtroia7_ = '<rect x="-190" y="-62" width="380" height="28" fill="#563622"/>' + ''.join(C(a, -34, 34, '#563622') + C(a, -34, 25, '#966236') + L(f'M{a-24}-34H{a+24}M{a}-58V-10', '#563622', 5) for a in (-140, 140)) + P('M-136-62L-88-62L-78-250L-146-250Z', '#966236') + P('M80-62L128-62L138-250L70-250Z', '#966236') + P('M-160-240L-172-330L-120-372H110L166-330L160-244L110-218H-120Z', '#ba8048') + L('M-164-256H162M-164-292H162M-164-330H162', '#563622', 4) + P('M80-350L150-300L222-470L290-470L302-506L232-556L176-560L120-500Z', '#ba8048') + ''.join(P(f'M{168-26*k}{-566+42*k}L{120-26*k}{-556+44*k}L{140-26*k}{-506+42*k}Z', '#563622') for k in range(5)) + P('M178-560L190-606L208-560Z', '#966236') + C(222, -520, 10, '#14141e') + C(224, -522, 4, '#ffce40') + L('M-168-330L-214-290L-216-210', '#563622', 20) + '<rect x="-52" y="-336" width="96" height="92" fill="#2a1c18"/>' + ''.join(f'<ellipse cx="{a}" cy="-296" rx="9" ry="7" fill="#fff"/>' + C(a + 2, -296, 4, '#14141e') for a in (-26, -6, 14, 32))
def cobra7_(d, w=30, c='#46965f', hx=0, hy=0, ha=0): return L(d, '#235238', w + 8) + L(d, c, w) + L(d, '#7cc894', w * .3, f'stroke-dasharray="1 {w*.9:.0f}"') + G('<ellipse cx="12" cy="0" rx="44" ry="29" fill="#235238"/><ellipse cx="12" cy="0" rx="39" ry="25" fill="' + c + '"/>' + C(20, -12, 8, '#ffce40') + C(20, 12, 8, '#ffce40') + C(22, -12, 3.5, '#101820') + C(22, 12, 3.5, '#101820') + L('M50 0H76M76 0L94-10M76 0L94 10', '#ee4248', 5), hx, hy, w / 30, ha)
marm7_ = ''.join(C(round(40 * math.cos(a), 1), round(-18 + 40 * math.sin(a), 1), 16, '#a8a49e') for a in [math.pi * (1 + k / 8) for k in range(9)]) + '<ellipse cx="0" cy="0" rx="37" ry="46" fill="#ece8e0"/>' + ''.join(C(round(33 * math.cos(a), 1), round(16 + 38 * math.sin(a), 1), 13, '#c0bcb6') for a in [math.pi * k / 10 for k in range(11)]) + '<ellipse cx="0" cy="22" rx="10" ry="12" fill="#5c5860"/>' + L('M-6-20L-25-9M6-20L25-9', '#6c6870', 6) + C(-14, -4, 6, '#fff') + C(14, -4, 6, '#fff') + C(-14, -7, 3.4, '#6c6870') + C(14, -7, 3.4, '#6c6870') + L('M-10-30H10M-8-36H8', '#b8b4ae', 3)
# Coliseu: fachada curva, gladiador, ingresso (desenhos originais)
def coliseu7_(R=300, luz='#4a2a30', n=17):
    o = ''; hs = [0, 60, 118, 172, 222]; D = 34
    P2 = lambda t, h: (R * math.sin(t), D * math.cos(t) * (1 - h / 96) - h)
    A = [-math.pi / 2 + math.pi * k / n for k in range(n + 1)]
    for k in range(4):
        for i in range(n):
            a, b = A[i], A[i + 1]; h0, h1 = hs[k], hs[k + 1]; f = .5 + .5 * math.cos((a + b) / 2 + .5); c = '#%02x%02x%02x' % tuple(int(x + (y - x) * f) for x, y in zip((176, 132, 104), (236, 208, 168))); q = [P2(a, h0), P2(b, h0), P2(b, h1), P2(a, h1)]; o += P('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q) + 'Z', c)
            u, v = a + (b - a) * .25, a + (b - a) * .75; m = h0 + (h1 - h0) * (.55 if k < 3 else .68); l = h0 if k < 3 else h0 + 20
            if k == 3: u, v = a + (b - a) * .4, a + (b - a) * .6
            w = [P2(u, l), P2(u, m)] + ([P2((u + v) / 2 - (v - u) / 2 * math.cos(z), m + (h1 - h0) * .22 * math.sin(z)) for z in (.5, 1.05, 1.57, 2.1, 2.64)] if k < 3 else []) + [P2(v, m), P2(v, l)]; o += P('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in w) + 'Z', luz)
        o += L('M' + 'L'.join('%.1f %.1f' % P2(-math.pi / 2 + math.pi * j / 30, hs[k + 1]) for j in range(31)), '#f6e4c6', 6)
    return o
def glad7_(c='#c83c38', sk='#c48c64', esc='#a03030'):
    return L('M-18 -96L-34 -10M18 -96L36 -10', sk, 26) + L('M-34 -236L-84 -262L-98 -296', sk, 22) + P('M-104 -300L-112 -404L-98 -424L-86 -404L-92 -300Z', '#ccd6e0') + L('M-116 -302H-80', '#e8b23e', 9) + P('M-40 -250H40L34 -160L58 -78H-58L-34 -160Z', c) + L('M-40 -244L34 -164M-36 -160H36', '#e8b23e', 12) + '<rect x="-12" y="-276" width="24" height="30" fill="#a87350"/>' + C(0, -306, 36, sk) + P('M-34 -300A34 40 0 0 0 34 -300L22 -296A20 20 0 0 1 -22 -296Z', '#3c2420') + L('M-36 -290V-312A36 38 0 0 1 36 -312V-290', '#e8b23e', 19) + P('M-46 -346L-22 -386H22L46 -346L0 -358Z', '#ee4248') + C(-10, -308, 5, '#14100f') + C(14, -308, 5, '#14100f') + f'<rect x="38" y="-272" width="92" height="150" rx="18" fill="#e8b23e"/><rect x="46" y="-264" width="76" height="134" rx="13" fill="{esc}"/>' + C(84, -197, 17, '#e8b23e')
ing7_ = P('M-150 -80H150V-24L132 0L150 24V80H-150V24L-132 0L-150 -24Z', '#f0dcb4') + '<rect x="-132" y="-64" width="264" height="128" fill="none" stroke="#b44638" stroke-width="5"/>' + '<text x="0" y="-22" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="30" fill="#96362e">PORTÃO</text><text x="0" y="50" text-anchor="middle" font-family="Anton" font-size="70" fill="#14100f">XXIII</text>'
# Teodora: rosto bizantino com coroa, auréola e tesselas (desenhos originais)
def teod7_():
    pe = ''.join(C(d * (62 + (6 if k > 3 else 0)), -96 + 22 * k, 9 if k % 2 else 7, '#fff' if k % 3 else '#3caa78') for d in (-1, 1) for k in range(8))
    return C(0, -120, 176, '#ee6a48') + C(0, -120, 164, '#ecb842') + C(0, -120, 164, 'none', 'stroke="#ffe08a" stroke-width="8"') + P('M-60 70L-150 110L-200 420H200L150 110L60 70Z', '#702876') + ''.join(L(f'M{a} 130L{b} 420', '#4a184e', 7) for a, b in ((-110, -140), (-70, -90), (110, 140), (70, 90))) + '<rect x="-26" y="-30" width="52" height="110" rx="12" fill="#deb896"/><ellipse cx="0" cy="-90" rx="70" ry="84" fill="#34222a"/><ellipse cx="0" cy="-72" rx="50" ry="70" fill="#f0ceac"/><ellipse cx="0" cy="-136" rx="54" ry="22" fill="#34222a"/>' + ''.join(f'<ellipse cx="{d*21}" cy="-80" rx="16" ry="12" fill="#fff"/>' + C(d * 21, -80, 8.5, '#281a1c') + L(f'M{d*9} -100Q{d*22} -108 {d*36} -99', '#462c28', 6) for d in (-1, 1)) + L('M0 -78L-5 -54', '#b88468', 6) + L('M-11 -36H11', '#b04a4a', 7) + P('M-124 66A124 92 0 0 0 124 66L46 50H-46Z', '#ecb842') + ''.join(C(round(104 * math.cos(math.radians(a))), round(66 + 70 * math.sin(math.radians(a))), 11, c) for a, c in zip(range(12, 172, 26), ('#fff', '#3caa78', '#fff', '#ee4248', '#fff', '#3caa78', '#fff'))) + P('M-80 -128V-198L-28 -204L0 -262L28 -204L80 -198V-128Z', '#96542a') + '<rect x="-72" y="-190" width="144" height="52" rx="8" fill="#ffce40"/>' + C(-46, -164, 12, '#3caa78') + C(0, -164, 12, '#ee4248') + C(46, -164, 12, '#3caa78') + ''.join(C(x, -200, 9, '#fff') for x in range(-60, 61, 20)) + C(0, -258, 12, '#fff') + pe
def tess7_(y0=0, y1=720, op=.5): return f'<g opacity="{op}">' + ''.join(f'<rect x="{x}" y="{y}" width="36" height="36" rx="4" fill="{("#8a4a96", "#3c6e78", "#702876", "#a85a78", "#4a7e58", "#5a3a86")[R.randrange(6)]}" opacity="{R.uniform(.35, 1):.2f}"/>' for x in range(-420, 1700, 40) for y in range(y0, y1, 40)) + '</g>'
cal7_ = P('M-60 -90H60L46 -20L14 6H-14L-46 -20Z', '#ecb842') + '<ellipse cx="0" cy="-90" rx="60" ry="14" fill="#8a6420"/><rect x="-11" y="0" width="22" height="54" fill="#c98a2c"/>' + C(0, 26, 18, '#ecb842') + P('M-46 80H46L16 50H-16Z', '#ecb842') + C(-30, -52, 9, '#ee4248') + C(0, -52, 9, '#3caa78') + C(30, -52, 9, '#3080dc') + L('M-62 -78C-96 -70 -86 -34 -52 -38M62 -78C96 -70 86 -34 52 -38', '#ecb842', 8)
def cupula8_(R=330):
    """cúpula octogonal vista de baixo, com anéis de figuras (Juízo Final)"""
    p = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a))); pg = lambda ps, c, x='': '<polygon points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in ps) + f'" fill="{c}" {x}/>'
    rs = (.14, .32, .49, .66, .81, 1.0); cs = ('#ecbe54', '#5c96cc', '#deb084', '#569e82', '#962628'); fc = (('#faf6ec',), ('#faecd6', '#f0a082', '#f6d278'), ('#ba3c36', '#4064b0', '#f0dcb4', '#50825a'), ('#f0c878', '#e6f0e6', '#dc7864'), ('#ecb08c', '#3c1a1e', '#f06e32')); nn = (3, 4, 6, 5, 8); o = pg([p(R + 26, 22.5 + 45 * k) for k in range(8)], '#8c7c70') + pg([p(R + 14, 22.5 + 45 * k) for k in range(8)], '#eee2ce')
    for s_ in range(8):
        a0, a1, am = 67.5 + 45 * s_, 112.5 + 45 * s_, 90 + 45 * s_; e = p(1, am); pr = (-e[1], e[0])
        for g in range(5):
            r0, r1 = rs[g] * R, rs[g + 1] * R; o += pg([p(r0, a0), p(r1, a0), p(r1, a1), p(r0, a1)], cs[g] if (s_, g) != (0, 4) else '#6e6496'); h = (r1 - r0) * .66
            for j in range(nn[g]):
                q = .06 + .88 * (j + .5) / nn[g]; A, B = p(r1, a0), p(r1, a1); b = (A[0] + (B[0] - A[0]) * q - e[0] * (r1 - r0) * .1, A[1] + (B[1] - A[1]) * q - e[1] * (r1 - r0) * .1); t = (b[0] - e[0] * h, b[1] - e[1] * h); w = h * .17; o += pg([(b[0] + pr[0] * w * 1.3, b[1] + pr[1] * w * 1.3), (b[0] - pr[0] * w * 1.3, b[1] - pr[1] * w * 1.3), (t[0] - pr[0] * w * .7, t[1] - pr[1] * w * .7), (t[0] + pr[0] * w * .7, t[1] + pr[1] * w * .7)], fc[g][j % len(fc[g])]) + C(round(t[0] - e[0] * w * .8, 1), round(t[1] - e[1] * w * .8, 1), round(w, 1), '#ecbe96')
    for k in range(8): a, b = p(R * .13, 22.5 + 45 * k), p(R + 4, 22.5 + 45 * k); o += L(f'M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}', '#eee2ce', 6)
    return o + pg([p(R * .15, 22.5 + 45 * k) for k in range(8)], '#fff6ce', 'stroke="#eee2ce" stroke-width="6"')
duomo8_ = '<rect x="-180" y="-120" width="360" height="124" fill="#eee2ce"/><rect x="-130" y="-170" width="260" height="60" fill="#eee2ce"/>' + L('M-130 -118H130M-180 -20H180', '#789282', 6) + ''.join(C(x, -142, 13, '#32263e', 'stroke="#789282" stroke-width="5"') for x in (-86, 0, 86)) + P('M-124 -170 C-124 -270 -60 -344 0 -362 C60 -344 124 -270 124 -170Z', '#c4583a') + P('M-124 -170 C-124 -270 -60 -344 0 -362 C-36 -330 -52 -260 -52 -170Z', '#94422e') + L('M-124 -170 C-124 -270 -60 -344 0 -362 C60 -344 124 -270 124 -170M-52 -170 C-52 -260 -30 -330 0 -362 C30 -330 52 -260 52 -170', '#eee2ce', 9) + '<rect x="-15" y="-408" width="30" height="50" fill="#eee2ce"/>' + P('M-20 -406 L0 -446 L20 -406Z', '#fff') + C(0, -452, 7, '#ffce40')
def espinha8_(w=1280, h=720, c='#8a4632'):
    """parede de tijolos em espinha de peixe"""
    o = ''
    for r in range(h // 50 + 2):
        for k in range(-1, w // 100 + 2):
            x, y = k * 100 + (50 if r % 2 else 0), r * 50
            o += f'<rect x="{x + 36}" y="{y - 44}" width="30" height="90" rx="4" fill="#d9764e"/>' if (k * 2 + r) % 6 == 0 else f'<rect x="{x + 3}" y="{y + 4}" width="94" height="42" rx="4" fill="{c}"/>'
    return o
def guincho8_(): return '<rect x="-8" y="-330" width="16" height="330" fill="#96683e"/><rect x="-60" y="-14" width="120" height="14" fill="#96683e"/>' + L('M0 -322L150 -322M0 -240L90 -322', '#96683e', 14) + L('M146 -318V-210', '#e2cea0', 5) + ''.join(f'<rect x="{106 + 28 * i}" y="{-208 + 20 * j}" width="26" height="18" rx="2" fill="{"#c4583a" if (i + j) % 2 else "#dc7a52"}"/>' for i in range(3) for j in range(3)) + '<rect x="98" y="-147" width="98" height="9" fill="#96683e"/>'
# Lalibela: igreja em cruz dentro do poço de rocha, peregrino de branco e cruz processional (desenhos originais)
def lalib8_(R_=235, H=150, a=104, w=38, id_='lb'):
    p = lambda x, y, z=0: f'{(x - y) * .866:.1f} {(x + y) * .5 - z:.1f}'; pol = lambda pts, f, x='': P('M' + 'L'.join(p(*q) for q in pts) + 'Z', f, x); W = 'stroke="#5a2418" stroke-width="3" stroke-linejoin="round"'
    s = f'<clipPath id="{id_}"><path d="M' + 'L'.join(p(*q) for q in ((-R_, -R_), (R_, -R_), (R_, R_), (-R_, R_))) + f'Z"/></clipPath><g clip-path="url(#{id_})">' + pol(((-R_, -R_), (R_, -R_), (R_, R_), (-R_, R_)), '#4a1e18')
    s += pol(((-R_, -R_), (R_, -R_), (R_, -R_, -H), (-R_, -R_, -H)), '#8e3f2c') + pol(((-R_, -R_), (-R_, R_), (-R_, R_, -H), (-R_, -R_, -H)), '#6e2d22') + pol(((-R_, -R_, -H), (R_, -R_, -H), (R_, R_, -H), (-R_, R_, -H)), '#a8583a')
    s += ''.join(L(f'M{p(-R_, -R_, -z)}L{p(R_, -R_, -z)}M{p(-R_, -R_, -z)}L{p(-R_, R_, -z)}', '#5a2418', 3, 'opacity=".5"') for z in (35, 75, 115))
    def fx(x, y0, y1): return pol(((x, y0), (x, y1), (x, y1, -H), (x, y0, -H)), '#b4603c', W) + ''.join(L(f'M{p(x, y0, -z)}L{p(x, y1, -z)}', '#8a4028', 3) for z in (45, 95)) + pol(((x, (y0 + y1) / 2 - 9, -62), (x, (y0 + y1) / 2 + 9, -62), (x, (y0 + y1) / 2 + 9, -86), (x, (y0 + y1) / 2 - 9, -86)), '#2a100c')
    def fy(y, x0, x1): return pol(((x0, y), (x1, y), (x1, y, -H), (x0, y, -H)), '#d8855a', W) + ''.join(L(f'M{p(x0, y, -z)}L{p(x1, y, -z)}', '#a8583a', 3) for z in (45, 95)) + pol((((x0 + x1) / 2 - 9, y, -62), ((x0 + x1) / 2 + 9, y, -62), ((x0 + x1) / 2 + 9, y, -86), ((x0 + x1) / 2 - 9, y, -86)), '#ffd27a')
    s += fx(w, -a, -w) + fy(w, -a, -w) + fx(a, -w, w) + fy(w, w, a) + fx(w, w, a) + fy(a, -w, w) + '</g>'
    cr = lambda q, ww: ((-ww, -q), (ww, -q), (ww, -ww), (q, -ww), (q, ww), (ww, ww), (ww, q), (-ww, q), (-ww, ww), (-q, ww), (-q, -ww), (-ww, -ww))
    s += pol(cr(a, w), '#f0a878', W) + pol(cr(a - 16, w - 13), 'none', 'stroke="#a8583a" stroke-width="5"') + pol(cr(a - 34, w - 26), '#c87850', 'stroke="#a8583a" stroke-width="4"')
    return s + P('M' + 'L'.join(p(*q) for q in ((-R_, -R_), (R_, -R_), (R_, R_), (-R_, R_))) + 'Z', 'none', 'stroke="#ffc896" stroke-width="7" stroke-linejoin="round"')
def cruz8_(c='#ecb842'): return L('M0 40V260', '#8a5a24', 12) + P('M0 -96L30 -40L24 -24L40 -30L96 0L40 30L24 24L30 40L0 96L-30 40L-24 24L-40 30L-96 0L-40 -30L-24 -24L-30 -40Z', c, 'stroke="#6a4414" stroke-width="5" stroke-linejoin="round"') + P('M-9 -46H9V-9H46V9H9V46H-9V9H-46V-9H-9Z', '#6a4414') + ''.join(C(x, y, 13, 'none', f'stroke="{c}" stroke-width="8"') for x in (-52, 52) for y in (-52, 52))
def pereg8_(sk='#6a4028', b='#2c925c'): return P('M-62 0Q-58 -130 -34 -190Q-46 -262 0 -270Q46 -262 34 -190Q58 -130 62 0Z', '#fbf8f0', 'stroke="#1e1416" stroke-width="5"') + f'<ellipse cx="0" cy="-222" rx="24" ry="30" fill="{sk}"/>' + C(-9, -224, 3.6, '#120a08') + C(9, -224, 3.6, '#120a08') + L('M-8 -207Q0 -201 8 -207', '#120a08', 3.4) + L('M-34 -176Q0 -140 34 -176', '#d8d2c4', 5) + L('M-60 -14H60', b, 11) + L('M20 -160L-34 -20', b, 8)
# Apologia: busto de Sócrates (nosso), templo, coluna e mutuca (desenhos originais)
def socr8_(k='#c48c64', c='#ded6c4'): return P('M-150 0Q-146 -92 -86 -112L-36 -132H36L86 -112Q146 -92 150 0Z', c, 'stroke="#141c30" stroke-width="6"') + L('M-108 -100L40 -4M-78 -112L84 -4', '#b4aa94', 5) + P('M-44 -132L0 -84L44 -132Z', k) + C(-92, -98, 14, '#967854') + P('M-62 -236Q-74 -120 0 -108Q74 -120 62 -236Z', '#d0d0d4', 'stroke="#141c30" stroke-width="5"') + f'<ellipse cx="0" cy="-232" rx="58" ry="68" fill="{k}"/>' + P('M-60 -236Q-72 -132 0 -122Q72 -132 60 -236Q44 -190 0 -192Q-44 -190 -60 -236Z', '#d0d0d4') + ''.join(C(d * 62, y, 15, '#d0d0d4') for d in (-1, 1) for y in (-262, -240, -218)) + ''.join(f'<ellipse cx="{d*24}" cy="-236" rx="11" ry="7.5" fill="#fff"/>' + C(d * 24, -235, 5.5, '#0a141e') + L(f'M{d*9} -254L{d*40} -262', '#b0b0b6', 8) for d in (-1, 1)) + '<ellipse cx="0" cy="-214" rx="14" ry="11" fill="#c4785a"/>' + L('M-14 -178Q0 -170 14 -178', '#963a3a', 6)
def temp8_(c='#d8dce8', s='#8a92ac'): return ''.join(f'<rect x="{-190+54*k}" y="-170" width="30" height="150" fill="{c}"/>' + L(f'M{-180+54*k} -164V-26M{-170+54*k} -164V-26', s, 3) for k in range(8)) + f'<rect x="-204" y="-20" width="416" height="12" fill="{c}"/><rect x="-220" y="-8" width="448" height="12" fill="{s}"/><rect x="-204" y="-190" width="416" height="22" fill="{c}"/>' + P('M-214 -192H222L4 -262Z', c) + P('M-150 -200H158L4 -248Z', s)
def mutu8_(): return ''.join(f'<ellipse cx="-24" cy="-50" rx="78" ry="23" fill="#d6e8f6" opacity=".9" transform="rotate({a} -24 -20)"/>' for a in (18, 44)) + ''.join(L(f'M{-10+22*k} 18L{-24+26*k} 46L{-14+28*k} 68', '#1a1620', 7) for k in range(3)) + '<ellipse cx="-42" cy="4" rx="74" ry="33" fill="#4c4048" transform="rotate(-8 -42 4)"/>' + ''.join(L(f'M{-34-24*k} -22L{-30-24*k} 30', '#eab84a', 8) for k in range(3)) + '<ellipse cx="22" cy="-4" rx="38" ry="34" fill="#352c34"/><ellipse cx="60" cy="-2" rx="28" ry="30" fill="#40363e"/><ellipse cx="66" cy="-8" rx="19" ry="22" fill="#46ba78"/>' + C(72, -14, 6, '#fff') + L('M78 18L106 46', '#1a1620', 7)
int8_ = lambda x, y, z, c, r=0: f'<text x="{x}" y="{y}" font-family="Anton" font-size="{z}" fill="{c}" stroke="#080a18" stroke-width="12" paint-order="stroke" text-anchor="middle" transform="rotate({r} {x} {y})">?</text>'
# Origem da linguagem: DNA, lupa, balão de fala, concha furada e foto presa no quadro (desenhos originais)
def dna8_(n=22, h=520, w=62, a='#40c4e0', b='#ff7a30'):
    P_ = [(w * math.sin(k * .55), -h / 2 + h * k / (n - 1), math.cos(k * .55)) for k in range(n)]; cs = ('#ffce40', '#54c878', '#ee4248', '#beb8f0')
    return ''.join(L(f'M{x:.0f} {y:.0f}H0', cs[k % 4], 8) + L(f'M0 {y:.0f}H{-x:.0f}', cs[(k + 2) % 4], 8) for k, (x, y, z) in enumerate(P_)) + ''.join(L('M' + 'L'.join(f'{d*x:.0f} {y:.0f}' for x, y, z in P_), c, 15) for d, c in ((1, a), (-1, b)))
def lupa8_(): return L('M66 66L150 150', '#8a5a34', 30) + C(0, 0, 92, '#bfe6f2', 'opacity=".28"') + C(0, 0, 92, 'none', 'stroke="#ffce40" stroke-width="20"') + L('M-54 -18A58 58 0 0 1 -14 -56', '#fff', 11)
def bal8_(c='#fff'): return f'<rect x="-120" y="-66" width="240" height="122" rx="34" fill="{c}" stroke="#141c30" stroke-width="6"/>' + P('M-70 48L-84 104L-20 52Z', c) + ''.join(C(x, -6, 15, '#141c30') for x in (-52, 0, 52))
def pol8_(i, r=0): return f'<g transform="rotate({r})"><rect x="-84" y="-92" width="168" height="190" rx="4" fill="#f8f6f0" stroke="#141c30" stroke-width="4"/><rect x="-70" y="-78" width="140" height="130" fill="#22304e"/>{i}' + C(0, -92, 11, '#ee4248') + '</g>'
conc8_ = P('M-46 20Q-54 -40 0 -46Q54 -40 46 20L0 44Z', '#ecd6c4') + ''.join(L(f'M0 38L{x} -34', '#b48a78', 4) for x in (-34, -17, 0, 17, 34)) + C(12, -10, 8, '#22304e')
# Garimpo na Amazônia: balsa, mercúrio, peixe contaminado e aliança (desenhos originais)
def balsa8_(): return ''.join(C(x, 26, 24, '#40546e', 'stroke="#141c30" stroke-width="4"') for x in (-180, -90, 0, 90, 180)) + '<rect x="-236" y="-24" width="472" height="46" rx="8" fill="#6e4a30" stroke="#141c30" stroke-width="5"/>' + L('M-190 -24V-168M40 -24V-168', '#5a3e2a', 12) + P('M-236 -160H86L52 -208H-204Z', '#3c78aa', 'stroke="#141c30" stroke-width="5"') + '<rect x="92" y="-100" width="112" height="76" rx="8" fill="#c44632" stroke="#141c30" stroke-width="5"/>' + ''.join(C(150 + 12 * k, -128 - 34 * k, 20 + 8 * k, '#30343c', 'opacity=".8"') for k in range(3))
def merc8_(): return ''.join(C(x, y, r, '#c4ccd8', 'stroke="#5a6472" stroke-width="5"') + f'<ellipse cx="{x-r*.3:.0f}" cy="{y-r*.36:.0f}" rx="{r*.32:.0f}" ry="{r*.2:.0f}" fill="#fff" transform="rotate(-30 {x-r*.3:.0f} {y-r*.36:.0f})"/>' for x, y, r in ((-62, 24, 26), (58, 30, 32), (-40, -44, 22), (50, -40, 26), (0, 0, 52), (-8, 58, 20)))
def peix8_(c='#ff7a30'): return P('M-60 0L-140 -58V58Z', c, 'stroke="#141c30" stroke-width="5"') + f'<ellipse cx="14" cy="0" rx="104" ry="54" fill="{c}" stroke="#141c30" stroke-width="5"/>' + C(74, -12, 14, '#fff') + C(77, -12, 7, '#141c30') + ''.join(C(x, y, 8, '#d6dee8') for x, y in ((-50, -10), (-30, 18), (-12, -22), (4, 8), (24, -30), (30, 26), (44, 4), (-26, -4)))
def crat8_(): return P('M-20 470H1300V740H-20Z', '#96623a') + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a+16}" ry="{b+12}" fill="#5e3e26"/><ellipse cx="{x}" cy="{y+4}" rx="{a}" ry="{b}" fill="{c}"/>' for x, y, a, b, c in ((160, 560, 190, 44, '#c48c48'), (700, 530, 210, 40, '#96845a'), (1120, 610, 230, 54, '#ce9650'))) + ''.join(f'<ellipse cx="{x}" cy="{452-h*.3:.0f}" rx="44" ry="{h}" fill="{c}"/>' for x, h, c in zip(range(-20, 1320, 40), (70, 96, 60, 84, 100, 74, 90) * 6, ('#18543a', '#2c784c', '#1f6644') * 14))
# Insetos aquáticos (riacho do Cerrado): libélula, náiade, tricóptero e gibi (desenhos originais)
def libe8_(c='#3caac8'): return ''.join(f'<ellipse cx="{x}" cy="{y}" rx="24" ry="{r}" fill="#e4f4fa" opacity=".85" transform="rotate({a} {x} {y})"/>' for x, y, r, a in ((8, -78, 92, -10), (40, -78, 92, 14), (6, 60, 72, 14), (42, 60, 72, -14))) + ''.join(f'<rect x="{-54-40*j}" y="-10" width="38" height="20" rx="9" fill="{c if j % 2 == 0 else "#256e86"}" stroke="#141c30" stroke-width="3"/>' for j in range(5)) + f'<ellipse cx="24" cy="0" rx="42" ry="28" fill="{c}" stroke="#141c30" stroke-width="5"/>' + C(76, 0, 25, '#256e86', 'stroke="#141c30" stroke-width="4"') + C(84, -14, 15, '#e84244') + C(84, 14, 15, '#e84244')
def naia8_(): return L('M30 20L44 78M0 22L-6 84M-30 18L-50 74', '#5e4e2a', 10) + ''.join(f'<ellipse cx="{-70-30*j}" cy="{4-j}" rx="{36-4*j}" ry="{34-4*j}" fill="{"#a88c4c" if j % 2 else "#96803e"}" stroke="#141c30" stroke-width="4"/>' for j in range(5)[::-1]) + '<ellipse cx="0" cy="0" rx="60" ry="38" fill="#a88c4c" stroke="#141c30" stroke-width="5"/>' + P('M10 -22L-76 -44L-56 -4Z', '#dcb85a', 'stroke="#141c30" stroke-width="3"') + '<ellipse cx="70" cy="-2" rx="38" ry="33" fill="#b89c5a" stroke="#141c30" stroke-width="5"/>' + C(86, -16, 16, '#141c30') + C(81, -21, 5, '#fff') + L('M70 14Q84 24 98 10', '#141c30', 5)
def tric8_(): return C(108, 0, 26, '#8c5c38', 'stroke="#141c30" stroke-width="5"') + C(118, -7, 8, '#141c30') + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="24" ry="19" fill="{c}" stroke="#141c30" stroke-width="3"/>' for (x, y), c in zip([(-96 + 32 * i, y) for i in range(6) for y in (-20, 18, -2)], ('#c8ac80', '#8a745c', '#689050', '#e0c896', '#7c5a40') * 4))
def gibi8_(): return '<rect x="-112" y="-150" width="224" height="300" rx="5" fill="#f8f4e8" stroke="#141c30" stroke-width="6"/>' + ''.join(f'<rect x="{-98+102*(k%2)}" y="{-136+94*(k//2)}" width="94" height="86" fill="{c}" stroke="#141c30" stroke-width="5"/>' for k, c in enumerate(('#78bee4', '#ecb268', '#2480aa', '#185c82', '#5ab06a', '#5a4696'))) + G(naia8_(), -46, 2, .3) + G(libe8_(), 62, 2, .28) + G(libe8_('#e07a3a'), 66, 96, .28) + C(-34, -112, 13, '#ffce40') + G(tric8_(), -50, 96, .28)
def fundo8_(): return ''.join(P(f'M{x} -10H{x+110}L{x+330} 740H{x+60}Z', '#fff', 'opacity=".09"') for x in range(-200, 1300, 300)) + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}"/>' for x, y, a, b, c in zip(range(-20, 1340, 62), (600, 628, 610, 640, 604) * 5, (66, 54, 72, 60) * 6, (38, 32, 44) * 8, ('#7e7468', '#9c9082', '#6c6258', '#8c8072') * 6)) + ''.join(C(x, y, r, '#c8ecf6', 'opacity=".6"') for x, y, r in ((60, 300, 8), (480, 90, 7), (560, 260, 10), (900, 60, 7), (1230, 330, 9), (640, 480, 7)))
# A Divina Comédia: Dante, Virgílio, funil do inferno, monte do purgatório (desenhos originais)
def dan8_(c='#c4302c', c2='#7a1a1e', virg=False): sk = '#ceb8b0' if virg else '#e2b48c'; return P('M-34 -206H34L54 0H-50Z', c, 'stroke="#141c30" stroke-width="5"') + L('M-14 -150L-22 -10M6 -150L10 -10M22 -150L34 -10', c2, 4) + L('M-36 -140H38', c2, 9) + L('M-32 -190L-50 -146L-40 -108', c, 24) + (L('M30 -192L76 -202L122 -230', c, 24) + C(126, -233, 12, sk) if virg else L('M30 -192L58 -224L44 -258', c, 24) + C(42, -262, 12, sk)) + (P('M-32 -204H4L46 -80L40 -30Z', '#5a6eaa') if virg else '') + '<rect x="-10" y="-220" width="20" height="20" fill="' + sk + '"/>' + C(0, -248, 36, sk, 'stroke="#141c30" stroke-width="4"') + P('M32 -254L48 -240L32 -236Z', sk) + C(6, -252, 5, '#141c30') + C(24, -252, 5, '#141c30') + (''.join(f'<ellipse cx="{-32+13*k}" cy="{-276-(8 if 0<k<5 else 0)}" rx="13" ry="6" fill="#5aaa5a" transform="rotate({-50+20*k} {-32+13*k} {-276})"/>' for k in range(6)) if virg else P('M-34 -236L-40 -272L-20 -302L12 -308L38 -286V-266L-14 -262L-20 -224Z', c, 'stroke="#141c30" stroke-width="4"') + P('M-30 -302L-8 -314L-62 -262Z', c2))
def fun8_(): return P('M-300 0H300L26 420H-26Z', '#28161e') + ''.join(f'<ellipse cx="0" cy="{46*k+16}" rx="{290-31*k}" ry="{44-4*k}" fill="{c}" opacity=".45"/><ellipse cx="0" cy="{46*k}" rx="{290-31*k}" ry="{44-4*k}" fill="{c}"/><ellipse cx="0" cy="{46*k+2}" rx="{(290-31*k)*.84:.0f}" ry="{(44-4*k)*.74:.0f}" fill="#28161e"/>' for k, c in enumerate(('#96a0be', '#c86e96', '#c48c50', '#d2b046', '#dc6e3c', '#d64c32', '#b4282c', '#8a3a7a', '#5aaad2')))
def est8_(r=40, c='#ffce40'): import math; return P('M' + 'L'.join(f'{(r if j%2==0 else r*.44)*math.sin(j*math.pi/5):.1f} {-(r if j%2==0 else r*.44)*math.cos(j*math.pi/5):.1f}' for j in range(10)) + 'Z', c, 'stroke="#141c30" stroke-width="4"')
# O que tem debaixo da Terra?: globo em corte, casa tremendo, sismógrafo (desenhos originais)
def glo8_(r=150): import math; f = lambda k: 'M0 0L' + 'L'.join(f'{k*r*math.cos(a/20):.1f} {k*r*math.sin(a/20):.1f}' for a in range(-20, 21)) + 'Z'; return C(0, 0, r + 12, '#78c8ff', 'opacity=".25"') + C(0, 0, r, '#2470b4', 'stroke="#141c30" stroke-width="6"') + P('M-96 -66Q-40 -110 -6 -70T-40 0T-64 78Q-90 20 -112 0Z', '#4aa860') + P('M-20 -120Q10 -138 30 -118L6 -96Z', '#4aa860') + ''.join(P(f(k), c, 'stroke="#141c30" stroke-width="4"') for k, c in ((1, '#96683f'), (.94, '#ce542c'), (.55, '#f09632'), (.22, '#ffe282')))
def cas8_(a=-7): return f'<g transform="rotate({a})">' + '<rect x="-100" y="-120" width="200" height="120" fill="#ecc88c" stroke="#141c30" stroke-width="5"/>' + P('M-124 -116L0 -206L124 -116Z', '#be5038', 'stroke="#141c30" stroke-width="5"') + '<rect x="-24" y="-78" width="48" height="78" fill="#784c32"/>' + ''.join(f'<rect x="{x}" y="-94" width="44" height="44" fill="#ffe68c" stroke="#784c32" stroke-width="5"/>' for x in (-84, 40)) + '</g>' + ''.join(L(f'M{e*150} -150l{e*22} 26l{-e*22} 26l{e*22} 26', '#ffce40', 8) for e in (-1, 1))
def solo8_(): return ''.join(P(f'M-20 {y}Q300 {y-14} 640 {y}T1300 {y}V740H-20Z', c) for y, c in ((470, '#6ea050'), (496, '#966844'), (560, '#7c5438'), (626, '#b4542c'))) + ''.join(f'<ellipse cx="{(x*173)%1300}" cy="{520+(x*67)%190}" rx="{12+x%9}" ry="{8+x%5}" fill="#fff" opacity=".12"/>' for x in range(34))
# Redes sociais, Bauman: celular, ratoeira com curtida, perfis em rede (desenhos originais)
def cor8_(k=1.0, c='#ee4248'): return f'<g transform="scale({k})">' + P('M0 54C-90 -10 -60 -62 -28 -58C-8 -56 0 -36 0 -30C0 -36 8 -56 28 -58C60 -62 90 -10 0 54Z', c, 'stroke="#141c30" stroke-width="5"') + '</g>'
def per8_(c, m=1): return C(0, 0, 46, '#fff') + C(0, 0, 42, c) + '<ellipse cx="0" cy="30" rx="24" ry="13" fill="#fff" opacity=".6"/>' + C(0, -7, 19, '#fae2cc') + C(-7, -9, 3, '#141c30') + C(7, -9, 3, '#141c30') + (L('M-8 0Q0 8 8 0', '#141c30', 3) if m else L('M-8 5Q0 -3 8 5', '#141c30', 3))
def fon8_(): return '<rect x="-105" y="-200" width="210" height="400" rx="28" fill="#141622" stroke="#fff" stroke-width="3"/><rect x="-93" y="-186" width="186" height="372" rx="18" fill="#eef2fa"/>' + ''.join(f'<rect x="-80" y="{-170+120*k}" width="160" height="106" rx="10" fill="#fff"/><rect x="-70" y="{-138+120*k}" width="140" height="52" rx="6" fill="{c}"/>' + C(-62, -154 + 120 * k, 9, c2) + G(cor8_(.18), -60, -74 + 120 * k, 1) for k, (c, c2) in enumerate((('#7ad6ea', '#ff7a30'), ('#ffa878', '#40c4e0'), ('#90dca8', '#c0b8f0'))))
def rat8_(): return P('M-170 -10H170L196 34H-196Z', '#c49258', 'stroke="#141c30" stroke-width="5"') + P('M-196 34H196V54H-196Z', '#966a40', 'stroke="#141c30" stroke-width="5"') + L('M0 8L-150 -44V-26L0 26', '#ccd6e0', 10) + C(0, 14, 15, '#a0acbc') + '<ellipse cx="100" cy="14" rx="36" ry="9" fill="#78502e"/>' + G(cor8_(.9), 100, -30, 1)
# Clermont: papa falando, cavaleiros, igreja, multidao e pergaminho (desenhos originais)
def papa9_(k=1.0): return f'<g transform="scale({k})">' + P('M-62 -40L-150 -120L-134 -146L-40 -84Z', '#b42c34', 'stroke="#2a1018" stroke-width="4"') + P('M62 -40L150 -120L134 -146L40 -84Z', '#b42c34', 'stroke="#2a1018" stroke-width="4"') + C(-150, -140, 18, '#eebe98') + C(150, -140, 18, '#eebe98') + P('M-64 -96Q0 -116 64 -96L104 170H-104Z', '#b42c34', 'stroke="#2a1018" stroke-width="4"') + P('M-30 -60L30 -60L48 170H-48Z', '#f0ece0') + P('M-11 -90H11V120H-11Z', '#e6b440') + C(0, -146, 46, '#eebe98') + P('M-44 -146Q-46 -76 0 -66Q46 -76 44 -146Q24 -126 0 -128Q-24 -126 -44 -146Z', '#e6e2da') + '<ellipse cx="0" cy="-118" rx="11" ry="9" fill="#5a1420"/>' + C(-16, -152, 5, '#141c30') + C(16, -152, 5, '#141c30') + P('M-46 -170L-56 -230L0 -304L56 -230L46 -170Z', '#faf6ea', 'stroke="#2a1018" stroke-width="4"') + P('M-47 -186H47L46 -168H-46Z', '#e6b440') + L('M0 -280V-190M-20 -240H20', '#e6b440', 8) + '</g>'
def cav9_(c, k=1.0): return f'<g transform="scale({k})">' + P('M-30 60H-6V130H-34ZM8 60H32V130H8Z', '#565c6c') + P('M-44 -50H44L36 70H-36Z', c, 'stroke="#141c30" stroke-width="4"') + C(0, -84, 34, '#eebe98') + P('M-36 -84Q-34 -120 0 -138Q34 -120 36 -84Z', '#aab4c4', 'stroke="#141c30" stroke-width="4"') + C(-11, -80, 4, '#141c30') + C(12, -80, 4, '#141c30') + P('M-76 -46H-8V10Q-10 46 -42 66Q-74 46 -76 10Z', c, 'stroke="#fff" stroke-width="5"') + L('M-42 -34V46M-66 -4H-18', '#fff', 9) + P('M50 10L74 -120L84 -118L64 14Z', '#d6e0ea', 'stroke="#141c30" stroke-width="3"') + L('M34 6L80 18', '#e6b440', 9) + '</g>'
def igr9_(): return P('M-120 160V-20H120V160Z', '#a2968a') + P('M-150 -14L0 -110L150 -14Z', '#6e4642') + ''.join(f'<rect x="{x}" y="-120" width="54" height="280" fill="#b4a898"/>' + P(f'M{x-8} -118L{x+27} -190L{x+62} -118Z', '#6e4642') for x in (-170, 116)) + P('M-26 160V80Q0 40 26 80V160Z', '#4a2c22') + L('M0 -170V-108M-18 -148H18', '#4a2c22', 8)
def perg9_(k=1.0): return f'<g transform="scale({k})">' + P('M-70 -90H70V90H-70Z', '#f0deb2', 'stroke="#141c30" stroke-width="4"') + ''.join(L(f'M-50 {y}H{44 if y % 40 else 14}', '#96744f', 6) for y in range(-60, 70, 24)) + ''.join(f'<rect x="-86" y="{y}" width="172" height="26" rx="13" fill="#d6bc88" stroke="#141c30" stroke-width="4"/>' for y in (-108, 82)) + C(30, 78, 18, '#b42c34') + '</g>'
def povo9_(xs, y): return ''.join(G(P('M-26 90L-20 0H20L26 90Z', c) + C(0, -20, 18, s), x, y + 8 * (k % 2), 1) for k, (x, c, s) in enumerate(zip(xs, ['#be9440', '#5c5096', '#a43c40', '#46669e', '#b46c3e', '#5a7a44'] * 6, ['#eebe98', '#8a5a3c', '#c98e66', '#5c3a26', '#eebe98'] * 8)))
# Krenak: paraquedas coloridos, planeta e nuvens (desenhos originais)
def par10_(a, b, k=1.0, cam='#40c4e0', pele='#8a5a3c'):
    import math
    n = 7; R = 150; g = ''
    for i in range(n):
        u0, u1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; m = (u0 + u1) / 2 * R
        g += f'<path d="M{u0*R:.0f} 0Q{u0*R:.0f} -110 0 -122Q{u1*R:.0f} -110 {u1*R:.0f} 0Q{m:.0f} 18 {u0*R:.0f} 0Z" fill="{a if i % 2 == 0 else b}" stroke="#141c30" stroke-width="3"/>'
    l = ''.join(L(f'M{-R + 2 * R * i / n:.0f} 4L{-10 if i < 4 else 10} 150', '#fff', 3) for i in range(n + 1))
    c = L('M-14 190L-34 158L-22 140M14 190L34 158L22 140', pele, 13) + f'<rect x="-24" y="176" width="48" height="74" rx="14" fill="{cam}" stroke="#141c30" stroke-width="3"/>' + L('M-10 250V300M10 250V300', '#3c4260', 16) + C(0, 152, 26, '#1e161a') + C(0, 157, 21, pele) + C(-8, 157, 3, '#141c30') + C(8, 157, 3, '#141c30') + L('M-7 166Q0 172 7 166', '#141c30', 3)
    return f'<g transform="scale({k})">' + l + g + c + '</g>'
def sol18_(brava=True):
    r = ''.join(f'<path d="M-24 -128 L24 -128 L0 -196 Z" fill="#ffb028" transform="rotate({30*k})"/>' for k in range(12))
    l = lambda e: f'<g transform="translate({e*190} 50)"><circle r="58" fill="#ee4248"/><circle cx="{-e*36}" cy="-26" r="27" fill="#ee4248"/><rect x="-44" y="42" width="88" height="34" rx="10" fill="#f8f8fa"/><path d="M-30 -26 Q0 -48 30 -26" fill="none" stroke="#ff9a9c" stroke-width="8" stroke-linecap="round"/></g>'
    return r + '<circle r="124" fill="#ffb028"/><circle r="110" fill="#ffd650"/><circle cx="-68" cy="24" r="19" fill="#ffaa5a"/><circle cx="68" cy="24" r="19" fill="#ffaa5a"/>' + ''.join(f'<ellipse cx="{e*40}" cy="-18" rx="13" ry="18" fill="#0a141e"/><circle cx="{e*40+5}" cy="-25" r="5" fill="#fff"/><path d="M{e*14} -44 L{e*62} -66" stroke="#0a141e" stroke-width="11" stroke-linecap="round"/>' for e in (-1, 1)) + '<path d="M-38 66 Q0 34 38 66" fill="none" stroke="#0a141e" stroke-width="11" stroke-linecap="round"/>' + l(-1) + l(1)
def corda18_(y, w=1280): return ''.join(f'<path d="M-20 {y+44*k} Q{w/2} {y+44*k+16} {w+20} {y+44*k}" fill="none" stroke="{c}" stroke-width="9"/>' for k, c in enumerate(('#ee4248', '#f8f8fa', '#3080dc')))
def nau19_():
    vela = lambda x, y, w, h: f'<path d="M{x-w/2} {y} Q{x} {y-10} {x+w/2} {y} Q{x+w/2+16} {y+h/2} {x+w/2} {y+h} Q{x} {y+h-16} {x-w/2} {y+h} Q{x-w/2+14} {y+h/2} {x-w/2} {y}Z" fill="#fbf2dc"/>'
    return ''.join(f'<rect x="{x-6}" y="{y}" width="12" height="{250-y}" rx="4" fill="#5a3a24"/>' for x, y in ((-104, 20), (0, -70), (100, 30))) + vela(-104, 46, 108, 130) + vela(100, 56, 108, 124) + vela(0, -44, 150, 190) + '<rect x="-12" y="-14" width="24" height="124" fill="#ee4248"/><rect x="-46" y="14" width="92" height="24" fill="#ee4248"/><path d="M-196 196 H196 L150 292 H-150 Z" fill="#8a5636"/><path d="M-196 196 H196 L188 214 H-188 Z" fill="#a86c44"/><path d="M-176 236 H176" stroke="#ffce40" stroke-width="9"/>'
def selo19_():
    dots = ''.join(f'<circle cx="{x}" cy="{y}" r="11" fill="#16526e"/>' for k in range(8) for x, y in ((-140 + 40 * k, -170), (-140 + 40 * k, 170))) + ''.join(f'<circle cx="{x}" cy="{-170 + 42.5 * k}" r="11" fill="#16526e"/>' for k in range(9) for x in (-140, 140))
    return '<rect x="-140" y="-170" width="280" height="340" fill="#fbf7ea"/><rect x="-114" y="-144" width="228" height="288" fill="#ffce40"/>' + dots + '<g transform="translate(0 -30) scale(.56)">' + nau19_() + '</g><path d="M-114 118 q28 -16 57 0 t57 0 t57 0 t57 0 V144 H-114Z" fill="#2a8ab0"/>'
def vela20_():
    return '<circle cx="0" cy="-190" r="190" fill="#ffce6e" opacity=".20"/><circle cx="0" cy="-190" r="110" fill="#ffd982" opacity=".32"/><ellipse cx="0" cy="96" rx="140" ry="32" fill="#a87a34"/><ellipse cx="0" cy="88" rx="118" ry="24" fill="#d0a054"/><path d="M118 84 a34 30 0 1 1 20 34" fill="none" stroke="#a87a34" stroke-width="13"/><path d="M-46 86 V-120 Q-46 -134 -32 -134 H32 Q46 -134 46 -120 V86 Q0 104 -46 86Z" fill="#f6ecd4"/><path d="M-46 -112 q-4 60 6 92 q12 12 14 -14 q0 -50 4 -70Z" fill="#fff8e6"/><path d="M22 -126 q30 6 24 90 q-4 26 -14 10 q-6 -50 -10 -100Z" fill="#fff8e6"/><path d="M0 -134 V-160" stroke="#1a1018" stroke-width="8"/><path d="M0 -290 Q34 -220 26 -186 Q18 -154 0 -154 Q-18 -154 -26 -186 Q-34 -220 0 -290Z" fill="#ffa032"/><path d="M0 -240 Q16 -206 12 -186 Q8 -166 0 -166 Q-8 -166 -12 -186 Q-16 -206 0 -240Z" fill="#ffec96"/>'
def cort20_(e=1, x0=0): return f'<g transform="translate({x0} 0) scale({e} 1)"><path d="M0 0 H250 Q220 170 120 330 Q80 470 84 720 H0Z" fill="#7a1828"/>' + ''.join(f'<path d="M{a} 0 Q{a*.8} 260 {a*.36} 720" fill="none" stroke="#5a1020" stroke-width="9"/>' for a in (50, 105, 160, 210)) + '<path d="M44 340 L126 288 L142 312 L54 372Z" fill="#e8b23e"/></g>'
def mic21_():
    return '<g transform="rotate(24)"><path d="M-30 40 L30 40 L20 300 Q0 316 -20 300Z" fill="#2c2838"/><path d="M-14 56 L-8 290" stroke="#565070" stroke-width="8" stroke-linecap="round"/><rect x="-42" y="16" width="84" height="34" rx="8" fill="#ffce40"/><circle cx="0" cy="-44" r="78" fill="#c4c8d6"/>' + ''.join(f'<path d="M{-w} {y} H{w}" stroke="#8a8ea2" stroke-width="5"/>' for y, w in ((-92, 58), (-68, 72), (-44, 76), (-20, 72), (4, 58))) + ''.join(f'<path d="M{x} {-44-h} V{-44+h}" stroke="#8a8ea2" stroke-width="5"/>' for x, h in ((-46, 58), (-23, 72), (0, 76), (23, 72), (46, 58))) + '<ellipse cx="-26" cy="-76" rx="18" ry="11" fill="#fff" opacity=".6" transform="rotate(-30 -26 -76)"/></g>'
def tij21_(x0, y0, w, h): return ''.join(f'<rect x="{x0 + i*92 + (46 if j%2 else 0)}" y="{y0 + j*44}" width="86" height="38" rx="4" fill="{("#6c3458","#743a60","#643054")[(i*3+j)%3]}"/>' for j in range(h // 44) for i in range(-1, w // 92 + 1))
# Aos caramurus da Bahia: foto antiga do album com o bisavo de penacho (desenhos originais)
def foto22_(cap='o bisavô'):
    r = lambda a: (math.sin(math.radians(a)), -math.cos(math.radians(a)))
    pen = ''.join(f'<g transform="rotate({a})"><path d="M-17 -96 Q-26 -190 0 -236 Q26 -190 17 -96Z" fill="{("#e83e32","#ff7a4a")[j % 2]}"/><path d="M0 -100V-222" stroke="#a02a24" stroke-width="4"/></g>' for j, a in enumerate(range(-80, 81, 20)))
    rosto = '<path d="M-150 250 Q-150 128 0 128 Q150 128 150 250Z" fill="#a86842"/><ellipse cx="0" cy="20" rx="98" ry="116" fill="#b87850"/><path d="M-102 30 Q-116 -104 0 -108 Q116 -104 102 30 L84 -34 H-84Z" fill="#1c1618"/><rect x="-100" y="-66" width="200" height="30" rx="12" fill="#ffce40"/>' + ''.join(C(x, -51, 8, '#2f8a5b') for x in range(-80, 81, 32)) + ''.join(f'<ellipse cx="{e*38}" cy="14" rx="10" ry="13" fill="#161018"/><circle cx="{e*38+4}" cy="9" r="4" fill="#fff"/>' + L(f'M{e*76} 46H{e*40}', '#c83a2c', 9) + L(f'M{e*74} 62H{e*44}', '#c83a2c', 7) for e in (-1, 1)) + '<path d="M-28 76 Q0 90 28 76" fill="none" stroke="#7a3028" stroke-width="9" stroke-linecap="round"/><circle cx="0" cy="108" r="12" fill="#5ac8a0"/>' + ''.join(L(f'M{-70} {168+k*24}H70', '#c83a2c', 10) for k in range(3))
    return f'<g><rect x="-200" y="-260" width="412" height="560" fill="#000" opacity=".35"/><rect x="-206" y="-270" width="412" height="560" rx="6" fill="#f4ead0"/><rect x="-178" y="-242" width="356" height="452" fill="#d8bc90"/><clipPath id="c22"><rect x="-178" y="-242" width="356" height="452"/></clipPath><g clip-path="url(#c22)">' + G(pen + rosto, 0, 6, .92) + f'</g><text x="0" y="262" font-family="Poppins" font-style="italic" font-size="42" fill="#4a3020" text-anchor="middle">{cap}</text>' + ''.join(f'<path d="M{sx*206} {y} L{sx*206} {y+sy*62} L{sx*144} {y}Z" fill="#7a5434"/>' for sx in (-1, 1) for y, sy in ((-270, 1), (290, -1))) + '</g>'
# O poeta muda o soneto: Maria, sol que se poe e ampulheta (desenhos originais)
def maria23_():
    return '<g>' + ''.join(f'<ellipse cx="{e*112}" cy="60" rx="66" ry="190" fill="#d6ae48"/>' for e in (-1, 1)) + '<ellipse cx="0" cy="-60" rx="158" ry="150" fill="#d6ae48"/><path d="M-210 330 L-150 220 Q0 170 150 220 L210 330Z" fill="#d65474"/><rect x="-38" y="110" width="76" height="110" rx="16" fill="#d4a07e"/><ellipse cx="0" cy="214" rx="66" ry="22" fill="#e8b896"/><ellipse cx="0" cy="10" rx="112" ry="138" fill="#f0c2a0"/><path d="M-128 -10 Q-120 -164 0 -164 Q120 -164 128 -10 L70 -76 L0 -104 L-70 -76Z" fill="#f2c654"/>' + ''.join(f'<circle cx="{e*66}" cy="52" r="24" fill="#f6968c"/><circle cx="{e*44}" cy="10" r="40" fill="#ffd65a" opacity=".5"/><ellipse cx="{e*44}" cy="10" rx="13" ry="17" fill="#0a141e"/><circle cx="{e*44+5}" cy="3" r="7" fill="#ffe68c"/>' + L(f'M{e*44-24} -26 Q{e*44} -40 {e*44+24} -26', '#8a6e2c', 7) for e in (-1, 1)) + L('M-28 72 Q0 96 28 72', '#be3c46', 10) + ''.join(C(-96 + round(20*math.cos(a)), -92 + round(20*math.sin(a)), 15, '#fff') for a in (0, 1.26, 2.51, 3.77, 5.03)) + C(-96, -92, 12, '#ffce40') + '</g>'
def sol23_(r=90): return C(0, 0, r*2, '#ffd27a', 'opacity=".25"') + C(0, 0, r*1.5, '#ffd27a', 'opacity=".3"') + C(0, 0, r, '#ffe070')
# Sermao do Bom Ladrao: pirata, bau e mapa (desenhos originais)
def pir24_():
    return '<g><path d="M-170 260 Q-170 150 0 150 Q170 150 170 260Z" fill="#5a7470"/>' + ''.join(f'<rect x="-150" y="{y}" width="300" height="16" fill="#ece6d6"/>' for y in (184, 216)) + '<rect x="-34" y="90" width="68" height="80" fill="#a8764c"/><ellipse cx="0" cy="20" rx="106" ry="112" fill="#c48c64"/><path d="M-112 -4 Q-120 -120 0 -122 Q120 -120 112 -4 Q0 -46 -112 -4Z" fill="#d63c3c"/><path d="M108 -20 L186 -70 L170 6Z" fill="#d63c3c"/>' + ''.join(C(x, y, 11, '#fff') for x, y in ((-60, -60), (0, -88), (58, -62), (-8, -48))) + L('M-104 -6 L106 24', '#0a141e', 10) + '<ellipse cx="42" cy="22" rx="32" ry="30" fill="#0a141e"/><ellipse cx="-40" cy="18" rx="12" ry="15" fill="#0a141e"/><circle cx="-35" cy="12" r="5" fill="#fff"/><path d="M-60 70 Q0 44 60 70 Q34 88 0 74 Q-34 88 -60 70Z" fill="#281c1a"/>' + L('M-26 94 Q0 108 28 92', '#8a3a30', 8) + '</g>'
def bau24_():
    return '<g><circle cx="0" cy="-60" r="190" fill="#ffe28c" opacity=".35"/><path d="M-170 -40 L170 -40 L150 -160 L-150 -160Z" fill="#6a4226"/>' + ''.join(C(x, y, 26, '#e8b23e') + C(x, y, 18, '#ffd66e') for x, y in ((-110, -44), (-60, -60), (-8, -52), (46, -62), (100, -46), (-36, -86), (30, -92))) + '<rect x="-180" y="-40" width="360" height="170" rx="10" fill="#8c5832"/><rect x="-150" y="-40" width="24" height="170" fill="#e8b23e"/><rect x="126" y="-40" width="24" height="170" fill="#e8b23e"/><rect x="-28" y="-26" width="56" height="56" rx="6" fill="#e8b23e"/><circle cx="0" cy="0" r="9" fill="#0a141e"/></g>'
# Soneto VII: antes e depois (arvore em flor, tronco seco e fonte; desenhos originais)
def arv25_(v=1):
    t = L('M0 0V-170M0 -120L-90 -230M0 -140L86 -240M0 -160L-6 -290M-50 -180L-140 -210M46 -190L140 -220', '#70503a', 24)
    if not v: return t
    p = random.Random(3); return t + ''.join(C(round(p.gauss(0, 92)), round(-270 + p.gauss(0, 46)), p.randint(30, 46), p.choice(['#46a054', '#60b860', '#388a4c'])) for _ in range(46)) + ''.join(C(round(p.gauss(0, 90)), round(-272 + p.gauss(0, 48)), 11, p.choice(['#ffaabe', '#ffeca0', '#fff'])) for _ in range(34))
def fon25_(): return '<ellipse cx="0" cy="0" rx="150" ry="40" fill="#bcb4a6"/><ellipse cx="0" cy="-8" rx="126" ry="28" fill="#5ab4d2"/><rect x="-22" y="-160" width="44" height="154" fill="#bcb4a6"/><ellipse cx="0" cy="-160" rx="72" ry="20" fill="#bcb4a6"/><ellipse cx="0" cy="-164" rx="56" ry="13" fill="#5ab4d2"/>' + L('M12 -170 Q80 -240 96 -14M-12 -170 Q-80 -240 -96 -14', '#aadcf0', 9)
# Leia a posteridade: rio com rosto, casario de Minas e pepita (desenhos originais)
def igr26_(): return '<rect x="-60" y="-220" width="120" height="220" fill="#faf6ec"/><path d="M-60 -218 L60 -218 L0 -272Z" fill="#faf6ec"/>' + ''.join(f'<rect x="{e*66-24}" y="-260" width="48" height="260" fill="#f2ece0"/><ellipse cx="{e*66}" cy="-262" rx="28" ry="26" fill="#c8aa6e"/>' for e in (-1, 1)) + '<path d="M-18 0 V-60 Q0 -84 18 -60 V0Z" fill="#6e4632"/>' + L('M0 -272V-312M-12 -296H12', '#5a463c', 6)
def cas26_(n, x0, y): return ''.join(f'<rect x="{x0+j*70-30}" y="{y-54-8*(j%3)}" width="60" height="{70+8*(j%3)}" fill="{("#faf6ec","#f6deaa","#e2beb4")[j%3]}"/><path d="M{x0+j*70-38} {y-52-8*(j%3)} h76 l-14 -24 h-48Z" fill="#b85c42"/><rect x="{x0+j*70-20}" y="{y-36-8*(j%3)}" width="14" height="22" fill="#466e96"/><rect x="{x0+j*70+6}" y="{y-36-8*(j%3)}" width="14" height="22" fill="#466e96"/>' for j in range(n))
def pep26_(): return P('M-90 10 L-60 -56 L10 -76 L74 -44 L94 20 L40 66 L-44 60Z', '#e8b23e') + P('M-56 -30 L6 -58 L40 -30 L-20 -6Z', '#ffe282') + P('M60 -90 L67 -60 L97 -53 L67 -46 L60 -16 L53 -46 L23 -53 L53 -60Z', '#fff')
def ros26_(): return ''.join(C(e*76, 0, 34, '#fff') + C(e*76+6, 4, 16, '#0a141e') for e in (-1, 1)) + L('M-44 34 Q0 66 44 34', '#0a141e', 10)
def peg_(k, x, y, s):
    c = ['#e8b03c', '#e8603c', '#3c96aa', '#78aa50', '#d63c42', '#9678c8'][k]; g = ['<path d="M-46 38 Q-10 30 4 -4 T46 -40" fill="none" stroke="#fff4de" stroke-width="10"/><circle cx="-34" cy="-14" r="8" fill="#fff4de"/><circle cx="-8" cy="-36" r="8" fill="#fff4de"/>', '<circle r="22" cy="-10" fill="#fff4de"/><path d="M0 -58V-44M-44 -34L-32 -26M44 -34L32 -26M-50 34Q-25 18 0 34T50 34" stroke="#fff4de" stroke-width="9" fill="none"/>', '<path d="M-50 14L-18 -34L4 2L24 -20L50 14M-46 34Q-23 22 0 34T46 34" stroke="#fff4de" stroke-width="9" fill="none"/>', '<path d="M0 0L-20 -52H20Z" fill="#fad03c"/><path d="M0 0L52 -20V20Z" fill="#e23c32"/><path d="M0 0L20 52H-20Z" fill="#faf8f0"/><path d="M0 0L-52 20V-20Z" fill="#241c20"/>', '<circle cx="-30" r="14" fill="#fff4de"/><path d="M-8 -26Q14 0 -8 26M12 -40Q42 0 12 40M32 -52Q68 0 32 52" stroke="#fff4de" stroke-width="9" fill="none"/>', '<path d="M4 0Q16 -14 -2 -20Q-28 -20 -26 4Q-18 34 14 28Q46 14 40 -18Q28 -52 -10 -52" stroke="#fff4de" stroke-width="9" fill="none"/>'][k]
    return G(f'<circle cx="5" cy="9" r="86" fill="#2a1416"/><circle r="84" fill="{c}"/><circle r="68" fill="rgba(30,10,14,.24)"/>{g}<ellipse cx="-32" cy="-50" rx="20" ry="10" fill="rgba(255,255,255,.6)" transform="rotate(-36 -32 -50)"/>', x, y, s)
def canp_():
    return '<path d="M-52 -150Q-60 -40 -70 30H40Q34 -60 44 -150Z" fill="#1a1218"/><path d="M-40 -66H40L52 40L96 200H-96L-52 40Z" fill="#ce4a30"/><path d="M-90 178L-70 166L-50 178L-30 166L-10 178L10 166L30 178L50 166L70 178L90 166" stroke="#ffe2a0" stroke-width="8" fill="none"/><path d="M-52 40H52" stroke="#7a2c24" stroke-width="12"/><path d="M36 -54Q90 -70 128 -140M-36 -54Q-90 -70 -128 -140" stroke="#a0623e" stroke-width="22" fill="none" stroke-linecap="round"/><path d="M36 -56L74 -76M-36 -56L-74 -76" stroke="#ce4a30" stroke-width="32" stroke-linecap="round"/><rect x="-14" y="-96" width="28" height="36" fill="#8a5234"/><circle cy="-138" r="58" fill="#1a1218"/><ellipse cy="-128" rx="46" ry="50" fill="#a0623e"/><path d="M-48 -126Q-50 -184 0 -184T48 -126Q30 -160 0 -160T-48 -126Z" fill="#1a1218"/><path d="M-24 -130Q-16 -140 -8 -130M8 -130Q16 -140 24 -130" stroke="#14101c" stroke-width="6" fill="none"/><path d="M-38 -114H-24M24 -114H38" stroke="#ce322e" stroke-width="7"/><ellipse cy="-102" rx="12" ry="9" fill="#5a181e"/><path d="M-32 -68Q0 -36 32 -68" stroke="#fad03c" stroke-width="9" fill="none"/><path d="M-38 -62Q0 -16 38 -62" stroke="#faf8f0" stroke-width="9" fill="none"/><path d="M-44 -56Q0 6 44 -56" stroke="#3c96aa" stroke-width="9" fill="none"/><path d="M-40 -176L-70 -226L-28 -190Z" fill="#e23c32"/>'
def ogp_():
    return '<path d="M-36 -110H36L84 120L-104 130Z" fill="#163476"/><path d="M-30 90V170M30 90V170" stroke="#5c3a2a" stroke-width="28"/><rect x="-48" y="118" width="36" height="48" rx="8" fill="#ecc45a"/><rect x="12" y="118" width="36" height="48" rx="8" fill="#ecc45a"/><ellipse cx="-26" cy="172" rx="28" ry="11" fill="#462e22"/><ellipse cx="34" cy="172" rx="28" ry="11" fill="#462e22"/><path d="M-42 0H42L70 100H-70Z" fill="#1e4eb0"/><path d="M-66 98L-52 126L-38 98ZM-10 98L4 126L18 98ZM40 98L54 126L68 98Z" fill="#28966e"/><path d="M-38 98L-24 126L-10 98ZM14 98L28 126L42 98Z" fill="#ecc45a"/><rect x="-46" y="-112" width="92" height="118" rx="24" fill="#1e4eb0"/><path d="M-46 -88L-20 -112L48 -12L40 6Z" fill="#28966e"/><rect x="-50" y="-8" width="100" height="20" rx="6" fill="#ecc45a"/><circle cy="2" r="15" fill="#ecc45a"/><path d="M116 -200L104 -196L128 -330L146 -356L150 -324L126 -192Z" fill="#d6e0ea"/><path d="M88 -204L148 -190" stroke="#ecc45a" stroke-width="15"/><path d="M40 -92L96 -120L114 -186M-40 -92L-72 -40L-66 14" stroke="#5c3a2a" stroke-width="26" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M100 -134L110 -168M-71 -30L-68 0" stroke="#ecc45a" stroke-width="31"/><circle cx="-44" cy="-94" r="23" fill="#ecc45a"/><circle cx="44" cy="-94" r="23" fill="#ecc45a"/><rect x="-15" y="-134" width="30" height="34" fill="#4a2e20"/><ellipse cy="-170" rx="43" ry="49" fill="#5c3a2a"/><path d="M-49 -178A49 50 0 0 1 49 -178Z" fill="#becce0"/><rect x="-53" y="-192" width="106" height="16" rx="6" fill="#ecc45a"/><circle cy="-240" r="20" fill="#1e4eb0"/><circle cy="-254" r="15" fill="#28966e"/><circle cy="-266" r="11" fill="#1e4eb0"/><circle cx="-14" cy="-162" r="5.5" fill="#14101c"/><circle cx="16" cy="-162" r="5.5" fill="#14101c"/><path d="M-10 -144Q2 -134 14 -144" stroke="#2e1616" stroke-width="5" fill="none"/>'
def mun10_(r=1.0): return f'<g transform="scale({r})">' + C(0, 0, 100, '#2e74b0') + P('M-60 -58Q-20 -80 -8 -48Q-20 -24 -48 -26Q-76 -40 -60 -58ZM-44 -10Q-20 -14 -22 20Q-34 60 -46 40Q-60 10 -44 -10ZM12 -60Q60 -70 72 -40Q60 -18 36 -24Q40 10 24 34Q8 20 6 -10Q-2 -44 12 -60ZM48 30Q74 22 70 44Q56 58 46 44Z', '#78a058') + '<circle r="100" fill="none" stroke="#96d2f0" stroke-width="5"/></g>'
def nuv10_(k=1.0, c='#f4c4b4'): return f'<g transform="scale({k})" opacity=".85">' + C(-60, 6, 34, c) + C(-20, -14, 46, c) + C(32, -10, 42, c) + C(70, 10, 30, c) + f'<rect x="-92" y="4" width="190" height="38" rx="19" fill="{c}"/></g>'
# Amefricanidade: tranca de fios, rostos, letras trocadas e tambor (desenhos originais)
def tra11_(x0, x1, y, amp=26, n=4, per=230, w=26):
    import math
    cs = ['#ffc83c', '#46bec8', '#5abe6e', '#e85048', '#fa8c3c', '#bea0ec']; g = ''; x = x0
    f = lambda x, k: y + amp * math.sin(2 * math.pi * (x - x0) / per + 2 * math.pi * k / n)
    z = lambda x, k: math.cos(4 * math.pi * (x - x0) / per + 4 * math.pi * k / n)
    while x < x1:
        for k in sorted(range(n), key=lambda k: z(x + 9, k)):
            d = f'M{x:.0f} {f(x, k):.0f}L{x+22:.0f} {f(x+22, k):.0f}'; g += L(d, '#141c30', w + 7, 'stroke-linecap="round"') + L(d, cs[k], w, 'stroke-linecap="round"')
        x += 18
    return g
def ros11_(c, p, cab=0): return ''.join(C(58 * __import__('math').cos(a), -6 + 58 * __import__('math').sin(a), 24, '#241a1c') for a in [3.0 + .33 * j for j in range(11)]) * (cab == 0) + (C(0, -72, 26, '#241a1c') + C(0, -6, 54, '#241a1c')) * (cab == 1) + P('M-90 150Q-92 62 -34 52L34 52Q92 62 90 150Z', c, 'stroke="#141c30" stroke-width="4"') + f'<rect x="-18" y="30" width="36" height="36" fill="{p}"/>' + '<ellipse cx="0" cy="0" rx="48" ry="54" fill="' + p + '"/>' + P('M-48 -8Q-44 -52 0 -54Q44 -52 48 -8Q20 -34 0 -32Q-22 -34 -48 -8Z', '#241a1c') + ''.join(C(e * 19, 0, 8, '#fff') + C(e * 19, 1, 5, '#141c30') for e in (-1, 1)) + L('M-16 24Q0 40 16 24', '#5a1420', 6)
def let11_(a, c='#faf0dc'): return f'<rect x="-46" y="-52" width="92" height="104" rx="8" fill="{c}" stroke="#141c30" stroke-width="5"/><text x="0" y="36" font-family="Anton" font-size="92" text-anchor="middle" fill="#141c30">{a}</text>'
# Rio Sao Francisco: barco com carranca, rio em curvas e barragem (desenhos originais)
def sat13_(k=1.0): return f'<g transform="scale({k})">' + ''.join(f'<rect x="{x}" y="-34" width="120" height="68" rx="5" fill="#2f62c8" stroke="#dfe8fb" stroke-width="5"/>' + L(f'M{x+40} -34V34M{x+80} -34V34M{x} 0H{x+120}', '#9cc0ff', 3) for x in (-176, 56)) + L('M-56 0H56', '#dfe8fb', 9) + '<rect x="-42" y="-50" width="84" height="100" rx="12" fill="#f0c85a" stroke="#141c30" stroke-width="4"/>' + L('M0 -50V-88', '#dfe8fb', 7) + C(0, -94, 11, '#ee4248') + C(0, 58, 22, '#1c2440', 'stroke="#dfe8fb" stroke-width="6"') + '</g>'
def ter13_(r=300): return C(0, 0, r + 26, '#6fc0ff', 'opacity=".22"') + C(0, 0, r, '#1c62b4') + G(P('M-70 -190C0 -220 60 -190 90 -150C150 -140 190 -100 200 -60C180 0 150 20 140 70C110 110 80 120 70 170C40 230 10 260 -4 250C-20 200 -10 150 -30 100C-40 50 -90 20 -110 -40C-130 -90 -110 -150 -70 -190Z', '#3f9e58') + P('M60 -40C110 -50 150 -40 160 -10C140 30 120 60 80 70C50 40 40 0 60 -40Z', '#d8b04a'), 0, 0, r / 300)
def fei13_(x, y, w, h, c='#ffe58a'): return P(f'M{x} {y}L{x-w} {y+h}H{x+w}Z', c, 'opacity=".26"')
def arv13_(c='#2e8a4c'): return L('M0 0V-60', '#5a3a20', 12) + C(-26, -76, 32, c) + C(26, -76, 32, c) + C(0, -106, 38, c)
def fru14_(k):
    if k == 'pequi': return L('M4 -104L12 -146', '#6e5036', 14) + '<ellipse cx="0" cy="0" rx="114" ry="106" fill="#5a8a3c" stroke="#141c30" stroke-width="5"/><ellipse cx="0" cy="0" rx="90" ry="82" fill="#cfe0b0"/>' + ''.join(f'<ellipse cx="{d*38}" cy="0" rx="39" ry="54" fill="#fac832"/><ellipse cx="{d*38}" cy="0" rx="22" ry="32" fill="#c48a28"/>' + ''.join(L(f'M{d*38+22*math.cos(t):.0f} {32*math.sin(t):.0f}L{d*38+33*math.cos(t):.0f} {46*math.sin(t):.0f}', '#7a5218', 4) for t in [j*.45 for j in range(14)]) + f'<ellipse cx="{d*38}" cy="0" rx="11" ry="17" fill="#f6e6b8"/>' for d in (-1, 1))
    if k == 'arat': return L('M4 -108L12 -146', '#6e5036', 14) + '<ellipse cx="0" cy="0" rx="118" ry="112" fill="#84764a" stroke="#141c30" stroke-width="5"/><ellipse cx="0" cy="0" rx="98" ry="92" fill="#faeabe"/>' + ''.join(f'<ellipse cx="{d*math.cos(t):.0f}" cy="{d*.92*math.sin(t):.0f}" rx="11" ry="17" fill="#5c3a24" transform="rotate({math.degrees(t)+90:.0f} {d*math.cos(t):.0f} {d*.92*math.sin(t):.0f})"/>' for d, n in ((66, 11), (32, 6)) for t in [6.283*j/n for j in range(n)])
    return L('M4 -84L12 -122', '#6e5036', 12) + '<ellipse cx="44" cy="-112" rx="40" ry="16" fill="#4c9a50" transform="rotate(-18 44 -112)"/><ellipse cx="0" cy="0" rx="96" ry="88" fill="#f6ce3c" stroke="#141c30" stroke-width="5"/><ellipse cx="-38" cy="-38" rx="22" ry="12" fill="#fff3c0" transform="rotate(-35 -38 -38)"/>'
def tub14_(c, h=250): return f'<path d="M-42 0V{h-42}A42 42 0 0 0 42 {h-42}V0Z" fill="#ffffff" opacity=".22"/><path d="M-36 60V{h-44}A36 36 0 0 0 36 {h-44}V60Z" fill="{c}"/>' + L(f'M-42 0V{h-42}A42 42 0 0 0 42 {h-42}V0', '#e8f2ff', 8) + L('M-52 0H52', '#e8f2ff', 11) + ''.join(C(x, y, r, '#fff', 'opacity=".6"') for x, y, r in ((-12, 110, 6), (14, 150, 8), (-6, 190, 5)))
def bar12_(k=1.0): return f'<g transform="scale({k})">' + P('M-260 -60H230L290 -130L310 -110L230 40H-220Z', '#b04c38', 'stroke="#141c30" stroke-width="5"') + '<rect x="-250" y="-38" width="482" height="16" fill="#fadc82"/><rect x="-190" y="-160" width="300" height="100" rx="6" fill="#f0e8d2" stroke="#141c30" stroke-width="4"/>' + ''.join(f'<rect x="{-164+70*j}" y="-138" width="46" height="46" rx="4" fill="#5a96b4"/>' for j in range(4)) + '<rect x="-212" y="-184" width="344" height="28" rx="8" fill="#3c826e" stroke="#141c30" stroke-width="4"/>' + P('M258 -100L248 -200L298 -248L368 -230L392 -180L358 -120Z', '#ece2ce', 'stroke="#141c30" stroke-width="5"') + P('M244 -130L214 -210L278 -274L348 -262L294 -230L258 -180Z', '#1e181c') + C(336, -196, 17, '#fff') + C(342, -194, 9, '#141c30') + L('M314 -220L358 -214', '#141c30', 9) + '<rect x="308" y="-164" width="72" height="30" rx="8" fill="#ee4248"/>' + ''.join(f'<rect x="{312+17*j}" y="-164" width="13" height="14" rx="2" fill="#fff"/>' for j in range(4)) + '</g>'
def mea12_(): return L('M-60 700C80 700 90 560 220 560S360 690 500 690S640 550 780 550S920 680 1060 680S1200 560 1340 560', '#dec082', 128) + L('M-60 700C80 700 90 560 220 560S360 690 500 690S640 550 780 550S920 680 1060 680S1200 560 1340 560', '#2c90c4', 92) + ''.join(L(f'M{x} {y}q20 -12 40 0', '#a0dcf0', 6) for x, y in ((180, 566), (460, 700), (740, 556), (1030, 690)))
# frutas do Cerrado cortadas, árvore torta e tubo de ensaio (Roesler)
def frz_(k):
    c, p, s = {'pequi': ('#709642', '#eee8cc', '#f6be28'), 'araticum': ('#9c7a46', '#fae8b0', '#3a2620'), 'cagaita': ('#f8d03e', '#fcecA0', '#966a3e'), 'lobeira': ('#8ca454', '#fae8aa', '#4a3428'), 'banha': ('#ec942c', '#fcf6e8', '#422822')}[k]
    g = 60 if k == 'pequi' else 82; m = {'pequi': C(0, 0, 50, s) + '<ellipse rx="22" ry="28" fill="#faecbe"/>', 'cagaita': ''.join(f'<ellipse cx="{d*21}" rx="20" ry="29" fill="{s}"/>' for d in (-1, 1)), 'banha': f'<ellipse rx="34" ry="48" fill="{s}"/>'}.get(k)
    if m is None: m = ''.join(f'<ellipse cx="{r*math.cos(a):.1f}" cy="{r*math.sin(a):.1f}" rx="{w}" ry="{h}" fill="{s}" transform="rotate({math.degrees(a)+90:.0f} {r*math.cos(a):.1f} {r*math.sin(a):.1f})"/>' for r, n, w, h in (((56, 9, 8, 14), (24, 4, 8, 13)) if k == 'araticum' else ((58, 14, 5, 7), (36, 9, 5, 7), (14, 4, 5, 7))) for a in [2 * math.pi * j / n for j in range(n)])
    return L('M0 -92 L8 -128', '#705036', 12) + C(0, 0, 103, '#1a0c28') + C(0, 0, 96, c) + C(0, 0, g + 6, '#fff', 'opacity=".45"') + C(0, 0, g, p) + m
torta_ = lambda: L('M0 0 L-10 -50 L16 -92 L-6 -140 L20 -184M14 -92 L60 -116 L74 -156M-8 -124 L-60 -146 L-68 -176', '#4a2c26', 15) + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r*1.25:.0f}" ry="{r*.66:.0f}" fill="{c}"/>' for x, y, r, c in ((-76, -184, 44, '#4f6a34'), (18, -208, 54, '#668a40'), (84, -168, 42, '#5b7c3a'), (-26, -196, 38, '#668a40'), (52, -200, 36, '#5b7c3a')))
tubo_ = lambda c: f'<rect x="-34" y="-250" width="68" height="250" rx="34" fill="#efe6fa" opacity=".3"/><path d="M-28 -160 H28 V-28 A28 28 0 0 1 -28 -28Z" fill="{c}"/><rect x="-34" y="-250" width="68" height="250" rx="34" fill="none" stroke="#f4eefc" stroke-width="7"/><rect x="-44" y="-262" width="88" height="20" rx="9" fill="#f4eefc"/>' + L('M-18 -200V-90', '#fff', 6)

# chaves, livro da Constituição e casa à noite (Constituição, art. 5º)
chv_ = lambda c, t: L('M0 60V262', c, 26) + P('M8 178H56V206H8ZM8 226H68V254H8Z', c) + C(0, 0, 78, '#0a1428') + C(0, 0, 70, c) + C(0, 0, 50, '#fff', 'opacity=".78"') + f'<text x="0" y="22" text-anchor="middle" font-family="Anton" font-size="{58 if len(t) < 3 else 44}" fill="#0a1428">{t}</text>'
cflivro_ = '<rect x="-150" y="-200" width="308" height="410" rx="10" fill="#f6f0de"/><rect x="-160" y="-210" width="308" height="410" rx="12" fill="#14684e"/><rect x="-160" y="-210" width="34" height="410" rx="6" fill="#0c4a38"/><rect x="-104" y="-184" width="230" height="358" rx="6" fill="none" stroke="#e8b23e" stroke-width="5"/>' + '<text x="11" y="-96" text-anchor="middle" font-family="Anton" font-size="40" fill="#e8b23e">CONSTITUIÇÃO</text>' + L('M11 -66V26M-46 -46H68M-20 28H42', '#e8b23e', 7) + L('M-46 -46L-68 -4H-24ZM68 -46L46 -4H90Z', '#f4f0e0', 3) + '<text x="11" y="138" text-anchor="middle" font-family="Anton" font-size="90" fill="#e8b23e">1988</text>'
casanoite_ = '<rect x="-130" y="-150" width="260" height="150" fill="#eece96"/>' + P('M-158 -146L0 -258L158 -146Z', '#a44638') + '<rect x="-30" y="-110" width="60" height="110" fill="#80482f"/>' + C(18, -52, 5, '#e8b23e') + ''.join(f'<rect x="{x}" y="-112" width="52" height="50" fill="#ffe282"/>' + L(f'M{x+26} -112V-62M{x} -87H{x+52}', '#fff', 4) for x in (-108, 56))

# hospital do bioma: monitor, maca com paisagem e raiz funda (O Cerrado está morrendo)
monz_ = lambda c, w=300: f'<rect x="{-w/2-12}" y="-92" width="{w+24}" height="184" rx="16" fill="#c4ced6"/><rect x="{-w/2}" y="-80" width="{w}" height="160" rx="8" fill="#081a18"/>' + L(f'M{-w/2+14} 14H{-w*.22:.0f}L{-w*.17:.0f} 34L{-w*.10:.0f} -58L{-w*.03:.0f} 48L{w*.03:.0f} 14H{w*.2:.0f}L{w*.25:.0f} -20L{w*.3:.0f} 28L{w*.34:.0f} 14H{w/2-14}', c, 8)
macz_ = L('M-150 -76L-176 0M150 -76L176 0', '#bec8d2', 10) + C(-178, 6, 15, '#0a141e') + C(178, 6, 15, '#0a141e') + G(torta_(), -58, -134, .52) + G(torta_(), 28, -150, .66) + G(torta_(), 108, -138, .52) + '<rect x="-216" y="-96" width="432" height="22" rx="8" fill="#bec8d2"/><rect x="-226" y="-176" width="16" height="104" rx="6" fill="#bec8d2"/><rect x="-204" y="-120" width="408" height="26" rx="9" fill="#fff"/>' + P('M-130 -110 Q30 -206 190 -110Z', '#a87642') + P('M-120 -104 Q30 -176 182 -104Z', '#96ced6') + '<rect x="-200" y="-148" width="74" height="34" rx="15" fill="#f0f6fa"/>'
def raizc_(h=190, c='#dcb482'): return L(f'M0 0V{h}', c, 13) + ''.join(L(f'M0 {y} L{d*(62-y*.12):.0f} {y+20} M{d*32} {y+10} L{d*(56-y*.1):.0f} {y+50}', c, 7) for y, d in ((20, 1), (42, -1), (74, 1), (98, -1), (128, 1), (150, -1)))

def zig9_(c='#c89462', k=1):
    """zigurate"""
    o = ''
    for i, (w, y, h) in enumerate(((330, 0, 110), (250, 110, 96), (170, 206, 84), (96, 290, 76))): o += P(f'M{-w} {-y}L{-w + 22} {-y - h}H{w - 22}L{w} {-y}Z', c) + ''.join(L(f'M{a} {-y}L{a * .97:.0f} {-y - h + 12}', 'rgba(20,10,30,.22)', 7) for a in range(-w + 40, w - 20, 52)) + P(f'M{-w + 20} {-y - h}H{w - 20}V{-y - h + 11}H{-w + 20}Z', '#ecc89c')
    return o + P('M-34 0L-22 -290H22L34 0Z', '#e6c094') + P('M-26 -296H26V-356H-26Z', '#284aaa')
def tab9_(w=300, h=380, n=7, m=7):
    """tabuinha de argila com marcas em cunha (abstratas)"""
    import random; r = random.Random(4); o = f'<rect x="{-w / 2 + 8}" y="{-h / 2 + 12}" width="{w}" height="{h}" rx="46" fill="#5a3a26"/><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="46" fill="#d8a878"/>'
    for j in range(n):
        for i in range(m):
            if r.random() < .86: o += f'<g transform="translate({-w / 2 + 40 + i * (w - 70) / m:.0f} {-h / 2 + 40 + j * (h - 60) / n:.0f}) rotate({r.choice((0, 0, -90, -45))}) scale(.8)">' + P('M-13 -12H13L3 10V40H-3V10Z', '#70452c') + '</g>'
    return o
def mur9_(y, c='#a86a50'): return P(f'M-20 {y}' + ''.join(f'V{y - 24}h30v24h34' for _ in range(22)) + 'V740H-20Z', c)

def cast9_(c='#96748a'):
    """castelo com três torres"""
    def tor(x, w, h, t=True): return f'<rect x="{x - w / 2}" y="{-h}" width="{w}" height="{h}" fill="{c}"/><rect x="{x - w / 2 - 8}" y="{-h - 26}" width="{w + 16}" height="26" fill="#a68498"/>' + (P(f'M{x - w / 2 - 6} {-h - 26}H{x + w / 2 + 6}L{x} {-h - 40 - w}Z', '#782c42') if t else ''.join(f'<rect x="{x + a - 9}" y="{-h - 44}" width="18" height="20" fill="#a68498"/>' for a in range(-int(w / 2), int(w / 2) + 1, int(w / 4)))) + f'<rect x="{x - 9}" y="{-h * .7:.0f}" width="18" height="34" rx="9" fill="#ffd678"/>'
    return f'<rect x="-230" y="-150" width="460" height="150" fill="#86667c"/>' + tor(-200, 84, 220) + tor(200, 94, 250) + tor(0, 120, 310, False)
def cad9_(c='#ee4248'):
    """cadeado em forma de coração, aberto"""
    return '<path d="M-44 -40V-96A44 44 0 0 1 40 -108L58 -84" fill="none" stroke="#ccd6e0" stroke-width="22" stroke-linecap="round"/>' + P('M0 118C-120 40 -112 -56 -50 -56C-20 -56 0 -34 0 -24C0 -34 20 -56 50 -56C112 -56 120 40 0 118Z', '#a02a34') + P('M0 102C-100 34 -96 -44 -48 -44C-18 -44 0 -20 0 -12C0 -20 18 -44 48 -44C96 -44 100 34 0 102Z', c) + C(0, 6, 17, '#0a141e') + P('M-8 10H8L14 56H-14Z', '#0a141e')
def ros9_(c): return L('M0 0V-70', '#387846', 8) + ''.join(C(16 * x, -78 + 16 * y, 16, c) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))) + C(0, -78, 13, '#fff0f4', 'opacity=".5"')

def jan9_(h=.3):
    """janela de quarto medieval com lua e estrelas"""
    import random; r = random.Random(7); return '<path d="M-130 0A130 130 0 0 1 130 0V200H-130Z" fill="#141c52" stroke="#8a6e76" stroke-width="18"/>' + ''.join(C(r.uniform(-112, 112), r.uniform(-90, 180), r.uniform(1.5, 3.6), '#fff') for _ in range(34)) + C(-50, -30, 40, '#f4f0d6') + C(-62, -38, 8, '#e0dac4') + C(-38, -20, 10, '#e0dac4') + L('M0 -128V200M-130 70H130', '#8a6e76', 10) + '<rect x="-156" y="200" width="312" height="24" rx="4" fill="#a08890"/>'
def rel9_(c='#ffce40'):
    import math as m; return C(0, 0, 104, '#181c54', 'stroke="#beb8f0" stroke-width="9"') + ''.join(C(78 * m.cos(a), 78 * m.sin(a), 13, c if k == 2 else '#6a6430') for k, a in enumerate(m.pi / 3 * j - m.pi / 6 for j in range(6))) + L('M0 0L0 56', c, 9) + C(0, 0, 11, c)
def cama9_():
    return '<rect x="-330" y="-250" width="26" height="250" fill="#60402c"/><rect x="304" y="-170" width="26" height="170" fill="#60402c"/><rect x="-316" y="-92" width="632" height="54" fill="#785038"/><rect x="-304" y="-128" width="610" height="44" rx="18" fill="#e2dad2"/>' + '<ellipse cx="-238" cy="-150" rx="66" ry="28" fill="#f4f0ec"/><ellipse cx="-236" cy="-172" rx="56" ry="42" fill="#3c261e"/>' + C(-226, -178, 34, '#c48c64') + P('M-262 -184Q-226 -232 -190 -184Q-226 -200 -262 -184Z', '#3c261e') + C(-237, -175, 5, '#0a141e') + C(-214, -175, 5, '#0a141e') + L('M-236 -154Q-226 -162 -216 -154', '#82282f', 4) + P('M-196 -132L-164 -178L60 -186L250 -158L304 -120V-60H-196Z', '#5c3c82') + L('M-184 -156L-116 -172', '#468c6e', 19) + C(-110, -173, 11, '#c48c64')

def fuj9_(d=1):
    """nobre fugindo: elmo torto, capa ao vento, braços para cima"""
    return f'<g transform="scale({d} 1)">' + P('M4 -246L-26 -240L-130 -200L-140 -110L-30 -130Z', '#96283c') + L('M-8 -112L36 -70L-30 -20', '#60667a', 25) + L('M8 -112L66 -80L74 -20', '#707688', 25) + P('M-6 -250H72L40 -96H-44Z', '#9ea6b4') + P('M12 -246H60L30 -84H-30Z', '#96283c') + L('M18 -226L6 -130M-6 -186L50 -186', '#e8b23e', 9) + L('M0 -236L-20 -300', '#8a90a0', 21) + C(-20, -306, 13, '#e0b088') + L('M68 -236L96 -300', '#9ea6b4', 21) + C(97, -306, 13, '#e0b088') + C(51, -300, 34, '#e0b088') + '<g transform="rotate(-16 51 -300)">' + P('M13 -310L21 -340L51 -360L81 -340L89 -310Z', '#b8c0ce') + '<rect x="9" y="-314" width="84" height="10" fill="#8c94a4"/>' + L('M51 -358L29 -392L-11 -384', '#ee4248', 13) + '</g>' + C(48, -299, 9, '#fff') + C(72, -299, 9, '#fff') + C(51, -299, 4, '#0a141e') + C(75, -299, 4, '#0a141e') + '<ellipse cx="62" cy="-280" rx="11" ry="10" fill="#78242c"/>' + L('M44 -291Q61 -296 78 -291', '#6e4a30', 7) + ''.join(C(x, y, r, '#40c4e0') for x, y, r in ((12, -330, 7), (-6, -304, 6), (0, -352, 5))) + ''.join(C(x, y, r, '#ecce9c') for x, y, r in ((-60, -10, 24), (-96, -20, 30), (-134, -8, 22), (-160, -26, 18))) + '</g>'
def boi9_():
    """boi assustado"""
    return ''.join(L(f'M{a} -80L{a + b} -44L{a + 2 * b} -6', k, 24) for a, b, k in ((-76, -14, '#75462a'), (-52, 14, '#965a36'), (54, -14, '#75462a'), (78, 14, '#965a36'))) + '<path d="M-116 -130Q-110 -168 -40 -168T70 -172T110 -150T100 -92T0 -70T-104 -82Z" fill="#965a36"/>' + '<ellipse cx="-30" cy="-120" rx="34" ry="24" fill="#f0e0c8"/><ellipse cx="140" cy="-168" rx="46" ry="33" fill="#965a36" transform="rotate(18 140 -168)"/><ellipse cx="172" cy="-156" rx="22" ry="19" fill="#ecbea6"/>' + C(140, -182, 9, '#fff') + C(160, -182, 9, '#fff') + C(142, -182, 5, '#0a141e') + C(162, -182, 5, '#0a141e') + L('M112 -196Q96 -216 108 -238M142 -200Q132 -222 144 -242', '#f0e8d2', 10) + L('M-112 -134L-150 -196L-138 -236', '#75462a', 10) + C(-138, -240, 13, '#0a141e')

def dem9_():
    """diabo triste, busto, com lágrima"""
    return P('M-84 150Q-90 40 0 34Q90 40 84 150Z', '#a42434') + P('M-60 -70L-92 -150L-26 -104ZM60 -70L92 -150L26 -104Z', '#f0e0be') + C(0, -34, 74, '#d83a40') + P('M-74 -44Q-66 -112 0 -112Q66 -112 74 -44Q30 -80 0 -66Q-30 -80 -74 -44Z', '#501620') + C(-26, -30, 9, '#0a141e') + C(30, -30, 9, '#0a141e') + L('M-44 -50L-14 -58M48 -50L18 -58', '#501620', 9) + L('M-20 16Q2 -4 26 16', '#501620', 9) + P('M44 -14Q60 14 44 22Q28 14 44 -14Z', '#60d0f0')
def vel9_(c='#ffce40'):
    return C(0, -196, 66, c, 'opacity=".28"') + C(0, -196, 42, c, 'opacity=".35"') + '<rect x="-28" y="-150" width="56" height="150" rx="8" fill="#f6ecd6"/>' + P('M-52 0H52L32 -20H-32Z', '#e8b23e') + L('M0 -150V-168', '#0a141e', 6) + P('M0 -244Q30 -196 0 -162Q-30 -196 0 -244Z', '#ff7a30') + P('M0 -214Q15 -188 0 -166Q-15 -188 0 -214Z', '#ffe08a')
def vit9_(a='#e65454', b='#fac850'):
    return '<path d="M-90 0A90 110 0 0 1 90 0V250H-90Z" fill="%s" stroke="#5c7878" stroke-width="18"/>' % a + ''.join(P(f'M-42 {y}L0 {y-54}L42 {y}L0 {y+54}Z', b) for y in (10, 118, 206)) + L('M0 -108V250M-90 64H90M-90 160H90', '#283c42', 8)

def cor10_(n=4):
    """coração com flechas cravadas"""
    F = ((-62, -46, 24), (66, -52, 152), (-88, 4, 4), (92, 14, 178))
    o = P('M0 118C-150 20 -150 -110 -72 -110C-30 -110 0 -78 0 -58C0 -78 30 -110 72 -110C150 -110 150 20 0 118Z', '#9a2434') + P('M0 98C-126 16 -130 -92 -70 -92C-28 -92 0 -58 0 -42C0 -58 28 -92 70 -92C130 -92 126 16 0 98Z', '#ee4248') + '<ellipse cx="-66" cy="-56" rx="24" ry="14" fill="#ff9aa0" transform="rotate(-35 -66 -56)"/>'
    return o + ''.join(f'<g transform="translate({x} {y}) rotate({a})">' + L('M-150 0H-20', '#e2c496', 9) + P('M0 0L-34 -16L-26 0L-34 16Z', c) + P('M-176 -22L-148 0L-176 22L-150 22L-122 0L-150 -22Z', '#fff') + '</g>' for (x, y, a), c in list(zip(F, ('#ffce40', '#40c4e0', '#ff7a30', '#54c878')))[:n])
def lav10_(y=560):
    return ''.join(P(f'M{640+34*j} {y}L{640+34*j+14} {y}L{640+190*j+70} 740L{640+190*j} 740Z', '#8a62c0' if j % 2 else '#a880da') for j in range(-9, 10))
def cip10_(): return '<ellipse cx="0" cy="-130" rx="30" ry="130" fill="#2c5a46"/><rect x="-5" y="-10" width="10" height="30" fill="#4a3428"/>'

def arv10_(k):
    """árvore em estação: 0 inverno, 1 primavera, 3 outono"""
    import random, math; r = random.Random(k + 3); g = L('M0 0V-150M0 -70L-60 -150M0 -90L62 -160M0 -140L-26 -210M0 -140L32 -214', '#6a4a3a', 20)
    if k == 0: return g + L('M-4 -72L-62 -156M2 -94L62 -168', '#fff', 7)
    c = {1: ('#7cbe5a', '#5aa64a', '#ffb4d2'), 3: ('#e08234', '#c8641e', '#f6b04a')}[k]
    return g + ''.join(C(96 * (r.random() ** .5) * math.cos(a), -180 + 72 * (r.random() ** .5) * math.sin(a), r.uniform(14, 26), c[r.choice((0, 0, 1, 1, 2)) if j > 30 else j % 2]) for j, a in enumerate(r.uniform(0, 6.28) for _ in range(70)))
def seta10_(c='#ffce40', r=100):
    import math
    o = ''
    for a in (10, 190):
        p = lambda d, q=r: (q * math.cos(math.radians(d)), q * math.sin(math.radians(d))); x0, y0 = p(a); x1, y1 = p(a + 125)
        b = [p(a + 125, r * .68), p(a + 125, r * 1.32), p(a + 160)]; o += f'<path d="M{x0:.0f} {y0:.0f}A{r} {r} 0 0 1 {x1:.0f} {y1:.0f}" fill="none" stroke="{c}" stroke-width="{r*.22:.0f}" stroke-linecap="round"/>' + P('M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in b) + 'Z', c)
    return o

def eng10_(r=80, c='#ff7a30', n=10):
    import math
    return ''.join(f'<rect x="{-r*.14:.0f}" y="{-r*1.24:.0f}" width="{r*.28:.0f}" height="{r*.4:.0f}" rx="4" fill="{c}" transform="rotate({360/n*k:.0f})"/>' for k in range(n)) + C(0, 0, r, c) + C(0, 0, r * .4, '#1a1e2a')
def mun10_():
    """mundo quebrado: globo rachado com engrenagens e parafusos"""
    return '<g transform="translate(-150 78)">' + eng10_(58, '#ff7a30') + '</g><g transform="translate(158 56)">' + eng10_(70, '#78aabe') + '</g><g transform="translate(118 -118)">' + eng10_(42, '#ffce40', 8) + '</g>' + C(0, 0, 122, '#0a1c34') + C(0, 0, 114, '#2f86d0') + P('M-70 -78Q-20 -100 14 -72Q4 -40 -30 -34Q-62 -20 -84 -46ZM-22 -8Q34 -20 52 10Q46 62 10 90Q-16 60 -22 -8ZM56 -66Q92 -50 96 -10Q70 -20 56 -66Z', '#5ab464') + '<path d="M-10 -114L14 -70L-22 -30L18 10L-12 52L10 112" fill="none" stroke="#0a141e" stroke-width="10" stroke-linejoin="round"/><path d="M-20 122A122 122 0 0 0 122 -20" fill="none" stroke="#e8b23e" stroke-width="13"/><path d="M-60 176H70M4 128V176" stroke="#8a5c3a" stroke-width="16" stroke-linecap="round"/>'
def par11_(a=20, c='#ccd6e0'):
    return f'<g transform="rotate({a})">' + P('M-9 0H9V70L0 92L-9 70Z', '#9aa4b2') + ''.join(L(f'M-13 {14+13*k}L13 {8+13*k}', '#e8eef4', 5) for k in range(5)) + C(0, -8, 27, c) + L('M-17 -8H17', '#1a1e2a', 6) + '</g>'

def cort27_(n=9, w=190):
    """cortina de teatro"""
    f = lambda a: ''.join(P(f'M{a(k*w/n):.0f} -10 H{a((k+1)*w/n+1):.0f} V730 H{a(k*w/n):.0f}Z', '#801828' if k % 2 else '#5c0e1e') for k in range(n))
    return f(lambda x: 1290 - x) + f(lambda x: x - 10) + ''.join(P(f'M{160*k-10} -10 H{160*k+150} Q{160*k+70} 96 {160*k-10} -10Z', '#8f2032' if k % 2 else '#801828') + L(f'M{160*k-10} -4 Q{160*k+70} 100 {160*k+150} -4', '#e8b854', 5) for k in range(9))
# "Eu só peço a Deus" (PAS 2): homem que corre, capitão do mato a cavalo e corrente partida
def fuga27_(): sk, c, p = '#7a4e34', '#ece0c0', '#96805a'; return L('M-14 -112L-60 -70L-112 -96', p, 28) + L('M10 -112L52 -76L36 -14', p, 28) + L('M-112 -96l-8 -16', sk, 18) + L('M36 -14h22', sk, 18) + L('M-8 -196L-52 -160L-30 -112', '#cfc19c', 24) + L('M-30 -112l14 8', sk, 18) + P('M-34 -204Q2 -222 40 -204L26 -100H-32Z', c) + P('M-2 -212L20 -212L14 -176Z', sk) + L('M-31 -112H26', '#7a5434', 8) + L('M34 -192L78 -160L112 -198', c, 24) + L('M92 -176L112 -198', sk, 19) + C(114, -202, 13, sk) + f'<rect x="2" y="-232" width="22" height="26" fill="{sk}"/>' + ''.join(C(18 + 33 * math.cos(a), -262 + 31 * math.sin(a), 13, '#1e1618') for a in [math.pi * (.92 + .145 * k) for k in range(9)]) + C(18, -254, 36, sk) + P('M-18 -262Q-14 -292 18 -292Q50 -292 54 -262Q36 -276 18 -272Q0 -276 -18 -262Z', '#1e1618') + C(16, -252, 5, '#0a0a14') + C(40, -252, 5, '#0a0a14') + L('M8 -266L22 -264M34 -264L48 -266', '#1e1618', 5) + L('M20 -234H38', '#0a0a14', 4.5)
def cavl27_(c='#0c1526'): return f'<ellipse cx="0" cy="-120" rx="104" ry="42" fill="{c}"/>' + L('M-78 -104L-116 -56L-156 -40M-58 -100L-46 -50L-84 -16M70 -100L112 -72L104 -26M84 -106L136 -92L168 -56', c, 21) + P('M58 -146L98 -100L142 -190L112 -222Z', c) + L('M126 -204L176 -176', c, 34) + P('M112 -216l8 -30l12 26Z', c) + L('M-96 -132Q-140 -132 -166 -96', c, 19) + L('M4 -150L6 -236', c, 56) + L('M12 -150L40 -108L28 -62', c, 24) + L('M20 -222L58 -186L84 -176', c, 17) + C(12, -284, 25, c) + f'<ellipse cx="12" cy="-300" rx="50" ry="8" fill="{c}"/><rect x="-12" y="-330" width="48" height="32" rx="10" fill="{c}"/>'
def elo27_(x, y, c='#b8c2d2', q=0): return G('<rect x="-52" y="-25" width="104" height="50" rx="25" fill="none" stroke="#2a3444" stroke-width="22"/>' + f'<rect x="-52" y="-25" width="104" height="50" rx="25" fill="none" stroke="{c}" stroke-width="14"/>', x, y) if not q else G(''.join(L(f'M{d*16} {-25+3*d}H{d*28}A25 25 0 0 {1 if d>0 else 0} {d*28} {25+3*d}H{d*16}', cc, w) for cc, w in (('#2a3444', 22), ('#F9D23C', 14)) for d in (-1, 1)), x, y)
def mata27_(): return C(520, 120, 74, '#e8e6d2') + C(520, 120, 104, '#e8e6d2', 'opacity=".12"') + ''.join(P(f'M{x} -20H{x+w}L{x+w-4} 740H{x+3}Z', c) for x, w, c in ((250, 26, '#182a42'), (372, 34, '#122036'), (612, 28, '#182a42'), (700, 40, '#122036'), (860, 30, '#182a42'), (1010, 42, '#122036'), (1150, 30, '#182a42'), (1236, 34, '#122036'))) + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="130" ry="46" fill="#0f1b30"/>' for x, y in ((260, -6), (430, -16), (640, -4), (820, -14), (1010, -6), (1200, -14)))

def rod27_():
    """senhor Rodrigues com o dicionário"""
    return P('M-130 190 Q-134 20 -40 4 H40 Q134 20 130 190Z', '#48383e') + P('M-44 6 H44 L22 150 H-22Z', '#f6f0e4') + P('M0 24 L-36 6 V42Z', '#a81e34') + P('M0 24 L36 6 V42Z', '#a81e34') + '<ellipse cx="0" cy="-90" rx="68" ry="78" fill="#e4b48e"/>' + '<ellipse cx="-60" cy="-112" rx="17" ry="34" fill="#4a3830"/><ellipse cx="60" cy="-112" rx="17" ry="34" fill="#4a3830"/>' + C(-26, -90, 16, '#fff') + C(26, -90, 16, '#fff') + C(-19, -88, 7, '#080a18') + C(33, -88, 7, '#080a18') + L('M-46 -124 L-12 -116M12 -122 L46 -132', '#4a3830', 9) + L('M4 -84 L14 -62 L0 -60', '#a07050', 5) + P('M0 -64 L-64 -82 Q-44 -38 0 -48 Q44 -38 64 -82Z', '#4a3830') + '<ellipse cx="0" cy="-34" rx="13" ry="9" fill="#781e2c"/>'
def dic27_():
    return '<g><rect x="-72" y="-96" width="150" height="192" rx="8" fill="#4a0a16"/><rect x="-64" y="-88" width="140" height="176" rx="4" fill="#faf1dc"/><rect x="-78" y="-96" width="144" height="192" rx="8" fill="#a81e34"/><rect x="-78" y="-96" width="20" height="192" rx="6" fill="#5c0e1e"/><rect x="-46" y="-62" width="100" height="58" rx="4" fill="#e8b854"/><text x="4" y="-37" font-family="Anton" font-size="24" text-anchor="middle" fill="#2c1c24">DICIO-</text><text x="4" y="-11" font-family="Anton" font-size="24" text-anchor="middle" fill="#2c1c24">NÁRIO</text><text x="4" y="66" font-family="Anton" font-size="46" text-anchor="middle" fill="#e8b854">A-Z</text></g>'
def prat28_(q=6, tal=1):
    """prato visto de cima (raio 200); q = porções"""
    por = [''.join(f'<ellipse cx="{x}" cy="{y}" rx="13" ry="6" fill="{c}" transform="rotate({r} {x} {y})"/>' for x, y, r, c in ((-20, -96, 20, '#fff'), (4, -110, 70, '#e4d6b4'), (22, -92, 130, '#f3ead6'), (-4, -80, 0, '#e4d6b4'), (-26, -74, 60, '#fff'), (26, -70, 30, '#e4d6b4'), (6, -60, 100, '#fff'), (-34, -108, 110, '#e4d6b4'), (36, -110, 0, '#fff'))),
      C(82, -46, 44, '#4a2418') + ''.join(f'<ellipse cx="{82+x}" cy="{-46+y}" rx="11" ry="7" fill="#8a4a32" transform="rotate({r} {82+x} {-46+y})"/>' for x, y, r in ((-20, -14, 20), (4, -24, 80), (22, -8, 120), (-6, 2, 0), (14, 18, 50), (-22, 16, 140))),
      ''.join(f'<ellipse cx="{80+x}" cy="{48+y}" rx="28" ry="15" fill="{c}" transform="rotate({r} {80+x} {48+y})"/>' for x, y, r, c in ((-14, -8, 20, '#5cb058'), (14, -12, 110, '#2f8a4c'), (12, 14, 40, '#5cb058'), (-12, 16, 150, '#2f8a4c'))),
      ''.join(f'<rect x="{x-14}" y="{88+y}" width="30" height="26" rx="5" fill="{c}"/>' for x, y, c in ((-26, 0, '#f49634'), (4, -10, '#d8781e'), (26, 6, '#f49634'), (-8, 20, '#d8781e'), (14, 26, '#f49634'))),
      ''.join(C(-80 + x, 46 + y, 22, '#e2463e') + C(-80 + x, 46 + y, 14, '#f4826e') for x, y in ((-18, -8), (16, -14), (4, 18))),
      f'<ellipse cx="-80" cy="-46" rx="52" ry="42" fill="#fff" stroke="#e8e2d8" stroke-width="3"/>' + C(-78, -48, 21, '#fcce46')]
    t = L('M-272 -20V190', '#d6dce6', 16) + L('M-298 -186V-96M-281 -186V-96M-263 -186V-96M-246 -186V-96', '#d6dce6', 9) + '<rect x="-304" y="-108" width="64" height="70" rx="26" fill="#d6dce6"/>' + L('M272 0V190', '#d6dce6', 16) + P('M260 10 V-190 Q300 -150 296 -40 L286 10Z', '#d6dce6') if tal else ''
    return C(8, 12, 202, '#000', 'opacity=".35"') + C(0, 0, 200, '#f0eee8') + C(0, 0, 148, '#fbfaf6', 'stroke="#ded8d0" stroke-width="4"') + L('M-160 -70 A175 175 0 0 1 -70 -160', '#fff', 10) + ''.join(por[:q]) + t
def xad28_(c='#8a2a40'): return ''.join(f'<rect x="{x}" y="-900" width="90" height="2400" fill="{c}" opacity=".5"/>' for x in range(-400, 1700, 180)) + ''.join(f'<rect x="-400" y="{y}" width="2200" height="90" fill="{c}" opacity=".5"/>' for y in range(-900, 1400, 180))
# Amazônia sem garimpo (PAS 2): mata refletida no rio, gota de mercúrio com rosto e tucunaré com pontos de mercúrio
# O canto do Piaga (PAS 2): navio-monstro (nau30_), pajé com maracá (paje30_), noite com estrelas e mar (mar30_)
def nau30_():
    v = lambda x, h, w: L(f'M{x} -40V{-h}', '#5a3a26', 13) + L(f'M{x} {-h*.95:.0f}l-34 -26M{x} {-h*.95:.0f}l34 -28M{x} {-h*.88:.0f}l-46 -12', '#5a3a26', 7) + P(f'M{x-w} {-h*.84:.0f} H{x+w} Q{x+w+40} {-h*.5:.0f} {x+w} -76 H{x-w} Q{x-w+40} {-h*.5:.0f} {x-w} {-h*.84:.0f}Z', '#eef2fb') + ''.join(L(f'M{x+a} {-h*.82:.0f}Q{x+a+38} {-h*.5:.0f} {x+a} -80', '#c3cbdc', 3) for a in (-w * .4, w * .3))
    return v(-128, 270, 58) + v(0, 350, 72) + v(136, 280, 58) + P('M-240 -70 L-190 -48 H180 L226 -80 L276 -90 L236 14 Q210 62 160 64 H-160 Q-212 60 -224 10Z', '#15121c', 'stroke="#4a4560" stroke-width="4"') + L('M-206 -18H226M-200 10H216', '#3a354c', 4) + P('M118 -34 L166 -14 L126 2Z M232 -40 L186 -14 L226 0Z', '#ff4a2e') + ''.join(P(f'M{x} 20h26l-13 28Z', '#fff') for x in (112, 142, 172, 202))
def paje30_():
    pe = ''.join(f'<g transform="rotate({a})"><path d="M0 -60 L15 {-96 if k % 2 else -112} L0 {-150 if k % 2 else -178} L-15 {-96 if k % 2 else -112}Z" fill="{c}" stroke="#071420" stroke-width="3"/></g>' for k, (a, c) in enumerate(zip(range(-75, 76, 25), ('#e0362f', '#ffce40', '#2f7bd0', '#e0362f', '#ffce40', '#2f7bd0', '#e0362f'))))
    mar = G(L('M0 0V120', '#7a5234', 15) + '<ellipse cx="0" cy="-34" rx="46" ry="56" fill="#d9923f" stroke="#071420" stroke-width="4"/>' + L('M-43 -34H43', '#e0362f', 11) + C(-16, -62, 5, '#2b1c0e') + C(0, -62, 5, '#2b1c0e') + C(16, -62, 5, '#2b1c0e'), 176, -150, 1, 16)
    return G(pe, 0, -110) + P('M-70 -118 L-84 10 L-48 44 H48 L84 10 L70 -118Z', '#cfcfd8') + P('M-30 -30H30L56 4L140 26Q168 40 176 96L186 210H-186L-176 96Q-168 40 -140 26L-56 4Z', '#a5653f') + L('M128 60L186 -20L170 -76', '#a5653f', 42) + mar + C(166, -80, 25, '#a5653f') + '<ellipse cx="0" cy="-84" rx="58" ry="72" fill="#a5653f"/>' + P('M-60 -74 Q-64 -150 0 -154 Q64 -150 60 -74 Q48 -118 0 -122 Q-48 -118 -60 -74Z', '#cfcfd8') + L('M-60 -112 Q0 -160 60 -112', '#ecdcb8', 16) + ''.join(f'<ellipse cx="{e*24}" cy="-84" rx="17" ry="15" fill="#fff"/>' + C(e * 24 + 2, -84, 8, '#071420') + L(f'M{e*10} {-112+6}L{e*40} {-104+4}', '#e6e6ec', 7) for e in (-1, 1)) + L('M-46 -62H-14M14 -62H46', '#d02a26', 12) + L('M-40 -46V-26M-26 -46V-28M40 -46V-26M26 -46V-28', '#d02a26', 5) + '<ellipse cx="0" cy="-34" rx="14" ry="17" fill="#4a1414"/>' + L('M-52 24 Q0 78 52 24', '#ecdcb8', 11, 'stroke-dasharray="1 17"') + L('M-76 30 Q0 128 76 30', '#d02a26', 12, 'stroke-dasharray="1 19"') + L('M-40 100L-90 130M40 100L90 130', '#d02a26', 8)
def mar30_(y=350): return estrelas(70) + C(330, 90, 46, '#d8302c') + C(330, 90, 62, '#d8302c', 'opacity=".25"') + ''.join(P(f'M-400 {y+52*k} ' + 'q45 -16 90 0 t90 0 ' * 12 + 'V900 H-400Z', c) for k, c in enumerate(('#1c5f7c', '#164c68', '#103a54', '#0b2a40')))
def mata29_(y0=330):
    r = random.Random(5); s = ''
    for c, a, z in (('#2c7a5c', 200, 46), ('#1c5f48', 150, 62), ('#114636', 96, 78)):
        for x in range(-400, 1720, int(z * 1.25)): h = a + r.randint(-30, 40); s += f'<rect x="{x-6}" y="{y0-h}" width="12" height="{h}" fill="#0c2e2a"/>' + C(x, y0 - h, z, c) + C(x - z * .7, y0 - h + 26, z * .72, c) + C(x + z * .7, y0 - h + 26, z * .72, c)
    return s + f'<rect x="-420" y="{y0-34}" width="2160" height="44" fill="#114636"/><rect x="-420" y="{y0+6}" width="2160" height="700" fill="#0b4456"/>' + ''.join(L(f'M{x} {y} h{w}', '#4fb0bd', 4, 'opacity=".45"') for x, y, w in ((r.randint(-380, 1600), r.randint(y0 + 26, y0 + 380), r.randint(40, 170)) for _ in range(70)))
def pt29_(x, y, r=11): return C(x, y, r + 3, '#37425c') + C(x, y, r, '#e4ecf8') + C(x - r * .3, y - r * .35, r * .34, '#fff')
def gota29_(): return P('M0 -186 C34 -110 96 -56 96 14 A96 96 0 0 1 -96 14 C-96 -56 -34 -110 0 -186Z', '#c3cddb', 'stroke="#0b1c28" stroke-width="9"') + P('M0 -186 C34 -110 96 -56 96 14 A96 96 0 0 1 20 107 C70 60 60 -30 0 -186Z', '#8794ac') + '<ellipse cx="-46" cy="-34" rx="14" ry="34" fill="#fff" transform="rotate(20 -46 -34)"/>' + ''.join(f'<ellipse cx="{d*32}" cy="14" rx="19" ry="23" fill="#fff"/>' + C(d * 32 + 6, 17, 11, '#0a1420') + L(f'M{d*12} -8 L{d*54} -24', '#0a1420', 10) for d in (-1, 1)) + L('M-26 54 Q8 78 34 48', '#0a1420', 8)
def tucu29_(): return P('M-176 0 L-272 -84 L-248 0 L-272 84Z', '#e9813c') + P('M-120 -66 L-62 -122 L30 -130 L92 -80Z', '#8f8436') + P('M-104 66 L-40 122 L10 74Z', '#e2703a') + P('M218 8 Q170 -62 92 -86 Q0 -100 -106 -70 L-190 -20 V24 L-106 70 Q0 94 100 78 Q176 56 210 28 L164 12Z', '#dcc64a', 'stroke="#0b1c28" stroke-width="8"') + ''.join(P(f'M{x-16} -88 h32 l-10 118 h-14Z', '#4a5636') for x in (-86, 0, 80)) + C(-204, 0, 22, '#f6d060') + C(-204, 0, 14, '#0a1420') + C(140, -26, 21, '#e0483e') + C(142, -26, 12, '#0a1420') + ''.join(pt29_(x, y) for x, y in ((-60, 20), (-34, -10), (-14, 34), (10, 6), (34, 40), (46, -8), (70, 22), (-88, -6), (-44, 50), (4, -34), (28, -42), (-64, -34), (92, 48)))

def lira31_():
    """lira dourada com a constelação da Lira acesa (centro em 0,0; altura ~400)"""
    st = lambda x, y, r, c: C(x, y, r * 1.9, c, 'opacity=".28"') + P('M' + ' L'.join(f'{x + (r if j % 2 == 0 else r * .44) * math.sin(j * math.pi / 5):.1f} {y - (r if j % 2 == 0 else r * .44) * math.cos(j * math.pi / 5):.1f}' for j in range(10)) + 'Z', c) + C(x, y, r * .28, '#fff')
    pt = [(28, -178), (22, -70), (-78, -34), (-124, 172), (-32, 140), (102, -134)]; cs = ('#ee4248', '#40c4e0', '#ffce40', '#ff7a30', '#54c878', '#beb8f0')
    return P('M-150 230 H150 V-230 H-150Z', 'none') + ''.join(L(f'M{d * 46} 172 C{d * 100} 110 {d * 138} 20 {d * 122} -60 C{d * 112} -120 {d * 84} -150 {d * 112} -196', '#e8b23e', 23) + C(d * 114, -204, 19, '#e8b23e') for d in (-1, 1)) + ''.join(L(f'M{x} -122 L{x * .6:.0f} 164', '#fff0c8', 4) for x in (-50, -30, -10, 10, 30, 50)) + '<rect x="-124" y="-140" width="248" height="24" rx="10" fill="#f2c860"/><ellipse cx="0" cy="192" rx="84" ry="38" fill="#a87a20"/><ellipse cx="0" cy="180" rx="78" ry="31" fill="#e8b23e"/>' + ''.join(L(f'M{pt[a][0]} {pt[a][1]} L{pt[b][0]} {pt[b][1]}', '#a8c0ff', 6) for a, b in ((0, 5), (1, 5), (0, 1), (1, 2), (2, 3), (3, 4), (4, 1))) + ''.join(st(x, y, 25, c) for (x, y), c in zip(pt, cs))
def noite31_(y0=0):
    r = random.Random(31); return ''.join(C(r.randint(-400, 1700), r.randint(-560 if y0 else 0, 470), round(r.uniform(1, 3), 1), '#dfe8ff', f'opacity="{r.uniform(.4, 1):.2f}"') for _ in range(260 if y0 else 170)) + P('M-420 560 Q-100 420 240 500 T820 470 T1300 440 T1720 500 V1000 H-420Z', '#3a2c66') + P('M-420 640 Q0 540 420 600 T1100 560 T1720 620 V1000 H-420Z', '#231c4a') + ''.join(C(x, y, 34, '#1c2c48') + C(x - 26, y + 14, 26, '#1c2c48') + C(x + 26, y + 14, 26, '#1c2c48') + L(f'M{x} {y + 20}V{y + 70}', '#141a34', 9) for x, y in ((330, 540), (420, 556), (700, 530), (1180, 510), (1250, 530)))
luav31 = C(0, 0, 118, '#f6f0dc', 'opacity=".12"') + C(0, 0, 90, '#f6f0dc', 'opacity=".18"') + C(0, 0, 66, '#f6f0dc') + C(-24, -20, 13, '#d9d4d2') + C(22, 12, 16, '#d9d4d2') + C(2, 38, 8, '#d9d4d2') + C(28, -34, 8, '#d9d4d2')
# A canção do africano: parede de taipa à noite, braseiro, homem que canta e mãe com o filho no colo
def _fogo32(k=1.0): return G(P('M-62 0 Q-78 -50 -44 -86 Q-40 -60 -26 -66 Q-34 -130 8 -178 Q6 -128 32 -100 Q40 -116 38 -132 Q80 -80 62 -20 Q58 0 44 6 H-46Z', '#ee4248') + P('M-42 2 Q-54 -40 -26 -64 Q-20 -48 -10 -56 Q-12 -96 10 -124 Q12 -88 32 -66 Q52 -36 38 2Z', '#ff7a30') + P('M-22 2 Q-28 -26 -8 -46 Q0 -56 4 -72 Q24 -40 20 2Z', '#ffce40'), 0, 0, k)
def brasa32_(): return '<ellipse cx="0" cy="0" rx="122" ry="26" fill="#6e3e2c"/><ellipse cx="0" cy="0" rx="104" ry="18" fill="#2c1a1c"/>' + _fogo32() + ''.join(f'<ellipse cx="{x}" cy="{2 + (i % 2) * 6}" rx="20" ry="12" fill="{c}"/>' for i, (x, c) in enumerate(((-74, '#ff8c3c'), (-42, '#e64a24'), (-8, '#ffb04a'), (28, '#e64a24'), (64, '#ff8c3c')))) + P('M-122 0 A122 26 0 0 0 122 0 L74 62 H-74Z', '#965434') + L('M-122 0 A122 26 0 0 0 122 0', '#c4764e', 7) + L('M-70 50 L-88 92M70 50 L88 92', '#6a3c2a', 15)
def homem32_():
    cab = ''.join(C(round(66 * math.cos(math.radians(a))), round(-22 + 62 * math.sin(math.radians(a))), 24, '#1a1316') for a in range(172, 369, 15)); sk = '#7a4e34'
    olho = ''.join(L(f'M{e * 28 - 14} -2 Q{e * 28} 10 {e * 28 + 14} -2', '#0a141e', 6) + L(f'M{e * 28 - 15} {-28 - (6 if e > 0 else -2)} L{e * 28 + 15} {-28 - (6 if e < 0 else -2)}', '#1a1316', 7) + P(f'M{e * 32} 12 q-7 16 0 20 q7 -4 0 -20Z', '#aad6f0') for e in (-1, 1))
    return P('M-120 210 Q-118 100 -46 86 H46 Q118 100 120 210Z', '#e2d0ac') + P('M-28 86 H28 L4 150Z', sk) + f'<rect x="-22" y="52" width="44" height="50" rx="14" fill="#694530"/>' + cab + f'<ellipse cx="0" cy="0" rx="68" ry="76" fill="{sk}"/>' + P('M-68 -14 A68 64 0 0 1 68 -14 Q40 -42 0 -46 Q-40 -42 -68 -14Z', '#1a1316') + olho + '<ellipse cx="2" cy="42" rx="17" ry="13" fill="#601c24"/>' + L('M4 6 Q14 22 0 24', '#58361f', 5)
def mae32_():
    sk = '#5c3a28'; o = ''.join(f'<ellipse cx="{e * 27 - 8}" cy="4" rx="13" ry="9" fill="#eeeae6"/>' + C(e * 27 - 12, 6, 7, '#0a141e') + L(f'M{e * 27 - 24} -18 L{e * 27 + 8} -22', '#1a1316', 6) for e in (-1, 1))
    return P('M-126 220 Q-118 98 -44 84 H44 Q118 98 126 220Z', '#5c7e96') + f'<rect x="-20" y="50" width="40" height="48" rx="13" fill="#4c3022"/><ellipse cx="0" cy="0" rx="64" ry="73" fill="{sk}"/>' + P('M-72 -10 A72 74 0 0 1 72 -10 L46 -36 H-46Z', '#f0d6a0') + '<ellipse cx="64" cy="-56" rx="28" ry="18" fill="#f0d6a0" transform="rotate(-24 64 -56)"/>' + L('M-60 -34 Q0 -74 60 -34M-46 -54 Q0 -84 46 -54', '#d28c5c', 5) + o + L('M-18 42 Q-4 38 10 42', '#7c3c3c', 6) + '<ellipse cx="26" cy="168" rx="104" ry="46" fill="#f0e2c4" transform="rotate(8 26 168)"/>' + C(-66, 146, 42, '#f0e2c4') + C(-66, 148, 32, '#7a4e34') + P('M-94 138 A30 30 0 0 1 -38 138 Q-66 128 -94 138Z', '#1c1416') + L('M-84 150 q6 6 12 0M-60 150 q6 6 12 0', '#0a141e', 4) + L('M112 150 Q90 206 6 196', '#5c7e96', 40) + C(0, 196, 19, sk)
def noite32_(w=0):
    r = random.Random(9); return ''.join(f'<ellipse cx="{r.randint(-300, 1600)}" cy="{r.randint(0, 700)}" rx="{r.randint(30, 90)}" ry="{r.randint(12, 34)}" fill="{r.choice(["#5a3426", "#3a2024", "#6a3e2a"])}" opacity=".4"/>' for _ in range(110)) + G('<rect x="-90" y="-120" width="180" height="240" rx="6" fill="#5e3a28"/><rect x="-72" y="-102" width="144" height="204" fill="#141a48"/>' + C(20, -40, 30, '#f2ecd2') + C(34, -48, 26, '#141a48') + ''.join(C(x, y, 3, '#fff') for x, y in ((-50, -70), (-30, 10), (40, 40), (-54, 60), (10, 76), (56, -84))), 1160 if not w else 200, 170 if not w else -60)

def arv33_(cp='#3e8a54', tr='#96603c'):
    """árvore com rosto triste (base em y=230)"""
    cl = '#58a56c'; o = ''.join(f'<ellipse cx="{e*25}" cy="78" rx="17" ry="20" fill="#fff"/>' + C(e * 25, 84, 10, '#071420') + L(f'M{e*12} {44} L{e*44} {56}', '#3a2114', 8) for e in (-1, 1))
    ga = ''.join(L(f'M{e*36} 26 L{e*104} 14 L{e*150} -14', tr, 22) + C(e * 158, -24, 25, cp) + C(e * 140, -6, 20, cl) for e in (-1, 1))
    co = ''.join(C(x, y, r + 9, '#071420') for x, y, r in ((-108, -56, 72), (108, -54, 72), (-60, -122, 84), (64, -126, 86), (0, -164, 88), (0, -70, 86)))
    cc = ''.join(C(x, y, r, c) for x, y, r, c in ((-108, -56, 72, cp), (108, -54, 72, cl), (-60, -122, 84, cp), (64, -126, 86, cl), (0, -164, 88, cl), (0, -70, 86, cp)))
    r = random.Random(3); pt = ''.join(C(r.randint(-130, 130), r.randint(-220, -20), r.randint(5, 10), '#8ccb8e') for _ in range(18))
    return P('M-96 236 L-50 190 L-42 -20 H42 L50 190 L96 236Z', tr, 'stroke="#071420" stroke-width="8"') + P('M14 190 L16 -10 H42 L50 190 L96 236 H30Z', '#6e4228') + ga + co + cc + pt + o + L('M-20 132 Q0 112 20 132', '#3a2114', 8) + P('M-28 104 q-9 20 0 26 q9 -6 0 -26Z', '#96d6f0')
def serra33_(): return P('M-250 -22 H-30 V26 H-250 L-276 2Z', '#ccd6e0', 'stroke="#071420" stroke-width="6"') + ''.join(P(f'M{x} {y} l12 {-14 if y < 0 else 14} l12 {14 if y < 0 else -14}Z', '#8a96a6') for x in range(-250, -40, 28) for y in (-24, 28)) + '<rect x="-46" y="-58" width="170" height="106" rx="16" fill="#e86828" stroke="#071420" stroke-width="7"/><rect x="-14" y="-36" width="84" height="48" rx="8" fill="#3a3c48"/>' + L('M-54 22 L-60 -98 L18 -110 L50 -58', '#071420', 18) + L('M122 -40 H190 V38 H122', '#071420', 20)
toco33 = P('M-66 8 L-46 -20 V-70 H46 V-20 L66 8Z', '#6e4630') + '<ellipse cx="0" cy="-70" rx="46" ry="17" fill="#ce9660"/><ellipse cx="0" cy="-70" rx="28" ry="10" fill="#e4b884"/><ellipse cx="0" cy="-70" rx="12" ry="4" fill="#ce9660"/>'
def clar33_(y=430): return C(300, 110, 62, '#ffe0a0') + mata33_(y) + f'<rect x="-420" y="{y}" width="2160" height="800" fill="#7a4a34"/>' + ''.join(G(toco33, x, y + d, k) for x, d, k in ((280, 46, .5), (420, 100, .7), (700, 50, .5), (640, 160, .9), (880, 90, .6), (1010, 40, .45), (1190, 110, .7), (60, 60, .5), (1320, 60, .6), (-120, 90, .7)))
def mata33_(y): return ''.join(f'<rect x="{x-5}" y="{y-96}" width="10" height="98" fill="#3a2a2a"/>' + C(x, y - 104, 40, '#2f6a50') for x in range(900, 1720, 52))

# ---------- A Queda (PAS 2): circo, corda bamba e marionete, desenhos nossos ----------
def tenda34_(v=0):
    n = 16; s = ''.join(P(f'M640 -140 L{-460+k*138} 300 L{-460+(k+1)*138} 300Z', ('#a01c38', '#e8ccA6')[k % 2]) for k in range(n)); s += ''.join(P(f'M{-460+k*138} 298 q69 74 138 0Z', ('#8a1630', '#d8b98e')[k % 2]) + C(-391+k*138, 336, 7, '#F9D23C') for k in range(n))
    s += ''.join(f'<rect x="{-460+k*138}" y="330" width="138" height="{260 if not v else 700}" fill="{("#4a1030", "#5a2038")[k % 2]}" opacity=".9"/>' for k in range(n)) if 0 else ''
    pes = ''.join(C(-420 + 52 * i + (26 if j % 2 else 0), 420 + 52 * j, 19, ('#3c1838', '#4a2146', '#331432')[(i + j) % 3]) + f'<rect x="{-446 + 52 * i + (26 if j % 2 else 0)}" y="{440 + 52 * j}" width="52" height="60" rx="18" fill="{("#3c1838", "#4a2146", "#331432")[(i + j) % 3]}"/>' for j in range(5 if not v else 8) for i in range(42))
    luz = P('M300 -40 L380 -40 L640 760 L100 760Z', '#ffe9a8', 'opacity=".20"') + P('M960 -40 L1030 -40 L1190 760 L760 760Z', '#ffe9a8', 'opacity=".14"')
    return pes + s + luz
def mestre34_():
    """mestre de cerimônias mascarado, original (centro no peito)"""
    s = L('M-22 150 L-30 236', '#efe4cf', 34) + L('M22 150 L40 232', '#efe4cf', 34) + L('M-30 200 L-34 244', '#1c121e', 36) + L('M38 196 L44 240', '#1c121e', 36)
    s += P('M-58 120 L-92 208 L-34 166 L0 128 L34 166 L92 208 L58 120Z', '#6a1028') + P('M-62 -22 Q0 -46 62 -22 L52 134 H-52Z', '#a01c38') + P('M-20 -34 H20 L6 100 H-6Z', '#fff') + P('M-20 -34 L-46 -20 L-8 100Z', '#F9D23C') + P('M20 -34 L46 -20 L8 100Z', '#F9D23C') + P('M-22 -26 L0 -14 L22 -26 V0 L0 -14 L-22 0Z', '#1c121e')
    s += L('M56 -8 L112 -36 L128 -96', '#a01c38', 32) + C(128, -106, 17, '#fff') + L('M-56 -8 L-116 -30 L-150 -84', '#a01c38', 32) + C(-152, -92, 17, '#fff') + ''.join(C(x, 112, 6, '#F9D23C') for x in (-26, 26))
    s += '<ellipse cx="0" cy="-98" rx="52" ry="60" fill="#fbf4e6"/>' + ''.join(P(f'M{e*20-13} -104 L{e*20} -128 L{e*20+13} -104 L{e*20} -70Z', '#a01c38') + C(e*20, -102, 8, '#14101c') for e in (-1, 1)) + P('M-26 -72 Q0 -36 26 -72Z', '#7c1428') + L('M-26 -72H26', '#fff', 6)
    return s + '<rect x="-78" y="-150" width="156" height="15" rx="7" fill="#1c121e"/>' + P('M-48 -146 L-56 -246 H56 L48 -146Z', '#1c121e') + P('M-49 -148 L-51 -174 H51 L49 -148Z', '#F9D23C')
def bobo34_():
    """marionete em preto e branco, original"""
    fio = ''.join(L(d, '#ffe296', 4) for d in ('M-96 -262 L-104 -40', 'M96 -262 L104 -78', 'M-34 -262 L-28 -128', 'M34 -262 L28 -128')); cz = L('M-118 -262H118', '#9a6238', 16) + L('M0 -300V-226', '#b87a48', 14)
    s = L('M-18 104 L-46 158 L-22 212', '#1e1a28', 28) + L('M18 104 L50 150 L38 206', '#f2f0f4', 28) + '<ellipse cx="-14" cy="220" rx="24" ry="10" fill="#1e1a28"/><ellipse cx="48" cy="214" rx="24" ry="10" fill="#f2f0f4"/>' + L('M-42 -8 L-92 20 L-104 -32', '#1e1a28', 25) + C(-104, -42, 14, '#fff') + L('M42 -8 L94 -12 L104 -66', '#f2f0f4', 25) + C(104, -76, 14, '#fff')
    s += P('M0 -30 L-46 -20 L-38 110 H0Z', '#1e1a28') + P('M0 -30 L46 -20 L38 110 H0Z', '#f2f0f4') + ''.join(P(f'M{x} {y-16} l11 16 l-11 16 l-11 -16Z', c) for x, y, c in ((-19, 16, '#f2f0f4'), (-19, 62, '#f2f0f4'), (19, 16, '#1e1a28'), (19, 62, '#1e1a28')))
    s += P('M-60 -22 L-44 4 L-28 -16 L-12 8 L4 -16 L20 8 L34 -16 L48 4 L60 -22 Q0 -44 -60 -22Z', '#dcd8e4') + P('M0 -128 L-46 -88 L-100 -106 L-78 -152 L-26 -160Z', '#1e1a28') + P('M0 -128 L46 -88 L100 -106 L78 -152 L26 -160Z', '#f2f0f4') + C(-102, -100, 12, '#F9D23C') + C(102, -100, 12, '#F9D23C')
    s += '<ellipse cx="0" cy="-80" rx="45" ry="50" fill="#fbf9f7"/>' + C(-17, -82, 7, '#14101c') + C(17, -82, 7, '#14101c') + L('M-28 -100 L-10 -106 M28 -100 L10 -106', '#14101c', 5) + L('M-16 -46 Q0 -60 16 -46', '#14101c', 5) + P('M-21 -74 l6 14 l-6 14 l-6 -14Z', '#14101c')
    return fio + cz + s
def cel34_(): return '<rect x="-46" y="-78" width="92" height="156" rx="16" fill="#e6e8f2"/><rect x="-39" y="-70" width="78" height="140" rx="10" fill="#1a1430"/>' + ''.join(f'<rect x="-32" y="{-58+34*k}" width="64" height="25" rx="8" fill="#fff"/>' + C(-20, -45 + 34 * k, 8, c) + C(26, -56 + 34 * k, 9, '#ee4248') for k, c in enumerate(('#ffce40', '#fa82a0', '#40c4e0', '#cea0fa')))
# ---------- Memórias póstumas de Brás Cubas (PAS 2) ----------
def borb35_(c='#1b1524', b='#F9D23C'): return ''.join(P(f'M{e*5} -8 L{e*40} -56 L{e*84} -58 L{e*88} -26 L{e*58} 2 L{e*6} 6Z', c) + P(f'M{e*5} 4 L{e*56} 8 L{e*62} 40 L{e*38} 60 L{e*8} 26Z', c) + C(e * 66, -40, 8, b) + C(e * 44, 34, 7, b) + L(f'M{e*2} -26 L{e*20} -60', c, 4) for e in (-1, 1)) + '<ellipse rx="7" ry="32" fill="#0c0814"/>'
def caix35_():
    p = 'M-96 -230 H96 L146 -110 L104 230 H-104 L-146 -110Z'
    return P(p, '#3c1f1a', 'stroke="#3c1f1a" stroke-width="26" stroke-linejoin="round"') + P(p, '#7a2238') + ''.join(L(f'M{x} -216 V222', '#92304a', 6) for x in (-70, -35, 0, 35, 70))
def bras35_():
    """o defunto autor: cartola, bigodes grisalhos e sorriso torto (desenho nosso)"""
    sk, hc = '#ced8d6', '#a8acb8'
    return P('M-150 230 Q-150 70 -70 56 H70 Q150 70 150 230Z', '#2c2842') + P('M-34 54 H34 L16 190 H-16Z', '#fff') + ''.join(P(f'M{e*36} 52 L{e*74} 64 L{e*30} 200 L{e*6} 170Z', '#201c32') + P(f'M0 78 L{e*36} 60 V98Z', '#b02a48') for e in (-1, 1)) + C(-92, 112, 15, '#fff') + C(-92, 112, 6, '#F9D23C') + '<rect x="-24" y="20" width="48" height="44" rx="12" fill="#a9b6b4"/>' + f'<ellipse cx="0" cy="-30" rx="78" ry="86" fill="{sk}"/>' + ''.join(f'<ellipse cx="{e*74}" cy="-16" rx="17" ry="42" fill="{hc}"/>' + f'<ellipse cx="{e*30}" cy="-34" rx="17" ry="15" fill="#fff"/>' + C(e * 30 + 5, -32, 8, '#0a141e') + P(f'M0 0 Q{e*26} -6 {e*56} -18 Q{e*40} 16 0 10Z', hc) for e in (-1, 1)) + L('M-50 -60 H-14', '#787c8a', 9) + L('M12 -72 Q34 -84 52 -68', '#787c8a', 9) + L('M-46 -44 H-14', '#a9b6b4', 9) + L('M4 -26 L14 -8 L0 -6', '#a9b6b4', 6) + L('M-18 26 Q10 34 32 16', '#0a141e', 6) + '<ellipse cx="0" cy="-96" rx="122" ry="20" fill="#18141f"/>' + P('M-74 -98 L-82 -238 H82 L74 -98Z', '#26203a') + '<ellipse cx="0" cy="-238" rx="82" ry="14" fill="#3a3354"/>' + P('M-75 -104 L-77 -138 H77 L75 -104Z', '#b02a48')
def lap35_(l='1869'): return '<rect x="-96" y="-250" width="192" height="250" rx="86" fill="#9696ac"/><rect x="-96" y="-120" width="192" height="120" fill="#9696ac"/><rect x="-118" y="-24" width="236" height="34" rx="6" fill="#74748c"/>' + L('M0 -214V-150M-24 -192H24', '#5c5c76', 12) + f'<text x="0" y="-76" text-anchor="middle" font-family="Anton" font-size="54" fill="#281c28">{l}</text>'
def noite35_(y=430): return estrelas(120, '#e8dcff') + C(1010, 130, 116, '#f6eed4', 'opacity=".16"') + C(1010, 130, 84, '#f6eed4') + P(f'M-400 {y} L200 {y-70} L520 {y-20} L700 {y-130} L960 {y-30} L1700 {y-60} V760 H-400Z', '#3a2a5c') + P(f'M-400 {y+20} H1700 V760 H-400Z', '#1c2a38')
# ---------- A Cartomante (PAS 2): cartomante, baralho, bilhete e casa ----------
def cart36_(num='', des='', verso=False):
    """carta de baralho (centro em 0,0; 150 x 220)"""
    if verso: return '<rect x="-75" y="-110" width="150" height="220" rx="14" fill="#6e183a" stroke="#faf0d8" stroke-width="7"/><rect x="-58" y="-93" width="116" height="186" rx="8" fill="none" stroke="#ecbe5c" stroke-width="4"/>' + ''.join(P(f'M{x} {y-20} L{x+18} {y} L{x} {y+20} L{x-18} {y}Z', 'none', 'stroke="#ecbe5c" stroke-width="4"') for x in (-28, 28) for y in (-56, 0, 56))
    return '<rect x="-75" y="-110" width="150" height="220" rx="14" fill="#faf0d8" stroke="#6e183a" stroke-width="7"/>' + f'<text x="0" y="-62" text-anchor="middle" font-family="Anton" font-size="36" fill="#6e183a">{num}</text>' + des
def olho36_(): return P('M-54 8 Q0 -48 54 8 Q0 60 -54 8Z', '#fff', 'stroke="#125456" stroke-width="7"') + C(0, 7, 23, '#1c8076') + C(0, 7, 10, '#0a141e') + C(6, 0, 4, '#fff') + ''.join(L(f'M{x*.8:.0f} {-32 - (1-abs(x)/50)*12:.0f} L{x} {-50 - (1-abs(x)/50)*14:.0f}', '#ecbe5c', 6) for x in (-44, -15, 15, 44))
def cartom36_():
    """a cartomante, com xale e colar (centro no peito; desenho nosso)"""
    sk, hc = '#cea078', '#1c141e'
    s = P('M-74 -40 Q-92 20 -78 62 H78 Q92 20 74 -40Z', hc) + P('M-150 230 Q-150 70 -70 48 H70 Q150 70 150 230Z', '#681f40') + P('M-104 70 Q0 30 104 70 L70 130 L0 190 L-70 130Z', '#1c8076') + ''.join(L(f'M{x} {150 - abs(x)*.55:.0f} v20', '#ecbe5c', 5) for x in (-60, -40, -20, 0, 20, 40, 60))
    s += '<rect x="-22" y="14" width="44" height="44" rx="12" fill="#b08660"/>' + ''.join(C(round(46 * math.cos(a)), round(54 + 26 * math.sin(a)), 8, '#ecbe5c') for a in (.2, .65, 1.1, 1.57, 2.04, 2.5, 2.94)) + f'<ellipse cx="0" cy="-40" rx="70" ry="80" fill="{sk}"/>' + P('M-72 -30 Q-78 -126 0 -128 Q78 -126 72 -30 Q54 -86 0 -94 Q-54 -86 -72 -30Z', hc) + P('M-72 -92 Q0 -146 72 -92 L70 -76 Q0 -122 -70 -76Z', '#b02a48')
    s += ''.join(f'<ellipse cx="{e*28}" cy="-38" rx="17" ry="12" fill="#fff"/>' + C(e * 28 + 5, -37, 8, '#0a141e') + L(f'M{e*28-20} {-60 - (e<0)*0} Q{e*28} {-76 if e > 0 else -70} {e*28+20} {-60}', hc, 7) + C(e * 72, 2, 11, 'none', 'stroke="#ecbe5c" stroke-width="6"') for e in (-1, 1)) + L('M2 -28 L10 -8 L-2 -5', '#a07850', 6) + L('M-18 16 Q6 24 28 8', '#7a2430', 7)
    return s
def bilh36_(): return '<rect x="-96" y="-60" width="192" height="120" rx="6" fill="#faf0d8" stroke="#d8c090" stroke-width="5"/><text x="0" y="-4" text-anchor="middle" font-family="Poppins" font-style="italic" font-weight="600" font-size="28" fill="#281c28">Vem já, já...</text>' + L('M10 36 q8 -12 16 0 t16 0 t16 0', '#b02a48', 5)
def sala36_(y=430):
    v = lambda x: '<rect x="%d" y="%d" width="34" height="110" rx="6" fill="#f6ead0"/>' % (x - 17, y - 90) + C(x, y - 128, 60, '#ffce40', 'opacity=".22"') + P(f'M{x} {y-160} Q{x+22} {y-120} {x} {y-100} Q{x-22} {y-120} {x} {y-160}Z', '#ff9a30') + P(f'M{x} {y-138} Q{x+10} {y-116} {x} {y-104} Q{x-10} {y-116} {x} {y-138}Z', '#fff0a0')
    return estrelas(70, '#ecbe5c') + P(f'M-400 {y+10} Q440 {y-110} 1700 {y+10} V760 H-400Z', '#125456') + L(f'M-400 {y+10} Q440 {y-110} 1700 {y+10}', '#ecbe5c', 5) + v(1210) + v(262)
# ---------- O caso da vara (PAS 2): renda, vara, Lucrécia, Damião e bilros ----------
def renda37_(c='#faf2de', n=16, w=5):
    """rosácea de renda (raio 200)"""
    o = C(0, 0, 20, 'none', f'stroke="{c}" stroke-width="{w}"')
    for i in range(n): o += G(L('M0 -20 V-124 M0 -40 Q-22 -80 0 -124 Q22 -80 0 -40', c, w) + C(0, -142, 24, 'none', f'stroke="{c}" stroke-width="{w}"') + L('M-34 -166 Q-30 -204 0 -204 Q30 -204 34 -166', c, w + 1) + C(0, -212, 5, c) + C(-20, -206, 5, c) + C(20, -206, 5, c), 0, 0, 1, 360 / n * i)
    return o
def vara37_(): return L('M-330 14 Q-180 -14 -40 8 T330 -10', '#4a2a18', 30) + L('M-330 14 Q-180 -14 -40 8 T330 -10', '#b87a42', 20) + ''.join(C(x, y, 11, '#d89c62') for x, y in ((-190, -4), (-10, 8), (190, 8)))
def rosto37_(e, sk, hc): return ''.join(C(x, -34, 13, '#fff') + C(x + 3, -32, 7, '#0a141e') + L(f'M{x-15} {-60 if x < 0 else -70} L{x+15} {-70 if x < 0 else -60}', hc, 7) for x in (-24, 26)) + L('M2 -24 L9 -6 L-1 -4', e, 5)
def lucr37_():
    """Lucrécia, busto (centro no peito; desenho nosso)"""
    sk, hc = '#70482f', '#1a1416'
    return P('M-120 190 Q-120 72 -56 56 H56 Q120 72 120 190Z', '#ded0ac') + P('M-28 54 H28 L0 92Z', sk) + f'<rect x="-18" y="18" width="36" height="46" rx="10" fill="#573723"/>' + ''.join(C(round(66 * math.cos(a)), round(-44 + 62 * math.sin(a)), 26, hc) for a in [math.pi * (.92 + .13 * k) for k in range(10)]) + f'<ellipse cx="0" cy="-32" rx="64" ry="68" fill="{sk}"/>' + P('M-62 -44 Q-54 -98 0 -100 Q54 -98 62 -44 Q30 -72 0 -72 Q-30 -72 -62 -44Z', hc) + rosto37_('#4a2e1e', sk, hc) + L('M-14 16 Q2 4 18 16', '#2a1410', 7)
def dami37_():
    """Damião de batina, busto"""
    sk, hc = '#eabc96', '#4e3026'
    return P('M-130 200 Q-130 72 -60 54 H60 Q130 72 130 200Z', '#2c283c') + L('M0 74V200', '#1c1828', 6) + ''.join(C(0, y, 6, '#6a6484') for y in (100, 132, 164)) + f'<rect x="-18" y="18" width="36" height="46" rx="10" fill="#c99a76"/>' + P('M-40 52 L0 62 L40 52 L30 82 L0 70 L-30 82Z', '#fff') + f'<ellipse cx="0" cy="-32" rx="62" ry="70" fill="{sk}"/>' + P('M-64 -30 Q-74 -112 0 -114 Q74 -112 64 -30 Q52 -66 10 -78 Q-40 -66 -64 -30Z', hc) + rosto37_('#c0906c', sk, hc) + '<ellipse cx="2" cy="16" rx="11" ry="13" fill="#7a2430"/>'
# A quadrilha de Jacob Patacho (PAS 2)
def mata38_(y=430, c='#0f3a44', n=9):
    return ''.join(C(140 * k + 30, y - 40 * (k % 2), 96 + 14 * (k % 3), c) + f'<rect x="{140*k+18}" y="{y}" width="24" height="260" fill="{c}"/>' for k in range(n))
def casa38_():
    j = lambda x: f'<rect x="{x}" y="-104" width="58" height="52" fill="#4a2f2c"/><rect x="{x+6}" y="-98" width="46" height="40" fill="#ffc457"/>' + L(f'M{x+29} -98V-58', '#4a2f2c', 6)
    return ''.join(f'<rect x="{x}" y="-10" width="14" height="44" fill="#4a2f2c"/>' for x in (-160, -84, 70, 146)) + P('M-172 -12V-140H172V-12Z', '#9a6a4a') + ''.join(L(f'M{x} -138V-14', '#7d5239', 4) for x in range(-150, 170, 34)) + j(-140) + j(82) + '<rect x="-36" y="-112" width="72" height="100" fill="#4a2f2c"/><rect x="-28" y="-104" width="56" height="92" fill="#ffc457"/>' + P('M-226 -122 L-134 -246 H134 L226 -122Z', '#b98a48') + ''.join(L(f'M{-214+27*k} -124 L{-128+16*k} -244', '#8d6430' if k % 2 else '#d3a65c', 5) for k in range(17))
def canoa38_():
    return P('M-190 -12 Q0 34 190 -16 Q150 50 90 52 H-90 Q-150 50 -190 -12Z', '#7d4d33') + L('M-190 -12 Q0 34 190 -16', '#c08a5c', 6) + P('M-74 14 V-8 A74 62 0 0 1 74 -8 V14Z', '#c99a56') + P('M-38 16 V0 A38 34 0 0 1 38 0 V16Z', '#241820') + ''.join(L(f'M{x} -58V-40', '#8d6430', 4) for x in (-30, 0, 30))
def vulto38_():
    return P('M-74 230 Q-86 40 -30 10 H30 Q86 40 74 230Z', '#0a0c1c') + C(0, -24, 44, '#0a0c1c') + P('M-108 -44 Q0 -74 108 -44 Q60 -28 0 -28 Q-60 -28 -108 -44Z', '#0a0c1c') + P('M-46 -50 Q-38 -106 0 -108 Q38 -106 46 -50Z', '#0a0c1c') + L('M-46 -54 Q0 -70 46 -54', '#c23a34', 9)
def cand38_():
    return C(44, -56, 88, '#ffb04a', 'opacity=".22"') + P('M-60 -18 H66 Q58 30 14 40 H-14 Q-50 30 -60 -18Z', '#c0703c') + '<ellipse cx="2" cy="-18" rx="60" ry="13" fill="#7a4022"/>' + L('M-60 -8 Q-96 -6 -84 18 Q-74 30 -52 20', '#c0703c', 11) + P('M50 -22 Q24 -56 52 -98 Q82 -56 62 -22Z', '#ff8a2e') + P('M52 -24 Q38 -50 54 -76 Q70 -50 60 -24Z', '#fff0a8')

def chapa39_():
    """chapa de raio X: rosto triste, costelas e coração partido"""
    b = '#bfeaff'; r = ''.join(L(f'M{e*6} {y} Q{e*62} {y+4} {e*(70 if k else 58)} {y+34}', b, 7) for k, y in enumerate((52, 78, 104, 130)) for e in (-1, 1))
    return '<rect x="-128" y="-176" width="256" height="352" rx="16" fill="#e4eef6"/><rect x="-114" y="-162" width="228" height="324" rx="8" fill="#0b2c5e"/>' + P('M-84 162 Q-88 60 -24 34 H24 Q88 60 84 162Z', '#2b6fb0') + '<rect x="-16" y="6" width="32" height="40" fill="#3f8ccc"/>' + P('M-72 20 Q-92 -128 0 -138 Q92 -128 72 20 Q56 34 50 -30 H-50 Q-56 34 -72 20Z', '#1d5594') + '<ellipse cx="0" cy="-56" rx="54" ry="64" fill="#6db8ea"/>' + P('M-54 -66 Q-40 -118 0 -116 Q40 -118 54 -66 Q20 -94 -54 -66Z', '#1d5594') + ''.join(C(x, -54, 12, '#fff') + C(x + 2, -50, 6, '#0b2c5e') for x in (-22, 22)) + L('M-36 -72 L-12 -82', '#0b2c5e', 6) + L('M36 -72 L12 -82', '#0b2c5e', 6) + L('M-18 -14 Q0 -30 18 -14', '#0b2c5e', 6) + P('M27 -40 q8 14 0 20 q-8 -6 0 -20Z', '#e8fbff') + r + L('M0 34 V160', b, 9) + P('M14 128 C-26 96 -14 62 14 80 C42 62 54 96 14 128Z', '#ff5d74', 'stroke="#fff" stroke-width="4"') + L('M14 80 l-7 14 12 8 -8 16', '#0b2c5e', 5)
def masc39_():
    """máscara sorridente na vareta"""
    return L('M44 70 L74 250', '#e8b83e', 13) + P('M-92 -20 Q-90 -112 0 -114 Q90 -112 92 -20 Q88 86 0 118 Q-88 86 -92 -20Z', '#fff1da', 'stroke="#e8b83e" stroke-width="9"') + ''.join(P(f'M{x-28} -24 Q{x} -56 {x+28} -24 Q{x} -8 {x-28} -24Z', '#2a1836') + L(f'M{x-30} -54 Q{x} -80 {x+30} -54', '#e8b83e', 8) + C(x * 1.36, 24, 15, '#f59a9a') for x in (-40, 40)) + L('M0 -14 L8 20 L-6 24', '#cdb594', 6) + P('M-44 42 Q0 58 44 42 Q30 92 0 92 Q-30 92 -44 42Z', '#c02a4a') + ''.join(C(x, -92 + abs(x) * .18, 7, c) for x, c in ((-44, '#e8424a'), (-22, '#4cc4e4'), (0, '#e8424a'), (22, '#4cc4e4'), (44, '#e8424a')))
def luz39_(): return ''.join(P(f'M{x} -20 H{x+80} L{x-260} 2000 H{x-420}Z', '#ffffff', 'opacity=".05"') for x in range(-200, 2000, 250))
# lua, reflexo e torre originais (Ismália)
def lua40_(): return ''.join(C(0, 0, r, '#faf3d8', f'opacity="{o}"') for r, o in ((190, .07), (164, .10), (140, .16))) + C(0, 0, 118, '#faf3d8') + ''.join(C(x, y, r, '#ddd2c0') for x, y, r in ((-46, -34, 24), (40, 26, 29), (6, 68, 15), (46, -56, 14), (-58, 44, 15)))
def refl40_(x, y, r): return ''.join(f'<rect x="{x - w + d:.0f}" y="{y + j * r / 5:.0f}" width="{2 * w:.0f}" height="{r / 7:.0f}" rx="{r / 14:.0f}" fill="#e6ecf4" opacity=".8"/>' for j, w, d in ((j, r * math.sqrt(max(.05, 1 - (j / 6) ** 2)), (6, -7, 3, -4, 8)[j % 5]) for j in range(-5, 6)))
def torre40_(): return P('M-150 40Q0 -50 150 40Z', '#1a3a4c') + P('M-62 10L-50 -330H50L62 10Z', '#6a629a') + P('M16 10L14 -330H50L62 10Z', '#4e4878') + '<rect x="-66" y="-352" width="132" height="28" rx="5" fill="#8a82ba"/>' + P('M-78 -350H78L0 -470Z', '#8a4cb4') + P('M14 -350H78L0 -470Z', '#6a3690') + C(0, -472, 8, '#F9D23C') + C(0, -262, 84, '#ffd68a', 'opacity=".22"') + '<rect x="-24" y="-302" width="48" height="76" rx="23" fill="#ffe08e" stroke="#33285a" stroke-width="7"/>' + L('M0 -302V-226M-24 -262H24', '#33285a', 5) + '<rect x="-20" y="-50" width="40" height="62" rx="19" fill="#4a2f38"/>'

# ---------- Judite (PAS 2): esquema nosso da composição (feito com tenebra.py) e paleta ----------
def quadro41_(): return f'<image href="data:image/jpeg;base64,{b64("judite_esquema.jpg")}" x="-150" y="-180" width="300" height="361" style="filter:drop-shadow(0 8px 10px rgba(0,0,0,.6))"/>'
def paleta41_(): return P('M-150 10 C-150 -80 -60 -104 10 -100 C110 -96 156 -40 150 10 C146 64 60 60 40 84 C20 108 -30 104 -70 92 C-130 74 -150 50 -150 10Z', '#ce9862', 'stroke="#92623c" stroke-width="7"') + ''.join(C(x, y, 25, c) for x, y, c in ((-96, -14, '#ee4248'), (-54, -56, '#40c4e0'), (8, -66, '#ffce40'), (70, -44, '#ff7a30'), (106, 4, '#54c878'), (-60, 50, '#beb8f0'))) + C(10, 40, 18, '#1e1214')
# ---------- O Pulso ----------
def corz42_():
    """coração com rosto e braços erguidos"""
    c = '#de2c42'; d = '#7c1428'
    return L('M-84 -6 Q-150 -40 -118 -136', d, 20) + L('M84 -6 Q150 -40 118 -136', d, 20) + C(-118, -142, 19, '#fff') + C(118, -142, 19, '#fff') + L('M-34 74 L-40 158', d, 20) + L('M34 74 L40 158', d, 20) + f'<ellipse cx="-34" cy="164" rx="32" ry="14" fill="#0a141e"/><ellipse cx="50" cy="164" rx="32" ry="14" fill="#0a141e"/>' + P('M0 108 C-150 6 -128 -100 -62 -100 C-24 -100 -6 -76 0 -56 C6 -76 24 -100 62 -100 C128 -100 150 6 0 108Z', c, 'stroke="#fff" stroke-width="7"') + L('M-86 -34 Q-82 -66 -52 -74', '#ffb4bc', 13) + C(-31, -20, 21, '#fff') + C(31, -20, 21, '#fff') + C(-27, -18, 11, '#0a141e') + C(35, -18, 11, '#0a141e') + L('M-52 -54 L-16 -44', '#0a141e', 8) + L('M52 -54 L16 -44', '#0a141e', 8) + P('M-28 20 Q0 28 28 20 Q22 58 0 58 Q-22 58 -28 20Z', '#5a0a1a')
def ecg42_(y, w=14, a=100, x0=-600, n=9, p=300): return L(f'M{x0} {y}' + ''.join(f' h{p*.38:.0f} l{p*.04:.0f} {a*.14:.0f} l{p*.05:.0f} {-a*1.14:.0f} l{p*.06:.0f} {a*1.42:.0f} l{p*.05:.0f} {-a*.42:.0f} h{p*.1:.0f} q{p*.08:.0f} {-a*.4:.0f} {p*.16:.0f} 0 h{p*.16:.0f}' for _ in range(n)), '#ff8296', w)
def etq42_(t, w, c='#fff'): return f'<g><rect x="{-w/2+6}" y="-26" width="{w}" height="66" fill="#2a0a18" opacity=".6"/><rect x="{-w/2}" y="-33" width="{w}" height="66" fill="{c}"/><rect x="{-w/2}" y="-33" width="9" height="66" fill="#0a141e" opacity=".4"/><text x="4" y="17" text-anchor="middle" font-family="Anton" font-size="46" fill="#0a141e">{t}</text></g>'
def ret42_(): return ''.join(C(x + 22 * (j % 2), y, round(1 + 12 * (j / 18) ** 1.4, 1), '#c22a56', 'opacity=".5"') for j, y in enumerate(range(20, 740, 40)) for x in range(-340, 1640, 44))

# ---------- Farinha (PAS 2): toalha xadrez, saco de farinha e macaxeira com chapéu ----------
xad43_ = lambda: ''.join(f'<rect x="{x}" y="0" width="80" height="2000" fill="#fff" opacity=".10" transform="translate(0 -600)"/>' for x in range(-400, 1700, 160)) + ''.join(f'<rect x="-500" y="{y}" width="2300" height="80" fill="#fff" opacity=".10"/>' for y in range(-640, 1400, 160))
def macax43_():
    return L('M-52 6 Q-96 20 -92 62', '#5a3422', 17) + L('M52 6 Q108 -10 104 -66', '#5a3422', 17) + C(-92, 66, 15, '#fef6e4') + C(104, -70, 15, '#fef6e4') + P('M-62 -96 Q-70 -148 0 -152 Q70 -148 62 -96 Q66 40 20 118 Q0 134 -20 118 Q-66 40 -62 -96Z', '#8c5838') + P('M20 -150 Q70 -146 62 -96 Q66 40 20 118 Q10 126 0 127 Q44 20 20 -150Z', '#744628') + L('M-44 62 L-22 68', '#5a3422', 5) + L('M6 84 L24 80', '#5a3422', 5) + P('M0 -98 C34 -98 50 -72 50 -42 C50 -8 30 14 0 14 C-30 14 -50 -8 -50 -42 C-50 -72 -34 -98 0 -98Z', '#fef6e4') + C(-19, -52, 10, '#0a141e') + C(21, -52, 10, '#0a141e') + C(-16, -56, 3.4, '#fff') + C(24, -56, 3.4, '#fff') + P('M-19 -28 Q1 4 21 -28Z', '#7a1822') + C(-35, -30, 8, '#f8b096') + C(36, -30, 8, '#f8b096') + P('M-118 -112 Q-60 -136 0 -134 Q60 -136 118 -112 Q60 -94 0 -94 Q-60 -94 -118 -112Z', '#d8ac62') + P('M-52 -118 Q-46 -176 -16 -184 L16 -184 Q46 -176 52 -118 Q0 -106 -52 -118Z', '#eec67a') + L('M-51 -124 Q0 -112 51 -124', '#a02f2a', 11)
def saco43_(): return P('M-96 0 L-118 -70 L-108 -170 L-40 -222 H40 L108 -170 L118 -70 L96 0Z', '#f4e6c8') + P('M30 0 L52 -100 L34 -222 H40 L108 -170 L118 -70 L96 0Z', '#dccaa2') + P('M-40 -222 L-74 -282 L-30 -268 L0 -294 L30 -268 L74 -282 L40 -222Z', '#fbf1dc') + L('M-44 -222 Q0 -212 44 -222', '#b03e30', 14) + '<text x="0" y="-84" text-anchor="middle" font-family="Anton" font-size="56" fill="#96302a">FARINHA</text>'

# ---------- Jack Soul Brasileiro (PAS 2): raios de cartaz, pandeiro com rosto e chapéu, disco de vinil e banana ----------
raios44_ = lambda: ''.join(f'<path d="M520 300 L{520 + 1900 * math.cos(a):.0f} {300 + 1900 * math.sin(a):.0f} L{520 + 1900 * math.cos(a + .131):.0f} {300 + 1900 * math.sin(a + .131):.0f}Z" fill="#ff5aa8" opacity=".26"/>' for a in [k * math.pi / 12 for k in range(24)])
def pand44_():
    cs = ('#F9D23C', '#ff8a48', '#54c878', '#ff6ea0', '#40c4e0', '#be96ff'); pl = ''
    for k in range(6): a = math.radians(-60 + 60 * k); x, y = 113 * math.cos(a), 113 * math.sin(a); pl += C(round(x), round(y), 20, '#5c321c') + C(round(x), round(y), 16, cs[k]) + C(round(x), round(y), 8, '#fff', 'opacity=".55"')
    return L('M-108 10 Q-158 40 -152 -6', '#46241e', 17) + L('M108 10 Q176 -10 172 -96', '#46241e', 17) + C(-152, -12, 18, '#fff') + C(172, -100, 18, '#fff') + C(0, 0, 128, '#ce8242') + C(0, 0, 128, 'none', 'stroke="#96562c" stroke-width="6"') + pl + C(0, 0, 97, '#96562c') + C(0, 0, 93, '#fcecd0') + C(-32, -14, 14, '#0a141e') + C(34, -14, 14, '#0a141e') + C(-27, -20, 5, '#fff') + C(39, -20, 5, '#fff') + P('M-30 18 Q2 72 34 18Z', '#821828') + C(-58, 16, 12, '#fab08c') + C(60, 16, 12, '#fab08c') + P('M-148 -88 Q-76 -118 0 -116 Q76 -118 148 -88 Q76 -64 0 -64 Q-76 -64 -148 -88Z', '#d8ac62') + P('M-66 -94 Q-58 -168 -20 -178 L20 -178 Q58 -168 66 -94 Q0 -78 -66 -94Z', '#eec67a') + L('M-64 -102 Q0 -86 64 -102', '#a02f2a', 13)
def vin44_(): return C(0, 0, 130, '#141420') + ''.join(C(0, 0, r, 'none', 'stroke="#3c3c50" stroke-width="3"') for r in (114, 98, 82, 68)) + C(0, 0, 48, '#ff6ea0') + C(0, 0, 9, '#fff') + L('M-88 -56 A104 104 0 0 1 -40 -96', '#8c8ca0', 6)
nota44_ = lambda c: L('M0 0 V-62 L44 -74 V-12', c, 9) + f'<ellipse cx="-11" cy="2" rx="15" ry="11" fill="{c}"/><ellipse cx="33" cy="-10" rx="15" ry="11" fill="{c}"/>'

# ---------- La Traviata – Brindisi (PAS 2) ----------
def tac45_(c='#f6b03c', n=.72):
    """taça de vidro com bebida"""
    y = -40 - 190 * n; w = 34 + 36 * n
    return L('M0 0V90', '#dfe9f8', 11) + '<ellipse cx="0" cy="94" rx="50" ry="11" fill="#dfe9f8"/>' + P('M-76 -260 H76 L68 -120 Q56 -30 0 0 Q-56 -30 -68 -120Z', '#dfe9f8', 'opacity=".55"') + P(f'M-{w:.0f} {y:.0f} H{w:.0f} L62 -116 Q50 -30 0 -4 Q-50 -30 -62 -116Z', c) + ''.join(C(x, yy, r, '#fff', 'opacity=".75"') for x, yy, r in ((-24, -70, 6), (18, -96, 8), (-8, -130, 5), (30, -50, 5), (4, -40, 6), (-36, -110, 5))) + L('M-58 -236 L-52 -130', '#fff', 8) + L('M-76 -260H76', '#fff', 6)
def cam45_(c='#fdf1f5'): return ''.join(C(46 * math.cos(6.283 * i / 8), 46 * math.sin(6.283 * i / 8), 34, ('#fff6f9', '#f7d3de')[i % 2]) for i in range(8)) + ''.join(C(26 * math.cos(6.283 * i / 6 + .4), 26 * math.sin(6.283 * i / 6 + .4), 25, ('#fde4ec', '#f3bccd')[i % 2]) for i in range(6)) + C(0, 0, 20, '#f9cad8') + C(0, 0, 10, '#f9c63c')
def cort45_(): return ''.join(f'<rect x="{x}" y="-400" width="62" height="1500" fill="{("#a81c3a", "#8a142e")[k % 2]}"/>' for k, x in enumerate(range(-560, 1900, 62))) + P('M-560 -400 H1900 V40 ' + ' '.join(f'Q{1900 - 205 * j - 102} {150} {1900 - 205 * (j + 1)} 40' for j in range(12)) + 'Z', '#7c1028') + L('M1900 40 ' + ' '.join(f'Q{1900 - 205 * j - 102} {150} {1900 - 205 * (j + 1)} 40' for j in range(12)), '#f0c05a', 9) + '<radialGradient id="lz45"><stop offset="0" stop-color="#ffe9b0" stop-opacity=".55"/><stop offset="1" stop-color="#ffe9b0" stop-opacity="0"/></radialGradient><ellipse cx="440" cy="250" rx="380" ry="330" fill="url(#lz45)"/>'
def duo45_(): return G(tac45_(), -78, 60, 1, 14) + G(tac45_('#f6b03c', .6), 88, 60, 1, -14) + ''.join(L(f'M{x1} {y1}L{x2} {y2}', '#fff1b8', 9) for x1, y1, x2, y2 in ((4, -236, 4, -284), (-34, -230, -62, -268), (42, -230, 70, -268)))
# ---------- Sinfonia nº 40 (PAS 2) ----------
def ros46_(x, y, k=1, m='o'): return G(C(-15, -6, 10, '#fff') + C(15, -6, 10, '#fff') + C(-12, -4, 5, '#180c28') + C(18, -4, 5, '#180c28') + L('M-26 -22L-8 -28M26 -22L8 -28', '#180c28', 4) + ('<ellipse cx="0" cy="18" rx="8" ry="11" fill="#7c1c34"/>' if m == 'o' else L('M-12 20Q0 8 12 20', '#180c28', 5)), x, y, k)
def mot46_():
    """o motivo como personagem: duas notas curtas ligadas e uma longa"""
    h = lambda x, y, r, c: f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.84:.0f}" fill="{c}" stroke="#180c28" stroke-width="6" transform="rotate(-14 {x} {y})"/>'
    return L('M-112 -36V-226M18 0V-226', '#2b93ad', 15) + P('M-120 -234H26V-196H-120Z', '#2b93ad') + L('M188 0V-246', '#c9601e', 16) + h(-148, -34, 48, '#40c4e0') + h(-18, 0, 48, '#ffce40') + h(150, 0, 58, '#ff7a30') + ros46_(-148, -36) + ros46_(-18, -2) + ros46_(150, -2, 1.15)
def fund46_():
    p = lambda y, a, f: 'M-560 ' + f'{y} ' + ' '.join(f'Q{-560 + 160 * j + 80} {y + (a if (j + f) % 2 else -a)} {-560 + 160 * (j + 1)} {y}' for j in range(16))
    return ''.join(L(p(120 + 26 * j + 250 * g, 34, g), '#7a58b8', 4, 'opacity=".55"') for g in range(3) for j in range(5)) + '<radialGradient id="lz46"><stop offset="0" stop-color="#b9a4ff" stop-opacity=".5"/><stop offset="1" stop-color="#b9a4ff" stop-opacity="0"/></radialGradient><ellipse cx="440" cy="220" rx="380" ry="320" fill="url(#lz46)"/>' + L('M640 -20L590 96L634 92L576 220', '#ffe48a', 10)
# perfil de mulher habitado por gente (Povoada)
_PV = 'M-300 430C-296 380 -290 340 -200 262C-120 236 -96 210 -92 150C-120 110 -176 50 -190 -20C-200 -80 -190 -130 -176 -150L-20 -190L112 -170C130 -150 132 -110 126 -62C132 -36 176 4 166 16C160 28 140 28 138 30C152 42 158 60 138 70C154 80 150 100 130 114C140 138 134 162 110 176C80 182 50 180 36 186C32 210 26 226 36 246C70 284 150 300 200 322C240 350 250 400 250 430Z'
def gtp_(x, y, j, s=.8):
    sk = ('#5c3a2a', '#7a4e36', '#966448', '#4a2e22', '#aa7654')[j * 3 % 5]; c = ('#eeb83c', '#de543c', '#3c9682', '#f4f0e4', '#4a60b4', '#ce4676', '#f08232', '#78aa50')[(j * 3 + j // 8) % 8]
    return G('<rect x="-34" y="-50" width="68" height="84" rx="26" fill="' + c + '"/>' + (C(0, -72, 27, '#1e1418') if j % 3 else C(0, -84, 27, c)) + C(0, -68, 21, sk) + C(-8, -70, 2.8, '#0a141e') + C(8, -70, 2.8, '#0a141e') + L('M-7 -60Q0 -54 7 -60', '#0a141e', 2.8), x, y, s)
def perfil_(id_='pv'):
    g = ''.join(gtp_(-300 + (k + .5 * (r % 2)) * 54, -150 + 50 * r, r * 13 + k) for r in range(13) for k in range(12))
    tb = P('M-208 -60C-250 -170 -210 -270 -70 -350C20 -360 130 -300 150 -160L134 -112Q-60 -130 -208 -60Z', '#d6403a') + ''.join(L(f'M{-214+12*j} {-90-42*j}Q-40 {-176-46*j} {142-8*j} {-140-32*j}', '#a52f30', 8) for j in range(4)) + C(-120, -350, 62, '#d6403a') + C(-40, -378, 54, '#a52f30') + C(-88, -366, 34, '#d6403a') + ''.join(L(f'M{-206+52*j} {-64-9*j}l30 -7', '#eeb83c', 10) for j in range(7))
    return f'<clipPath id="{id_}"><path d="{_PV}"/></clipPath><path d="{_PV}" fill="#361e3c"/><g clip-path="url(#{id_})">{g}</g><path d="{_PV}" fill="none" stroke="#F9D23C" stroke-width="9"/>' + tb
def solp_(): return C(470, 330, 250, '#ffb45a', 'opacity=".28"') + C(470, 330, 190, '#ffc86a', 'opacity=".5"') + C(470, 330, 140, '#ffe296') + P('M0 520L220 430L460 510L760 420L1000 500L1280 430V740H0Z', '#5a2a3c') + P('M0 590Q640 540 1280 590V740H0Z', '#8a3e2a')
_tt47 = lambda x, y, w, e='': f'<image href="data:image/jpeg;base64,{b64("teto_ataide.jpg")}" x="{x}" y="{y}" width="{w}" height="{w*.625:.0f}" {e}/>'
def med47_(ux, uy, r, z, i):
    """medalhão com um pedaço do teto (ux, uy em unidades de 1600x1000; z = zoom)"""
    return f'<clipPath id="m47{i}"><circle cx="0" cy="0" r="{r}"/></clipPath><g clip-path="url(#m47{i})">' + _tt47(-ux * z, -uy * z, 1600 * z) + '</g>' + C(0, 0, r, 'none', 'stroke="#071420" stroke-width="16"') + C(0, 0, r, 'none', 'stroke="#F9D23C" stroke-width="9"')
OBRAS = {
 'frutas-do-cerrado': dict(t=['ATIVIDADE', 'ANTIOXIDANTE DE', 'FRUTAS DO CERRADO'], z=86, zv=122, lh=1.14, lhh=1.18, sub='ROBERTA ROESLER', cor='#ffce40', bg='linear-gradient(#2c1250,#5a2a78 55%,#2e6a48)',
  trasv=lambda: G(tub14_('#8e46c8'), 300, 180, .9, -8) + G(tub14_('#f6e296'), 985, 180, .9, 8),
  tras=lambda: G(tub14_('#8e46c8'), 496, 400, .72, -6) + G(tub14_('#f6e296'), 580, 405, .72, 5),
  frentev=lambda: G(fru14_('pequi'), 300, 520, 1.0) + G(fru14_('cag'), 970, 520, 1.05),
  frente=lambda: P('M-20 640 Q150 612 360 660 T820 690 T1300 680 V740 H-20Z', '#1c4a30') + G(fru14_('pequi'), 420, 640, .62) + G(fru14_('cag'), 545, 655, .5) + G(fru14_('arat'), 1206, 600, .62) + L('M-20 712H1300', '#ffce40', 6)),
 'monitoramento-da-vegetacao': dict(t=['MONITORAMENTO', 'DA VEGETAÇÃO', 'BRASILEIRA'], z=98, zv=138, lh=1.14, lhh=1.26, sub='CLÁUDIO ALMEIDA (INPE)', cor='#ffce40', bg='linear-gradient(#0a1036,#12336a 60%,#1c6a5a)',
  trasv=lambda: estrelas(60) + G(sat13_(.62), 350, 230, 1, -10),
  tras=lambda: estrelas(80) + fei13_(590, 440, 90, 230) + G(sat13_(.6), 590, 420, 1, -10),
  frentev=lambda: G(ter13_(300), 640, 730, 1) ,
  frente=lambda: P('M-20 640 Q150 612 360 660 T820 690 T1300 680 V740 H-20Z', '#1c5a3a') + ''.join(G(arv13_(c), x, y, k) for x, y, k, c in ((470, 690, .8, '#2e8a4c'), (560, 704, .95, '#46a85c'), (960, 706, .8, '#46a85c'), (1050, 704, 1, '#2e8a4c'), (1150, 708, .85, '#46a85c'), (1240, 704, 1, '#2e8a4c'))) + L('M-20 712H1300', '#ffce40', 6)),
 'rio-sao-francisco': dict(t=['CHUVAS, EROSÃO', 'E REPRESAS', 'RIO SÃO FRANCISCO'], z=84, zv=124, lh=1.14, lhh=1.26, sub='CARLOS FIORAVANTI', cor='#ffce40', bg='linear-gradient(#0e3c64,#1e7a8c 55%,#6a9a54)',
  trasv=lambda: '',
  tras=lambda: '',
  frentev=lambda: L('M100 505C230 505 250 455 380 455S530 520 640 510S800 450 900 455S1040 510 1180 500', '#dec082', 92) + L('M100 505C230 505 250 455 380 455S530 520 640 510S800 450 900 455S1040 510 1180 500', '#2c90c4', 66) + G(bar12_(.4), 270, 470, 1),
  frente=lambda: P('M-60 740C80 740 90 610 220 610S360 740 500 740V760H-60Z', '#5a8a4c') + '<g transform="translate(0,46)">' + mea12_() + '</g>' + G(bar12_(.46), 400, 652, 1)),
 'amefricanidade': dict(t=['A CATEGORIA', 'POLÍTICO-CULTURAL DE', 'AMEFRICANIDADE'], z=72, zv=112, lh=1.14, lhh=1.26, sub='LÉLIA GONZALEZ', cor='#ffce40', bg='linear-gradient(#0e3a3c,#1c5a50 60%,#5c3044)',
  trasv=lambda: G(ros11_('#46bec8', '#6e4630', 0), 300, 300, .95) + G(ros11_('#e85048', '#9a6040', 1), 985, 300, .95),
  tras=lambda: G(let11_('T'), 1112, 606, .74, -7) + G(let11_('D', '#ffce40'), 1214, 600, .84, 6),
  frentev=lambda: tra11_(190, 1090, 500, 20, 4, 200, 18),
  frente=lambda: G(ros11_('#46bec8', '#6e4630', 0), 556, 520, .78) + tra11_(-20, 600, 676, 24, 4, 230, 22)),
 'humanidade-krenak': dict(t=['A HUMANIDADE', 'QUE PENSAMOS', 'SER'], z=100, zv=138, lh=1.12, sub='AILTON KRENAK', cor='#ffce40', bg='linear-gradient(#28296a,#6e3f80 60%,#b8587c)',
  trasv=lambda: G(nuv10_(1.0), 330, 60, 1) + G(par10_('#48b06e', '#ffce40', .82, '#ee4248', '#c98e66'), 300, 230, 1, -6) + G(par10_('#34a0c8', '#faf0d6', .8, '#ff8c32'), 975, 240, 1, 6),
  tras=lambda: G(nuv10_(1.1), 560, 110, 1) + G(nuv10_(.9), 1200, 420, 1) + G(par10_('#34a0c8', '#faf0d6', .56, '#ff8c32'), 556, 402, 1, -5) + G(par10_('#48b06e', '#ffce40', .62, '#ee4248', '#c98e66'), 1168, 482, 1, 6),
  frentev=lambda: G(mun10_(.9), 620, 470, 1),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#1c1a4a') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 6) + G(mun10_(.8), 420, 618, 1)),
 'concilio-de-clermont': dict(t=['DISCURSO NO', 'CONCÍLIO DE', 'CLERMONT'], z=104, zv=146, lh=1.14, lhh=1.2, sub='PAPA URBANO II', cor='#ffce40', bg='linear-gradient(#3c2456,#8a4448 60%,#5a3a30)',
  trasv=lambda: G(igr9_(), 180, 330, 1.0) + G(perg9_(.95), 960, 330, 1.0, 8) + G(cav9_('#3c66aa', 1.3), 985, 560, 1.0),
  tras=lambda: G(igr9_(), 560, 330, .9) + G(papa9_(.52), 1196, 622, 1),
  frentev=lambda: G(cav9_('#b03434', 1.0), 300, 500, 1) + G(papa9_(.62), 880, 470, 1),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#2c1422') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 6) + G(cav9_('#b03434', 1.0), 470, 590, 1) + G(cav9_('#3c66aa', 1.0), 590, 600, 1)),
 'redes-sociais-armadilha': dict(t=['AS REDES SOCIAIS', 'SÃO UMA', 'ARMADILHA'], z=90, zv=142, lh=1.16, lhh=1.22, sub='ZYGMUNT BAUMAN', cor='#ffce40', bg='linear-gradient(#1e1c50,#12586e)',
  trasv=lambda: ''.join(L(f'M330 260L{x} {y}', '#fff', 4, 'opacity=".35"') + G(per8_(c), x, y, .8) for x, y, c in ((290, 90, '#d6b23a'), (420, 130, '#3aa8c8'))) + G(fon8_(), 950, 300, .8, 8),
  tras=lambda: G(fon8_(), 560, 330, .82, 7) + ''.join(L(f'M1130 610L{x} {y}', '#fff', 5, 'opacity=".4"') + G(per8_(c, m), x, y, .82) for x, y, c, m in ((1240, 540, '#d6b23a', 1), (1040, 540, '#3aa8c8', 1), (1246, 668, '#d2424a', 0))) + G(per8_('#46b06a'), 1130, 612, 1.1),
  frentev=lambda: G(rat8_(), 600, 425, .8),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#14143a') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#40c4e0', 6) + G(rat8_(), 500, 640, .84)),
 'debaixo-da-terra': dict(t=['O QUE TEM', 'DEBAIXO', 'DA TERRA?'], z=108, zv=140, lh=1.08, lhh=1.14, sub='HQ  ·  ERICA MIRANDA SUCKOW', cor='#ffce40', bg='linear-gradient(#2c223c,#a04a34 70%)',
  trasv=lambda: solo8_() + G(glo8_(), 330, 250, .74) + G(cas8_(), 960, 470, .9),
  tras=lambda: solo8_() + G(cas8_(), 574, 474, .74) + G(glo8_(), 1150, 566, .82),
  frentev=lambda: ''.join(C(640, 1640, r, 'none', f'stroke="#ffce40" stroke-width="7" opacity="{o}"') for r, o in ((60, .9), (120, .6), (190, .35))),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#3a2030') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ff7a30', 6) + ''.join(C(470, 700, r, 'none', f'stroke="#ffce40" stroke-width="7" opacity="{o}"') for r, o in ((40, .95), (90, .65), (150, .35)))),
 'divina-comedia': dict(t=['A DIVINA', 'COMÉDIA'], z=134, lhh=1.3, zv=176, lh=1.28, sub='DANTE  ·  EM QUADRINHOS', cor='#ffce40', bg='linear-gradient(#12163e,#4a2a5e 60%,#8a3038)',
  trasv=lambda: estrelas(120) + G(fun8_(), 330, 330, .62) + G(est8_(46), 900, 250) + G(est8_(30, '#40c4e0'), 1010, 330) + G(est8_(34, '#ee6a5a'), 930, 400),
  tras=lambda: estrelas(140) + G(fun8_(), 590, 330, .66) + G(est8_(34), 560, 120) + G(est8_(24, '#40c4e0'), 480, 70) + G(est8_(40), 1180, 560) + G(est8_(26, '#ee6a5a'), 1090, 640),
  frentev=lambda: G(dan8_(), 424, 540, .74) + G(dan8_('#d6deec', '#96a4c4', True), 830, 540, .74),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#160e2a') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ee4248', 6) + G(dan8_(), 460, 712, .74) + G(dan8_('#d6deec', '#96a4c4', True), 1190, 712, .66)),
 'ciclo-dos-insetos': dict(t=['CICLO DE VIDA', 'DOS INSETOS'], z=112, zv=168, lh=1.08, sub='TEXTO E HQ', cor='#ffce40', bg='linear-gradient(#3898b8,#0e3e60)',
  trasv=lambda: fundo8_() + G(gibi8_(), 366, 250, .8, -8) + G(libe8_(), 960, 250, .9, -10),
  tras=lambda: fundo8_() + G(libe8_(), 560, 150, .74, -12) + G(gibi8_(), 1170, 548, .74, 7),
  frentev=lambda: G(naia8_(), 420, 440, .8) + G(tric8_(), 830, 446, .7),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#0e3248') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#54c8e0', 6) + G(naia8_(), 470, 640, .82)),
 'coliseu': dict(t=['COLISEU'], z=196, zv=262, lh=1.04, sub='ANFITEATRO FLAVIANO  ·  ROMA', cor='#ffce40', bg='linear-gradient(#42285c,#b4543e 60%,#f09c60)',
  trasv=lambda: G(coliseu7_(330), 640, 420, 1.3) + G(glad7_(), 300, 640, 1.25) + '<g transform="translate(990 640) scale(-1.25 1.25)">' + glad7_('#3080dc', '#7a4e34', '#2060a8') + '</g>',
  tras=lambda: P('M-10 560H1290V730H-10Z', '#c98a5c') + G(coliseu7_(330), 905, 640, .98) + G(glad7_(), 566, 680, .74),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#5a2c28') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(ing7_, 380, 626, .62, -8)),
 'garimpo-de-ouro': dict(t=['GARIMPO DE', 'OURO'], z=128, zv=204, lh=1.08, sub='NA AMAZÔNIA  ·  PAULO C. BASTA', cor='#ffce40', bg='linear-gradient(#0c3c3e,#2a7868 60%,#96623a 66%)',
  trasv=lambda: crat8_() + G(balsa8_(), 800, 520, .7),
  tras=lambda: crat8_() + G(balsa8_(), 1060, 560, .62),
  frentev=lambda: G(merc8_(), 414, 430, .86) + G(peix8_(), 806, 440, .62),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#123c3c') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#54c878', 6) + G(merc8_(), 412, 622, .9) + G(peix8_(), 546, 540, .6) + G(peix8_(), 1160, 640, .74)),
 'linguagem-humana': dict(t=['LINGUAGEM', 'HUMANA'], z=140, zv=204, lh=1.08, sub='HÁ PELO MENOS 135 MIL ANOS', cor='#ffce40', bg='linear-gradient(#1e1a3c,#14505c 70%,#0e3a48)',
  trasv=lambda: G(dna8_(), 420, 330, 1.05, 14) + G(dna8_(), 870, 330, 1.05, -14),
  tras=lambda: G(dna8_(26, 640), 1190, 380, 1.1, 14) + G(bal8_('#40c4e0'), 560, 118, .62) + G(dna8_(26, 640), 690, 420, .9, -12),
  frentev=lambda: G(bal8_(), 412, 420, .56) + G(lupa8_(), 812, 420, .62),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#0c1c30') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#40c4e0', 6) + G(pol8_(G(conc8_, 0, -12, 1.1), -8), 392, 610, .74) + G(pol8_(G(bal8_(), 0, -14, .46), 7), 540, 612, .74) + G(lupa8_(), 1150, 580, .74)),
 'apologia-de-socrates': dict(t=['APOLOGIA DE', 'SÓCRATES'], z=124, zv=188, lh=1.08, sub='PLATÃO  ·  FILOSOFIA', cor='#ffce40', bg='linear-gradient(#14305c,#3c4a8c 48%,#7a4a78)',
  trasv=lambda: P('M-20 430L240 300L520 380L800 280L1300 420V740H-20Z', '#2a3a68') + G(temp8_(), 640, 330, 1.7) + int8_(430, 250, 150, '#40c4e0', -12),
  tras=lambda: P('M-20 470L240 340L520 420L800 330L1300 460V740H-20Z', '#2a3a68') + G(temp8_(), 930, 560, 1.25) + int8_(566, 150, 120, '#40c4e0', -12),
  frentev=lambda: G(socr8_(), 418, 520, .86) + G(mutu8_(), 800, 440, .8),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#1a2048') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#8ea0e0', 6) + G(socr8_(), 470, 722, .86) + G(mutu8_(), 1170, 590, .9)),
 'igreja-de-sao-jorge': dict(t=['IGREJA DE', 'SÃO JORGE'], z=132, zv=196, lh=1.08, sub='LALIBELA  ·  ETIÓPIA', cor='#ffce40', bg='linear-gradient(#1f6a80,#8fc0c4 46%,#b8683e 47%,#8a4428)',
  trasv=lambda: P('M-20 340L120 210H300L380 300L560 180H760L860 300L1000 230H1300V360H-20Z', '#5c5a6c') + G(lalib8_(id_='lv'), 640, 560, 1.75),
  tras=lambda: P('M-20 340L120 210H300L380 300L560 180H760L860 300L1000 230H1300V360H-20Z', '#5c5a6c') + G(cruz8_(), 1218, 420, .72) + G(pereg8_(), 1140, 716, .8) + G(pereg8_('#5a3420', '#d23c34'), 1222, 722, .86),
  frentev=lambda: G(lalib8_(id_='lw'), 412, 415, .46) + G(cruz8_(), 822, 400, .6),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#4a1e18') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffc896', 6) + G(lalib8_(id_='lf'), 432, 580, .56)),
 'cupula-brunelleschi': dict(t=['CÚPULA DE', 'SANTA MARIA', 'DEL FIORE'], z=106, zv=158, lh=1.1, sub='BRUNELLESCHI  ·  FLORENÇA', cor='#ffce40', bg='linear-gradient(#2a62a4,#f0b47c 80%)',
  trasv=lambda: G(duomo8_, 640, 690, 2.0),
  tras=lambda: P('M-10 560L260 400L520 560L800 420L1290 600V730H-10Z', '#748880') + G(duomo8_, 940, 716, 1.66) + G(guincho8_(), 566, 700, .9) + P('M600 664H1290V730H600Z', '#2a1a24', 'opacity=".72"'),
  frente=lambda: '<clipPath id="k"><path d="M-20 632 Q150 604 360 660 T820 700 T1300 696 V740 H-20Z"/></clipPath>' + P('M-20 632 Q150 604 360 660 T820 700 T1300 696 V740 H-20Z', '#4a2620') + f'<g clip-path="url(#k)"><g transform="translate(0 590)">{espinha8_(1280, 150)}</g></g>' + G(duomo8_, 446, 704, .52)),
 'juizo-final-cupula': dict(t=['JUÍZO', 'FINAL'], z=158, zv=236, lh=1.03, sub='VASARI E ZUCCARI  ·  FLORENÇA', cor='#ffce40', bg='linear-gradient(#3a1a28,#16304a)',
  trasv=lambda: G(cupula8_(400), 640, 170, 1.05, 6),
  tras=lambda: G(cupula8_(400), 940, 350, 1.02, 6) + G(chama_, 560, 690, 1.7) + G(chama_, 1110, 716, 1.5) + G(chama_, 1262, 716, 1.6),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#2a1018') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#c4583a', 7) + G(duomo8_, 452, 700, .58)),
 'mosaico-de-teodora': dict(t=['MOSAICO DE', 'TEODORA'], z=134, zv=192, lh=1.06, sub='SAN VITALE  ·  RAVENA', cor='#ffce40', bg='linear-gradient(#32143e,#12404a)',
  trasv=lambda: tess7_(-200, 900, .55) + G(teod7_(), 312, 215, .5),
  tras=lambda: tess7_(0, 720, .5) + G(teod7_(), 1150, 560, .92) + G(teod7_(), 578, 560, .62),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#2a1036') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ecb842', 6) + G(cal7_, 425, 622, .82)),
 'laocoonte': dict(t=['LAOCOONTE', 'E SEUS FILHOS'], z=122, zv=172, lh=1.08, sub='MUSEUS VATICANOS', cor='#7fe0ea', bg='radial-gradient(70% 85% at 76% 22%,#1f7f8c,transparent 78%),linear-gradient(#0a2c3e,#3a1c40)',
  trasv=lambda: G(marm7_, 345, 190, 2.3, -14) + G(cavtroia7_, 930, 470, .62) + cobra7_('M250 420 C330 300 420 420 500 330 S640 200 760 250 S900 170 960 120', 30, '#46965f', 966, 114, -40),
  tras=lambda: G(cavtroia7_, 1130, 700, .62) + G(marm7_, 588, 500, 1.35, -14) + onda(690, '#0f4a5a', 10, 120, 20),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#082430') + cobra7_('M-20 690 C60 600 130 720 230 650 S340 610 400 670 S470 690 500 660', 32, '#46965f', 506, 652, -40)),
 'ourives': dict(t=['OURIVES', 'TRABALHANDO'], z=114, zv=176, lh=1.08, sub='TUMBA 181  ·  EGITO', cor='#ffce40', bg='linear-gradient(#0f1e58,#24183e)',
  trasv=lambda: estrelas(60, '#ffce40') + gesso7_(110, 720) + G(balanca7_, 344, 470, .66) + G(soprador7_, 905, 330, .74),
  tras=lambda: estrelas(80, '#ffce40') + gesso7_(330, 720) + G(balanca7_, 548, 690, .52) + G(soprador7_, 1115, 694, .62),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#7a2c1c') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#e2ac42', 6) + G(usekh7_, 372, 590, .62)),
 'baixao-da-vaca': dict(t=['BAIXÃO', 'DA VACA'], z=158, zv=206, lh=1.06, sub='SERRA DA CAPIVARA  ·  PI', cor='#ffce40', bg='linear-gradient(#7c4830,#a9683f)',
  trasv=lambda: pedra7_(-130) + G(rup_(), 330, 210, 1.5) + G(rup_('corre'), 960, 210, 1.5) + G(rveado_(), 330, 420, 1.1) + G(rema_(), 960, 440, 1.2),
  tras=lambda: pedra7_(-60) + G(rup_(), 520, 150, .95) + G(rup_('corre'), 585, 330, .95) + G(rveado_(), 700, 640, .82) + G(rema_(), 1110, 650, .8) + G(rup_(), 1215, 620, .95) + G(rup_('corre'), 1205, 180, .8),
  frente=lambda: P('M-20 636 Q150 604 360 660 T820 700 T1300 694 V740 H-20Z', '#4a2a1e') + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.7:.0f}" fill="{c}"/>' for x, y, r, c in ((40, 690, 60, '#4f6b36'), (120, 706, 54, '#5d7c40'), (210, 716, 48, '#4f6b36'), (470, 716, 40, '#5d7c40'), (540, 724, 40, '#4f6b36')))),
 'forro-pe-de-serra': dict(t=['FORRÓ', 'PÉ DE SERRA'], z=128, zv=182, lh=1.08, sub='J. BORGES  ·  XILOGRAVURA', cor='#ffce40', bg='linear-gradient(#17587c,#6fbcc6 70%)',
  trasv=lambda: morros7_(430) + f'<rect x="-400" y="430" width="2100" height="700" fill="#ce623a" stroke="{TN_}" stroke-width="8"/>' + G(zabumbeiro_(), 330, 470, .95) + G(triangueiro_(), 985, 470, .95),
  tras=lambda: morros7_(560) + f'<rect x="-20" y="560" width="1340" height="200" fill="#ce623a" stroke="{TN_}" stroke-width="8"/>' + bandeirinhas(16, ['#e23e34', '#ffce40', '#2c925c', '#2878be']) + G(zabumbeiro_(), 720, 700, .82) + G(sanfoneiro_(), 940, 700, .82) + G(triangueiro_(), 1165, 700, .82),
  frente=lambda: P('M-20 640 Q150 610 360 664 T820 720 V740 H-20Z', '#8c3a26') + G(folh7_('#aad6e2', f'<path d="M-44 66L-30 0L0 -20L44 10L36 66H20L14 34H-18L-26 66Z" fill="{TN_}"/>'), 455, 606, .82, 9) + G(folh7_('#fad678', C(0, 20, 32, TN_)), 545, 640, .62, -10)),
 'sankore': dict(t=['SANKORÉ'], z=182, zv=262, lh=1.04, sub='TOMBUCTU  ·  MALI', cor='#ffce40', bg='linear-gradient(#2a1c66,#b0503e 62%,#e89a5a)',
  trasv=lambda: estrelas(50) + casas7_(560) + G(sankore_(), 640, 470, .86) + G(manus_(), 320, 190, .8, -10) + G(manus_(), 960, 190, .8, 10),
  tras=lambda: estrelas(50) + casas7_(600) + P('M-10 600H1290V730H-10Z', '#d4925c') + G(sankore_(), 905, 664, .74) + G(manus_(), 560, 330, .62, -10) + G(manus_(), 1190, 330, .62, 10),
  frente=lambda: P('M-20 636 Q150 604 360 660 T820 694 T1300 686 V740 H-20Z', '#5a2c28') + ''.join(L(f'M{x} {y}q22 -10 44 0', '#7c4234', 5) for x, y in ((60, 668), (190, 690), (330, 702), (520, 712), (900, 712), (1100, 706))) + G(manus_(), 452, 604, .62, 12)),
 'palmares-1999': dict(t=['PALMARES', '1999'], z=158, zv=196, lh=1.0, sub='NATIRUTS  ·  REGGAE', cor='#ffce40', bg='radial-gradient(70% 85% at 78% 26%,#2f8a5e,transparent 78%),linear-gradient(#0e3a34,#5a1c2a)',
  trasv=lambda: morros_ + G(palho_, 300, 560, 1.7) + G(palho_, 980, 560, 1.7) + G(palmeira('#2a8a56'), 430, 520, 1.6) + G(palmeira('#2a8a56'), 900, 520, 1.6) + G(livro9_, 960, 250, .7, 8),
  tras=lambda: morros_ + ''.join(G(palmeira('#2a8a56'), x, 600, k) for x, k in ((590, 1.2), (1230, 1.4))) + G(palho_, 740, 620, 1.0) + G(palho_, 960, 610, 1.1) + cerca_(630) + G(punho_('#ce5a3c', '#7a4e34'), 1200, 700, .62),
  frente=lambda: P('M-20 640 Q150 612 360 674 T820 704 T1300 696 V740 H-20Z', '#101c1c') + L('M-20 658 Q150 630 360 692 T820 722', '#ffce40', 5, 'opacity=".8"') + G(livro9_, 455, 618, .58, -8)),
 'ondas-do-mar-de-vigo': dict(t=['ONDAS DO', 'MAR DE VIGO'], z=122, zv=178, lh=1.1, sub='MARTIN CODAX', cor='#ffce40', bg='linear-gradient(#34246c,#7a4482 42%,#d07e92 66%)',
  trasv=lambda: C(1010, 420, 110, '#ffd68c') + ondas_(470, 6, ('#1c7896', '#227f9c', '#2a88a4', '#1a6c8a')) + G(moca_, 300, 640, 1.5) + G(folha7_(), 1010, 300, .9, 8),
  tras=lambda: C(1130, 440, 86, '#ffd68c') + ondas_(470, 6, ('#1c7896', '#227f9c', '#2a88a4', '#1a6c8a')) + G(moca_, 1190, 706, .82, 0).replace('scale(0.82)', 'scale(-0.82 0.82)') + G(folha7_(), 590, 430, .5, -10),
  frente=lambda: P('M-20 640 Q150 612 360 674 T820 704 T1300 696 V740 H-20Z', '#0c2c44') + L('M-20 658 Q150 630 360 692 T820 722', '#8fdcf0', 5, 'opacity=".8"') + G(folha7_(), 455, 600, .62, 10)),
 'sinfonia-brasilia': dict(t=['SINFONIA Nº 2', 'BRASÍLIA'], z=122, zv=176, lh=1.1, sub='II MOV.: TRABALHO  ·  GUERRA-PEIXE', cor='#ffce40', bg='linear-gradient(#1c3a86,#6a4a86 45%,#f09a5c)',
  trasv=lambda: G(predio_(7), 330, 560, 1.1) + G(predio_(6), 1010, 560, 1.1) + G(grua_, 470, 600, 1.2) + G(oper_('#40c4e0', '#7a4e34'), 300, 640, 1.1) + G(oper_('#ff7a30', '#c48c64', 'palha'), 980, 640, 1.1),
  tras=lambda: G(sol_, 1090, 420, 1) + G(predio_(6), 640, 620, 1) + G(predio_(4), 1190, 620, .9) + G(grua_, 880, 640, .95) + '<rect x="-10" y="612" width="1300" height="120" fill="#a8502f"/>' + G(oper_('#40c4e0', '#7a4e34'), 1205, 706, .58),
  frente=lambda: P('M-20 640 Q150 612 360 674 T820 704 T1300 696 V740 H-20Z', '#4a1f18') + L('M-20 658 Q150 630 360 692 T820 722', '#ffce40', 5, 'opacity=".8"') + G(violino_, 430, 565, .92, 24) + G(capac_, 130, 690, .8, -6)),
 'libras': dict(t=['LIBRAS'], z=212, zv=290, lh=1.08, sub='BANDA SURDODUM', cor='#5ce0f0', bg='radial-gradient(70% 85% at 76% 22%,#5a2f9e,transparent 78%),linear-gradient(#160c3e,#12507a)',
  trasv=lambda: estrelas(150) + feixes_() + G(mao_(), 372, 330, 1.45, -10) + G(mao_('#7a4a32', '#dc5ac8'), 916, 330, 1.45, 10),
  tras=lambda: estrelas(130) + feixes_() + G(libra_, 566, 170, .62) + G(vibra_(), 585, 520, .9) + G(surdao_, 585, 600, .72) + G(mao_('#7a4a32', '#dc5ac8'), 1104, 612, .74, -12) + G(mao_('#e0b08a', '#ffce40'), 1196, 594, .74, 8),
  frente=lambda: P('M-20 640 Q150 612 360 676 T820 700 T1300 690 V740 H-20Z', '#1a1246') + L('M-20 646 Q150 618 360 682 T820 706 T1300 696', '#7a6ed0', 5)),
 'canto-dos-escravos': dict(t=['CANTO DOS', 'ESCRAVOS'], z=132, zv=186, lh=1.1, sub='CANTO I · CLEMENTINA DE JESUS', cor='#ffce40', bg='linear-gradient(#28224a,#7a4252 45%,#e88454)',
  trasv=lambda: serra_() + G(cantador_(), 330, 290, .9) + G(cantador_('#c47c54', '#7a4e34'), 950, 290, .9),
  tras=lambda: serra_() + G(gema_(*_G6[1]), 572, 110, 1.15) + G(cantador_(), 585, 560, .56) + G(atabaque_, 1200, 618, .66),
  frente=lambda: P('M-20 640 Q150 612 360 676 T820 700 T1300 690 V740 H-20Z', '#4a2c24') + L('M-20 646 Q150 618 360 682 T820 706 T1300 696', '#8a5a40', 5)),
 'tiro-ao-alvaro': dict(t=['TIRO AO', 'ÁLVARO'], z=158, zv=214, lh=1.1, sub='DEMÔNIOS DA GAROA', cor='#ffce40', bg='radial-gradient(70% 85% at 76% 22%,#6a2c74,transparent 78%),linear-gradient(#10122e,#4a2058)',
  trasv=lambda: cidade_(330) + G(diabo_('#fff'), 330, 280, .9) + G(diabo_('#ffe8aa', violaoc_), 950, 280, .9),
  tras=lambda: cidade_(470) + G(alvo_, 572, 118, .84) + G(flechac_, 574, 118, .8, 58) + G(diabo_('#fff'), 1205, 622, .52) + G(diabo_('#ffe8aa', violaoc_), 590, 560, .58) + chuva(60),
  frente=lambda: '<rect x="-10" y="640" width="1300" height="90" fill="#804e30"/><rect x="-10" y="628" width="1300" height="20" rx="4" fill="#b07646"/>' + ''.join(L(f'M{x} 650V730', '#683e28', 4) for x in range(40, 1280, 110))),
 'rubor-sanguinis': dict(t=['O RUBOR', 'SANGUINIS'], z=138, zv=196, lh=1.12, sub='HILDEGARD VON BINGEN', cor='#ff9a8a', bg='radial-gradient(70% 85% at 76% 22%,#7a2350,transparent 78%),linear-gradient(#1c0e30,#5c1430)',
  trasv=lambda: G(rosacea_, 640, 60, 1.2) + G(vitral_(_VR, 'v1', ic=gota_), 330, 430, 1.35) + G(vitral_(_VB, 'v2'), 950, 430, 1.35) + G(rosa_, 380, 760, 1.15) + G(monja_(), 960, 440, .62),
  tras=lambda: '<g opacity=".16">' + G(rosacea_, 960, 300, 1.25) + '</g>' + G(vitral_(_VB, 'h1'), 40, 420, 1.15) + G(vitral_(_VR, 'h2', ic=gota_), 585, 330, .92) + G(vitral_(_VO, 'h3'), 1245, 420, .8) + G(notas_(8, 240), 560, 368, .62) + G(rosa_, 590, 700, .8) + G(monja_(), 1135, 610, .56),
  frente=lambda: P('M-20 640 Q150 612 360 676 T820 706 T1300 702 V740 H-20Z', '#1c0a20') + L('M-20 646 Q150 618 360 682 T820 712', '#ee4248', 4, 'opacity=".6"')),
 'nobel-quimica': dict(t=['NOBEL DE', 'QUÍMICA 2025'], z=112, zv=172, lh=1.12, sub='MOFs · COMIC PATHSALA', cor='#7fe0ff', bg='radial-gradient(70% 85% at 76% 22%,#2f4fb8,transparent 78%),linear-gradient(#0c102e,#0e4a5c)',
  trasv=lambda: malha_() + G(mof_(105), 330, 250, 1.12) + G(mof_(105, 52), 960, 250, 1.12),
  tras=lambda: malha_() + G(mof_(100), 1140, 600, .92) + G(mof_(100, 50), 90, 200, .95) + G(medalha_, 585, 590, .5) + G(agua_, 610, 70, 1.15, -15),
  frente=lambda: P('M-20 640 Q150 612 360 676 T820 706 T1300 702 V740 H-20Z', '#0b1030') + L('M-20 646 Q150 618 360 682 T820 712', '#4fa0f5', 4, 'opacity=".6"')),
 'auto-da-virtude': dict(t=['AUTO DA', 'VIRTUDE DA', 'ESPERANÇA'], z=106, zv=132, lh=1.1, sub='A PENA E A LEI · SUASSUNA', cor='#ffce40', bg='radial-gradient(70% 85% at 76% 22%,#8a3a7a,transparent 78%),linear-gradient(#1c1040,#7a3030)',
  trasv=lambda: estrelas(120, '#ffe2c8') + bandeirinhas(-150, ('#ee4248', '#ffce40', '#54c878', '#40c4e0')) + G(tolda_(G(cheiroso_, -100, -240, .62) + G(marieta_, 110, -240, .62)), 330, 560, .84) + G(tolda_(G(benedito_, -100, -240, .62) + G(marieta_, 110, -240, .62)), 950, 560, .84),
  tras=lambda: estrelas(110, '#ffe2c8') + P('M-20 520 L200 450 L330 450 L420 540 L700 560 L860 480 L1040 480 L1140 560 L1300 530 V740 H-20Z', '#46243c') + P('M-20 620 Q300 560 640 620 T1300 610 V740 H-20Z', '#683632') + bandeirinhas(-6, ('#ee4248', '#ffce40', '#54c878', '#40c4e0')) + G(tolda_(G(cheiroso_, -100, -240, .62) + G(marieta_, 110, -240, .62)), 1130, 716, .52) + G(benedito_, 585, 560, .62, 6),
  frente=lambda: '<rect x="-10" y="648" width="560" height="80" fill="#c4283c"/>' + ''.join(flor_(20 + 74 * i, 692, 25, ('#ffce40', '#fff', '#ff96b4')[i % 3]) for i in range(8)) + '<rect x="-14" y="634" width="580" height="20" rx="6" fill="#e8b23e"/>'),
 'medeia': dict(t=['MEDEIA'], z=218, zv=300, lh=1.12, sub='EURÍPIDES', cor='#ffb05a', bg='radial-gradient(70% 85% at 76% 22%,#8a2f5c,transparent 78%),linear-gradient(#1a0e2c,#5c221e)',
  trasv=lambda: estrelas(120, '#ffe2c8') + G(templo, 250, 520, .95) + G(templo, 1040, 520, .95) + G(mascara('#ee4248', '#7a1f2c'), 330, 330, .78, -10) + G(mascara('#ff9a3c', '#8a4614', False), 960, 330, .78, 10),
  tras=lambda: estrelas(110, '#ffe2c8') + P('M-20 500 Q220 410 470 490 T900 460 T1300 500 V740 H-20Z', '#4a2440') + G(templo, 110, 560, .8) + G(templo, 760, 610, .55) + P('M-20 610 Q300 540 640 600 T1300 590 V740 H-20Z', '#7a3a2c') + G(mascara('#ee4248', '#7a1f2c'), 572, 112, .5, -12) + G(medeia(), 1140, 610, .58),
  frente=lambda: P('M-20 632 Q140 602 350 670 T780 698 T1300 690 V740 H-20Z', '#2a1018') + L('M-20 652 Q140 622 350 690 T780 716', '#e8b23e', 5, 'opacity=".7"')),
 'terraplanismo': dict(t=['TERRAPLANISMO', 'E PÓS-VERDADE'], z=94, zv=146, lh=1.18, trasv=lambda: estrelas(150) + G(disco_plano, 350, 520, 1.25) + G(globo, 960, 200, .42), sub='MARIANA ALVIM', cor='#7fe0ff', bg='radial-gradient(70% 85% at 76% 22%,#5b34b8,transparent 78%),linear-gradient(#0a0c2a,#2a1450)',
  tras=lambda: estrelas(150) + G(globo, 1195, 130, .42) + G(disco_plano, 350, 520, 1.25) + G(balao_fake, 565, 92, .9, -6),
  frente=lambda: P('M-20 636 Q150 610 360 676 T820 704 T1300 700 V740 H-20Z', '#0c0e30')),
 'america-latina': dict(t=['AMÉRICA', 'LATINA'], z=150, sub='FABIO BRAZZA', cor='#37e0c0', bg='radial-gradient(70% 90% at 78% 20%,#7a2f8f,transparent 75%),linear-gradient(#1b1444,#0b3a57)',
  tras=lambda: estrelas(70) + P('M-20 470 L60 330 L200 470 L420 380 L600 560 L700 330 L860 520 L1000 400 L1180 300 L1300 420 V740 H-20Z', '#4a3a8c') + P('M700 330 L738 375 L712 368 L694 384 L679 372Z', '#eef2ff') + P('M-20 640 Q260 480 560 600 T1300 540 V740 H-20Z', '#16606a') + bandeirinhas(-4, ('#ff5f7e', '#37e0c0', '#5aa2ff', '#ff9ad5')) + G(piram, 1130, 640, .8),
  frente=lambda: P('M-20 640 Q120 612 330 676 T760 700 T1300 660 V740 H-20Z', '#0a2f3d')),
 'guerras-do-brasil': dict(t=['GUERRAS', 'DO BRASIL'], z=128, sub='AS GUERRAS DE CONQUISTA', cor='#ff7a6b', bg='radial-gradient(75% 80% at 72% 30%,#8f2430,transparent 78%),linear-gradient(#1c1020,#3a1622)',
  tras=lambda: estrelas(40, '#ffd9d2') + onda(520, '#174a63') + G(caravela, 566, 560, .92) + onda(560, '#0f3a50', 10, 120, 20) + G(palmeira('#12633f'), 60, 520, 1.5, -6) + G(flecha, 560, 70, .8, 14) + G(flecha, 610, 128, .6, 12),
  frente=lambda: P('M-20 632 Q160 600 380 672 T800 694 T1300 690 V740 H-20Z', '#0b2a1d') + ''.join(L(f'M{x} 720 q-6 -30 {-14 if x%2 else 14} -56', '#14573a', 7) for x in range(5, 360, 23))),
 'gps': dict(t=['GPS'], z=250, sub='COMO FUNCIONA', cor='#7cc4ff', bg='radial-gradient(70% 90% at 30% 60%,#12408c,transparent 75%),linear-gradient(#050a1f,#0a1536)',
  tras=lambda: estrelas(150) + G(globo, 330, 520, 1.28) + '<ellipse cx="560" cy="430" rx="700" ry="240" fill="none" stroke="#7cc4ff" stroke-width="3" stroke-dasharray="4 14" transform="rotate(-20 560 430)"/>' + G(sat, 90, 120, 1.05, -28) + G(sat, 1190, 215, .85, 24) + G(pino, 610, 640, .95) + L('M150 160 L600 540M1150 250L625 540', '#7cc4ff', 3, 'stroke-dasharray="3 13" opacity=".8"'),
  frente=lambda: P('M-20 636 Q150 612 360 676 T820 704 T1300 700 V740 H-20Z', '#061130')),
 'clima-de-risco': dict(t=['CLIMA', 'DE RISCO'], z=150, sub='EDUARDO RAJABALLY', cor='#8fd0ff', bg='radial-gradient(70% 80% at 80% 20%,#35597f,transparent 78%),linear-gradient(#101a2c,#1c3a52)',
  tras=lambda: G(nuvem('#5b6f8c'), 560, 70, 1.5) + G(nuvem('#465a77'), 110, 90, 1.7) + G(nuvem('#51668a'), 1180, 60, 1.3) + P('M548 130 L506 236 H546 L522 330 L604 204 H562 L590 130Z', '#eaf4ff') + G(casa('#a4493f', '#5b2a2a'), 700, 610, .95) + G(casa('#3f7f8d', '#274a57'), 1150, 600, 1.05) + G(casa('#77558f', '#40305a'), 36, 560, 1.2) + G(termo, 1222, 420, .72) + chuva(110) + onda(612, '#2f78a0', 9, 110),
  frente=lambda: onda(640, '#1f5a80', 11, 130, 30) + onda(676, '#154463', 9, 100)),
 'nego-bispo': dict(t=['NEGO', 'BISPO'], z=156, sub='SÉRIE TRAJETÓRIAS', cor='#8fe3b4', bg='radial-gradient(70% 85% at 76% 25%,#2c6b78,transparent 78%),linear-gradient(#17223f,#3c3350)',
  tras=lambda: estrelas(60) + P('M-20 520 Q220 400 470 500 T900 470 T1300 500 V740 H-20Z', '#4b3550') + P('M-20 610 Q300 500 640 580 T1300 560 V740 H-20Z', '#7c3f35') + G(taipa, 1165, 632, .85) + G(cacto(), 70, 470, 1.5) + G(cacto('#27774e'), 596, 610, 1.05) + G(cacto('#27774e'), 1030, 560, .5),
  frente=lambda: P('M-20 636 Q140 604 350 672 T780 700 T1300 690 V740 H-20Z', '#3a1d1d') + ''.join(L(f'M{x} 716 v-34 M{x} 700 q-14 -4 -16 -18 M{x} 692 q14 -4 16 -18', '#5fbf86', 5) for x in range(30, 340, 62))),
 'falas-da-terra': dict(t=['FALAS', 'DA TERRA'], z=150, sub='ANTONIA PRADO E EQUIPE', cor='#ffb27a', bg='radial-gradient(70% 85% at 76% 22%,#b4532c,transparent 78%),linear-gradient(#2a1420,#5a2618)',
  tras=lambda: C(1180, 170, 120, '#ff9a4d', 'opacity=".55"') + C(1180, 170, 92, '#ffb872', 'opacity=".8"') + P('M-20 470 Q220 380 470 460 T900 430 T1300 470 V740 H-20Z', '#5b2a24') + ''.join(G(arvore(c), x, y, k) for x, y, k, c in ((40, 520, 1.2, '#1f6b48'), (560, 540, 1.1, '#1a5a3d'), (1235, 600, 1.0, '#1f6b48'), (1010, 560, .7, '#1a5a3d'))) + P('M-20 590 Q300 510 640 570 T1300 560 V740 H-20Z', '#7a3520') + G(oca, 1140, 640, .72) + G(mic, 585, 500, 1.15, 6) + ''.join(L(f'M{640+34*j} {395-26*j} Q{672+40*j} 450 {640+34*j} {505+26*j}', '#ffd9a8', 9, f'opacity="{.95-.25*j}"') for j in range(3)),
  frente=lambda: P('M-20 636 Q140 604 350 672 T780 700 T1300 690 V740 H-20Z', '#2c1210') + ''.join(L(f'M{x} 720 q-6 -30 {-14 if x % 2 else 14} -56', '#2f7a4c', 7) for x in range(5, 360, 23))),
 'xondaro': dict(t=['XONDARO', 'KA’AGUY REGUÁ'], z=104, zv=158, lh=1.12, sub='OWERÁ  ·  ROTEIRO: BRUNO SILVA', cor='#7df0b0', bg='radial-gradient(70% 85% at 76% 22%,#4a2a9a,transparent 78%),linear-gradient(#06182a,#0d3a36)',
  trasv=lambda: estrelas(150) + ''.join(G(arvore(c), x, y, k) for x, y, k, c in ((250, 420, 1.5, '#1c5a40'), (480, 390, 1.3, '#1f6b48'), (760, 390, 1.4, '#1c5a40'), (1020, 430, 1.5, '#1f6b48'))) + G(guerreiro('#2a80be'), 330, 330, .82) + G(guerreiro('#3a2878', ''.join(C(R.randint(-140, 140), R.randint(50, 180), 3, '#fff') for _ in range(30))), 960, 330, .82),
  tras=lambda: estrelas(150) + C(572, 96, 46, '#f0eed6') + ''.join(G(arvore(c), x, y, k) for x, y, k, c in ((40, 560, 1.4, '#1c5a40'), (640, 560, 1.2, '#1c5a40'), (840, 580, 1.0, '#1f6b48'), (1000, 570, 1.2, '#1c5a40'), (1210, 590, 1.3, '#1f6b48'))) + C(1160, 600, 105, '#b09aff', 'opacity=".22"') + G(guerreiro(extra=_micr), 1160, 648, .46),
  frente=lambda: onda(652, '#14506e', 9, 120) + onda(684, '#0c3850', 9, 100)),
 'quatro-contas': dict(t=['QUATRO', 'CONTAS'], z=158, zv=220, lh=1.04, sub='DONA ONETE', cor='#ffce40', bg='radial-gradient(70% 85% at 76% 22%,#a0304e,transparent 80%),linear-gradient(#1c0e3a,#5c1c4a)',
  trasv=lambda: estrelas(60) + fio_(180, 1100, 40, 150, 25, 24) + G(protetora_('#e8323e', '#c98f66'), 335, 330, .8),
  tras=lambda: estrelas(80) + G(protetora_('#e8323e', '#c98f66'), 556, 575, .7) + G(protetora_('#f4f2ea', '#7a4a30', True), 1168, 575, .7),
  frente=lambda: P('M-20 636 Q150 604 360 654 Q480 676 700 672 T1300 676 V740 H-20Z', '#1a0c30') + fio_(-10, 470, 610, 62, 17, 21)),
 'saga-da-amazonia': dict(t=['SAGA DA', 'AMAZÔNIA'], z=138, zv=200, lh=1.06, sub='VITAL FARIAS  ·  SOCORRO LIRA', cor='#ffce40', bg='linear-gradient(#26121e,#7c3022)',
  trasv=lambda: papel_(60, -20, 1160, 560) + G(xsol_, 330, 90, .8) + ''.join(G(xarv_(), x, 500, 1.2) for x in (300, 960)) + G(dragao_, 975, 520, .72),
  tras=lambda: papel_(-40, 60, 1360, 660) + G(xsol_, 575, 150, .62) + ''.join(G(xarv_(), x, 640, k) for x, k in ((60, 1.5), (560, 1.3), (690, 1.2), (830, 1.3))) + G(dragao_, 1226, 676, .8),
  frente=lambda: P('M-20 636 Q150 604 360 654 Q480 676 700 668 T1300 672 V740 H-20Z', '#2a1016') + L('M-20 654 Q150 622 360 678 T820 706', '#ee4248', 6)),
 'sinfonia-florestas': dict(t=['SINFONIA', 'DAS FLORESTAS'], z=112, zv=150, lh=1.1, sub='RICARDO TACUCHIAN', cor='#9af07a', bg='radial-gradient(70% 85% at 76% 22%,#2f9a72,transparent 78%),linear-gradient(#06222e,#0f4a3a)',
  trasv=lambda: ''.join(G(arvore(c), x, y, k) for x, y, k, c in ((250, 400, 1.6, '#1c5a40'), (470, 360, 1.3, '#1f6b48'), (760, 370, 1.4, '#1c5a40'), (1020, 400, 1.6, '#7a3a20'))) + G(violino_, 330, 330, 1.5, -14) + G(violino_, 950, 330, 1.5, 14),
  tras=lambda: ''.join(G(arvore(c), x, y, k) for x, y, k, c in ((40, 560, 1.5, '#1c5a40'), (610, 560, 1.4, '#1c5a40'), (760, 580, 1.1, '#1f6b48'), (900, 575, 1.2, '#2a7d55'), (1050, 580, 1.2, '#6d4a22'), (1220, 590, 1.4, '#7a3a20'))) + ''.join(G(chama_, x, 706, k) for x, k in ((1130, 1.2), (1210, 1.6), (1270, 1.2))) + G(nota_('#ffc864'), 540, 300, .8, -8) + G(nota_('#9af07a'), 575, 150, .6, 8),
  frente=lambda: P('M-20 636 Q150 604 360 672 T820 700 T1300 690 V740 H-20Z', '#06201c') + ''.join(L(f'M{x} 722 q-6 -34 {-15 if x % 2 else 15} -62', '#2f9a5c', 7) for x in range(5, 330, 23)) + G(violino_, 440, 575, .92, 24) + G(arco_, 436, 622, .6, -16)),
 'concerto-grosso': dict(t=['CONCERTO', 'GROSSO'], z=142, zv=196, lh=1.08, sub='CORELLI  ·  II. ALLEGRO', cor='#ffc864', bg='radial-gradient(70% 85% at 76% 22%,#2a7f86,transparent 78%),linear-gradient(#0a1a2a,#14444c)',
  trasv=lambda: parede_ + G(lustre_, 330, -20, 1.0) + G(lustre_, 950, -20, 1.0) + G(musico_('#962c38'), 330, 330, 1.5) + G(musico_('#2c548c', '#60402a'), 950, 330, 1.5),
  tras=lambda: parede_ + G(lustre_, 470, 96, .8) + G(nota_('#ffc864'), 520, 330, .8, -8) + '<rect x="-10" y="560" width="1300" height="170" fill="#68442c"/>' + ''.join(L(f'M{640+(x-640)*.5:.0f} 560L{x} 730', '#54361f', 3) for x in range(-600, 1900, 150)) + G(folha_, 566, 596, .5, -10) + G(musico_('#2c548c', '#60402a'), 1160, 640, .86),
  frente=lambda: P('M-20 636 Q150 610 360 676 T820 704 T1300 700 V740 H-20Z', '#081824') + L('M-20 654 Q150 628 360 694 T820 722', '#e8b23e', 5, 'opacity=".8"') + G(violino_, 425, 560, .95, 24) + G(arco_, 420, 610, .62, -16)),
 'frutas-do-cerrado': dict(t=['FRUTAS DO', 'CERRADO'], z=136, zv=196, lh=1.06, sub='ROBERTA ROESLER E EQUIPE', cor='#ffce40', bg='radial-gradient(70% 85% at 76% 22%,#7a3a86,transparent 80%),linear-gradient(#2c1646,#b8683a)',
  trasv=lambda: ''.join(G(torta_(), x, y, k) for x, y, k in ((260, 420, 1.3), (1010, 420, 1.3))) + G(frz_('pequi'), 330, 330, 1.0) + G(frz_('araticum'), 950, 330, 1.0) + G(tubo_('#803ac4'), 455, 330, .75) + G(tubo_('#f4d860'), 835, 330, .75),
  tras=lambda: C(1010, 330, 150, '#ffb060', 'opacity=".35"') + ''.join(G(torta_(), x, y, k) for x, y, k in ((40, 560, 1.5), (600, 560, 1.2), (860, 570, .9))) + P('M-20 560 Q400 530 760 556 T1300 550 V740 H-20Z', '#8a5630') + G(tubo_('#803ac4'), 560, 610, .9) + G(tubo_('#f4d860'), 616, 630, .9) + G(frz_('pequi'), 1050, 632, .72) + G(frz_('araticum'), 1200, 610, .82),
  frente=lambda: P('M-20 636 Q150 604 360 660 T820 700 T1300 690 V740 H-20Z', '#2a1430') + G(frz_('cagaita'), 60, 664, .5) + G(frz_('lobeira'), 168, 672, .52) + G(frz_('banha'), 480, 668, .5)),
 'constituicao-artigo-5': dict(t=['ARTIGO 5º'], z=152, zv=250, lh=1.06, sub='CONSTITUIÇÃO DE 1988  ·  I A XII', cor='#ffce40', bg='radial-gradient(70% 85% at 76% 22%,#1f7a86,transparent 80%),linear-gradient(#071a38,#0f4a52)',
  trasv=lambda: estrelas(90) + G(cflivro_, 335, 300, 1.05, -8) + G(cflivro_, 945, 300, 1.05, 8),
  tras=lambda: estrelas(110) + C(1238, 150, 30, '#f4f0d8') + G(casanoite_, 1160, 690, .72) + G(cflivro_, 560, 560, .62, 8) + G(chv_('#ee4248', 'I'), 600, 96, .5, 30) + G(chv_('#54c878', 'XI'), 1236, 446, .42, -10),
  frente=lambda: P('M-20 636 Q150 604 360 660 T820 700 T1300 694 V740 H-20Z', '#061428') + G(chv_('#ffce40', 'V'), 70, 660, .5, -84) + G(chv_('#40c4e0', 'IX'), 270, 684, .46, -84)),
 'cerrado-morrendo': dict(t=['O CERRADO', 'ESTÁ', 'MORRENDO'], z=112, zv=134, lh=1.06, lhh=1.14, sub='REVISTA DARCY Nº 21', cor='#ffce40', bg='radial-gradient(70% 85% at 76% 22%,#8a4a5c,transparent 80%),linear-gradient(#3a2640,#d8803e)',
  trasv=lambda: C(640, 60, 110, '#ffd27a', 'opacity=".8"') + ''.join(G(torta_(), x, y, k) for x, y, k in ((255, 380, 1.5), (1020, 380, 1.5))) + G(monz_('#ff5a5a', 230), 345, 250, .72) + G(monz_('#ff5a5a', 230), 960, 330, .72),
  tras=lambda: C(1180, 130, 92, '#ffd27a', 'opacity=".55"') + ''.join(G(torta_(), x, y, k) for x, y, k in ((40, 540, 1.5), (620, 520, 1.1), (900, 520, .8))) + P('M-20 540 Q400 510 760 536 T1300 530 V740 H-20Z', '#8a5630') + G(monz_('#ff5a5a', 210), 562, 480, .72, -4) + G(macz_, 1130, 690, .62),
  frente=lambda: P('M-20 630 Q150 600 360 656 T820 700 T1300 694 V740 H-20Z', '#5a321e') + G(raizc_(120), 70, 630, .7) + G(raizc_(120), 330, 650, .6)),
 'gilgamesh': dict(t=['EPOPEIA DE', 'GILGAMESH'], z=130, zv=196, lh=1.08, sub='POEMA DA MESOPOTÂMIA', cor='#ffce40', bg='radial-gradient(70% 85% at 76% 22%,#8a3f6e,transparent 80%),linear-gradient(#2a1c5c,#ec8a4e)',
  trasv=lambda: C(330, 110, 100, '#ffe6a0', 'opacity=".9"') + G(zig9_(), 640, 520, 1.5) + mur9_(500),
  tras=lambda: C(1190, 120, 80, '#ffe6a0', 'opacity=".7"') + G(zig9_(), 930, 600, 1.15) + mur9_(560) + G(tab9_(), 570, 590, .5, -10),
  frentev=lambda: G(tab9_(), 905, 395, .42, 10),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#3a2038') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5)),
 'senhora-minha': dict(t=['SENHORA MINHA,', 'DESDE QUE VOS VI'], z=91, zv=136, lh=1.08, lhh=1.14, sub='AFONSO FERNANDES', cor='#ffce40', bg='radial-gradient(70% 85% at 76% 22%,#c04a78,transparent 80%),linear-gradient(#34225c,#e87874)',
  trasv=lambda: C(230, 150, 84, '#ffecbe', 'opacity=".85"') + G(cast9_(), 640, 560, 1.7),
  tras=lambda: C(1190, 110, 74, '#ffecbe', 'opacity=".6"') + G(cast9_(), 960, 640, 1.25) + P('M-20 600 Q400 570 760 596 T1300 590 V740 H-20Z', '#38504a') + G(cad9_(), 566, 590, .8, -8),
  frentev=lambda: G(cad9_(), 885, 385, .62, 10),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#2c1438') + ''.join(G(ros9_(k), 60 + 84 * j, 690 + 8 * (j % 2), .8) for j, k in enumerate(('#ec6e8c', '#f4e6ec', '#e23c5a', '#ec6e8c')))),
 'estas-noites': dict(t=['ESTAS NOITES', 'TÃO LONGAS'], z=122, zv=164, lh=1.24, lhh=1.14, sub='JUIÃO BOLSEIRO', cor='#ffce40', bg='radial-gradient(70% 85% at 76% 22%,#4a3c8c,transparent 80%),linear-gradient(#101442,#3a2a6a)',
  trasv=lambda: estrelas(80, '#fff') + G(jan9_(), 250, 200, 1.0) + G(jan9_(), 1010, 200, 1.0),
  tras=lambda: estrelas(80, '#fff') + G(jan9_(), 1130, 190, .8) + G(rel9_(), 572, 560, .74),
  frentev=lambda: G(rel9_(), 905, 390, .5),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#0c0e34') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#8c82dc', 5)),
 'dom-fulano': dict(t=['DOM FULANO', 'COVARDE?'], z=122, zv=196, lh=1.06, sub='AFONSO M. DE BESTEIROS', cor='#ffce40', bg='linear-gradient(#5c2840,#f8a054 70%,#aa603c 71%)',
  trasv=lambda: C(1010, 120, 100, '#fff0be', 'opacity=".9"') + P('M-20 500Q200 330 460 460T980 420T1300 480V740H-20Z', '#c8784a') + G(fuj9_(-1), 250, 480, .95) + G(boi9_(), 960, 480, .95),
  tras=lambda: C(1190, 110, 78, '#fff0be', 'opacity=".7"') + P('M-20 520Q200 400 460 490T980 470T1300 510V740H-20Z', '#c8784a') + G(boi9_(), 1090, 690, .72),
  frentev=lambda: G(fuj9_(-1), 905, 470, .5),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#5a2420') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(fuj9_(-1), 556, 690, .62)),
 'maria-peres': dict(t=['MARIA PERES', 'SE CONFESSOU'], z=112, zv=164, lh=1.1, lhh=1.08, sub='FERNÃO VELHO', cor='#ffce40', bg='radial-gradient(70% 85% at 76% 22%,#2c8c84,transparent 80%),linear-gradient(#0c3640,#1c6660)',
  trasv=lambda: G(vit9_(), 230, 170, 1.0) + G(vit9_('#5096e6', '#78d296'), 1050, 170, 1.0),
  tras=lambda: G(vit9_(), 500, 130, .7) + G(vit9_('#5096e6', '#78d296'), 1190, 150, .8) + G(dem9_(), 1130, 560, .72),
  frentev=lambda: G(dem9_(), 905, 390, .62),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#0a2a32') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(vel9_(), 520, 706, .8) + G(vel9_('#ee4248'), 602, 716, .62)),
 'petrarca': dict(t=['BENDITO SEJA O DIA,', 'O MÊS, O ANO'], z=82, zv=112, lh=1.24, lhh=1.34, sub='FRANCESCO PETRARCA', cor='#ffce40', bg='linear-gradient(#5a2e7a,#ffa878 76%,#7a6a60 77%)',
  trasv=lambda: C(1010, 130, 70, '#ffe296') + lav10_(500) + G(cip10_(), 150, 500, 1.1) + G(cip10_(), 1120, 500, 1.2),
  tras=lambda: C(1200, 110, 60, '#ffe296') + lav10_(556) + G(cip10_(), 1240, 560, 1.0),
  frentev=lambda: G(cor10_(), 890, 400, .62),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#2c1844') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(cor10_(), 1090, 590, .62)),
 'mudam-se': dict(t=['MUDAM-SE', 'OS TEMPOS'], z=124, zv=176, lh=1.08, lhh=1.06, sub='LUÍS DE CAMÕES', cor='#ffce40', bg='linear-gradient(90deg,#a8bed6,#dfe9f2 24%,#8cc8e8 50%,#ffd49a 78%,#e08c50)',
  trasv=lambda: G(arv10_(0), 170, 520, 1.3) + G(arv10_(3), 1110, 520, 1.3),
  tras=lambda: P('M-20 560Q300 520 640 556T1300 540V740H-20Z', '#6a9a5a') + G(arv10_(1), 600, 640, .74) + G(arv10_(3), 1196, 640, .95),
  frentev=lambda: G(seta10_(), 900, 400, .62),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#101e48') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(seta10_(), 1086, 600, .5)),
 'desconcerto': dict(t=['AO DESCONCERTO', 'DO MUNDO'], z=98, zv=140, lh=1.12, lhh=1.08, sub='LUÍS DE CAMÕES', cor='#ffce40', bg='radial-gradient(60% 90% at 80% 10%,rgba(255,226,140,.45),transparent 75%),linear-gradient(#3a3e4e,#5a4038 78%,#96643e 79%,#6a4630)',
  trasv=lambda: G(par11_(30), 190, 180, 1.4) + G(par11_(-40), 1090, 200, 1.4),
  tras=lambda: G(par11_(30), 540, 120, .9) + G(par11_(-35), 1210, 480, .8),
  frentev=lambda: G(mun10_(), 885, 400, .62),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#1a1e2a') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(mun10_(), 1112, 566, .66)),
 'soneto18': dict(t=['SONETO', 'XVIII'], z=132, zv=170, lh=1.1, lhh=1.06, sub='WILLIAM SHAKESPEARE', cor='#ffce40', bg='radial-gradient(60% 90% at 78% 8%,rgba(255,214,120,.55),transparent 72%),linear-gradient(#143e68,#de7a3e 82%,#b0323a 83%,#7e2028)',
  trasv=lambda: G(corda18_(0), -100, 330, 1),
  tras=lambda: corda18_(330),
  frentev=lambda: G(sol18_(), 885, 400, .62),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#123254') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(sol18_(), 1162, 600, .47)),
 'caminha': dict(t=['CARTA A EL-REI', 'DOM MANUEL'], z=104, zv=138, lh=1.12, lhh=1.08, sub='PERO VAZ DE CAMINHA', cor='#ffce40', bg='radial-gradient(60% 90% at 80% 8%,rgba(255,240,190,.5),transparent 72%),linear-gradient(#0f5878,#3f9cc0 56%,#1f7698 57%,#14587a)',
  trasv=lambda: G(nau19_(), 880, 300, .0) + P('M-20 600 Q160 420 330 330 Q430 420 620 600 Z', '#3c8060', .8),
  tras=lambda: P('M420 420 Q560 330 640 250 Q720 250 860 400 L900 420 Z', '#3c8060', .55) + ondas_(500, 4, ['#1f7698', '#1a6a8c', '#165e80', '#125274'], 56),
  frentev=lambda: G('<g transform="rotate(7)">' + selo19_() + '</g>', 890, 400, .62),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#e4ceA0') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#fff', 5) + G('<g transform="rotate(7)">' + selo19_() + '</g>', 1166, 576, .62)),
 'ultima': dict(t=['O POETA NA SUA', 'ÚLTIMA HORA', 'DE VIDA'], z=92, zv=118, lh=1.13, lhh=1.12, sub='GREGÓRIO DE MATOS', cor='#ffce40', bg='radial-gradient(60% 90% at 84% 30%,rgba(255,206,120,.42),transparent 70%),linear-gradient(#180c1c,#5a2c2a 78%,#3a201e 79%,#241214)',
  trasv=lambda: '',
  tras=lambda: cort20_(-1, 1280),
  frentev=lambda: G(vela20_(), 950, 470, .56),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#20101a') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(vela20_(), 1196, 640, .47)),
 'vicios': dict(t=['AOS VÍCIOS'], z=140, zv=190, lh=1.1, lhh=1.06, sub='GREGÓRIO DE MATOS', cor='#ffce40', bg='radial-gradient(60% 90% at 80% 20%,rgba(255,60,140,.45),transparent 70%),linear-gradient(#1a143a,#5c2c4c 78%,#ff7a30 79%,#241a3e 80%)',
  trasv=lambda: '',
  tras=lambda: tij21_(0, 60, 1280, 500) + '<path d="M900 0 L1000 0 L1240 560 L700 560Z" fill="#fff" opacity=".10"/>',
  frentev=lambda: G(mic21_(), 930, 420, .72),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#120e2c') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ff3c8c', 5) + G(mic21_(), 1196, 520, .62)),
 'caramurus': dict(t=['AOS CARAMURUS', 'DA BAHIA'], z=96, zv=150, lh=1.1, lhh=1.08, sub='GREGÓRIO DE MATOS', cor='#ffce40', bg='radial-gradient(60% 90% at 80% 20%,rgba(255,150,80,.35),transparent 70%),linear-gradient(#3a2018,#6a3a24 78%,#2a1610)',
  trasv=lambda: '',
  tras=lambda: '<rect x="430" y="40" width="880" height="640" rx="16" fill="#5a1e24"/><rect x="452" y="60" width="860" height="600" rx="8" fill="#38342f"/>' + ''.join(C(470, 100 + 60*k, 7, '#ffce40') for k in range(10)),
  frentev=lambda: G(foto22_(), 900, 290, .66, 5),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#24120c') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(foto22_(), 1190, 568, .33, 6)),
 'muda': dict(t=['O POETA MUDA', 'O SONETO PELA', 'TERCEIRA VEZ'], z=88, zv=118, lh=1.1, lhh=1.06, sub='GREGÓRIO DE MATOS', cor='#ffce40', bg='linear-gradient(#4a2c72,#c8587a 52%,#ffa060 78%,#3a2a5a)',
  trasv=lambda: G(sol23_(110), 1010, 250, 1),
  tras=lambda: G(sol23_(90), 1130, 150, 1) + P('M-20 560 Q300 440 640 540 T1300 500 V740 H-20Z', '#5a4a7a', 'opacity=".75"'),
  frentev=lambda: G(maria23_(), 900, 360, .72),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#241a44') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(maria23_(), 1188, 562, .32)),
 'ladrao': dict(t=['SERMÃO DO', 'BOM LADRÃO'], z=112, zv=165, lh=1.12, lhh=1.12, sub='PADRE ANTÔNIO VIEIRA', cor='#ffce40', bg='radial-gradient(60% 90% at 78% 30%,rgba(255,206,120,.35),transparent 70%),linear-gradient(#0e3450,#1a5a74 60%,#0c2a40)',
  trasv=lambda: '',
  tras=lambda: P('M470 70 L1270 50 L1290 640 L500 660 L480 400Z', '#c8a870', 'opacity=".28"') + L('M560 560 L720 200 L900 480 L1080 150 L1220 420', '#d63c3c', 9, 'stroke-dasharray="26 22" opacity=".7"'),
  frentev=lambda: G(pir24_(), 900, 330, .74),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#081c2c') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(pir24_(), 1170, 575, .37)),
 'soneto7': dict(t=['SONETO VII'], z=150, zv=200, lh=1.1, lhh=1.06, sub='CLÁUDIO MANUEL DA COSTA', cor='#ffce40', bg='linear-gradient(90deg,#78bee6 0 72%,#8a8890 72%)',
  trasv=lambda: G(arv25_(0), 960, 330, .8),
  tras=lambda: P('M-20 520 Q400 460 922 510 V740 H-20Z', '#6cb060') + P('M922 510 Q1100 480 1300 530 V740 H922Z', '#96805f') + G(arv25_(), 800, 560, .9) + G(arv25_(0), 1150, 560, .9) + '<rect x="916" y="0" width="12" height="720" fill="#fff"/>' + C(922, 200, 0, '#fff'),
  frentev=lambda: G(fon25_(), 900, 470, .9),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#16302c') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(fon25_(), 1160, 650, .5)),
 'rio': dict(t=['LEIA A', 'POSTERIDADE,', 'Ó PÁTRIO RIO'], z=88, zv=122, lh=1.12, lhh=1.12, sub='CLÁUDIO MANUEL DA COSTA', cor='#ffce40', bg='linear-gradient(#78bee6,#f4e2b4 62%,#b08454 63%)',
  trasv=lambda: '',
  tras=lambda: P('M-20 480 Q300 300 620 420 T1300 360 V560 H-20Z', '#7ca08c') + cas26_(13, 420, 480) + G(igr26_(), 560, 500, .9) + P('M-20 500 H1300 V560 Q640 540 -20 560Z', '#789650') + P('M-20 540 Q640 510 1300 540 V740 H-20Z', '#b08454'),
  frentev=lambda: G(pep26_() + G(ros26_(), 4, 0, .5), 900, 430, 1.15),
  frente=lambda: P('M-20 640 Q150 612 360 668 T820 704 T1300 700 V740 H-20Z', '#2c2030') + L('M-20 640 Q150 612 360 668 T820 704 T1300 700', '#ffce40', 5) + G(pep26_(), 1180, 610, .55)),
 'peregrina': dict(t=['CANÇÃO', 'PEREGRINA'], z=132, zv=158, lh=1.12, lhh=1.14, sub='GRAÇA GRAÚNA', cor='#ffce40', bg='linear-gradient(#3c1a30,#b04e3c 62%,#84442f 63%)',
  trasv=lambda: '',
  tras=lambda: P('M-20 480 Q300 330 620 430 T1300 380 V560 H-20Z', '#8a5450') + P('M-20 500 Q20 470 60 500 T140 500 T220 500 T300 500 T380 500 T460 500 T540 500 T620 500 T700 500 T780 500 T860 500 T940 500 T1020 500 T1100 500 T1180 500 T1300 500 V580 H-20Z', '#245c48') + P('M-20 560 H1300 V740 H-20Z', '#84442f'),
  frentev=lambda: G(L('M-330 -60 Q0 250 330 -60', '#eed6aa', 10) + peg_(0, -310, -40, .82) + peg_(1, -190, 60, .82) + peg_(2, -62, 104, .82) + peg_(3, 66, 104, .82) + peg_(4, 194, 60, .82) + peg_(5, 314, -40, .82), 870, 440, .47) + G(canp_(), 870, 340, .62),
  frente=lambda: L('M470 500 Q520 640 610 730', '#eed6aa', 9) + peg_(1, 500, 560, .56) + peg_(3, 556, 658, .56) + G(canp_(), 1180, 610, .6)),
 'ogum': dict(t=['OGUM', 'À BEIRA-MAR'], z=122, zv=146, lh=1.12, lhh=1.14, sub='JEFERSON TENÓRIO', cor='#ffce40', bg='linear-gradient(#38286e,#c0707c 60%,#1a6a90 61%)',
  trasv=lambda: '',
  tras=lambda: '<circle cx="820" cy="440" r="120" fill="#ffd890" opacity=".85"/>' + P('M-20 440 H1300 V620 H-20Z', '#1a6a90') + L('M-20 480 Q140 460 300 480 T620 480 T940 480 T1300 480', '#a0d2e0', 6) + L('M-20 530 Q140 510 300 530 T620 530 T940 530 T1300 530', '#7cc0d4', 6) + P('M-20 590 Q640 550 1300 590 V740 H-20Z', '#7a5a4a') + L('M-20 590 Q640 550 1300 590', '#ffffff', 8),
  frentev=lambda: G(ogp_(), 870, 420, .82),
  frente=lambda: G(ogp_(), 1196, 612, .55)),
 'plebiscito': dict(etapa=2, t=['PLEBISCITO'], z=134, zv=196, sub='ARTHUR AZEVEDO', bg='linear-gradient(#2c0e26,#6c1c34 72%,#784a2e 73%)',
  trasv=lambda: '',
  tras=lambda: P('M640 -60 L240 600 H1060Z', '#ffecb4', 'opacity=".14"') + cort27_(),
  frentev=lambda: G(rod27_(), 860, 365, .74) + G(dic27_(), 960, 440, .5, 8),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#3a1c14') + L('M660 676 Q900 640 1300 690', '#e8b854', 5) + G(rod27_(), 428, 232, .98) + G(dic27_(), 588, 300, .74, 9)),
 'eu-so-peco-a-deus': dict(etapa=2, t=['EU SÓ PEÇO', 'A DEUS'], z=112, zv=116, lh=1.02, sub='INQUÉRITO', bg='linear-gradient(#0c1230,#1e3148 62%,#5a2e26 100%)',
  trasv=lambda: '',
  tras=lambda: mata27_() + G(cavl27_(), 336, 268, .62),
  frentev=lambda: G(fuga27_(), 850, 470, 1.0) + G(elo27_(-104, 0) + elo27_(0, 0, q=1) + elo27_(104, 0), 480, 455, .8),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#0b1424') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(fuga27_(), 528, 268, .82)),
 'historias-da-fome': dict(etapa=2, t=['HISTÓRIAS DA', 'FOME NO BRASIL'], z=88, zv=126, lh=1.08, sub='ONU BRASIL · CAMILO TAVARES', bg='linear-gradient(#5a1a2c,#3a101e)',
  trasv=lambda: xad28_(),
  tras=lambda: xad28_(),
  frentev=lambda: G(prat28_(3, 0), 872, 352, .56),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#240a14') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(prat28_(3), 452, 186, .72)),
 'amazonia-sem-garimpo': dict(etapa=2, t=['AMAZÔNIA', 'SEM GARIMPO'], z=108, zv=164, lh=1.06, sub='T. CARVALHO E J. BERNSTEIN', bg='linear-gradient(#123a4c,#0d5560 46%,#0a3e4e 47%,#06202e)',
  trasv=lambda: P('M-400 60 H1700 V760 H-400Z', '#0c4a5c') + mata29_(250),
  tras=lambda: mata29_(),
  frentev=lambda: G(tucu29_(), 868, 418, .54, -5) + G(gota29_(), 356, 400, .62),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#06202e') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(tucu29_(), 556, 170, .6, -5) + G(gota29_(), 312, 158, .66)),
 'canto-do-piaga': dict(etapa=2, t=['O CANTO', 'DO PIAGA'], z=114, zv=158, lh=1.04, sub='GONÇALVES DIAS', bg='linear-gradient(#0c1040,#33255e 48%,#0b2a40 49%)',
  trasv=lambda: mar30_(300),
  tras=lambda: mar30_() + '',
  frentev=lambda: G(nau30_(), 360, 420, .56) + G(paje30_(), 868, 372, .62),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#0b2034') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(nau30_(), 582, 236, .5) + G(paje30_(), 356, 196, .64)),
 'lembranca-de-morrer': dict(etapa=2, t=['LEMBRANÇA', 'DE MORRER'], z=106, lhh=1.24, zv=136, lh=1.16, sub='ÁLVARES DE AZEVEDO', bg='linear-gradient(#0c0f3a,#5a3c80)',
  trasv=lambda: noite31_(1),
  tras=lambda: noite31_() + G(luav31, 640, 112, .8),
  frentev=lambda: G(lira31_(), 880, 388, .62) + G(luav31, 350, 400, .72),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#14122e') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(lira31_(), 430, 148, .5)), 
 'cancao-do-africano': dict(etapa=2, t=['A CANÇÃO', 'DO AFRICANO'], z=104, lhh=1.2, zv=140, lh=1.14, sub='CASTRO ALVES', bg='radial-gradient(circle at 34% 40%,#7a4028,#2a1424 70%)',
  trasv=lambda: noite32_(1),
  tras=lambda: noite32_(),
  frentev=lambda: G(homem32_(), 340, 330, .72) + G(mae32_(), 900, 330, .72) + G(brasa32_(), 620, 470, .8),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#24121c') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(homem32_(), 330, 118, .72) + G(mae32_(), 610, 118, .72) + G(brasa32_(), 472, 244, .62)),
 'matanca': dict(etapa=2, t=['MATANÇA'], z=172, zv=250, lh=1.24, sub='XANGAI E GERALDO AZEVEDO', bg='linear-gradient(#5a2c50,#f0965a 62%)',
  trasv=lambda: clar33_(300),
  tras=lambda: clar33_(),
  frentev=lambda: G(arv33_(), 344, 372, .56) + G(serra33_(), 850, 440, .66),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#2a1a1c') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(arv33_(), 416, 236, .84) + G(serra33_(), 662, 306, .5)),
 'a-queda': dict(etapa=2, t=['A QUEDA'], z=172, zv=262, lh=1.12, sub='GLORIA GROOVE', bg='linear-gradient(#2a0c26,#5a1434 60%,#2a0c26)',
  trasv=lambda: tenda34_(1),
  tras=lambda: tenda34_(),
  frentev=lambda: G(bobo34_(), 330, 400, .74) + G(mestre34_(), 920, 350, .78) + G(cel34_(), 780, 520, .8, 10),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#24101e') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(mestre34_(), 372, 232, .78) + G(bobo34_(), 622, 242, .72)),
 'bras-cubas': dict(etapa=2, t=['MEMÓRIAS PÓSTUMAS', 'DE BRÁS CUBAS'], z=82, lhh=1.24, zv=114, lh=1.18, sub='MACHADO DE ASSIS', bg='linear-gradient(#14123c,#6a4684)',
  trasv=lambda: noite35_(300),
  tras=lambda: noite35_(),
  frentev=lambda: G(caix35_(), 346, 376, .58) + G(bras35_(), 346, 386, .53) + G(lap35_(), 912, 500, .74) + G(borb35_(), 900, 262, .72, 14),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#1a1630') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(caix35_(), 404, 222, .78) + G(bras35_(), 404, 240, .72) + G(lap35_(), 604, 336, .52) + G(borb35_(), 596, 104, .66, 14)),
 'a-cartomante': dict(etapa=2, t=['A CARTOMANTE'], z=132, lhh=1.14, zv=176, lh=1.14, sub='MACHADO DE ASSIS', bg='linear-gradient(#260a2c,#6a1a4c)',
  trasv=lambda: sala36_(330),
  tras=lambda: sala36_(),
  frentev=lambda: G(cartom36_(), 346, 372, .62) + G(cart36_(verso=True), 872, 285, .72, -8) + G(cart36_('V', olho36_()), 950, 300, .84, 8) + G(bilh36_(), 905, 440, .78, -7),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#125456') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(cartom36_(), 390, 226, .84) + G(cart36_(verso=True), 570, 124, .7, -10) + G(cart36_('V', olho36_()), 628, 140, .8, 9) + G(bilh36_(), 592, 296, .74, -7)),
 'o-caso-da-vara': dict(etapa=2, t=['O CASO DA VARA'], z=100, lhh=1.14, zv=152, lh=1.14, sub='MACHADO DE ASSIS', bg='radial-gradient(circle at 34% 40%,#8a2c44,#2a0c28 72%)',
  trasv=lambda: G(renda37_('#c86a72', 18, 4), 640, 260, 1.9),
  tras=lambda: G(renda37_('#c86a72', 18, 4), 440, 236, 1.5),
  frentev=lambda: G(lucr37_(), 352, 352, .74) + G(dami37_(), 916, 352, .70) + G(vara37_(), 640, 466, .92, -3),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#240a1e') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(dami37_(), 584, 214, 1.0) + G(lucr37_(), 372, 232, 1.1) + G(vara37_(), 478, 378, .72, -4)),
 'jacob-patacho': dict(etapa=2, t=['A QUADRILHA DE', 'JACOB PATACHO'], z=96, lhh=1.12, zv=150, lh=1.12, sub='INGLÊS DE SOUSA', bg='linear-gradient(#0b1230,#1d3f66 58%,#123247)',
  trasv=lambda: estrelas(60) + C(900, 60, 62, '#f6eed6') + mata38_(330, '#11404a', 10),
  tras=lambda: estrelas(60) + C(330, 96, 50, '#f6eed6') + mata38_(330, '#11404a', 10),
  frentev=lambda: G(casa38_(), 372, 420, .56) + G(vulto38_(), 916, 320, .72) + G(cand38_(), 640, 470, .7),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#0d2a34') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(casa38_(), 440, 288, .82) + G(vulto38_(), 640, 148, .74)),
 'mal-secreto': dict(etapa=2, t=['MAL SECRETO'], z=136, lhh=1.14, zv=196, lh=1.12, sub='RAIMUNDO CORREIA', bg='linear-gradient(#0a1436,#164f86 55%,#5a1f5c)',
  trasv=lambda: luz39_() + estrelas(40), tras=lambda: luz39_() + estrelas(40),
  frentev=lambda: G(chapa39_(), 350, 356, .74, -5) + G(masc39_(), 936, 330, .86, 8),
  frente=lambda: P('M660 720 V676 Q900 640 1300 690 V740 H660Z', '#0a1a3a') + L('M660 676 Q900 640 1300 690', '#F9D23C', 5) + G(chapa39_(), 388, 214, 1.02, -5) + G(masc39_(), 606, 206, .98, 9)),
 'ismalia': dict(etapa=2, t=['ISMÁLIA'], z=176, lhh=1.14, zv=248, lh=1.12, sub='ALPHONSUS DE GUIMARAENS', bg='linear-gradient(#0a0f36,#5a3a9a 48%,#c07ac0 58%,#231a5c 58.2%,#0b1038)',
  trasv=lambda: estrelas(60), tras=lambda: estrelas(70),
  frentev=lambda: G(lua40_(), 372, 330, .74) + G(torre40_(), 944, 520, .62),
  frente=lambda: P('M640 720 V676 Q900 640 1300 690 V740 H640Z', '#0f1c40') + L('M640 676 Q900 640 1300 690', '#F9D23C', 5) + G(lua40_(), 408, 190, 1.08) + G(torre40_(), 640, 430, .74)),
 'judite-holofernes': dict(etapa=2, t=['<span style="font-size:.6em">JUDITE DECAPITANDO</span>', 'HOLOFERNES'], z=116, lhh=1.12, zv=196, lh=1.1, sub='ARTEMISIA GENTILESCHI', bg='linear-gradient(115deg,#6b4a26 0%,#3a2016 30%,#150a10 62%,#3c0f1c)',
  trasv=lambda: P('M-200 -300 L200 -300 L1100 900 L200 900Z', '#ffd68c', 'opacity=".16"'), tras=lambda: P('M200 -20 L420 -20 L1300 740 L500 740Z', '#ffd68c', 'opacity=".16"'),
  frentev=lambda: G(quadro41_(), 366, 330, .72, -4) + G(paleta41_(), 930, 452, .56, 8),
  frente=lambda: P('M640 720 V676 Q900 640 1300 690 V740 H640Z', '#1c0c12') + L('M640 676 Q900 640 1300 690', '#F9D23C', 5) + G(quadro41_(), 392, 172, .8, -4) + G(paleta41_(), 628, 232, .72, 8)),
 'o-pulso': dict(etapa=2, t=['O PULSO'], z=176, lhh=1.14, zv=250, lh=1.12, sub='TITÃS', bg='linear-gradient(#3a0820,#8c1a42)',
  trasv=lambda: ret42_() + ecg42_(430, 16, 170), tras=lambda: ret42_() + ecg42_(330, 13, 130),
  frentev=lambda: G(corz42_(), 372, 380, .72) + G(etq42_('GRIPE', 150), 930, 270, .9, 8) + G(etq42_('RANCOR', 176, '#ffb072'), 926, 360, .9, -6) + G(etq42_('ANEMIA', 172, '#bfeee6'), 930, 450, .9, 5),
  frente=lambda: P('M640 720 V676 Q900 640 1300 690 V740 H640Z', '#240814') + L('M640 676 Q900 640 1300 690', '#F9D23C', 5) + G(corz42_(), 396, 214, 1.0) + G(etq42_('GRIPE', 150), 640, 74, .92, 8) + G(etq42_('RANCOR', 176, '#ffb072'), 630, 176, .92, -6) + G(etq42_('ANEMIA', 172, '#bfeee6'), 636, 278, .92, 5)),
 'farinha': dict(etapa=2, t=['FARINHA'], z=184, lhh=1.14, zv=262, lh=1.12, sub='DJAVAN', bg='radial-gradient(circle at 40% 40%,#c8402f,#7a1522 62%,#3c0a18)',
  trasv=xad43_, tras=xad43_,
  frentev=lambda: G(saco43_(), 366, 480, .74, -4) + G(macax43_(), 896, 440, .80, 6),
  frente=lambda: P('M640 720 V676 Q900 640 1300 690 V740 H640Z', '#2c0a14') + L('M640 676 Q900 640 1300 690', '#F9D23C', 5) + G(saco43_(), 366, 318, .96, -6) + G(macax43_(), 600, 212, 1.06, 5)),
 'jack-soul': dict(etapa=2, t=['JACK SOUL', 'BRASILEIRO'], z=128, lhh=1.12, zv=196, lh=1.1, sub='LENINE', bg='radial-gradient(circle at 40% 42%,#8a1f86,#3a1470 60%,#180a3c)',
  trasv=raios44_, tras=raios44_,
  frentev=lambda: G(vin44_(), 344, 430, .74) + G(nota44_('#F9D23C'), 372, 300, 1.0, 8) + G(pand44_(), 912, 440, .72, 8),
  frente=lambda: P('M640 720 V676 Q900 640 1300 690 V740 H640Z', '#150832') + L('M640 676 Q900 640 1300 690', '#F9D23C', 5) + G(vin44_(), 352, 168, 1.0) + G(nota44_('#F9D23C'), 262, 94, 1.0, -10) + G(pand44_(), 594, 172, .9, 6)),
 'la-traviata': dict(etapa=2, t=['LA TRAVIATA', 'BRINDISI'], z=106, lhh=1.14, zv=158, lh=1.12, sub='GIUSEPPE VERDI', bg='#8a142e',
  tras=cort45_, trasv=lambda: '<rect x="-560" y="-900" width="2500" height="2600" fill="#8a142e"/>' + cort45_(),
  frentev=lambda: G(duo45_(), 352, 430, .78) + G(cam45_(), 930, 470, .95) + G(nota44_('#F9D23C'), 905, 330, .9, 8),
  frente=lambda: P('M640 720 V676 Q900 640 1300 690 V740 H640Z', '#3c0a1c') + L('M640 676 Q900 640 1300 690', '#F9D23C', 5) + G(duo45_(), 440, 196, .6) + G(cam45_(), 606, 214, .62) + G(nota44_('#F9D23C'), 272, 190, 1.0, -10)),
 'sinfonia-40': dict(etapa=2, t=['SINFONIA Nº 40', '1º MOVIMENTO'], z=92, lhh=1.16, zv=150, lh=1.14, sub='MOZART', bg='linear-gradient(#1c1250,#3c1a78 55%,#5a1e58)',
  tras=fund46_, trasv=lambda: '<rect x="-560" y="-900" width="2500" height="2600" fill="#2a1664"/>' + fund46_(),
  frentev=lambda: G(mot46_(), 350, 440, .5) + G(nota44_('#F9D23C'), 925, 330, 1.1, 8) + G(nota44_('#40c4e0'), 940, 450, .9, -8),
  frente=lambda: P('M640 720 V676 Q900 640 1300 690 V740 H640Z', '#180c3a') + L('M640 676 Q900 640 1300 690', '#F9D23C', 5) + G(mot46_(), 440, 236, .82)),
 'povoada': dict(etapa=2, t=['POVOADA'], z=150, zv=240, lh=1.14, sub='SUED NUNES', bg='linear-gradient(#b8322e,#f0903c 60%,#8a3e2a)',
  tras=solp_, trasv=lambda: '<rect x="-560" y="-900" width="2500" height="2600" fill="#b8402e"/>' + solp_(),
  frentev=lambda: G(perfil_('pw'), 385, 345, .38),
  frente=lambda: P('M640 720 V676 Q900 640 1300 690 V740 H640Z', '#4a1e22') + L('M640 676 Q900 640 1300 690', '#F9D23C', 5) + G(perfil_(), 445, 232, .46)),
 'teto-sao-francisco': dict(etapa=2, t=['SÃO FRANCISCO', '<span style="font-size:.72em">O TETO DE OURO PRETO</span>'], z=104, lhh=1.14, zv=148, lh=1.08, sub='MESTRE ATAÍDE', bg='#5b93c4',
  tras=lambda: _tt47(-400, -310, 1680) + '<linearGradient id="g47"><stop offset="0" stop-color="#0b1c34" stop-opacity="0"/><stop offset=".3" stop-color="#0b1c34" stop-opacity=".55"/></linearGradient><rect x="600" y="-10" width="700" height="760" fill="url(#g47)"/><linearGradient id="h47" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1626" stop-opacity="0"/><stop offset=".45" stop-color="#0b1626" stop-opacity=".8"/></linearGradient><rect x="200" y="300" width="1100" height="440" fill="url(#h47)"/>', trasv=lambda: '<rect x="-560" y="-900" width="2500" height="2600" fill="#234a78"/>' + _tt47(-360, -300, 2000, 'opacity=".55"'),
  frentev=lambda: G(med47_(800, 462, 106, 1.2, 'a'), 392, 392) + G(med47_(506, 396, 86, 1.25, 'b'), 918, 410),
  frente=lambda: P('M640 720 V676 Q900 640 1300 690 V740 H640Z', '#0b1626') + L('M640 676 Q900 640 1300 690', '#F9D23C', 5)),
}

COR = {2: '#F9D23C', 3: '#ff5340'}; TIN = '#071420'
_lg = lambda d: f'border-radius:50%;border:4px solid #fff;background:#fff url(data:image/png;base64,{b64("logo_unb.png")}) no-repeat;width:{d}px;height:{d}px;background-size:{d*1.24:.0f}px {d*1.2:.0f}px;background-position:{-d*.155:.0f}px {-d*.095:.0f}px'
def html2(o, faixa):
    """capa 16:9 do PAS 2 e do PAS 3"""
    e = o['etapa']; c = COR[e]; svg = lambda s, z: f'<svg style="z-index:{z}" viewBox="0 0 1280 720" width="1280" height="720">{s}</svg>'
    return f'''<meta charset="utf-8"><style>*{{margin:0;box-sizing:border-box}}body{{width:1280px;height:720px;overflow:hidden;position:relative;background:{o["bg"]};font-family:Poppins;color:#fff}}svg{{position:absolute;left:0;top:0}}
.f{{position:absolute;z-index:2;left:640px;top:26px;height:734px;filter:drop-shadow(0 0 20px rgba(2,4,14,.75)) drop-shadow(0 8px 14px rgba(2,4,14,.6))}}
.b{{position:absolute;z-index:5;left:0;top:0;width:232px;height:720px;background:{c};clip-path:polygon(0 0,100% 0,84% 100%,0 100%);color:{TIN};text-align:center;font-family:Anton}}.b>*{{position:absolute;left:8px;width:196px}}.b .lg{{{_lg(104)};left:56px;top:24px}}.b .p{{top:130px;font-size:90px;line-height:1.1}}.b .n{{top:214px;left:4px;font-size:360px;line-height:1.06}}.b .e{{top:612px;left:6px;width:188px;font-size:42px;line-height:1.3}}
.bd{{position:absolute;z-index:6;inset:0;border:10px solid {c}}}
.t{{position:absolute;z-index:4;left:234px;bottom:48px;font-family:Anton;white-space:nowrap;-webkit-text-stroke:14px {TIN};paint-order:stroke fill;filter:drop-shadow(0 8px 10px rgba(0,0,0,.6))}}.t div{{font-size:{o["z"]}px;line-height:{o.get("lhh", 1.14)}}}.t small{{display:block;font-size:{52 if len(o["sub"]) < 20 else 42}px;color:{c};line-height:1.24;-webkit-text-stroke:10px {TIN}}}
.x{{display:inline-block;margin-top:14px;-webkit-text-stroke:0;font-size:44px;line-height:1;background:{c};color:{TIN};padding:12px 26px 15px;border-radius:12px}}.d{{position:absolute;z-index:4;left:222px;bottom:17px;font-size:16px;font-weight:500;color:#e6edf8;text-shadow:0 1px 4px #000}}</style>
{svg(o["tras"](), 0)}<img class="f" src="data:image/png;base64,{b64("professor-sem-fundo.png")}">{svg(o["frente"](), 3)}<div class="b"><i class="lg"></i><span class="p">PAS</span><span class="n">{e}</span><span class="e">{e}ª ETAPA</span></div><div class="bd"></div>
<div class="t">{"".join(f"<div>{l}</div>" for l in o["t"])}<small>{o["sub"]}</small><span class="x">{faixa}</span></div><div class="d">material de estudo independente, sem vínculo com a UnB</div>'''
def html2_v(o, faixa):
    """capa vertical do PAS 2 e do PAS 3 (o que importa fica entre y=260 e y=1640)"""
    e = o['etapa']; c = COR[e]; svg = lambda s, z: f'<svg style="position:absolute;left:-330px;top:800px;z-index:{z}" viewBox="0 0 1280 720" width="1740" height="979" overflow="visible">{s}</svg>'
    return f'''<meta charset="utf-8"><style>*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;position:relative;background:{o["bg"]};font-family:Poppins;color:#fff}}
.f{{position:absolute;z-index:2;left:75px;top:900px;width:930px;filter:drop-shadow(0 0 26px rgba(2,4,14,.8))}}.g{{position:absolute;z-index:3;left:0;right:0;top:1380px;bottom:0;background:linear-gradient(transparent,{TIN} 62%)}}
.b{{position:absolute;z-index:4;left:0;top:0;width:1080px;height:590px;background:{c};clip-path:polygon(0 0,100% 0,100% 88%,0 100%);color:{TIN};font-family:Anton}}.b>*{{position:absolute}}.b .lg{{{_lg(150)};left:64px;top:276px}}.b .p{{left:236px;top:236px;font-size:230px;line-height:1}}.b .n{{left:592px;top:196px;font-size:310px;line-height:1}}.b .e{{left:800px;top:276px;font-size:88px;line-height:1.06}}
.bd{{position:absolute;z-index:6;inset:0;border:16px solid {c}}}
.t{{position:absolute;z-index:4;left:30px;right:30px;top:596px;text-align:center;font-family:Anton;line-height:{o.get("lh", 1.1)};white-space:nowrap;-webkit-text-stroke:18px {TIN};paint-order:stroke fill;filter:drop-shadow(0 8px 10px rgba(0,0,0,.6))}}.t small{{display:block;font-size:66px;margin-top:4px;color:{c};-webkit-text-stroke:13px {TIN}}}
.x{{position:absolute;z-index:5;left:90px;right:90px;top:1478px;text-align:center;font:400 80px/1 Anton;padding:20px 0 26px;background:{c};color:{TIN};border-radius:18px}}.d{{position:absolute;z-index:4;left:0;right:0;top:1632px;text-align:center;font-size:27px;font-weight:500;color:#e6edf8}}</style>
{svg(o.get("trasv", o["tras"])(), 0)}<img class="f" src="data:image/png;base64,{b64("professor-sem-fundo.png")}"><div class="g"></div>{svg(o["frentev"](), 3) if "frentev" in o else ""}<div class="b"><i class="lg"></i><span class="p">PAS</span><span class="n">{e}</span><span class="e">{e}ª<br>ETAPA</span></div><div class="bd"></div>
<div class="t">{"".join(f'<div style="font-size:{o.get("zv", 200)}px">{l}</div>' for l in o["t"])}<small>{o["sub"]}</small></div><div class="x">{faixa}</div><div class="d">material de estudo independente, sem vínculo com a UnB</div>'''

def html(o, faixa='ANÁLISE COMPLETA'):
    if o.get('etapa', 1) > 1: return html2(o, faixa)
    tit = ''.join(f'<div style="font-size:{o["z"]}px">{l}</div>' for l in o['t'])
    svg = lambda s, z: f'<svg style="z-index:{z}" viewBox="0 0 1280 720" width="1280" height="720">{s}</svg>'
    return f'''<meta charset="utf-8"><style>*{{margin:0;box-sizing:border-box}}body{{width:1280px;height:720px;overflow:hidden;position:relative;background:{o["bg"]};font-family:Poppins;color:#fff}}
svg,.f{{position:absolute;left:0;top:0}}.f{{z-index:2;left:-62px;top:34px;height:726px;filter:drop-shadow(0 0 20px rgba(2,4,14,.75)) drop-shadow(0 8px 14px rgba(2,4,14,.6))}}
.sb{{position:absolute;inset:0;z-index:1;background:radial-gradient(48% 62% at 74% 50%,rgba(4,6,18,.62),transparent)}}
.t{{position:absolute;z-index:4;left:640px;right:26px;top:26px;bottom:20px;display:flex;flex-direction:column;align-items:center}}
.s{{display:flex;align-items:center;gap:12px;font:400 44px/1 Anton}}.s i{{width:86px;height:86px;border-radius:50%;border:3px solid #fff;background:#fff url(data:image/png;base64,{b64("logo_unb.png")}) no-repeat;background-size:107px 103px;background-position:-13px -8px}}
.s p{{display:flex;border-radius:12px;overflow:hidden;border:4px solid #080a18}}.s span{{padding:11px 18px 13px;background:#6a3df0;white-space:nowrap}}.s span:first-child{{background:#F9D23C;color:#080a18}}
.n{{flex:1;display:flex;flex-direction:column;justify-content:center;text-align:center;font-family:Anton;line-height:{o.get("lhh", 1.12)};white-space:nowrap;-webkit-text-stroke:14px #080a18;paint-order:stroke fill;filter:drop-shadow(0 8px 10px rgba(0,0,0,.6))}}
.n small{{font-size:{54 if len(o["sub"]) < 20 else 47}px;color:{o["cor"]};-webkit-text-stroke:10px #080a18;paint-order:stroke fill;margin-top:4px}}
.x{{align-self:flex-start;margin-left:14px;font:400 46px/1 Anton;padding:14px 30px 17px;background:#080a18;border-top:6px solid {o["cor"]};transform:skewX(-8deg)}}.x b{{font-weight:400;display:block;transform:skewX(8deg)}}
.d{{align-self:flex-start;margin:12px 0 0 14px;font-size:17px;font-weight:500;color:#dfe6fa;text-shadow:0 1px 4px #000}}</style>
{svg(o["tras"](), 0)}<div class="sb"></div><img class="f" src="data:image/png;base64,{b64("professor-sem-fundo.png")}">{svg(o["frente"](), 3)}
<div class="t"><div class="s"><i></i><p><span>PAS {o.get("etapa", 1)}</span><span>UnB · {o.get("etapa", 1)}ª ETAPA</span></p></div><div class="n">{tit}<small>{o["sub"]}</small></div><div class="x"><b>{faixa}</b></div><div class="d">material de estudo independente, sem vínculo com a UnB</div></div>'''

def html_v(o, faixa):
    if o.get('etapa', 1) > 1: return html2_v(o, faixa)
    k = 1080 / 1280; tit = ''.join(f'<div style="font-size:{o.get("zv") or min(o["z"] * 1.28, 300):.0f}px">{l}</div>' for l in o['t'])
    svg = lambda s, z: f'<svg style="position:absolute;left:-330px;top:800px;z-index:{z}" viewBox="0 0 1280 720" width="1740" height="979" overflow="visible">{s}</svg>'
    return f'''<meta charset="utf-8"><style>*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;position:relative;background:{o["bg"]};font-family:Poppins;color:#fff}}
.f{{position:absolute;z-index:2;left:75px;top:900px;width:930px;filter:drop-shadow(0 0 26px rgba(2,4,14,.8))}}.g{{position:absolute;z-index:3;left:0;right:0;top:1380px;bottom:0;background:linear-gradient(transparent,#060918 62%)}}
.t{{position:absolute;z-index:4;left:40px;right:40px;top:262px;display:flex;flex-direction:column;align-items:center}}
.s{{display:flex;align-items:center;gap:16px;font:400 62px/1 Anton}}.s i{{width:122px;height:122px;border-radius:50%;border:4px solid #fff;background:#fff url(data:image/png;base64,{b64("logo_unb.png")}) no-repeat;background-size:151px 146px;background-position:-18px -11px}}
.s p{{display:flex;border-radius:16px;overflow:hidden;border:5px solid #080a18}}.s span{{padding:16px 25px 19px;background:#6a3df0;white-space:nowrap}}.s span:first-child{{background:#F9D23C;color:#080a18}}
.n{{margin-top:26px;text-align:center;font-family:Anton;line-height:{o.get("lh", 1.04)};white-space:nowrap;-webkit-text-stroke:18px #080a18;paint-order:stroke fill;filter:drop-shadow(0 8px 10px rgba(0,0,0,.6))}}.n small{{display:block;font-size:66px;margin-top:6px;color:{o["cor"]};-webkit-text-stroke:13px #080a18;paint-order:stroke fill}}
.x{{position:absolute;z-index:4;left:90px;right:90px;top:1478px;text-align:center;font:400 80px/1 Anton;padding:20px 0 26px;background:#080a18;border-top:9px solid {o["cor"]};transform:skewX(-8deg)}}.x b{{font-weight:400;display:block;transform:skewX(8deg)}}
.d{{position:absolute;z-index:4;left:0;right:0;top:1632px;text-align:center;font-size:27px;font-weight:500;color:#dfe6fa}}</style>
{svg(o.get("trasv", o["tras"])(), 0)}<img class="f" src="data:image/png;base64,{b64("professor-sem-fundo.png")}"><div class="g"></div>{svg(o["frentev"](), 3) if "frentev" in o else ""}
<div class="t"><div class="s"><i></i><p><span>PAS {o.get("etapa", 1)}</span><span>UnB · {o.get("etapa", 1)}ª ETAPA</span></p></div><div class="n">{tit}<small>{o["sub"]}</small></div></div><div class="x"><b>{faixa}</b></div><div class="d">material de estudo independente, sem vínculo com a UnB</div>'''

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        g = p.chromium.launch().new_page(viewport={'width': 1280, 'height': 720})
        for k in sys.argv[2:] or OBRAS:
            g.set_content(html(OBRAS[k])); g.wait_for_timeout(300); g.screenshot(path=f'{out}/{k}.png')
            im = Image.open(f'{out}/{k}.png').convert('RGB'); im.save(f'{out}/{k}.jpg', quality=93); im.resize((640, 360), Image.LANCZOS).save(f'{out}/{k}.webp', quality=84); os.remove(f'{out}/{k}.png')
            g.set_content(html(OBRAS[k], 'RESUMO')); g.wait_for_timeout(300); g.screenshot(path=f'{out}/{k}-resumo.jpg', type='jpeg', quality=93)
            g.set_viewport_size({'width': 1080, 'height': 1920}); g.set_content(html_v(OBRAS[k], os.environ.get('FAIXA', 'EXPLICADA EM 4 MINUTOS'))); g.wait_for_timeout(300); g.screenshot(path=f'{out}/{k}-tiktok.jpg', type='jpeg', quality=93); g.set_viewport_size({'width': 1280, 'height': 720})
