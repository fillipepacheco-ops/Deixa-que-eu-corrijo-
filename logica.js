/* Laboratório de Lógica: treino interativo de conectivos, tabela-verdade, negação, equivalência e argumento.
   Tela cheia própria, aberta por concursos.js. Não tem conteúdo de concurso cifrado: tudo aqui é gerado na hora.
   Ideia central, igual à da apostila: V vale 1 e F vale 0. Cada conectivo é um personagem e uma conta.
   dados = {n:{chave:[sequência,certas,erradas]}, dias:[aaaa-mm-dd]}; salva(dados) grava em concurso_andamento.dados.lg. */
export default function abrirLogica({dados,salva,hoje,ini,fim}){
const L=dados&&dados.n?dados:{n:{},dias:[]},R=n=>Math.floor(Math.random()*n),um=a=>a[R(a.length)],mist=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=R(i+1);[a[i],a[j]]=[a[j],a[i]]}return a},vf=x=>x?'V':'F';
const PARES=[[1,1],[1,0],[0,1],[0,0]];
/* os cinco personagens: placa, partes ligada/desligada, pergunta, função, conta e a razão de cada linha (VV, VF, FV, FF) */
const C={
e:{s:'e',b:'∧',n:'O chefe exigente',pl:'Traga o RG <b>e</b> o CPF.',p:['Trouxe o RG','Não trouxe o RG'],q:['Trouxe o CPF','Não trouxe o CPF'],per:'A pessoa é atendida?',f:(a,b)=>a&b,so:'Só é V quando <b>tudo</b> é V.',ct:(a,b)=>`O menor entre ${a} e ${b} é <b>${a&b}</b>.`,
 pq:['Trouxe os dois documentos. O chefe atende.','Faltou o CPF. O chefe exige os dois.','Faltou o RG. O chefe exige os dois.','Não trouxe nada. Nem conversa.']},
ou:{s:'ou',b:'∨',n:'O porteiro camarada',pl:'Entra quem tiver crachá <b>ou</b> convite.',p:['Tem crachá','Não tem crachá'],q:['Tem convite','Não tem convite'],per:'A pessoa entra?',f:(a,b)=>a|b,so:'Só é F quando <b>tudo</b> é F.',ct:(a,b)=>`O maior entre ${a} e ${b} é <b>${a|b}</b>.`,
 pq:['Tem os dois. Claro que entra.','O crachá já basta.','O convite já basta.','Não tem nada. O porteiro barra.']},
xou:{s:'ou... ou',b:'⊻',n:'O cardápio do dia',pl:'<b>Ou</b> carne, <b>ou</b> frango. Só um.',p:['Pediu carne','Não pediu carne'],q:['Pediu frango','Não pediu frango'],per:'O pedido vale?',f:(a,b)=>a^b,so:'É V quando os dois são <b>diferentes</b>.',ct:(a,b)=>`${a} e ${b} são diferentes? ${a^b?'Sim':'Não'}: <b>${a^b}</b>.`,
 pq:['Quis os dois. O cardápio só deixa um.','Escolheu um só. Pedido certo.','Escolheu um só. Pedido certo.','Não escolheu nada. Falta um prato.']},
se:{s:'se... então',b:'→',n:'A promessa',pl:'<b>Se</b> você passar, <b>então</b> eu pago o churrasco.',p:['Você passou','Você não passou'],q:['O tio pagou','O tio não pagou'],per:'A promessa ficou de pé?',f:(a,b)=>+(a<=b),so:'Só é F com <b>V e depois F</b>.',ct:(a,b)=>`${a} ≤ ${b}? ${a<=b?'Sim':'Não'}: <b>${+(a<=b)}</b>.`,
 pq:['Você passou, e ele pagou. Homem de palavra.','Você passou, e ele não pagou. Promessa quebrada: é o único caso de mentira.','Você não passou, e ele pagou mesmo assim. Foi generoso, não mentiu.','Você não passou, e ele não pagou. Não devia nada: não mentiu.']},
sse:{s:'se e somente se',b:'↔',n:'Os gêmeos',pl:'A luz acende <b>se e somente se</b> o botão está apertado.',p:['Botão apertado','Botão solto'],q:['Luz acesa','Luz apagada'],per:'Está funcionando?',f:(a,b)=>+(a===b),so:'É V quando os dois são <b>iguais</b>.',ct:(a,b)=>`${a} e ${b} são iguais? ${a===b?'Sim':'Não'}: <b>${+(a===b)}</b>.`,
 pq:['Apertou, e acendeu. Andam juntos.','Apertou, e não acendeu. Tem defeito.','Acendeu sozinha. Tem defeito.','Ninguém apertou, e está apagada. Tudo certo.']}};
