"""Gera o conteúdo de um livro para o leitor 3D da Mentoria PAS.

Uso:
  python3 livro_fragment.py APOSTILA.html SAIDA.html ETAPA MAPA.json BANCO.json

- APOSTILA.html: a apostila escrita no formato do modelo (sumário + <section class="cap"> por capítulo).
- ETAPA: pas1, pas2 ou pas3 (é a "prova" no banco de questões do app).
- MAPA.json: lista com um item por capítulo (na ordem das <section class="cap">). Cada item é null (sem caixa)
  ou uma lista de filtros [disciplina, conteúdo, assunto] do banco (conteúdo/assunto podem ser "" = todos),
  ou uma LISTA FECHADA {"nome": "Razão áurea", "itens": [[2017, 49], [2021, 58], ...]} quando o tema não tem tag própria
  no banco (a caixa mostra só esses itens e, no app, o "Próxima" fica dentro da lista). Itens do tipo B (numéricos) também entram.
  A lista pode vir de OUTRA prova com "prova": "enem" (ou unb, ita...): o banco é lido na mesma pasta do BANCO.json.
  ATENÇÃO: quem comprou só uma etapa não tem o banco das outras etapas do PAS. Só use "enem", "unb", "ita", "ime" ou "afa", que vêm com qualquer curso.
  Língua estrangeira do ENEM: acrescente "lang": "i" (inglês) ou "e" (espanhol), porque o número da questão se repete nas duas línguas.
  Para duas ou mais caixas no mesmo capítulo, use uma lista de listas fechadas: [{...}, {...}].
- BANCO.json: o arquivo src/data/banco/<etapa>.json do repositório Deixa-que-eu-corrijo-.

Em cada capítulo com filtro entra a caixa "Pratique no banco de questões" (antes do treino, ou no fim),
com os itens oficiais daquele tema por ano. No app, tocar num item abre a questão; o botão abre o tema todo.
"""
import json, os, re, sys, collections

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


NOMES = {'pas1': 'PAS 1', 'pas2': 'PAS 2', 'pas3': 'PAS 3', 'unb': 'Vestibular da UnB', 'enem': 'ENEM', 'ita': 'ITA', 'ime': 'IME', 'afa': 'AFA'}
BANCOS = {etapa: q}


def lista(L):
    pv = L.get('prova', etapa)
    if pv != etapa and pv.startswith('pas'):
        sys.exit(f'{pv}: quem comprou só o {etapa} não tem esse banco; use enem, unb, ita, ime ou afa')
    if pv not in BANCOS:
        BANCOS[pv] = json.load(open(os.path.join(os.path.dirname(os.path.abspath(banco_f)), pv + '.json')))
    # "lang": "i" (inglês) ou "e" (espanhol): no ENEM, as questões 1 a 5 existem nas duas línguas com o mesmo número
    lg = L.get('lang')
    BL = [x for x in BANCOS[pv] if not lg or x.get('lang') == lg]
    ct = collections.Counter((x['y'], x['n']) for x in BL)
    ok = {(x['y'], x['n']) for x in BL if not x.get('nul') and x.get('type', 'multiple_choice') != 'essay' and x.get('ans')}
    r = collections.defaultdict(set)
    for y, n in L['itens']:
        if (y, n) not in ok:
            sys.exit(f'item {pv} {y}/{n} não está no banco, foi anulado ou é discursivo')
        if ct[(y, n)] > 1:
            sys.exit(f'item {pv} {y}/{n} se repete no banco (dois cadernos): o app não saberia qual abrir')
        r[y].add(n)
    it = {y: sorted(v) for y, v in sorted(r.items(), reverse=True)}
    n = sum(len(v) for v in it.values())
    rows = ''.join(f'<div class="bq-r" data-y="{y}"><b>{y}</b><span>' + ''.join(f'<i>{k}</i>' for k in v) + '</span></div>' for y, v in it.items())
    ij = json.dumps([[y, k, lg] if lg else [y, k] for y, k in L['itens']]).replace('"', '&quot;')
    nm = L['nome']
    cb = pv.startswith('pas') or pv == 'unb'
    tx = (f"{'Itens oficiais' if n > 1 else 'Item oficial'} do {NOMES[pv]} sobre <strong>{nm}</strong> ({n} {'itens' if n > 1 else 'item'}). Toque {'num número' if n > 1 else 'no número'} para resolver o item." if cb else
          f"Questões do {NOMES[pv]} para treinar <strong>{nm}</strong> ({n} {'questões' if n > 1 else 'questão'}). Toque {'num número' if n > 1 else 'no número'} para resolver.")
    return (f'<div class="box bq" data-p="{pv}" data-f="[]" data-i="{ij}" data-nome="{nm}"><b class="t">PRATIQUE NO BANCO DE QUESTÕES</b>'
            f'<p>{tx}</p>'
            f"{rows}<button class=\"bq-go\">Resolver {f'as {n} questões' if n > 1 else 'a questão'} deste tema</button></div>")


def box(f):
    if isinstance(f, dict):
        return lista(f)
    if f and isinstance(f[0], dict):
        return ''.join(lista(x) for x in f)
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
    # decimal na base de uma potência: 1,5² sai como <mn>1</mn>,<msup><mn>5</mn>...; junta em <msup><mn>1,5</mn>
    m = re.sub(r'<mn>(\d+)</mn>(?:<mrow>)?<mo>&#x0002C;</mo>(?:</mrow>)?<(msup|msub)><mn>(\d+)</mn>', r'<\2><mn>\1,\3</mn>', m)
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
# o espaço entre duas marcas de texto (</strong> <math>, </em> <strong>...) precisa sobreviver à limpeza
I = r'(?:em|strong|s|b|sub|sup|math)'
html = re.sub(rf'(</{I}>) (?=<{I}\b)', r'\1&#32;', html)
html = re.sub(r'>\s+<', '><', html)
open(out, 'w', encoding='utf-8').write(html)
print(out, len(html.encode()), 'bytes;', html.count('class="box bq"'), 'caixas de questões')
