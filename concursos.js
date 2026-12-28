/* Meus Concursos (particular do professor): entrada com um cartão por concurso e a área do BACEN.
   A área da SEDF continua em sedf.js e sedf_plano.js, sem depender deste arquivo. O conteúdo do BACEN fica cifrado em
   concursos/bacen.bin, com a mesma chave de public.sedf_acesso. Progresso: tabelas concurso_feitos, concurso_revisoes e concurso_andamento.
   Plano: função pura "gerar". Os blocos que faltam entram, na ordem do arquivo, nos dias de estudo que restam; se não couber, saem os de p maior. */
export default function abrirConcursos(ctx){
const {uid,sb,app,base,chave,esc:E,store,render,toast,abreSedf}=ctx,CC='bacen',fim=new AbortController(),signal=fim.signal;
const {soma,dsem,difd,proximaRevisao}=window.MPPlano._;
const SEM=['Dom','Seg','Ter','Qua','Qui','Sex','Sáb'],DIA=['Domingo','Segunda','Terça','Quarta','Quinta','Sexta','Sábado'],LET='ABCDE';
const hoje=()=>{const n=new Date();return `${n.getFullYear()}-${String(n.getMonth()+1).padStart(2,'0')}-${String(n.getDate()).padStart(2,'0')}`};
const dm=s=>s.slice(8)+'/'+s.slice(5,7),pl=(n,a,b)=>n+' '+(n===1?a:b),tmp=m=>m>=60?`${Math.floor(m/60)}h${m%60?String(m%60).padStart(2,'0'):''}`:m+' min';
const SETA='<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>';
let vivo=true,B=null,UN={},Q={},RQ={},F={},A={b:{}},carga=null,erro=false,TELA='hub',ABA='hoje',EST=null,CONF={},RAS={},TS=null,TB=null,ocup=false,VOLTAR=0,PV=null,ZERA=false;

/* ---------- plano ---------- */
/* segunda, quarta e sexta, mais a véspera; os outros dias ficam livres para a SEDF */
const estuda=(s,prova)=>s===soma(prova,-1)||[1,3,5].includes(dsem(s));
function gerar(b,feitos,h,fezHoje){
  const dias=[];for(let s=h>b.ini?h:b.ini;s<b.prova;s=soma(s,1))if(estuda(s,b.prova)&&!(s===h&&fezHoje))dias.push({data:s,t:[]});
  if(!dias.length)return{dias,fora:[]};
  const vesp={id:'vespera',k:'vesp',m:'Véspera',t:'Revisão leve e descanso'},ult=dias[dias.length-1];if(!feitos.vespera)ult.t.push(vesp);
  const vagas=dias.slice(0,-1),falta=b.us.filter(u=>!feitos[u.id]),fora=[];
  const sai=falta.map((u,i)=>[u.p,i,u]).sort((x,y)=>y[0]-x[0]||y[1]-x[1]).slice(0,Math.max(0,falta.length-vagas.length)).map(x=>x[2]);
  const fica=falta.filter(u=>!sai.includes(u)||!fora.push(u));
  vagas.forEach((d,i)=>d.t.push(fica[i]||{id:'mix-'+d.data,k:'mix',m:'Treino',t:'Treino misturado de tudo o que já leu'}));
  return{dias,fora}}
const plano=()=>{const h=hoje();return gerar(B,F,h,Object.values(F).some(f=>f.em===h))};
const acha=id=>UN[id]||(id==='vespera'?{id,k:'vesp',m:'Véspera',t:'Revisão leve e descanso'}:id?.startsWith('mix-')?{id,k:'mix',m:'Treino',t:'Treino misturado de tudo o que já leu'}:null);
const revisoes=()=>Object.entries(F).filter(([k,f])=>UN[k]?.f&&f.em<hoje()).map(([k,f])=>[proximaRevisao(f.em,f.hist),k]).filter(x=>x[0]&&x[0]<=hoje()).sort((a,b)=>a[0]<b[0]?-1:1).map(x=>x[1]);

/* ---------- dados ---------- */
const linha=f=>({em:f.feito_em,t:f.titulo,m:f.materia,c:f.certos,e:f.errados,r:f.respostas||{},em2:f.criado_em||'',hist:[]});
const ok=x=>{if(x.error)throw x.error;return x.data};
async function lerProgresso(){const eu=t=>sb.from(t).select('*').eq('user_id',uid).eq('concurso',CC);
  const [f,r,a]=(await Promise.all([eu('concurso_feitos'),eu('concurso_revisoes').order('id'),eu('concurso_andamento').maybeSingle()])).map(ok);
  F={};f.forEach(x=>F[x.item_id]=linha(x));r.forEach(x=>F[x.item_id]?.hist.push({data:x.feito_em,r:x.resultado}));
  const lo=store.get('bac_and',null),db=a?.dados;A=lo&&lo.u===uid&&(lo.ts||0)>(db?.ts||0)?lo:db?.b?db:{b:{}}}
function carregar(){if(carga)return carga;erro=false;return carga=(async()=>{
  const k=await crypto.subtle.importKey('raw',Uint8Array.from(atob(chave),c=>c.charCodeAt(0)),'AES-GCM',false,['decrypt']);
  const [b]=await Promise.all([fetch(base+'concursos/bacen.bin').then(r=>{if(!r.ok)throw new Error('bacen.bin');return r.arrayBuffer()}),lerProgresso()]);
  const z=await crypto.subtle.decrypt({name:'AES-GCM',iv:b.slice(0,12)},k,b.slice(12)),d=await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
  d.us.forEach(u=>{UN[u.id]=u;(u.q||[]).forEach((q,i)=>Q[u.id+'-'+i]={...q,u:u.id})});d.provas.forEach(x=>x.q.forEach(q=>RQ[x.id+'-'+q[0]]={x,n:q[0],m:q[1],g:q[2],c:q[3],u:q[4],e:q[5],o:q[6]}));B=d;livros();if(vivo&&location.hash==='#concursos')render()})().catch(e=>{console.warn(e);carga=null;erro=true;if(vivo&&location.hash==='#concursos')render()})}
async function atualizar(){if(!B)return;try{await lerProgresso()}catch(e){console.warn(e)}}
/* apostilas próprias do concurso: concursos/<nome>.bin, abertas no leitor 3D. A capa e o texto só chegam depois de abrir o BACEN. */
let LIV=[],lendo=null;
const abreBin=async(nome,k)=>{const b=await fetch(base+'concursos/'+nome+'.bin').then(r=>{if(!r.ok)throw new Error(nome);return r.arrayBuffer()}),z=await crypto.subtle.decrypt({name:'AES-GCM',iv:b.slice(0,12)},k,b.slice(12));return new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).json()};
const livros=()=>lendo??=(async()=>{const k=await crypto.subtle.importKey('raw',Uint8Array.from(atob(chave),c=>c.charCodeAt(0)),'AES-GCM',false,['decrypt']);
  const l=(await Promise.all((B.livros||[]).map(n=>abreBin(n,k)))).map(x=>({k:'bacen-'+x.k,e:'bacen',en:'BACEN 2027',t:x.t,a:x.a,html:x.html,capa:x.capa,c:'#F9D23C',ok:true}));if(!vivo)return;window.MPLivros.juntar(l);LIV=l;if(location.hash==='#concursos'&&!EST&&ABA==='materias')render()})().catch(e=>{console.warn(e);lendo=null});