const KS=Object.keys(C),lin=(a,b)=>PARES.findIndex(x=>x[0]===a&&x[1]===b);
/* frases simples para negar e equivaler: [afirma, nega] */
const FR=[['Ana estuda','Ana não estuda'],['Beto viaja','Beto não viaja'],['chove','não chove'],['a rua molha','a rua não molha'],['Lia canta','Lia não canta'],['o cofre abre','o cofre não abre'],['o alarme toca','o alarme não toca'],['Rui trabalha','Rui não trabalha'],['o prazo venceu','o prazo não venceu'],['Eva foi promovida','Eva não foi promovida'],['o sistema caiu','o sistema não caiu'],['Caio pagou a conta','Caio não pagou a conta']];
const GR=[['técnico','é concursado','os técnicos são concursados','são concursados'],['contrato','foi pago','os contratos foram pagos','foram pagos'],['processo','tem prazo','os processos têm prazo','têm prazo'],['servidor','chegou cedo','os servidores chegaram cedo','chegaram cedo']];
const M=s=>s[0].toUpperCase()+s.slice(1);

/* ---------- memória: o que errou volta mais ---------- */
const nota=(k,ok)=>{const x=L.n[k]??=[0,0,0];x[0]=ok?Math.min(9,x[0]+1):0;x[ok?1:2]++;const h=hoje();if(!L.dias.includes(h))L.dias=[...L.dias,h].slice(-120);salva(L)};
const forca=k=>L.n[k]?.[0]||0,peso=k=>{const x=L.n[k];return !x?3:x[0]===0?6:x[0]<3?3:1};
const sorteia=(l,n)=>{const s=[],q=[...l];while(s.length<n&&q.length){let t=q.reduce((a,k)=>a+peso(k),0)*Math.random(),i=0;for(;i<q.length-1&&(t-=peso(q[i]))>0;i++);s.push(q.splice(i,1)[0])}return mist(s)};
const domina=c=>PARES.reduce((a,_,i)=>a+Math.min(2,forca(c+i)),0)/8;

/* ---------- perguntas ---------- */
function pConectivo(k){const c=C[k.slice(0,-1)],i=+k.slice(-1),[a,b]=PARES[i],r=c.f(a,b),abs=forca(k)>=2&&R(2);
  return{k,t:c.n,e:abs?`<div class="lg-pl">p <b>${c.s}</b> q</div>`:`<div class="lg-pl">${c.pl}</div>`,f:abs?[[`p é ${vf(a)}`,a],[`q é ${vf(b)}`,b]]:[[c.p[1-a],a],[c.q[1-b],b]],per:abs?'O resultado é':c.per,o:['V','F'],g:r?0:1,vfs:1,c:`${c.pq[i]}<br>Na conta: ${c.ct(a,b)}<br>${c.so}`}}
function pPresente(k){const t={pe:[C.e,1,0,'O e verdadeiro entrega tudo: as duas partes são V.'],pou:[C.ou,0,3,'O ou falso entrega tudo: as duas partes são F.'],pse:[C.se,0,1,'Só existe um jeito de quebrar a promessa: a primeira V e a segunda F.']}[k],[c,v,i,x]=t;
  return{k,t:'De trás para a frente',e:`<div class="lg-pl">${c.pl}</div>`,f:[],per:`Sabe-se que o resultado foi <b>${vf(v)}</b>. O que aconteceu?`,o:PARES.map(([a,b])=>`${c.p[1-a]}. ${c.q[1-b]}.`),g:i,c:x}}
