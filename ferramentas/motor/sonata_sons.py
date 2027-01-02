# Sons de "Sinfonia nº 40" (Mozart, PAS 2): trilha em sol menor (trocar CH e MEL do audio.py por estes; BEAT = 60 / 116), ev/em/boing_ e exemplo de efeitos por obra (colar no lugar do bloco "if TLF[0] == 'v'" do audio.py).
# O tema de Mozart (domínio público, simplificado) em DEMO está no fim deste arquivo, comentado: copiar para o captions.py.
CH = [(43, [58, 62, 67]), (43, [58, 62, 67]), (48, [60, 63, 67]), (38, [57, 60, 66]), (43, [58, 62, 67]), (39, [58, 63, 67]), (45, [57, 60, 63]), (38, [57, 62, 66])]
MEL = [[(0, 70, 2), (2, 74, 1), (3, 79, 2), (5, 77, 1)], [(0, 75, 1), (1, 74, 2), (3, 70, 3)], [(0, 75, 1), (1, 74, 1), (2, 72, 1), (3, 79, 2), (5, 75, 1)], [(0, 74, 3), (3, 66, 1), (4, 69, 1), (5, 72, 1)], [(0, 70, 2), (2, 69, 1), (3, 67, 3)], [(0, 75, 1), (1, 74, 1), (2, 72, 1), (3, 70, 2), (5, 67, 1)], [(0, 72, 2), (2, 75, 1), (3, 69, 3)], [(0, 74, 1), (1, 72, 1), (2, 69, 1), (3, 66, 3)]]
def ev(fn, key, wd=None, d=0.0, k=0, **kw): fn(VO[key] + (WT(key, wd, k) if wd else 0) + d, **kw) if key in VO else None
def em(fn, key, wd=None, d=0.0, dur=3.0, k=0, **kw): (lambda a: fn(a, a + dur, **kw))(VO[key] + (WT(key, wd, k) if wd else 0) + d) if key in VO else None
def tim(at, n=1, g=.07):
    """taças que se tocam"""
    for j in range(n): t = np.arange(int(1.1 * SR)) / SR; f = (2093, 2349, 2637)[j % 3]; add(sfx, sum(np.sin(2 * np.pi * f * r * t) * q * np.exp(-t * e) for r, q, e in ((1, 1, 4.5), (2.32, .5, 7), (4.25, .25, 11))) * np.minimum(1, t / .002) * g, (at + .16 * j) * SR)
def enche(at, du=1.1, g=.05):
    d = du
    """líquido enchendo a taça: o som sobe"""
    n = int(d * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (np.sin(2 * np.pi * np.cumsum(380 + 620 * (t / d) ** 2 + 40 * np.sin(2 * np.pi * 21 * t)) / SR) * .7 + (lp(x, .4) - lp(x, .15))) * np.sin(np.pi * np.minimum(1, t / d)) ** .6 * g, at * SR)
def triste_(at, g=.05): [add(sfx, ny(m, 2.2) * g * 1.6, (at + .22 * k) * SR) for k, m in enumerate((70, 66, 63, 58))]
def grito_(at, g=.09): tone(at, 233, .5, g, 6)
def boing_(at, g=.07): n = int(.5 * SR); t = np.arange(n) / SR; add(sfx, np.sin(2 * np.pi * np.cumsum(330 + 620 * np.minimum(1, t / .3) + 20 * np.sin(2 * np.pi * 11 * t)) / SR) * np.exp(-t * 4) * g, at * SR)