async function abreApostila(u,o){if(!LIV.length)toast('Abrindo a apostila…');await livros();if(!vivo||location.hash!=='#concursos')return;if(!LIV.length)return toast('A apostila não abriu. Confira a internet.');window.MPLivros.abrir('bacen-'+u.ap.l,null,{so:u.ap.c,...o});bate()}
const est=(id=EST)=>A.b[id]??={i:-1,r:{},mot:{},txt:'',chk:{}};
function guarda(){A.ts=Date.now();A.u=uid;for(const k in A.b)if(F[k])delete A.b[k];store.set('bac_and',A);clearTimeout(TS);
  TS=setTimeout(()=>sb.from('concurso_andamento').upsert({user_id:uid,concurso:CC,dados:A,atualizado_em:new Date().toISOString()}).then(({error})=>error&&console.warn(error.message)),900)}

/* ---------- questões: só de blocos já lidos ---------- */
function ultimas(){const m={};Object.values(F).sort((a,b)=>a.em2<b.em2?-1:1).forEach(f=>Object.entries(f.r).forEach(([q,v])=>{if(Q[q])m[q]=v===Q[q].g}));return m}
function escolhe(u){if(u.q)return u.q.map((_,i)=>u.id+'-'+i);if(u.k!=='mix'&&u.k!=='err')return[];
  const m=ultimas(),l=Object.keys(Q).filter(q=>F[Q[q].u]),s=[...u.id].reduce((a,c)=>(a*31+c.charCodeAt(0))%9973,7),h=q=>[...q].reduce((a,c)=>(a*33+c.charCodeAt(0)+s)%7919,s);
  const errou=l.filter(q=>m[q]===false),resto=l.filter(q=>m[q]!==false).sort((a,b)=>h(a)-h(b));
  return (u.k==='err'?[...errou.slice(0,escolheR(u).length?15:30),...resto.slice(0,Math.max(0,(escolheR(u).length?15:20)-errou.length))]:[...errou.slice(0,8),...resto].slice(0,escolheR(u).length?15:30))}
const ids=u=>{const g=est(u.id);return g.i<0?escolhe(u):(g.ids?.every(q=>Q[q])?g.ids:g.ids=escolhe(u))};
const conta=g=>{const v=Object.entries(g.r).filter(([q])=>Q[q]),c=v.filter(([q,r])=>r===Q[q].g).length;return{n:v.length,c,e:v.length-c}};
const MOT={conteudo:'Não sabia',pegadinha:'Caí na pegadinha',leitura:'Li rápido demais',chute:'Chutei'};

/* questões de provas reais dentro do bloco: até 8 do assunto lido (15 nos treinos, só do que já foi lido). A resposta vale também na aba Provas.
   Item em B.provas[].q: [número, matéria, gabarito, comentário, bloco, enunciado?, alternativas?]. Sem enunciado, a tela manda abrir o caderno da banca. */
const pvV=k=>{const q=RQ[k],g=A.pv?.[q.x.id];return g?.ok[q.n]?g.r[q.n]===q.g:null};
function escolheR(u){const l=Object.keys(RQ),jun=a=>a.sort((a,b)=>B.provas.indexOf(RQ[a].x)-B.provas.indexOf(RQ[b].x)||RQ[a].n-RQ[b].n);
  if(u.q){const n=l.filter(k=>RQ[k].u===u.id&&pvV(k)==null),f=n.filter(k=>RQ[k].x.b==='FGV'),c=n.filter(k=>RQ[k].x.b!=='FGV'),s=[];while(s.length<8&&(f.length||c.length)){if(f.length)s.push(f.shift());if(c.length&&s.length<8)s.push(c.shift())}return jun(s)}
  if(u.k!=='mix'&&u.k!=='err')return[];
  const li=l.filter(k=>F[RQ[k].u]),er=li.filter(k=>pvV(k)===false),no=li.filter(k=>pvV(k)==null),s=u.k==='err'?er.slice(0,15):[];
  for(let i=0;s.length<15&&no.length;i++)s.push(no.splice((i*7+u.id.length*13)%no.length,1)[0]);return jun(s)}
const idsR=u=>{const g=est(u.id);return g.i<0?escolheR(u):g.rids||=escolheR(u)};
const contaR=g=>{const v=Object.entries(g.rr||{}),c=v.filter(([k,r])=>r===RQ[k]?.g).length;return{n:v.length,c,e:v.length-c}};

