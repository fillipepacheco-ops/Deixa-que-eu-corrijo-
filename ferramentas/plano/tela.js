/* ---------- tela e gravação (Supabase) ---------- */
let X,sb,S,P=null,C=1,L=null,F={},CFG=null,ERRO='',MSG='',ABA='hoje',RAS={},OCUP=false,AJ=false,PREV=false;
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
const monta1=l=>{const c=l.ciclos||cargaIdeal(opc(l));return{c,p:gerarPlano({...opc(l),ciclos:c,intensivo:eIntensivo(opc(l),c)})}};
const linhas=(fs,rs)=>{const o={};(fs||[]).forEach(f=>o[f.item_id]={em:f.feito_em,t:f.titulo,m:f.materia,tipo:f.tipo,rev:f.tipo==='conteudo'||f.tipo==='obra',obras:f.obras||[],f:f.pergunta,itens:f.itens,acertos:f.acertos,hist:[]});(rs||[]).forEach(r=>o[r.item_id]?.hist.push({data:r.feito_em,r:r.resultado}));return o};
const atraso=(l,f,h)=>monta1(l).p.dias.filter(d=>d.data<h).flatMap(d=>d.tarefas).filter(t=>!f[t.id]).length;
function monta(){const m=monta1(L);C=m.c;P=m.p;porRevisoes(P,F,hojeL(),C)}

async function tudo(tab,cols,uid){const o=[];for(let i=0;;i+=1000){let q=sb.from(tab).select(cols).order(tab==='plano_revisoes'?'id':'criado_em').order(tab==='plano_revisoes'?'user_id':'item_id').range(i,i+999);if(uid)q=q.eq('user_id',uid);const{data,error}=await q;if(error)throw error;o.push(...data);if(data.length<1000)return o}}
const CF='user_id,item_id,feito_em,tipo,materia,titulo,obras,pergunta,itens,acertos,duvida,motivos,criado_em',CR='user_id,item_id,feito_em,resultado';

