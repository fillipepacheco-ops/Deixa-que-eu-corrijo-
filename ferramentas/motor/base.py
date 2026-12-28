# Núcleo do scenes.py (Scene, shots, w, card, cols, head), separado para os arquivos de desenho importarem.
from engine import *
import wave, unicodedata
from captions import QUIZ, CAPS, DEMO, PAUSA, ddur
GAP, LEAD, TAIL = .55, .9, 1.5
def vdur(key): w = wave.open(f'voz/{key}.wav'); return w.getnframes() / w.getframerate()
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
@lru_cache(None)
def words(key): return [(norm(w['w']), w['t']) for w in json.load(open(f'voz/{key}.json'))]
@lru_cache(None)
def wt(key, word, n=0):
    k = [t for w, t in words(key) if w.startswith(norm(word))] or [t for w, t in words(key) if norm(word) in w]
    if len(k) <= n: raise KeyError(f'{key}: {word} {[w for w, _ in words(key)]}')
    return k[n]
class Scene:
    def __init__(self, key, tag, caps, vis, fixed=None, color=PURPLE):
        self.key, self.tag, self.caps, self.vis, self.color = key, tag, caps, vis, color; self.starts, self.voice = [], []; t = LEAD
        for i, c in enumerate(caps): self.starts.append(t); self.voice.append((t, f'{key}_{i}')); t += vdur(f'{key}_{i}') + GAP + (ddur(PAUSA[f'{key}_{i}']) + .7 if f'{key}_{i}' in PAUSA else 0)
        self.capend = t - GAP; self.dur = fixed if fixed else self.capend + TAIL
DS = .3
def demos_of(sc): return [(st + vdur(k) + DS, PAUSA[k]) for st, (_, k) in zip(sc.starts, sc.voice) if k in PAUSA]
def shots(lst):
    def vis(fr, t, sc):
        for n, (i0, fn) in enumerate(lst):
            s = sc.starts[i0]; a0 = .1 if n == 0 else s - .1; e = sc.starts[lst[n + 1][0]] - .45 if n + 1 < len(lst) else sc.dur + 1; a = win(t, a0, e)
            if a > 0:
                w = lambda word, k=0, i0=i0: wt(f'{sc.key}_{i0}', word, k) - .08
                layer(fr, a, lambda im: fn(im, t - s, w))
    return vis
P = lambda u, a, d=.6: eo(ramp(u, a, d))
STOPS = ['O PLANETA COM FEBRE', 'O RISCO NA PORTA DE CASA', 'QUEM PAGA A CONTA?', 'DE ONDE VEM O CARBONO', 'TRÊS VERBOS PARA AGIR', 'DÁ PARA REVERTER?']
PCOL = [RED, CYAN, YELLOW, ORANGE, GREEN, LILAC]
SKY = (20, 34, 56)
def bgfill(im, c, y0=0, y1=H, x0=0, x1=W): cv2.rectangle(im, (int(x0), int(y0)), (int(x1), int(y1)), c, -1)
@lru_cache(8)
def grad(c1, c2, h=H): g = np.linspace(0, 1, h)[:, None, None]; return np.repeat((np.array(c1) * (1 - g) + np.array(c2) * g).astype(np.uint8), W, 1)
def sky(im, c1, c2): im[:] = grad(c1, c2)
def stop(num):
    def fn(im, u, w):
        u += .8; c = PCOL[num - 1]
        for k in range(4): q = (u * .45 + k / 4) % 1; circ(im, (960, 285), 120 + 620 * q, mix(c, BG, .35 + .65 * q), 6)
        rrect(im, 320, 380, 1600, 740, 40, DARK); rrect(im, 320, 380, 1600, 740, 40, c, 6)
        warn(im, 960 + (7 * math.sin(u * 45) if u % 1.5 < .4 else 0), 262, 1.2 * max(.05, back(ramp(u, .1, .5))), c)
        pop(im, f'ALERTA {num}', 960, 470, 84, c, u, .4); pop(im, STOPS[num - 1], 960, 610, 130, WHITE, u, .8, maxw=1200)
        for k in range(6): x = 710 + k * 100; circ(im, (x, 806), 20, PCOL[k] if k < num else MID); T(im, str(k + 1), x, 806, 24, INK if k < num else GREY)
    return fn
def head(im, s, u, at=0, color=WHITE, y=165, size=74): pop(im, s, 960, y, size, color, u, at, maxw=1700)
def card(im, x0, y0, x1, y1, c, q, fn=None, bw=5, fill=DARK):
    def f(v):
        rrect(v, x0, y0, x1, y1, 28, fill); rrect(v, x0, y0, x1, y1, 28, c, bw)
        if fn: fn(v)
    layer(im, q, f)
def cols(im, u, items, y0=270, y1=790, size=62, gap=36, x0=130, x1=1790, dy=62):
    """cartões lado a lado: (rótulo, instante, cor, desenho(v, x, meio), sub)"""
    n = len(items); wd = (x1 - x0 - gap * (n - 1)) / n
    layer(im, .3, lambda v: [rrect(v, x0 + k * (wd + gap), y0, x0 + k * (wd + gap) + wd, y1, 28, (190, 170, 220), 4) for k in range(n)])
    for k, it in enumerate(items):
        x = x0 + wd / 2 + k * (wd + gap); q = P(u, it[1] - .15); sub = it[4] if len(it) > 4 else None; yy = y1 - (max(dy + 44, 76 + size * .68) if sub else dy)
        card(im, x - wd / 2, y0, x + wd / 2, y1, it[2], q, lambda v, it=it, x=x: it[3](v, x) if it[3] else None); T(im, it[0], x, yy, size, it[2], 'anton', q, maxw=int(wd - 40))
        if sub: T(im, sub, x, y1 - 50, 34, WHITE, 'med', q, maxw=int(wd - 36))
