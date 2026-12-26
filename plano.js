/* GERADO por ferramentas/plano/gerar.py. Editar lá (dados.py, motor.js, tela.js), não aqui. */
(function(){
const PLANO_UNIDADES=[{"id":"matematica-01","m":"Matemática","t":"Como cai no PAS 1 + Números reais e operações","f":"O que separa um número racional de um irracional? Dê um exemplo de cada e prove com uma conta.","w":8,"o":0,"b":"matematica","c":["Como a Matemática cai no PAS 1","Números reais e operações","Conjuntos"],"q":[[2015,94],[2017,39],[2017,49],[2021,55],[2026,44],[2026,84]]},
{"id":"matematica-02","m":"Matemática","t":"Razão, proporção, escala e grandezas","f":"Como um mapa 1:50 000 vira distância real? Ensine o passo a passo.","w":15,"o":0,"b":"matematica","c":["Razão, proporção, escala e grandezas"],"q":[[2015,47],[2015,93],[2016,50],[2017,49],[2017,50],[2019,80],[2019,82],[2020,62],[2021,66],[2023,43],[2023,97],[2025,95],[2026,43]]},
{"id":"matematica-03","m":"Matemática","t":"Porcentagem e matemática financeira","f":"Por que subir 10% e depois cair 10% não volta ao preço inicial?","w":12,"o":0,"b":"matematica","c":["Porcentagem e matemática financeira"],"q":[[2015,97],[2016,92],[2017,95],[2018,97],[2022,39],[2022,41],[2023,90],[2025,26]]},
{"id":"matematica-04","m":"Matemática","t":"Plano cartesiano e funções","f":"O que é uma função? Explique com uma situação do seu dia, sem usar fórmula.","w":6,"o":0,"b":"matematica","c":["Plano cartesiano e funções"],"q":[[2017,99],[2017,100],[2018,99],[2018,100],[2019,53],[2024,98]]},
{"id":"matematica-05","m":"Matemática","t":"Função afim","f":"O que o coeficiente angular e o linear contam sobre uma corrida de aplicativo?","w":10,"o":0,"b":"matematica","c":["Função afim","Funções por partes e problemas de encher e esvaziar"],"q":[[2017,99],[2017,100],[2018,99],[2018,100],[2020,95],[2020,96],[2020,97],[2025,86]]},
{"id":"matematica-06","m":"Matemática","t":"Função quadrática","f":"O que o vértice da parábola informa e como você acha esse ponto?","w":8,"o":0,"b":"matematica","c":["Função quadrática"],"q":[[2016,85],[2020,86],[2020,87],[2023,20],[2023,21],[2025,50],[2026,38]]},
{"id":"matematica-07","m":"Matemática","t":"Oficina de questões: função afim e função quadrática","f":"Como saber, só pelo enunciado, se o problema é de função afim ou quadrática?","w":14,"o":1,"b":"matematica","c":["Função afim","Função quadrática"],"q":[[2016,85],[2020,86],[2020,87],[2020,95],[2020,96],[2020,97],[2023,20],[2023,21],[2025,50],[2025,86],[2026,38]]},
{"id":"matematica-08","m":"Matemática","t":"Função exponencial e logaritmo","f":"O que o logaritmo responde? Ligue a ideia a uma função exponencial.","w":5,"o":0,"b":"matematica","c":["Função exponencial e logaritmo"],"q":[[2016,73],[2025,48],[2025,91],[2026,41],[2026,89]]},
{"id":"matematica-09","m":"Matemática","t":"Progressões: PA e PG","f":"Qual é a diferença entre crescer por soma e crescer por multiplicação?","w":16,"o":0,"b":"matematica","c":["Progressões: PA e PG","A Matemática da música"],"q":[[2015,98],[2017,90],[2020,90],[2020,91],[2021,98],[2021,99],[2023,89],[2024,50],[2025,23],[2025,87],[2026,41],[2026,42],[2026,43],[2026,44]]},
{"id":"matematica-10","m":"Matemática","t":"Razão áurea e Fibonacci (1ª parte)","f":"Como a sequência de Fibonacci é construída? Monte os 8 primeiros termos falando.","w":8,"o":0,"b":"matematica","c":["Razão áurea e a sequência de Fibonacci"],"q":[[2017,49],[2017,50],[2018,84],[2020,62],[2021,56],[2021,57],[2021,58],[2021,59]]},
{"id":"matematica-11","m":"Matemática","t":"Razão áurea e Fibonacci (2ª parte)","f":"De onde vem o número 1,618 e como ele aparece quando se dividem termos de Fibonacci?","w":8,"o":0,"b":"matematica","c":["Razão áurea e a sequência de Fibonacci"],"q":[[2017,49],[2017,50],[2018,84],[2020,62],[2021,56],[2021,57],[2021,58],[2021,59]]},
{"id":"matematica-12","m":"Matemática","t":"Geometria plana: ângulos e polígonos","f":"Por que a soma dos ângulos internos de um polígono depende do número de lados?","w":8,"o":0,"b":"matematica","c":["Geometria plana: ângulos e polígonos"],"q":[[2015,73],[2022,98],[2024,47],[2024,48],[2024,49],[2025,24],[2026,35],[2026,36]]},
{"id":"matematica-13","m":"Matemática","t":"Semelhança e Pitágoras","f":"Como medir a altura de um prédio usando só a sombra dele?","w":7,"o":0,"b":"matematica","c":["Semelhança e Pitágoras"],"q":[[2015,88],[2016,68],[2021,57],[2022,96],[2022,100],[2024,95]]},
{"id":"matematica-14","m":"Matemática","t":"Trigonometria","f":"Explique seno, cosseno e tangente usando uma rampa.","w":7,"o":0,"b":"matematica","c":["Trigonometria"],"q":[[2016,75],[2016,76],[2019,65],[2023,94],[2023,96],[2023,98],[2026,37]]},
{"id":"matematica-15","m":"Matemática","t":"Oficina de questões: semelhança, Pitágoras e trigonometria","f":"Como você decide entre usar Pitágoras, semelhança ou trigonometria?","w":14,"o":1,"b":"matematica","c":["Semelhança e Pitágoras","Trigonometria"],"q":[[2015,88],[2016,68],[2016,75],[2016,76],[2019,65],[2021,57],[2022,96],[2022,100],[2023,94],[2023,96],[2023,98],[2024,95],[2026,37]]},
{"id":"matematica-16","m":"Matemática","t":"Áreas, perímetros e círculo","f":"Se o raio dobra, o que acontece com o perímetro e com a área? Por quê?","w":14,"o":0,"b":"matematica","c":["Áreas, perímetros e círculo"],"q":[[2015,72],[2018,78],[2019,45],[2019,46],[2019,53],[2019,54],[2021,20],[2021,66],[2022,95],[2022,97],[2024,98],[2025,25],[2025,42]]},
{"id":"matematica-17","m":"Matemática","t":"Sólidos, médias e gráficos","f":"Quando a média engana? Dê um exemplo com notas e compare com a mediana.","w":20,"o":0,"b":"matematica","c":["Sólidos, médias e gráficos","Pirâmides, blocos e volumes: os itens das provas","Oficina dos itens difíceis"],"q":[[2016,69],[2017,58],[2018,97],[2018,99],[2019,46],[2019,82],[2019,99],[2020,67],[2021,55],[2021,58],[2021,66],[2021,99],[2022,99],[2023,43],[2024,98],[2026,38]]},
{"id":"matematica-18","m":"Matemática","t":"Oficina de questões: áreas, sólidos e leitura de gráficos","f":"Quais são os três cuidados antes de tirar uma conclusão de um gráfico?","w":20,"o":1,"b":"matematica","c":["Áreas, perímetros e círculo","Sólidos, médias e gráficos"],"q":[[2015,72],[2018,78],[2018,97],[2018,100],[2019,45],[2019,46],[2019,53],[2019,54],[2019,99],[2021,20],[2021,66],[2022,41],[2022,95],[2024,98],[2025,25],[2025,42]]},
{"id":"fisica-01","m":"Física","t":"Como cai no PAS 1 + Grandezas, unidades e vetores","f":"Qual é a diferença entre grandeza escalar e vetorial? Use uma caminhada como exemplo.","w":4,"o":0,"b":"fisica","c":["Como a Física cai no PAS 1","Grandezas, unidades e vetores"],"q":[[2015,69],[2016,60],[2016,74],[2017,54]]},
{"id":"fisica-02","m":"Física","t":"Cinemática: MU e MUV","f":"Como reconhecer MU e MUV só olhando um gráfico de velocidade por tempo?","w":6,"o":0,"b":"fisica","c":["Cinemática: MU e MUV"],"q":[[2015,77],[2016,70],[2016,71],[2016,74],[2016,88],[2026,91]]},
{"id":"fisica-03","m":"Física","t":"Queda livre e lançamentos","f":"No ponto mais alto, a velocidade vertical é zero. E a aceleração? Explique.","w":13,"o":0,"b":"fisica","c":["Queda livre e lançamentos"],"q":[[2017,43],[2018,81],[2018,82],[2020,71],[2021,37],[2021,38],[2022,85],[2022,86],[2022,87],[2022,88],[2025,44],[2025,50]]},
{"id":"fisica-04","m":"Física","t":"Movimento circular","f":"Por que existe aceleração numa curva mesmo com velocidade de valor constante?","w":6,"o":0,"b":"fisica","c":["Movimento circular"],"q":[[2015,70],[2015,71],[2017,40],[2017,42],[2021,64],[2024,97]]},
{"id":"fisica-05","m":"Física","t":"Leis de Newton e forças","f":"Se ação e reação são iguais, por que elas não se anulam?","w":9,"o":0,"b":"fisica","c":["Leis de Newton e forças"],"q":[[2015,69],[2017,41],[2017,54],[2017,55],[2022,94],[2024,88],[2024,89],[2024,96],[2026,79]]},
{"id":"fisica-06","m":"Física","t":"Atrito e plano inclinado","f":"Por que é mais fácil manter um móvel andando do que começar a empurrar?","w":13,"o":0,"b":"fisica","c":["Atrito e plano inclinado"],"q":[[2015,91],[2016,57],[2017,51],[2017,53],[2018,88],[2018,89],[2018,90],[2019,73],[2019,74],[2019,75],[2021,60],[2023,91],[2026,80]]},
{"id":"fisica-07","m":"Física","t":"Oficina de questões: Newton, atrito e plano inclinado","f":"Ensine a montar o desenho das forças de um bloco numa rampa.","w":20,"o":1,"b":"fisica","c":["Leis de Newton e forças","Atrito e plano inclinado"],"q":[[2015,69],[2016,57],[2017,41],[2017,51],[2017,54],[2017,55],[2018,88],[2018,90],[2019,73],[2019,75],[2021,60],[2022,94],[2024,88],[2024,89],[2024,96],[2026,80]]},
{"id":"fisica-08","m":"Física","t":"Trabalho e potência","f":"Subir a escada andando ou correndo: o que muda no trabalho e na potência?","w":10,"o":0,"b":"fisica","c":["Trabalho e potência"],"q":[[2016,56],[2020,69],[2021,63],[2021,67],[2023,92],[2023,100],[2024,92],[2026,82],[2026,90]]},
{"id":"fisica-09","m":"Física","t":"Energia mecânica e fontes de energia","f":"Conte a história da energia num carrinho de montanha-russa, com e sem atrito.","w":14,"o":0,"b":"fisica","c":["Energia mecânica e fontes de energia"],"q":[[2015,86],[2015,87],[2016,72],[2017,97],[2017,98],[2019,88],[2020,70],[2021,65],[2022,92],[2023,53],[2023,93],[2024,91],[2025,43],[2025,46]]},
{"id":"fisica-10","m":"Física","t":"Impulso, quantidade de movimento e colisões","f":"Por que o airbag protege? Use impulso e tempo na resposta.","w":10,"o":0,"b":"fisica","c":["Impulso, quantidade de movimento e colisões"],"q":[[2015,86],[2016,96],[2016,99],[2020,92],[2020,93],[2020,94],[2022,89],[2022,90],[2022,91],[2024,90]]},
{"id":"fisica-11","m":"Física","t":"Oficina de questões: energia, trabalho e colisões","f":"Como decidir entre conservar energia ou conservar quantidade de movimento?","w":20,"o":1,"b":"fisica","c":["Trabalho e potência","Energia mecânica e fontes de energia","Impulso, quantidade de movimento e colisões"],"q":[[2015,87],[2016,72],[2016,99],[2017,98],[2020,69],[2020,92],[2020,94],[2021,65],[2022,89],[2022,91],[2023,53],[2023,93],[2024,90],[2024,92],[2025,46],[2026,90]]},
{"id":"fisica-12","m":"Física","t":"Estática: equilíbrio e torque","f":"Por que a maçaneta fica longe da dobradiça?","w":13,"o":0,"b":"fisica","c":["Estática: equilíbrio e torque"],"q":[[2017,51],[2017,54],[2018,79],[2018,80],[2018,83],[2018,85],[2019,68],[2019,69],[2019,72],[2020,88],[2020,89],[2022,93]]},
{"id":"fisica-13","m":"Física","t":"Hidrostática","f":"Por que um navio de aço flutua e um prego afunda?","w":13,"o":0,"b":"fisica","c":["Hidrostática"],"q":[[2015,90],[2015,92],[2016,60],[2018,86],[2018,87],[2019,81],[2020,56],[2020,57],[2020,83],[2021,30],[2021,31],[2025,94],[2025,97]]},
{"id":"fisica-14","m":"Física","t":"Gravitação universal e satélites","f":"Por que um satélite não cai? Inclua a órbita na sua explicação.","w":9,"o":0,"b":"fisica","c":["Gravitação universal e satélites"],"q":[[2023,64],[2023,65],[2024,93],[2024,94],[2025,45],[2025,47],[2025,51],[2026,92],[2026,93]]},
{"id":"fisica-15","m":"Física","t":"Astronomia, história da ciência e Física moderna","f":"Quais evidências mostram que a Terra não é plana?","w":17,"o":0,"b":"fisica","c":["Astronomia, história da ciência e Física moderna","Oficina dos itens difíceis"],"q":[[2016,71],[2018,87],[2018,90],[2019,72],[2020,57],[2020,71],[2021,30],[2021,31],[2021,60],[2022,93],[2022,94],[2023,64],[2023,65],[2023,100],[2024,97],[2026,82]]},
{"id":"fisica-17","m":"Física","t":"A física da corrida","f":"Por que uma asa que empurra o carro para baixo faz ele correr mais?","w":6,"o":0,"b":"fisica","c":["A física da corrida"],"q":[[2017,42],[2019,68],[2019,69],[2026,79],[2026,80],[2026,82]]},
{"id":"fisica-16","m":"Física","t":"Oficina de questões: hidrostática e gravitação","f":"O que o empuxo depende e o que ele não depende? Dê um exemplo.","w":20,"o":1,"b":"fisica","c":["Hidrostática","Gravitação universal e satélites"],"q":[[2015,90],[2016,60],[2018,86],[2018,87],[2020,56],[2020,57],[2020,83],[2021,31],[2023,64],[2024,93],[2024,94],[2025,45],[2025,51],[2025,94],[2025,97],[2026,93]]},
{"id":"quimica-01","m":"Química","t":"Como cai no PAS 1 + História da Química e linguagem química","f":"O que mudou da alquimia para a Química moderna?","w":3,"o":0,"b":"quimica","c":["Como a Química cai no PAS 1","História da Química e linguagem química"],"q":[[2023,52],[2023,83],[2023,85]]},
{"id":"quimica-02","m":"Química","t":"Propriedades da matéria e estados físicos","f":"O que acontece com as partículas quando o gelo derrete e a temperatura não sobe?","w":11,"o":0,"b":"quimica","c":["Propriedades da matéria e estados físicos"],"q":[[2016,59],[2017,48],[2018,59],[2018,60],[2020,81],[2020,84],[2021,22],[2021,23],[2025,80]]},
{"id":"quimica-20","m":"Química","t":"Tabelas e gráficos de estado físico","f":"Com uma tabela de PF e PE, como você descobre o estado a 25 °C?","w":7,"o":0,"b":"quimica","c":["Tabelas e gráficos de mudança de estado"],"q":[[2015,61],[2016,59],[2018,57],[2018,59],[2018,60],[2020,81],[2020,84]]},
{"id":"quimica-03","m":"Química","t":"Fenômenos físicos e químicos","f":"Quais pistas mostram que houve reação química? Use a cozinha como exemplo.","w":8,"o":0,"b":"quimica","c":["Fenômenos físicos e químicos"],"q":[[2016,59],[2018,59],[2020,81],[2021,22],[2021,23],[2022,76],[2025,81]]},
{"id":"quimica-04","m":"Química","t":"Substâncias, misturas e sistemas","f":"Qual é a diferença entre substância pura e mistura? Classifique cinco coisas da sua casa.","w":7,"o":0,"b":"quimica","c":["Substâncias, misturas e sistemas"],"q":[[2015,61],[2015,65],[2018,67],[2019,84],[2020,52],[2022,83],[2023,54]]},
{"id":"quimica-21","m":"Química","t":"Concentração e solubilidade","f":"Como transformar mol/L em g/L e comparar com a solubilidade?","w":7,"o":0,"b":"quimica","c":["Concentração e solubilidade: as contas"],"q":[[2015,59],[2017,72],[2018,67],[2019,84],[2020,52],[2022,83],[2023,54]]},
{"id":"quimica-05","m":"Química","t":"Separação de misturas","f":"Como separar areia, sal e água? Justifique a ordem das etapas.","w":9,"o":0,"b":"quimica","c":["Separação de misturas"],"q":[[2015,59],[2016,61],[2016,64],[2017,72],[2018,57],[2018,60],[2019,55],[2021,29],[2025,56]]},
{"id":"quimica-06","m":"Química","t":"Modelos atômicos e estrutura do átomo","f":"O que cada modelo atômico corrigiu no anterior?","w":7,"o":0,"b":"quimica","c":["Modelos atômicos e estrutura do átomo"],"q":[[2017,80],[2020,55],[2021,26],[2022,79],[2023,86],[2024,83]]},
{"id":"quimica-07","m":"Química","t":"Tabela periódica","f":"Como a posição na tabela ajuda a prever o comportamento de um elemento?","w":3,"o":0,"b":"quimica","c":["Tabela periódica"],"q":[[2024,85],[2024,99],[2025,28]]},
{"id":"quimica-22","m":"Química","t":"Íons, raios e oxidação","f":"Por que o íon cloreto é maior que o íon potássio, se os dois têm 18 elétrons?","w":6,"o":0,"b":"quimica","c":["Íons, raios e número de oxidação"],"q":[[2024,84],[2024,85],[2024,86],[2024,99],[2025,28]]},
{"id":"quimica-08","m":"Química","t":"Ligações químicas e compostos inorgânicos","f":"Por que o sal derretido conduz eletricidade e o sal sólido não?","w":4,"o":0,"b":"quimica","c":["Ligações químicas e compostos inorgânicos"],"q":[[2024,85],[2024,86],[2025,85],[2026,48]]},
{"id":"quimica-09","m":"Química","t":"Geometria molecular, polaridade e forças intermoleculares","f":"Por que água e óleo não se misturam?","w":4,"o":0,"b":"quimica","c":["Geometria molecular, polaridade e forças intermoleculares"],"q":[[2023,54],[2024,84],[2025,29],[2025,54]]},
{"id":"quimica-10","m":"Química","t":"Oficina de questões: átomo, tabela e ligações","f":"Ligue em uma só história: elétrons, tabela periódica, ligação e polaridade.","w":17,"o":1,"b":"quimica","c":["Modelos atômicos e estrutura do átomo","Tabela periódica","Ligações químicas e compostos inorgânicos","Geometria molecular, polaridade e forças intermoleculares"],"q":[[2017,80],[2020,55],[2021,26],[2022,79],[2023,54],[2023,86],[2024,83],[2024,84],[2024,85],[2024,86],[2024,99],[2025,28],[2025,29],[2025,54],[2025,85],[2026,48]]},
{"id":"quimica-11","m":"Química","t":"Reações químicas e balanceamento","f":"Por que balancear uma equação mexe nos coeficientes e nunca nos índices?","w":7,"o":0,"b":"quimica","c":["Reações químicas e balanceamento"],"q":[[2017,80],[2020,55],[2022,75],[2024,20],[2025,84],[2026,31]]},
{"id":"quimica-12","m":"Química","t":"Leis ponderais","f":"Se a massa se conserva, por que a cinza pesa menos que a madeira?","w":9,"o":0,"b":"quimica","c":["Leis ponderais"],"q":[[2015,60],[2017,77],[2018,63],[2019,92],[2020,53],[2021,27],[2021,28],[2022,80],[2024,20]]},
{"id":"quimica-13","m":"Química","t":"Mol, massa molar e fórmulas","f":"O que é um mol? Explique para quem nunca ouviu a palavra.","w":6,"o":0,"b":"quimica","c":["Mol, massa molar e fórmulas"],"q":[[2015,55],[2019,91],[2021,24],[2021,25],[2022,77],[2026,49]]},
{"id":"quimica-14","m":"Química","t":"Estequiometria, gases e rendimento","f":"Use uma receita de bolo para explicar reagente limitante e rendimento.","w":11,"o":0,"b":"quimica","c":["Estequiometria, gases e rendimento"],"q":[[2017,78],[2018,56],[2019,85],[2019,87],[2020,51],[2020,82],[2024,87],[2024,100],[2025,57]]},
{"id":"quimica-23","m":"Química","t":"Estequiometria: itens resolvidos","f":"Escolha três itens e refaça as contas sem olhar.","w":13,"o":0,"b":"quimica","c":["Estequiometria: os itens do PAS resolvidos"],"q":[[2017,73],[2017,78],[2018,61],[2019,85],[2019,87],[2020,82],[2022,77],[2022,81],[2024,87],[2024,100],[2025,57],[2026,49]]},
{"id":"quimica-15","m":"Química","t":"Oficina de questões: mol e estequiometria","f":"Quais são os passos fixos de uma conta de estequiometria?","w":17,"o":1,"b":"quimica","c":["Mol, massa molar e fórmulas","Estequiometria, gases e rendimento"],"q":[[2015,55],[2017,78],[2018,56],[2019,85],[2019,87],[2019,91],[2020,51],[2020,82],[2021,24],[2021,25],[2022,77],[2024,87],[2024,100],[2025,57],[2026,49]]},
{"id":"quimica-16","m":"Química","t":"Energia nas reações: termoquímica","f":"O que muda entre uma reação que esquenta e uma que esfria o ambiente?","w":6,"o":0,"b":"quimica","c":["Energia nas reações: termoquímica"],"q":[[2015,66],[2017,76],[2017,79],[2017,96],[2019,93],[2022,78]]},
{"id":"quimica-17","m":"Química","t":"A química da vida e do carbono","f":"Por que o carbono forma tantas substâncias diferentes?","w":11,"o":0,"b":"quimica","c":["A química da vida e do carbono"],"q":[[2015,64],[2015,79],[2017,73],[2021,70],[2022,69],[2022,70],[2023,46],[2023,53],[2024,64],[2025,79],[2025,82]]},
{"id":"quimica-24","m":"Química","t":"Bioquímica nos itens de química","f":"Compare respiração, fermentação e fotossíntese em matéria e energia.","w":9,"o":0,"b":"quimica","c":["Vida e célula nos itens de química"],"q":[[2015,79],[2015,83],[2015,84],[2015,85],[2017,76],[2017,77],[2023,46],[2025,79],[2025,82]]},
{"id":"quimica-18","m":"Química","t":"Química ambiental","f":"Efeito estufa e chuva ácida: qual é a diferença entre causas e efeitos?","w":15,"o":0,"b":"quimica","c":["Química ambiental","Resumo de véspera e fórmulas"],"q":[[2016,79],[2016,81],[2017,65],[2017,66],[2018,62],[2019,50],[2021,34],[2022,81],[2025,52],[2025,53],[2025,55],[2026,31],[2026,50],[2026,78]]},
{"id":"quimica-25","m":"Química","t":"Química em contexto","f":"Como o mercúrio do garimpo chega ao peixe e à pessoa?","w":10,"o":0,"b":"quimica","c":["Química em contexto: arte, garimpo e alimentos"],"q":[[2017,48],[2024,20],[2025,80],[2026,29],[2026,31],[2026,32],[2026,48],[2026,49],[2026,50]]},
{"id":"quimica-19","m":"Química","t":"Oficina de questões: misturas, termoquímica e ambiente","f":"Escolha um problema ambiental e explique a química por trás dele.","w":20,"o":1,"b":"quimica","c":["Substâncias, misturas e sistemas","Separação de misturas","Energia nas reações: termoquímica","Química ambiental"],"q":[[2015,61],[2015,66],[2016,64],[2016,81],[2017,72],[2017,79],[2018,57],[2018,62],[2019,55],[2019,93],[2021,29],[2022,78],[2023,54],[2025,53],[2025,56],[2026,50]]},
{"id":"biologia-01","m":"Biologia","t":"Como cai no PAS 1 + Ciência, origem da vida e evolução","f":"Por que dizer \"o animal mudou porque precisava\" está errado para Darwin?","w":6,"o":0,"b":"biologia","c":["Como a Biologia cai no PAS 1","Ciência, origem da vida e evolução"],"q":[[2023,38],[2023,39],[2023,69],[2023,71],[2024,82],[2024,83]]},
{"id":"biologia-02","m":"Biologia","t":"A química da vida","f":"Qual é o papel de cada grupo: água, carboidratos, lipídios, proteínas e ácidos nucleicos?","w":6,"o":0,"b":"biologia","c":["A química da vida"],"q":[[2015,79],[2023,46],[2024,83],[2025,79],[2025,82],[2025,84]]},
{"id":"biologia-03","m":"Biologia","t":"A célula: teoria celular e tipos de célula","f":"O que uma célula eucariótica tem que a procariótica não tem?","w":4,"o":0,"b":"biologia","c":["A célula: teoria celular e tipos de célula"],"q":[[2017,60],[2018,64],[2021,69],[2021,71]]},
{"id":"biologia-04","m":"Biologia","t":"Membrana, transporte e organelas","f":"Compare a célula a uma cidade: qual é o papel de cada organela?","w":5,"o":0,"b":"biologia","c":["Membrana, transporte e organelas"],"q":[[2015,83],[2015,84],[2015,85],[2025,83]]},
{"id":"biologia-05","m":"Biologia","t":"Núcleo, ciclo celular e divisão","f":"Para que servem a mitose e a meiose, e quantas células cada uma forma?","w":4,"o":0,"b":"biologia","c":["Núcleo, ciclo celular e divisão"],"q":[[2019,57],[2019,58],[2019,59],[2026,53]]},
{"id":"biologia-15","m":"Biologia","t":"PCR, sequenciamento e testes","f":"Qual teste detecta o vírus hoje e qual mostra que a pessoa já teve contato?","w":4,"o":0,"b":"biologia","c":["DNA na prática: PCR e sequenciamento"],"q":[[2024,83],[2025,82],[2026,53],[2026,55]]},
{"id":"biologia-06","m":"Biologia","t":"Metabolismo energético: respiração e fermentação","f":"Por que a respiração rende mais energia que a fermentação?","w":11,"o":0,"b":"biologia","c":["Metabolismo energético: respiração e fermentação"],"q":[[2015,62],[2015,63],[2015,80],[2015,81],[2016,78],[2019,83],[2021,70],[2023,44],[2023,45],[2024,64],[2024,65]]},
{"id":"biologia-07","m":"Biologia","t":"Fotossíntese e quimiossíntese","f":"De onde vem o oxigênio que a planta libera?","w":8,"o":0,"b":"biologia","c":["Fotossíntese e quimiossíntese"],"q":[[2015,76],[2017,76],[2018,64],[2018,65],[2018,66],[2019,86],[2019,96],[2025,83]]},
{"id":"biologia-16","m":"Biologia","t":"Planta de dia e de noite","f":"O que acontece com o CO₂ em uma sala fechada com uma planta, de dia e de noite?","w":13,"o":0,"b":"biologia","c":["Planta de dia e de noite"],"q":[[2015,63],[2015,76],[2015,80],[2015,81],[2016,78],[2017,76],[2018,64],[2018,65],[2018,66],[2019,86],[2019,96],[2020,44],[2025,83]]},
{"id":"biologia-08","m":"Biologia","t":"Os seres vivos","f":"Como a classificação dos seres vivos mostra parentesco evolutivo?","w":8,"o":0,"b":"biologia","c":["Os seres vivos"],"q":[[2015,74],[2021,19],[2021,68],[2021,69],[2021,71],[2022,73],[2022,82],[2023,47]]},
{"id":"biologia-09","m":"Biologia","t":"Saúde pública","f":"Por que vacina protege também quem não se vacinou?","w":16,"o":0,"b":"biologia","c":["Saúde pública"],"q":[[2016,83],[2017,59],[2017,60],[2019,49],[2020,42],[2020,77],[2020,78],[2020,79],[2020,80],[2022,72],[2022,74],[2026,53],[2026,55],[2026,57]]},
{"id":"biologia-17","m":"Biologia","t":"Imunidade, vacinas e acesso à saúde","f":"Por que vacina gratuita não garante, sozinha, acesso igual?","w":9,"o":0,"b":"biologia","c":["Imunidade, vacinas e acesso à saúde"],"q":[[2017,59],[2017,60],[2019,49],[2021,68],[2021,71],[2026,53],[2026,55],[2026,56],[2026,57]]},
{"id":"biologia-10","m":"Biologia","t":"Ecologia: conceitos, cadeias e fluxo de energia","f":"Por que há menos energia no topo da cadeia alimentar?","w":6,"o":0,"b":"biologia","c":["Ecologia: conceitos, cadeias e fluxo de energia"],"q":[[2016,62],[2017,45],[2017,46],[2018,55],[2019,67],[2023,17]]},
{"id":"biologia-18","m":"Biologia","t":"Mercúrio e biomagnificação","f":"Por que o peixe carnívoro tem mais mercúrio que a alga?","w":6,"o":0,"b":"biologia","c":["Mercúrio, garimpo e saúde Yanomami"],"q":[[2016,62],[2018,55],[2019,67],[2024,20],[2026,51]]},
{"id":"biologia-11","m":"Biologia","t":"Ciclos biogeoquímicos","f":"Siga um átomo de carbono do ar até você e de volta ao ar.","w":13,"o":0,"b":"biologia","c":["Ciclos biogeoquímicos"],"q":[[2015,74],[2016,77],[2016,97],[2016,98],[2020,44],[2020,45],[2020,46],[2020,54],[2021,32],[2021,35],[2021,36],[2022,61],[2025,82]]},
{"id":"biologia-12","m":"Biologia","t":"Relações ecológicas e populações","f":"Diferencie mutualismo, comensalismo, parasitismo e competição com exemplos.","w":12,"o":0,"b":"biologia","c":["Relações ecológicas e populações"],"q":[[2015,82],[2016,83],[2017,92],[2017,93],[2019,59],[2020,98],[2020,99],[2022,63],[2023,61],[2024,37],[2025,93],[2025,96]]},
{"id":"biologia-19","m":"Biologia","t":"Limpadores, pirarucu e tubarões","f":"O que torna uma pesca sustentável?","w":14,"o":0,"b":"biologia","c":["Três histórias do PAS: limpadores, pirarucu e tubarões"],"q":[[2017,91],[2017,92],[2017,93],[2017,94],[2019,66],[2020,98],[2020,99],[2022,63],[2023,60],[2023,61],[2025,90],[2025,93],[2025,96]]},
{"id":"biologia-13","m":"Biologia","t":"Biomas brasileiros e sucessão ecológica","f":"O que acontece com um terreno abandonado ao longo dos anos?","w":12,"o":0,"b":"biologia","c":["Biomas brasileiros e sucessão ecológica"],"q":[[2018,41],[2019,51],[2019,52],[2023,12],[2023,14],[2023,16],[2023,17],[2024,31],[2024,32],[2026,86],[2026,88]]},
{"id":"biologia-20","m":"Biologia","t":"O Cerrado por dentro","f":"Por que derrubar metade de um fragmento de Cerrado afeta mais que metade das espécies?","w":9,"o":0,"b":"biologia","c":["O Cerrado por dentro"],"q":[[2023,12],[2023,14],[2023,16],[2023,17],[2024,31],[2024,32],[2024,37],[2026,86],[2026,88]]},
{"id":"biologia-14","m":"Biologia","t":"Impactos ambientais, conservação e sustentabilidade","f":"Escolha um impacto ambiental e explique causa, efeito e solução.","w":16,"o":0,"b":"biologia","c":["Impactos ambientais, conservação e sustentabilidade","Resumo de véspera"],"q":[[2016,62],[2017,91],[2017,94],[2019,51],[2019,66],[2021,17],[2022,58],[2022,59],[2022,60],[2022,71],[2023,59],[2023,60],[2025,88],[2025,90],[2026,86]]},
{"id":"biologia-21","m":"Biologia","t":"Oficina: a palavra trocada","f":"Reescreva três itens errados e torne-os certos.","w":18,"o":1,"b":"biologia","c":["Oficina: a palavra trocada"],"q":[[2015,76],[2016,98],[2017,59],[2017,92],[2019,57],[2019,83],[2020,44],[2020,79],[2021,32],[2021,35],[2021,69],[2022,59],[2023,45],[2023,61],[2023,69],[2025,83]]},
{"id":"historia-01","m":"História","t":"Como cai no PAS 1 + Pré-história africana e americana","f":"Como os historiadores sabem de um tempo sem escrita?","w":2,"o":0,"b":"historia","c":["Como a História cai no PAS 1","Pré-história africana e americana"],"q":[[2018,48],[2023,26]]},
{"id":"historia-18","m":"História","t":"Ler documentos e imagens","f":"Que perguntas você faria a uma carta escrita por um conquistador?","w":12,"o":0,"b":"historia","c":["Como ler documentos, imagens e mapas"],"q":[[2018,48],[2018,49],[2018,53],[2018,54],[2021,83],[2021,86],[2023,22],[2023,26],[2026,12],[2026,13]]},
{"id":"historia-02","m":"História","t":"Antiguidade oriental","f":"Por que os rios foram decisivos para o Egito e a Mesopotâmia?","w":20,"o":0,"b":"historia","c":["Antiguidade oriental"],"q":[[2016,19],[2016,42],[2018,75],[2020,63],[2020,64],[2021,53],[2021,54],[2021,62],[2022,31],[2025,30],[2026,19],[2026,20],[2026,21],[2026,22],[2026,23]]},
{"id":"historia-19","m":"História","t":"Egito: poder, trabalho e ouro","f":"O que a tumba de Nebamun e Ipuki conta sobre o trabalho no Egito?","w":13,"o":0,"b":"historia","c":["Egito por dentro: poder, trabalho e ouro"],"q":[[2016,42],[2018,75],[2020,63],[2020,64],[2022,31],[2025,30],[2026,19],[2026,20],[2026,21],[2026,22],[2026,23]]},
{"id":"historia-03","m":"História","t":"Áfricas: reinos e saberes","f":"Quais fatos derrubam a ideia de que a África não tinha ciência nem Estados?","w":11,"o":0,"b":"historia","c":["Áfricas: reinos e saberes"],"q":[[2018,49],[2018,52],[2020,59],[2020,60],[2020,61],[2021,85],[2024,24],[2026,21],[2026,62]]},
{"id":"historia-04","m":"História","t":"Grécia: pólis, política e sociedade","f":"Quem ficava de fora da democracia ateniense, e o que isso muda na nossa leitura?","w":10,"o":0,"b":"historia","c":["Grécia: pólis, política e sociedade"],"q":[[2015,16],[2015,27],[2016,20],[2016,22],[2016,23],[2016,43],[2017,86],[2017,87],[2019,15],[2022,17]]},
{"id":"historia-05","m":"História","t":"Grécia: teatro, arte e pensamento","f":"Qual era a função da tragédia na vida da pólis?","w":17,"o":0,"b":"historia","c":["Grécia: teatro, arte e pensamento"],"q":[[2017,16],[2017,17],[2018,39],[2018,74],[2018,75],[2019,11],[2019,12],[2019,14],[2019,71],[2020,35],[2023,58],[2024,55],[2024,56]]},
{"id":"historia-20","m":"História","t":"Duas tragédias: Antígona e Ifigênia","f":"Que conflito cada heroína enfrenta?","w":13,"o":0,"b":"historia","c":["Duas tragédias na prova: Antígona e Ifigênia"],"q":[[2017,16],[2017,17],[2017,18],[2018,39],[2019,11],[2019,12],[2019,14],[2020,35],[2021,75],[2023,58],[2024,55],[2024,56]]},
{"id":"historia-06","m":"História","t":"Roma","f":"Como \"pão e circo\" ajudava a governar Roma?","w":5,"o":0,"b":"historia","c":["Roma"],"q":[[2015,27],[2016,20],[2018,50],[2019,78],[2019,79]]},
{"id":"historia-07","m":"História","t":"Bizâncio, Islã e feudalismo","f":"Compare o poder em Bizâncio com o poder no feudalismo.","w":2,"o":0,"b":"historia","c":["Bizâncio, Islã e feudalismo"],"q":[[2018,52]]},
{"id":"historia-08","m":"História","t":"Igreja, Cruzadas, cultura e crise medieval","f":"Quais interesses, além da fé, moveram as Cruzadas?","w":9,"o":0,"b":"historia","c":["Igreja, Cruzadas, cultura e crise medieval"],"q":[[2018,28],[2018,29],[2020,74],[2020,75],[2024,43],[2024,44]]},
{"id":"historia-09","m":"História","t":"Renascimento e Reformas religiosas","f":"O que o Renascimento retomou da Antiguidade e o que criou de novo?","w":14,"o":0,"b":"historia","c":["Renascimento e Reformas religiosas"],"q":[[2015,19],[2016,11],[2020,76],[2022,43],[2022,44],[2022,45],[2022,46],[2022,47],[2022,48],[2023,41],[2023,42],[2026,33],[2026,34]]},
{"id":"historia-10","m":"História","t":"Estados nacionais, absolutismo e mercantilismo","f":"Por que rei forte e burguesia rica se ajudaram?","w":6,"o":0,"b":"historia","c":["Estados nacionais, absolutismo e mercantilismo"],"q":[[2015,16],[2019,62],[2024,45],[2025,40],[2025,41]]},
{"id":"historia-11","m":"História","t":"Expansão marítima e invasão da América","f":"Descobrimento, achamento ou invasão? Explique o que cada palavra defende.","w":11,"o":0,"b":"historia","c":["Expansão marítima e invasão da América"],"q":[[2016,77],[2018,48],[2019,61],[2023,22],[2023,23],[2023,24],[2025,17],[2026,60],[2026,61]]},
{"id":"historia-12","m":"História","t":"América pré-colombiana e América Latina","f":"Compare maias, astecas e incas em dois pontos.","w":8,"o":0,"b":"historia","c":["América pré-colombiana e América Latina"],"q":[[2021,52],[2021,53],[2021,54],[2021,61],[2021,62],[2025,21],[2025,22]]},
{"id":"historia-13","m":"História","t":"Povos indígenas e colonização do Brasil","f":"Como os povos indígenas resistiram à colonização?","w":12,"o":0,"b":"historia","c":["Povos indígenas e colonização do Brasil"],"q":[[2023,23],[2023,27],[2023,28],[2024,16],[2025,12],[2026,54],[2026,59],[2026,60],[2026,61]]},
{"id":"historia-21","m":"História","t":"Epidemias, Krenak e resistência","f":"O que Krenak quer dizer com \"fim do mundo\"?","w":9,"o":0,"b":"historia","c":["Epidemias, Krenak e a terra sem mal"],"q":[[2016,77],[2023,27],[2023,28],[2024,16],[2025,12],[2026,54],[2026,59],[2026,60],[2026,61]]},
{"id":"historia-14","m":"História","t":"Economia e sociedade colonial","f":"Como o engenho organizava a economia e a sociedade da colônia?","w":12,"o":0,"b":"historia","c":["Economia e sociedade colonial"],"q":[[2015,37],[2015,41],[2015,43],[2015,46],[2015,51],[2015,99],[2019,21],[2019,24],[2019,62],[2023,30],[2025,13]]},
{"id":"historia-15","m":"História","t":"Escravidão, diáspora e resistência negra","f":"Por que Palmares é um projeto de sociedade, e não só uma fuga?","w":15,"o":0,"b":"historia","c":["Escravidão, diáspora e resistência negra"],"q":[[2015,41],[2017,33],[2022,30],[2023,30],[2023,31],[2023,32],[2024,22],[2024,23],[2024,26],[2025,15],[2025,16],[2025,17]]},
{"id":"historia-16","m":"História","t":"Iluminismo e revoluções","f":"Quais ideias iluministas aparecem na sua vida de cidadão hoje?","w":5,"o":0,"b":"historia","c":["Iluminismo e revoluções"],"q":[[2015,16],[2015,19],[2017,68],[2023,88],[2024,42]]},
{"id":"historia-17","m":"História","t":"Cidadania, direitos e diversidade","f":"Qual é a diferença entre ter um direito na lei e ter esse direito na prática?","w":4,"o":0,"b":"historia","c":["Cidadania, direitos e diversidade"],"q":[[2017,86],[2023,99],[2025,32],[2025,34]]},
{"id":"historia-23","m":"História","t":"Oficina: itens longos em pedaços","f":"Reescreva dois itens errados para torná-los certos.","w":13,"o":1,"b":"historia","c":["Oficina: itens longos em pedaços"],"q":[[2015,16],[2015,19],[2016,18],[2018,52],[2020,60],[2021,62],[2022,17],[2023,88],[2024,45],[2025,16],[2026,23],[2026,62]]},
{"id":"historia-22","m":"História","t":"Linha do tempo e anacronismos","f":"Escolha cinco fatos desta linha e explique a ordem.","w":0,"o":0,"b":"historia","c":["Linha do tempo: o que vem antes do quê"],"q":[]},
{"id":"geografia-01","m":"Geografia","t":"Como cai no PAS 1 + Cartografia e geotecnologias","f":"Por que todo mapa-múndi distorce alguma coisa?","w":4,"o":0,"b":"geografia","c":["Como a Geografia cai no PAS 1","Cartografia e geotecnologias"],"q":[[2015,93],[2023,15],[2026,94]]},
{"id":"geografia-16","m":"Geografia","t":"Satélites: cobertura e uso da terra","f":"Por que uma imagem verde não basta para saber se há soja ou pasto?","w":4,"o":0,"b":"geografia","c":["Satélites: ver a cobertura, descobrir o uso"],"q":[[2015,93],[2023,15],[2026,94],[2026,95]]},
{"id":"geografia-02","m":"Geografia","t":"Estrutura da Terra, tectônica e vulcanismo","f":"Por que o Brasil quase não tem terremotos fortes?","w":6,"o":0,"b":"geografia","c":["Estrutura da Terra, tectônica e vulcanismo"],"q":[[2018,45],[2018,46],[2018,47],[2024,73],[2025,89],[2026,100]]},
{"id":"geografia-03","m":"Geografia","t":"Relevo, rochas e solos do Brasil","f":"Como a chuva e o tempo criam uma chapada?","w":6,"o":0,"b":"geografia","c":["Relevo, rochas e solos do Brasil"],"q":[[2015,75],[2023,12],[2024,33],[2024,35],[2025,76]]},
{"id":"geografia-04","m":"Geografia","t":"Clima e fenômenos atmosféricos","f":"Qual é a diferença entre tempo e clima? Explique também a seca de Brasília.","w":8,"o":0,"b":"geografia","c":["Clima e fenômenos atmosféricos"],"q":[[2018,95],[2020,47],[2023,15],[2024,39],[2024,40],[2026,17]]},
{"id":"geografia-17","m":"Geografia","t":"Clima e paisagem no tempo longo","f":"O que a arte rupestre da Capivara conta sobre o clima antigo?","w":8,"o":0,"b":"geografia","c":["O clima muda a paisagem: Serra da Capivara e tempo longo"],"q":[[2019,64],[2020,47],[2023,26],[2024,39],[2024,40],[2026,17]]},
{"id":"geografia-05","m":"Geografia","t":"Água: ciclo, bacias e crise hídrica","f":"Por que chamam o Cerrado de berço das águas?","w":11,"o":0,"b":"geografia","c":["Água: ciclo, bacias e crise hídrica"],"q":[[2016,65],[2016,89],[2016,92],[2016,93],[2018,94],[2018,95],[2022,58],[2022,67],[2026,87]]},
{"id":"geografia-06","m":"Geografia","t":"Biomas e domínios morfoclimáticos","f":"O que um domínio morfoclimático junta além da vegetação?","w":7,"o":0,"b":"geografia","c":["Biomas e domínios morfoclimáticos"],"q":[[2015,45],[2015,99],[2018,40],[2018,41],[2018,43],[2021,18]]},
{"id":"geografia-07","m":"Geografia","t":"Cerrado, Brasília e Centro-Oeste","f":"O que a construção de Brasília mudou no Centro-Oeste?","w":10,"o":0,"b":"geografia","c":["Cerrado, Brasília e Centro-Oeste"],"q":[[2018,96],[2023,12],[2024,25],[2024,27],[2024,34],[2024,36],[2025,71],[2025,74],[2025,75],[2026,87]]},
{"id":"geografia-08","m":"Geografia","t":"Litoral, oceanos e unidades de conservação","f":"Qual é a diferença entre proteção integral e uso sustentável?","w":4,"o":0,"b":"geografia","c":["Litoral, oceanos e unidades de conservação"],"q":[[2019,51],[2023,60],[2025,88],[2025,90]]},
{"id":"geografia-09","m":"Geografia","t":"População, demografia e migrações","f":"O que uma pirâmide etária conta sobre o futuro de um país?","w":5,"o":0,"b":"geografia","c":["População, demografia e migrações"],"q":[[2019,31],[2019,40],[2023,87],[2023,88]]},
{"id":"geografia-10","m":"Geografia","t":"Povos indígenas, quilombolas e comunidades tradicionais","f":"Por que território é mais do que terra para esses povos?","w":15,"o":0,"b":"geografia","c":["Povos indígenas, quilombolas e comunidades tradicionais"],"q":[[2018,54],[2019,98],[2020,49],[2020,50],[2023,26],[2023,29],[2024,12],[2024,25],[2024,27],[2025,71],[2025,74],[2025,76],[2026,47],[2026,59]]},
{"id":"geografia-11","m":"Geografia","t":"Urbanização e problemas urbanos","f":"Como a segregação aparece no mapa do Distrito Federal?","w":12,"o":0,"b":"geografia","c":["Urbanização e problemas urbanos"],"q":[[2016,37],[2016,38],[2016,39],[2017,67],[2018,18],[2019,18],[2019,51],[2022,38],[2022,57],[2023,99]]},
{"id":"geografia-12","m":"Geografia","t":"Indústria, globalização e desigualdades","f":"A globalização aproxima ou separa as pessoas? Dê um argumento para cada lado.","w":8,"o":0,"b":"geografia","c":["Indústria, globalização e desigualdades"],"q":[[2016,51],[2016,52],[2017,68],[2019,31],[2020,38],[2020,41],[2023,88],[2024,42]]},
{"id":"geografia-13","m":"Geografia","t":"Espaço agrário e agronegócio","f":"Compare agronegócio e agricultura familiar em três pontos.","w":9,"o":0,"b":"geografia","c":["Espaço agrário e agronegócio"],"q":[[2018,42],[2019,24],[2020,48],[2021,16],[2021,17],[2022,68],[2024,36],[2025,75],[2026,87]]},
{"id":"geografia-14","m":"Geografia","t":"Questões ambientais e desenvolvimento sustentável","f":"O que falta para uma ação ser sustentável de verdade: ambiental, social ou econômico?","w":14,"o":0,"b":"geografia","c":["Questões ambientais e desenvolvimento sustentável"],"q":[[2016,38],[2016,93],[2017,64],[2017,65],[2017,67],[2017,69],[2018,25],[2018,42],[2020,48],[2021,74],[2025,88],[2025,90]]},
{"id":"geografia-15","m":"Geografia","t":"Mudanças climáticas e energia","f":"O efeito estufa é natural. Então qual é o problema?","w":7,"o":0,"b":"geografia","c":["Mudanças climáticas e energia","Resumo de véspera"],"q":[[2016,81],[2019,50],[2019,63],[2019,64],[2020,47],[2026,77],[2026,78]]},
{"id":"geografia-18","m":"Geografia","t":"Oficina: mapas, gráficos e textos","f":"Escolha um gráfico da prova e escreva um item certo e um errado.","w":11,"o":1,"b":"geografia","c":["Oficina: mapas, gráficos e textos na prova"],"q":[[2015,93],[2016,92],[2019,98],[2023,15],[2024,35],[2024,39],[2024,40],[2025,74],[2026,83],[2026,94],[2026,95]]},
{"id":"filosofia-01","m":"Filosofia","t":"Como cai no PAS 1 + Mito, razão e o nascimento da filosofia","f":"O que muda quando se troca a explicação do mito pela da filosofia?","w":6,"o":0,"b":"filosofia","c":["Como a Filosofia cai no PAS 1","Mito, razão e o nascimento da filosofia"],"q":[[2019,12],[2024,55]]},
{"id":"filosofia-02","m":"Filosofia","t":"Pré-socráticos + Sofistas e Sócrates","f":"Sofistas e Sócrates usavam a palavra. Para que cada um usava?","w":11,"o":0,"b":"filosofia","c":["Pré-socráticos","Sofistas e Sócrates"],"q":[[2016,44],[2016,45],[2017,35],[2017,36],[2017,37],[2017,38],[2018,33],[2018,35],[2019,28],[2022,12],[2026,64]]},
{"id":"filosofia-03","m":"Filosofia","t":"Apologia de Sócrates, passo a passo","f":"Quais foram as acusações contra Sócrates e como ele respondeu?","w":11,"o":0,"b":"filosofia","c":["Apologia de Sócrates, passo a passo"],"q":[[2016,44],[2016,45],[2018,33],[2018,34],[2018,35],[2018,37],[2018,38],[2022,12],[2026,63]]},
{"id":"filosofia-13","m":"Filosofia","t":"Sócrates e Nego Bispo","f":"O que os dois têm em comum e no que são diferentes?","w":8,"o":0,"b":"filosofia","c":["Sócrates e Nego Bispo: filosofia como modo de vida"],"q":[[2016,44],[2018,33],[2018,34],[2020,50],[2026,58],[2026,63],[2026,64],[2026,65]]},
{"id":"filosofia-04","m":"Filosofia","t":"Platão + Aristóteles","f":"Onde está a verdade para Platão e onde está para Aristóteles?","w":8,"o":0,"b":"filosofia","c":["Platão","Aristóteles"],"q":[[2015,15],[2015,16],[2016,27],[2016,44],[2021,31],[2022,17],[2023,64]]},
{"id":"filosofia-05","m":"Filosofia","t":"Lógica e argumentação","f":"Um argumento pode ser válido e ter conclusão falsa? Mostre.","w":5,"o":0,"b":"filosofia","c":["Lógica e argumentação"],"q":[[2016,45],[2018,34],[2019,29],[2023,67],[2023,70]]},
{"id":"filosofia-06","m":"Filosofia","t":"Epicuro + Estoicos, cínicos e céticos","f":"Compare o caminho para a vida boa em Epicuro e nos estoicos.","w":20,"o":0,"b":"filosofia","c":["Epicuro e a vida feliz","Estoicos, cínicos e céticos"],"q":[[2019,26],[2019,27],[2019,32],[2020,28],[2020,32],[2021,78],[2021,79],[2021,80],[2022,17],[2022,18],[2022,19],[2023,55],[2023,57],[2024,75],[2025,66],[2025,68]]},
{"id":"filosofia-07","m":"Filosofia","t":"Filosofia medieval + Teoria do conhecimento","f":"Como fé e razão convivem na filosofia medieval? E de onde vem o conhecimento?","w":9,"o":0,"b":"filosofia","c":["Filosofia medieval: fé e razão","Teoria do conhecimento"],"q":[[2015,15],[2017,14],[2017,15],[2021,86],[2023,66],[2023,67],[2024,45],[2025,31]]},
{"id":"filosofia-08","m":"Filosofia","t":"Ética e moral","f":"Qual é a diferença entre ética e moral? Use um caso da escola.","w":18,"o":0,"b":"filosofia","c":["Ética e moral"],"q":[[2016,16],[2016,17],[2018,35],[2018,37],[2019,32],[2020,28],[2021,79],[2022,18],[2023,55],[2023,57],[2025,31],[2025,36],[2025,39],[2025,66],[2026,63]]},
{"id":"filosofia-09","m":"Filosofia","t":"Política, justiça e democracia + Maquiavel","f":"O que Maquiavel separou que os antigos tratavam junto?","w":20,"o":0,"b":"filosofia","c":["Política, justiça e democracia","Maquiavel e o pensamento político moderno"],"q":[[2015,14],[2015,15],[2015,16],[2015,21],[2016,16],[2016,17],[2016,25],[2016,27],[2016,33],[2016,35],[2017,19],[2019,15],[2019,30],[2019,32],[2025,40],[2025,41]]},
{"id":"filosofia-10","m":"Filosofia","t":"Ciência, pseudociência e pós-verdade","f":"Como distinguir ciência de pseudociência em um vídeo da internet?","w":8,"o":0,"b":"filosofia","c":["Ciência, pseudociência e pós-verdade"],"q":[[2017,15],[2021,31],[2021,86],[2023,64],[2023,66],[2023,67],[2023,70]]},
{"id":"filosofia-11","m":"Filosofia","t":"Estética + Existência humana","f":"Gosto se discute? Defenda uma posição e depois a contrária.","w":20,"o":0,"b":"filosofia","c":["Estética: arte, belo e gosto","Existência humana: sofrimento, morte e sentido"],"q":[[2016,44],[2017,35],[2018,37],[2018,75],[2019,26],[2019,27],[2019,32],[2019,71],[2020,31],[2021,79],[2021,80],[2022,18],[2022,33],[2024,75],[2025,39],[2025,66]]},
{"id":"filosofia-12","m":"Filosofia","t":"Pensamento indígena, afro-brasileiro e decolonial + Direitos e vida digital","f":"O que significa pensar a partir do Sul? Dê um exemplo.","w":20,"o":0,"b":"filosofia","c":["Pensamento indígena, afro-brasileiro e decolonial","Direitos, alteridade e vida digital"],"q":[[2018,36],[2019,13],[2020,50],[2022,21],[2022,22],[2023,22],[2023,27],[2023,29],[2024,14],[2025,31],[2025,33],[2025,36],[2025,39],[2025,41],[2026,58],[2026,65]]},
{"id":"filosofia-14","m":"Filosofia","t":"Oficina: quem disse, quando e contra quem","f":"Escolha dois autores e escreva um diálogo de seis falas.","w":15,"o":1,"b":"filosofia","c":["Oficina: quem disse, quando e contra quem"],"q":[[2015,14],[2015,16],[2016,16],[2016,27],[2017,36],[2019,28],[2022,18],[2022,19],[2023,57],[2024,75],[2025,31],[2025,68],[2026,64],[2026,65]]},
{"id":"sociologia-01","m":"Sociologia","t":"Como cai no PAS 1 + O olhar sociológico + Durkheim, Marx e Weber","f":"Como Durkheim, Marx e Weber explicariam uma greve?","w":11,"o":0,"b":"sociologia","c":["Como a Sociologia cai no PAS 1","O olhar sociológico","Durkheim, Marx e Weber"],"q":[[2015,12],[2015,13],[2015,17],[2016,80],[2018,20],[2020,39],[2020,41],[2021,94],[2023,88]]},
{"id":"sociologia-02","m":"Sociologia","t":"Sociedade tradicional e moderna + Socialização e controle social","f":"Quem te ensinou a se comportar? Separe socialização primária e secundária.","w":7,"o":0,"b":"sociologia","c":["Sociedade tradicional e sociedade moderna","Socialização, instituições e controle social"],"q":[[2015,11],[2015,12],[2015,13],[2015,17],[2016,15],[2016,80]]},
{"id":"sociologia-03","m":"Sociologia","t":"Cultura + Etnocentrismo, relativismo e alteridade","f":"Por que chamar uma cultura de \"atrasada\" é um erro sociológico?","w":18,"o":0,"b":"sociologia","c":["Cultura","Etnocentrismo, relativismo e alteridade"],"q":[[2015,34],[2017,32],[2017,33],[2018,36],[2018,48],[2018,54],[2021,91],[2021,92],[2022,56],[2023,22],[2023,27],[2024,59],[2025,16],[2025,36],[2026,45],[2026,52]]},
{"id":"sociologia-04","m":"Sociologia","t":"Identidade e história única + A formação do povo brasileiro","f":"Qual é o perigo de conhecer um povo por uma história só?","w":20,"o":0,"b":"sociologia","c":["Identidade, estereótipo e história única","A formação do povo brasileiro"],"q":[[2015,17],[2015,34],[2017,34],[2018,49],[2019,13],[2021,87],[2021,93],[2022,21],[2022,22],[2023,26],[2023,30],[2024,22],[2024,27],[2025,16],[2026,71],[2026,72]]},
{"id":"sociologia-05","m":"Sociologia","t":"Povos indígenas, quilombolas e tradicionais","f":"Por que \"índio\" no singular apaga a diversidade?","w":12,"o":0,"b":"sociologia","c":["Povos indígenas, quilombolas e tradicionais"],"q":[[2018,53],[2018,54],[2020,50],[2021,93],[2023,29],[2024,26],[2024,27],[2025,71],[2026,57],[2026,59]]},
{"id":"sociologia-06","m":"Sociologia","t":"Raça, racismo e antirracismo","f":"Raça não existe na biologia. Então por que existe racismo?","w":11,"o":0,"b":"sociologia","c":["Raça, racismo e antirracismo"],"q":[[2017,34],[2018,51],[2020,17],[2020,19],[2021,84],[2021,85],[2022,37],[2024,63],[2026,45],[2026,73]]},
{"id":"sociologia-13","m":"Sociologia","t":"Lélia Gonzalez e a amefricanidade","f":"O que \"pretuguês\" mostra sobre a língua e sobre o poder?","w":9,"o":0,"b":"sociologia","c":["Lélia Gonzalez e a Améfrica Ladina"],"q":[[2018,49],[2020,17],[2020,19],[2022,37],[2026,71],[2026,72],[2026,73]]},
{"id":"sociologia-07","m":"Sociologia","t":"Gênero e sexualidade","f":"Qual é a diferença entre sexo biológico, gênero e orientação sexual?","w":8,"o":0,"b":"sociologia","c":["Gênero e sexualidade"],"q":[[2025,31],[2025,32],[2025,33],[2025,34],[2025,35],[2025,36],[2025,39]]},
{"id":"sociologia-08","m":"Sociologia","t":"Desigualdade e classes + Trabalho e sociedade","f":"O que o índice de Gini mede e o que ele não mostra?","w":12,"o":0,"b":"sociologia","c":["Desigualdade, classes e estratificação","Trabalho e sociedade"],"q":[[2015,12],[2018,20],[2018,51],[2020,39],[2020,41],[2021,94],[2022,29],[2022,30],[2024,42],[2024,81],[2026,22]]},
{"id":"sociologia-09","m":"Sociologia","t":"Religião e sociedade","f":"Como o Estado laico protege quem tem e quem não tem religião?","w":14,"o":0,"b":"sociologia","c":["Religião e sociedade"],"q":[[2015,34],[2016,13],[2016,42],[2017,27],[2017,28],[2020,64],[2021,91],[2021,92],[2023,49],[2026,34]]},
{"id":"sociologia-10","m":"Sociologia","t":"Indústria cultural e consumo + Redes sociais","f":"Por que Bauman diz que as redes podem ser uma armadilha?","w":9,"o":0,"b":"sociologia","c":["Indústria cultural, mídia e consumo","Redes sociais e vida digital"],"q":[[2016,32],[2016,51],[2018,20],[2022,37],[2022,38],[2023,66],[2023,70],[2024,12]]},
{"id":"sociologia-11","m":"Sociologia","t":"Poder, Estado e democracia + Movimentos sociais","f":"Para que servem os movimentos sociais numa democracia?","w":17,"o":0,"b":"sociologia","c":["Poder, Estado, democracia e cidadania","Movimentos sociais"],"q":[[2016,15],[2016,33],[2016,35],[2017,86],[2020,17],[2023,99],[2024,12],[2024,26],[2025,32],[2025,33],[2025,34],[2025,35],[2025,36]]},
{"id":"sociologia-12","m":"Sociologia","t":"Cidade, violência e globalização","f":"Como o lugar onde a pessoa mora muda as chances dela?","w":9,"o":0,"b":"sociologia","c":["Cidade, violência e globalização"],"q":[[2016,39],[2016,51],[2016,52],[2019,31],[2020,41],[2022,38],[2023,88],[2023,99]]},
{"id":"sociologia-14","m":"Sociologia","t":"Oficina: textos, canções e gráficos","f":"Escolha uma canção e escreva dois itens de Sociologia sobre ela.","w":15,"o":1,"b":"sociologia","c":["Oficina: textos, canções e gráficos"],"q":[[2015,11],[2015,12],[2018,13],[2018,20],[2018,36],[2020,19],[2021,84],[2022,29],[2024,81],[2025,35],[2026,45],[2026,52],[2026,71],[2026,73]]},
{"id":"gramatica-01","m":"Língua Portuguesa","t":"Como o PAS cobra Português + Texto, gêneros e práticas sociais","f":"Qual é a diferença entre tipo e gênero textual? Dê dois exemplos.","w":11,"o":0,"b":"gramatica","c":["Como o PAS cobra Língua Portuguesa","Texto, gêneros e práticas sociais"],"q":[[2016,84],[2019,36],[2020,40],[2021,78],[2022,11],[2022,65],[2024,18],[2025,67],[2025,98]]},
{"id":"gramatica-15","m":"Língua Portuguesa","t":"Tema, tese e argumentos","f":"Como separar o assunto de um texto daquilo que o autor defende?","w":16,"o":0,"b":"gramatica","c":["Tema, tese e argumentos"],"q":[[2016,36],[2017,62],[2017,63],[2019,29],[2019,30],[2019,39],[2020,58],[2021,11],[2022,21],[2023,36],[2023,70],[2024,25]]},
{"id":"gramatica-14","m":"Língua Portuguesa","t":"Interpretar: dizer, sugerir e extrapolar","f":"Qual é a diferença entre inferir e inventar?","w":13,"o":0,"b":"gramatica","c":["Interpretar: o que o texto diz, sugere e não diz"],"q":[[2016,31],[2016,32],[2016,82],[2016,84],[2017,62],[2019,89],[2021,51],[2023,37],[2026,15],[2026,16],[2026,60],[2026,76]]},
{"id":"gramatica-02","m":"Língua Portuguesa","t":"Oficina de interpretação 1: o que o texto diz e o que dá para concluir","f":"Qual é a diferença entre inferir e inventar? Mostre com um trecho lido hoje.","w":20,"o":1,"b":"gramatica","c":["Texto, gêneros e práticas sociais","Coesão e coerência"],"q":[[2015,23],[2015,57],[2016,63],[2016,84],[2017,84],[2018,21],[2019,38],[2020,40],[2021,78],[2022,13],[2022,64],[2022,65],[2023,18],[2024,18],[2025,72],[2026,14]]},
{"id":"gramatica-03","m":"Língua Portuguesa","t":"Coesão e coerência","f":"Um texto pode ter coesão e não ter coerência? Crie um exemplo.","w":18,"o":0,"b":"gramatica","c":["Coesão e coerência"],"q":[[2015,23],[2015,50],[2015,57],[2016,41],[2016,63],[2016,87],[2017,84],[2018,21],[2019,77],[2022,13],[2022,16],[2022,64],[2023,11],[2023,18],[2025,72],[2026,14]]},
{"id":"gramatica-04","m":"Língua Portuguesa","t":"Variação linguística e adequação","f":"O que é adequação e por que preconceito linguístico é um erro?","w":10,"o":0,"b":"gramatica","c":["Variação linguística e adequação"],"q":[[2018,22],[2019,94],[2020,11],[2021,44],[2021,51],[2022,52],[2024,53],[2025,38],[2026,99]]},
{"id":"gramatica-05","m":"Língua Portuguesa","t":"Oficina de interpretação 2: tese, argumento e ponto de vista","f":"Como você acha a tese de um texto? Ensine o seu método.","w":20,"o":1,"b":"gramatica","c":["Texto, gêneros e práticas sociais","Coesão e coerência"],"q":[[2015,23],[2015,57],[2016,63],[2016,84],[2017,84],[2018,21],[2019,38],[2020,40],[2021,78],[2022,13],[2022,64],[2022,65],[2023,18],[2024,18],[2025,72],[2026,14]]},
{"id":"gramatica-06","m":"Língua Portuguesa","t":"Classes de palavras","f":"Como a mesma palavra muda de classe conforme a frase? Dê três exemplos.","w":14,"o":0,"b":"gramatica","c":["Classes de palavras"],"q":[[2015,52],[2017,24],[2018,91],[2018,92],[2020,17],[2020,26],[2021,12],[2021,14],[2021,48],[2024,13],[2024,15],[2024,53],[2025,92],[2026,96]]},
{"id":"gramatica-07","m":"Língua Portuguesa","t":"Morfossintaxe do período simples","f":"Como achar o sujeito quando ele está depois do verbo?","w":9,"o":0,"b":"gramatica","c":["Morfossintaxe do período simples"],"q":[[2015,52],[2020,16],[2020,43],[2021,46],[2023,79],[2023,95],[2024,38],[2025,92],[2026,66]]},
{"id":"gramatica-16","m":"Língua Portuguesa","t":"O período composto","f":"Explique a diferença entre \"embora\", \"porque\", \"se\" e \"para que\" usando a mesma situação.","w":8,"o":0,"b":"gramatica","c":["O período composto"],"q":[[2016,41],[2016,87],[2017,84],[2018,71],[2019,35],[2020,26],[2020,73],[2022,62]]},
{"id":"gramatica-08","m":"Língua Portuguesa","t":"Concordância verbal e nominal","f":"Por que \"Fazem dois anos\" está errado na norma-padrão?","w":5,"o":0,"b":"gramatica","c":["Concordância verbal e nominal"],"q":[[2015,29],[2022,66],[2023,13],[2025,65],[2026,68]]},
{"id":"gramatica-09","m":"Língua Portuguesa","t":"Regência e crase","f":"Quando a crase é obrigatória? Ensine o teste da troca pelo masculino.","w":7,"o":0,"b":"gramatica","c":["Regência e crase"],"q":[[2015,28],[2019,95],[2020,18],[2020,43],[2024,67],[2025,37],[2025,73]]},
{"id":"gramatica-10","m":"Língua Portuguesa","t":"Oficina de interpretação 3: figuras de linguagem, ironia e intertextualidade","f":"Como a ironia muda o sentido de uma frase? Crie um exemplo.","w":20,"o":1,"b":"gramatica","c":["Texto, gêneros e práticas sociais","Variação linguística e adequação"],"q":[[2016,84],[2018,22],[2019,36],[2019,94],[2020,40],[2021,44],[2021,51],[2021,78],[2022,11],[2022,52],[2022,65],[2024,18],[2025,38],[2025,67],[2025,98],[2026,99]]},
{"id":"gramatica-11","m":"Língua Portuguesa","t":"Acentuação gráfica + Pontuação","f":"Como uma vírgula muda o sentido de uma frase? Mostre.","w":12,"o":0,"b":"gramatica","c":["Acentuação gráfica","Pontuação"],"q":[[2015,49],[2017,12],[2018,68],[2018,93],[2019,90],[2020,29],[2021,12],[2022,14],[2024,11],[2024,67],[2026,11],[2026,67]]},
{"id":"gramatica-12","m":"Língua Portuguesa","t":"Colocação pronominal e semântica + Reescritura","f":"Quais itens você confere antes de aceitar uma reescrita como correta?","w":20,"o":0,"b":"gramatica","c":["Colocação pronominal e semântica","Reescritura: o checklist do Cebraspe"],"q":[[2015,29],[2015,40],[2016,46],[2017,11],[2017,61],[2017,85],[2018,19],[2018,70],[2018,71],[2019,34],[2019,95],[2021,77],[2022,15],[2023,13],[2024,30],[2025,73]]},
{"id":"gramatica-17","m":"Língua Portuguesa","t":"Figuras, imagens e efeitos","f":"Como você prova que há antítese, e não apenas duas ideias diferentes?","w":20,"o":0,"b":"gramatica","c":["Figuras, imagens e efeitos","Oficina: textos comentados linha a linha","Resumo de véspera"],"q":[[2017,26],[2018,14],[2018,17],[2018,20],[2018,68],[2019,23],[2019,37],[2020,23],[2020,43],[2020,73],[2021,45],[2022,62],[2024,77],[2025,92],[2026,67],[2026,96]]},
{"id":"gramatica-13","m":"Língua Portuguesa","t":"Oficina de interpretação 4: comparar dois textos","f":"Compare dois textos da semana: em que concordam e em que discordam?","w":20,"o":1,"b":"gramatica","c":["Texto, gêneros e práticas sociais","Coesão e coerência"],"q":[[2015,23],[2015,57],[2016,63],[2016,84],[2017,84],[2018,21],[2019,38],[2020,40],[2021,78],[2022,13],[2022,64],[2022,65],[2023,18],[2024,18],[2025,72],[2026,14]]},
{"id":"literatura-01","m":"Literatura","t":"Como cai no PAS 1 + O que é literatura + Gêneros","f":"Qual é a diferença entre autor e eu lírico?","w":9,"o":0,"b":"literatura","c":["Como a literatura cai no PAS 1","O que é literatura","Os gêneros literários"],"q":[[2018,12],[2018,31],[2022,21],[2022,22],[2023,73],[2024,54],[2024,56],[2025,99]]},
{"id":"literatura-10","m":"Literatura","t":"Como ler um poema por dentro","f":"Como você descobre o esquema de rimas e o número de sílabas de um poema?","w":5,"o":0,"b":"literatura","c":["Como ler um poema por dentro"],"q":[[2019,22],[2023,77],[2025,60],[2025,61],[2026,46]]},
{"id":"literatura-02","m":"Literatura","t":"Figuras de linguagem","f":"Explique metáfora, metonímia, antítese e paradoxo com frases suas.","w":8,"o":0,"b":"literatura","c":["Figuras de linguagem"],"q":[[2018,11],[2018,14],[2018,17],[2019,23],[2020,23],[2020,25],[2024,77],[2026,70]]},
{"id":"literatura-03","m":"Literatura","t":"Gilgamesh, teatro grego e Medeia","f":"O que o herói da epopeia tem de diferente do herói da tragédia?","w":8,"o":0,"b":"literatura","c":["A Epopeia de Gilgamesh","O teatro grego e a tragédia","Medeia, de Eurípides"],"q":[[2016,27],[2018,31],[2019,12],[2024,55],[2025,69],[2025,70]]},
{"id":"literatura-11","m":"Literatura","t":"Antígona e Ifigênia em Áulis","f":"Quem tem razão: Creonte ou Antígona? Defenda os dois lados.","w":17,"o":0,"b":"literatura","c":["Antígona, de Sófocles","Ifigênia em Áulis, de Eurípides"],"q":[[2015,21],[2015,24],[2016,24],[2016,25],[2017,16],[2017,17],[2017,18],[2017,19],[2018,39],[2019,11],[2019,13],[2019,14],[2021,75],[2021,76],[2023,58]]},
{"id":"literatura-04","m":"Literatura","t":"Trovadorismo e cantigas de amigo","f":"Como saber se a cantiga é de amor, de amigo, de escárnio ou de maldizer?","w":4,"o":0,"b":"literatura","c":["Trovadorismo","Cantigas de amigo"],"q":[[2023,74],[2024,70],[2024,71],[2024,72]]},
{"id":"literatura-12","m":"Literatura","t":"Cantiga de amor, escárnio e maldizer","f":"O que é coita e como a sátira medieval escolhia seus alvos?","w":6,"o":0,"b":"literatura","c":["Cantiga de amor","Escárnio e maldizer"],"q":[[2019,19],[2020,33],[2022,23],[2022,24],[2025,58]]},
{"id":"literatura-05","m":"Literatura","t":"Humanismo, Dante e Petrarca","f":"Como o amor de Petrarca pode ser bom e ruim ao mesmo tempo?","w":6,"o":0,"b":"literatura","c":["Humanismo","Dante e a Divina Comédia","Petrarca e o Classicismo"],"q":[[2020,25],[2020,27],[2025,58],[2025,59],[2025,60],[2025,61]]},
{"id":"literatura-13","m":"Literatura","t":"Camões e Shakespeare","f":"O que muda e o que fica nos poemas de Camões e de Shakespeare?","w":5,"o":0,"b":"literatura","c":["Camões: “Mudam-se os tempos”","Camões: “Ao desconcerto do mundo”","Shakespeare: Soneto XVIII"],"q":[[2019,22],[2023,77],[2025,60],[2025,61],[2026,46]]},
{"id":"literatura-06","m":"Literatura","t":"Quinhentismo","f":"O que a Carta de Caminha revela sobre quem escreve, e não só sobre quem é descrito?","w":4,"o":0,"b":"literatura","c":["Quinhentismo e a Carta de Caminha"],"q":[[2023,22],[2023,23]]},
{"id":"literatura-07","m":"Literatura","t":"Barroco e Gregório satírico","f":"O que é o conflito barroco? Use Gregório de Matos.","w":19,"o":0,"b":"literatura","c":["Barroco","Gregório de Matos satírico","Gregório: “Aos caramurus da Bahia”"],"q":[[2015,36],[2015,37],[2015,38],[2016,28],[2019,19],[2019,20],[2019,21],[2019,23],[2021,50],[2022,23],[2022,24],[2022,26],[2022,27],[2022,28],[2026,45],[2026,46]]},
{"id":"literatura-14","m":"Literatura","t":"Gregório lírico e religioso + Vieira","f":"Por que, para Vieira, o pirata e Alexandre fazem a mesma coisa?","w":12,"o":0,"b":"literatura","c":["Gregório religioso e filosófico","Gregório amoroso","Padre Antônio Vieira"],"q":[[2016,30],[2020,22],[2020,23],[2020,27],[2021,39],[2021,40],[2021,41],[2021,42],[2021,43],[2021,45],[2024,76],[2024,77]]},
{"id":"literatura-08","m":"Literatura","t":"Arcadismo e Cláudio Manuel da Costa","f":"O que o Arcadismo recusa do Barroco?","w":11,"o":0,"b":"literatura","c":["Arcadismo","Cláudio Manuel: a volta e a mudança","Cláudio Manuel: “Leia a posteridade, ó pátrio Rio”"],"q":[[2017,20],[2017,21],[2017,22],[2017,23],[2023,73],[2023,74],[2023,75],[2023,76],[2023,77],[2023,78],[2023,80]]},
{"id":"literatura-09","m":"Literatura","t":"Graça Graúna e Jeferson Tenório","f":"Que vozes entram na literatura contemporânea e estavam de fora antes?","w":7,"o":0,"b":"literatura","c":["Graça Graúna: “Canção peregrina”","Jeferson Tenório: “Ogum à beira-mar”"],"q":[[2026,66],[2026,67],[2026,68],[2026,69],[2026,70],[2026,75],[2026,76]]},
{"id":"literatura-15","m":"Literatura","t":"Suassuna e a linguagem do palco","f":"O que muda no jeito de atuar em A pena e a lei, e o que isso significa?","w":20,"o":0,"b":"literatura","c":["Ariano Suassuna: A pena e a lei","O texto no palco"],"q":[[2018,31],[2020,33],[2020,35],[2020,36],[2022,53],[2022,55],[2023,49],[2023,51],[2024,53],[2024,58],[2024,60],[2024,61],[2024,63],[2025,99],[2026,26],[2026,28]]},
{"id":"literatura-16","m":"Literatura","t":"Cordel, rap e poesia da periferia","f":"Por que a xilogravura serve para fazer muitas cópias, e o que isso tem a ver com o cordel?","w":13,"o":0,"b":"literatura","c":["Cordel, rap, canção e poesia da periferia"],"q":[[2015,52],[2017,11],[2018,11],[2018,12],[2018,15],[2018,16],[2020,19],[2020,20],[2021,49],[2023,62],[2023,63],[2024,68],[2024,69]]},
{"id":"literatura-17","m":"Literatura","t":"Oficina de questões: obras em diálogo e questões difíceis","f":"Ensine o método para julgar um item longo de Literatura.","w":16,"o":1,"b":"literatura","c":["Obras em diálogo","Oficina das questões difíceis"],"q":[[2015,24],[2015,38],[2016,24],[2016,28],[2017,23],[2018,39],[2020,19],[2020,23],[2020,27],[2023,48],[2023,49],[2024,56],[2024,72],[2025,69],[2026,26],[2026,76]]},
{"id":"artes-01","m":"Artes","t":"Como cai no PAS 1 + Ler uma imagem","f":"Descreva uma imagem em três passos: o que vejo, como foi feita, o que significa.","w":13,"o":0,"b":"artes","c":["Como a Arte cai no PAS 1","Ler uma imagem"],"q":[[2015,41],[2017,32],[2017,34],[2017,47],[2018,76],[2020,63],[2020,76],[2023,48],[2023,50],[2023,51]]},
{"id":"artes-02","m":"Artes","t":"Técnicas e materiais","f":"Qual é a diferença entre afresco, mosaico e xilogravura?","w":5,"o":0,"b":"artes","c":["Técnicas e materiais"],"q":[[2020,62],[2023,42],[2023,63],[2024,68]]},
{"id":"artes-03","m":"Artes","t":"Pré-história e Egito","f":"Por que a figura egípcia aparece de frente e de lado ao mesmo tempo?","w":9,"o":0,"b":"artes","c":["Pré-história e Egito"],"q":[[2018,75],[2022,31],[2022,32],[2022,33],[2025,27],[2025,30],[2026,18],[2026,19],[2026,20]]},
{"id":"artes-04","m":"Artes","t":"Grécia e Roma","f":"O que o Laocoonte e o Coliseu mostram sobre gregos e romanos?","w":4,"o":0,"b":"artes","c":["Grécia e Roma"],"q":[[2018,74],[2018,75],[2019,70],[2019,71]]},
{"id":"artes-05","m":"Artes","t":"Bizâncio, Idade Média e Áfricas","f":"Compare o mosaico de Teodora com a igreja de Lalibela.","w":2,"o":0,"b":"artes","c":["Bizâncio, Idade Média e Áfricas"],"q":[[2024,44],[2024,46]]},
{"id":"artes-06","m":"Artes","t":"Renascimento e Maneirismo","f":"O que muda do Renascimento para o Maneirismo?","w":3,"o":0,"b":"artes","c":["Renascimento e Maneirismo"],"q":[[2023,41],[2023,42],[2026,33]]},
{"id":"artes-07","m":"Artes","t":"Arte no Brasil","f":"Por que o manto tupinambá e a xilogravura são arte, e não só artesanato?","w":7,"o":0,"b":"artes","c":["Arte no Brasil"],"q":[[2015,34],[2017,33],[2021,89],[2021,90],[2021,91],[2021,92],[2022,56]]},
{"id":"artes-13","m":"Artes","t":"Arquitetura e cidade","f":"Como a luz e o tempo participam do painel de Athos Bulcão?","w":10,"o":0,"b":"artes","c":["Arquitetura: Brasília, pirâmides e cidades"],"q":[[2016,47],[2016,48],[2016,49],[2017,56],[2018,74],[2019,41],[2019,42],[2020,65],[2021,61],[2025,21]]},
{"id":"artes-08","m":"Artes","t":"Os elementos da música","f":"Explique ritmo, melodia, harmonia e timbre usando uma música que você gosta.","w":9,"o":0,"b":"artes","c":["Os elementos da música"],"q":[[2016,12],[2016,14],[2017,31],[2021,73],[2021,96],[2022,35],[2023,34],[2024,51],[2024,52]]},
{"id":"artes-16","m":"Artes","t":"O que ouvir e ver no vídeo","f":"Escolha um vídeo da lista e diga a função de cada músico.","w":17,"o":0,"b":"artes","c":["O que se ouve e o que se vê no vídeo"],"q":[[2015,33],[2015,35],[2018,26],[2020,13],[2020,15],[2021,72],[2023,82],[2024,29],[2026,40],[2026,97],[2026,98]]},
{"id":"artes-15","m":"Artes","t":"Textura, forma e harmonia","f":"Como você diferencia, só ouvindo, monofonia, homofonia e polifonia?","w":10,"o":0,"b":"artes","c":["Textura, forma e harmonia"],"q":[[2015,32],[2016,11],[2018,27],[2018,28],[2018,29],[2020,14],[2021,97],[2022,51],[2023,35],[2023,81]]},
{"id":"artes-14","m":"Artes","t":"Ritmo e números na música","f":"Explique, com frações, por que quatro semicolcheias cabem em um tempo.","w":4,"o":0,"b":"artes","c":["Ritmo e números na música"],"q":[[2015,95],[2021,98],[2021,99],[2023,81]]},
{"id":"artes-09","m":"Artes","t":"Música medieval e barroca","f":"O que é monofonia e o que muda no Barroco?","w":8,"o":0,"b":"artes","c":["Música medieval e barroca"],"q":[[2016,11],[2016,12],[2016,13],[2018,29],[2019,16],[2022,51],[2024,43]]},
{"id":"artes-10","m":"Artes","t":"Música brasileira da lista","f":"Escolha duas canções da lista e mostre o que cada uma denuncia ou celebra.","w":15,"o":0,"b":"artes","c":["Música brasileira da lista"],"q":[[2015,34],[2017,25],[2017,29],[2017,30],[2018,12],[2018,13],[2019,43],[2021,31],[2021,49],[2021,50],[2022,37],[2022,38],[2025,19]]},
{"id":"artes-11","m":"Artes","t":"Teatro","f":"Compare o teatro grego com o de Ariano Suassuna.","w":8,"o":0,"b":"artes","c":["Teatro"],"q":[[2015,22],[2019,47],[2019,48],[2025,69],[2025,70],[2026,25],[2026,26],[2026,27]]},
{"id":"artes-17","m":"Artes","t":"As duas peças em cena","f":"Compare o modo como cada peça trata a morte e a justiça.","w":0,"o":0,"b":"artes","c":["As duas peças em cena"],"q":[]},
{"id":"artes-12","m":"Artes","t":"Cinema e audiovisual","f":"Como plano, som e montagem mudam o que sentimos em uma cena?","w":3,"o":0,"b":"artes","c":["Cinema e audiovisual"],"q":[[2018,24],[2018,25],[2019,18]]},
{"id":"artes-18","m":"Artes","t":"Oficina de obras comentadas","f":"Quais palavras derrubaram os itens errados desta oficina?","w":10,"o":1,"b":"artes","c":["Oficina: itens de obra comentados"],"q":[[2015,42],[2016,49],[2017,56],[2019,42],[2021,91],[2023,63],[2024,46],[2025,27],[2026,18],[2026,33]]}];
const PLANO_OBRAS=[{"id":"obra-1","t":"O Rubor Sanguinis","a":"Hildegard von Bingen","k":"Música","l":"artes-09"},
{"id":"obra-2","t":"Ondas do mar de Vigo","a":"Martin Codax","k":"Música","l":"literatura-04"},
{"id":"obra-3","t":"Dido e Eneias: When I am laid in earth","a":"Henry Purcell","k":"Música","l":"artes-09"},
{"id":"obra-4","t":"Concerto Grosso op. 6","a":"Arcangelo Corelli","k":"Música","l":"artes-09"},
{"id":"obra-5","t":"Sinfonia nº 2, Brasília","a":"Guerra-Peixe","k":"Música","l":"geografia-07"},
{"id":"obra-6","t":"Tiro ao Álvaro","a":"Adoniran Barbosa","k":"Música","l":"gramatica-04"},
{"id":"obra-7","t":"Canto dos Escravos: Canto I","a":"Clementina de Jesus","k":"Música","l":"historia-15"},
{"id":"obra-8","t":"Palmares 1999","a":"Natiruts","k":"Música","l":"historia-15"},
{"id":"obra-9","t":"Libras","a":"Banda Surdodum","k":"Música","l":"artes-08"},
{"id":"obra-10","t":"Obrigado, Darcy!","a":"Emicida","k":"Música","l":"sociologia-04"},
{"id":"obra-11","t":"Sinfonia das Florestas","a":"Ricardo Tacuchian","k":"Música","l":"biologia-13"},
{"id":"obra-12","t":"Saga da Amazônia","a":"Vital Farias","k":"Música","l":"biologia-14"},
{"id":"obra-13","t":"Quatro Contas","a":"Dona Onete","k":"Música","l":"artes-10"},
{"id":"obra-14","t":"Toca da Entrada do Baixão da Vaca","a":"Serra da Capivara (PI)","k":"Artes visuais","l":"historia-01"},
{"id":"obra-15","t":"Ourives trabalhando","a":"tumba 181, Egito","k":"Artes visuais","l":"artes-03"},
{"id":"obra-16","t":"Laocoonte e seus filhos","a":"escultura helenística","k":"Artes visuais","l":"artes-04"},
{"id":"obra-17","t":"Coliseu","a":"Roma","k":"Artes visuais","l":"historia-06"},
{"id":"obra-18","t":"Mosaico de Teodora","a":"Ravena, arte bizantina","k":"Artes visuais","l":"artes-05"},
{"id":"obra-19","t":"Igreja de São Jorge","a":"Lalibela, Etiópia","k":"Artes visuais","l":"artes-05"},
{"id":"obra-20","t":"Universidade de Sankoré","a":"Tombuctu, Mali","k":"Artes visuais","l":"historia-03"},
{"id":"obra-21","t":"Manto tupinambá","a":"povo Tupinambá","k":"Artes visuais","l":"artes-07"},
{"id":"obra-22","t":"Juízo Final","a":"Vasari e Zuccari","k":"Artes visuais","l":"artes-06"},
{"id":"obra-23","t":"Forró Pé de Serra","a":"J. Borges","k":"Artes visuais","l":"artes-07"},
{"id":"obra-24","t":"Medeia","a":"Eurípides","k":"Cênicas","l":"literatura-03"},
{"id":"obra-25","t":"A pena e a lei","a":"Ariano Suassuna","k":"Cênicas","l":"literatura-15"},
{"id":"obra-26","t":"Abuela Grillo","a":"animação","k":"Audiovisual","l":"geografia-05"},
{"id":"obra-27","t":"A física da corrida","a":"Átila Iamarino / Nerdologia","k":"Audiovisual","l":"fisica-05"},
{"id":"obra-28","t":"América Latina","a":"Fabio Brazza","k":"Audiovisual","l":"historia-12"},
{"id":"obra-29","t":"Guerras do Brasil, episódio 1","a":"Luiz Bolognesi","k":"Audiovisual","l":"historia-13"},
{"id":"obra-30","t":"Xondaro Ka’aguy Reguá","a":"Owerá","k":"Audiovisual","l":"sociologia-05"},
{"id":"obra-31","t":"Terraplanismo e pós-verdade","a":"Mariana Alvim","k":"Audiovisual","l":"filosofia-10"},
{"id":"obra-32","t":"GPS, como funciona","a":"JAES Company","k":"Audiovisual","l":"fisica-14"},
{"id":"obra-33","t":"Clima de Risco","a":"Eduardo Rajabally","k":"Audiovisual","l":"geografia-15"},
{"id":"obra-34","t":"Nego Bispo","a":"Itaú Cultural","k":"Audiovisual","l":"geografia-10"},
{"id":"obra-35","t":"Falas da Terra","a":"especial de TV, 2024","k":"Audiovisual","l":"sociologia-05"},
{"id":"obra-36","t":"Nobel de Química 2025","a":"Comic Pathsala","k":"Audiovisual","l":"quimica-09"},
{"id":"obra-37","t":"Epopeia de Gilgamesh","a":"Mesopotâmia","k":"Leitura","l":"literatura-03"},
{"id":"obra-38","t":"Apologia de Sócrates","a":"Platão","k":"Leitura","l":"filosofia-03"},
{"id":"obra-39","t":"Discurso no Concílio de Clermont","a":"Urbano II","k":"Leitura","l":"historia-08"},
{"id":"obra-40","t":"Estas noites longas que Deus fez num grave dia","a":"Juião Bolseiro","k":"Leitura","l":"literatura-04"},
{"id":"obra-41","t":"Senhora minha, desde que vos vi","a":"Afonso Fernandes","k":"Leitura","l":"literatura-12"},
{"id":"obra-42","t":"Dom Fulano, que eu sei que tem fama de covarde","a":"D. Afonso Mendes de Besteiros","k":"Leitura","l":"literatura-12"},
{"id":"obra-43","t":"Maria Peres se confessou dia desses","a":"Fernão Velho","k":"Leitura","l":"literatura-12"},
{"id":"obra-44","t":"Bendito seja o dia, o mês, o ano","a":"Petrarca","k":"Leitura","l":"literatura-05"},
{"id":"obra-45","t":"Carta de Caminha","a":"Pero Vaz de Caminha","k":"Leitura","l":"literatura-06"},
{"id":"obra-46","t":"Ao desconcerto do mundo","a":"Camões","k":"Leitura","l":"literatura-13"},
{"id":"obra-47","t":"Mudam-se os tempos, mudam-se as vontades","a":"Camões","k":"Leitura","l":"literatura-13"},
{"id":"obra-48","t":"Soneto XVIII","a":"Shakespeare","k":"Leitura","l":"literatura-13"},
{"id":"obra-49","t":"Sermão do Bom Ladrão","a":"Padre Antônio Vieira","k":"Leitura","l":"literatura-14"},
{"id":"obra-50","t":"O poeta na sua última hora","a":"Gregório de Matos","k":"Leitura","l":"literatura-14"},
{"id":"obra-51","t":"Aos vícios","a":"Gregório de Matos","k":"Leitura","l":"literatura-07"},
{"id":"obra-52","t":"Aos caramurus da Bahia","a":"Gregório de Matos","k":"Leitura","l":"literatura-07"},
{"id":"obra-53","t":"O poeta muda o soneto pela terceira vez","a":"Gregório de Matos","k":"Leitura","l":"literatura-14"},
{"id":"obra-54","t":"Soneto VII","a":"Cláudio Manuel da Costa","k":"Leitura","l":"literatura-08"},
{"id":"obra-55","t":"Leia a posteridade, ó pátrio Rio","a":"Cláudio Manuel da Costa","k":"Leitura","l":"literatura-08"},
{"id":"obra-56","t":"Artigo 5º da Constituição de 1988","a":"Constituição","k":"Leitura","l":"historia-17"},
{"id":"obra-57","t":"A categoria político-cultural de amefricanidade","a":"Lélia Gonzalez","k":"Leitura","l":"sociologia-06"},
{"id":"obra-58","t":"Atividade antioxidante de frutas do Cerrado","a":"artigo científico","k":"Leitura","l":"quimica-17"},
{"id":"obra-59","t":"Canção Peregrina","a":"Graça Graúna","k":"Leitura","l":"literatura-09"},
{"id":"obra-60","t":"A Divina Comédia","a":"Dante Alighieri","k":"Leitura","l":"literatura-05"},
{"id":"obra-61","t":"As redes sociais são uma armadilha","a":"Zygmunt Bauman","k":"Leitura","l":"sociologia-10"},
{"id":"obra-62","t":"Ciclo de vida dos insetos em quadrinhos","a":"divulgação científica","k":"Leitura","l":"biologia-08"},
{"id":"obra-63","t":"Ideias para adiar o fim do mundo","a":"Ailton Krenak","k":"Leitura","l":"filosofia-12"},
{"id":"obra-64","t":"O Cerrado está morrendo","a":"texto sobre o bioma","k":"Leitura","l":"geografia-07"},
{"id":"obra-65","t":"O que tem debaixo da Terra","a":"texto sobre o subsolo","k":"Leitura","l":"geografia-02"},
{"id":"obra-66","t":"Ogum à Beira-Mar","a":"Jeferson Tenório","k":"Leitura","l":"literatura-09"},
{"id":"obra-67","t":"Chuvas, erosão e represas no rio São Francisco","a":"texto científico","k":"Leitura","l":"geografia-05"},
{"id":"obra-68","t":"Garimpo de ouro na Amazônia e a crise Yanomami","a":"texto sobre saúde e garimpo","k":"Leitura","l":"quimica-18"},
{"id":"obra-69","t":"Monitoramento da vegetação por satélite","a":"texto sobre satélites","k":"Leitura","l":"geografia-01"},
{"id":"obra-70","t":"Linguagem humana existe há pelo menos 135 mil anos","a":"texto científico","k":"Leitura","l":"gramatica-04"}];
/* Motor do plano de estudos. Função pura: mesma entrada, mesmo plano.
   gerarPlano({base, prova, ciclos, folgas, feitos}) -> {dias, fora, resumo}
   base = dia da compra ou do último recálculo; feitos = {id: true} já concluídos antes da base. */
const MS=864e5;
const D=s=>{const[a,m,d]=s.split('-').map(Number);return new Date(Date.UTC(a,m-1,d))};
const iso=d=>d.toISOString().slice(0,10);
const soma=(s,n)=>iso(new Date(+D(s)+n*MS));
const dsem=s=>D(s).getUTCDay();
const difd=(a,b)=>Math.round((D(b)-D(a))/MS);
const domDez=a=>{for(let i=1;i<8;i++){const s=`${a}-12-0${i}`;if(!dsem(s))return s}};
/* previsão: primeiro domingo de dezembro, sempre depois da data de início */
const provaPrevista=s=>{const a=+s.slice(0,4),p=domDez(a);return soma(s,1)<p?p:domDez(a+1)};
const AREA={'Matemática':'ex','Física':'ex','Química':'na','Biologia':'na','História':'hu','Geografia':'hu','Filosofia':'hu','Sociologia':'hu','Língua Portuguesa':'li','Literatura':'li','Artes':'li'};
/* itens de cada matéria nas provas do PAS 1 de 2015 a 2026 (banco do app) */
const ITENS={'Língua Portuguesa':138,'Matemática':124,'Física':117,'Química':114,'História':107,'Literatura':104,'Artes':101,'Biologia':93,'Geografia':87,'Filosofia':59,'Sociologia':34};
const fatias=(l,n)=>Array.from({length:n},(_,i)=>l.slice(Math.round(i*l.length/n),Math.round((i+1)*l.length/n))).filter(x=>x.length);
const espalha=(n,t)=>Array.from({length:n},(_,i)=>Math.floor((i+.5)*t/n));

function gerarPlano({base,prova,ciclos=1,folgas=[0],feitos={}}){
  const U=PLANO_UNIDADES,OB=PLANO_OBRAS,datas=[];
  for(let s=base;s<prova;s=soma(s,1))if(!folgas.includes(dsem(s))||s===soma(prova,-1))datas.push(s);
  const N=datas.length;if(!N)return{dias:[],fora:[],resumo:{N:0,conteudos:0,obras:0}};
  const dias=datas.map(s=>({data:s,tarefas:[],revisoes:[]}));
  const fazer=U.filter(u=>!feitos[u.id]),obras=OB.filter(o=>!feitos[o.id]),fora=[];
  dias[N-1].fase='vespera';dias[N-1].tarefas.push({id:'vespera',tipo:'vespera',t:'Véspera: revisão leve e descanso'});

  /* 1. reta final: cerca de 18% do tempo, até 8 semanas */
  const F=N<2?0:Math.min(48,Math.max(Math.round(N*.18),Math.min(N-1,2)));
  const fim=dias.slice(Math.max(0,N-1-F),N-1);fim.forEach(d=>d.fase='final');
  const nP=Math.min(6,Math.floor(F/6)),semProva=new Set();
  /* provas completas no último dia de estudo de cada semana; o seguinte é correção */
  let cand=fim.map((d,i)=>i).filter(i=>i<fim.length-3&&i>0&&(dsem(fim[i].data)===6||(folgas.includes(6)&&dsem(fim[i].data)===5)));
  cand=cand.slice(-nP);
  cand.forEach((i,k)=>{const ano=2026-(cand.length-1-k);
    if(feitos['prova-'+ano])return;
    fim[i].tarefas.push({id:'prova-'+ano,tipo:'prova',t:`Prova completa de ${ano}, com redação`});semProva.add(i);
    fim[i+1].tarefas.push({id:'correcao-'+ano,tipo:'correcao',t:`Correção da prova de ${ano}`})});
  const vagas=[];fim.forEach((d,i)=>{if(!semProva.has(i))for(let c=d.tarefas.length;c<ciclos;c++)vagas.push(d)});
  const V=vagas.length,mats=Object.keys(ITENS);
  const nO=Math.min(9,Math.max(V?1:0,Math.round(V*.3))),nS=Math.min(11,Math.round(V*.38)),nQ=Math.min(4,Math.round(V*.12)),nR=Math.min(5,Math.round(V*.12));
  const fila=[
    ...fatias(OB,nO).map((l,i)=>({id:'rev-obras-'+(i+1),tipo:'revobras',t:'Revisão das obras '+(i+1),l:l.map(o=>o.t)})).map((x,i,a)=>[(i+.5)/a.length,x]),
    ...mats.slice(0,nS).map((m,i,a)=>[(i+.45)/a.length,{id:'sim-'+m,tipo:'simulado',m,t:'Simulado final da apostila'}]),
    ...['Artes','Literatura','Filosofia','Sociologia'].slice(0,nQ).map((m,i,a)=>[(i+.6)/a.length,{id:'quadro-'+m,tipo:'quadro',m,t:'Quadro-resumo da apostila'}]),
    ...Array.from({length:nR},(_,i)=>[(i+.35)/nR,{id:'red-final-'+(i+1),tipo:'redacao',t:'Redação completa'}])
  ].sort((a,b)=>a[0]-b[0]).map(x=>x[1]).filter(x=>!feitos[x.id]);
  const livres=Math.max(0,V-fila.length),po=new Set(espalha(livres,V));let r=0;
  vagas.forEach((d,i)=>{if((po.has(i)&&livres)||!fila.length)d.tarefas.push({id:'reforco-'+d.data+'-'+d.tarefas.length,tipo:'reforco',t:'Reforço dos seus pontos fracos'});else d.tarefas.push(fila.shift())});

  /* 2. fase de conteúdo */
  const con=dias.slice(0,Math.max(0,N-1-F));con.forEach(d=>d.fase='conteudo');
  const slots=[];con.forEach((d,i)=>{for(let c=0;c<ciclos;c++)slots.push({d,i,c})});
  const S=slots.length;
  /* obras: de preferência no último dia de estudo da semana */
  let nOb=obras.length?Math.min(Math.ceil(obras.length/2),Math.max(S?1:0,Math.round(S*.18))):0;
  let porOb=nOb?Math.ceil(obras.length/nOb):0;
  if(porOb>5)porOb=5;
  let usaOb=obras;if(nOb*porOb<obras.length){const ord=[...obras].sort((a,b)=>peso(b.l)-peso(a.l));usaOb=ord.slice(0,nOb*porOb);ord.slice(nOb*porOb).forEach(o=>fora.push({...o,tipo:'obra'}))}
  function peso(id){return U.find(u=>u.id===id).w}
  const ult=i=>i===con.length-1||difd(con[i].data,con[i+1].data)>1||dsem(con[i+1].data)===1;
  const pref=[slots.filter(s=>s.c===0&&ult(s.i)),slots.filter(s=>s.c===0&&!ult(s.i)&&dsem(s.d.data)===3),slots.filter(s=>s.c>0||(!ult(s.i)&&dsem(s.d.data)!==3))];
  let falta=nOb;for(const g of pref){if(!falta)break;const n=Math.min(falta,g.length);espalha(n,g.length).forEach(k=>{g[k].uso='obra'});falta-=n}
  const rest=slots.filter(s=>!s.uso),R=rest.length;
  /* cabe tudo? se não couber, saem as oficinas e depois os capítulos que menos caem */
  const X=Math.max(R-fazer.length,Math.round(R*.08)),K=Math.max(0,R-X);
  let fica=fazer;
  if(K<fazer.length){const semOf=fazer.filter(u=>!u.o);
    if(K>=semOf.length){const of=fazer.filter(u=>u.o).slice(0,K-semOf.length);const s=new Set([...semOf,...of]);fica=fazer.filter(u=>s.has(u))}
    else{const s=new Set(),n={},por={};semOf.forEach(u=>(por[u.m]=por[u.m]||[]).push(u));Object.values(por).forEach(l=>l.sort((a,b)=>b.w-a.w));
      while(s.size<K){let mm=null,best=-1;for(const m in por){const q=(ITENS[m])/((n[m]||0)+1);if(por[m].length&&q>best){best=q;mm=m}}s.add(por[mm].shift());n[mm]=(n[mm]||0)+1}
      fica=fazer.filter(u=>s.has(u))}
    const s=new Set(fica);fazer.forEach(u=>{if(!s.has(u)&&!u.o)fora.push({...u,tipo:'conteudo'})})}
  const nX=R-fica.length;if(nX>0)espalha(nX,Math.max(nX,R-Math.min(6,R>>3))).map(k=>k+R-Math.max(nX,R-Math.min(6,R>>3))).forEach(k=>{rest[k].uso='extra'});
  /* intercalado: matéria mais atrasada, de área diferente da anterior e fora das últimas quatro */
  const porM={},tot={},pos={};fica.forEach(u=>(porM[u.m]=porM[u.m]||[]).push(u));for(const m in porM){tot[m]=porM[m].length;pos[m]=0}
  /* sobra de tempo vira redação, simulado parcial e respiro, sempre com intervalo mínimo entre eles */
  const ordem=[],ini=con.length?con[0].data:base,ultx={redacao:soma(ini,-7),parcial:soma(ini,-14),recuperacao:ini};
  const INT={redacao:12,parcial:35,recuperacao:14},NOME={redacao:'Redação completa',parcial:'Simulado parcial: 30 itens misturados',recuperacao:'Dia de respiro: pendências e caderno de erros'};
  rest.forEach(s=>{
    if(s.uso==='extra'){const sg=s.d.data;
      const tp=Object.keys(INT).map(k=>[difd(ultx[k],sg)/INT[k],k]).filter(x=>x[0]>=1).sort((a,b)=>b[0]-a[0])[0];
      if(tp){ultx[tp[1]]=sg;s.d.tarefas.push({id:tp[1]+'-'+sg,tipo:tp[1],t:NOME[tp[1]]})}
      else if(s.c===0||!s.d.tarefas.length)s.d.tarefas.push({id:'treino-'+sg,tipo:'treino',t:'Treino misturado: as matérias em que você mais erra'});
      return}
    const ab=Object.keys(porM).filter(m=>pos[m]<tot[m]);if(!ab.length)return;
    const u4=ordem.slice(-4).map(u=>u.m),ar=ordem.length?AREA[ordem[ordem.length-1].m]:'';
    const ritmo={'Literatura':.72,'Artes':.8,'História':.88,'Geografia':.88,'Sociologia':.88};
    const nota=m=>(pos[m]+.5)/tot[m]*(ritmo[m]||1)+(AREA[m]===ar?.25:0)+(u4.includes(m)?.5:0);
    const m=ab.sort((a,b)=>nota(a)-nota(b)||ITENS[b]-ITENS[a])[0],u=porM[m][pos[m]++];
    const mix=[];for(let i=ordem.length-2;i>=0&&mix.length<2;i--)if(ordem[i].m!==m&&!mix.some(x=>x.m===ordem[i].m)&&AREA[ordem[i].m]!==AREA[m])mix.push(ordem[i]);
    ordem.push(u);s.d.tarefas.push({id:u.id,tipo:'conteudo',m,t:u.t,f:u.f,o:u.o,mix:mix.map(x=>({m:x.m,t:x.t,id:x.id}))})});
  /* cada obra entra depois do capítulo que explica o contexto dela */
  const quando={};con.forEach((d,i)=>d.tarefas.forEach(t=>quando[t.id]=i));
  const lig=o=>o.l in quando?quando[o.l]:-1;
  const obOrd=[...usaOb].map((o,i)=>[lig(o),i,o]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]).map(x=>x[2]);
  const oS=slots.filter(s=>s.uso==='obra');fatias(obOrd,oS.length).forEach((l,i)=>oS[i].d.tarefas.push({id:'obras-'+l.map(o=>o.id.slice(5)).join('-'),tipo:'obra',l:l.map(o=>({id:o.id,t:o.t,a:o.a,k:o.k,cap:U.find(u=>u.id===o.l)})),t:l.map(o=>o.t).join(' + ')}));

  return{dias,fora,resumo:{N,conteudos:fica.length,obras:usaOb.length,provas:cand.length,redacoes:dias.flatMap(d=>d.tarefas).filter(t=>t.tipo==='redacao').length,final:fim.length?fim[0].data:null}};
}

/* Repetição espaçada: 1, 7 e 30 dias; o resultado muda o intervalo seguinte.
   hist = [{data, r:'acertei'|'dificil'|'errei'}] ; devolve a próxima data (ou null se terminou) */
const ESC=[1,7,30];
function proximaRevisao(estudo,hist){let n=0,ref=estudo,add=1;
  for(const h of hist||[]){ref=h.data;if(h.r==='acertei'){n++;if(n>=ESC.length)return null;add=ESC[n]}else if(h.r==='dificil')add=Math.max(2,Math.round(ESC[n]/2));else{n=0;add=1}}
  return soma(ref,add)}
/* põe as revisões nos dias de estudo, no máximo 4 por ciclo; o excesso vai para o dia seguinte */
function porRevisoes(plano,feitos,hoje,ciclos){
  const L=plano.dias,lim=4*ciclos,fila=[],N=L.length;if(!N)return;const corte=L[Math.max(0,N-4)].data;
  L.forEach(d=>d.revisoes=[]);
  const add=(id,t,m,data,prev)=>{if(data<=corte)fila.push({id,t,m,data,prev})};
  for(const id in feitos){const f=feitos[id];if(!f.rev)continue;let p=proximaRevisao(f.em,f.hist);if(p){add(id,f.t,f.m,p,false);let n=(f.hist||[]).filter(h=>h.r==='acertei').length;for(let k=n+1;k<3;k++){p=soma(p<hoje?hoje:p,ESC[k]);add(id,f.t,f.m,p,true)}}}
  L.forEach(d=>d.tarefas.forEach(t=>{if((t.tipo==='conteudo'||t.tipo==='obra')&&!feitos[t.id]&&d.data>=hoje){let p=d.data;ESC.forEach(k=>{p=soma(d.data,k);add(t.id,t.t,t.m||'Obras',p,true)})}}));
  fila.sort((a,b)=>a.data<b.data?-1:a.data>b.data?1:0);
  const alvo=L.filter(d=>d.data>=hoje);let i=0,esp=[];
  for(const d of alvo){while(i<fila.length&&fila[i].data<=d.data)esp.push(fila[i++]);if(d.data>corte||d.tarefas.some(t=>t.tipo==='prova'))continue;
    const vis=new Set();const fica=[];for(const r of esp){if(d.revisoes.length<lim&&!vis.has(r.id)){d.revisoes.push(r);vis.add(r.id)}else fica.push(r)}esp=fica}
  plano.sobra=esp.length;
}

/* menor carga diária em que nada fica de fora (máximo recomendado: 2 ciclos) */
const cargaIdeal=o=>gerarPlano({...o,ciclos:1}).fora.length?2:1;
/* ---------- tela e gravação (Supabase) ---------- */
let X,sb,S,P=null,C=1,L=null,F={},CFG=null,ERRO='',MSG='',ABA='hoje',RAS={},OCUP=false,AJ=false;
const UN=Object.fromEntries(PLANO_UNIDADES.map(u=>[u.id,u])),E=s=>X.esc(s);
const SEM=['Dom','Seg','Ter','Qua','Qui','Sex','Sáb'],DIA=['domingo','segunda','terça','quarta','quinta','sexta','sábado'],MES=['Janeiro','Fevereiro','Março','Abril','Maio','Junho','Julho','Agosto','Setembro','Outubro','Novembro','Dezembro'];
const dm=s=>s.slice(8)+'/'+s.slice(5,7),dma=s=>dm(s)+'/'+s.slice(0,4),mx=(a,b)=>a>b?a:b,TEMPO=['','1h30','3h','4h30'];
const hojeL=()=>{const n=new Date();return`${n.getFullYear()}-${String(n.getMonth()+1).padStart(2,'0')}-${String(n.getDate()).padStart(2,'0')}`};
const titulo=t=>t.replace(/^Como .*? \+ /,'');
const vale=()=>S.perfil&&(S.perfil.etapa==='PAS 1'||S.perfil.papel==='professor');
const provaDe=(cfg,h)=>cfg&&cfg.prova>h?cfg.prova:provaPrevista(h);
const jaDe=f=>{const o=new Set();for(const k in f){o.add(k);(f[k].obras||[]).forEach(x=>o.add(x))}return[...o]};
const mapa=l=>Object.fromEntries((l||[]).map(k=>[k,true]));
const opc=l=>({base:l.base,prova:l.prova,folgas:[l.folga],feitos:mapa(l.ja)});
const monta1=l=>{const c=l.ciclos||cargaIdeal(opc(l));return{c,p:gerarPlano({...opc(l),ciclos:c})}};
const linhas=(fs,rs)=>{const o={};(fs||[]).forEach(f=>o[f.item_id]={em:f.feito_em,t:f.titulo,m:f.materia,tipo:f.tipo,rev:f.tipo==='conteudo'||f.tipo==='obra',obras:f.obras||[],f:f.pergunta,itens:f.itens,acertos:f.acertos,hist:[]});(rs||[]).forEach(r=>o[r.item_id]?.hist.push({data:r.feito_em,r:r.resultado}));return o};
const atraso=(l,f,h)=>monta1(l).p.dias.filter(d=>d.data<h).flatMap(d=>d.tarefas).filter(t=>!f[t.id]).length;
function monta(){const m=monta1(L);C=m.c;P=m.p;porRevisoes(P,F,hojeL(),C)}

async function tudo(tab,cols,uid){const o=[];for(let i=0;;i+=1000){let q=sb.from(tab).select(cols).order(tab==='plano_revisoes'?'id':'criado_em').order(tab==='plano_revisoes'?'user_id':'item_id').range(i,i+999);if(uid)q=q.eq('user_id',uid);const{data,error}=await q;if(error)throw error;o.push(...data);if(data.length<1000)return o}}
const CF='user_id,item_id,feito_em,tipo,materia,titulo,obras,pergunta,itens,acertos,duvida,motivos,criado_em',CR='user_id,item_id,feito_em,resultado';

async function carregar(){ERRO='';const uid=S.user.id;if(!vale()){P=null;L=null;return}
  try{const[c,a,f,r]=await Promise.all([sb.from('plano_config').select('*').eq('etapa','PAS 1').maybeSingle(),sb.from('plano_aluno').select('*').eq('user_id',uid).maybeSingle(),tudo('plano_feitos',CF,uid),tudo('plano_revisoes',CR,uid)]);
    if(c.error)throw c.error;if(a.error)throw a.error;if(S.user?.id!==uid)return;
    CFG=c.data;L=a.data;F=linhas(f,r);const h=hojeL(),pv=provaDe(CFG,h);
    if(!L){const d=mx(h,(S.perfil.criado_em||h).slice(0,10));const n=await sb.from('plano_aluno').insert({user_id:uid,compra:h,base:d,prova:pv}).select().single();if(n.error)throw n.error;L=n.data;if(L.compra>L.base)await recalcula('')}
    else if(L.prova!==pv){const ant=L.prova;L.prova=pv;await recalcula(ant<=h?'Novo plano montado para a próxima prova.':`A data da prova mudou para ${dma(pv)} e o plano foi recalculado.`)}
    else if(L.compra>L.base)await recalcula('Plano recalculado a partir da data da sua compra.');
    await confere()}
  catch(e){console.warn(e);ERRO='Não foi possível carregar o seu plano. Confira a internet e tente de novo.'}}

/* novo ponto de partida: hoje, ou amanhã se já houve tarefa concluída hoje */
async function recalcula(msg,mud){const h=hojeL(),fh=Object.values(F).some(f=>f.em===h),n={ciclos:L.ciclos,folga:L.folga,prova:L.prova,...mud,ja:jaDe(F),base:mx(L.compra,fh?soma(h,1):h)};
  const{data,error}=await sb.from('plano_aluno').update(n).eq('user_id',L.user_id).select().single();if(error)throw error;L=data;if(msg)MSG=msg;monta()}
async function confere(){monta();const h=hojeL();if(h>=L.prova)return;const at=atraso(L,F,h);
  if(at)await recalcula(`Plano recalculado. ${at===1?'Uma tarefa atrasada voltou':at+' tarefas atrasadas voltaram'} para a fila e tudo foi redistribuído a partir de hoje.`)}

const NT={obra:'Obras do PAS',redacao:'Redação',parcial:'Simulado parcial',recuperacao:'Respiro',treino:'Treino',simulado:'Simulado',quadro:'Revisão',revobras:'Revisão das obras',prova:'Prova completa',correcao:'Correção',reforco:'Reforço',vespera:'Véspera'};
const rot=t=>t.tipo==='conteudo'?t.m:NT[t.tipo]+(t.m?' · '+t.m:'');
const exige=t=>t.tipo==='conteudo'||t.tipo==='obra';
const LIV=Object.fromEntries(PLANO_UNIDADES.map(u=>[u.m,u.b]));

/* últimas questões do PAS 1 que o aluno errou e ainda não acertou depois */
function erradas(n){const v=new Set(),o=[];for(const a of S.minhas){if(v.has(a.questao))continue;v.add(a.questao);const m=/^pas1-(\d{4})-(\d+)$/.exec(a.questao);if(m&&!a.acertou)o.push([+m[1],+m[2]]);if(o.length>=n)break}return o}
/* questões da tarefa: prefere as que o aluno ainda não fez e alterna as matérias de verdade */
const qid=([y,n])=>`pas1-${y}-${String(n).padStart(3,'0')}`;
function lista(t){const seen=new Set(S.minhas.map(a=>a.questao)),usa=new Set();
  const pega=(ids,n)=>{const l=[...ids.filter(x=>!seen.has(qid(x))),...ids.filter(x=>seen.has(qid(x)))].filter(x=>!usa.has(qid(x))).slice(0,n);l.forEach(x=>usa.add(qid(x)));return l};
  /* REGRA: só cai o que o aluno já estudou. lido = capítulo concluído no plano */
  const lido=id=>!!F[id],qsDe=m=>PLANO_UNIDADES.filter(u=>u.m===m&&lido(u.id)).flatMap(u=>u.q);
  let g=[];if(t.tipo==='conteudo'){const pr=pega(UN[t.id].q,t.o?14:8),mx2=(t.mix||[]).filter(x=>lido(x.id)),n=mx2.length,q=n?Math.max(2,Math.min(4,Math.ceil((12-pr.length)/n))):0;g=[pr,...mx2.map(x=>pega(UN[x.id].q,q))]}
  else if(t.tipo==='obra')g=[...new Set(t.l.filter(o=>lido(o.cap.id)||!X.vinfo(+o.id.slice(5)).tem).map(o=>o.cap.id))].map((id,i,a)=>pega(UN[id].q,Math.ceil(12/a.length)));
  else if(t.tipo==='recuperacao'||t.tipo==='correcao'){g=[erradas(12)];if(!g[0].length)return lista({...t,tipo:'treino'})}
  else if(t.tipo==='quadro')g=[pega(qsDe(t.m),12)];
  else if(t.tipo==='revobras'){const us=[...new Set(PLANO_OBRAS.filter(o=>t.l.includes(o.t)).map(o=>o.l))].filter(lido);g=us.map(u=>pega(UN[u].q,Math.ceil(12/us.length)))}
  else if(['parcial','treino','reforco'].includes(t.tipo)){let ms=Object.keys(ITENS).filter(m=>qsDe(m).length);if(t.tipo!=='parcial'){const e={};S.minhas.forEach(a=>{const b=e[a.disciplina]??={n:0,k:0};b.n++;b.k+=a.acertou?1:0});const w=ms.filter(m=>e[m]?.n>=5).sort((a,b)=>e[a].k/e[a].n-e[b].k/e[b].n).slice(0,3);if(w.length)ms=w}
    const n=Math.ceil((t.tipo==='parcial'?30:20)/Math.max(1,ms.length));const s=[...t.id].reduce((a,c)=>(a*31+c.charCodeAt(0))%9973,7);g=ms.map(m=>{const l=qsDe(m);return pega(l.map((x,i)=>l[(i*7+s)%l.length]),n)})}
  /* o grupo principal ocupa a lista e os outros entram espalhados no meio dele */
  const o=[];g.forEach(l=>l.forEach((x,i)=>o.push([(i+.5)/l.length,x])));return o.sort((a,b)=>a[0]-b[0]).map(x=>x[1]).slice(0,30)}
/* a lista do dia fica guardada para não mudar enquanto o aluno responde */
const listaDia=t=>{const k='plq2_'+S.user.id.slice(0,8)+'_'+t.id,g=X.store.get(k,null);let l=g&&g.d===hojeL()?g.l:null;if(!l){l=lista(t);if(l.length)X.store.set(k,{d:hojeL(),l})}t.qs=l.map(qid);return l};

/* ---------- estudo guiado: um bloco, um passo por tela ----------
   EST = id da tarefa aberta. O andamento fica guardado no aparelho (plest), para continuar de onde parou. */
let EST=null;
const SETA='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg>';
const MOT={conteudo:'Não sabia o conteúdo',leitura:'Li rápido demais',conta:'Errei a conta',chute:'Chutei'};
const achaT=id=>P?.dias.flatMap(d=>d.tarefas).find(t=>t.id===id);
let ES=null;const estes=()=>{if(!ES||ES.u!==S.user.id){const g=X.store.get('plest',null);ES=g&&g.u===S.user.id?g:{u:S.user.id,b:{}}}return ES.b};
const guarda=()=>X.store.set('plest',ES);
const est=(id=EST)=>estes()[id]??={i:-1,feito:{},res:{},mot:{},txt:'',duv:'',chk:{}};
const revHoje=()=>{const d=P.dias.find(x=>x.data===hojeL());return (d?.revisoes||[]).filter(r=>!r.prev)};

const TEMAS=['Como as redes sociais mudam a forma de os jovens formarem opinião','Por que preservar o Cerrado é um problema de todos os brasileiros','O preconceito linguístico e a exclusão no Brasil','A desinformação e o papel da escola na defesa da ciência','O direito dos povos indígenas ao território','A arte popular como patrimônio cultural do país','Os desafios para garantir água de qualidade nas cidades','O racismo no cotidiano brasileiro e as formas de enfrentá-lo','A inclusão das pessoas surdas na sociedade','A importância da memória para a identidade de um povo','Os limites entre liberdade de expressão e discurso de ódio','O consumo excessivo entre os jovens e a busca por felicidade','O impacto das mudanças climáticas na vida dos mais pobres','A intolerância religiosa no Brasil atual','O valor do trabalho de quem constrói as cidades','A violência contra a mulher e o papel da educação','O acesso à cultura nas periferias','O uso da inteligência artificial nos estudos','A devolução de peças culturais aos povos de origem','A saúde mental dos adolescentes na era digital','O garimpo ilegal e a crise de saúde na Amazônia','A participação dos jovens na democracia','A corrupção como problema ético e coletivo','O papel da música na luta por direitos'];

/* lista de passos de cada tipo de bloco */
function passos(t){const g=est(t.id),p=[],R1=()=>g.rev&&p.push({k:'rev',n:'Lembrar',min:10}),Q=m=>listaDia(t).length&&p.push({k:'quest',n:'Questões',min:Math.min(m,Math.max(5,Math.round(t.qs.length*2/5)*5))},{k:'erros',n:'Entender os erros',min:10});
  R1();
  if(t.tipo==='conteudo'){const u=UN[t.id];p.push({k:'ler',n:'Ler',min:t.o?10:25,b:u.b,c:[...new Set(u.c)]});if(!t.o)p.push({k:'pausa',n:'Pausa',min:5});Q(t.o?40:25);p.push({k:'ensina',n:'Ensinar',min:10,q:t.f})}
  else if(t.tipo==='obra'){t.l.forEach((o,i)=>{const v=X.vinfo(+o.id.slice(5));p.push(v.tem?{k:'video',n:'Assistir',min:15,o}:{k:'ler',n:'Ler',min:15,b:UN[o.cap.id].b,c:[...new Set(UN[o.cap.id].c)],o})});p.push({k:'pausa',n:'Pausa',min:5});Q(25);p.push({k:'ensina',n:'Ensinar',min:10,q:t.l.length>1?`Escolha uma: ${t.l.map(o=>o.t).join(' ou ')}. Quem fez, em que época e por que essa obra importa?`:`${t.l[0].t}: quem fez, em que época e por que essa obra importa?`})}
  else if(t.tipo==='redacao'){const s=[...t.id].reduce((a,c)=>(a*31+c.charCodeAt(0))%9973,7);p.push({k:'texto',n:'Planejar',min:15,h:'Planeje antes de escrever',tema:TEMAS[s%TEMAS.length],l:['Escreva em uma frase o que você pensa sobre o tema','Escolha dois motivos que provam isso','Pense em um exemplo ou uma obra do PAS para cada motivo']},{k:'texto',n:'Escrever',min:45,h:'Agora escreva, à mão',tema:TEMAS[s%TEMAS.length],l:['1º parágrafo: apresente o tema e a sua opinião','2º parágrafo: primeiro motivo, com exemplo','3º parágrafo: segundo motivo, com exemplo','4º parágrafo: conclua retomando a sua opinião','Pare em 30 linhas']},{k:'texto',n:'Revisar',min:15,h:'Leia em voz alta e corrija',l:['Toda frase tem começo, meio e ponto final','Os verbos combinam com o sujeito','Conferi vírgulas, acentos e crase','Usei palavras de ligação, como "além disso" e "portanto"','Tirei uma foto para mostrar ao professor']})}
  else if(t.tipo==='parcial')Q(55);
  else if(t.tipo==='treino'||t.tipo==='recuperacao')Q(45);
  else if(t.tipo==='simulado')p.push({k:'ler',n:'Simulado',min:45,b:LIV[t.m],c:['Simulado final comentado'],h:'Faça o simulado da apostila',s:'Anote C ou E no caderno. Só depois olhe o gabarito, que vem no fim.',a:'Abrir o simulado'});
  else if(t.tipo==='quadro'){p.push({k:'ler',n:'Quadro',min:20,b:LIV[t.m],c:[{Artes:'Quadro-resumo das obras',Literatura:'Quadro-resumo das obras',Filosofia:'Quadro-resumo: filósofos e obras',Sociologia:'Quadro-resumo: autores, obras e pares'}[t.m]],h:'Revise o quadro-resumo',s:'Leia uma linha, feche os olhos e repita. Depois passe para a próxima.',a:'Abrir o quadro'});Q(30)}
  else if(t.tipo==='revobras'){p.push({k:'flash',n:'Cartões',min:40,l:PLANO_OBRAS.filter(o=>t.l.includes(o.t))});Q(25)}
  else if(t.tipo==='prova')p.push({k:'texto',n:'Prova',min:300,h:`Faça a prova de ${t.id.slice(-4)}, como no dia`,l:['Separe água, lápis e silêncio','Faça a prova no Simulado do app','Escreva uma redação de até 30 linhas','Cansou? Divida em duas partes no mesmo dia'],ir:['simulado','Ir para o Simulado']});
  else if(t.tipo==='correcao')Q(50);
  else if(t.tipo==='reforco'){const w=Object.entries(F).filter(([k,f])=>UN[k]&&f.itens>=3).sort((a,b)=>a[1].acertos/a[1].itens-b[1].acertos/b[1].itens)[0];if(w){const u=UN[w[0]];p.push({k:'ler',n:'Reler',min:20,b:u.b,c:[...new Set(u.c)],s:`Foi em ${u.m} que você mais errou: ${titulo(u.t)}.`})}Q(35)}
  else p.push({k:'texto',n:'Revisão leve',min:30,h:'Hoje é só relembrar',l:['Passe os olhos nos quadros-resumo de Artes e Literatura','Nada de conteúdo novo'],ir:['biblioteca','Abrir as apostilas']},{k:'texto',n:'Mochila',min:10,h:'Deixe tudo pronto para amanhã',l:['Documento com foto','Caneta preta de tubo transparente','Endereço do local de prova e como chegar','Água e lanche','Dormir cedo']});
  p.push({k:'fim',n:'Concluir',min:5});return p}
const total=t=>passos({...t}).reduce((s,p)=>s+p.min,0);
const tmp=m=>m>=60?`${Math.floor(m/60)}h${m%60?String(m%60).padStart(2,'0'):''}`:m+' min';

/* cartão do dia: uma decisão só, começar */
function cartao(t){const f=F[t.id];if(f)return `<article class="card pl-c"><div><div class="lbl pl-y">${E(rot(t))}</div><h2>${E(t.t)}</h2></div><div class="row" style="justify-content:space-between;flex-wrap:wrap"><p style="margin:0"><b class="pl-y">Concluído.</b> ${f.itens?`${f.acertos} acertos em ${f.itens} questões.`:''}</p>${f.hist.length?'':`<button class="pill flat" data-pl="desfaz" data-t="${E(t.id)}">Desfazer</button>`}</div></article>`;
  const g=estes()[t.id],i=g?.i??-1;if(!g||i<0)est(t.id).rev=revHoje().length>0;const ps=passos(t);
  return `<article class="card pl-c"><div><div class="lbl pl-y">${E(rot(t))}</div><h2>${E(t.t)}</h2></div><div class="pl-tr">${ps.map((p,k)=>`<span class="${k<i?'ok':k===i?'at':''}">${E(p.n)}</span>`).join('')}</div><button class="pill yel pl-go" data-pl="bloco" data-t="${E(t.id)}">${i>=0?`Continuar: ${E(ps[Math.min(i,ps.length-1)].n.toLowerCase())}`:`Começar · ${tmp(total(t))}`}</button></article>`}

const cartaoRev=(r,k,rest)=>{const f=F[r.id],c='plr-'+r.id,ok=RAS.conf?.[r.id];return `<div class="card pl-c"><div><div class="lbl pl-y">${E(f.m)}${rest>1?` · faltam ${rest}`:''}</div><h2 class="pl-qq">${E(f.f||f.t)}</h2></div>
${ok?`<div class="pl-re">${E(RAS.rev?.[c])}</div><button class="pill lin" data-pl="confere" data-t="${E(r.id)}">Abrir a apostila e conferir</button><b>Como foi?</b><div class="pl-b">${[['acertei','Acertei'],['dificil','Mais ou menos'],['errei','Errei']].map(([v,n])=>`<button class="pill" data-pl="rev" data-t="${E(r.id)}" data-v="${v}">${n}</button>`).join('')}</div>`:
`<textarea class="pl-t" maxlength="6000" id="${E(c)}" aria-label="Sua resposta" placeholder="Escreva o que você lembra. Não precisa estar perfeito.">${E(RAS.rev?.[c])}</textarea><div class="msg" id="${E(c)}-m" role="alert"></div><button class="pill yel pl-go" data-pl="mostra" data-t="${E(r.id)}">Já respondi</button><button class="pill flat" data-pl="branco" data-t="${E(r.id)}">Não lembro nada</button>`}</div>`};
function revs(){const l=revHoje();return l.length?`<h2 class="sec" style="margin-bottom:0">Revisão de hoje</h2>`+cartaoRev(l[0],0,l.length):''}

/* relógio: conta a partir da entrada no passo e continua na apostila e no vídeo */
const relogio=()=>{const g=EST&&estes()[EST];if(!g||g.i<0||!g.t0)return null;const p=passos(achaT(EST)||{id:EST})[g.i];if(!p)return null;return{s:Math.round(p.min*60-(Date.now()-g.t0)/1000),tot:p.min*60}};
const mmss=s=>{const a=Math.abs(s),h=Math.floor(a/3600);return(h?h+':'+String(Math.floor(a/60)%60).padStart(2,'0'):Math.floor(a/60))+':'+String(a%60).padStart(2,'0')};
const relH=()=>`<span class="pl-clk" role="timer" aria-label="Tempo deste passo"></span>`;
let TQ=null;function bate(){const r=EST&&relogio(),el=document.querySelectorAll('.pl-clk');if(!r){el.forEach(e=>e.textContent='');return}
  const z=r.s<=0;el.forEach(e=>{e.textContent=z?'Tempo!':mmss(r.s);e.classList.toggle('z',z)});const m=document.getElementById('pl-tz');if(m)m.hidden=!z}

function estudo(t){const g=est(),ps=passos(t);if(g.i>=ps.length)g.i=ps.length-1;const d=P.dias.find(x=>x.tarefas.includes(t)),h=hojeL();
  if(g.i<0)return `<div class="pl-f1"><button class="pill" data-pl="sai">Voltar</button></div><div class="pl-in"><div class="lbl pl-y">${E(rot(t))}</div><h1>${E(t.t)}</h1><p>São ${ps.length} passos curtos, ${tmp(total(t))} no total. O app mostra o que fazer em cada um: é só seguir.</p>${d&&d.data>h?`<p class="pl-y">Este bloco está marcado para ${dm(d.data)}. Fazendo hoje, você adianta.</p>`:''}
<ol class="pl-li">${ps.map(p=>`<li><span>${E(p.n)}</span><em>${tmp(p.min)}</em></li>`).join('')}</ol><button class="pill yel pl-go" data-pl="vai">Começar agora</button><p class="small mut">Deixe o celular no silencioso. Se precisar sair, você continua de onde parou.</p></div>`;
  const p=ps[g.i],cab=`<div class="pl-f1"><button class="pill" data-pl="sai">Sair</button><div class="pl-pg" role="img" aria-label="Passo ${g.i+1} de ${ps.length}">${ps.map((_,k)=>`<i class="${k<g.i?'ok':k===g.i?'at':''}"></i>`).join('')}</div>${relH()}</div>`;
  const tit=(h1,s)=>`<div class="lbl pl-y">Passo ${g.i+1} de ${ps.length} · ${E(p.n)}</div><h1>${h1}</h1>${s?`<p>${s}</p>`:''}`,prox=(n,off)=>`<button class="pill ${off?'':'yel'} pl-go" data-pl="prox">${n||'Próximo passo'}</button>`,tz=`<p class="pl-tz" id="pl-tz" hidden>O tempo deste passo acabou. Termine o que está fazendo e siga.</p>`;
  let c='';
  if(p.k==='rev'){const l=revHoje();c=l.length?tit('Responda de cabeça','Sem olhar a apostila. Tentar lembrar é o que faz a memória fixar.')+cartaoRev(l[0],0,l.length):tit('Memória em dia','Você respondeu às revisões de hoje.')+prox()}
  else if(p.k==='ler'){const ok=g.feito[g.i],mult=p.c.length>1;c=tit(p.h||(p.o?E(p.o.t):mult?'Leia estes capítulos':'Leia este capítulo'),p.s?E(p.s):p.o?'A aula desta obra ainda vai entrar no app. Por enquanto, leia o capítulo que explica o contexto dela.':'O app abre só o que você precisa ler agora. Não copie tudo: anote só o que você não sabia.')+(p.h?'':`<ol class="pl-li">${p.c.map(x=>`<li><span>${E(x)}</span></li>`).join('')}</ol>`)+
    `<button class="pill ${ok?'lin':'yel'} pl-go" data-pl="ler">${ok?'Abrir de novo':g.pos?.[g.i]?'Continuar a leitura':p.a||'Começar a ler'}</button>`+(ok?prox('Já li. Próximo passo'):'')}
  else if(p.k==='video'){const v=X.vinfo(+p.o.id.slice(5)),liv=t.l.length>2;c=tit(E(p.o.t),`${E(p.o.a)}. ${v.ok?'Você já assistiu a esta aula inteira.':'Assista até o fim. Se precisar parar, o vídeo volta do mesmo ponto.'}`)+`<button class="pill ${v.ok?'lin':'yel'} pl-go" data-pl="video" data-v="${p.o.id.slice(5)}">${v.ok?'Assistir de novo':v.pct?'Continuar a aula':'Assistir à aula'}</button>`+(v.ok?prox():liv?prox('Continuar sem terminar',1):'')}
  else if(p.k==='pausa')c=tit('Levante e respire','Beba água, estique o corpo, olhe para longe. Melhor sem abrir as redes: 5 minutos viram 50.')+prox('Voltei. Próximo passo');
  else if(p.k==='quest'){const ids=listaDia(t),q=X.questao(t.id,ids,titulo(t.t),g.res);if(q.espera)c=tit('Hora de treinar')+q.espera;else{g.res={...g.res,...q.res};guarda();const n=Object.keys(g.res).length,ac=Object.values(g.res).filter(Boolean).length;
    c=q.fim?tit(ac>=n*.7?'Mandou bem!':'Treino feito!',`Você acertou ${ac} de ${n}. ${n-ac?'Agora vamos entender os erros: é aí que você aprende.':'Nenhum erro.'}`)+prox()
     :`<div class="lbl pl-y">Passo ${g.i+1} de ${ps.length} · Questão ${Math.min(n+(/data-act="next"/.test(q.html)?0:1),q.tot)} de ${q.tot}</div>${q.html}${n>=q.tot*.6?`<button class="pill flat" data-pl="prox" style="width:100%">Parar por aqui e ver os erros</button>`:''}`}}
  else if(p.k==='erros'){const er=Object.keys(g.res).filter(k=>g.res[k]===false),k=er.find(x=>!g.mot[x]);
    if(!er.length)c=tit('Nenhum erro para revisar','Siga para o próximo passo.')+prox();
    else if(!k)c=tit('Erros entendidos','Eles voltam nos seus dias de respiro, para você acertar.')+prox();
    else{const q=X.verQ(k);c=tit(`Por que você errou esta? <small>${er.indexOf(k)+1} de ${er.length}</small>`,'Leia de novo com a resposta certa na mão e toque no motivo.')+(q?`<div class="card">${q.h}</div><p class="pl-ce">Resposta certa: <b>${E(q.g)}</b></p>`:'')+`<div class="pl-b">${Object.entries(MOT).map(([m,n])=>`<button class="pill" data-pl="motivo" data-t="${E(k)}" data-v="${m}">${n}</button>`).join('')}</div>`}}
  else if(p.k==='ensina')c=tit(E(p.q),'Escreva como se fosse mandar um áudio para um amigo que faltou à aula.')+`<div class="pl-b">${['É quando ','Por exemplo, ','Isso importa porque '].map(x=>`<button class="pill lin" data-pl="ajuda" data-v="${x}">${x.trim().replace(',','')}…</button>`).join('')}</div><textarea class="pl-t" id="pl-txt" maxlength="6000" aria-label="Sua explicação" style="min-height:150px">${E(g.txt)}</textarea><div class="msg" id="pl-m" role="alert"></div>`+prox();
  else if(p.k==='texto')c=tit(p.h)+(p.tema?`<div class="card yel"><div class="lbl">Tema</div><b style="font-size:19px;line-height:1.35">${E(p.tema)}</b></div>`:'')+`<div class="pl-ch">${p.l.map((x,j)=>{const on=g.chk[g.i+'-'+j];return `<button data-pl="marca" data-v="${g.i}-${j}" aria-pressed="${!!on}" class="${on?'on':''}"><i></i><span>${E(x)}</span></button>`}).join('')}</div>`+(p.ir?`<button class="pill lin pl-go" data-pl="irr" data-v="${p.ir[0]}">${p.ir[1]}</button>`:'')+prox();
  else if(p.k==='flash'){const j=g.fl||0,o=p.l[j];c=!o?tit('Cartões completos',`Você passou por ${p.l.length} obras.`)+prox():tit(E(o.t),'Diga em voz alta: quem fez, em que época e uma característica.')+`<div class="lbl mut">Obra ${j+1} de ${p.l.length}</div>`+(g.vira?`<div class="card yel pl-c"><b style="font-size:20px">${E(o.a)}</b><span class="small">${E(o.k)}. Contexto: ${E(UN[o.l].m)}, ${E(titulo(UN[o.l].t))}</span></div><button class="pill yel pl-go" data-pl="fprox">Próxima obra</button><button class="pill flat" data-pl="fler" data-v="${o.l}">Não lembrei: abrir o capítulo</button>`:`<button class="pill yel pl-go" data-pl="vira">Ver a resposta</button>`)}
  else{const n=Object.keys(g.res).length,ac=Object.values(g.res).filter(Boolean).length;c=tit('Bloco terminado',n?`Você acertou ${ac} de ${n} questões. ${exige(t)?'Para não esquecer, este assunto volta amanhã, em 7 dias e em 30 dias.':''}`:exige(t)?'Este assunto volta amanhã, em 7 dias e em 30 dias, para você não esquecer.':'Só falta salvar.')+`<label class="field"><span>Ficou alguma dúvida? Mande para o professor (opcional)</span><textarea class="pl-t" id="pl-duv" maxlength="1000">${E(g.duv)}</textarea></label><div class="msg" id="pl-m" role="alert"></div><button class="pill yel pl-go" data-pl="conclui">Salvar e concluir</button>`}
  return cab+`<div class="pl-in">${c}${tz}</div>`+(g.i?`<button class="pill flat" data-pl="ant" style="width:100%;margin-top:14px">Voltar um passo</button>`:'')}

function depois(){const foco=!!EST&&!!P&&(S.route==='plano'||(S.route==='aulas'&&!!S.aulaOpen));document.body.classList.toggle('pl-foco',foco);document.body.classList.toggle('pl-aula',foco&&S.route==='aulas');
  if(foco&&S.route==='aulas')X.app.insertAdjacentHTML('afterbegin',`<div class="pl-f1"><button class="pill yel" data-pl="volta">Voltar ao bloco</button><span style="flex:1"></span>${relH()}</div>`);
  clearInterval(TQ);TQ=null;if(foco){bate();TQ=setInterval(bate,1000)}}
const passo=i=>{const g=est();g.i=i;g.t0=Date.now();guarda();X.render();scrollTo(0,0)};
function leitura(b,c,i,rotulo,cont){const g=est();window.MPLivros.abrir('pas1-'+b,null,{so:c,rot:rotulo,pos:i==null?0:g.pos?.[i]||0,em:n=>{if(i!=null){(g.pos??={})[i]=n;guarda()}},fim:cont||(()=>{})});bate()}
/* devolve true se o toque era do estudo guiado */
async function acaoEstudo(k,v,id,b){const go=()=>{X.render();return true};
  if(k==='bloco'){const t=achaT(id);if(!t)return true;EST=id;const g=est(id);if(g.i<0)g.rev=revHoje().length>0;else if(passos(t)[g.i]?.k!=='fim')g.t0=Date.now();guarda();if(S.route!=='plano')location.hash='plano';X.render();scrollTo(0,0);return true}
  if(k==='sai'){EST=null;go();scrollTo(0,0);return true}
  if(k==='volta'){location.hash='plano';return true}
  if(k==='mostra'||k==='branco'){const c='plr-'+id;if(k==='branco')(RAS.rev??={})[c]='Não lembrei desta vez.';if((RAS.rev?.[c]||'').trim().length<10){const m=document.getElementById(c+'-m');m.textContent='Escreva pelo menos uma frase, mesmo sem ter certeza.';m.style.color='#FF9AA8';return true}(RAS.conf??={})[id]=1;return go()}
  if(k==='confere'){const u=UN[id]||UN[(PLANO_OBRAS.find(o=>o.id===(F[id]?.obras||[])[0])||{}).l];if(u)window.MPLivros.abrir('pas1-'+u.b,null,{so:[...new Set(u.c)],rot:'Conferi'});return true}
  if(!EST)return false;const t=achaT(EST),g=est();if(!t)return false;const ps=passos(t),p=ps[g.i];
  if(k==='vai'){passo(0);return true}
  if(k==='ant'){passo(Math.max(0,g.i-1));return true}
  if(k==='prox'){if(p.k==='ensina'&&g.txt.trim().length<20){const m=document.getElementById('pl-m');m.textContent='Escreva mais um pouquinho: uma frase completa já vale.';m.style.color='#FF9AA8';document.getElementById('pl-txt').focus();return true}passo(Math.min(ps.length-1,g.i+1));return true}
  if(k==='ler'){const i=g.i;leitura(p.b,p.c,i,t.tipo==='simulado'?'Terminei o simulado':'Terminei de ler',()=>{g.feito[i]=1;if(g.pos)g.pos[i]=0;passo(i+1)});return true}
  if(k==='video'){X.obra(+v);return true}
  if(k==='motivo'){g.mot[id]=v;guarda();go();scrollTo(0,0);return true}
  if(k==='ajuda'){const e=document.getElementById('pl-txt');e.value=(e.value&&!/\s$/.test(e.value)?e.value+' ':e.value)+v;g.txt=e.value;guarda();e.focus();return true}
  if(k==='marca'){g.chk[v]=!g.chk[v];guarda();return go()}
  if(k==='irr'){location.hash=v;return true}
  if(k==='vira'){g.vira=1;guarda();return go()}if(k==='fprox'){g.fl=(g.fl||0)+1;g.vira=0;guarda();return go()}
  if(k==='fler'){const u=UN[v];leitura(u.b,[...new Set(u.c)],null,'Voltar aos cartões');return true}
  return false}
async function conclui(){const t=achaT(EST),g=est(),m=document.getElementById('pl-m'),bad=s=>{if(m){m.textContent=s;m.style.color='#FF9AA8'}};if(!t)return;
  if(exige(t)&&g.txt.trim().length<20)return bad('Falta o passo de ensinar. Volte um passo e escreva uma frase.');
  if(t.tipo==='obra'&&t.l.length<=2){const fa=t.l.filter(o=>X.falta(+o.id.slice(5)));if(fa.length)return bad(`Falta assistir até o fim: ${fa.map(o=>o.t).join(' e ')}.`)}
  const n=Object.keys(g.res).length,mot={};Object.values(g.mot).forEach(x=>mot[x]=(mot[x]||0)+1);
  const row={user_id:S.user.id,item_id:t.id,feito_em:hojeL(),tipo:t.tipo,materia:rot(t).slice(0,80),titulo:t.t.slice(0,400),obras:t.tipo==='obra'?t.l.map(o=>o.id):[],pergunta:(t.f||(t.tipo==='obra'?`Diga autor, época, linguagem e contexto de: ${t.t}.`:'')).slice(0,600),itens:n,acertos:Object.values(g.res).filter(Boolean).length,explicacao:g.txt.trim(),duvida:(g.duv||'').trim(),motivos:mot};
  const{error}=await sb.from('plano_feitos').insert(row);if(error&&error.code!=='23505')return bad('Não salvou. Confira a internet e toque de novo.');
  if(error)await carregar();else{F={...F,...linhas([row],[])};monta()}
  delete estes()[EST];guarda();EST=null;ABA='hoje';X.toast('Bloco concluído. Parabéns!');X.render();scrollTo(0,0)}

const linha=d=>`<div class="pl-d ln0"><time>${SEM[dsem(d.data)]}<br>${dm(d.data)}</time><div>${d.tarefas.map(t=>F[t.id]?`<div class="pl-lk mut"><span><span class="lbl pl-y">${E(rot(t))}</span><br>${E(t.t)} (concluído)</span></div>`:`<button class="pl-lk" data-pl="bloco" data-t="${E(t.id)}"><span><span class="lbl pl-y">${E(rot(t))}</span><br>${E(t.t)}</span><i aria-hidden="true">${SETA}</i></button>`).join('')}${d.revisoes.length?`<div class="small mut">${d.revisoes.length===1?'1 revisão':d.revisoes.length+' revisões'}</div>`:''}</div></div>`;

function corpo(){const h=hojeL(),d=P.dias.find(x=>x.data===h),fh=Object.entries(F).filter(([k,f])=>f.em===h&&!(d?.tarefas||[]).some(t=>t.id===k)).map(x=>x[1]);
if(ABA==='hoje'){const meio=P.dias.flatMap(x=>x===d?[]:x.tarefas).filter(t=>!F[t.id]&&estes()[t.id]?.i>=0).map(cartao).join(''),feitas=fh.length?`<div class="card pl-c"><h2>Concluído hoje</h2>${fh.map(f=>`<div><span class="lbl pl-y">${E(f.m)}</span><br>${E(f.t)}</div>`).join('')}</div>`:'';
  if(d)return meio+(d.tarefas.some(t=>!F[t.id])?'':revs(d))+d.tarefas.map(cartao).join('')+feitas;
  const px=P.dias.find(x=>x.data>h);return meio+feitas+`<div class="card pl-c"><h2>${h<L.compra?'Seu plano ainda vai começar':fh.length?'Por hoje é só':'Hoje é folga'}</h2><p style="margin:0">${fh.length?'O que você concluiu já está registrado.':h<L.compra?'':'Descansar também faz parte do plano.'}${px?` O próximo dia de estudo é ${DIA[dsem(px.data)]}, ${dm(px.data)}.`:''}</p></div>`+(px?`<div class="card">${linha(px)}</div>`:'')}
if(ABA==='semana'){const l=P.dias.filter(x=>x.data>=h&&x.data<soma(h,7));return `<div class="card stack">${l.map(linha).join('')||'<p>Nenhum dia de estudo nesta semana.</p>'}</div>`}
const g={};P.dias.forEach(x=>(g[x.data.slice(0,7)]=g[x.data.slice(0,7)]||[]).push(x));
return Object.entries(g).map(([k,l],i)=>`<details class="card pl-m" ${i?'':'open'}><summary><b>${MES[+k.slice(5)-1]} de ${k.slice(0,4)}</b><span class="small mut">${l.length} dias</span></summary><div class="stack">${l.map(linha).join('')}</div></details>`).join('')}

function mapaH(){const h=hojeL(),por={};P.dias.forEach(d=>por[d.data]=d);const ini=P.dias[0]?.data||h,cel=[];for(let a=soma(ini,-((dsem(ini)+6)%7));a<L.prova;a=soma(a,1)){const d=por[a];let c='v';if(d){const t=d.tarefas;c=t.length&&t.every(x=>F[x.id])?'ok':t.some(x=>x.tipo==='prova')?'pr':t.some(x=>x.tipo==='obra')?'po':d.fase==='conteudo'?'':'f'}cel.push(`<i class="${c}${a===h?' h':''}"></i>`)}
const sem=Math.ceil(cel.length/7),col=innerWidth<700?Math.max(17,Math.ceil(sem/Math.ceil(sem/18))):Math.max(sem,24),fx=[];for(let i=0;i<sem;i+=col)fx.push(cel.slice(i*7,(i+col)*7));
return `<div role="img" aria-label="Mapa do plano: ${P.dias.length} dias de estudo, uma coluna por semana">${fx.map(f=>`<div class="pl-map" style="grid-template-columns:repeat(${col},minmax(0,1fr))">${f.join('')}</div>`).join('')}</div><div class="pl-leg"><span><i></i>Conteúdo</span><span><i class="po"></i>Obras</span><span><i class="f"></i>Reta final</span><span><i class="pr"></i>Prova completa</span><span><i class="ok"></i>Concluído</span></div>`}

const abas=()=>`<div class="seg pl-s" role="group" aria-label="Visão do plano">${[['hoje','Hoje'],['semana','Semana'],['tudo','Completo'],['prof','Da turma']].map(([k,t])=>`<button class="${ABA===k?'on':''}" aria-pressed="${ABA===k}" data-pl="aba" data-v="${k}">${t}</button>`).join('')}</div>`;
/* antiga: tela "Plano da semana" do professor, que continua igual na aba "Da turma" */
function tela(antiga){css();if(!vale())return `<div class="card pl-c" style="margin-bottom:14px"><h2>Plano diário em preparação</h2><p style="margin:0">O plano de estudos automático está pronto para o PAS 1. O da sua etapa entra quando as apostilas dela ficarem prontas.</p></div>`+antiga();
if(EST&&P&&!ERRO){const t=achaT(EST);if(t&&!F[EST])return estudo(t);EST=null}
const top=`<div class="top"><h1 style="font-size:36px">Meu plano</h1></div>`;
if(ABA==='prof')return top+abas()+antiga();
if(ERRO||!P)return top+`<div class="card empty"><h2 style="font-size:24px">${ERRO?'O plano não abriu':'Montando o seu plano…'}</h2>${ERRO?`<p>${ERRO}</p><button class="pill yel" data-pl="tenta">Tentar de novo</button>`:''}</div>`+(ERRO?antiga():'');
const h=hojeL(),falta=difd(h,L.prova),conf=CFG?.confirmada&&CFG.prova===L.prova,cf=P.fora.filter(x=>x.tipo==='conteudo').length,of=P.fora.length-cf,ja=mapa(jaDe(F)),nU=PLANO_UNIDADES.filter(u=>ja[u.id]).length,nO=PLANO_OBRAS.filter(o=>ja[o.id]).length;
return top+(MSG?`<div class="card yel pl-av" role="status"><b>${E(MSG)}</b><button class="pill yel" data-pl="ok">Entendi</button></div>`:'')+
`<div class="pl-g"><div class="pl-lado"><div class="card pl-c"><div class="pl-n"><div><b>${falta}</b><span>dias até a prova</span></div><div><b>${nU}/${PLANO_UNIDADES.length}</b><span>tarefas de conteúdo</span></div><div><b>${nO}/70</b><span>obras estudadas</span></div></div>${mapaH()}<p class="small mut" style="margin:0">Prova em ${dma(L.prova)}${conf?'':' (previsão, até sair o edital)'}. ${P.fora.length?`Em ${TEMPO[C]} por dia não cabe tudo: ${[cf?(cf===1?'1 tarefa de capítulo que menos cai':cf+' tarefas de capítulos que menos caem'):'',of?(of===1?'1 aula de obra':of+' aulas de obras'):''].filter(Boolean).join(' e ')} ${P.fora.length===1?'ficou':'ficaram'} de fora.`:'Cabem todos os capítulos e todas as obras.'}</p>
<button class="pill" data-pl="ajuste" aria-expanded="${AJ}">${AJ?'Fechar ajustes':'Ajustar carga e folga'}</button>
${AJ?`<div><div class="small mut pl-r">Estudo por dia</div><div class="seg">${[1,2,3].map(n=>`<button class="${C===n?'on':''}" aria-pressed="${C===n}" data-pl="carga" data-v="${n}">${TEMPO[n]}</button>`).join('')}</div><div class="small mut pl-r">Dia de folga da semana</div><div class="seg pl-f">${SEM.map((s,i)=>`<button class="${L.folga===i?'on':''}" aria-pressed="${L.folga===i}" data-pl="folga" data-v="${i}">${s}</button>`).join('')}</div><p class="small mut" style="margin:0">Mudar aqui recalcula o plano a partir de hoje.</p></div>`:''}</div>
<p class="small mut pl-pr">Seu professor vê o que você concluiu, seus acertos, as revisões atrasadas e as dúvidas que você enviar.</p></div><div>${abas()}${ABA==='hoje'?`<h2 class="sec" style="margin-top:4px">${DIA[dsem(h)][0].toUpperCase()+DIA[dsem(h)].slice(1)}, ${dma(h)}</h2>`:''}<div class="stack">${h>=L.prova?'<div class="card pl-c"><h2>A data da prova chegou</h2><p style="margin:0">Boa prova! Depois dela, o app monta o próximo plano.</p></div>':corpo()}</div></div></div>`}

/* resumo para o Início */
function resumo(){if(!vale()||!P||ERRO)return null;const h=hojeL(),d=P.dias.find(x=>x.data===h),t=d?d.tarefas.filter(x=>!F[x.id]):[],r=d?d.revisoes.filter(x=>!x.prev).length:0;return{n:t.length,r,t:t[0]?{m:rot(t[0]),t:t[0].t}:null,feito:Object.values(F).some(f=>f.em===h),folga:!d}}

async function acao(b){const v=b.dataset.v,id=b.dataset.t,k=b.dataset.pl;
  if(k==='aba'){ABA=v;return X.render()}if(k==='ok'){MSG='';return X.render()}if(k==='ajuste'){AJ=!AJ;return X.render()}
  if(await acaoEstudo(k,v,id,b))return;
  if(OCUP)return;OCUP=true;b.disabled=true;
  try{
    if(k==='tenta'){await carregar();return X.render()}
    if(k==='carga'){await recalcula(`Plano recalculado para ${TEMPO[+v]} por dia.`,{ciclos:+v});return X.render()}
    if(k==='folga'){await recalcula(`Plano recalculado com folga ${+v===0||+v===6?'no':'na'} ${DIA[+v]}.`,{folga:+v});return X.render()}
    if(k==='conclui')return await conclui(b);
    if(k==='desfaz'){const{error}=await sb.from('plano_feitos').delete().eq('user_id',S.user.id).eq('item_id',id);if(error)throw error;delete F[id];monta();return X.render()}
    if(k==='rev'){const c='plr-'+id,tx=(RAS.rev?.[c]||'').trim(),m=document.getElementById(c+'-m');if(tx.length<10){if(m){m.textContent='Tente responder antes de marcar o resultado.';m.style.color='#FF9AA8'}return}
      const h=hojeL(),{error}=await sb.from('plano_revisoes').insert({user_id:S.user.id,item_id:id,feito_em:h,resultado:v,resposta:tx});if(error)throw error;F[id].hist.push({data:h,r:v});if(RAS.rev)delete RAS.rev[c];if(RAS.conf)delete RAS.conf[id];monta();X.toast(v==='acertei'?'Boa! A próxima fica mais longe.':v==='dificil'?'Ela volta mais cedo.':'Ela volta amanhã.');return X.render()}
    if(k==='pprova'){const d=document.getElementById('plp-d').value,cf=document.getElementById('plp-c').checked,m=document.getElementById('plp-m');if(!d||d<=hojeL()){m.textContent='Escolha uma data depois de hoje.';m.style.color='#FF9AA8';return}
      const{error}=await sb.from('plano_config').upsert({etapa:'PAS 1',prova:d,confirmada:cf,atualizado_em:new Date().toISOString()});if(error)throw error;PT=null;X.toast('Data salva. Os planos se ajustam quando cada aluno abrir o app.');await carregar();return X.render()}
    if(k==='pcompra'){const d=document.getElementById('plc-'+id).value,a=PT.find(x=>x.id===id);if(!d)return;
      const r=a.l?await sb.from('plano_aluno').update({compra:d}).eq('user_id',id):await sb.from('plano_aluno').insert({user_id:id,compra:d,base:mx(d,hojeL()),prova:provaDe(CFG,hojeL())});if(r.error)throw r.error;PT=null;X.toast('Data da compra salva.');return X.render()}
    if(k==='patualiza'){PT=null;return X.render()}
  }catch(e){console.warn(e);X.toast('Não deu certo. Confira a internet e tente de novo.')}finally{OCUP=false;b.disabled=false}}

/* ---------- professor ---------- */
let PT=null,PC=false;
async function turma(){if(PC)return;PC=true;try{const[p,a,f,r]=await Promise.all([sb.from('perfis').select('id,nome,etapa,criado_em').eq('papel','aluno').eq('etapa','PAS 1').order('nome'),sb.from('plano_aluno').select('*'),tudo('plano_feitos',CF),tudo('plano_revisoes',CR)]);if(p.error)throw p.error;if(a.error)throw a.error;const h=hojeL();
  PT=p.data.map(u=>{const l=a.data.find(x=>x.user_id===u.id),fs=f.filter(x=>x.user_id===u.id),F1=linhas(fs,r.filter(x=>x.user_id===u.id)),it=fs.reduce((s,x)=>s+x.itens,0);return{id:u.id,nome:u.nome,l,compra:l?.compra||(u.criado_em||h).slice(0,10),n:fs.length,cont:fs.filter(x=>x.tipo==='conteudo').length,obras:new Set(fs.flatMap(x=>x.obras||[])).size,pc:it?Math.round(100*fs.reduce((s,x)=>s+x.acertos,0)/it):null,at:l&&h<l.prova?atraso(l,F1,h):0,rv:Object.values(F1).filter(x=>x.rev).filter(x=>{const q=proximaRevisao(x.em,x.hist);return q&&q<h}).length,ult:fs.map(x=>x.feito_em).sort().pop(),mot:Object.entries(fs.reduce((o,x)=>{for(const k in x.motivos||{})o[k]=(o[k]||0)+x.motivos[k];return o},{})).sort((a,b)=>b[1]-a[1])[0]?.[0],duv:fs.filter(x=>x.duvida).map(x=>({d:x.duvida,t:x.titulo,em:x.feito_em}))}})}
  catch(e){console.warn(e);PT={err:1}}PC=false;if(S.route==='professor')X.render()}
function professor(){css();if(!PT)turma();const t=Array.isArray(PT)?PT:[],d=CFG?.prova||provaPrevista(hojeL()),duv=t.flatMap(a=>a.duv.map(x=>({...x,n:a.nome}))).sort((a,b)=>a.em<b.em?1:-1).slice(0,30);
return `<div class="card pl-c" style="margin-bottom:16px"><h2>Data da prova do PAS 1</h2><p class="small mut" style="margin:0">Todos os planos terminam na véspera. Ao mudar, cada plano se recalcula quando o aluno abre o app.</p><div class="pl-2"><label class="field" style="margin:0"><span>Data</span><input class="pill" type="date" id="plp-d" value="${d}"></label><label class="pl-ck"><input type="checkbox" id="plp-c" ${CFG?.confirmada?'checked':''}> Confirmada no edital</label></div><div class="msg" id="plp-m"></div><button class="pill yel" data-pl="pprova">Salvar data</button></div>
<div class="card pl-c" style="margin-bottom:16px"><div class="row" style="justify-content:space-between"><h2>Plano de cada aluno</h2><button class="pill" data-pl="patualiza">Atualizar</button></div>${!PT?'<p class="mut">Carregando…</p>':PT.err?'<p>Não foi possível ler os planos agora.</p>':!t.length?'<p class="mut" style="margin:0">Nenhum aluno do PAS 1 cadastrado ainda.</p>':[...t].sort((a,b)=>(b.at+b.rv)-(a.at+a.rv)).map(a=>`<div class="ln0"><div class="row" style="justify-content:space-between;flex-wrap:wrap"><b>${E(a.nome||'Sem nome')}</b><span class="small ${a.at||a.rv?'pl-y':'mut'}">${a.l?[a.at?(a.at===1?'1 tarefa atrasada':a.at+' tarefas atrasadas'):'',a.rv?(a.rv===1?'1 revisão atrasada':a.rv+' revisões atrasadas'):''].filter(Boolean).join(' · ')||'Em dia':'Ainda não abriu o plano'}</span></div><div class="small mut">${a.cont} de ${PLANO_UNIDADES.length} conteúdos · ${a.obras} de 70 obras · ${a.pc==null?'sem questões registradas':a.pc+'% de acerto'} · ${a.ult?'última tarefa em '+dm(a.ult):'nenhuma tarefa concluída'}${a.mot?' · erra mais por: '+(MOT[a.mot]||'').toLowerCase():''}</div><div class="pl-cp"><label class="field" style="margin:0"><span>Data da compra</span><input class="pill" type="date" id="plc-${a.id}" value="${a.compra}"></label><button class="pill" data-pl="pcompra" data-t="${a.id}">Salvar</button></div></div>`).join('')}</div>
${duv.length?`<div class="card pl-c" style="margin-bottom:16px"><h2>Dúvidas para a mentoria</h2>${duv.map(x=>`<div class="ln0"><b>${E(x.d)}</b><div class="small mut">${E(x.n)} · ${E(x.t)} · ${dm(x.em)}</div></div>`).join('')}</div>`:''}<h2 class="sec">Plano da semana da turma</h2>`}

let CS=false;function css(){if(CS)return;CS=true;const s=document.createElement('style');s.textContent=`
.pl-c{display:grid;gap:14px}.pl-c h2{font-size:22px;line-height:1.2}.pl-g{display:flex;flex-direction:column;gap:22px}.pl-lado{order:2}@media(min-width:1000px){.pl-lado{order:0}}.pl-y{color:var(--y)}.pl-l{margin:8px 0 0;text-align:left}.pl-q{display:block;font-size:17px;line-height:1.35}
.pl-e{list-style:none;margin:0;padding:0}.pl-e li{display:grid;grid-template-columns:62px 1fr;gap:10px;padding:10px 0;border-top:1px solid var(--soft)}.pl-e b{color:var(--y);font-size:14px;line-height:24px}
.pl-b{display:flex;gap:8px;flex-wrap:wrap}.pl-b .pill{flex:1 1 auto;white-space:normal;padding:8px 16px;line-height:1.25;text-align:center}
.pl-2{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:end}.pl-t{display:block;width:100%;min-height:96px;padding:12px 14px;border-radius:18px;border:1px solid rgba(255,255,255,.22);background:rgba(7,10,20,.55);color:#fff;font:500 16px/1.5 inherit;font-family:inherit;resize:vertical}
.pl-d{display:grid;grid-template-columns:52px 1fr;gap:10px}.pl-d time{color:var(--mut);font-size:13px;font-weight:600}.pl-d div div+div{margin-top:8px}
.pl-m{padding:4px 16px}.pl-m summary{min-height:50px;display:flex;justify-content:space-between;align-items:center;cursor:pointer}.pl-m .stack{padding-bottom:12px}
.pl-n{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.pl-n b{display:block;font-size:clamp(20px,5.6vw,28px);line-height:1.15;letter-spacing:-.03em}.pl-n span{font-size:13px;line-height:1.3;color:var(--mut);display:block}
.pl-map{display:grid;grid-auto-flow:column;grid-template-rows:repeat(7,auto);gap:3px}.pl-map+.pl-map{margin-top:10px}.pl-map i{display:block;aspect-ratio:1;border-radius:22%;background:#39425f}.pl-map .v{background:none}.pl-map .po,.pl-leg .po{background:#8b7a34}.pl-map .f,.pl-leg .f{background:#6f7ca8}.pl-map .pr,.pl-leg .pr{background:#fff}.pl-map .ok,.pl-leg .ok{background:var(--y)}.pl-map .h{outline:2px solid var(--y);outline-offset:1px}
.pl-leg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;color:var(--mut);margin-top:10px}.pl-leg i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:6px;background:#39425f}
.pl-s button,.pl-f button{padding:0 2px}@media(max-width:699px){.pl-s button,.pl-f button{font-size:13px}}.pl-r{margin:0 0 6px}.pl-av{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-bottom:14px}.pl-av b{flex:1 1 220px}.pl-pr{margin:12px 4px 18px;text-align:left}
.pl-lk{display:flex;gap:10px;align-items:center;justify-content:space-between;width:100%;min-height:44px;text-align:left;background:none;border:0;padding:0;font:inherit;color:inherit}.pl-lk.mut{color:var(--mut)}.pl-lk i{flex:none;width:20px;line-height:0;color:var(--y)}.pl-d div .pl-lk+.pl-lk{margin-top:12px}
.pl-foco nav.tabs,.sp-foco nav.tabs{display:none!important}.pl-aula .ob-top,.pl-aula .ob-et,.pl-aula .ob-mod,.pl-aula .ob-list,.pl-aula [data-act=pvClose]{display:none!important}
.pl-tr{display:flex;flex-wrap:wrap;gap:6px}.pl-tr span{font-size:13px;font-weight:600;padding:5px 11px;border-radius:99px;background:rgba(255,255,255,.07);color:var(--par)}.pl-tr .ok{background:rgba(249,210,60,.2);color:var(--y)}.pl-tr .at{background:var(--y);color:var(--n)}
.pill.pl-go{width:100%;min-height:56px;font-size:17px;white-space:normal;line-height:1.25;padding:10px 20px}
.pl-f1{display:flex;align-items:center;gap:14px;margin-bottom:22px;position:sticky;top:0;z-index:5;padding:calc(16px + env(safe-area-inset-top)) 0 8px;margin-top:calc(-16px - env(safe-area-inset-top));background:#070A14;box-shadow:0 0 0 100vmax #070A14;clip-path:inset(0 -100vmax)}
@media(min-width:700px){.pl-f1{padding-top:calc(22px + env(safe-area-inset-top));margin-top:calc(-22px - env(safe-area-inset-top))}}.pl-pg{flex:1;display:flex;gap:5px}.pl-pg i{flex:1;height:6px;border-radius:9px;background:rgba(255,255,255,.14)}.pl-pg .ok{background:rgba(249,210,60,.55)}.pl-pg .at{background:var(--y)}
.pl-clk{flex:none;min-width:62px;text-align:center;font-size:15px;font-weight:800;font-variant-numeric:tabular-nums;padding:7px 11px;border-radius:99px;border:var(--ouroB);color:var(--y)}.pl-clk:empty{display:none}.pl-clk.z{background:var(--y);color:var(--n)}
.pl-in{display:grid;gap:16px;max-width:680px;margin:0 auto}.pl-in>h1{font-size:clamp(28px,7.4vw,38px);line-height:1.14;text-wrap:balance}.pl-in>h1 small{font-size:15px;color:var(--mut);letter-spacing:0;white-space:nowrap}.pl-in>p{margin:0;font-size:17px;text-align:left}.pl-in>p.small{font-size:14px;text-align:center}.pl-in>p.pl-y{color:var(--y)}.pl-in>.lbl{margin-bottom:-10px}
.pl-li{list-style:none;counter-reset:n;margin:0;padding:0}.pl-li li{counter-increment:n;display:flex;gap:12px;align-items:center;padding:11px 0;border-top:1px solid var(--soft);font-weight:700}.pl-li li:first-child{border:0}.pl-li li::before{content:counter(n);flex:none;width:28px;height:28px;border-radius:50%;background:rgba(249,210,60,.16);color:var(--y);display:grid;place-items:center;font-size:14px}.pl-li span{flex:1}.pl-li em{font-style:normal;font-weight:600;font-size:14px;color:var(--mut)}
.pl-tz{padding:12px 16px;border-radius:16px;background:rgba(249,210,60,.14);font-size:15px!important}.pl-tz[hidden]{display:none}.pl-qq{font-size:22px}.pl-re{padding:12px 14px;border-radius:16px;background:rgba(255,255,255,.06);white-space:pre-wrap;overflow-wrap:anywhere}.pl-ce b{color:var(--y)}
.pl-ch{display:grid;gap:8px}.pl-ch button{display:flex;gap:12px;align-items:center;text-align:left;min-height:52px;padding:10px 14px;border-radius:16px;border:var(--vidroB);background:rgba(255,255,255,.05);color:#fff;font:inherit;font-weight:600}.pl-ch i{flex:none;width:24px;height:24px;border-radius:50%;border:2px solid var(--mut)}.pl-ch .on{color:var(--mut)}.pl-ch .on i{border:7px solid var(--y)}
.pl-ck{display:flex;gap:10px;align-items:center;min-height:48px;font-weight:600;font-size:14px}.pl-ck input{width:22px;height:22px;accent-color:#F9D23C;flex:none}.pl-cp{display:flex;gap:8px;align-items:end;margin-top:10px;max-width:340px}.pl-cp label{flex:1}
@media(min-width:1000px){.pl-g{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:22px;align-items:start}}`;document.head.appendChild(s)}

function iniciar(x){X=x;sb=x.sb;S=x.S;
  x.app.addEventListener('click',e=>{const b=e.target.closest('[data-pl]');if(b){e.stopImmediatePropagation();acao(b)}},true);
  x.app.addEventListener('input',e=>{const i=e.target.id||'';if(i.startsWith('plr-'))(RAS.rev??={})[i]=e.target.value;else if(EST&&/^pl-(txt|duv)$/.test(i)){const g=est();g[i.slice(3)]=e.target.value;guarda()}})}
/* virada do dia com o app aberto */
let ULT=hojeL();document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&hojeL()!==ULT){ULT=hojeL();if(S?.user&&P&&!ERRO)confere().then(()=>{if(S.route==='plano'||S.route==='inicio')X.render()}).catch(()=>{})}});
const limpar=()=>{P=L=null;F={};EST=null;PT=null;MSG='';RAS={};ABA='hoje';ERRO='';AJ=false};
window.MPPlano={iniciar,depois,carregar,tela,resumo,professor,limpar,relerTurma:()=>{PT=null},css,_:{soma,dsem,difd,espalha,gerarPlano,porRevisoes,proximaRevisao,provaPrevista,cargaIdeal,PLANO_UNIDADES,PLANO_OBRAS}};
})();
