"""Gera as figuras (SVG em linha) da apostila de Geografia do PAS 1.
Mapas desenhados a partir de dados abertos: Natural Earth (domínio público), limites de placas PB2002 (Bird, 2003),
estados do Brasil (malha do IBGE) e biomas (IBGE, 2019). Ilustrações e gráficos desenhados aqui."""
import json, glob, math
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union

D = '/home/claude/dados/'
F = {}
FONT = 'font-family="Inter,Poppins,Arial,sans-serif"'
AZ, VD, AM, RS, MAR, AGUA, TERRA = '#5DC5E2', '#1BA65E', '#EFE61F', '#E72F77', '#0E1A3A', '#BFE6F3', '#F3EBD8'


def svg(w, h, body, label):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}" {FONT} '
            f'style="width:100%;height:auto;display:block">{body}</svg>')


def fig(nome, w, h, body, label, cap, mw=None):
    st = f' style="max-width:{mw}%;margin-left:auto;margin-right:auto"' if mw else ''
    F[nome] = f'<figure class="fig"><div{st}>{svg(w, h, body, label)}</div><figcaption>{cap}</figcaption></figure>'


def T(x, y, s, size=13, fill='#111', anchor='middle', weight=600, extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{s}</text>'


def seta(nome, cor):
    return (f'<defs><marker id="{nome}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{cor}"/></marker></defs>')


# ---------- projeções ----------
def proj_br(lon, lat):
    k = 11.0
    return ((lon + 75) * k * math.cos(math.radians(15)), (7 - lat) * k)


def proj_w(lon, lat):
    k = 1.55
    return ((lon + 180) * k, (84 - lat) * k)


def path(g, P):
    out = []
    def ring(cs):
        pts = [P(x, y) for x, y in cs]
        return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + 'Z'
    def line(cs):
        pts = [P(x, y) for x, y in cs]
        return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    gs = getattr(g, 'geoms', [g])
    for p in gs:
        if p.geom_type == 'Polygon':
            out.append(ring(p.exterior.coords))
            for i in p.interiors:
                out.append(ring(i.coords))
        elif p.geom_type == 'LineString':
            out.append(line(p.coords))
        elif p.geom_type in ('MultiPolygon', 'MultiLineString', 'GeometryCollection'):
            out.append(path(p, P))
    return ''.join(out)


paises50 = json.load(open(D + 'ne_50m_admin_0_countries.geojson'))['features']
paises110 = json.load(open(D + 'ne_110m_admin_0_countries.geojson'))['features']
BBR = box(-75, -35, -32, 7)


def pais(nome, feats=paises50):
    for f in feats:
        if f['properties'].get('ADMIN') == nome or f['properties'].get('NAME') == nome:
            return shape(f['geometry'])


BRASIL = pais('Brazil').simplify(0.04)
vizinhos = unary_union([shape(f['geometry']) for f in paises50 if f['properties']['ADMIN'] != 'Brazil' and shape(f['geometry']).intersects(BBR)]).intersection(BBR).simplify(0.05)
ufs = {f['properties']['sigla']: shape(f['geometry']).buffer(0).simplify(0.09) for f in json.load(open(D + 'br-uf.geojson'))['features']}
BW, BH = 490, 460


def base_br(cor_br='#fff', viz=True):
    s = f'<rect width="{BW}" height="{BH}" fill="{AGUA}"/>'
    if viz:
        s += f'<path d="{path(vizinhos, proj_br)}" fill="#E4E1D8" stroke="#bbb" stroke-width=".5"/>'
    if cor_br:
        s += f'<path d="{path(BRASIL, proj_br)}" fill="{cor_br}" stroke="#555" stroke-width=".8"/>'
    return s


def ponto(lon, lat, rot, dx=8, dy=4, cor=RS, anchor='start', size=12, r=4.5):
    x, y = proj_br(lon, lat)
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{cor}" stroke="#fff" stroke-width="1.5"/>' + T(x + dx, y + dy, rot, size, '#111', anchor, 700, 'paint-order="stroke" stroke="#fff" stroke-width="3"')


def legenda(items, x, y, w=14, dy=20, size=12):
    s = ''
    for i, (cor, txt) in enumerate(items):
        s += f'<rect x="{x}" y="{y + i * dy}" width="{w}" height="{w}" rx="3" fill="{cor}" stroke="#555" stroke-width=".5"/>' + T(x + w + 6, y + i * dy + w - 2, txt, size, '#111', 'start', 600)
    return s


# =============== CAP 00: paisagem como acumulação de tempos ===============
b = '<rect width="520" height="250" fill="#DFF1F7"/>'
b += '<path d="M0 150 Q80 60 170 120 T330 110 T520 95 L520 250 L0 250Z" fill="#9CCB8A"/>'  # morro
b += ''.join(f'<rect x="{x}" y="{y}" width="14" height="10" fill="#E9E2CF" stroke="#999" stroke-width=".5"/>' for x, y in [(60,112),(78,104),(96,110),(114,100),(88,92),(70,96),(130,108)])  # casas no morro
b += '<rect x="330" y="40" width="46" height="150" fill="#9BA7B8"/><rect x="384" y="70" width="40" height="120" fill="#B5BFCC"/><rect x="430" y="20" width="50" height="170" fill="#8592A6"/>'
b += ''.join(f'<rect x="{x}" y="{y}" width="8" height="8" fill="#E8F3FA"/>' for x in (338, 352, 364, 392, 406, 440, 456, 468) for y in range(50, 180, 18) if not (x < 384 and y < 45) and not (384 <= x < 430 and y < 75))
b += '<rect x="40" y="160" width="130" height="60" fill="#F2E3B3" stroke="#8a6d3b"/><path d="M32 162 L105 128 L178 162Z" fill="#C0583C"/>'
b += ''.join(f'<rect x="{x}" y="175" width="16" height="26" fill="#3d6c8f"/>' for x in (55, 85, 115, 145))
b += '<rect x="96" y="196" width="18" height="24" fill="#6b4a2b"/>'
b += '<rect x="0" y="220" width="520" height="30" fill="#7a7a7a"/><path d="M0 235 H520" stroke="#fff" stroke-dasharray="14 10" stroke-width="2"/>'
b += '<path d="M180 200 Q330 150 520 175 L520 188 Q330 165 180 212Z" fill="#c9c9c9" stroke="#888"/>' + ''.join(f'<rect x="{x}" y="{185 - (x - 230) * 0.08:.0f}" width="9" height="{40 + (x - 230) * 0.08:.0f}" fill="#aaa"/>' for x in (230, 330, 430))
b += '<rect x="250" y="168" width="22" height="10" rx="3" fill="#E72F77"/><rect x="400" y="170" width="22" height="10" rx="3" fill="#1BA65E"/>'
b += T(105, 245, 'casarão colonial (séc. XVIII)', 11, '#fff') + T(400, 15, 'séc. XXI: prédios e viaduto', 11, '#222') + T(110, 85, 'ocupação do morro', 11, '#1d4a18')
fig('paisagem', 520, 250, b, 'Ilustração de paisagem urbana com casarão colonial, morro ocupado, prédios e viaduto',
    'Ilustração: a mesma paisagem reúne formas de épocas diferentes (as “rugosidades” de Milton Santos). O casarão colonial convive com o viaduto e os prédios, e a ocupação do morro conta a história da expansão urbana.')

# =============== CAP 01: mapa-múndi com linhas e Brasil ===============
WW, WH = 558, 225
mundo = unary_union([shape(f['geometry']) for f in paises110 if f['properties']['ADMIN'] != 'Antarctica']).simplify(0.4)
br110 = pais('Brazil', paises110)
b = f'<rect width="{WW}" height="{WH}" fill="{AGUA}"/><path d="{path(mundo, proj_w)}" fill="#E8E2D0" stroke="#999" stroke-width=".4"/>'
b += f'<path d="{path(br110, proj_w)}" fill="{VD}" stroke="#0b5" stroke-width=".6"/>'
for lat, nome, cor, dash in [(0, 'Equador 0°', RS, ''), (23.44, 'Trópico de Câncer', '#444', '6 4'), (-23.44, 'Trópico de Capricórnio', '#444', '6 4'), (66.56, 'Círculo Polar Ártico', '#2a6f97', '3 3'), (-66.56, '', '#2a6f97', '3 3')]:
    _, y = proj_w(0, lat)
    if 0 < y < WH:
        b += f'<line x1="0" y1="{y:.1f}" x2="{WW}" y2="{y:.1f}" stroke="{cor}" stroke-width="1.4" stroke-dasharray="{dash}"/>' + T(WW - 4, y - 3, nome, 10, cor, 'end', 700)
x0, _ = proj_w(0, 0)
b += f'<line x1="{x0:.1f}" y1="0" x2="{x0:.1f}" y2="{WH}" stroke="{MAR}" stroke-width="1.4"/>' + T(x0 + 4, 12, 'Greenwich 0°', 10, MAR, 'start', 700)
b += T(proj_w(-52, -10)[0], proj_w(-52, -10)[1] + 4, 'BRASIL', 9, '#fff', 'middle', 800)
b += T(40, WH - 8, 'OESTE ← longitudes', 10, '#333', 'start') + T(WW - 40, WH - 8, 'longitudes → LESTE', 10, '#333', 'end')
fig('mundo', WW, WH, b, 'Planisfério com Equador, trópicos, círculo polar e meridiano de Greenwich; Brasil em destaque',
    'Mapa: o Brasil (em verde) fica todo a oeste de Greenwich, é cortado pelo Equador e pelo Trópico de Capricórnio e tem a maior parte do território na zona intertropical. Projeção cilíndrica equidistante. Base: Natural Earth.')

# fusos do Brasil
fuso = {'AC': -5, 'AM': -4, 'RR': -4, 'RO': -4, 'MT': -4, 'MS': -4}
cores = {-5: '#E72F77', -4: '#EFE61F', -3: '#5DC5E2', -2: '#1BA65E'}
b = base_br(None)
for sg, g in ufs.items():
    b += f'<path d="{path(g, proj_br)}" fill="{cores[fuso.get(sg, -3)]}" stroke="#fff" stroke-width=".7"/>'
b += ponto(-32.42, -3.85, 'Fernando de Noronha', -8, -10, '#1BA65E', 'end', 11, 5)
b += legenda([(cores[-5], 'UTC−5 (Acre e sudoeste do AM)'), (cores[-4], 'UTC−4'), (cores[-3], 'UTC−3: horário de Brasília'), (cores[-2], 'UTC−2: ilhas oceânicas')], 18, 345, size=12)
b += ponto(-47.88, -15.79, 'Brasília', 8, 4, MAR)
fig('fusos', BW, BH, b, 'Mapa dos quatro fusos horários do Brasil',
    'Mapa: os quatro fusos horários do Brasil. Mapa simplificado por estados: o fuso UTC−5 vale para o Acre e para 13 municípios do sudoeste do Amazonas, aqui pintado inteiro como UTC−4. Base: malha estadual do IBGE.')

# projeções (esquema)
b = seta('arp', '#555')
def globo(cx, cy, r=34):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#CFEFFA" stroke="#2a6f97" stroke-width="1.5"/>'
    s += f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r * .3}" fill="none" stroke="#2a6f97" stroke-width=".8"/><ellipse cx="{cx}" cy="{cy}" rx="{r * .45}" ry="{r}" fill="none" stroke="#2a6f97" stroke-width=".8"/>'
    return s
