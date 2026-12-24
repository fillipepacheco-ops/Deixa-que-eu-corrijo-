"""Gera o conteúdo de um livro para o leitor 3D da Mentoria PAS.

Uso:
  python3 livro_fragment.py APOSTILA.html SAIDA.html ETAPA MAPA.json BANCO.json

- APOSTILA.html: a apostila escrita no formato do modelo (sumário + <section class="cap"> por capítulo).
- ETAPA: pas1, pas2 ou pas3 (é a "prova" no banco de questões do app).
- MAPA.json: lista com um item por capítulo (na ordem das <section class="cap">). Cada item é null (sem caixa)
  ou uma lista de filtros [disciplina, conteúdo, assunto] do banco (conteúdo/assunto podem ser "" = todos),
  ou uma LISTA FECHADA {"nome": "Razão áurea", "itens": [[2017, 49], [2021, 58], ...]} quando o tema não tem tag própria
  no banco (a caixa mostra só esses itens e, no app, o "Próxima" fica dentro da lista).
- BANCO.json: o arquivo src/data/banco/<etapa>.json do repositório Deixa-que-eu-corrijo-.

Em cada capítulo com filtro entra a caixa "Pratique no banco de questões" (antes do treino, ou no fim),
com os itens oficiais daquele tema por ano. No app, tocar num item abre a questão; o botão abre o tema todo.
"""
import json, re, sys, collections

src, out, etapa, mapa_f, banco_f = sys.argv[1:6]
q = json.load(open(banco_f))
M = json.load(open(mapa_f))


def items(filters):
    r = collections.defaultdict(set)
    for x in q:
        if x.get('nul') or x.get('type', 'multiple_choice') not in ('true_false', 'multiple_choice'):
            continue
        for t in x.get('tags', []):
            for d, tt, u in filters:
                if t[0] == d and (not tt or t[1] == tt) and (not u or (len(t) > 2 and t[2] == u)):
                    r[x['y']].add(x['n'])
    return {y: sorted(v) for y, v in sorted(r.items(), reverse=True)}


def lista(L):
    ok = {(x['y'], x['n']) for x in q if not x.get('nul') and x.get('type', 'multiple_choice') in ('true_false', 'multiple_choice')}
    r = collections.defaultdict(set)
    for y, n in L['itens']:
        if (y, n) not in ok:
            sys.exit(f'item {y}/{n} não está no banco (ou não é C/E nem múltipla escolha)')
        r[y].add(n)
    it = {y: sorted(v) for y, v in sorted(r.items(), reverse=True)}
    n = sum(len(v) for v in it.values())
    rows = ''.join(f'<div class="bq-r" data-y="{y}"><b>{y}</b><span>' + ''.join(f'<i>{k}</i>' for k in v) + '</span></div>' for y, v in it.items())
    ij = json.dumps(L['itens']).replace('"', '&quot;')
    nm = L['nome']
    etq = etapa.upper().replace('PAS', 'PAS ')
    return (f'<div class="box bq" data-p="{etapa}" data-f="[]" data-i="{ij}" data-nome="{nm}"><b class="t">PRATIQUE NO BANCO DE QUESTÕES</b>'
            f'<p>Itens oficiais do {etq} sobre <strong>{nm}</strong> ({n} itens). Toque num número para resolver o item.</p>'
            f'{rows}<button class="bq-go">Resolver as {n} questões deste tema</button></div>')


def box(f):
    if isinstance(f, dict):
        return lista(f)
    it = items(f)
    n = sum(len(v) for v in it.values())
    if not n:
        return ''
    nome = ' · '.join((u or t or d) for d, t, u in f)
    rows = ''.join(f'<div class="bq-r" data-y="{y}"><b>{y}</b><span>' + ''.join(f'<i>{k}</i>' for k in v) + '</span></div>' for y, v in it.items())
    fj = json.dumps(f, ensure_ascii=False).replace('"', '&quot;')
    etq = etapa.upper().replace('PAS', 'PAS ')
    return (f'<div class="box bq" data-p="{etapa}" data-f="{fj}"><b class="t">PRATIQUE NO BANCO DE QUESTÕES</b>'
            f'<p>Tema no banco: <strong>{nome}</strong>. Estes são os itens oficiais do {etq} sobre o assunto ({n} itens). Toque num número para resolver o item.</p>'
            f'{rows}<button class="bq-go">Resolver as {n} questões deste tema</button></div>')


s = open(src, encoding='utf-8').read()
s = re.sub(r'<!--.*?-->', '', s, flags=re.S)


# Fórmulas: \( ... \) no texto e \[ ... \] em destaque, escritas em LaTeX na fonte, viram MathML
# (fração empilhada, raiz com traço, expoentes), desenhado pelo navegador como nos livros.
# Requer: pip install latex2mathml. Vírgula decimal: escreva 1{,}618.
def mathml(tex, bloco):
    from latex2mathml.converter import convert
    tex = tex.replace('&lt;', r'\lt ').replace('&gt;', r'\gt ').replace('&amp;', '&')
    tex = re.sub(r'\\(log|cos)(?![a-z])', r'\\operatorname{\1}', tex)
    m = convert(tex, display='block' if bloco else 'inline')
    m = m.replace(' xmlns="http://www.w3.org/1998/Math/MathML"', '')
    for _ in range(3):
        m = re.sub(r'<mn>([\d.]+)</mn><mrow><mo>&#x0002C;</mo></mrow><mn>(\d+)</mn>', r'<mn>\1,\2</mn>', m)
        m = re.sub(r'<mn>([\d.]+)</mn><mo>&#x0002C;</mo><mn>(\d+)</mn>', r'<mn>\1,\2</mn>', m)
    return m


if '\\(' in s or '\\[' in s:
    s = re.sub(r'\\\[(.*?)\\\]', lambda mm: mathml(mm.group(1), True), s, flags=re.S)
    s = re.sub(r'\\\((.*?)\\\)', lambda mm: mathml(mm.group(1), False), s, flags=re.S)
m = re.search(r'<div class="sumario">.*?(<div class="apresenta">.*?</div>)\s*</div>', s, flags=re.S)
intro = m.group(1) if m else ''
s = s[m.end():] if m else s
s = re.sub(r'<div class="poema">(.*?)<span', lambda mm: '<div class="poema">' + mm.group(1).strip().replace('\n', '<br>') + '<span', s, flags=re.S)
parts = s.split('<section class="cap">')
res = [f'<section class="cap" data-t="Como usar esta apostila">{intro}</section>'] if intro else []
for i, p in enumerate(parts[1:]):
    t = re.search(r'<h1>(.*?)</h1>', p).group(1)
    f = M[i] if i < len(M) else None
    b = box(f) if f else ''
    if b:
        if '<div class="treino">' in p:
            p = p.replace('<div class="treino">', b + '<div class="treino">', 1)
        else:
            k = p.rfind('</section>')
            p = p[:k] + b + p[k:]
    res.append(f'<section class="cap" data-t="{t}">' + p)
html = ''.join(res)
html = re.sub(r'\s*\n\s*', ' ', html)
html = re.sub(r'>\s+<', '><', html)
open(out, 'w', encoding='utf-8').write(html)
print(out, len(html.encode()), 'bytes;', html.count('class="box bq"'), 'caixas de questões')