/* ---------- passos de cada bloco ---------- */
function passos(u){const g=est(u.id),p=[],R=idsR(u).length,q=m=>{if(ids(u).length)p.push({k:'quest',n:'Questões',min:R?(u.q?10:30):m});if(R)p.push({k:'real',n:'Prova real',min:u.q?10:30})};if(g.rev)p.push({k:'rev',n:'Lembrar',min:10});
  if(u.q){p.push({k:'ler',n:'Ler',min:40},{k:'pausa',n:'Pausa',min:5});q(15);p.push({k:'ensina',n:'Ensinar',min:10})}
  else if(u.k==='red')p.push({k:'lista',n:'Planejar',min:10,h:'Planeje antes de escrever',tema:u.tema,l:['Escrevi a tese em uma frase','Escolhi dois argumentos, cada um com um fato ou exemplo','Sei como vou concluir, sem repetir a tese']},
    {k:'lista',n:'Escrever',min:55,h:'Escreva à mão, de caneta',tema:u.tema,l:['Entre 20 e 30 linhas','Quatro parágrafos: introdução, dois argumentos e conclusão','Cada parágrafo avança, sem repetir o anterior']},
    {k:'lista',n:'Conferir',min:15,h:'Confira como a banca',l:['Estrutura, 42 pontos: tratei do tema inteiro e o texto progride','Linguagem, 18 pontos: vocabulário preciso e norma culta','Revisei crase, concordância, regência e vírgulas','Troquei palavras repetidas e conectivos iguais']});
  else if(u.k==='vesp')p.push({k:'folha',n:'Folha de revisão',min:30},{k:'lista',n:'Mochila',min:10,h:'Deixe tudo pronto para amanhã',l:['Documento original com foto','Caneta azul ou preta de material transparente','Local de prova conferido na página da FGV','Chegada antes das 7h30, quando os portões fecham','Água e lanche','Dormir cedo: nada de conteúdo novo']});
  else q(60);
  p.push({k:'fim',n:'Concluir',min:5});return p}
const total=u=>passos(u).reduce((s,p)=>s+p.min,0);

/* ---------- telas ---------- */
const topo=(t,v)=>`<div class="top"><h1 style="font-size:32px">${t}</h1>${v==='inicio'?'<a class="pill" href="#inicio">Voltar</a>':`<button class="pill" data-cc="${v}">Voltar</button>`}</div>`;
const faltam=p=>Math.max(0,difd(hoje(),p));
function hub(){const P=B&&plano(),d=P?.dias[0],t=d?.t[0],card=(attr,n,sub,p,txt)=>`<button class="card press cc-c" ${attr}><span class="cc-d"><b>${faltam(p)}</b><small>dias</small></span><span class="cc-t"><b>${n}</b><small>${sub}</small><small class="cc-y">${txt}</small></span>${SETA}</button>`;
  return topo('Meus Concursos','inicio')+`<div class="stack gr">${card('data-cc="bacen"','BACEN','Técnico · FGV · prova prevista para 11/04/2027','2027-04-11',t?`${d.data===hoje()?'Hoje':`${DIA[dsem(d.data)]}, ${dm(d.data)}`}: ${E(t.t)}`:'Segunda, quarta e sexta')}${card('data-cc="sedf"','SEDF','Professor de Matemática · Quadrix · prova em 16/05/2027','2027-05-16','Plano, apostilas, questões e simulados')}</div>`}
const botao=u=>F[u.id]?`<div class="pl-lk mut"><span>${E(u.t)}<br><small class="cc-y">Concluído em ${dm(F[u.id].em)}${F[u.id].c+F[u.id].e?` · ${F[u.id].c} de ${F[u.id].c+F[u.id].e} certas`:''}</small></span></div>`:`<button class="pl-lk" data-cc="bloco" data-t="${E(u.id)}"><span>${E(u.t)}</span><i aria-hidden="true">${SETA}</i></button>`;
const diaL=d=>`<div class="pl-d"><time>${SEM[dsem(d.data)]}<br>${dm(d.data)}</time><div>${d.t.map(u=>`<div><span class="lbl pl-y">${E(u.m)}</span>${botao(u)}</div>`).join('')}</div></div>`;
function cartaoB(u,data){const g=est(u.id);if(g.i<0)g.rev=revisoes().length>0;const ps=passos(u);
  return `<article class="card pl-c"><div><div class="lbl pl-y">${data&&data!==hoje()?`${DIA[dsem(data)]}, ${dm(data)} · `:''}${E(u.m)}</div><h2>${E(u.t)}</h2></div><div class="pl-tr">${ps.map((p,k)=>`<span class="${k<g.i?'ok':k===g.i?'at':''}">${E(p.n)}</span>`).join('')}</div><button class="pill yel pl-go" data-cc="bloco" data-t="${E(u.id)}">${g.i>=0?'Continuar':`${data&&data!==hoje()?'Adiantar':'Começar'} · ${tmp(total(u))}`}</button></article>`}
function revCard(id,n){const f=F[id],u=UN[id];return `<div class="card pl-c"><div><div class="lbl pl-y">${E(f.m)}${n>1?` · faltam ${n}`:''}</div><h2 class="pl-qq">${E(u.f)}</h2></div>${CONF[id]?`<div class="pl-re">${E(RAS[id]||'')}</div><details class="cc-l"><summary>Conferir no resumo</summary>${resumo(u)}</details>${u.ap?`<button class="pill lin" data-cc="confere" data-t="${E(id)}">Conferir na apostila</button>`:''}<b>Como foi?</b><div class="pl-b">${[['acertei','Acertei'],['dificil','Mais ou menos'],['errei','Errei']].map(([v,t])=>`<button class="pill" data-cc="rev" data-t="${E(id)}" data-v="${v}">${t}</button>`).join('')}</div>`:`<textarea class="pl-t" data-ras="${E(id)}" maxlength="6000" aria-label="Sua resposta" placeholder="Escreva o que você lembra, sem consultar.">${E(RAS[id]||'')}</textarea><button class="pill yel pl-go" data-cc="mostra" data-t="${E(id)}">Conferir</button>`}</div>`}
const resumo=u=>u.s.map(([h,l])=>`<h3>${h}</h3><ul>${l.map(x=>`<li>${x}</li>`).join('')}</ul>`).join('');
const TABS=[['hoje','Hoje'],['agenda','Agenda'],['materias','Matérias'],['provas','Provas'],['edital','Edital']];
/* ---------- provas anteriores: o caderno abre no site da banca; aqui fica o cartão de respostas, com o gabarito definitivo e comentários nossos.
   Progresso em concurso_andamento.dados.pv, separado do plano. */