# cilíndrica
b += globo(85, 95) + '<rect x="47" y="40" width="76" height="110" fill="none" stroke="#E72F77" stroke-width="2"/><ellipse cx="85" cy="40" rx="38" ry="8" fill="none" stroke="#E72F77" stroke-width="2"/><ellipse cx="85" cy="150" rx="38" ry="8" fill="none" stroke="#E72F77" stroke-width="2"/>'
b += T(85, 180, 'Cilíndrica', 14, '#111', 'middle', 800) + T(85, 197, 'ex.: Mercator', 11, '#555')
# cônica
b += globo(260, 105) + '<path d="M260 22 L208 150 M260 22 L312 150" stroke="#E72F77" stroke-width="2" fill="none"/><ellipse cx="260" cy="150" rx="52" ry="9" fill="none" stroke="#E72F77" stroke-width="2"/>'
b += T(260, 180, 'Cônica', 14, '#111', 'middle', 800) + T(260, 197, 'latitudes médias', 11, '#555')
# plana
b += globo(435, 110) + '<path d="M385 70 L485 70 L470 50 L400 50Z" fill="#fde3ee" stroke="#E72F77" stroke-width="2"/>'
b += T(435, 180, 'Plana (azimutal)', 14, '#111', 'middle', 800) + T(435, 197, 'polos e rotas aéreas', 11, '#555')
fig('projecoes', 520, 210, b, 'Esquema das projeções cilíndrica, cônica e plana',
    'Esquema: a superfície da Terra é “projetada” num cilindro, num cone ou num plano. Cada escolha deforma o mapa de um jeito diferente.')

# escala gráfica
b = '<rect width="520" height="70" fill="#fff"/>'
for i in range(5):
    b += f'<rect x="{40 + i * 80}" y="22" width="80" height="12" fill="{MAR if i % 2 == 0 else "#fff"}" stroke="{MAR}" stroke-width="1.5"/>' + T(40 + i * 80, 52, f'{i * 50}', 12, '#111')
b += T(440, 52, '250 km', 12, '#111') + T(260, 15, 'Escala gráfica · cada trecho de 2 cm = 50 km', 12, '#333', 'middle', 700)
b += T(260, 66, 'equivale à escala numérica 1 : 2.500.000', 11, '#555', 'middle', 600)
fig('escala', 520, 72, b, 'Exemplo de escala gráfica', 'Exemplo de escala gráfica: se cada trecho mede 2 cm no mapa impresso e vale 50 km, a escala numérica é 1 : 2.500.000.')

# =============== CAP 02 ===============
b = ''
cx, cy = 175, 175
b += f'<circle cx="{cx}" cy="{cy}" r="162" fill="#3b7a3b"/><circle cx="{cx}" cy="{cy}" r="155" fill="#E07B39"/><circle cx="{cx}" cy="{cy}" r="85" fill="#F2B134"/><circle cx="{cx}" cy="{cy}" r="40" fill="#FFE27A"/>'
for r, nome, y, ang in [(158, 'Crosta (5 a 70 km)', 40, -40), (120, 'Manto (até ~2.900 km)', 100, -20), (62, 'Núcleo externo (líquido)', 165, 0), (20, 'Núcleo interno (sólido)', 225, 25)]:
    x1, y1 = cx + r * math.cos(math.radians(ang)), cy + r * math.sin(math.radians(ang))
    b += f'<circle cx="{x1:.0f}" cy="{y1:.0f}" r="3" fill="#111"/><line x1="{x1:.0f}" y1="{y1:.0f}" x2="365" y2="{y - 4}" stroke="#111"/>' + T(370, y, nome, 13, '#111', 'start', 700)
b += T(370, 290, 'Litosfera = crosta + parte', 12, '#444', 'start') + T(370, 306, 'rígida do manto superior', 12, '#444', 'start')
fig('camadas', 540, 350, b, 'Corte da Terra mostrando crosta, manto, núcleo externo e núcleo interno',
    'Esquema (fora de escala): as camadas da Terra. A crosta é uma película fina perto do raio de cerca de 6.370 km do planeta.')

