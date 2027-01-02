import sys, os, subprocess
from script import *
BAND = .42; HUDNAME = 'CLIMA DE RISCO  ·  PAS 1ª ETAPA'; B1 = (120, 34, 44)
def capspr(s):
    for z, m in ((42, 1500), (36, 1560), (31, 1580)):
        r = rich(s, z, m)
        if r.shape[0] <= 150: break
    return r
def caption(fr, sc, t):
    if not sc.caps or t < sc.starts[0] - .3: return
    pa = eo(ramp(t, sc.starts[0] - .3, .3)) * (1 - ramp(t, sc.dur - .5, .3))
    layer(fr, pa * .96, lambda im: (rrect(im, 150, 868, 1770, 1036, 26, (10, 24, 36)), rrect(im, 150, 868, 1770, 1036, 26, MID, 2), rrect(im, 150, 884, 162, 1020, 6, sc.color)))
    i = max([k for k, s in enumerate(sc.starts) if s <= t] or [0]); a = eo(ramp(t, sc.starts[i], .25)); blit(fr, capspr(sc.caps[i]), 960, 952 + 10 * (1 - a), a * pa)
def hud(fr, si, t):
    sc = SCENES[si]; gt = OFFS[si] + t
    if si > 0: a = 1 - ramp(t, sc.dur - .4, .3); chip(fr, sc.tag, 60, 56, sc.color, WHITE if sc.color in (PURPLE, RED, BLUE) else INK, 28, a * eo(ramp(t, .3, .4)), anchor='l', pad=22); T(fr, HUDNAME, 1860, 56, 24, SILVER, 'bold', a, 'rc')
    for k, s in enumerate(SCENES):
        x0, x1 = OFFS[k] / TOTAL * W, (OFFS[k] + s.dur) / TOTAL * W - 3; cv2.rectangle(fr, (int(x0), 1066), (int(x1), 1074), (36, 58, 76), -1); fx = min(x1, gt / TOTAL * W)
        if fx > x0: cv2.rectangle(fr, (int(x0), 1066), (int(fx), 1074), s.color, -1)
def band_in(fr, q): l = lerp(-300, W + 320, eio(q)); poly(fr, [(l, 0), (l - 300, H), (-400, H), (-400, 0)], B1); poly(fr, [(l, 0), (l - 300, H), (l - 360, H), (l - 60, 0)], YELLOW)
def band_out(fr, q): l = lerp(-300, W + 320, eio(q)); poly(fr, [(l, 0), (l - 300, H), (W + 500, H), (W + 500, 0)], B1); poly(fr, [(l, 0), (l - 300, H), (l - 240, H), (l + 60, 0)], YELLOW)
def frame(si, t, clean=False):
    sc = SCENES[si]; fr = background().copy(); sc.vis(fr, t, sc)
    if clean: return fr
    caption(fr, sc, t); hud(fr, si, t)
    if si > 0 and t < BAND: band_out(fr, t / BAND)
    if si < len(SCENES) - 1 and t > sc.dur - BAND: band_in(fr, (t - sc.dur + BAND) / BAND)
    if si == 0 and t < .6: fr = cv2.convertScaleAbs(fr, alpha=t / .6)
    if si == len(SCENES) - 1 and t > sc.dur - 1.2: fr = cv2.convertScaleAbs(fr, alpha=clamp((sc.dur - t) / 1.2))
    return fr
def pipe(out, size=(W, H)):
    return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{size[0]}x{size[1]}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE)
def render_scene(si, out):
    p = pipe(out[:-4] + '.part.mp4')
    for f in range(int(round(SCENES[si].dur * FPS))): p.stdin.write(frame(si, f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.rename(out[:-4] + '.part.mp4', out)
def sheet(imgs, out, cols=4, sz=(640, 360)):
    S = Image.new('RGB', (cols * sz[0], (len(imgs) + cols - 1) // cols * sz[1]))
    for i, f in enumerate(imgs): S.paste(Image.fromarray(cv2.resize(f, sz, interpolation=cv2.INTER_AREA)), ((i % cols) * sz[0], (i // cols) * sz[1]))
    S.save(out, quality=82)
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'info':
        for k, s in enumerate(SCENES): print(f'{k:2d} {s.key:6s} {OFFS[k]:7.1f} {s.dur:6.1f}')
        print('TOTAL', TOTAL / 60, 'legendas em 31px:', [f'{k}_{i}' for k, c in CAPS.items() for i, x in enumerate(c) if rich(x, 36, 1560).shape[0] > 150]); qb = OFFS[[s.key for s in SCENES].index('quiz')]
        json.dump({'demo': [(OFFS[k] + t, n) for k, s in enumerate(SCENES) for t, n in demos_of(s)] if 'demos_of' in globals() else [], 'voice': [(OFFS[k] + v[0], v[1]) for k, s in enumerate(SCENES) for v in s.voice], 'offs': OFFS, 'durs': [s.dur for s in SCENES], 'keys': [s.key for s in SCENES], 'total': TOTAL, 'quizmarks': [(p[0], p[1], p[2], QUIZ[i][1], qb) for i, p in enumerate(QPLAN)]}, open('timeline.json', 'w'))
    elif cmd == 'sheet':
        for si in map(int, sys.argv[2:]):
            sc = SCENES[si]; ts = []
            for i, s in enumerate(sc.starts): e = (sc.starts[i + 1] if i + 1 < len(sc.starts) else sc.dur) - .65; ts += [s + (e - s) * .45, e]
            sheet([frame(si, t) for t in ts or [2, sc.dur * .5, sc.dur - 3]], f'/tmp/sheet_{si:02d}.jpg')
    elif cmd == 'still': Image.fromarray(frame(int(sys.argv[2]), float(sys.argv[3]))).save(sys.argv[4], quality=88)
    elif cmd == 'scene':
        os.makedirs('out', exist_ok=True)
        for a in sys.argv[2:]: render_scene(int(a), f'out/s{int(a):02d}.mp4')
