from scenes import *
ORDER = [('par', 'A PERGUNTA', YELLOW), ('aut', 'AUTORIA', LILAC), ('ctx', 'FICHA TÉCNICA E CONTEXTO', CYAN)] + [(f'f{k + 1}', f'ALERTA {k + 1} · {s}', PCOL[k]) for k, s in enumerate(STOPS)] + [('conc', 'CONCLUSÃO', GREEN), ('gen', 'GÊNERO', ORANGE)]
intro = Scene('intro', 'ABERTURA', [], v_intro, fixed=max(10.0, 1.6 + vdur('intro') + 1.6), color=RED); intro.voice = [(1.6, 'intro')]
quiz = Scene('quiz', 'TREINO · CERTO OU ERRADO', [], v_quiz, fixed=QDUR, color=GREEN); quiz.voice = QVOICE
out = Scene('out', 'RESUMÃO', [], v_out, fixed=OUT_V0 + vdur('out') + 4.5, color=YELLOW); out.voice = [(OUT_V0, 'out')]
SCENES = [intro] + [Scene(k, tag, CAPS[k], V[k], color=c) for k, tag, c in ORDER] + [quiz, out]
OFFS = []; _t = 0
for s in SCENES: s.dur = round(s.dur * FPS) / FPS; OFFS.append(_t); _t += s.dur
TOTAL = _t