placas = json.load(open(D + 'placas.json'))['features']
b = f'<rect width="{WW}" height="{WH}" fill="{AGUA}"/><path d="{path(mundo, proj_w)}" fill="#E8E2D0" stroke="#aaa" stroke-width=".4"/>'
b += f'<path d="{path(br110, proj_w)}" fill="{VD}" opacity=".85"/>'
linhas = unary_union([shape(f['geometry']) for f in placas]).simplify(0.3)
b += f'<path d="{path(linhas, proj_w)}" fill="none" stroke="{RS}" stroke-width="1.3"/>'
# Círculo de Fogo (contorno aproximado)
cfE = [(-74, -50), (-71, -30), (-71, -18), (-77, -10), (-80, -2), (-78, 7), (-86, 12), (-95, 15), (-105, 20), (-115, 30), (-124, 40), (-124, 48), (-135, 57), (-150, 60), (-165, 55), (-179.9, 52)]
cfW = [(179.9, 52), (165, 55), (160, 52), (145, 43), (141, 35), (132, 32), (125, 24), (122, 15), (125, 7), (128, 0), (120, -8), (130, -8), (150, -6), (160, -10), (168, -17), (178, -20), (176, -38), (170, -45)]
for cf in (cfE, cfW):
    b += '<path d="M' + ' L'.join('%.1f %.1f' % proj_w(x, y) for x, y in cf) + '" fill="none" stroke="#C0392B" stroke-width="6" opacity=".3" stroke-linecap="round" stroke-linejoin="round"/>'
b += T(*proj_w(-135, 15), 'Círculo de Fogo', 11, '#8b1a1a', 'middle', 800) + T(*proj_w(-30, -40), 'Placa Sul-Americana', 9, '#333', 'middle', 700)
b += legenda([(RS, 'limites entre placas'), ('#E7A6A0', 'Círculo de Fogo do Pacífico')], 8, WH - 42, 12, 18, 10)
fig('placas', WW, WH, b, 'Mapa-múndi com os limites das placas tectônicas e o Círculo de Fogo do Pacífico',
    'Mapa: os limites das placas tectônicas (em rosa) concentram vulcões e terremotos. O Brasil (em verde) está no interior da placa Sul-Americana, longe das bordas. Dados: modelo de placas PB2002 (Bird, 2003) e Natural Earth.')

b = seta('arl', '#111')
b += '<rect width="540" height="200" fill="#DFF1F7"/><rect x="0" y="95" width="540" height="105" fill="#E07B39" opacity=".35"/>'
# divergente
b += '<path d="M10 95 L120 95 L125 88 L130 95 L240 95 L240 120 L10 120Z" fill="#6b7f8f"/><path d="M125 120 L125 180" stroke="#C0392B" stroke-width="4" stroke-dasharray="6 4"/>'
b += '<line x1="100" y1="108" x2="40" y2="108" stroke="#111" stroke-width="2" marker-end="url(#arl)"/><line x1="150" y1="108" x2="210" y2="108" stroke="#111" stroke-width="2" marker-end="url(#arl)"/>'
b += T(125, 30, 'Limite divergente', 14, '#111', 'middle', 800) + T(125, 50, 'placas se afastam: dorsal oceânica', 11, '#333') + T(125, 66, 'e novo assoalho (Dorsal Mesoatlântica)', 11, '#333')
# convergente
b += '<path d="M290 98 L420 98 L470 160 L455 168 L405 110 L290 110Z" fill="#6b7f8f"/><path d="M420 90 L470 70 L500 55 L540 70 L540 120 L440 120 L420 100Z" fill="#9b8466"/>'
b += '<path d="M478 66 L490 40 L502 66Z" fill="#7b3f2b"/><path d="M490 40 L486 25 M490 40 L496 24" stroke="#C0392B" stroke-width="2"/>'
b += '<line x1="320" y1="104" x2="390" y2="104" stroke="#fff" stroke-width="2.5" marker-end="url(#arl)"/>'
b += T(410, 30, 'Limite convergente', 14, '#111', 'middle', 800) + T(410, 185, 'subducção: a placa oceânica afunda', 11, '#111') + T(500, 20, 'vulcão', 10, '#7b3f2b')
fig('limites', 540, 200, b, 'Esquema de limite divergente e de limite convergente com subducção',
    'Esquema (fora de escala): no limite divergente as placas se afastam e o magma sobe; no convergente uma placa mergulha sob a outra (subducção), formando fossas, cordilheiras e vulcões, como nos Andes.')

ilhas = [(-29.35, 0.92, 'São Pedro e São Paulo', 'end'), (-32.42, -3.85, 'Fernando de Noronha', 'end'), (-33.81, -3.86, 'Atol das Rocas', 'end'), (-29.32, -20.51, 'Trindade e Martim Vaz', 'end')]
k2 = 9.0
def proj_il(lon, lat):
    return ((lon + 75) * k2 * math.cos(math.radians(15)), (5 - lat) * k2)
b = f'<rect width="420" height="330" fill="{AGUA}"/><path d="{path(vizinhos, proj_il)}" fill="#E4E1D8" stroke="#bbb" stroke-width=".5"/><path d="{path(BRASIL, proj_il)}" fill="#fff" stroke="#555" stroke-width=".8"/>'
for lon, lat, nome, a in ilhas:
    x, y = proj_il(lon, lat)
    dx, dy = {'Fernando de Noronha': (6, -10), 'Atol das Rocas': (-8, 18)}.get(nome, (-8, -6))
    b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{RS}" stroke="#fff" stroke-width="1.5"/>' + T(x + dx, y + dy, nome, 11, '#111', a, 700, 'paint-order="stroke" stroke="#DFF1F7" stroke-width="3"')
b += T(300, 320, 'oceano Atlântico', 12, '#2a6f97', 'middle', 700)
fig('ilhas', 420, 330, b, 'Mapa das quatro ilhas oceânicas brasileiras',
    'Mapa: as quatro ilhas oceânicas brasileiras. Fernando de Noronha e Trindade são de origem vulcânica; o Atol das Rocas é um recife sobre um antigo monte vulcânico; São Pedro e São Paulo tem rochas do manto expostas, perto da Dorsal Mesoatlântica. Base: Natural Earth.')

# =============== CAP 03 ===============
b = '<rect width="540" height="230" fill="#E8F5FB"/>'
b += '<path d="M0 70 L120 70 L150 150 L320 158 L345 120 L380 120 L400 185 L540 188 L540 230 L0 230Z" fill="#C9A66B"/>'
b += '<path d="M0 70 L120 70 L130 96 L0 96Z" fill="#E6CF98"/><path d="M0 96 L130 96 L140 122 L0 122Z" fill="#B68B52"/>'
b += '<path d="M400 185 L540 188 L540 196 L402 192Z" fill="#7BB0C9"/><path d="M400 192 Q470 200 540 196 L540 230 L400 230Z" fill="#D9C08C"/>'
b += ''.join(f'<path d="M{x} {y} l-6 -14 l-6 14z" fill="#3f8f4b"/>' for x, y in [(30, 70), (60, 70), (95, 70), (200, 153), (260, 156), (360, 120)])
b += T(60, 30, 'Chapada', 13, '#111', 'middle', 800) + T(60, 44, 'topo plano + escarpa', 10, '#444')
b += T(235, 115, 'Depressão', 13, '#111', 'middle', 800) + T(235, 128, 'rebaixada pela erosão', 10, '#444')
b += T(362, 102, 'Planalto', 13, '#111', 'middle', 800)
b += T(470, 168, 'Planície', 13, '#111', 'middle', 800) + T(470, 180, 'sedimentação', 10, '#444')
b += T(135, 215, 'erosão →', 12, '#5a3b10', 'middle', 700) + T(470, 222, 'rio deposita sedimentos', 10, '#1d4a6b')
fig('relevo', 540, 230, b, 'Perfil esquemático com chapada, depressão, planalto e planície',
    'Perfil esquemático (fora de escala): nas chapadas e planaltos predomina a erosão; nas planícies, a deposição de sedimentos trazidos pelos rios. As camadas no topo da chapada são rochas mais resistentes, que protegem o relevo.')

b = ''
cam = [('O', '#3b2a1a', 'restos orgânicos (folhas, galhos)', 18), ('A', '#5a3d22', 'mistura orgânica e mineral: o mais fértil', 46), ('B', '#B5562E', 'acúmulo de argila e óxidos de ferro', 70), ('C', '#C99A6B', 'rocha em decomposição', 52), ('R', '#8a8a8a', 'rocha-mãe', 40)]
y = 10
for h, cor, txt, alt in cam:
    b += f'<rect x="20" y="{y}" width="150" height="{alt}" fill="{cor}"/>' + T(95, y + alt / 2 + 5, h, 16, '#fff', 'middle', 800) + T(185, y + alt / 2 + 5, txt, 12, '#111', 'start', 600)
    y += alt
