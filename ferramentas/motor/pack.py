from render import *
from captions import *
import vertical as VT
SLUG = 'Clima de Risco'; OBRA = 'CLIMA DE RISCO (EDUARDO RAJABALLY)'
T_FULL = f'{OBRA} | PAS 1 UNB - ANÁLISE COMPLETA'; T_RES = f'{OBRA} | PAS 1 UNB - RESUMO'
U = json.load(open('voz/units.json'))
def ts(x): ms = int(round(x * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
def srt(ent, fn):
    n = 1
    with open(fn, 'w') as f:
        for a, key, pre in ent:
            tk = U[key].split(); pos, acc = [], 0
            for w, t in words(key): pos.append((acc, t)); acc += len(w)
            st, c = [], 0
            for w in tk: st.append(max([t for p, t in pos if p <= c] or [0])); c += len(norm(w))
            bl, cur = [], []
            for i, w in enumerate(tk):
                if cur and (len(' '.join(tk[j] for j in cur)) + len(w) > 83 or (tk[cur[-1]][-1] in '.?!:' and len(' '.join(tk[j] for j in cur)) > 38)): bl.append(cur); cur = []
                cur.append(i)
            bl.append(cur)
            if len(bl) > 1 and len(bl[-1]) < 3 and len(' '.join(tk[j] for j in bl[-2] + bl[-1])) < 100: z = bl.pop(); bl[-1] = bl[-1] + z
            for k, b in enumerate(bl):
                s = a + (st[b[0]] if k else 0); e = a + (st[bl[k + 1][0]] - .02 if k + 1 < len(bl) else vdur(key)); tx = (pre if k == 0 else '') + ' '.join(tk[j] for j in b)
                if len(tx) > 44: m = min((i for i, ch in enumerate(tx) if ch == ' '), key=lambda i: abs(i - len(tx) / 2)); tx = tx[:m] + '\n' + tx[m + 1:]
                f.write(f'{n}\n{ts(s)} --> {ts(e)}\n{tx}\n\n'); n += 1
srt([(OFFS[k] + t, key, f'Item {int(key[1:]) + 1}: ' if re.fullmatch(r'q\d', key) else '') for k, s in enumerate(SCENES) for t, key in s.voice], f'{SLUG} - legendas video completo.srt')
srt([(a, k, '') for a, k in VT.voice_list()], f'{SLUG} - legendas resumo.srt')
mm = lambda x: f'{int(x // 60):02d}:{int(x % 60):02d}'
NM = {'intro': 'Abertura', 'par': 'O que você salvaria da enchente?', 'aut': 'Quem fez a obra', 'ctx': 'Ficha técnica e contexto', 'f1': 'Alerta 1: o planeta com febre', 'f2': 'Alerta 2: o risco na porta de casa', 'f3': 'Alerta 3: quem paga a conta? (justiça climática)', 'f4': 'Alerta 4: de onde vem o carbono', 'f5': 'Alerta 5: reduzir, consumir, produzir', 'f6': 'Alerta 6: dá para reverter? (mitigação e adaptação)', 'conc': 'Conclusão: a grande mensagem', 'gen': 'Gênero: documentário (olho no PAS)', 'quiz': 'Treino Certo ou Errado (estilo PAS)', 'out': 'Resumão'}
caps = '\n'.join(f'{mm(OFFS[i])} {NM[s.key]}' for i, s in enumerate(SCENES))
CRED = '"Clima de Risco" (Brasil, 2023), episódio 1 da série "SobreVivências". Direção: Eduardo Rajabally. Roteiro: Gui Stockler. Produção: Sylvio Rocha (Tocha Filmes). Apresentação: Gaby Amarantos. Este vídeo é um material de estudo independente, sem vínculo com os autores da obra nem com a UnB. Todas as imagens são ilustrações originais; nenhum trecho da obra é reproduzido.'
FONT = 'Dados: Organização Meteorológica Mundial (temperatura de 2024), IPCC (vulnerabilidade, 2010 a 2020) e SEEG/Observatório do Clima (emissões do Brasil em 2024).'
HASH = '#UnB #PASUnB #PAS1 #VestibularUnB #UniversidadeDeBrasilia #PASUnB2026 #ObrasDoPAS #ClimaDeRisco #EduardoRajabally #JusticaClimatica #MudancasClimaticas #Brasilia'
full = f'''São três da manhã, a água está entrando em casa: o que você salva primeiro? 🌧️🏠

Neste vídeo, eu explico a obra audiovisual "Clima de Risco", documentário dirigido por Eduardo Rajabally e apresentado por Gaby Amarantos, que faz parte da lista de obras do PAS UnB – 1ª Etapa (subprograma 2026-2028). Em 6 alertas, você vai entender o efeito estufa e o aquecimento global, os impactos no Brasil, a justiça climática, a descarbonização, os três verbos do filme e a diferença entre mitigação e adaptação, além da autoria, do contexto e do gênero da obra. No final, tem treino de Certo ou Errado no estilo do PAS.

🎓 Quer a análise completa de todas as obras, com treinos? Conheça a Mentoria PAS: https://mentoria-pas.vercel.app

📌 CAPÍTULOS
{caps}

🧠 RESUMÃO DA OBRA
• Planeta com febre: o efeito estufa é natural. A ação humana intensifica o fenômeno e causa o aquecimento global.
• Na porta de casa: o problema é global, mas o impacto é local (litoral, interior, centro, periferia e floresta).
• Justiça climática: em geral, quem menos polui é quem mais sofre.
• Descarbonização: no Brasil, 42% das emissões de 2024 vieram da mudança de uso da terra, puxada pelo desmatamento.
• Três verbos: reduzir, consumir e produzir.
• Dois caminhos: mitigação ataca a causa; adaptação prepara para os efeitos.
• Gênero: documentário, com especialistas e moradores. Trata do mundo real, mas não é neutro: tem ponto de vista.

💬 A sua rua já sofreu com enchente, seca ou calor extremo? Conta aqui nos comentários!

📚 OBRA ANALISADA
{CRED}

🔎 {FONT}
🎙️ Narração: voz gerada por IA.

Bons estudos e boa prova no PAS! 🏁

{HASH}'''
_n = {'A PERGUNTA': 'A água está entrando em casa', 'A OBRA': 'O que é "Clima de Risco"', '1 · A CAUSA': 'Passo 1: a causa', '2 · O EFEITO': 'Passo 2: o efeito', '3 · A DESIGUALDADE': 'Passo 3: a desigualdade', '4 · A AÇÃO': 'Passo 4: a ação', '5 · DOIS CAMINHOS': 'Passo 5: mitigação e adaptação', 'CONCLUSÃO': 'Conclusão e gênero da obra'}
hc = '\n'.join([f'{mm(0 if j == 0 else VT.CS.starts[next(i for i, c in enumerate(CURTA) if c[0] == e)])} {n}' for j, (e, n) in enumerate(_n.items())] + [f"{mm(VT.SEGS[1]['start'])} Treino: certo ou errado?"])
teaser = f'''O que a enchente na sala da sua casa tem a ver com o aquecimento global? 🌧️ Em 3 minutos e meio, eu explico passo a passo o documentário "Clima de Risco", de Eduardo Rajabally, obra do PAS UnB 1ª etapa: a causa, o efeito, a desigualdade, a ação e os dois caminhos.

🎓 Análise completa desta e das outras obras, com treinos no estilo do PAS, na Mentoria PAS 👉 https://mentoria-pas.vercel.app

📌 CAPÍTULOS
{hc}

💬 Acertou o item do treino? Conta nos comentários!

📚 {CRED}
🔎 {FONT}
🎙️ Narração: voz gerada por IA.

{HASH}'''
tik = '''A chuva cai igual para todo mundo. O estrago, NÃO 🌧️🏚️ (e isso cai no PAS!)

👉 O efeito estufa não é o vilão, e muita gente erra isso na prova
👉 A maior fonte de emissões do Brasil não é o seu carro
👉 Mitigação ou adaptação? A torneira explica

Salva pra revisar antes da prova 📌 e marca aquele amigo que vai fazer o PAS!

Quem deveria pagar a conta da crise do clima? Comenta aqui 👇

💬 Quer entrar na Mentoria PAS? Comenta MENTORIA que eu te explico como!
Segue para mais obras do PAS 👊

#UnB #PASUnB #PAS1 #VestibularUnB #ClimaDeRisco'''
L = '\n\n' + '=' * 50 + '\n\n'
open(f'{SLUG} - titulos e descricoes.txt', 'w').write(L.join([f'YOUTUBE – VÍDEO COMPLETO\n\nTÍTULO\n{T_FULL}\n\nDESCRIÇÃO\n{full}\n\nTAGS\nPAS UnB, PAS 1ª etapa, obras do PAS, Clima de Risco, Eduardo Rajabally, SobreVivências, Gaby Amarantos, documentário, aquecimento global, efeito estufa, mudanças climáticas, justiça climática, racismo ambiental, mitigação, adaptação, descarbonizar, geografia, vestibular UnB, ensino médio',
 f'YOUTUBE – RESUMO (horizontal, formato normal, não é Shorts)\n\nTÍTULO\n{T_RES}\n\nDESCRIÇÃO\n{teaser}\n\nTAGS\nPAS UnB, obras do PAS, Clima de Risco, Eduardo Rajabally, resumo, aquecimento global, justiça climática, mitigação e adaptação, PAS 1ª etapa', f'TIKTOK – RESUMO VERTICAL\n\nTÍTULO\n{T_RES}\n\nDESCRIÇÃO VIRAL\n{tik}']) + '\n')
print(len(T_FULL), len(T_RES), len(full)); print(caps); print(hc)
