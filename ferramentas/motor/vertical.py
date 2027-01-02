# TikTok: rodar sempre com TK=1 (fecho "Comenta MENTORIA", vtimeline_tk.json). Sem TK, os tempos são os do YouTube horizontal.
import sys, os
from curta import *
from captions import CURTA_QUIZ, CURTA_QUIZ_INTRO, CURTA_CTA, CURTA_CTA_TIKTOK
TK = os.environ.get('TK') == '1'
CTAS = [(f'ccta{i}', s) for i, s in enumerate(CURTA_CTA)]
if TK: CTAS[-1] = ('cctatk', CURTA_CTA_TIKTOK)
VW, VH = 1080, 1920; SEGGAP = .35; BAND_Y0 = 400
SEGS = []; _t0 = 0.0
def addseg(**kw):
    global _t0
    kw['start'] = _t0; SEGS.append(kw); _t0 += kw['dur'] + SEGGAP
STEPS = list(dict.fromkeys(e for e, _ in CURTA)); SCOL = [YELLOW, ORANGE, RED, CYAN, YELLOW, GREEN, LILAC, ORANGE, CYAN]
addseg(kind='say', key='curta', dur=CS.dur - SEGGAP); addseg(kind='qi', key='cq', text=CURTA_QUIZ_INTRO, dur=vdur('cq') + .4)
for qk in CURTA_QUIZ: th = .4 + vdur(f'q{qk}') + COUNT; rv = max(6.0, .5 + vdur(f'a{qk}') + 1.6); addseg(kind='quiz', k=qk, th=th, rv=rv, dur=th + rv)
for i, (ck, s) in enumerate(CTAS): addseg(kind='cta', key=ck, text=s, dur=vdur(ck) + (.3 if i == 0 else 2.4), idx=i)
VTOT = _t0 + .3
def cap_at(lt): return max([i for i, s in enumerate(CS.starts) if s - .15 <= lt] or [0])
def step_of(i): return STEPS.index(CURTA[i][0])
def curta(lt): fr = background().copy(); CS.vis(fr, min(lt, CS.dur + .3), CS); return fr
def voice_list():
    v = []
    for s in SEGS: v += [(s['start'] + x, k) for x, k in CS.voice] if s['kind'] == 'say' else [(s['start'] + .15, s['key'])] if s['kind'] != 'quiz' else [(s['start'] + .4, f"q{s['k']}"), (s['start'] + s['th'] + .5, f"a{s['k']}")]
    return v
def seg_at(t):
    seg = SEGS[0]
    for s in SEGS:
        if s['start'] - SEGGAP / 2 <= t: seg = s
    return seg, t - seg['start']
def tokens(text):
    out = []
    for part in re.split(r'(\*[^*]+\*)', text): out += [[w, part.startswith('*')] for w in part.strip('*').split()]
    res = []
    for w, a in out:
        if res and re.fullmatch(r'[\.,;:!?…”"]+', w): res[-1][0] += w
        else: res.append([w, a])
    return res
def lines_of(toks, idx, maxw, size):
    fo = font('bold', size); sp = fo.getlength(' '); L, cur, cw = [], [], 0
    for i in idx:
        wl = fo.getlength(toks[i][0])
        if cur and cw + sp + wl > maxw: L.append((cur, cw)); cur, cw = [], 0
        cw += (sp if cur else 0) + wl; cur.append(i)
    return L + [(cur, cw)]
@lru_cache(64)
def plan(text, key, maxw=820, size=66):
    toks = tokens(text); L = [l[0] for l in lines_of(toks, range(len(toks)), maxw, size)]; gs = [sum(L[j:j + 2], []) for j in range(0, len(L), 2)]; pos, acc = [], 0
    for w, t in words(key): pos.append((acc, t)); acc += len(w)
    st, c = [], 0
    for w, _ in toks: st.append(pos[max([i for i in range(len(pos)) if pos[i][0] <= c] or [0])][1]); c += len(norm(w))
    return toks, gs, st