b += ''.join(f'<path d="M{x} 10 l0 {60 + (x % 3) * 20}" stroke="#d8c7a0" stroke-width="1.2"/>' for x in (40, 70, 110, 150))
b += ''.join(f'<circle cx="{x}" cy="{y0}" r="{r}" fill="#999" stroke="#666"/>' for x, y0, r in [(50, 200, 7), (120, 205, 9), (85, 215, 6)])
fig('solo', 520, 240, b, 'Perfil de solo com horizontes O, A, B, C e R',
    'Esquema: os horizontes de um solo. Nos latossolos do Cerrado, o horizonte B é muito espesso, avermelhado e pobre em nutrientes.')

# =============== CAP 04 ===============
b = seta('arc', '#1d4a6b')
def nuvem(x, y, s=1):
    return f'<g transform="translate({x},{y}) scale({s})"><circle cx="0" cy="0" r="14" fill="#fff" stroke="#8aa"/><circle cx="16" cy="-6" r="16" fill="#fff" stroke="#8aa"/><circle cx="34" cy="0" r="13" fill="#fff" stroke="#8aa"/><rect x="0" y="0" width="34" height="13" fill="#fff"/></g>'
def chuva(x, y):
    return ''.join(f'<line x1="{x + i}" y1="{y}" x2="{x + i - 4}" y2="{y + 14}" stroke="#2a6f97" stroke-width="1.5"/>' for i in range(0, 36, 8))
b += '<rect width="540" height="210" fill="#E8F5FB"/>'
# convectiva
b += '<rect x="0" y="175" width="175" height="35" fill="#9CCB8A"/><circle cx="25" cy="25" r="13" fill="#F7C531"/>' + nuvem(70, 55) + chuva(72, 72)
b += '<path d="M50 170 C 50 130, 90 120, 85 80" fill="none" stroke="#E72F77" stroke-width="2" marker-end="url(#arc)"/>' + T(88, 200, 'Convectiva', 13, '#111', 'middle', 800)
# orográfica
b += '<path d="M185 210 L185 175 L290 80 L360 175 L360 210Z" fill="#9CCB8A"/>' + nuvem(250, 60) + chuva(252, 77)
b += '<path d="M190 165 L250 120 L270 85" fill="none" stroke="#E72F77" stroke-width="2" marker-end="url(#arc)"/>' + T(240, 200, 'Orográfica', 13, '#111', 'middle', 800) + T(325, 190, 'sotavento seco', 9, '#444')
# frontal
b += '<rect x="370" y="175" width="170" height="35" fill="#9CCB8A"/><path d="M380 175 L520 70 L520 175Z" fill="#9fd0ee" opacity=".7"/>' + nuvem(440, 50) + chuva(442, 67)
b += '<path d="M390 160 L460 110 L475 80" fill="none" stroke="#E72F77" stroke-width="2" marker-end="url(#arc)"/>' + T(500, 160, 'ar frio', 11, '#1d4a6b', 'middle', 700) + T(395, 150, 'ar quente', 10, '#8b1a1a', 'start', 700) + T(455, 200, 'Frontal', 13, '#111', 'middle', 800)
fig('chuvas', 540, 210, b, 'Esquema das chuvas convectiva, orográfica e frontal',
    'Esquema: nos três tipos de chuva o ar úmido sobe, esfria e o vapor se condensa. Muda apenas o que faz o ar subir: o aquecimento da superfície, uma serra ou o encontro com uma massa de ar frio.')

bsb_t = [21.9, 21.9, 21.8, 21.6, 20.3, 19.3, 19.3, 21.0, 22.8, 23.1, 21.7, 21.7]
bsb_p = [206.0, 179.5, 226.0, 145.2, 26.9, 3.3, 1.5, 16.3, 38.1, 141.8, 253.1, 241.1]
mao_t = [26.6, 26.6, 26.6, 26.7, 27.0, 27.3, 27.5, 28.2, 28.6, 28.5, 28.0, 27.2]
mao_p = [305.6, 296.8, 320.9, 331.0, 233.3, 117.2, 67.1, 56.1, 79.0, 113.9, 188.0, 253.5]
def climograma(x0, titulo, P, Tm, tot):
    s = ''; w, h, y0 = 220, 170, 200
    for v in (0, 100, 200, 300):
        yy = y0 - v / 350 * h
        s += f'<line x1="{x0}" y1="{yy:.0f}" x2="{x0 + w}" y2="{yy:.0f}" stroke="#ddd"/>' + T(x0 - 4, yy + 4, str(v), 9, '#2a6f97', 'end', 600)
    for tt in (0, 10, 20, 30):
        yy = y0 - tt / 35 * h
        s += T(x0 + w + 4, yy + 4, f'{tt}°', 9, '#C0392B', 'start', 600)
    bw = w / 12
    for i, v in enumerate(P):
        s += f'<rect x="{x0 + i * bw + 2:.1f}" y="{y0 - v / 350 * h:.1f}" width="{bw - 4:.1f}" height="{v / 350 * h:.1f}" fill="#5DA9D6"/>'
    s += '<polyline points="' + ' '.join(f'{x0 + i * bw + bw / 2:.1f},{y0 - t / 35 * h:.1f}' for i, t in enumerate(Tm)) + '" fill="none" stroke="#C0392B" stroke-width="2.5"/>'
    s += ''.join(T(x0 + i * bw + bw / 2, y0 + 14, m, 9, '#333') for i, m in enumerate('JFMAMJJASOND'))
    s += T(x0 + w / 2, 18, titulo, 14, '#111', 'middle', 800) + T(x0 + w / 2, 236, tot, 10, '#444')
    return s
b = '<rect width="540" height="245" fill="#fff"/>' + climograma(35, 'Manaus (AM)', mao_p, mao_t, 'chuva: 2.362 mm/ano · média 27,4 °C') + climograma(300, 'Brasília (DF)', bsb_p, bsb_t, 'chuva: 1.479 mm/ano · média 21,4 °C')
b += T(270, 200 - 300 / 350 * 170 - 6, 'mm', 9, '#2a6f97')
fig('climogramas', 540, 245, b, 'Climogramas de Manaus e de Brasília',
    'Climogramas com as normais climatológicas do INMET (1991–2020): barras = chuva mensal (mm); linha = temperatura média (°C). Manaus: chuva o ano todo e temperatura quase constante (equatorial). Brasília: inverno seco de maio a setembro e verão chuvoso (tropical).')

b = seta('ari', '#C0392B')
b += '<rect width="540" height="200" fill="#fff"/>'
# ilha de calor: curva de temperatura sobre perfil
b += '<path d="M10 150 L90 150 L90 135 L110 135 L110 120 L130 120 L130 90 L150 90 L150 70 L170 70 L170 95 L190 95 L190 115 L210 115 L210 135 L230 135 L230 150 L260 150" fill="#9BA7B8"/>'
b += ''.join(f'<path d="M{x} 150 l-6 -14 l-6 14z" fill="#3f8f4b"/>' for x in (25, 45, 65, 245))
b += '<path d="M10 70 Q60 68 90 55 Q140 25 190 55 Q220 68 260 70" fill="none" stroke="#C0392B" stroke-width="3"/>'
b += T(140, 20, 'Ilha de calor', 14, '#111', 'middle', 800) + T(40, 60, 'rural: mais fresco', 9, '#1d4a18') + T(140, 175, 'centro: asfalto, concreto, pouca vegetação', 10, '#333')
# inversão térmica
b += '<rect x="290" y="0" width="250" height="200" fill="#EEF5F9"/><rect x="290" y="50" width="250" height="30" fill="#F7C9A8"/>' + T(415, 70, 'camada de ar quente', 11, '#8b1a1a', 'middle', 700)
b += '<rect x="290" y="80" width="250" height="70" fill="#CFE3F0"/>' + T(415, 96, 'ar frio junto ao solo', 11, '#1d4a6b', 'middle', 700)
b += '<rect x="290" y="150" width="250" height="50" fill="#9BA7B8"/>' + ''.join(f'<rect x="{x}" y="{y}" width="20" height="{200 - y}" fill="#7d8899"/>' for x, y in [(310, 120), (350, 105), (420, 125), (480, 110)])
b += ''.join(f'<circle cx="{x}" cy="{y}" r="5" fill="#6d6d6d" opacity=".7"/>' for x, y in [(330, 108), (360, 112), (400, 106), (440, 114), (470, 108), (500, 116), (385, 122)])
b += T(415, 25, 'Inversão térmica', 14, '#111', 'middle', 800) + T(415, 42, 'a poluição fica presa embaixo', 10, '#333')
fig('clima_urbano', 540, 200, b, 'Esquemas de ilha de calor e de inversão térmica',
    'Esquemas: à esquerda, a temperatura (linha vermelha) sobe do campo para o centro da cidade. À direita, na inversão térmica uma camada de ar quente fica por cima do ar frio e impede a subida dos poluentes.')