const dois=()=>{const [x,y]=mist(FR).slice(0,2),a=R(4)?0:1,b=R(4)?0:1;return[[x[a],x[1-a]],[y[b],y[1-b]]]};
function pNega(k){const [p,q]=dois(),se=(a,b)=>`Se ${a}, então ${b}.`,e=(a,b)=>M(`${a} e ${b}.`),ou=(a,b)=>M(`${a} ou ${b}.`);let en,o,c;
  if(k==='nse'){en=se(p[0],q[0]);o=[e(p[0],q[1]),se(p[1],q[1]),ou(p[1],q[0]),se(q[1],p[1])];c='<b>MANÉ</b>: <b>ma</b>ntém <b>e</b> <b>ne</b>ga. A primeira fica igual, entra o <b>e</b>, a segunda é negada. O <b>se</b> some.'}
  if(k==='ne'){en=e(p[0],q[0]);o=[ou(p[1],q[1]),e(p[1],q[1]),ou(p[0],q[0]),e(p[0],q[1])];c='<b>Nega, troca, nega.</b> Para desmentir os dois juntos, basta faltar um: o <b>e</b> vira <b>ou</b>.'}
  if(k==='nou'){en=ou(p[0],q[0]);o=[e(p[1],q[1]),ou(p[1],q[1]),e(p[0],q[0]),se(p[0],q[0])];c='<b>Nega, troca, nega.</b> O porteiro só barra quem não tem nenhum dos dois: o <b>ou</b> vira <b>e</b>.'}
  if(k==='ntodo'||k==='nnen'||k==='nalg'){const g=um(GR),T=`Todo ${g[0]} ${g[1]}.`,N=`Nenhum ${g[0]} ${g[1]}.`,A=`Algum ${g[0]} ${g[1]}.`,AN=`Algum ${g[0]} não ${g[1]}.`;
    [en,o,c]={ntodo:[T,[AN,N,A,`Todo ${g[0]} não ${g[1]}.`],'Para desmentir <b>todo</b>, basta <b>um</b> que fure: <b>algum não</b>.'],nnen:[N,[A,T,AN,`Só um ${g[0]} ${g[1]}.`],'Para desmentir <b>nenhum</b>, basta achar <b>um</b>: algum.'],nalg:[A,[N,AN,T,`Só um ${g[0]} ${g[1]}.`],'Para desmentir <b>algum</b>, não pode haver nenhum: <b>nenhum</b>.']}[k]}
  return{k,t:'Máquina de negar',e:`<div class="lg-pl">${en}</div>`,f:[],per:'Qual é a <b>negação</b>?',o,g:0,mx:1,c}}
function pEqui(k){const [p,q]=dois(),se=(a,b)=>`Se ${a}, então ${b}.`,e=(a,b)=>M(`${a} e ${b}.`),ou=(a,b)=>M(`${a} ou ${b}.`);let en,o,c;
  if(k==='qinv'){en=se(p[0],q[0]);o=[se(q[1],p[1]),se(q[0],p[0]),se(p[1],q[1]),e(p[0],q[1])];c='<b>Inverte e nega</b>, as duas coisas. Só inverter ou só negar está errado. Na conta: p ≤ q é o mesmo que 1 − q ≤ 1 − p.'}
  if(k==='qney'){en=se(p[0],q[0]);o=[ou(p[1],q[0]),ou(p[0],q[0]),e(p[1],q[0]),e(p[0],q[1])];c='<b>NEYMAR</b>: <b>ne</b>ga a primeira, põe o <b>ou</b>, <b>ma</b>ntém a segunda.'}
  if(k==='qou'){en=ou(p[0],q[0]);o=[se(p[1],q[0]),se(p[0],q[0]),se(p[0],q[1]),e(p[1],q[1])];c='NEYMAR ao contrário: <b>nega</b> a primeira e escreve <b>se</b>. Sem crachá? Então tem convite.'}
  return{k,t:'Outro jeito de dizer',e:`<div class="lg-pl">${en}</div>`,f:[],per:'Qual frase é <b>equivalente</b>?',o,g:0,mx:1,c}}
function pArg(k){const [p,q]=dois(),se=`Se ${p[0]}, então ${q[0]}.`,ou=M(`${p[0]} ou ${q[0]}.`),X='Não dá para saber';let pr,per,g,c;
  if(k==='afr'){pr=[se,M(p[0])+'.'];per=q;g=0;c='Começo verdadeiro empurra para a <b>frente</b>: 1 ≤ q, então q = 1.'}
  if(k==='atr'){pr=[se,M(q[1])+'.'];per=p;g=1;c='Fim falso empurra para <b>trás</b>: p ≤ 0, então p = 0.'}
  if(k==='afi'){pr=[se,M(q[0])+'.'];per=p;g=2;c='Fim verdadeiro não diz nada do começo: p ≤ 1 aceita 0 e 1. O tio pode ter sido generoso.'}
  if(k==='ani'){pr=[se,M(p[1])+'.'];per=q;g=2;c='Começo falso não diz nada do fim: 0 ≤ q aceita 0 e 1.'}
  if(k==='aou'){pr=[ou,M(p[1])+'.'];per=q;g=0;c='No ou, alguém tem de estar lá. Se um saiu, sobra o outro.'}
  if(k==='acad'){const [x,y,z]=mist(FR).slice(0,3);pr=[`Se ${x[0]}, então ${y[0]}.`,`Se ${y[0]}, então ${z[1]}.`,M(z[0])+'.'];per=x;g=1;c=`Comece pela peça solta: ${z[0]}. O fim da segunda premissa é falso: ${y[1]}. O fim da primeira é falso: ${x[1]}.`}
  return{k,t:'Efeito dominó',e:`<div class="lg-pr">${pr.map(x=>`<div>${x}</div>`).join('')}</div>`,f:[],per:'Então, o que é certo?',o:[M(per[0])+'.',M(per[1])+'.',X],g,c}}
