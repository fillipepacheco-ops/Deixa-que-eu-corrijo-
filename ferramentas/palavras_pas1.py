#!/usr/bin/env python3
"""Põe no fim da teoria de cada capítulo a caixa PALAVRAS DAS QUESTÕES: termos que as questões usam e a apostila não explicava.
Pode rodar de novo: troca a caixa antiga pela nova. Depois, rodar ferramentas/plano/gerar.py."""
import re,os,json
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
W={
'matematica-01':{'Diâmetro':'segmento que atravessa o círculo passando pelo centro; mede duas vezes o raio','Inteiro e fração':'na divisão, o quociente é a parte inteira; o que sobra, dividido pelo divisor, é a parte fracionária'},
'fisica-06':{'Declive':'inclinação para baixo; descida'},
'fisica-08':{'Tracionar':'puxar, esticar com uma força'},
'fisica-13':{'Maciço':'sem partes ocas por dentro','Viscosidade':'resistência que um fluido faz para escoar; o mel é mais viscoso que a água'},
'quimica-02':{'Aglutinante':'substância que gruda e mantém unidas as partículas de um material, como a tinta','Estado de agregação':'o mesmo que estado físico: sólido, líquido ou gasoso'},
'quimica-04':{'Solução aquosa':'mistura em que o solvente é a água','Hermeticamente fechado':'fechado de modo que nem o ar entra ou sai'},
'quimica-11':{'Reação catalisada':'reação acelerada por um catalisador, que não é consumido no processo'},
'quimica-17':{'Inibir':'reduzir ou impedir uma reação ou atividade'},
'quimica-18':{'Lixiviação':'quando a água da chuva dissolve e carrega substâncias do solo, como nutrientes','Teor':'quantidade de uma substância em relação ao total, em geral em porcentagem'},
'biologia-02':{'Coeficientes estequiométricos':'os números na frente das fórmulas em uma equação química; mostram a proporção entre as substâncias','Inibir uma enzima':'reduzir ou impedir a ação dela'},
'biologia-03':{'Esporulação':'formação de esporos, estruturas resistentes que alguns seres usam para sobreviver ou se reproduzir'},
'biologia-08':{'Commodity':'produto básico vendido em grande quantidade e com preço de mercado mundial, como soja e milho'},
'biologia-09':{'Genômico':'que se refere ao genoma, o conjunto de todo o material genético de um ser vivo'},
'biologia-13':{'Vegetação arbórea':'formada por árvores; a arbustiva é de arbustos e a herbácea, de plantas baixas'},
'historia-02':{'Ressurreição':'voltar a viver depois da morte','Monopólio':'controle de uma atividade por um só grupo ou pelo Estado'},
'historia-03':{'Axumita':'do reino de Axum, na região da atual Etiópia'},
'historia-05':{'Bálcãs':'península do sudeste da Europa, onde fica a Grécia'},
'historia-14':{'Beatitude':'felicidade ligada à salvação, na linguagem religiosa'},
'geografia-02':{'País subdesenvolvido':'termo antigo para país com renda baixa e serviços precários; hoje se usa mais "em desenvolvimento"'},
'geografia-03':{'Erodido':'desgastado e carregado pela água, pelo vento ou pelo gelo'},
'geografia-06':{'Aluvial':'formado por sedimentos que um rio deposita','Exploração predatória':'a que retira o recurso sem dar tempo para ele se recompor'},
'geografia-09':{'Salvaguarda':'proteção garantida por regra ou acordo'},
'geografia-10':{'Massificação':'tornar tudo igual para todos, apagando diferenças culturais'},
'geografia-13':{'Termoelétrica':'usina que gera eletricidade a partir do calor, em geral da queima de combustível'},
'geografia-14':{'Tripé da sustentabilidade':'equilíbrio entre o ambiental, o social e o econômico'},
'filosofia-05':{'Empírico':'baseado na experiência e na observação'},
'filosofia-06':{'Eutanásia':'provocar a morte de alguém com doença grave e sem cura, para encerrar o sofrimento; é crime no Brasil e um tema de debate ético'},
'filosofia-07':{'Deslegitimar':'tirar a validade ou o reconhecimento de algo'},
'filosofia-09':{'Notabilizar-se':'ficar conhecido por algo'},
'sociologia-01':{'Inato':'que já nasce com a pessoa; o contrário é adquirido, aprendido na convivência'},
'sociologia-02':{'Alçada':'limite de poder ou de competência de alguém: "isso não é da minha alçada"'},
'sociologia-05':{'Insurgente':'quem se levanta contra um poder ou uma injustiça'},
'sociologia-06':{'Monolítico':'visto como um bloco só, sem diferenças por dentro','Oprimido':'quem sofre o abuso de poder de outro grupo'},
'sociologia-09':{'Paridade':'igualdade de número ou de condições'},
'sociologia-10':{'Massificação':'produzir e consumir cultura em grande escala, sempre no mesmo padrão','Deslegitimar':'tirar a validade ou o reconhecimento de algo'},
'gramatica-01':{'Tipologia textual':'o modo como o texto se organiza: narrar, descrever, expor, argumentar ou dar instruções. Não confunda com gênero, que é a forma social do texto, como carta, notícia e crônica'},
'gramatica-02':{'Oração':'frase ou parte de frase organizada em torno de um verbo'},
'gramatica-04':{'Linguagem coloquial':'a do dia a dia, informal','Fonológico':'que se refere aos sons da língua'},
'gramatica-06':{'Sintático e semântico':'sintático é o que se refere à função da palavra na frase, como sujeito e objeto; semântico é o que se refere ao significado'},
'gramatica-07':{'Prosa':'texto em linhas corridas, sem versos','Narrador onisciente':'o que sabe tudo, até o que os personagens pensam'},
'literatura-01':{'Rima':'repetição de sons no fim dos versos'},
'literatura-02':{'Enumeração':'figura que apresenta uma lista de elementos em sequência'},
'literatura-03':{'Cênico':'que se refere à cena, ao palco'},
'literatura-06':{'Penúria':'pobreza extrema'},
'literatura-07':{'Alcunha':'apelido'},
'artes-01':{'Dogma':'crença que uma religião trata como verdade que não se discute'},
'artes-02':{'Entintado':'coberto de tinta, como a mão ou a matriz usada para carimbar uma imagem'},
'artes-04':{'Incrustado':'encaixado na superfície de outro material, como pedras em uma joia'},
'artes-07':{'Mesoamérica':'região que vai do México à América Central, onde viveram maias e astecas'},
'artes-08':{'Estribilho':'o mesmo que refrão, a parte que se repete na música','Pausa':'silêncio com duração marcada na música','Homorrítmico':'quando todas as vozes cantam no mesmo ritmo, ao mesmo tempo','Orquestral':'tocado por orquestra ou feito para ela'},
'artes-11':{'Metateatral':'o teatro que fala do próprio teatro ou mostra que é encenação','Teatro ilusionista':'o que quer fazer a plateia esquecer que está vendo uma encenação'},
}
src=open(f'{R}/plano.js').read();U={u['id']:u for u in json.loads(re.search(r'const PLANO_UNIDADES=(\[.*?\]);\nconst',src,re.S)[1])}
por={}
for k,d in W.items():por.setdefault(U[k]['b'],[]).append((U[k]['c'][-1],d))
for b,l in por.items():
    p=f'{R}/livros/pas1-{b}.html';h=re.sub(r'<div class="box dica" data-pq>.*?</div>','',open(p).read(),flags=re.S)
    for c,d in l:
        i=h.index(f'data-t="{c}"');f=h.find('</section>',i);j=h.find('<div class="box bq"',i,f);j=j if j>0 else f
        cx='<div class="box dica" data-pq><b class="t">PALAVRAS DAS QUESTÕES</b>'+''.join(f'<p><strong>{a}:</strong> {x}.</p>' for a,x in d.items())+'</div>'
        h=h[:j]+cx+h[j:]
    open(p,'w').write(h)
print(sum(len(d) for d in W.values()),'palavras em',len(W),'capítulos')