# =============== CAP 05 ===============
b = seta('arw', '#2a6f97') + '<rect width="540" height="250" fill="#E8F5FB"/>'
b += '<path d="M0 200 L200 200 L260 130 L330 170 L540 170 L540 250 L0 250Z" fill="#9CCB8A"/><rect x="0" y="200" width="200" height="50" fill="#5DA9D6"/>'
b += '<path d="M330 170 Q400 190 540 200 L540 250 L330 250Z" fill="#C9A66B" opacity=".7"/><path d="M340 215 Q440 225 540 222" stroke="#5DA9D6" stroke-width="3" fill="none" stroke-dasharray="5 4"/>'
b += ''.join(f'<path d="M{x} 170 l-8 -22 l-8 22z" fill="#2f7a3b"/>' for x in (380, 410, 440))
b += '<circle cx="40" cy="40" r="20" fill="#F7C531"/>' + nuvem(120, 60, 1.3) + nuvem(270, 50, 1.4) + chuva(280, 72) + chuva(300, 72)
b += '<path d="M90 190 L110 100" stroke="#2a6f97" stroke-width="2" marker-end="url(#arw)" stroke-dasharray="4 3"/>' + T(70, 150, 'evaporação', 11, '#1d4a6b', 'end', 700)
b += '<path d="M420 140 L330 85" stroke="#2a6f97" stroke-width="2" marker-end="url(#arw)" stroke-dasharray="4 3"/>' + T(455, 110, 'transpiração', 11, '#1d4a18', 'middle', 700)
b += '<path d="M180 60 L240 55" stroke="#2a6f97" stroke-width="2" marker-end="url(#arw)"/>' + T(205, 30, 'condensação', 11, '#1d4a6b', 'middle', 700)
b += T(300, 115, 'precipitação', 11, '#1d4a6b', 'middle', 700)
b += '<path d="M260 140 L215 195" stroke="#2a6f97" stroke-width="2" marker-end="url(#arw)"/>' + T(255, 185, 'escoamento', 11, '#1d4a6b', 'start', 700)
b += '<path d="M360 180 L360 212" stroke="#2a6f97" stroke-width="2" marker-end="url(#arw)"/>' + T(368, 200, 'infiltração', 11, '#5a3b10', 'start', 700) + T(440, 240, 'lençol freático e aquífero', 10, '#1d4a6b')
fig('ciclo', 540, 250, b, 'Esquema do ciclo da água', 'Esquema: o ciclo hidrológico. A vegetação participa pela transpiração e aumenta a infiltração que abastece aquíferos e nascentes.')

rios = json.load(open(D + 'ne_50m_rivers_lake_centerlines.geojson'))['features']
nomes_ok = {'Amazonas', 'Araguaia', 'Grande', 'Madeira', 'Negro', 'Paraná', 'Paranaíba', 'São  Francisco', 'Tapajós', 'Tocantins', 'Xingu', 'Purús', 'Uruguay', 'Juruena', 'Guaporé', 'Mamoré', 'Branco', 'Japurá', 'Jequitinhonha', 'Culuene', 'Paraiba'}
gr = unary_union([shape(f['geometry']) for f in rios if f['geometry'] and f['properties'].get('name') in nomes_ok]).intersection(box(-75, -34, -34, 6)).simplify(0.03)
b = base_br('#FBF7EC')
b += f'<path d="{path(gr, proj_br)}" fill="none" stroke="#2a7fc1" stroke-width="1.6"/>'
for lon, lat, n, a in [(-60, -2.6, 'Amazonas', 'middle'), (-63.5, -7.5, 'Madeira', 'end'), (-52.6, -6.0, 'Xingu', 'middle'), (-48.2, -8.5, 'Tocantins', 'start'), (-51.8, -12.5, 'Araguaia', 'end'), (-43.2, -11.5, 'São Francisco', 'start'), (-52.5, -21.5, 'Paraná', 'end'), (-56.5, -5.5, 'Tapajós', 'end'), (-55.5, -29.5, 'Uruguai', 'middle')]:
    x, y = proj_br(lon, lat)
    b += T(x, y, n, 11, '#1d5f96', a, 700, 'font-style="italic" paint-order="stroke" stroke="#FBF7EC" stroke-width="3"')
b += ponto(-47.88, -15.79, 'DF: nascentes de 3 bacias', 8, -6, RS, 'start', 11)
fig('rios', BW, BH, b, 'Mapa dos principais rios do Brasil', 'Mapa: os principais rios brasileiros. Perto do Distrito Federal nascem rios das bacias do Paraná, do São Francisco e do Tocantins-Araguaia. Base: Natural Earth.')

# =============== CAP 06: biomas ===============
pecas = {}
for fn in glob.glob(D + 'bio/*.geojson'):
    for ft in json.load(open(fn))['features']:
        pecas.setdefault(ft['properties']['bioma'], []).append(shape(ft['geometry']).buffer(0))
corb = {'Amazônia': '#1E7B4F', 'Cerrado': '#E2B44B', 'Caatinga': '#D98C4A', 'Mata Atlântica': '#6CC070', 'Pantanal': '#5DC5E2', 'Pampa': '#C7E29A'}
b = base_br(None)
for nome in ['Amazônia', 'Cerrado', 'Caatinga', 'Mata Atlântica', 'Pantanal', 'Pampa']:
    g = unary_union(pecas[nome]).buffer(0.01).simplify(0.09)
    b += f'<path d="{path(g, proj_br)}" fill="{corb[nome]}" stroke="#fff" stroke-width=".5"/>'
b += f'<path d="{path(BRASIL, proj_br)}" fill="none" stroke="#555" stroke-width=".8"/>'
area = {'Amazônia': '49%', 'Cerrado': '23%', 'Mata Atlântica': '13%', 'Caatinga': '10%', 'Pampa': '2%', 'Pantanal': '2%'}
b += legenda([(corb[n], f'{n} ({area[n]})') for n in ['Amazônia', 'Cerrado', 'Mata Atlântica', 'Caatinga', 'Pampa', 'Pantanal']], 14, 318, size=12)
b += ponto(-47.88, -15.79, 'Brasília', 8, 4, MAR)
fig('biomas', BW, BH, b, 'Mapa dos seis biomas continentais do Brasil',
    'Mapa: os biomas continentais do Brasil, com a porcentagem aproximada do território de cada um. Fonte: IBGE, Biomas e Sistema Costeiro-Marinho do Brasil (2019).')