const pvE=id=>((A.pv??={})[id]??={r:{},ok:{}});
const pvN=x=>{const g=A.pv?.[x.id]||{r:{},ok:{}},l=x.q.filter(q=>g.ok[q[0]]),c=l.filter(q=>g.r[q[0]]===q[2]).length;return{n:l.length,c,m:x.q.filter(q=>g.r[q[0]]&&!g.ok[q[0]]).length}};
const link=(u,t,y)=>`<a class="pill ${y?'yel ':''}pl-go" href="${E(u)}" target="_blank" rel="noopener">${t}</a>`;
function provas(){return `<p class="small mut" style="margin:0;text-align:left">Provas reais. O caderno abre no site da banca e você marca aqui. Entram só as questões que estão no edital do BACEN 2027.</p>`+B.provas.map(x=>{const z=pvN(x);return `<button class="card press cc-c" style="min-height:0" data-cc="pv" data-v="${x.id}"><span class="cc-t"><b>${E(x.t)}</b><small>${E(x.b)} · ${x.q.length} ${x.b==='Cespe'?'itens de certo ou errado':'questões'}</small><small class="cc-y">${z.n?`${z.c} de ${z.n} certas${z.n<x.q.length?` · faltam ${x.q.length-z.n}`:''}`:z.m?pl(z.m,'marcada','marcadas'):'Ainda não começou'}</small></span>${SETA}</button>`}).join('')}
function prova(x){const g=pvE(x.id),z=pvN(x),ce=x.b==='Cespe',ops=ce?['C','E']:[...LET],nm=v=>ce?(v==='C'?'Certo':'Errado'):v,mats=[...new Set(x.q.map(q=>q[1]))];
  return `<div class="pl-f1"><button class="pill" data-cc="pvsai">Voltar às provas</button></div><div class="card pl-c"><div><div class="lbl pl-y">${E(x.b)}</div><h2>${E(x.t)}</h2></div><p style="margin:0;text-align:left">${E(x.d)}.</p>${link(x.url,'Abrir o caderno',1)}<p class="small mut" style="margin:0;text-align:left">Faça só os números desta lista: os outros ficaram de fora por não caberem no seu edital, por estarem desatualizados ou anulados.${ce?' No Cespe, cada erro descontava um acerto.':''}</p>${z.n?`<div class="pl-n"><div><b>${z.c}/${z.n}</b><span>certas</span></div><div><b>${Math.round(100*z.c/z.n)}%</b><span>de acerto</span></div>${ce?`<div><b>${2*z.c-z.n}</b><span>pontos líquidos</span></div>`:''}</div>`:''}</div>`
  +mats.map(m=>{const l=x.q.filter(q=>q[1]===m),f=l.filter(q=>g.ok[q[0]]),c=f.filter(q=>g.r[q[0]]===q[2]).length;return `<section class="card cc-p"><h3>${E(m)}${f.length?`<small>${c} de ${f.length}</small>`:''}</h3>${l.map(([n,,gb,cm])=>{const r=g.r[n],k=g.ok[n];return `<div class="cc-pq"><div class="cc-pl"><b>${n}</b><div role="group" aria-label="Questão ${n}">${ops.map(o=>`<button data-cc="pvm" data-t="${n}" data-v="${o}" aria-label="${nm(o)}" aria-pressed="${r===o}" ${k?'disabled':''} class="${k?(o===gb?'ok':o===r?'er':'ap'):r===o?'on':''}">${ce?nm(o):o}</button>`).join('')}</div></div>${k?`<p><b>${r===gb?'Acertou.':`Gabarito: ${nm(gb)}.`}</b> ${cm}</p>`:''}</div>`}).join('')}</section>`}).join('')
  +`${z.m?`<button class="pill yel pl-go cc-fx" data-cc="pvok">Corrigir ${pl(z.m,'resposta','respostas')}</button>`:''}${link(x.gab,'Ver o gabarito oficial')}${z.n||z.m?`<button class="pill flat" data-cc="pvzera">${ZERA?'Toque de novo para apagar as respostas':'Refazer esta prova'}</button>`:''}<p class="small mut" style="margin:0;text-align:left">Gabarito definitivo da banca. Os comentários são nossos, não oficiais.</p>`}