passa = lambda ks: [vpag_(VO[k] + .1, .05) for k in ks if k in VO]
if TLF[0] == 'v':
    ev(tone, 'curta_0', 'angustia', f=147, dur=1, g=.09, dec=3); ev(folha, 'curta_1'); ev(luz_, 'curta_1', 'mozart'); ev(moeda_, 'curta_1', '1788', n=2, g=.05); [ev(clique_, 'curta_2', x) for x in ('primeiro', 'cinco')]
    [ev(tone, 'curta_3', x, f=f, dur=.5, g=.08, dec=6) for x, f in (('duas', 311), ('uma', 294))]; ev(tone, 'curta_4', 'semitom', f=294, dur=.9, g=.09, dec=4); ev(sopra_, 'curta_4', 'parece', d=1.2, g=.06); ev(luz_, 'curta_4', 'motivo')
    em(tremor_, 'curta_5', 'violas', dur=3, g=.05); ev(tone, 'curta_6', 'sol', f=196, dur=1, g=.09, dec=3); ev(luz_, 'curta_6', 'si'); [ev(clique_, 'curta_7', x) for x in ('exposicao', 'forma')]; ev(rac_, 'curta_8', 'tempestade', g=.4); em(vento, 'curta_8', dur=7, g=.05); ev(vidro_, 'curta_8', 'quebrando', g=.05)
    ev(luz_, 'curta_9', 'claro'); ev(tone, 'curta_9', 'sol', f=196, dur=1.2, g=.10, dec=3); ev(luz_, 'curta_11', 'motivo'); ev(tone, 'curta_11', 'nao', k=1, f=147, dur=1.2, g=.09, dec=3); [ev(clique_, 'curta_12', x) for x in ('musica', 'classicismo', 'exposicao', 'desenvolvimento', 'reexposicao')]