# =============== CAP 07 ===============
b = '<rect width="540" height="250" fill="#EAF6FB"/><rect x="0" y="150" width="540" height="100" fill="#B5562E"/>'
fis = [('Campo limpo', 0, 0), ('Campo sujo', 1, 2), ('Cerrado típico', 2, 5), ('Cerradão', 3, 8), ('Mata de galeria', 4, 10)]
for nome, i, n in fis:
    x0 = 10 + i * 106
    b += ''.join(f'<path d="M{x0 + 8 + j * 9} 150 l4 -10 l4 10z" fill="#9CB65A"/>' for j in range(10))
    for j in range(n):
        xx = x0 + 10 + (j * 37) % 90; hh = 25 + (i * 12) + (j % 3) * 8
        b += f'<path d="M{xx} 150 q -4 -{hh / 2} 2 -{hh}" stroke="#5a3b1a" stroke-width="3" fill="none"/><ellipse cx="{xx + 2}" cy="{150 - hh}" rx="{10 + i * 2}" ry="{7 + i}" fill="{"#2f7a3b" if i > 2 else "#6c9a3a"}"/>'
        b += f'<path d="M{xx} 150 l0 {40 + (i * 8) % 30} M{xx} 170 l-8 15 M{xx} 175 l8 15" stroke="#E9D9B0" stroke-width="1.5" fill="none"/>'
    b += T(x0 + 50, 20 + (i % 2) * 14, nome, 11, '#111', 'middle', 800)
b += '<path d="M440 150 Q485 162 530 150" stroke="#5DA9D6" stroke-width="5" fill="none"/>'
b += T(270, 238, 'raízes profundas buscam a água do subsolo na estação seca', 11, '#fff', 'middle', 700)
fig('cerrado', 540, 250, b, 'Perfil das paisagens do Cerrado, do campo limpo à mata de galeria',
    'Ilustração: o Cerrado é um mosaico de paisagens, dos campos ao cerradão e às matas de galeria junto aos rios. Boa parte da sua biomassa está nas raízes: por isso se diz que é uma “floresta de cabeça para baixo”.')

b = base_br('#fff')
for sg, g in ufs.items():
    cor = '#F4C430' if sg in ('MA', 'TO', 'PI', 'BA') else ('#fff' if sg != 'GO' and sg != 'DF' else '#F7E7B5')
    b += f'<path d="{path(g, proj_br)}" fill="{cor}" stroke="#999" stroke-width=".6"/>'
for sg, lon, lat in [('MA', -45.3, -5.2), ('TO', -48.3, -10.3), ('PI', -42.8, -7.6), ('BA', -41.7, -12.5), ('GO', -50.6, -17.3)]:
    x, y = proj_br(lon, lat); b += T(x, y, sg, 11, '#5a3b10', 'middle', 800)
b += ponto(-47.88, -15.79, 'Brasília', 8, 6, MAR, 'start', 11)
b += ponto(-47.6, -14.15, 'Chapada dos Veadeiros', -8, 6, VD, 'end', 11)
b += ponto(-47.3, -13.4, 'Kalunga', 8, 0, RS, 'start', 11)
b += legenda([('#F4C430', 'Estados do Matopiba')], 18, 410)
fig('matopiba', BW, BH, b, 'Mapa com os estados do Matopiba, Brasília, Chapada dos Veadeiros e território Kalunga',
    'Mapa: o Matopiba (Maranhão, Tocantins, Piauí e Bahia) é a principal fronteira agrícola do Cerrado. No nordeste de Goiás ficam a Chapada dos Veadeiros e o território quilombola Kalunga (localização aproximada). Base: malha estadual do IBGE.')

# =============== CAP 08 ===============
b = '<rect width="540" height="210" fill="#EAF6FB"/><path d="M0 130 Q270 115 540 128 L540 210 L0 210Z" fill="#7B6A4F"/><path d="M0 125 Q270 110 540 123 L540 140 Q270 128 0 142Z" fill="#7FB7C9" opacity=".8"/>'
for x in (60, 150, 240, 330, 420, 500):
    b += f'<path d="M{x} 70 L{x} 115" stroke="#5a3b1a" stroke-width="4"/><ellipse cx="{x}" cy="62" rx="30" ry="18" fill="#2f7a3b"/>'
    b += ''.join(f'<path d="M{x} 105 Q{x + d * 14} 110 {x + d * 20} 140" stroke="#5a3b1a" stroke-width="2" fill="none"/>' for d in (-1, 1, -0.5, 0.5))
    b += ''.join(f'<line x1="{x + d}" y1="150" x2="{x + d}" y2="130" stroke="#5a3b1a" stroke-width="1.5"/>' for d in (-25, -15, 15, 25))
b += ''.join(f'<path d="M{x} {y} q8 -6 16 0 q-8 6 -16 0z" fill="#E07B39"/>' for x, y in [(100, 132), (280, 128), (380, 133)])
b += T(270, 22, 'Manguezal', 15, '#111', 'middle', 800) + T(270, 195, 'lama rica em matéria orgânica: grande estoque de carbono', 11, '#fff', 'middle', 700)
b += T(461, 108, 'água salobra', 10, '#1d4a6b', 'middle', 700) + T(110, 175, 'raízes-escora', 10, '#fff', 'middle', 700) + T(330, 175, 'raízes respiratórias', 10, '#fff', 'middle', 700)
fig('mangue', 540, 210, b, 'Ilustração de um manguezal com raízes-escora e raízes respiratórias',
    'Ilustração: no manguezal, as raízes-escora sustentam as árvores na lama, e as raízes respiratórias saem do solo pobre em oxigênio. Peixes, caranguejos e camarões se reproduzem ali.')

b = '<rect width="540" height="200" fill="#fff"/>'
b += f'<rect x="10" y="10" width="255" height="180" rx="14" fill="#E6F4EA" stroke="{VD}" stroke-width="2"/>' + T(137, 36, 'PROTEÇÃO INTEGRAL', 14, '#0d6b38', 'middle', 800) + T(137, 54, 'só uso indireto (pesquisa, educação)', 10, '#333')
for i, n in enumerate(['Estação Ecológica', 'Reserva Biológica (sem turismo)', 'Parque Nacional (com visitação)', 'Monumento Natural', 'Refúgio de Vida Silvestre']):
    b += T(24, 80 + i * 22, '• ' + n, 12, '#111', 'start', 600)
b += f'<rect x="275" y="10" width="255" height="180" rx="14" fill="#FFF7D6" stroke="#C99A06" stroke-width="2"/>' + T(402, 36, 'USO SUSTENTÁVEL', 14, '#7a5a00', 'middle', 800) + T(402, 54, 'conservação + uso de parte dos recursos', 10, '#333')
for i, n in enumerate(['Área de Proteção Ambiental', 'Floresta Nacional', 'Reserva Extrativista', 'Reserva de Desenv. Sustentável', 'RPPN, Reserva de Fauna, ARIE']):
    b += T(289, 80 + i * 22, '• ' + n, 12, '#111', 'start', 600)
fig('snuc', 540, 200, b, 'Quadro com os dois grupos de unidades de conservação do SNUC', 'Quadro-síntese: os dois grupos de unidades de conservação do SNUC (Lei 9.985/2000).')

# =============== CAP 09 ===============
b = '<rect width="540" height="230" fill="#fff"/>'
x0, y0, w, h = 50, 190, 470, 150
b += f'<line x1="{x0}" y1="{y0}" x2="{x0 + w}" y2="{y0}" stroke="#333"/><line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 - h - 10}" stroke="#333"/>'
for i in range(1, 4):
    xx = x0 + i * w / 4; b += f'<line x1="{xx}" y1="{y0}" x2="{xx}" y2="{y0 - h - 10}" stroke="#ccc" stroke-dasharray="4 3"/>'
for i, n in enumerate(['1. pré-transição', '2. mortalidade cai', '3. natalidade cai', '4. ambas baixas']):
    b += T(x0 + i * w / 4 + w / 8, y0 + 16, n, 10, '#333', 'middle', 700)
nat = 'M50 50 L167 50 C230 50 260 60 285 100 C320 150 360 160 520 165'
mor = 'M50 60 C100 55 140 62 167 80 C220 140 260 158 400 162 L520 160'
b += f'<path d="M50 50 L167 50 C230 50 260 60 285 100 C320 150 360 160 520 165 L520 160 L400 162 C260 158 220 140 167 80 C140 62 100 55 50 60Z" fill="#FDE3EE"/>'
b += f'<path d="{nat}" fill="none" stroke="{RS}" stroke-width="3"/><path d="{mor}" fill="none" stroke="{MAR}" stroke-width="3"/>'
b += T(115, 42, 'natalidade', 12, RS, 'middle', 800) + T(210, 128, 'mortalidade', 12, MAR, 'middle', 800) + T(250, 92, 'crescimento rápido', 11, '#8b1a4a', 'middle', 700)
b += T(20, 120, 'taxas', 11, '#333', 'middle', 600, 'transform="rotate(-90 20 120)"') + T(285, 222, 'tempo →', 11, '#333')
fig('transicao', 540, 230, b, 'Gráfico esquemático da transição demográfica',
    'Gráfico esquemático da transição demográfica: a área rosa entre as curvas é o crescimento natural. O Brasil passou rapidamente pelas fases 2 e 3 no século XX e hoje vive o envelhecimento da população.')

