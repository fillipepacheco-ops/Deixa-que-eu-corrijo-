# Capas 16:9 das obras com a foto do professor (sem fundo e sem amarelo atrás dele).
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

OBRAS = {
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
}

def html(o, faixa='ANÁLISE COMPLETA'):
    tit = ''.join(f'<div style="font-size:{o["z"]}px">{l}</div>' for l in o['t'])
    svg = lambda s, z: f'<svg style="z-index:{z}" viewBox="0 0 1280 720" width="1280" height="720">{s}</svg>'
    return f'''<meta charset="utf-8"><style>*{{margin:0;box-sizing:border-box}}body{{width:1280px;height:720px;overflow:hidden;position:relative;background:{o["bg"]};font-family:Poppins;color:#fff}}
svg,.f{{position:absolute;left:0;top:0}}.f{{z-index:2;left:-62px;top:34px;height:726px;filter:drop-shadow(0 0 20px rgba(2,4,14,.75)) drop-shadow(0 8px 14px rgba(2,4,14,.6))}}
.sb{{position:absolute;inset:0;z-index:1;background:radial-gradient(48% 62% at 74% 50%,rgba(4,6,18,.62),transparent)}}
.t{{position:absolute;z-index:4;left:640px;right:26px;top:26px;bottom:20px;display:flex;flex-direction:column;align-items:center}}
.s{{display:flex;align-items:center;gap:12px;font:400 44px/1 Anton}}.s i{{width:86px;height:86px;border-radius:50%;border:3px solid #fff;background:#fff url(data:image/png;base64,{b64("logo_unb.png")}) no-repeat;background-size:107px 103px;background-position:-13px -8px}}
.s p{{display:flex;border-radius:12px;overflow:hidden;border:4px solid #080a18}}.s span{{padding:11px 18px 13px;background:#6a3df0;white-space:nowrap}}.s span:first-child{{background:#F9D23C;color:#080a18}}
.n{{flex:1;display:flex;flex-direction:column;justify-content:center;text-align:center;font-family:Anton;line-height:1.12;white-space:nowrap;-webkit-text-stroke:14px #080a18;paint-order:stroke fill;filter:drop-shadow(0 8px 10px rgba(0,0,0,.6))}}
.n small{{font-size:{54 if len(o["sub"]) < 20 else 47}px;color:{o["cor"]};-webkit-text-stroke:10px #080a18;paint-order:stroke fill;margin-top:4px}}
.x{{align-self:flex-start;margin-left:14px;font:400 46px/1 Anton;padding:14px 30px 17px;background:#080a18;border-top:6px solid {o["cor"]};transform:skewX(-8deg)}}.x b{{font-weight:400;display:block;transform:skewX(8deg)}}
.d{{align-self:flex-start;margin:12px 0 0 14px;font-size:17px;font-weight:500;color:#dfe6fa;text-shadow:0 1px 4px #000}}</style>
{svg(o["tras"](), 0)}<div class="sb"></div><img class="f" src="data:image/png;base64,{b64("professor-sem-fundo.png")}">{svg(o["frente"](), 3)}
<div class="t"><div class="s"><i></i><p><span>PAS 1</span><span>UnB · 1ª ETAPA</span></p></div><div class="n">{tit}<small>{o["sub"]}</small></div><div class="x"><b>{faixa}</b></div><div class="d">material de estudo independente, sem vínculo com a UnB</div></div>'''

def html_v(o, faixa):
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
{svg(o.get("trasv", o["tras"])(), 0)}<img class="f" src="data:image/png;base64,{b64("professor-sem-fundo.png")}"><div class="g"></div>
<div class="t"><div class="s"><i></i><p><span>PAS 1</span><span>UnB · 1ª ETAPA</span></p></div><div class="n">{tit}<small>{o["sub"]}</small></div></div><div class="x"><b>{faixa}</b></div><div class="d">material de estudo independente, sem vínculo com a UnB</div>'''

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        g = p.chromium.launch().new_page(viewport={'width': 1280, 'height': 720})
        for k in sys.argv[2:] or OBRAS:
            g.set_content(html(OBRAS[k])); g.wait_for_timeout(300); g.screenshot(path=f'{out}/{k}.png')
            im = Image.open(f'{out}/{k}.png').convert('RGB'); im.save(f'{out}/{k}.jpg', quality=93); im.resize((640, 360), Image.LANCZOS).save(f'{out}/{k}.webp', quality=84); os.remove(f'{out}/{k}.png')
            g.set_content(html(OBRAS[k], 'RESUMO')); g.wait_for_timeout(300); g.screenshot(path=f'{out}/{k}-resumo.jpg', type='jpeg', quality=93)
            g.set_viewport_size({'width': 1080, 'height': 1920}); g.set_content(html_v(OBRAS[k], os.environ.get('FAIXA', 'EXPLICADA EM 4 MINUTOS'))); g.wait_for_timeout(300); g.screenshot(path=f'{out}/{k}-tiktok.jpg', type='jpeg', quality=93); g.set_viewport_size({'width': 1280, 'height': 720})