const GRUPO={con:KS.flatMap(c=>[0,1,2,3].map(i=>c+i)),pre:['pe','pou','pse'],neg:['ne','nou','nse','ntodo','nnen','nalg'],equ:['qinv','qney','qou'],arg:['afr','atr','afi','ani','aou','acad']};
const faz=k=>GRUPO.con.includes(k)?pConectivo(k):GRUPO.pre.includes(k)?pPresente(k):GRUPO.neg.includes(k)?pNega(k):GRUPO.equ.includes(k)?pEqui(k):pArg(k);
const RODA={con:()=>sorteia([...GRUPO.con,...GRUPO.pre],10),neg:()=>[...sorteia(GRUPO.neg,5),...sorteia(GRUPO.equ,3)],arg:()=>[...sorteia(GRUPO.arg.slice(0,5),5),...Array(2).fill('acad')],
  dia:()=>{const pronto=KS.every(c=>domina(c)>=.5);return pronto?[...sorteia([...GRUPO.con,...GRUPO.pre],3),...sorteia(GRUPO.neg,2),...sorteia(GRUPO.equ,1),...sorteia(GRUPO.arg,2)]:sorteia([...GRUPO.con,...GRUPO.pre],8)}};

/* ---------- tabela-verdade montada coluna por coluna ---------- */
const N=(x)=>({k:'n',a:x,t:`¬${x.k==='p'||x.k==='n'?x.t:`(${x.t})`}`}),P=t=>({k:'p',t}),O=(k,a,b)=>({k,a,b,t:`${par(a)} ${C[k].b} ${par(b)}`}),par=x=>x.k==='p'||x.k==='n'?x.t:`(${x.t})`;
const p=P('p'),q=P('q'),r=P('r');
const TABS=[[1,O('e',p,q)],[1,O('ou',p,q)],[1,O('se',p,q)],[1,O('sse',p,q)],[2,O('se',p,N(q))],[2,O('ou',N(p),q)],[2,O('e',O('se',p,q),N(q))],[2,N(O('e',p,q))],[2,O('se',O('e',p,q),p)],[3,O('se',O('e',p,q),r)],[3,O('ou',p,O('e',q,r))],[3,O('se',O('ou',p,q),r)]];
const vale=(x,v)=>x.k==='p'?v[x.t]:x.k==='n'?1-vale(x.a,v):C[x.k].f(vale(x.a,v),vale(x.b,v));
const colunas=x=>{const o=[];(function a(y){if(y.k==='p')return;a(y.a);if(y.b)a(y.b);if(!o.some(z=>z.t===y.t))o.push(y)})(x);return o};
const letras=x=>[...new Set(x.t.match(/[pqr]/g))].sort();
function novaTab(i){const x=TABS[i][1],l=letras(x),n=2**l.length,ls=[...Array(n)].map((_,k)=>Object.fromEntries(l.map((c,j)=>[c,1-(k>>(l.length-1-j)&1)])));return{i,x,l,ls,cs:colunas(x),at:0,m:{},er:null,ok:false,fal:0}}