# =============== CAP 10 ===============
b = '<rect width="540" height="220" fill="#fff"/>'
def barra(x, y, v, mx, cor, rot, val, w=330):
    L = v / mx * w
    return f'<rect x="{x}" y="{y}" width="{L:.0f}" height="26" rx="4" fill="{cor}"/>' + T(x - 8, y + 18, rot, 12, '#111', 'end', 700) + T(x + L + 6, y + 18, val, 12, '#111', 'start', 800)
b += T(270, 20, 'Pessoas indígenas no Brasil (Censo)', 14, '#111', 'middle', 800)
b += barra(110, 35, 896917, 1693535, '#C99A06', '2010', '896.917') + barra(110, 70, 1693535, 1693535, VD, '2022', '1.693.535')
b += T(270, 135, 'Onde vivem os indígenas (Censo 2022)', 14, '#111', 'middle', 800)
b += f'<rect x="40" y="150" width="{460 * .367:.0f}" height="34" fill="{VD}"/><rect x="{40 + 460 * .367:.0f}" y="150" width="{460 * .633:.0f}" height="34" fill="#9BA7B8"/>'
b += T(40 + 460 * .367 / 2, 172, 'em terras indígenas: 36,7%', 11, '#fff', 'middle', 800) + T(40 + 460 * .367 + 460 * .633 / 2, 172, 'fora de terras indígenas: 63,3%', 11, '#fff', 'middle', 800)
b += T(270, 208, 'O aumento reflete sobretudo mudanças no método do Censo e o autorreconhecimento.', 10, '#444', 'middle', 600)
fig('indigenas', 540, 220, b, 'Gráficos da população indígena em 2010 e 2022 e da parcela que vive em terras indígenas',
    'Gráficos com dados do IBGE (Censos 2010 e 2022): a população indígena quase dobrou entre os dois censos, e a maioria dos indígenas vive fora das terras indígenas.')

# =============== CAP 11 ===============
anos = [1940, 1950, 1960, 1970, 1980, 1991, 2000, 2010]
urb = [31.2, 36.2, 44.7, 55.9, 67.6, 75.6, 81.2, 84.4]
b = '<rect width="540" height="230" fill="#fff"/>'
x0, y0, h, bw = 60, 190, 160, 52
for v in (0, 25, 50, 75, 100):
    yy = y0 - v / 100 * h; b += f'<line x1="{x0}" y1="{yy}" x2="520" y2="{yy}" stroke="#e3e3e3"/>' + T(x0 - 6, yy + 4, f'{v}%', 10, '#555', 'end')
yy = y0 - 50 / 100 * h; b += f'<line x1="{x0}" y1="{yy}" x2="520" y2="{yy}" stroke="{RS}" stroke-dasharray="5 4"/>' + T(72, yy - 5, 'metade urbana', 10, RS, 'start', 700, 'paint-order="stroke" stroke="#fff" stroke-width="3"')
for i, (a, v) in enumerate(zip(anos, urb)):
    x = x0 + 8 + i * bw
    b += f'<rect x="{x}" y="{y0 - v / 100 * h:.1f}" width="{bw - 14}" height="{v / 100 * h:.1f}" rx="3" fill="{MAR}"/>' + T(x + (bw - 14) / 2, y0 - v / 100 * h - 5, f'{v:.1f}'.replace('.', ','), 10, '#111', 'middle', 800) + T(x + (bw - 14) / 2, y0 + 15, str(a), 10, '#333')
b += T(290, 222, 'população urbana no total (%)', 11, '#333', 'middle', 700)
fig('urbanizacao', 540, 230, b, 'Gráfico da taxa de urbanização do Brasil de 1940 a 2010',
    'Gráfico: taxa de urbanização do Brasil nos Censos de 1940 a 2010 (IBGE). A população urbana passou da metade entre 1960 e 1970.')

b = '<rect width="540" height="210" fill="#fff"/>'
b += '<circle cx="270" cy="105" r="95" fill="#F2F2F2" stroke="#bbb"/><circle cx="270" cy="105" r="40" fill="#5DC5E2" opacity=".5"/>'
b += T(270, 100, 'CENTRO', 12, MAR, 'middle', 800) + T(270, 116, 'empregos e serviços', 9, '#333')
b += '<circle cx="270" cy="105" r="70" fill="none" stroke="#999" stroke-dasharray="4 3"/>' + T(270, 140, 'bairros de renda alta', 9, '#333')
for ang in (200, 340, 90):
    x = 270 + 120 * math.cos(math.radians(ang)); y = 105 + 75 * math.sin(math.radians(ang))
    b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="26" fill="#F7C9A8" stroke="#C0583C"/>' + T(x, y + 4, 'periferia', 9, '#5a2a10', 'middle', 700)
b += '<path d="M150 50 C 200 20, 330 20, 390 50" fill="none" stroke="#E72F77" stroke-width="2" stroke-dasharray="6 4"/>' + T(270, 20, 'longos deslocamentos diários', 10, RS, 'middle', 700)
fig('segregacao', 540, 210, b, 'Esquema da segregação socioespacial numa metrópole',
    'Esquema: na segregação socioespacial, empregos e serviços se concentram no centro, e a população de menor renda mora longe, na periferia, gastando horas no transporte.')

# =============== CAP 12 ===============
b = '<rect width="540" height="150" fill="#fff"/><line x1="20" y1="75" x2="520" y2="75" stroke="#333" stroke-width="3"/>'
for x, ano, titulo, sub, cor in [(90, '≈ 1760', '1ª Revolução', 'vapor, carvão, têxtil', '#C99A06'), (270, '≈ 1870', '2ª Revolução', 'eletricidade, petróleo, aço', '#E07B39'), (450, '≈ 1950', '3ª Revolução', 'informática, robótica', '#5DC5E2')]:
    b += f'<circle cx="{x}" cy="75" r="11" fill="{cor}" stroke="#fff" stroke-width="3"/>' + T(x, 50, ano, 13, '#111', 'middle', 800) + T(x, 103, titulo, 13, '#111', 'middle', 800) + T(x, 120, sub, 11, '#444')
b += T(270, 145, 'Inglaterra → Europa e EUA → mundo', 10, '#666')
fig('revolucoes', 540, 150, b, 'Linha do tempo das revoluções industriais', 'Linha do tempo das três revoluções industriais (datas aproximadas).')

BSA = box(-82, -56, -34, 13)
sa = [f for f in paises50 if shape(f['geometry']).intersects(BSA)]
merc = {'Brazil', 'Argentina', 'Paraguay', 'Uruguay'}
def proj_sa(lon, lat):
    return ((lon + 82) * 7.2 * math.cos(math.radians(20)), (13 - lat) * 7.2)
b = f'<rect width="330" height="500" fill="{AGUA}"/>'
for f in sa:
    g = shape(f['geometry']).intersection(BSA).simplify(0.06)
    if g.is_empty: continue
    b += f'<path d="{path(g, proj_sa)}" fill="{VD if f["properties"]["ADMIN"] in merc else "#E8E2D0"}" stroke="#fff" stroke-width=".7"/>'
for lon, lat, n in [(-52, -10, 'BRASIL'), (-65, -35, 'ARGENTINA'), (-58.3, -23.3, 'PARAGUAI'), (-56, -32.8, 'URUGUAI')]:
    x, y = proj_sa(lon, lat); b += T(x, y, n, 10, '#fff', 'middle', 800, 'paint-order="stroke" stroke="#0b5" stroke-width="2"')