@lru_cache(256)
def kara(text, key, gi, cur, size=66, maxw=820):
    toks, gs, _ = plan(text, key); fo = font('bold', size); sp = fo.getlength(' '); L = lines_of(toks, gs[gi], maxw, size); lh = int(size * 1.35); im = Image.new('RGBA', (maxw + 60, lh * len(L) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, (ws, lw) in enumerate(L):
        x = (maxw + 60 - lw) / 2; y = 10 + li * lh
        for i in ws:
            w, acc = toks[i]; wl = fo.getlength(w)
            if i == cur: d.rounded_rectangle((x - 10, y + 4, x + wl + 10, y + size * 1.3), 14, fill=YELLOW + (255,)); d.text((x, y), w, font=fo, fill=INK + (255,))
            else: d.text((x, y), w, font=fo, fill=(CYAN if acc else WHITE) + (255,), stroke_width=4, stroke_fill=(6, 12, 20, 255))
            x += wl + sp
    return np.array(im)
def karaoke(fr, text, key, lt, y=1240): toks, gs, st = plan(text, key); cur = max([i for i in range(len(st)) if st[i] <= lt + .02] or [0]); gi = next(g for g, ix in enumerate(gs) if cur in ix); blit(fr, kara(text, key, gi, cur), 500, y)
def header(fr): chip(fr, 'OBRA DO PAS 1  ·  EXPLICADA', 500, 105, PURPLE, size=32); T(fr, 'CLIMA DE RISCO', 500, 220, 130, WHITE, 'anton'); T(fr, 'Eduardo Rajabally  ·  documentário', 500, 330, 38, YELLOW, 'bold')
def band(fr, lt):
    sm = cv2.resize(curta(lt), (1180, 664), interpolation=cv2.INTER_AREA); fr[BAND_Y0:BAND_Y0 + 664] = sm[:, 50:1130]; k = step_of(cap_at(lt))
    for y in (BAND_Y0 - 4, BAND_Y0 + 664): cv2.rectangle(fr, (0, y), (VW, y + 4), SCOL[k], -1)
    chip(fr, STEPS[k], 500, 1135, SCOL[k], INK if SCOL[k] != RED else WHITE, 44)
    for j in range(len(STEPS)): x = 500 + (j - (len(STEPS) - 1) / 2) * 90; rrect(fr, x - 38, 1190, x + 38, 1200, 5, SCOL[j] if j <= k else MID)
def cta_card(fr, lt, idx):
    def f(im): rrect(im, 60, 420, 1020, 1100, 40, YELLOW); T(im, 'MENTORIA PAS', 540, 540, 130, INK, 'anton'); T(im, 'análise completa de todas as obras', 540, 655, 42, INK); T(im, '+ treinos no estilo do PAS', 540, 715, 42, INK); rrect(im, 120, 800, 960, 900, 50, INK); T(im, 'mentoria-pas.vercel.app', 540, 850, 52, YELLOW)
    layer(fr, eo(ramp(lt, 0, .4)) if idx == 0 else 1.0, f)
    if idx == 1: pop(fr, 'COMENTA “MENTORIA”', 540, 980, 84, INK, lt, .5); T(fr, 'segue para mais obras!', 540, 1055, 40, (150, 40, 40), 'bold', P(lt, .5))
def fades(fr, t):
    for s in SEGS[1:]:
        d = t - s['start']
        if -SEGGAP <= d < .15:
            q = 1 - abs((d + SEGGAP / 2) / (SEGGAP / 2 + .15))
            if q > 0: fr = cv2.addWeighted(fr, 1 - .6 * q, np.full_like(fr, BG), .6 * q, 0)
    if t < .3: fr = cv2.convertScaleAbs(fr, alpha=.4 + 2 * t)
    if t > VTOT - .8: fr = cv2.convertScaleAbs(fr, alpha=clamp((VTOT - t) / .8))
    return fr
def vframe(t):
    fr = starbg(VW, VH).copy(); header(fr); seg, lt = seg_at(t)
    if seg['kind'] == 'say': band(fr, lt); i = cap_at(lt); karaoke(fr, CURTA[i][1], f'curta_{i}', lt - CS.starts[i], 1330)
    elif seg['kind'] == 'qi': pop(fr, 'ENTENDEU?', 500, 700, 170, YELLOW, lt, .1); karaoke(fr, seg['text'], seg['key'], lt - .15, 1000)
    elif seg['kind'] == 'quiz': T(fr, 'CERTO OU ERRADO?', 500, 430, 60, YELLOW, 'anton'); quiz_frame(fr, seg['k'], max(0, lt), seg['th'], seg['rv'], cx=500, top=510, wide=880, qsize=44, wsize=36, label='TREINO PAS')
    else: cta_card(fr, max(0, lt), seg['idx']); karaoke(fr, seg['text'], seg['key'], max(0, lt) - .15, 1300)
    return fades(fr, t)
def render(lo, hi, out, fn, size):
    p = pipe(out, size)
    for f in range(int(lo * FPS), int(min(hi, VTOT) * FPS)): p.stdin.write(fn(f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
if __name__ == '__main__':
    if sys.argv[1] == 'info':
        _f = [next(i for i, c in enumerate(CURTA) if c[0] == e) for e in STEPS]; _O = [0.0] + [CS.starts[i] - .3 for i in _f[1:]] + [s['start'] for s in SEGS[1:]]; _K = ['say'] * len(_f) + [{'qi': 'say'}.get(s['kind'], s['kind']) for s in SEGS[1:]]
        print('VTOT', VTOT, [round(x, 1) for x in _O]); json.dump({'total': VTOT, 'demo': demos_of(CS) if 'demos_of' in globals() else [], 'offs': _O, 'durs': [y - x for x, y in zip(_O, _O[1:] + [VTOT])], 'keys': _K, 'voice': voice_list(), 'quizmarks': [(0, s['th'], s['rv'], QUIZ[s['k']][1], s['start']) for s in SEGS if s['kind'] == 'quiz']}, open('vtimeline_tk.json' if TK else 'vtimeline.json', 'w'))
    elif sys.argv[1] == 'part': render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], vframe, (VW, VH))