/* ---------- telas ---------- */
let T='casa',Q=[],pos=0,res=null,cert=0,extra=0,ord=null,CH='se',SW=[1,1],TB=null;
const el=document.createElement('div');el.className='lgk';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label','Laboratório de Lógica');
const topo=(t,v)=>`<header><button data-lg="${v}">${v==='sai'?'Fechar':'Voltar'}</button><b>${t}</b></header>`;
const lamp=v=>`<div class="lg-lamp ${v?'on':''}" role="img" aria-label="${v?'Verdadeiro':'Falso'}"><svg viewBox="0 0 24 24" width="38" height="38" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.3 1.1 2.2h5c0-.9.4-1.6 1.1-2.2A6 6 0 0 0 12 3z"/></svg><span>${v?'V':'F'}</span></div>`;
function casa(){const d=L.dias.length,h=L.dias.includes(hoje()),it=(k,n,s)=>`<button class="lg-it" data-lg="${k}"><b>${n}</b><span>${s}</span></button>`;
  return topo('Laboratório de Lógica','sai')+`<main><p class="lg-in">V vale 1. F vale 0. Cada conectivo é um personagem.</p>
<button class="lg-dia" data-lg="roda" data-v="dia"><b>Treino do dia</b><span>${h?'Feito hoje. Pode repetir.':'8 perguntas, uns 3 minutos'}${d?` · ${d} ${d===1?'dia':'dias'} de treino`:''}</span></button>
<h2>Entender</h2>${it('chave','Interruptores','Mexa nas duas chaves e veja a lâmpada. Comece por aqui.')}${it('tabs','Montar a tabela','Uma coluna por vez, com correção na hora.')}
<h2>Praticar</h2>${it('roda" data-v="con','Conectivos','10 perguntas. O que você erra volta mais.')}${it('roda" data-v="neg','Negar e equivaler','MANÉ, NEYMAR e inverte e nega.')}${it('roda" data-v="arg','Efeito dominó','O que dá e o que não dá para concluir.')}
<h2>Quanto você já domina</h2><div class="lg-dm">${KS.map(c=>`<div><span>${C[c].n}<small>${C[c].s}</small></span><i><u style="width:${Math.round(100*domina(c))}%"></u></i></div>`).join('')}</div></main>`}
function chave(){const c=C[CH],[a,b]=SW,v=c.f(a,b),sw=(j,x,t)=>`<button class="lg-sw ${x?'on':''}" role="switch" aria-checked="${!!x}" data-lg="sw" data-v="${j}"><i></i><span>${t[1-x]}</span><b>${x}</b></button>`;
  return topo('Interruptores','casa')+`<main><div class="lg-tb" role="group" aria-label="Conectivo">${KS.map(k=>`<button data-lg="per" data-v="${k}" class="${k===CH?'on':''}" aria-pressed="${k===CH}">${C[k].s}</button>`).join('')}</div>
<h1>${c.n}</h1><div class="lg-pl">${c.pl}</div>${sw(0,a,c.p)}${sw(1,b,c.q)}<div class="lg-re"><div>${c.per}</div>${lamp(v)}</div>
<div class="lg-ex"><p>${c.pq[lin(a,b)]}</p><p>Na conta: ${c.ct(a,b)}</p></div>
<table class="lg-t"><thead><tr><th>p</th><th>q</th><th>p ${c.b} q</th></tr></thead><tbody>${PARES.map(([x,y])=>`<tr class="${x===a&&y===b?'at':''}">${[x,y,c.f(x,y)].map(z=>`<td class="${z?'v':'f'}">${vf(z)}</td>`).join('')}</tr>`).join('')}</tbody></table><p class="lg-so">${c.so}</p></main>`}
function tabs(){return topo('Montar a tabela','casa')+`<main>${[[1,'Uma conta só'],[2,'Duas contas'],[3,'Três letras']].map(([n,t])=>`<h2>${t}</h2><div class="lg-g">${TABS.map(([m,x],i)=>m===n?`<button class="lg-fx ${L.n['t'+i]?.[1]?'ok':''}" data-lg="tab" data-v="${i}">${x.t}</button>`:'').join('')}</div>`).join('')}<p class="lg-in">∧ é e. ∨ é ou. → é se... então. ↔ é se e somente se. ¬ é não.</p></main>`}
function tab(){const z=TB,c=z.cs[z.at],dica=c&&(c.k==='n'?`<b>${c.t}</b>: vire o interruptor de ${par(c.a)}. V vira F, e F vira V.`:`<b>${c.t}</b>: ${C[c.k].n.toLowerCase()}. Olhe ${par(c.a)} e ${par(c.b)}. ${C[c.k].so}`),us=c?[c.a?.t,c.b?.t]:[];
  return topo(z.x.t,'tabs')+`<main>${z.ok?'':`<div class="lbl">Coluna ${z.at+1} de ${z.cs.length}</div><div class="lg-ex"><p>${dica}</p></div>`}<div class="lg-ro"><table class="lg-t m"><thead><tr>${z.l.map(x=>`<th class="${us.includes(x)?'us':''}">${x}</th>`).join('')}${z.cs.slice(0,z.at+1).map((x,j)=>`<th class="${j===z.at&&!z.ok?'at':us.includes(x.t)?'us':''}">${x.t}</th>`).join('')}</tr></thead><tbody>${z.ls.map((v,i)=>`<tr>${z.l.map(x=>`<td class="${v[x]?'v':'f'} ${us.includes(x)?'us':''}">${vf(v[x])}</td>`).join('')}${z.cs.slice(0,z.at).map(x=>`<td class="${vale(x,v)?'v':'f'} ${us.includes(x.t)?'us':''}">${vf(vale(x,v))}</td>`).join('')}${z.ok?'':(()=>{const m=z.m[i];return `<td><button data-lg="cel" data-v="${i}" class="${m==null?'':m?'v':'f'} ${z.er?.includes(i)?'er':''}" aria-label="Linha ${i+1}">${m==null?'?':vf(m)}</button></td>`})()}</tr>`).join('')}</tbody></table></div>
${z.ok?(()=>{const n=z.ls.filter(v=>vale(z.x,v)).length,t=z.ls.length;return `<div class="lg-ex"><h1>Tabela pronta</h1><p>${n===t?'Só deu V: é uma <b>tautologia</b>.':n===0?'Só deu F: é uma <b>contradição</b>.':`${n} de ${t} linhas são V. É uma <b>contingência</b>.`}</p>${z.x.k==='se'&&n<t?'<p>Viu? O F só apareceu onde a primeira parte é V e a segunda é F.</p>':''}</div><button class="lg-go" data-lg="tab" data-v="${(z.i+1)%TABS.length}">Próxima tabela</button>`})()
:`${z.er?`<div class="lg-ex er" role="status"><p>${z.er.length===1?'Uma linha não bateu':`${z.er.length} linhas não bateram`}. Veja a linha ${z.er[0]+1}: ${(()=>{const v=z.ls[z.er[0]];if(c.k==='n')return `${par(c.a)} é ${vf(vale(c.a,v))}. Virando, dá <b>${vf(1-vale(c.a,v))}</b>.`;const a=vale(c.a,v),b=vale(c.b,v);return `${par(c.a)} é ${vf(a)} e ${par(c.b)} é ${vf(b)}. ${C[c.k].ct(a,b)} Dá <b>${vf(C[c.k].f(a,b))}</b>.`})()}</p></div>`:'<p class="lg-in">Toque em cada <b>?</b>. Um toque: V. Dois: F.</p>'}<button class="lg-go" data-lg="conf" ${z.ls.every((_,i)=>z.m[i]!=null)?'':'disabled'}>Conferir coluna</button>`}</main>`}
function roda(){if(pos>=Q.length){const pc=cert/Q.length;return topo('Resultado','casa')+`<main><h1>${cert} de ${Q.length}</h1><p class="lg-in">${pc===1?'Tudo certo. O mecanismo entrou.':pc>=.7?'Muito bom. O que você errou vai voltar mais vezes.':'É assim que se aprende. O que você errou vai voltar mais vezes. Passe nos Interruptores e tente de novo.'}</p><button class="lg-go" data-lg="roda" data-v="${RD}">Jogar de novo</button>${ini?'<button class="lg-go s" data-lg="sai">Terminei</button>':'<button class="lg-go s" data-lg="casa">Voltar ao laboratório</button>'}</main>`}
  const x=Q[pos];return topo(`${pos+1} de ${Q.length}`,'casa')+`<main><div class="lg-pg"><i style="width:${100*(pos+(res!=null))/Q.length}%"></i></div><div class="lbl">${x.t}</div>${x.e}${x.f.length?`<div class="lg-fa">${x.f.map(([t,v])=>`<div class="${v?'v':'f'}"><b>${vf(v)}</b>${t}</div>`).join('')}</div>`:''}<h1 class="q">${x.per}</h1><div class="lg-op ${x.vfs?'vf':''}">${ord.map(o=>`<button data-lg="op" data-v="${o}" ${res!=null?'disabled':''} class="${res==null?'':o===x.g?'ok':o===res?'er':'ap'}">${x.o[o]}</button>`).join('')}</div>${res!=null?`<div class="lg-ex ${res===x.g?'':'er'}" role="status"><h3>${res===x.g?'Isso!':'Ainda não.'}</h3><p>${x.c}</p></div><button class="lg-go" data-lg="seg">${pos+1<Q.length?'Próxima':'Ver resultado'}</button>`:''}</main>`}