b += legenda([(VD, 'Fundadores do')], 200, 440, size=11) + T(220, 467, 'Mercosul (1991)', 11, '#111', 'start', 600)
fig('mercosul', 330, 500, b, 'Mapa da América do Sul com os países fundadores do Mercosul', 'Mapa: os quatro países fundadores do Mercosul (Tratado de Assunção, 1991). Base: Natural Earth.', 60)

# =============== CAP 13 ===============
b = '<rect width="540" height="190" fill="#EAF6FB"/>'
b += '<rect x="10" y="100" width="250" height="80" fill="#B5562E"/><path d="M10 100 ' + ' '.join(f'Q{20 + i * 25} {88 if i % 2 else 108} {35 + i * 25} 100' for i in range(9)) + '" fill="#B5562E"/>'
b += ''.join(f'<path d="M{x} 170 l{(x % 7) - 3} -40" stroke="#7a3b1a" stroke-width="2" opacity=".6"/>' for x in range(30, 250, 18))
b += T(135, 25, 'Preparo convencional', 13, '#111', 'middle', 800) + T(135, 42, 'solo revolvido e exposto: erosão', 11, '#8b1a1a')
b += '<path d="M60 60 l0 25 M100 55 l0 30 M140 60 l0 25" stroke="#2a6f97" stroke-width="2" stroke-dasharray="3 3"/>'
b += '<rect x="280" y="100" width="250" height="80" fill="#8B4A2B"/><rect x="280" y="92" width="250" height="10" fill="#D9C27A"/>'
b += ''.join(f'<line x1="{x}" y1="97" x2="{x + 10}" y2="93" stroke="#a88a3c" stroke-width="2"/>' for x in range(285, 525, 12))
b += ''.join(f'<path d="M{x} 92 q-6 -18 0 -30 q6 12 0 30" fill="#3f8f4b"/>' for x in range(300, 530, 40))
b += T(405, 25, 'Plantio direto', 13, '#111', 'middle', 800) + T(405, 42, 'semente sobre a palhada, sem revolver', 11, '#0d6b38')
fig('plantio', 540, 190, b, 'Comparação entre preparo convencional do solo e plantio direto', 'Ilustração: no plantio direto, a palha da cultura anterior protege o solo da chuva, reduz a erosão e conserva a umidade.')

# =============== CAP 14 ===============
b = '<rect width="540" height="250" fill="#fff"/>'
for cx, cy, cor, n in [(210, 95, VD, 'AMBIENTAL'), (330, 95, AZ, 'ECONÔMICO'), (270, 175, RS, 'SOCIAL')]:
    b += f'<circle cx="{cx}" cy="{cy}" r="78" fill="{cor}" opacity=".35" stroke="{cor}" stroke-width="2"/>'
b += T(175, 80, 'AMBIENTAL', 13, '#0d6b38', 'middle', 800) + T(365, 80, 'ECONÔMICO', 13, '#1d5f96', 'middle', 800) + T(270, 225, 'SOCIAL', 13, '#8b1a4a', 'middle', 800)
b += T(270, 130, 'desenvolvimento', 11, '#111', 'middle', 800) + T(270, 144, 'sustentável', 11, '#111', 'middle', 800)
fig('tripe', 540, 250, b, 'Diagrama dos três pilares do desenvolvimento sustentável', 'Diagrama: o desenvolvimento sustentável está na interseção das dimensões ambiental, social e econômica.')

b = base_br('#fff')
for lon, lat, n, dx, dy, a in [(-43.47, -20.22, 'Mariana, 2015', 8, 4, 'start'), (-44.2, -20.12, 'Brumadinho, 2019', -8, -6, 'end'), (-57.0, -18.0, 'Pantanal: incêndios, 2020', -8, 4, 'end'), (-51.2, -30.0, 'RS: enchentes, 2024', 8, 4, 'start'), (-36.0, -9.0, 'óleo no litoral, 2019', -8, 16, 'end'), (-63.0, 2.5, 'TI Yanomami: garimpo', 8, 4, 'start')]:
    b += ponto(lon, lat, n, dx, dy, RS, a, 11)
fig('desastres', BW, BH, b, 'Mapa de grandes desastres socioambientais recentes no Brasil',
    'Mapa: alguns desastres socioambientais recentes citados nesta apostila (localização aproximada). Base: Natural Earth.')

# =============== CAP 15 ===============
b = seta('are', '#C99A06') + seta('arv', '#C0392B') + '<rect width="540" height="230" fill="#EAF6FB"/>'
b += '<path d="M0 60 Q270 30 540 60" fill="none" stroke="#9BA7B8" stroke-width="16" opacity=".5"/>' + T(470, 30, 'gases de efeito estufa', 11, '#333', 'middle', 700)
b += '<rect x="0" y="180" width="540" height="50" fill="#9CCB8A"/><circle cx="50" cy="40" r="24" fill="#F7C531"/>'
b += '<path d="M75 55 L200 175" stroke="#C99A06" stroke-width="3" marker-end="url(#are)"/>' + T(105, 120, 'luz solar', 11, '#7a5a00', 'end', 700)
b += '<path d="M230 175 L330 45" stroke="#C0392B" stroke-width="3" marker-end="url(#arv)"/><path d="M330 45 L420 170" stroke="#C0392B" stroke-width="3" marker-end="url(#arv)" stroke-dasharray="6 4"/>'
b += T(300, 130, 'calor (infravermelho)', 11, '#8b1a1a', 'end', 700) + T(395, 115, 'parte volta', 11, '#8b1a1a', 'start', 700)
b += '<path d="M330 45 L380 0" stroke="#C0392B" stroke-width="2" marker-end="url(#arv)"/>' + T(390, 15, 'parte escapa', 10, '#8b1a1a', 'start', 700)
b += '<rect x="470" y="140" width="24" height="40" fill="#555"/><circle cx="482" cy="128" r="10" fill="#888" opacity=".7"/><circle cx="492" cy="112" r="13" fill="#999" opacity=".6"/>' + T(532, 200, 'queima de combustíveis', 10, '#111', 'end', 700)
b += ''.join(f'<path d="M{x} 180 l-6 -16 l-6 16z" fill="#3f8f4b"/>' for x in (130, 150))
b += '<path d="M180 180 l10 -10 l8 10" fill="#E07B39"/>' + T(165, 220, 'desmatamento e queimadas', 10, '#111', 'middle', 700)
fig('estufa', 540, 230, b, 'Esquema do efeito estufa',
    'Esquema: os gases de efeito estufa devolvem à superfície parte do calor emitido pela Terra. A queima de combustíveis fósseis e o desmatamento aumentam a concentração desses gases e intensificam o efeito.')

b = '<rect width="540" height="190" fill="#fff"/>'
for i, (rot, v, cor) in enumerate([('Matriz elétrica do Brasil', 88.2, VD), ('Matriz energética do Brasil', 50.0, AZ), ('Matriz energética mundial', 15.0, '#9BA7B8')]):
    y = 30 + i * 50; L = v / 100 * 280
    b += f'<rect x="210" y="{y}" width="280" height="28" rx="4" fill="#eee"/><rect x="210" y="{y}" width="{L:.0f}" height="28" rx="4" fill="{cor}"/>'
    b += T(200, y + 19, rot, 12, '#111', 'end', 700) + T(214 + L, y + 19, ('cerca de ' if i == 2 else '') + f'{v:.1f}%'.replace('.0%', '%').replace('.', ','), 12, '#111', 'start', 800)
b += T(270, 182, 'participação das fontes renováveis', 11, '#444', 'middle', 700)
fig('energia', 540, 190, b, 'Gráfico da participação das fontes renováveis nas matrizes energética e elétrica',
    'Gráfico: participação das fontes renováveis em 2024 no Brasil, segundo o Balanço Energético Nacional 2025 (MME/EPE), comparada com a média mundial aproximada.')

if __name__ == '__main__':
    import os
    tot = 0
    for k, v in F.items():
        tot += len(v); print(k, len(v))
    print('total', tot)
    json.dump(F, open('/home/claude/geo/figs.json', 'w'), ensure_ascii=False)