else:
    [tone(.6 + .32 * k, f, .5, .09, 5) for k, f in enumerate((622, 587, 587))]; ev(luz_, 'intro', 'abra')
    [ev(clique_, 'par_0', x) for x in ('celular', 'filme', 'comercial')]; ev(luz_, 'par_1', 'mozart'); [ev(tone, 'par_2', x, d=.35, f=196, dur=.35, g=.08, dec=7) for x in ('letra', 'personagem', 'historia')]; em(chuva_, 'par_3', dur=8, g=.03); ev(luz_, 'par_4', 'mexer')
    ev(luz_, 'aut_0', 'menino'); ev(palmas_, 'aut_1', 'reis', b=0) if 0 else None; em(palmas_, 'aut_1', 'reis', dur=2.4, g=.03); [ev(clique_, 'aut_2', x) for x in ('haydn', 'beethoven')]; [ev(luz_, 'aut_3', x, n=3) for x in ('equilibrio', 'clareza')]; ev(sino, 'aut_4', '1791', f=220, g=.08); em(passos_c, 'aut_4', 'seiscentas', dur=.1) if 0 else None; ev(folha, 'aut_4', 'deixou')
    ev(pena_, 'ctx_0', 'anotou'); ev(folha, 'ctx_1'); ev(luz_, 'ctx_1', 'numero'); ev(clique_, 'ctx_2', 'quatro', n=4); em(relo_, 'ctx_3', 'dura', dur=3, g=.05); [ev(folha, 'ctx_4', x) for x in ('39', '40', '41')]; [tone(V0('ctx_5', 'seis') + .35 * k, 392 * 2 ** (x / 12), .5, .07, 6) for k, x in enumerate((0, 2, 3, 5, 7, 8))]
    [ev(tone, 'f1_1', x, k=k, f=f, dur=.5, g=.09, dec=5) for x, k, f in (('mi', 0, 622), ('re', 0, 587), ('re', 1, 587))]; ev(luz_, 'f1_2', 'motivo'); [ev(tone, 'f1_3', x, f=f, dur=.7, g=.10, dec=5) for x, f in (('mi', 622), ('re', 587))]; ev(sopra_, 'f1_4', 'suspiro', d=1.4, g=.07); ev(boing_, 'f1_5', 'salta'); ev(queda_, 'f1_5', 'escorrega', g=.04); ev(clique_, 'f1_6', 'pergunta'); ev(clique_, 'f1_6', 'resposta')
    em(tremor_, 'f2_2', 'notas', dur=5, g=.05); ev(luz_, 'f2_3', 'violinos'); [ev(clique_, 'f2_4', x) for x in ('flauta', 'oboes', 'fagotes', 'trompas', 'cordas', 'clarinetes')]; [ev(tone, 'f2_5', x, d=.3, f=175, dur=.4, g=.09, dec=7) for x in ('trompetes', 'timpanos')]; ev(pancada, 'f2_6', 'forte', g=.7); ev(prato_, 'f2_6', 'forte', g=.05)
    [ev(clique_, 'f3_1', x) for x in ('exposicao', 'desenvolvimento', 'reexposicao')]; em(chuva_, 'f3_2', dur=8, g=.03); em(passos_c, 'f3_3', dur=3, g=.08); em(aves_, 'f3_4', dur=8, g=.03); ev(tone, 'f3_5', 'menor', f=196, dur=.9, g=.09, dec=3); ev(luz_, 'f3_5', 'maior'); ev(vira_, 'f3_6', 'repete')
    ev(vidro_, 'f4_1', 'desmonta', g=.07); ev(whoosh, 'f4_2', 'joga'); em(vento, 'f4_3', dur=7, g=.07); ev(rac_, 'f4_3', 'perde', g=.3); [ev(pancada, 'f4_4', x, g=.35) for x in ('brigam', 'outro')]; [ev(clique_, 'f4_5', x) for x in ('frase', 'pedaco', 'tres')]; ev(eco_, 'f4_6', 'eco', g=.06); ev(luz_, 'f4_6', 'caminho')
    ev(tranca_, 'f5_1', 'cheguei', g=.3); ev(luz_, 'f5_2', 'claro'); ev(rangep_, 'f5_3', 'porta', g=.05); ev(pancada, 'f5_3', 'fechou', g=.6); [ev(pancada, 'f5_5', 'menor', d=-.5 + .3 * k, g=.6) for k in range(3)]; [ev(clique_, 'f5_6', x) for x in ('partida', 'perda', 'volta')]
    ev(rufo_, 'f6_1', 'guerra', b=0) if 0 else None; ev(pancada, 'f6_1', 'guerra', g=.6); ev(moeda_, 'f6_1', 'dinheiro', n=6, g=.06); ev(sino, 'f6_2', f=196, g=.07); ev(tone, 'f6_3', 'cuidado', f=220, dur=.5, g=.09, dec=6); ev(luz_, 'f6_4', 'jupiter'); ev(vira_, 'f6_5', 'mas'); ev(luz_, 'f6_5', 'clarinetes'); ev(folha, 'f6_6', 'carta'); em(passos_c, 'f6_6', 'saiu', dur=2, g=.08)
    [ev(clique_, 'conc_1', x) for x in ('motivo', 'contraste', 'tonalidade')]; ev(luz_, 'conc_2', 'leveza'); ev(tone, 'conc_2', 'paixao', f=147, dur=1, g=.10, dec=3); ev(pena_, 'conc_3', 'copiou')
    ev(luz_, 'gen_0', 'olho'); [ev(clique_, 'gen_1', x) for x in ('sinfonia', 'classicismo', 'forma')]; [ev(tone, 'gen_2', x, f=220, dur=.35, g=.08, dec=7) for x in ('musica', 'literatura')]; [ev(clique_, 'gen_3', x) for x in ('sonata', 'ja')]; [ev(clique_, 'gen_4', x) for x in ('historia', 'fisica', 'arcadismo')]
    ev(folha, 'ofi_0'); ev(pagina_, 'ofi_1'); [ev(clique_, 'ofi_2', x) for x in ('exposicao', 'desenvolvimento', 'recapitulacao')]; ev(luz_, 'ofi_3', 'mozart'); ev(carimba_, 'ofi_4', 'certo', g=.3); ev(carimba_, 'ofi_4', 'errado', g=.3); ev(luz_, 'ofi_5', 'motivo')
    [ev(clique_, 'out', x, n=1, g=.08) for x in ('obra', 'motivo', 'comeco', 'forma', 'surpresa', 'lenda', 'lembre')]; em(palmas_, 'out', 'bons', dur=3, g=.03)
# _A = [(75, .5), (74, .5)]; tema: três vezes _A + [(74, 1)], depois si bemol (82), escorrega até dó (72); a frase se repete um grau abaixo. Ver também viola em colcheias (58, 62).