function bacen(){const px=PV&&B.provas.find(x=>x.id===PV);if(px)return `<div class="stack">${prova(px)}</div>`;const h=hoje(),P=plano(),feitos=B.us.filter(u=>F[u.id]).length,top=topo('BACEN','hub');let c='';
  if(ABA==='hoje'){const d=P.dias[0],hj=Object.entries(F).filter(([,f])=>f.em===h),rv=revisoes(),aberto=Object.keys(A.b).filter(k=>A.b[k].i>=0&&!F[k]&&acha(k)&&!d?.t.some(t=>t.id===k));
    c=(h>=B.prova?'<div class="card pl-c"><h2>O dia da prova chegou</h2><p style="margin:0">Boa prova, professor!</p></div>':'')+aberto.map(k=>cartaoB(acha(k))).join('')
     +(hj.length?`<div class="card pl-c"><h2>Concluído hoje</h2>${hj.map(([,f])=>`<div><span class="lbl pl-y">${E(f.m)}</span><br>${E(f.t)}</div>`).join('')}</div>`:'')
     +(rv.length&&d?.data!==h?`<h2 class="sec">Revisão</h2>${revCard(rv[0],rv.length)}`:'')
     +(d?(d.data!==h?`<h2 class="sec">Próximo bloco</h2>`:'')+d.t.map(u=>cartaoB(u,d.data)).join(''):'')}
  else if(ABA==='agenda'){const g={};P.dias.forEach(d=>(g[d.data.slice(0,7)]??=[]).push(d));c=Object.entries(g).map(([k,l],i)=>`<details class="card pl-m" ${i?'':'open'}><summary><b>${['Janeiro','Fevereiro','Março','Abril','Maio','Junho','Julho','Agosto','Setembro','Outubro','Novembro','Dezembro'][+k.slice(5)-1]} de ${k.slice(0,4)}</b><span class="small mut">${pl(l.length,'dia','dias')}</span></summary><div class="stack">${l.map(diaL).join('')}</div></details>`).join('')
     +(P.fora.length?`<div class="card pl-c"><b>Não cabem até a prova</b>${P.fora.map(botao).join('')}<p class="small mut" style="margin:0;text-align:left">Faça em um dia livre e o plano se ajusta.</p></div>`:'')}
  else if(ABA==='materias')c=(LIV.length?`<h2 class="sec">Apostilas</h2>${window.MPLivros.prateleira(LIV)}`:'')+[['G','Módulo I: Conhecimentos Gerais'],['E','Módulo II: Conhecimentos Específicos']].map(([m,t])=>`<h2 class="sec">${t}</h2>`+B.mat.filter(x=>x.mod===m).map(x=>{const us=B.us.filter(u=>u.m===x.m),n=us.filter(u=>F[u.id]).length;return `<details class="card cc-m"><summary><span><b>${E(x.n)}</b><small class="mut">${x.q} questões · ${String(+(x.q*x.w).toFixed(1)).replace('.',',')} pontos · ${n} de ${pl(us.length,'bloco','blocos')}</small><span class="bar"><i style="width:${Math.round(100*n/us.length)}%"></i></span></span></summary><div class="stack">${us.map(u=>`<div>${botao(u)}<small class="mut">${E(u.ed)}</small></div>`).join('')}</div></details>`}).join('')).join('')
     +`<h2 class="sec">Prova discursiva</h2><details class="card cc-m"><summary><span><b>Redação</b><small class="mut">60 pontos · ${B.us.filter(u=>u.k==='red'&&F[u.id]).length} de 5 treinos</small></span></summary><div class="stack">${B.us.filter(u=>u.k==='red').map(botao).join('')}</div></details>`;
  else if(ABA==='provas')c=provas();
  else c=`<div class="card pl-c"><h2>Datas</h2><ul class="pl-e cc-e">${[['04/01','Inscrições abrem às 16h, na FGV'],['06/01','Último dia para pedir isenção, até 18h'],['04/02','Inscrições encerram às 18h'],['05/02','Último dia para pagar a taxa de R$ 70'],['05/04','Locais de prova a partir desta data'],['11/04','Prova, data provável: 8h às 13h30. Portões fecham às 7h30']].map(([a,b])=>`<li><b>${a}</b><span>${b}</span></li>`).join('')}</ul><a class="pill yel pl-go" href="https://conhecimento.fgv.br/concursos/bcb26" target="_blank" rel="noopener">Abrir a página da FGV</a></div>
<div class="card pl-c"><h2>Como é a prova</h2><ul class="cc-u"><li>80 questões de múltipla escolha, com cinco alternativas. Não há desconto por erro: não deixe nada em branco.</li><li>Conhecimentos Gerais: 30 questões de 1 ponto. Mínimo de 15 acertos.</li><li>Conhecimentos Específicos: 50 questões de 1,2 ponto. Mínimo de 25 acertos.</li><li>Redação dissertativo-argumentativa, de 20 a 30 linhas: 60 pontos, mínimo de 30.</li><li>Só os 155 mais bem classificados de cada modalidade têm a redação corrigida.</li></ul></div>
<div class="card pl-c"><h2>O cargo</h2><ul class="cc-u"><li>Técnico, área de Suporte Técnico Administrativo. Exige nível médio.</li><li>50 vagas mais cadastro de reserva: 31 de ampla concorrência, 13 para pessoas pretas e pardas, 3 para pessoas com deficiência, 2 para indígenas e 1 para quilombolas.</li><li>Remuneração inicial de cerca de R$ 8,3 mil, para 40 horas semanais.</li></ul><p class="small mut" style="margin:0;text-align:left">Edital nº 2/2026, publicado em 28/12/2026. Confira retificações na página da FGV.</p></div>`;
  return top+`<div class="card pl-c" style="margin-bottom:16px"><div class="pl-n"><div><b>${faltam(B.prova)}</b><span>dias até a prova</span></div><div><b>${feitos}/${B.us.length}</b><span>blocos concluídos</span></div><div><b>${(()=>{const s=Object.values(F).reduce((a,f)=>[a[0]+f.c,a[1]+f.c+f.e],[0,0]);return s[1]?Math.round(100*s[0]/s[1])+'%':'–'})()}</b><span>de acerto</span></div></div></div><div class="seg pl-s" role="group" aria-label="Partes do BACEN">${TABS.map(([k,t])=>`<button class="${ABA===k?'on':''}" aria-pressed="${ABA===k}" data-cc="aba" data-v="${k}">${t}</button>`).join('')}</div><div class="stack" style="margin-top:14px">${c}</div>`}