let RD='dia';
const pinta=c=>{const y=el.querySelector('main')?.scrollTop||0;el.innerHTML={casa,chave,tabs,tab,roda}[T]();if(!c)el.querySelector('main').scrollTop=y};
const abreQ=()=>{res=null;if(pos<Q.length){const n=Q[pos].o.length;ord=Q[pos].mx?mist([...Array(n).keys()]):[...Array(n).keys()]}};
const comeca=v=>{RD=v;T='roda';let l=RODA[v]();Q=l.map(faz);pos=0;cert=0;extra=0;abreQ()};
const sai=()=>{document.removeEventListener('keydown',tec);removeEventListener('hashchange',sai);document.body.style.overflow=ov;el.remove();css.remove();fim?.()},tec=e=>{if(e.key==='Escape')sai()};
el.addEventListener('click',e=>{const b=e.target.closest('[data-lg]');e.stopPropagation();if(!b||b.disabled)return;const k=b.dataset.lg,v=b.dataset.v;
  if(k==='sai')return sai();
  if(k==='casa'||k==='tabs'||k==='chave'){T=k;return pinta(1)}
  if(k==='per'){CH=v;SW=[1,1];return pinta(1)}
  if(k==='sw'){SW[v]=1-SW[v];pinta();el.querySelector(`[data-lg=sw][data-v="${v}"]`)?.focus();return}
  if(k==='tab'){TB=novaTab(+v);T='tab';return pinta(1)}
  if(k==='cel'){const m=TB.m[v];TB.m[v]=m==null?1:1-m;TB.er=null;pinta();el.querySelector(`[data-lg=cel][data-v="${v}"]`)?.focus();return}
  if(k==='conf'){const z=TB,c=z.cs[z.at],er=z.ls.map((x,i)=>vale(c,x)===z.m[i]?-1:i).filter(i=>i>=0);
    if(er.length){z.er=er;z.fal++;return pinta()}z.m={};z.er=null;z.at++;if(z.at>=z.cs.length){z.ok=true;nota('t'+z.i,true)}return pinta(1)}
  if(k==='roda'){comeca(v);return pinta(1)}
  if(k==='op'){res=+v;const x=Q[pos],ok=res===x.g;if(ok)cert++;nota(x.k,ok);if(!ok&&extra<3&&!Q.slice(pos+1).some(y=>y.k===x.k)){extra++;Q.push(faz(x.k))}pinta();el.querySelector('[data-lg=seg]')?.scrollIntoView({block:'nearest'});return}
  if(k==='seg'){pos++;abreQ();return pinta(1)}});
