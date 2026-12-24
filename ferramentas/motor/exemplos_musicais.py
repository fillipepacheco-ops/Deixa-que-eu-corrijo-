# DESDE "Palmares 1999": corte (acorde curto de guitarra, para o contratempo do reggae) no DEMO: uma voz por nota do acorde.
# DESDE "Sinfonia nº 2, Brasília": mais instrumentos no DEMO: xilo (xilofone, nota midi) e caixa (caixa-clara, intensidade). O volume dos exemplos é limitado pelo RMS no toca().
# grade(): ritmo em bolinhas (16 passos) e bate(): força da batida para animar o tambor -> ver no fim deste arquivo.
# DESDE "Saga da Amazônia": violao (cordas dedilhadas) também entra no DEMO.
# DESDE "Sinfonia das Florestas" o audio.py aceita no mesmo DEMO: violino, viola, cello, baixo, flauta, metal (trompas) e a percussão (bumbo, surdo...).
# Mais instrumentos no DEMO: apito (agudo), bumbo (grave), tic (relógio), cora (coração), passo, grave, agudo, agogo (nota = intensidade 0..1).
# DESDE "Tiro ao Álvaro" o audio.py toca SAMBA: DEMO aceita surdo, pandeiro, tamborim (nota = intensidade 0..1, tempos) e voz (nota midi, tempos; 0 = pausa).
# Para cordas barrocas (violino, cravo...), usar a versão anterior do audio.py (commit "Capa do Concerto Grosso").
# Exemplos musicais ORIGINAIS com instrumentos (feito para o Concerto Grosso de Corelli). Copiar estas funções para o scenes.py da obra.
# No captions.py: DEMO = {'nome': (segundos por tempo, [(instrumento, nº de músicos, ganho, cor, [(nota midi ou 0 = pausa, tempos), ...]), ...])}
#   instrumentos do audio.py: violino, viola, cello, baixo, cravo | cores: v1, v2, c, r ou None (toca, mas não aparece)
#   PAUSA = {'par_3': 'nome'}  -> o exemplo toca depois dessa fala
#   def ddur(n): q, V = DEMO[n]; return q * max(sum(d for _, d in v[4]) for v in V)
# No scenes.py: em Scene.__init__, somar (ddur(PAUSA[k]) + .7 if k in PAUSA else 0) ao t depois da fala k;
#   DS = .3 ; def demos_of(sc): return [(st + vdur(k) + DS, PAUSA[k]) for st, (_, k) in zip(sc.starts, sc.voice) if k in PAUSA]
# No render.py info e no vertical.py info, gravar 'demo': demos_of(...) no timeline (somando OFFS no render.py).
# Sem exemplos: DEMO = {}, PAUSA = {} e def ddur(n): return 0. Escrever sempre na tela "exemplo nosso: não é a melodia da obra".
# ---------- exemplos musicais na tela ----------
VC = {'v1': YELLOW, 'v2': CYAN, 'c': ORANGE, 'r': LILAC}
def ds(key): return vdur(key) + DS
def rolo(im, nome_, d, x0, x1, y0, y1, a=1.0, aviso=True):
    """notas como barras: tempo na horizontal, altura do som na vertical"""
    q, V = DEMO[nome_]; Tt = ddur(nome_); V = [v for v in V if v[3]]; M = [m for v in V for m, _ in v[4] if m]; lo, hi = min(M) - 1, max(M) + 1; Y = lambda m: lerp(y1 - 24, y0 + 24, (m - lo) / (hi - lo)); X = lambda t: lerp(x0 + 20, x1 - 20, t / Tt); h = min(15, (y1 - y0 - 48) / (hi - lo) * .85)
    def f(v):
        rrect(v, x0, y0, x1, y1, 22, DARK); rrect(v, x0, y0, x1, y1, 22, MID, 3)
        for inst, n, g, c, notas in V:
            t = 0
            for m, k in notas:
                t1 = t + k * q
                if m: on = t <= d < t1; z = h * (1.35 if on else 1); rrect(v, X(t) + 2, Y(m) - z, X(t1) - 3, Y(m) + z, 6, WHITE if on else VC[c] if d >= t else mix(VC[c], DARK, .72))
                t = t1
        if 0 <= d <= Tt: line(v, (X(d), y0 + 8), (X(d), y1 - 8), WHITE, 4)
        if aviso: T(v, 'exemplo nosso: não é a melodia da obra', (x0 + x1) / 2, y1 + 26, 27, SILVER, 'it')
    layer(im, a, f)
def quem(nome_, d):
    """(trio toca, orquestra toca) no instante d do exemplo"""
    if d < 0 or d > ddur(nome_): return 0, 0
    b = d / DEMO[nome_][0]; t = b < 8 if nome_ == 'abre' else (b % 8) < 4; return int(t), int(not t)

def grade(im, nome_, d, x0, x1, y0, dy, labs, a=1.0):
    """ritmo em passos: cada bolinha é uma batida"""
    q, V = DEMO[nome_]
    def f(v):
        for r, ((inst, n, g, c, notas), lab) in enumerate(zip(V, labs)):
            y = y0 + r * dy; cc = VC[c]; T(v, lab, x0 - 24, y, 38, cc, 'bold', 1, 'rc'); k0 = int(d / q) if 0 <= d < ddur(nome_) else -1
            for k in range(16): x = lerp(x0 + 20, x1 - 20, k / 15); z = notas[k][0]; on = k0 % 16 == k and k0 >= 0; circ(v, (x, y), 9 + (17 * z if z else 0) + (7 if on and z else 0), (WHITE if on else cc) if z else (GREY if on else MID))
        T(v, 'exemplo nosso: ritmo inspirado, não copiado', (x0 + x1) / 2, y0 + dy * len(labs) - 14, 28, SILVER, 'it')
    layer(im, a, f)
def bate(nome_, d, inst):
    """força da batida (0..1) do instrumento no instante d"""
    q, V = DEMO[nome_]; b = 0
    for v in V:
        if v[0] == inst:
            t = 0
            for m, k in v[4]:
                if m and t <= d < t + .16: b = max(b, 1 - (d - t) / .16)
                t += k * q
    return b