function estudo(u){const g=est(),ps=passos(u);if(g.i>=ps.length)g.i=ps.length-1;
  if(g.i<0)return `<div class="pl-f1"><button class="pill" data-cc="sai">Voltar</button></div><div class="pl-in"><div class="lbl pl-y">${E(u.m)}</div><h1>${E(u.t)}</h1><p>${ps.length} passos, ${tmp(total(u))} no total. É só seguir a tela.</p><ol class="pl-li">${ps.map(p=>`<li><span>${E(p.n)}</span><em>${tmp(p.min)}</em></li>`).join('')}</ol><button class="pill yel pl-go" data-cc="vai">Começar agora</button></div>`;
  const p=ps[g.i],lb=x=>`<div class="lbl pl-y">Passo ${g.i+1} de ${ps.length} · ${E(x||p.n)}</div>`,prox=n=>`<button class="pill yel pl-go" data-cc="prox">${n||'Próximo passo'}</button>`;let c='';
  if(p.k==='rev'){const l=revisoes();c=lb()+(l.length?`<h1>Responda de cabeça</h1>${revCard(l[0],l.length)}`:`<h1>Revisões em dia</h1>`+prox())}
  else if(p.k==='ler')c=lb()+`<h1>${E(u.t)}</h1>${u.ap?`<div class="card pl-c"><b>Apostila de ${E(u.m)}</b><span class="mut" style="font-size:15px;line-height:1.45">${u.ap.c.map(E).join('<br>')}</span><button class="pill yel pl-go" data-cc="apostila">${g.leu?'Abrir de novo':g.pg?'Continuar a leitura':'Ler na apostila'}</button></div><h2 class="sec" style="margin-bottom:0">Resumo do bloco</h2>`:''}<div class="card cc-l">${resumo(u)}</div>${u.lv.length?`<div class="card pl-c"><b>Teoria completa na apostila</b>${u.lv.map(([l,t])=>`<button class="pl-lk" data-cc="livro" data-l="${l}" data-v="${E(t)}"><span>${E(t)}</span><i aria-hidden="true">${SETA}</i></button>`).join('')}</div>`:''}${u.lk.length?`<div class="card pl-c"><b>Leia no texto oficial</b>${u.lk.map(([t,l])=>`<a class="pl-lk" href="${E(l)}" target="_blank" rel="noopener"><span>${E(t)}</span><i aria-hidden="true">${SETA}</i></a>`).join('')}</div>`:''}`+prox('Já li. Próximo passo');
  else if(p.k==='pausa')c=lb()+'<h1>Pausa</h1><p>Levante, beba água e descanse os olhos.</p>'+prox('Voltei. Próximo passo');
  else if(p.k==='quest'){const l=ids(u),z=conta(g);if(!g.cur||(g.r[g.cur]!=null&&!g.ver))g.cur=l.find(q=>g.r[q]==null);
    if(!g.cur)c=lb()+`<h1>${z.c} de ${z.n} certas</h1>`+prox();
    else{const q=Q[g.cur],r=g.r[g.cur],m=r!=null,certo=r===q.g;c=lb(`Questão ${l.indexOf(g.cur)+1} de ${l.length}`)+`<div class="card"><div class="small mut" style="font-weight:700">Inédita, no estilo da FGV${u.q?'':' · '+E(UN[q.u].m)}</div><div class="cc-q">${q.e}</div><div class="cc-o">${q.o.map((x,k)=>`<button data-cc="marca" data-v="${k}" ${m?'disabled':''} class="${m?(k===q.g?'ok':k===r?'er':'ap'):''}"><b>${LET[k]}</b><span>${x}</span></button>`).join('')}</div></div>`
      +(m?`<div class="card cc-g"><b class="pl-y">${certo?'Acertou!':`Errou. A certa é a ${LET[q.g]}.`}</b><p>${q.c}</p>${certo?'':`<div class="pl-b">${Object.entries(MOT).map(([k,n])=>`<button class="pill ${g.mot[g.cur]===k?'yel':''}" aria-pressed="${g.mot[g.cur]===k}" data-cc="motivo" data-v="${k}">${n}</button>`).join('')}</div>`}</div><button class="pill yel pl-go" data-cc="segue">${z.n<l.length?'Próxima':'Ver resultado'}</button>`:'')}}
  else if(p.k==='real'){const l=idsR(u),z=contaR(g);g.rr??={};if(!g.rc||(g.rr[g.rc]&&!g.rv))g.rc=l.find(k=>!g.rr[k]);
    if(!g.rc)c=lb()+`<h1>${z.c} de ${z.n} certas em provas reais</h1>`+prox();
    else{const q=RQ[g.rc],r=g.rr[g.rc],ce=q.x.b==='Cespe',ops=ce?['C','E']:[...LET],nm=v=>ce?(v==='C'?'Certo':'Errado'):v;
      c=lb(`Prova real ${l.indexOf(g.rc)+1} de ${l.length}`)+`<div class="card"><div class="small mut" style="font-weight:700">${E(q.x.b)} · ${E(q.x.t)}</div>${q.e?`<div class="cc-q">${q.e}</div>`:`<h2 style="margin:8px 0 12px">${ce?'Item':'Questão'} ${q.n}</h2>${link(q.x.url,'Abrir o caderno')}<p class="small mut" style="margin:10px 0 14px;text-align:left">Leia ${ce?'o item':'a questão'} ${q.n} no caderno e responda aqui.</p>`}${q.o?`<div class="cc-o">`:'<div class="cc-pl"><div>'}${ops.map((o,k)=>`<button data-cc="real" data-v="${o}" aria-label="${nm(o)}" ${r?'disabled':''} class="${r?(o===q.g?'ok':o===r?'er':'ap'):''}">${q.o?`<b>${o}</b><span>${q.o[k]}</span>`:nm(o)}</button>`).join('')}${q.o?'</div>':'</div></div>'}</div>`
      +(r?`<div class="card cc-g"><b class="pl-y">${r===q.g?'Acertou!':`Errou. Gabarito oficial: ${nm(q.g)}.`}</b><p>${q.c}</p></div><button class="pill yel pl-go" data-cc="rsegue">${z.n<l.length?'Próxima':'Ver resultado'}</button>`:'')}}
  else if(p.k==='ensina')c=lb()+`<h1>${E(u.f)}</h1><p>Escreva como se explicasse para um colega que vai fazer a mesma prova.</p><textarea class="pl-t" data-ens="1" maxlength="8000" aria-label="Sua explicação" style="min-height:170px">${E(g.txt)}</textarea>`+prox();
  else if(p.k==='lista')c=lb()+`<h1>${p.h}</h1>${p.tema?`<div class="card yel"><b style="font-size:17px;line-height:1.5">${E(p.tema)}</b></div>`:''}<div class="pl-ch">${p.l.map((x,j)=>{const on=g.chk[g.i+'-'+j];return `<button data-cc="chk" data-v="${g.i}-${j}" aria-pressed="${!!on}" class="${on?'on':''}"><i></i><span>${E(x)}</span></button>`}).join('')}</div>`+prox();
  else if(p.k==='folha')c=lb()+`<h1>Uma pergunta por bloco</h1><p>Responda de cabeça. Abra só o que travar.</p>${B.us.filter(x=>x.f).map(x=>`<details class="card cc-l"><summary>${E(x.f)}</summary>${resumo(x)}</details>`).join('')}`+prox();
  else{const z=conta(g),y=contaR(g);c=lb()+`<h1>Bloco terminado</h1><p>${z.n?`${z.c} de ${z.n} questões certas. `:''}${y.n?`Em provas reais, ${y.c} de ${y.n}. `:''}${u.q?'Este assunto volta em 1, 7 e 30 dias, nos seus dias de BACEN.':''}</p><button class="pill yel pl-go" data-cc="conclui">Salvar e concluir</button>`}
  return `<div class="pl-f1"><button class="pill" data-cc="sai">Sair</button><div class="pl-pg" role="img" aria-label="Passo ${g.i+1} de ${ps.length}">${ps.map((_,k)=>`<i class="${k<g.i?'ok':k===g.i?'at':''}"></i>`).join('')}</div><span class="pl-clk" role="timer" aria-label="Tempo deste passo"></span></div><div class="pl-in">${c}</div>${g.i?'<button class="pill flat" data-cc="ant" style="width:100%;margin-top:14px">Voltar um passo</button>':''}`}