const css=document.createElement('style');css.textContent=`
.lgk{position:fixed;inset:0;z-index:9100;display:flex;flex-direction:column;background:radial-gradient(80% 40% at 100% 0%,rgba(8,134,148,.5),transparent 72%),var(--bg);color:#fff;font-family:inherit;--v:#5BE0A6;--f:#FF9AA8}
.lgk header{display:flex;align-items:center;gap:14px;padding:calc(12px + env(safe-area-inset-top)) 16px 12px}.lgk header b{font-size:17px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lgk button{font:inherit;color:#fff;cursor:pointer;-webkit-tap-highlight-color:transparent}.lgk button:focus-visible{outline:3px solid var(--y);outline-offset:2px}.lgk header button{min-height:44px;padding:0 16px;border-radius:12px;border:var(--vidroB);background:rgba(255,255,255,.07);font-weight:700;font-size:15px}
.lgk main{flex:1;overflow:auto;-webkit-overflow-scrolling:touch;padding:6px 16px calc(32px + env(safe-area-inset-bottom));width:100%;max-width:680px;margin:0 auto;display:flex;flex-direction:column;gap:12px}.lgk main>*{flex:none}
.lgk h1{margin:4px 0 0;font-size:27px;line-height:1.2;letter-spacing:-.02em;text-wrap:balance}.lgk h1.q{font-size:21px;font-weight:600}.lgk h2{margin:14px 0 0;font-size:16px;color:var(--y)}.lgk h3{margin:0 0 4px;font-size:18px}.lgk p{margin:0;font-size:16px;line-height:1.5;text-align:left}.lgk p+p{margin-top:8px}.lgk .lbl{color:var(--y);font-size:14px;font-weight:700}.lg-in{color:var(--par)}
.lg-dia,.lg-it{display:block;width:100%;text-align:left;border-radius:16px;padding:16px 18px;border:var(--vidroB);background:var(--vidro)}.lgk .lg-dia{background:var(--y);color:var(--n);border:0}.lg-dia b,.lg-it b{display:block;font-size:19px}.lg-dia span,.lg-it span{display:block;margin-top:3px;font-size:15px;line-height:1.4}.lg-it span{color:var(--par)}
.lg-dm{display:grid;gap:12px}.lg-dm div{display:grid;grid-template-columns:1fr 110px;gap:14px;align-items:center;font-size:16px}.lg-dm small{display:block;font-size:13px;color:var(--mut)}.lg-dm i{height:8px;border-radius:8px;background:rgba(255,255,255,.14);overflow:hidden}.lg-dm u{display:block;height:100%;background:var(--y)}
.lg-tb{display:flex;gap:8px;overflow-x:auto;padding:4px 0 6px;scrollbar-width:none}.lg-tb button{flex:none;min-height:44px;padding:0 15px;border-radius:12px;border:var(--vidroB);background:rgba(255,255,255,.06);font-weight:700;font-size:15px}.lg-tb .on{background:var(--y);color:var(--n)}
.lg-pl{padding:16px 18px;border-radius:14px;background:#FFF8E6;color:#17252B;font-size:19px;line-height:1.4;font-weight:500}.lg-pl b{color:#0B6B84}
.lg-sw{display:flex;align-items:center;gap:14px;width:100%;min-height:62px;padding:8px 16px;text-align:left;border-radius:14px;border:var(--vidroB);background:rgba(255,255,255,.05);font-size:17px!important}.lg-sw i{flex:none;width:56px;height:32px;border-radius:32px;background:rgba(255,154,168,.28);position:relative;transition:background .15s}.lg-sw i::after{content:'';position:absolute;top:4px;left:4px;width:24px;height:24px;border-radius:50%;background:#fff;transition:transform .15s}.lg-sw.on i{background:#1C9C69}.lg-sw.on i::after{transform:translateX(24px)}.lg-sw span{flex:1}.lg-sw b{font-size:22px;color:var(--f)}.lg-sw.on b{color:var(--v)}
.lg-re{display:flex;align-items:center;justify-content:space-between;gap:16px;font-size:18px;font-weight:700}.lg-lamp{display:flex;align-items:center;gap:8px;padding:10px 18px;border-radius:14px;color:var(--f);background:rgba(255,154,168,.12);font-size:28px;font-weight:800}.lg-lamp.on{color:#17252B;background:#FFD95A}
.lg-ex{padding:14px 16px;border-radius:14px;background:rgba(91,224,166,.12);border:1px solid rgba(91,224,166,.3)}.lg-ex.er{background:rgba(255,154,168,.12);border-color:rgba(255,154,168,.4)}.lg-so{font-weight:600}
.lg-t{border-collapse:separate;border-spacing:0 4px;width:100%;font-size:18px;text-align:center}.lg-t th{text-align:center;padding:8px 6px;font-size:16px;color:var(--mut);white-space:nowrap}.lg-t th.at{color:var(--y)}.lg-t td{padding:9px 6px;font-weight:800;background:rgba(255,255,255,.05)}.lg-t td:first-child{border-radius:10px 0 0 10px}.lg-t td:last-child{border-radius:0 10px 10px 0}.lgk .v{color:var(--v)}.lgk .f{color:var(--f)}.lg-t .at td{background:rgba(var(--yr),.22)}.lg-t th.us{color:#fff}.lg-t td.us{background:rgba(var(--yr),.16)}
.lg-t.m td{padding:4px 6px;height:52px}.lg-t.m button{width:52px;height:44px;border-radius:10px;border:2px solid rgba(var(--yr),.6);background:rgba(0,0,0,.2);font-size:18px;font-weight:800}.lg-t.m button.er{border-color:var(--f);background:rgba(255,154,168,.22)}.lg-ro{overflow-x:auto}
.lg-g{display:grid;grid-template-columns:1fr 1fr;gap:10px}.lg-fx{min-height:56px;border-radius:14px;border:var(--vidroB);background:rgba(255,255,255,.06);font-size:18px!important;font-weight:600}.lg-fx.ok{border:2px solid #5BE0A6}
.lg-pg{height:6px;border-radius:6px;background:rgba(255,255,255,.14);overflow:hidden}.lg-pg i{display:block;height:100%;background:var(--y)}
.lg-fa{display:grid;gap:8px}.lg-fa div{display:flex;gap:12px;align-items:center;font-size:17px;color:#fff}.lg-fa b{flex:none;width:34px;height:34px;border-radius:9px;display:grid;place-items:center;font-size:18px;background:rgba(255,154,168,.18);color:var(--f)}.lg-fa .v b{background:rgba(91,224,166,.18);color:var(--v)}
.lg-pr{display:grid;gap:6px}.lg-pr div{padding:12px 16px;border-radius:12px;background:#FFF8E6;color:#17252B;font-size:17px;line-height:1.4;font-weight:500}
.lg-op{display:grid;gap:10px}.lg-op.vf{grid-template-columns:1fr 1fr}.lg-op button{min-height:54px;padding:12px 16px;border-radius:14px;border:var(--vidroB);background:rgba(255,255,255,.07);font-size:17px;line-height:1.35;text-align:left}.lg-op.vf button{text-align:center;font-size:26px;font-weight:800}.lg-op .ok{background:#1C9C69}.lg-op .er{background:var(--r)}.lg-op .ap{color:var(--mut)}
.lg-go{width:100%;min-height:54px;border-radius:14px;border:0;background:var(--y);font-size:17px!important;font-weight:700!important}.lgk .lg-go{color:var(--n)}.lgk .lg-go.s{background:rgba(255,255,255,.08);color:#fff;border:var(--vidroB)}.lgk .lg-go:disabled{opacity:.45}
@media(prefers-reduced-motion:reduce){.lgk *{transition:none!important}}`;
document.head.appendChild(css);const ov=document.body.style.overflow;document.body.style.overflow='hidden';
if(ini==='chave')T='chave';else if(ini==='tabs')T='tabs';else if(RODA[ini])comeca(ini);
document.body.appendChild(el);pinta(1);document.addEventListener('keydown',tec);addEventListener('hashchange',sai);
return{fecha:sai,_:{C,TABS,vale,faz,GRUPO,letras}}}
