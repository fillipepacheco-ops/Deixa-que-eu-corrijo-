from vertical import *
def cbox(fr, text, a, col=YELLOW): layer(fr, .96, lambda im: (rrect(im, 150, 868, 1770, 1036, 26, (10, 24, 36)), rrect(im, 150, 868, 1770, 1036, 26, MID, 2), rrect(im, 150, 884, 162, 1020, 6, col))); blit(fr, capspr(text), 960, 952, a)
def hframe(t):
    seg, lt = seg_at(t)
    if seg['kind'] == 'say':
        fr = curta(lt); i = cap_at(lt); k = step_of(i); cbox(fr, CURTA[i][1], eo(ramp(lt, CS.starts[i] - .15, .25)), SCOL[k]); chip(fr, STEPS[k], 60, 56, SCOL[k], INK if SCOL[k] != RED else WHITE, 32, 1.0, anchor='l', pad=24)
        for j in range(len(STEPS)): w_ = W / len(STEPS); cv2.rectangle(fr, (int(j * w_), 1066), (int((j + 1) * w_) - 4, 1074), SCOL[j] if j <= k else (36, 58, 76), -1)
    elif seg['kind'] == 'qi': fr = background().copy(); pop(fr, 'ENTENDEU?', 960, 380, 220, YELLOW, lt, .1); pop(fr, 'CERTO OU ERRADO?', 960, 610, 100, WHITE, lt, 1.6); cbox(fr, seg['text'], 1)
    elif seg['kind'] == 'quiz': fr = background().copy(); T(fr, 'CERTO OU ERRADO?', 960, 112, 60, YELLOW, 'anton'); quiz_frame(fr, seg['k'], max(0, lt), seg['th'], seg['rv'], top=200, label='TREINO PAS')
    else:
        fr = background().copy(); a = P(lt, 0, .4) if seg['idx'] == 0 else 1.0
        layer(fr, a, lambda im: (rrect(im, 260, 130, 1660, 800, 40, YELLOW), T(im, 'MENTORIA PAS', 960, 260, 150, INK, 'anton'), T(im, 'análise completa de todas as obras  +  treinos no estilo do PAS', 960, 390, 42, INK), rrect(im, 520, 460, 1400, 570, 55, INK), T(im, 'mentoria-pas.vercel.app', 960, 515, 58, YELLOW)))
        if seg['idx'] == 1: pop(fr, 'LINK NA DESCRIÇÃO', 960, 685, 104, INK, lt, .5)
        cbox(fr, seg['text'], 1)
    T(fr, 'CLIMA DE RISCO  ·  PAS 1', 1860, 56, 26, SILVER, 'bold', 1.0, 'rc'); return fades(fr, t)
if __name__ == '__main__': render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], hframe, (W, H))