function bate(){const g=EST&&A.b[EST],u=g&&acha(EST);if(!u||g.i<0||!g.t0)return;const p=passos(u)[g.i];if(!p)return;const s=Math.round(p.min*60-(Date.now()-g.t0)/1000);document.querySelectorAll('.pl-clk').forEach(e=>{e.textContent=s<=0?'Tempo!':Math.floor(s/60)+':'+String(s%60).padStart(2,'0');e.classList.toggle('z',s<=0)})}
function foco(f){document.body.classList.toggle('cc-foco',f);clearInterval(TB);TB=null;if(f){setTimeout(bate,0);TB=setInterval(bate,1000)}}
function tela(){window.MPPlano.css();if(!B&&!erro)carregar();
  if(TELA==='hub'){foco(false);return hub()}
  if(!B){foco(false);return topo('BACEN','hub')+`<div class="card empty">${erro?'<h2 style="font-size:24px">Não foi possível abrir</h2><p>Confira a internet.</p><button class="pill yel" data-cc="tenta">Tentar de novo</button>':'<p style="font-weight:800">Abrindo o seu plano…</p>'}</div>`}
  if(EST&&(!acha(EST)||F[EST]))EST=null;foco(!!EST);return EST?estudo(acha(EST)):bacen()}

/* ---------- ações ---------- */
const cima=()=>{render();window.scrollTo(0,0)},passo=i=>{const g=est();g.i=i;g.t0=Date.now();guarda();cima()};
app.addEventListener('click',async e=>{const b=e.target.closest('[data-cc]');if(!b||b.disabled)return;e.stopPropagation();const k=b.dataset.cc,v=b.dataset.v,id=b.dataset.t;
  if(k==='hub'||k==='bacen'){TELA=k;PV=null;EST=null;ABA='hoje';return cima()}
  if(k==='sedf'){location.hash='sedf';return}
  if(k==='tenta'){erro=false;return render()}
  if(!B)return;
  if(k==='aba'){ABA=v;return render()}
  if(k==='pv'){VOLTAR=window.scrollY;PV=v;ZERA=false;return cima()}
  if(k==='pvsai'){PV=null;render();window.scrollTo(0,VOLTAR);return}
  if(k.startsWith('pv')&&PV){const g=pvE(PV),x=B.provas.find(y=>y.id===PV);
    if(k==='pvm'){if(g.ok[id])return;if(g.r[id]===v)delete g.r[id];else g.r[id]=v;ZERA=false}
    if(k==='pvok')x.q.forEach(([n])=>{if(g.r[n])g.ok[n]=1});
    if(k==='pvzera'){if(!ZERA){ZERA=true;return render()}A.pv[PV]={r:{},ok:{}};ZERA=false}
    guarda();const y=window.scrollY;render();if(k==='pvok'||k==='pvzera')window.scrollTo(0,0);else window.scrollTo(0,y);return}
  if(k==='bloco'){VOLTAR=window.scrollY;EST=id;const g=est();if(g.i<0)g.rev=revisoes().length>0;else g.t0=Date.now();return cima()}
  if(k==='sai'){EST=null;render();window.scrollTo(0,VOLTAR);return}
  if(k==='mostra'){if((RAS[id]||'').trim().length<5)return toast('Escreva pelo menos uma frase.');CONF[id]=1;return render()}
  if(k==='confere')return abreApostila(UN[id],{rot:'Voltar'});
  const u=EST&&acha(EST),g=u&&est();
  if(u){const ps=passos(u),p=ps[g.i];
    if(k==='vai'){g.ids=escolhe(u);g.rids=escolheR(u);return passo(0)}if(k==='ant')return passo(Math.max(0,g.i-1));
    if(k==='prox'){if(p.k==='ensina'&&g.txt.trim().length<20)return toast('Escreva pelo menos uma frase completa.');return passo(Math.min(ps.length-1,g.i+1))}
    if(k==='apostila')return abreApostila(u,{pos:g.leu?0:g.pg||0,rot:'Terminei de ler',em:n=>{g.pg=n;guarda()},fim:()=>{g.leu=1;guarda();render()}});
    if(k==='livro')return abreSedf('sedf-'+b.dataset.l,v);
    if(k==='marca'){if(g.r[g.cur]!=null)return;g.r[g.cur]=+v;g.ver=1;guarda();return render()}
    if(k==='motivo'){g.mot[g.cur]=v;guarda();return render()}
    if(k==='segue'){g.cur=null;g.ver=0;guarda();return cima()}
    if(k==='real'){const q=RQ[g.rc];if(!q||g.rr[g.rc])return;g.rr[g.rc]=v;g.rv=1;const h=pvE(q.x.id);h.r[q.n]=v;h.ok[q.n]=1;guarda();return render()}
    if(k==='rsegue'){g.rc=null;g.rv=0;guarda();return cima()}
    if(k==='chk'){g.chk[v]=!g.chk[v];guarda();return render()}}
  if(ocup)return;ocup=true;b.disabled=true;
  try{
    if(k==='rev'){const h=hoje();ok(await sb.from('concurso_revisoes').insert({user_id:uid,concurso:CC,item_id:id,feito_em:h,resultado:v,resposta:(RAS[id]||'').trim()}));F[id].hist.push({data:h,r:v});delete RAS[id];delete CONF[id];cima()}
    if(k==='conclui'&&u){const z=conta(g),y=contaR(g),mot={};z.c+=y.c;z.e+=y.e;Object.values(g.mot).forEach(x=>mot[x]=(mot[x]||0)+1);
      const row={user_id:uid,concurso:CC,item_id:u.id,feito_em:hoje(),tipo:u.k||'conteudo',materia:u.m,titulo:u.t,certos:z.c,errados:z.e,respostas:g.r,motivos:mot,explicacao:g.txt.trim()},{error}=await sb.from('concurso_feitos').insert(row);
      if(error&&error.code!=='23505')throw error;if(error)await lerProgresso();else F[u.id]=linha({...row,criado_em:new Date().toISOString()});EST=null;ABA='hoje';guarda();toast('Bloco concluído!');cima()}
  }catch(x){console.warn(x);toast('Não salvou. Confira a internet e toque de novo.')}finally{ocup=false;b.disabled=false}
},{capture:true,signal});
app.addEventListener('input',e=>{const d=e.target.dataset||{};if(d.ens&&EST){est().txt=e.target.value;guarda()}else if(d.ras)RAS[d.ras]=e.target.value},{signal});
addEventListener('hashchange',()=>{if(location.hash!=='#concursos'){foco(false);EST=null;PV=null;TELA='hub';ABA='hoje'}},{signal});
const css=document.createElement('style');css.textContent=`
.cc-foco nav.tabs{display:none!important}.cc-y{color:var(--y)!important}
.cc-c{display:flex;align-items:center;gap:16px;width:100%;text-align:left;color:#fff;font:inherit;min-height:112px}.cc-c>svg{flex:none;color:var(--mut)}.cc-t{flex:1;min-width:0}.cc-t b{display:block;font-size:22px;letter-spacing:-.02em}.cc-t small{display:block;font-size:14px;line-height:1.4;color:var(--mut);margin-top:3px}
.cc-d{flex:none;width:72px;text-align:center}.cc-d b{display:block;font-size:32px;line-height:1;color:var(--y);letter-spacing:-.03em}.cc-d small{font-size:13px;color:var(--mut)}
.cc-l{text-align:left}.cc-l h3{font-size:18px;margin:22px 0 8px;color:var(--y)}.cc-l h3:first-child{margin-top:0}.cc-l ul,.cc-u{margin:0;padding-left:20px;font-size:16px;line-height:1.55;color:var(--par);text-align:left}.cc-l li+li,.cc-u li+li{margin-top:8px}.cc-l strong{color:#fff}.cc-l li{overflow-wrap:anywhere}.cc-l summary{cursor:pointer;font-weight:700;line-height:1.4;min-height:32px}.cc-l[open] summary{margin-bottom:14px}
.cc-m summary{cursor:pointer;list-style:none}.cc-m summary::-webkit-details-marker{display:none}.cc-m summary b{display:block;font-size:17px;line-height:1.3}.cc-m summary small{display:block;font-size:14px;margin:4px 0 10px}.cc-m .bar{display:block}.cc-m[open] summary{margin-bottom:16px}.cc-m .stack small{display:block;font-size:13px;line-height:1.45}.cc-m .stack>div+div{border-top:1px solid var(--soft);padding-top:12px}
.cc-q{font-size:17px;line-height:1.55;font-weight:500;margin:12px 0 16px;text-align:left;overflow-wrap:anywhere}.cc-o{display:grid;gap:8px}.cc-o button{display:flex;gap:12px;align-items:center;text-align:left;min-height:50px;padding:10px 14px;border-radius:16px;border:var(--vidroB);background:rgba(255,255,255,.05);color:#fff;font:inherit;font-size:16px;line-height:1.4}.cc-o b{flex:none;width:28px;height:28px;border-radius:50%;display:grid;place-items:center;background:rgba(255,255,255,.1);font-size:14px}.cc-o .ok{background:var(--y);color:var(--n)}.cc-o .er{background:var(--r)}.cc-o .ap{color:var(--mut)}
.cc-g p{margin:8px 0 0;font-size:16px;line-height:1.55;text-align:left}.cc-g .pl-b{margin-top:14px}.cc-e li{align-items:baseline}.cc-e b{font-size:15px}
.cc-p h3{margin:0 0 6px;font-size:18px;color:var(--y);display:flex;justify-content:space-between;gap:12px;align-items:baseline}.cc-p h3 small{color:var(--mut);font-size:14px;white-space:nowrap}.cc-pq{padding:10px 0}.cc-pq+.cc-pq{border-top:1px solid var(--soft)}.cc-pl{display:flex;align-items:center;gap:10px}.cc-pl>b{flex:none;width:30px;font-size:16px}.cc-pl>div{display:flex;gap:8px;flex:1}
.cc-pl button{flex:1;max-width:120px;min-width:0;min-height:44px;padding:0 4px;border-radius:14px;border:var(--vidroB);background:rgba(255,255,255,.05);color:#fff;font:inherit;font-size:15px;font-weight:700}.cc-pl .on{background:#fff;color:#0b0b12}.cc-pl .ok{background:var(--y);color:var(--n)}.cc-pl .er{background:var(--r)}.cc-pl .ap{color:var(--mut)}.cc-pq p{margin:8px 0 0 40px;font-size:15px;line-height:1.5;text-align:left;color:var(--par)}.cc-fx{position:sticky;bottom:calc(96px + env(safe-area-inset-bottom));z-index:5}`;document.head.appendChild(css);
return{tela,atualizar,sair(){vivo=false;foco(false);clearTimeout(TS);fim.abort();css.remove()},_:{gerar}}}