/* busca: só lê, para o app pedir tudo de uma vez na abertura; nunca rejeita (o erro aparece em carregar) */
const busca=uid=>Promise.all([sb.from('plano_config').select('*').eq('etapa','PAS 1').maybeSingle(),sb.from('plano_aluno').select('*').eq('user_id',uid).maybeSingle(),tudo('plano_feitos',CF,uid),tudo('plano_revisoes',CR,uid)]).catch(erro=>({erro}));
/* foto e previa: o plano guardado no aparelho só alimenta o cartão do Início; a tela do plano espera os dados novos */
const foto=()=>P&&L&&!PREV&&!ERRO?{L,F,CFG}:null;
function previa(x){try{if(!x||!vale())return;L=x.L;F=x.F;CFG=x.CFG;PREV=true;if(hojeL()>=L.prova||atraso(L,F,hojeL())){P=null;return}monta()}catch(e){P=null}}
async function carregar(pre){ERRO='';const uid=S.user.id;if(!vale()){P=null;L=null;PREV=false;return}
  try{const q=await(pre||busca(uid));if(q.erro)throw q.erro;const[c,a,f,r]=q;
    if(c.error)throw c.error;if(a.error)throw a.error;if(S.user?.id!==uid)return;
    PREV=false;CFG=c.data;L=a.data;F=linhas(f,r);const h=hojeL(),pv=provaDe(CFG,h);
    if(!L){const d=mx(h,(S.perfil.criado_em||h).slice(0,10));const n=await sb.from('plano_aluno').insert({user_id:uid,compra:h,base:d,prova:pv}).select().single();if(n.error)throw n.error;L=n.data;if(L.compra>L.base)await recalcula('')}
    else if(L.prova!==pv){const ant=L.prova;L.prova=pv;await recalcula(ant<=h?'Novo plano montado para a próxima prova.':`A data da prova mudou para ${dma(pv)} e o plano foi recalculado.`)}
    else if(L.compra>L.base)await recalcula('Plano recalculado a partir da data da sua compra.');
    await confere()}
  catch(e){PREV=false;console.warn(e);ERRO='Não foi possível carregar o seu plano. Confira a internet e tente de novo.'}}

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
/* plano intensivo: fora as questões que dependem de capítulo que pode ter sido cortado */
const SEMBASE=new Set(PLANO_UNIDADES.flatMap(u=>(u.x||[]).map(([y,n])=>`pas1-${y}-${String(n).padStart(3,'0')}`)));
/* questões da tarefa: prefere as que o aluno ainda não fez e alterna as matérias de verdade */
const qid=([y,n])=>`pas1-${y}-${String(n).padStart(3,'0')}`;
function lista(t){const seen=new Set(S.minhas.map(a=>a.questao)),usa=new Set();
  const pega=(ids,n)=>{if(P?.intensivo)ids=ids.filter(x=>!SEMBASE.has(qid(x)));const l=[...ids.filter(x=>!seen.has(qid(x))),...ids.filter(x=>seen.has(qid(x)))].filter(x=>!usa.has(qid(x))).slice(0,n);l.forEach(x=>usa.add(qid(x)));return l};
  /* REGRA: só cai o que o aluno já estudou. lido = capítulo concluído no plano */
  const lido=id=>!!F[id],qsDe=m=>PLANO_UNIDADES.filter(u=>u.m===m&&lido(u.id)).flatMap(u=>u.q);
  let g=[];if(t.tipo==='conteudo'){const pr=pega(UN[t.id].q,t.o?14:P?.intensivo?10:8),mx2=(t.mix||[]).filter(x=>lido(x.id)),n=mx2.length,q=n?Math.max(2,Math.min(4,Math.ceil(((P?.intensivo?16:12)-pr.length)/n))):0;g=[pr,...mx2.map(x=>pega(UN[x.id].q,q))]}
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
  if(t.tipo==='conteudo'){const u=UN[t.id],I=P?.intensivo;p.push({k:'ler',n:'Ler',min:t.o?10:Math.min(I?30:40,Math.max(15,Math.ceil((u.p||1900)/95/5)*5)),b:u.b,c:[...new Set(u.c)]});if(!t.o&&!I)p.push({k:'pausa',n:'Pausa',min:5});Q(t.o?40:I?35:25);p.push({k:'ensina',n:'Ensinar',min:I?5:10,q:t.f})}
  else if(t.tipo==='obra'){t.l.forEach((o,i)=>{const v=X.vinfo(+o.id.slice(5));p.push(v.tem?{k:'video',n:'Assistir',min:15,o}:{k:'ler',n:'Ler',min:15,b:UN[o.cap.id].b,c:[...new Set(UN[o.cap.id].c)],o})});p.push({k:'pausa',n:'Pausa',min:5});Q(25);p.push({k:'ensina',n:'Ensinar',min:10,q:t.l.length>1?`Escolha uma: ${t.l.map(o=>o.t).join(' ou ')}. Quem fez, em que época e por que essa obra importa?`:`${t.l[0].t}: quem fez, em que época e por que essa obra importa?`})}
  else if(t.tipo==='redacao'){const s=[...t.id].reduce((a,c)=>(a*31+c.charCodeAt(0))%9973,7);p.push({k:'texto',n:'Planejar',min:15,h:'Planeje antes de escrever',tema:TEMAS[s%TEMAS.length],l:['Escreva em uma frase o que você pensa sobre o tema','Escolha dois motivos que provam isso','Pense em um exemplo ou uma obra do PAS para cada motivo']},{k:'texto',n:'Escrever',min:45,h:'Agora escreva, à mão',tema:TEMAS[s%TEMAS.length],l:['1º parágrafo: apresente o tema e a sua opinião','2º parágrafo: primeiro motivo, com exemplo','3º parágrafo: segundo motivo, com exemplo','4º parágrafo: conclua retomando a sua opinião','Pare em 30 linhas']},{k:'texto',n:'Revisar',min:15,h:'Leia em voz alta e corrija',l:['Toda frase tem começo, meio e ponto final','Os verbos combinam com o sujeito','Conferi vírgulas, acentos e crase','Usei palavras de ligação, como "além disso" e "portanto"','Tirei uma foto para mostrar ao professor']})}
  else if(t.tipo==='parcial')Q(55);
  else if(t.tipo==='treino'||t.tipo==='recuperacao')Q(45);
  else if(t.tipo==='simulado'){const rv={'Matemática':'Formulário de véspera','Física':'Formulário de véspera','Química':'Resumo de véspera e fórmulas','Biologia':'Resumo de véspera','Geografia':'Resumo de véspera','Língua Portuguesa':'Resumo de véspera'}[t.m];if(rv)p.push({k:'ler',n:'Resumo',min:10,b:LIV[t.m],c:[rv],h:'Relembre antes do simulado',a:'Abrir o resumo'});p.push({k:'ler',n:'Aquecimento',min:20,b:LIV[t.m],c:['Simulado 1: aquecimento'],h:'Faça o aquecimento',s:'Anote C ou E no caderno. Só depois olhe o gabarito.',a:'Abrir o aquecimento'},{k:'ler',n:'Simulado',min:45,b:LIV[t.m],c:['Simulado final comentado'],h:'Faça o simulado da apostila',s:'Anote C ou E no caderno. Só depois olhe o gabarito, que vem no fim.',a:'Abrir o simulado'})}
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
/* aviso do plano intensivo: o que entrou, o que ficou de fora e a saída para ver tudo */
function intensivo(){if(!P.intensivo)return'';const f={};P.fora.forEach(x=>{const m=x.m||'Obras';(f[m]=f[m]||[]).push(x.t)});const n=P.fora.length;
return `<div class="card pl-c" style="margin-bottom:14px"><div class="lbl pl-y">Plano intensivo</div><h2>Pouco tempo? Primeiro, o que mais cai.</h2><p style="margin:0">Em 3h por dia não dá para ver tudo até a prova. Seu plano ficou com os capítulos ligados a cerca de ${P.resumo.cob}% das questões que já caíram, e mais tempo para treinar.</p><details class="pl-m" style="padding:0"><summary>${n===1?'1 bloco ficou':n+' blocos ficaram'} para depois<span class="pl-y">Ver</span></summary><div class="stack">${Object.entries(f).map(([m,l])=>`<div class="small"><b>${E(m)}:</b> ${l.map(E).join('; ')}</div>`).join('')}<p class="small mut" style="margin:0">Eles continuam na estante. Leia se sobrar tempo.</p></div></details><button class="pill" data-pl="carga" data-v="3">Quero ver mais: 4h30 por dia</button></div>`}
/* antiga: tela "Plano da semana" do professor, que continua igual na aba "Da turma" */
function tela(antiga){css();if(!vale())return `<div class="card pl-c" style="margin-bottom:14px"><h2>Plano diário em preparação</h2><p style="margin:0">O plano de estudos automático está pronto para o PAS 1. O da sua etapa entra quando as apostilas dela ficarem prontas.</p></div>`+antiga();
if(EST&&P&&!ERRO&&!PREV){const t=achaT(EST);if(t&&!F[EST])return estudo(t);EST=null}
const top=`<div class="top"><h1 style="font-size:36px">Meu plano</h1></div>`;
if(ABA==='prof')return top+abas()+antiga();
if(ERRO||!P||PREV)return top+`<div class="card empty"><h2 style="font-size:24px">${ERRO?'O plano não abriu':'Montando o seu plano…'}</h2>${ERRO?`<p>${ERRO}</p><button class="pill yel" data-pl="tenta">Tentar de novo</button>`:''}</div>`+(ERRO?antiga():'');
const h=hojeL(),falta=difd(h,L.prova),conf=CFG?.confirmada&&CFG.prova===L.prova,cf=P.fora.filter(x=>x.tipo==='conteudo').length,of=P.fora.length-cf,ja=mapa(jaDe(F)),nU=PLANO_UNIDADES.filter(u=>ja[u.id]).length,nO=PLANO_OBRAS.filter(o=>ja[o.id]).length;
return top+(MSG?`<div class="card yel pl-av" role="status"><b>${E(MSG)}</b><button class="pill yel" data-pl="ok">Entendi</button></div>`:'')+
`<div class="pl-g"><div class="pl-lado">${intensivo()}<div class="card pl-c"><div class="pl-n"><div><b>${falta}</b><span>dias até a prova</span></div><div><b>${nU}/${PLANO_UNIDADES.length}</b><span>tarefas de conteúdo</span></div><div><b>${nO}/70</b><span>obras estudadas</span></div></div>${mapaH()}<p class="small mut" style="margin:0">Prova em ${dma(L.prova)}${conf?'':' (previsão, até sair o edital)'}. ${P.intensivo?'':P.fora.length?`Em ${TEMPO[C]} por dia não cabe tudo: ${[cf?(cf===1?'1 tarefa de capítulo que menos cai':cf+' tarefas de capítulos que menos caem'):'',of?(of===1?'1 aula de obra':of+' aulas de obras'):''].filter(Boolean).join(' e ')} ${P.fora.length===1?'ficou':'ficaram'} de fora.`:'Cabem todos os capítulos e todas as obras.'}</p>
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
.pl-tr{display:flex;flex-wrap:wrap;gap:6px}.pl-tr span{font-size:13px;font-weight:600;padding:5px 11px;border-radius:99px;background:rgba(255,255,255,.07);color:var(--par)}.pl-tr .ok{background:rgba(var(--yr),.2);color:var(--y)}.pl-tr .at{background:var(--y);color:var(--n)}
.pill.pl-go{width:100%;min-height:56px;font-size:17px;white-space:normal;line-height:1.25;padding:10px 20px}
.pl-f1{display:flex;align-items:center;gap:14px;margin-bottom:22px;position:sticky;top:0;z-index:5;padding:calc(16px + env(safe-area-inset-top)) 0 8px;margin-top:calc(-16px - env(safe-area-inset-top));background:var(--bg);box-shadow:0 0 0 100vmax var(--bg);clip-path:inset(0 -100vmax)}
@media(min-width:700px){.pl-f1{padding-top:calc(22px + env(safe-area-inset-top));margin-top:calc(-22px - env(safe-area-inset-top))}}.pl-pg{flex:1;display:flex;gap:5px}.pl-pg i{flex:1;height:6px;border-radius:9px;background:rgba(255,255,255,.14)}.pl-pg .ok{background:rgba(var(--yr),.55)}.pl-pg .at{background:var(--y)}
.pl-clk{flex:none;min-width:62px;text-align:center;font-size:15px;font-weight:800;font-variant-numeric:tabular-nums;padding:7px 11px;border-radius:99px;border:var(--ouroB);color:var(--y)}.pl-clk:empty{display:none}.pl-clk.z{background:var(--y);color:var(--n)}
.pl-in{display:grid;gap:16px;max-width:680px;margin:0 auto}.pl-in>h1{font-size:clamp(28px,7.4vw,38px);line-height:1.14;text-wrap:balance}.pl-in>h1 small{font-size:15px;color:var(--mut);letter-spacing:0;white-space:nowrap}.pl-in>p{margin:0;font-size:17px;text-align:left}.pl-in>p.small{font-size:14px;text-align:center}.pl-in>p.pl-y{color:var(--y)}.pl-in>.lbl{margin-bottom:-10px}
.pl-li{list-style:none;counter-reset:n;margin:0;padding:0}.pl-li li{counter-increment:n;display:flex;gap:12px;align-items:center;padding:11px 0;border-top:1px solid var(--soft);font-weight:700}.pl-li li:first-child{border:0}.pl-li li::before{content:counter(n);flex:none;width:28px;height:28px;border-radius:50%;background:rgba(var(--yr),.16);color:var(--y);display:grid;place-items:center;font-size:14px}.pl-li span{flex:1}.pl-li em{font-style:normal;font-weight:600;font-size:14px;color:var(--mut)}
.pl-tz{padding:12px 16px;border-radius:16px;background:rgba(var(--yr),.14);font-size:15px!important}.pl-tz[hidden]{display:none}.pl-qq{font-size:22px}.pl-re{padding:12px 14px;border-radius:16px;background:rgba(255,255,255,.06);white-space:pre-wrap;overflow-wrap:anywhere}.pl-ce b{color:var(--y)}
.pl-ch{display:grid;gap:8px}.pl-ch button{display:flex;gap:12px;align-items:center;text-align:left;min-height:52px;padding:10px 14px;border-radius:16px;border:var(--vidroB);background:rgba(255,255,255,.05);color:#fff;font:inherit;font-weight:600}.pl-ch i{flex:none;width:24px;height:24px;border-radius:50%;border:2px solid var(--mut)}.pl-ch .on{color:var(--mut)}.pl-ch .on i{border:7px solid var(--y)}
.pl-ck{display:flex;gap:10px;align-items:center;min-height:48px;font-weight:600;font-size:14px}.pl-ck input{width:22px;height:22px;accent-color:var(--y);flex:none}.pl-cp{display:flex;gap:8px;align-items:end;margin-top:10px;max-width:340px}.pl-cp label{flex:1}
@media(min-width:1000px){.pl-g{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:22px;align-items:start}}`;document.head.appendChild(s)}

function iniciar(x){X=x;sb=x.sb;S=x.S;
  x.app.addEventListener('click',e=>{const b=e.target.closest('[data-pl]');if(b){e.stopImmediatePropagation();acao(b)}},true);
  x.app.addEventListener('input',e=>{const i=e.target.id||'';if(i.startsWith('plr-'))(RAS.rev??={})[i]=e.target.value;else if(EST&&/^pl-(txt|duv)$/.test(i)){const g=est();g[i.slice(3)]=e.target.value;guarda()}})}
/* virada do dia com o app aberto */
let ULT=hojeL();document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&hojeL()!==ULT){ULT=hojeL();if(S?.user&&P&&!ERRO&&!PREV)confere().then(()=>{if(S.route==='plano'||S.route==='inicio')X.render()}).catch(()=>{})}});
const limpar=()=>{PREV=false;P=L=null;F={};EST=null;PT=null;MSG='';RAS={};ABA='hoje';ERRO='';AJ=false};
window.MPPlano={iniciar,depois,carregar,busca,foto,previa,tela,resumo,professor,limpar,relerTurma:()=>{PT=null},css,_:{soma,dsem,difd,espalha,gerarPlano,porRevisoes,proximaRevisao,provaPrevista,cargaIdeal,eIntensivo,PLANO_UNIDADES,PLANO_OBRAS}};
