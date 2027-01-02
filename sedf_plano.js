/* Plano de estudos da área SEDF: um bloco por dia, um passo por tela, com cronômetro. Este arquivo é só a lógica e a tela.
   O conteúdo (blocos, perguntas, temas e casos) fica cifrado em sedf/plano.bin. Usa o visual e as contas de data de plano.js. */
export default function criar(ctx){
const {sb,uid,B,Q,PL,cartao,comentario,registrar,ultimas,sims,simular,store,esc:E,render,toast,vale,ir,app,signal}=ctx;
const {soma,dsem,difd,espalha,porRevisoes,proximaRevisao}=window.MPPlano._,LV=window.MPLivros;
const UN=Object.fromEntries(PL.us.map(u=>[u.id,u])),AR={'Matemática':'ex','Português':'li','Estratégia':'es'},area=m=>AR[m]||m;
const SEM=['Dom','Seg','Ter','Qua','Qui','Sex','Sáb'],DIA=['domingo','segunda','terça','quarta','quinta','sexta','sábado'],MES=['Janeiro','Fevereiro','Março','Abril','Maio','Junho','Julho','Agosto','Setembro','Outubro','Novembro','Dezembro'],TEMPO=['','1h30','3h','4h30'];
const dm=s=>s.slice(8)+'/'+s.slice(5,7),dma=s=>dm(s)+'/'+s.slice(0,4),mx=(a,b)=>a>b?a:b;
const loc=n=>`${n.getFullYear()}-${String(n.getMonth()+1).padStart(2,'0')}-${String(n.getDate()).padStart(2,'0')}`,hojeL=()=>loc(new Date());
const tmp=m=>m>=60?`${Math.floor(m/60)}h${m%60?String(m%60).padStart(2,'0'):''}`:m+' min',sinal=n=>(n>0?'+':n<0?'−':'')+Math.abs(n);
const REAIS=[2018,2021,2022,2025];

/* ---------- cálculo do plano: função pura ---------- */
function gerar({base,prova,ciclos=1,folga=0,feitos={}}){
  const dias=[];for(let s=base;s<prova;s=soma(s,1))if(dsem(s)!==folga||s===soma(prova,-1))dias.push({data:s,tarefas:[],revisoes:[]});
  const N=dias.length,fora=[];if(!N)return{dias,fora,N};
  dias[N-1].fase='vespera';dias[N-1].tarefas.push({id:'vespera',tipo:'vespera',m:'Véspera',t:'Folha de revisão e descanso'});
  /* reta final: até 4 semanas, com uma prova real por semana e a correção no dia seguinte */
  const F=Math.min(24,Math.round((N-1)*.22)),fim=dias.slice(N-1-F,N-1),con=dias.slice(0,N-1-F);fim.forEach(d=>d.fase='final');con.forEach(d=>d.fase='conteudo');
  const ult=folga===6?5:6,cand=fim.map((d,i)=>i).filter(i=>dsem(fim[i].data)===ult&&i<fim.length-3).slice(-4),anos=REAIS.slice(-cand.length),cheio=new Set();
  if(cand.length)cand.forEach((i,k)=>{const a=anos[k];if(feitos['prova-'+a])return;fim[i].tarefas.push({id:'prova-'+a,tipo:'prova',m:'Prova real',t:`Prova da SEDF de ${a}, com relógio`,sim:'prova-'+a});cheio.add(i);
    fim[i+1].tarefas.push({id:'correcao-'+a,tipo:'correcao',m:'Correção',t:`Correção da prova de ${a}`,sim:'prova-'+a})});
  const giro=['erros','fracos','disc','erros','fracos','folha'];let g=0;
  const NM={erros:['Caderno de erros','Refaça as questões que você errou'],fracos:['Pontos fracos','Treino das matérias em que você mais erra'],disc:['Discursiva','Redação ou estudo de caso, à mão'],folha:['Revisão','Folha de revisão da véspera'],recup:['Respiro','Pendências e caderno de erros'],misto:['Treino misturado','Questões de todas as matérias, alternadas']};
  const ex=(k,d)=>({id:k+'-'+d.data+(d.tarefas.length?'-'+d.tarefas.length:''),tipo:k,m:NM[k][0],t:NM[k][1]});
  fim.forEach((d,i)=>{if(!cheio.has(i))while(d.tarefas.length<ciclos)d.tarefas.push(ex(giro[g++%giro.length],d))});
  /* conteúdo */
  const slots=con.flatMap(d=>Array.from({length:ciclos},()=>d)),R=slots.length,fazer=PL.us.filter(u=>!feitos[u.id]),X=Math.max(R-fazer.length,Math.round(R*.06)),K=Math.max(0,R-X);
  let fica=fazer;
  if(K<fazer.length){const teo=fazer.filter(u=>!u.o),tre=fazer.filter(u=>u.o).sort((a,b)=>b.n-a.n),s=new Set();
    if(K>=teo.length)[...teo,...tre.slice(0,K-teo.length)].forEach(u=>s.add(u));
    else{const por={},n={};teo.forEach(u=>(por[u.m]??=[]).push(u));Object.values(por).forEach(l=>l.sort((a,b)=>b.n-a.n));while(s.size<K){const m=Object.keys(por).filter(m=>por[m].length).sort((a,b)=>PL.peso[b]/((n[b]||0)+1)-PL.peso[a]/((n[a]||0)+1))[0];s.add(por[m].shift());n[m]=(n[m]||0)+1}}
    fica=fazer.filter(u=>s.has(u));fazer.forEach(u=>{if(!s.has(u))fora.push(u)})}
  const porM={},pos={};fica.forEach(u=>(porM[u.m]??=[]).push(u));for(const m in porM)pos[m]=0;
  const nX=R-fica.length,ini=Math.min(6,R>>3),esp=new Set(espalha(nX,Math.max(nX,R-ini)).map(k=>k+R-Math.max(nX,R-ini)));
  const c0=con[0]?.data||base,U={disc:soma(c0,-3),recup:c0,sim:soma(c0,-5)},INT={sim:7,disc:14,recup:16},ined=['ined-mat','ined-demais'].filter(i=>!feitos['sim-'+i]);
  const ordem=[];
  /* o simulado inédito de um livro só entra depois de toda a teoria dele */
  const teoria={'ined-mat':'mat','ined-demais':'demais'},pronto=s=>PL.us.every(u=>u.o||u.m==='Estratégia'||u.l!==teoria[s]||feitos[u.id]||fora.includes(u)||ordem.includes(u));
  slots.forEach((d,i)=>{
    if(esp.has(i)){const k=Object.keys(INT).filter(k=>k!=='sim'||ined.some(pronto)).map(k=>[difd(U[k],d.data)/INT[k],k]).filter(x=>x[0]>=1).sort((a,b)=>b[0]-a[0])[0]?.[1];
      if(k==='sim'){const s=ined.splice(ined.findIndex(pronto),1)[0],z=B.sims.find(x=>x.id===s);U.sim=d.data;d.tarefas.push({id:'sim-'+s,tipo:'simulado',m:'Simulado',t:z.nome,sim:s})}
      else if(k){U[k]=d.data;d.tarefas.push(ex(k,d))}else d.tarefas.push(ex(ordem.length>20&&i%2?'fracos':'misto',d));return}
    const ab=Object.keys(porM).filter(m=>pos[m]<porM[m].length);if(!ab.length){d.tarefas.push(ex('misto',d));return}
    const u3=ordem.slice(-2).map(u=>u.m),a1=ordem.length?area(ordem[ordem.length-1].m):'';
    const nota=m=>m==='Estratégia'?-1:(pos[m]+.5)/porM[m].length*(m==='Educação inclusiva e direitos'?.7:1)+(area(m)===a1?.3:0)+(u3.includes(m)?.15:0);
    const m=ab.sort((a,b)=>nota(a)-nota(b)||PL.peso[b]-PL.peso[a])[0],u=porM[m][pos[m]++],mix=[];
    for(let j=ordem.length-1;j>=0&&mix.length<2;j--)if(ordem[j].m!==m&&ordem[j].m!=='Estratégia'&&!ordem[j].o&&!mix.some(x=>x.m===ordem[j].m))mix.push(ordem[j]);
    ordem.push(u);d.tarefas.push({id:u.id,tipo:u.o?'treino':'conteudo',m,t:u.t,f:u.f,mix:mix.map(x=>x.id)})});
  /* não coube antes: vai para o começo da reta final */
  for(const d of fim){if(!ined.length)break;const k=d.tarefas.findIndex(t=>['erros','fracos'].includes(t.tipo));if(k<0)continue;const s=ined.shift();d.tarefas[k]={id:'sim-'+s,tipo:'simulado',m:'Simulado',t:B.sims.find(x=>x.id===s).nome,sim:s}}
  return{dias,fora,N}}
const carga=o=>gerar({...o,ciclos:1}).fora.some(u=>!u.o)?2:1;

/* ---------- dados ---------- */
let L=null,F={},P=null,C=1,erro='',MSG='',ABA='hoje',AJ=false,EST=null,RAS={},CONF={},ocup=false,TS=null,TB=null;
const mapa=l=>Object.fromEntries((l||[]).map(k=>[k,true])),op=()=>({base:L.base,prova:L.prova,folga:L.folga,feitos:mapa(L.ja)});
const linha1=f=>({em:f.feito_em,t:f.titulo,m:f.materia,tipo:f.tipo,rev:f.tipo==='conteudo',f:UN[f.item_id]?.f,c:f.certos,e:f.errados,b:f.brancos,hist:[]});
function monta(){C=L.ciclos||carga(op());P=gerar({...op(),ciclos:C});porRevisoes(P,F,hojeL(),C)}
const achaT=id=>P?.dias.flatMap(d=>d.tarefas).find(t=>t.id===id);
async function tudo(tab){const r=[];for(let i=0;;i+=1000){const{data,error}=await sb.from(tab).select('*').eq('user_id',uid).order(tab==='sedf_revisoes'?'id':'item_id').range(i,i+999);if(error)throw error;r.push(...data);if(data.length<1000)return r}}
async function carregar(){erro='';try{const[a,f,r]=await Promise.all([sb.from('sedf_plano').select('*').eq('user_id',uid).maybeSingle(),tudo('sedf_feitos'),tudo('sedf_revisoes')]);if(a.error)throw a.error;
    F={};f.forEach(x=>F[x.item_id]=linha1(x));r.forEach(x=>F[x.item_id]?.hist.push({data:x.feito_em,r:x.resultado}));L=a.data;
    if(!L){const h=hojeL(),n=await sb.from('sedf_plano').insert({user_id:uid,inicio:h,base:h,prova:B.prova}).select().single();if(n.error)throw n.error;L=n.data}
    const lo=store.get('sedf_and',null);if(lo&&lo.u===uid&&(lo.ts||0)>(L.andamento?.ts||0))L.andamento=lo;L.andamento=L.andamento?.b?L.andamento:{b:{}};
    monta()}catch(e){console.warn(e);erro='Não foi possível abrir o seu plano. Confira a internet e tente de novo.'}}
async function recalcula(msg,mud){const h=hojeL(),fh=Object.values(F).some(f=>f.em===h),{data,error}=await sb.from('sedf_plano').update({ciclos:L.ciclos,folga:L.folga,prova:L.prova,...mud,ja:Object.keys(F),base:fh?soma(h,1):h,atualizado_em:new Date().toISOString()}).eq('user_id',uid).select().single();
  if(error)throw error;const an=L.andamento;L=data;L.andamento=an;if(msg)MSG=msg;monta()}
/* REGRA do professor (01/01/2027): dia sem estudo NÃO recalcula o plano. O bloco fica pendente, na data dele, e pode ser feito quando der; os outros dias não mudam. Redistribuir só quando ele tocar no botão. */
const atrasos=()=>{const h=hojeL();return P.dias.filter(d=>d.data<h).flatMap(d=>d.tarefas.filter(t=>!F[t.id]).map(t=>({t,data:d.data})))};
/* fora de ordem, um treino pode vir antes da leitura: devolve o bloco que precisa ser feito antes */
function antesDe(t){if(est(t.id).i>=0)return null;if(t.tipo==='correcao')return F['prova-'+t.id.slice(9)]?null:achaT('prova-'+t.id.slice(9));
  if(t.tipo!=='treino')return null;const w=UN[t.id];if(doCap(w).some(lido))return null;return (TEO[w.l+'|'+w.c[0]]||[]).filter(i=>!F[i]).map(achaT).find(Boolean)||null}
/* andamento do bloco: fica na conta, para começar no iPad e continuar no celular */
const est=(id=EST)=>L.andamento.b[id]??={i:-1,r:{},mot:{},txt:'',feito:{},pos:{},chk:{}};
function guarda(){const a=L.andamento;a.ts=Date.now();a.u=uid;for(const k in a.b)if(F[k])delete a.b[k];store.set('sedf_and',a);clearTimeout(TS);TS=setTimeout(()=>sb.from('sedf_plano').update({andamento:a}).eq('user_id',uid).then(({error})=>error&&console.warn(error.message)),900)}

/* ---------- questões ---------- */
const reserva=new Set(B.sims.filter(s=>s.tipo==='inedito'||s.id==='prova-2025').flatMap(s=>s.ids)); /* inéditos e 2025 ficam guardados para os simulados */
const peso1=q=>q.y?0:q.f?.startsWith('SEDF')?1:!q.f?2:3;
(PL.semtexto||[]).forEach(i=>reserva.add(i)); /* falta o texto da prova: fora de contexto não dá para responder */
/* alguns itens inéditos continuam o anterior: mostra o anterior junto */
const QV=i=>{const q=Q.get(i),a=PL.antes?.[i]&&Q.get(PL.antes[i]);return a?{...q,x:'<strong>Item anterior da lista (pode estar certo ou errado):</strong> '+a.s}:q};
const POOL={};B.qs.forEach(q=>{if(!reserva.has(q.i))(POOL[q.l+'|'+q.tm]??=[]).push(q)});for(const k in POOL)POOL[k].sort((a,b)=>peso1(a)-peso1(b));
const doCap=u=>POOL[u.l+'|'+u.c[0]]||[];
/* REGRA: o plano só pergunta o que já foi lido. PL.parte liga a questão ao trecho, nos capítulos divididos; PL.depois são as que trazem algo além da leitura e só entram nos treinos */
const TEO={};PL.us.forEach(u=>{if(!u.o)(TEO[u.l+'|'+u.c[0]]??=[]).push(u.id)});
const DEPOIS=new Set(PL.depois||[]),lido=q=>{const p=PL.parte?.[q.i],us=p?[p]:TEO[q.l+'|'+q.tm];return !!us&&us.every(i=>F[i])};
const mistura=g=>g.flatMap(l=>l.map((x,i)=>[(i+.5)/l.length,x])).sort((a,b)=>a[0]-b[0]).map(x=>x[1]);
function escolhe(t){const u=ultimas(),usa=new Set(),ord=q=>!u.has(q.i)?0:u.get(q.i)===false?1:2,pega=(l,n)=>{const r=l.filter(q=>!usa.has(q.i)).map((q,i)=>[ord(q),i,q]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]).slice(0,n).map(x=>x[2]);r.forEach(q=>usa.add(q.i));return r};
  const err=()=>[...u].filter(([i,ok])=>!ok&&Q.has(i)&&!reserva.has(i)&&lido(Q.get(i))).map(([i])=>Q.get(i)),todas=()=>Object.values(POOL).map(l=>l.filter(lido)).filter(l=>l.length);
  const semente=[...t.id].reduce((a,c)=>(a*31+c.charCodeAt(0))%9973,7),gira=l=>l.map((_,i)=>l[(i*7+semente)%l.length]).filter((q,i,a)=>a.indexOf(q)===i);
  let g;const w=UN[t.id];
  if(t.tipo==='conteudo')g=[pega(doCap(w).filter(q=>(PL.parte?.[q.i]||w.id)===w.id&&!DEPOIS.has(q.i)),12),...(t.mix||[]).map(i=>pega(doCap(UN[i]).filter(q=>lido(q)&&!DEPOIS.has(q.i)),3))];
  else if(t.tipo==='treino')g=[pega(doCap(w).filter(lido),35)];
  else if(t.tipo==='erros'||t.tipo==='recup'){const e=err();g=[pega(e,30)];if(e.length<10)g.push(...todas().map(l=>pega(gira(l),1)).slice(0,20))}
  else if(t.tipo==='fracos'){const m=todas().map(l=>{const f=l.filter(q=>u.has(q.i));return[f.length>=4?f.filter(q=>u.get(q.i)).length/f.length:9,l]}).filter(x=>x[0]<9).sort((a,b)=>a[0]-b[0]).slice(0,4);g=m.length?m.map(([,l])=>pega(l,Math.ceil(32/m.length))):todas().map(l=>pega(gira(l),1))}
  else g=todas().map(l=>pega(gira(l),2));
  return mistura(g).map(q=>q.i).slice(0,t.tipo==='conteudo'?18:35)}
/* a lista só é guardada depois que o bloco começa; v = versão da regra de escolha */
const ids=t=>{const g=est(t.id);if(g.i<0)return escolhe(t);if(!g.ids||g.v!==2||!g.ids.every(i=>Q.has(i))){g.ids=escolhe(t);g.v=2;if(g.cur&&!g.ids.includes(g.cur)){g.cur=null;g.ver=0}}return g.ids};
const placar=(g,l)=>{const v=l.filter(i=>g.r[i]),ok=v.filter(i=>g.r[i]===vale(Q.get(i))).length,b=v.filter(i=>g.r[i]==='-').length;return{ok,b,er:v.length-ok-b,n:v.length}};
const errosDe=t=>{const g=est(t.id);if(t.sim){const u=ultimas();return B.sims.find(s=>s.id===t.sim).ids.filter(i=>u.get(i)===false||g.mot[i])}return (g.ids||[]).filter(i=>g.r[i]&&g.r[i]!=='-'&&g.r[i]!==vale(Q.get(i)))};
const fezSim=t=>sims().find(s=>s.simulado===t.sim&&new Date(s.criado_em).getTime()>=(est(t.id).ini||0)-6e4);

/* ---------- passos ---------- */
const MOT={conteudo:'Não sabia o conteúdo',pegadinha:'Caí na pegadinha',leitura:'Li rápido demais',conta:'Errei a conta',chute:'Chutei'};
const FOLHA='Folha de revisão da véspera';
function passos(t){const g=est(t.id),p=[],u=UN[t.id],rev=()=>g.rev&&p.push({k:'rev',n:'Lembrar',min:10}),q=(m,e)=>ids(t).length&&p.push({k:'quest',n:'Questões',min:Math.max(5,Math.min(m,Math.round(ids(t).length*1.5/5)*5))},{k:'erros',n:'Entender os erros',min:e});
  if(t.tipo==='conteudo'){rev();p.push({k:'ler',n:'Ler',min:25,l:u.l,c:u.c,de:u.de,ate:u.ate},{k:'pausa',n:'Pausa',min:5});q(25,10);p.push({k:'ensina',n:'Ensinar',min:10,q:t.f})}
  else if(t.tipo==='prova')p.push({k:'sim',n:'Prova',min:B.sims.find(s=>s.id===t.sim).min});
  else if(t.tipo==='simulado')p.push({k:'sim',n:'Simulado',min:B.sims.find(s=>s.id===t.sim).min},{k:'erros',n:'Entender os erros',min:20});
  else if(t.tipo==='correcao'){rev();p.push({k:'erros',n:'Entender os erros',min:70})}
  else if(t.tipo==='disc'){const s=[...t.id].reduce((a,c)=>(a*31+c.charCodeAt(0))%9973,7),n=Math.floor(difd('2026-12-01',t.id.slice(5,15))/7),caso=n%2===0,l=caso?PL.casos:PL.temas,tema=l[(n>>1)%l.length];
    p.push({k:'texto',n:'Planejar',min:10,h:caso?'Estudo de caso: leia e planeje':'Redação: planeje antes de escrever',tema,l:caso?['Marquei o problema em cada item','Escolhi uma lei ou um autor para cada resposta','Defini a ação concreta: quem faz, como e quando']:['Escrevi a tese em uma frase','Escolhi três tópicos: problema, prática e condição','Tenho uma norma ou um autor para cada tópico'],ler:1},
     {k:'texto',n:'Escrever',min:60,h:'Escreva à mão, de caneta',tema,l:['Entre 20 e 30 linhas','Um exemplo real de sala de aula','Nenhum item do comando ficou sem resposta']},
     {k:'texto',n:'Conferir',min:15,h:'Confira como a banca confere',l:['Respondi a todo o comando','Citei norma ou autor em cada parágrafo de desenvolvimento','Revisei crase, concordância e vírgulas','Não usei termos como "portador de deficiência"','Passei de 20 linhas e não passei de 30'],ler:1})}
  else if(t.tipo==='folha'||t.tipo==='vespera'){if(t.tipo==='folha')rev();p.push({k:'ler',n:'Leis e pedagogia',min:20,l:'demais',c:[FOLHA]},{k:'ler',n:'Matemática',min:10,l:'mat',c:[FOLHA]});if(t.tipo==='folha')q(35,10);else p.push({k:'texto',n:'Mochila',min:10,h:'Deixe tudo pronto para amanhã',l:['Documento com foto','Caneta preta de material transparente','Endereço do local e horário de fechamento dos portões, conferidos no cartão da Quadrix','Água e lanche','Dormir cedo: nada de conteúdo novo']})}
  else{rev();q(60,15)}
  p.push({k:'fim',n:'Concluir',min:5});return p}
const total=t=>passos(t).reduce((s,p)=>s+p.min,0);
const revHoje=()=>(P.dias.find(x=>x.data===hojeL())?.revisoes||[]).filter(r=>!r.prev);

/* ---------- telas ---------- */
const SETA='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg>';
function cartaoT(t){const f=F[t.id];if(f)return `<article class="card pl-c"><div><div class="lbl pl-y">${E(t.m)}</div><h2>${E(t.t)}</h2></div><div class="row" style="justify-content:space-between;flex-wrap:wrap"><p style="margin:0"><b class="pl-y">Concluído.</b> ${f.c+f.e?`${f.c} certos, ${f.e} errados: saldo ${sinal(f.c-f.e)}.`:''}</p>${f.hist.length?'':`<button class="pill flat" data-sp="desfaz" data-t="${E(t.id)}">Desfazer</button>`}</div></article>`;
  const pre=antesDe(t);if(pre)return `<article class="card pl-c"><div><div class="lbl pl-y">${E(t.m)}</div><h2>${E(t.t)}</h2></div><p style="margin:0">Este bloco depende de outro, que está pendente: <b>${E(pre.t)}</b>.</p><button class="pill yel pl-go" data-sp="bloco" data-t="${E(pre.id)}">Fazer esse antes</button></article>`;
  const g=est(t.id);if(g.i<0)g.rev=revHoje().length>0;const ps=passos(t),dd=atrasos().find(x=>x.t.id===t.id)?.data;
  return `<article class="card pl-c"><div><div class="lbl pl-y">${dd?`Pendente de ${dm(dd)} · `:''}${E(t.m)}</div><h2>${E(t.t)}</h2></div><div class="pl-tr">${ps.map((p,k)=>`<span class="${k<g.i?'ok':k===g.i?'at':''}">${E(p.n)}</span>`).join('')}</div><button class="pill yel pl-go" data-sp="bloco" data-t="${E(t.id)}">${g.i>=0?`Continuar: ${E(ps[Math.min(g.i,ps.length-1)].n.toLowerCase())}`:`Começar · ${tmp(total(t))}`}</button></article>`}
/* pendentes: do mais antigo para o mais novo; os já começados aparecem acima, em "Continuar" */
function pendH(){const l=atrasos().filter(x=>!(L.andamento.b[x.t.id]?.i>=0));if(!l.length)return'';const row=x=>{const pre=antesDe(x.t);return `<button class="pl-lk" data-sp="bloco" data-t="${E((pre||x.t).id)}"><span><span class="lbl pl-y">${SEM[dsem(x.data)]}, ${dm(x.data)} · ${E(x.t.m)}</span><br>${E(x.t.t)}<br><small class="mut">${pre?`Antes, faça: ${E(pre.t)}`:tmp(total(x.t))}</small></span><i aria-hidden="true">${SETA}</i></button>`};
  return `<div class="card pl-c"><div><h2>${l.length===1?'1 bloco pendente':l.length+' blocos pendentes'}</h2><p style="margin:4px 0 0">Faça quando tiver um tempinho. Dá para parar no meio: o app guarda onde você ficou.</p></div>${l.slice(0,5).map(row).join('')}${l.length>5?`<details><summary style="min-height:44px;display:flex;align-items:center;cursor:pointer"><b>Ver os outros ${l.length-5}</b></summary><div class="stack">${l.slice(5).map(row).join('')}</div></details>`:''}<details><summary class="mut" style="min-height:44px;display:flex;align-items:center;cursor:pointer">Acumulou demais?</summary><p style="margin:0 0 10px">O app espalha os pendentes pelos próximos dias. As datas do plano mudam e, se não couber tudo, saem os blocos de menor peso.</p><button class="pill" data-sp="espalha" style="width:100%">Redistribuir a partir de hoje</button></details></div>`}
const linha=d=>`<div class="pl-d ln0"><time>${SEM[dsem(d.data)]}<br>${dm(d.data)}</time><div>${d.tarefas.map(t=>F[t.id]?`<div class="pl-lk mut"><span><span class="lbl pl-y">${E(t.m)}</span><br>${E(t.t)} (concluído)</span></div>`:`<button class="pl-lk" data-sp="bloco" data-t="${E(t.id)}"><span><span class="lbl pl-y">${E(t.m)}${d.data<hojeL()?' · pendente':''}</span><br>${E(t.t)}</span><i aria-hidden="true">${SETA}</i></button>`).join('')}${d.revisoes.length?`<div class="small mut">${d.revisoes.length===1?'1 revisão':d.revisoes.length+' revisões'}</div>`:''}</div></div>`;
const cartaoRev=(r,rest)=>{const f=F[r.id],c='sp-'+r.id;return `<div class="card pl-c"><div><div class="lbl pl-y">${E(f.m)}${rest>1?` · faltam ${rest}`:''}</div><h2 class="pl-qq">${E(f.f||f.t)}</h2></div>
${CONF[r.id]?`<div class="pl-re">${E(RAS[c])}</div><button class="pill lin" data-sp="confere" data-t="${E(r.id)}">Abrir a apostila e conferir</button><b>Como foi?</b><div class="pl-b">${[['acertei','Acertei'],['dificil','Mais ou menos'],['errei','Errei']].map(([v,n])=>`<button class="pill" data-sp="rev" data-t="${E(r.id)}" data-v="${v}">${n}</button>`).join('')}</div>`:
`<textarea class="pl-t" maxlength="6000" id="${E(c)}" aria-label="Sua resposta" placeholder="Escreva o que você lembra, sem consultar.">${E(RAS[c])}</textarea><div class="msg" id="${E(c)}-m" role="alert"></div><button class="pill yel pl-go" data-sp="mostra" data-t="${E(r.id)}">Já respondi</button><button class="pill flat" data-sp="branco" data-t="${E(r.id)}">Não lembro</button>`}</div>`};
function hojeH(){const h=hojeL(),d=P.dias.find(x=>x.data===h),meio=P.dias.flatMap(x=>x===d?[]:x.tarefas).filter(t=>!F[t.id]&&L.andamento.b[t.id]?.i>=0).map(cartaoT).join(''),fh=Object.entries(F).filter(([k,f])=>f.em===h&&!d?.tarefas.some(t=>t.id===k));
  const rv=revHoje(),solto=rv.length&&!d?.tarefas.some(t=>!F[t.id])?`<h2 class="sec" style="margin-bottom:0">Revisão de hoje</h2>${cartaoRev(rv[0],rv.length)}`:'';
  const px=P.dias.find(x=>x.data>h);
  const pend=pendH();
  return meio+solto+(d?d.tarefas.map(cartaoT).join(''):`<div class="card pl-c"><h2>${fh.length?'Por hoje é só':'Hoje é folga'}</h2><p style="margin:0">${px?`O próximo bloco é ${DIA[dsem(px.data)]}, ${dm(px.data)}.`:''}</p></div>`+(px&&!pend?`<div class="card">${linha(px)}</div>`:''))+pend+(fh.length?`<div class="card pl-c"><h2>Concluído hoje</h2>${fh.map(([,f])=>`<div><span class="lbl pl-y">${E(f.m)}</span><br>${E(f.t)}</div>`).join('')}</div>`:'')}
function mapaH(){const h=hojeL(),por={};P.dias.forEach(d=>por[d.data]=d);const ini=P.dias[0]?.data||h,cel=[];for(let a=soma(ini,-((dsem(ini)+6)%7));a<L.prova;a=soma(a,1)){const d=por[a];let c='v';if(d)c=d.tarefas.every(x=>F[x.id])?'ok':d.tarefas.some(x=>x.sim&&x.tipo!=='correcao')?'pr':d.fase==='conteudo'?'':'f';cel.push(`<i class="${c}${a===h?' h':''}"${d&&a<h&&c!=='ok'?' style="background:#FF9AA8"':''}></i>`)}
  const n=Math.ceil(cel.length/7);return `<div role="img" aria-label="Mapa do plano: ${P.dias.length} dias de estudo, uma coluna por semana"><div class="pl-map" style="grid-template-columns:repeat(${Math.max(n,17)},minmax(0,1fr))">${cel.join('')}</div></div><div class="pl-leg"><span><i></i>Conteúdo e treino</span><span><i class="f"></i>Reta final</span><span><i class="pr"></i>Simulado</span><span><i class="ok"></i>Concluído</span>${atrasos().length?'<span><i style="background:#FF9AA8"></i>Pendente</span>':''}</div>`}
function tela(){window.MPPlano.css();const top=`<div class="top"><h1 style="font-size:32px">Meu plano SEDF</h1><button class="pill" data-sd="home">Voltar</button></div>`;
  if(erro||!P)return top+`<div class="card empty"><h2 style="font-size:24px">${erro?'O plano não abriu':'Montando o seu plano…'}</h2>${erro?`<p>${erro}</p><button class="pill yel" data-sp="tenta">Tentar de novo</button>`:''}</div>`;
  if(EST){const t=achaT(EST);if(t&&!F[EST])return estudo(t);EST=null}
  const h=hojeL(),nU=PL.us.filter(u=>F[u.id]).length,s=Object.values(F).reduce((a,f)=>a+f.c-f.e,0),g={};P.dias.forEach(x=>(g[x.data.slice(0,7)]??=[]).push(x));
  const teo=P.fora.filter(u=>!u.o).length,tr=P.fora.length-teo;
  return top+(MSG?`<div class="card yel pl-av" role="status"><b>${E(MSG)}</b><button class="pill yel" data-sp="ok">Entendi</button></div>`:'')+`<div class="pl-g"><div class="pl-lado"><div class="card pl-c"><div class="pl-n"><div><b>${Math.max(0,difd(h,L.prova))}</b><span>dias até a prova</span></div><div><b>${nU}/${PL.us.length}</b><span>blocos de conteúdo</span></div><div><b>${sinal(s)}</b><span>saldo nas questões do plano</span></div></div>${mapaH()}
<p class="small mut" style="margin:0">Prova objetiva em ${dma(L.prova)}. ${P.fora.length?`Em ${TEMPO[C]} por dia ficam de fora ${[teo?(teo===1?'1 capítulo':teo+' capítulos'):'',tr?(tr===1?'1 treino extra':tr+' treinos extras'):''].filter(Boolean).join(' e ')}. Aumente a carga para caber tudo.`:'Cabem todos os capítulos e treinos.'} A prova de 2025 fica guardada para o último simulado.</p>
<button class="pill" data-sp="ajuste" aria-expanded="${AJ}">${AJ?'Fechar ajustes':'Ajustar carga e folga'}</button>${AJ?`<div><div class="small mut pl-r">Estudo por dia</div><div class="seg">${[1,2,3].map(n=>`<button class="${C===n?'on':''}" aria-pressed="${C===n}" data-sp="carga" data-v="${n}">${TEMPO[n]}</button>`).join('')}</div><div class="small mut pl-r" style="margin-top:12px">Dia de folga da semana</div><div class="seg pl-f">${SEM.map((s,i)=>`<button class="${L.folga===i?'on':''}" aria-pressed="${L.folga===i}" data-sp="folga" data-v="${i}">${s}</button>`).join('')}</div></div>`:''}</div></div>
<div><div class="seg pl-s" role="group" aria-label="Visão do plano">${[['hoje','Hoje'],['semana','Semana'],['tudo','Completo']].map(([k,t])=>`<button class="${ABA===k?'on':''}" aria-pressed="${ABA===k}" data-sp="aba" data-v="${k}">${t}</button>`).join('')}</div>${ABA==='hoje'?`<h2 class="sec" style="margin-top:4px">${DIA[dsem(h)][0].toUpperCase()+DIA[dsem(h)].slice(1)}, ${dma(h)}</h2>`:''}<div class="stack">${h>=L.prova?'<div class="card pl-c"><h2>O dia da prova chegou</h2><p style="margin:0">Boa prova, professor!</p></div>':ABA==='hoje'?hojeH():ABA==='semana'?`<div class="card stack">${P.dias.filter(x=>x.data>=h&&x.data<soma(h,7)).map(linha).join('')}</div>`:Object.entries(g).map(([k,l],i)=>`<details class="card pl-m" ${k===h.slice(0,7)?'open':''}><summary><b>${MES[+k.slice(5)-1]} de ${k.slice(0,4)}</b><span class="small mut">${l.length} dias</span></summary><div class="stack">${l.map(linha).join('')}</div></details>`).join('')}</div></div></div>`}

function estudo(t){const g=est(),ps=passos(t);if(g.i>=ps.length)g.i=ps.length-1;const d=P.dias.find(x=>x.tarefas.includes(t)),h=hojeL();
  if(g.i<0)return `<div class="pl-f1"><button class="pill" data-sp="sai">Voltar</button></div><div class="pl-in"><div class="lbl pl-y">${E(t.m)}</div><h1>${E(t.t)}</h1><p>${ps.length} passos, ${tmp(total(t))} no total. É só seguir a tela.</p>${d&&d.data>h?`<p class="pl-y">Este bloco está marcado para ${dm(d.data)}. Fazendo hoje, você adianta.</p>`:''}<ol class="pl-li">${ps.map(p=>`<li><span>${E(p.n)}</span><em>${tmp(p.min)}</em></li>`).join('')}</ol><button class="pill yel pl-go" data-sp="vai">Começar agora</button></div>`;
  const p=ps[g.i],lb=x=>`<div class="lbl pl-y">Passo ${g.i+1} de ${ps.length} · ${E(x||p.n)}</div>`,tit=(a,b)=>lb()+`<h1>${a}</h1>${b?`<p>${b}</p>`:''}`,prox=(n,off)=>`<button class="pill ${off||'yel'} pl-go" data-sp="prox">${n||'Próximo passo'}</button>`;let c='';
  if(p.k==='rev'){const l=revHoje();c=l.length?tit('Responda de cabeça','Sem abrir a apostila.')+cartaoRev(l[0],l.length):tit('Revisões em dia')+prox()}
  else if(p.k==='ler'){const ok=g.feito[g.i];c=tit(t.tipo==='conteudo'?E(t.t):'Leia a folha de revisão','O app abre só o trecho de hoje. Anote só o que você não sabia ou o que a banca costuma trocar.')+`<button class="pill ${ok?'lin':'yel'} pl-go" data-sp="ler">${ok?'Abrir de novo':g.pos[g.i]?'Continuar a leitura':'Começar a ler'}</button>`+(ok?prox('Já li. Próximo passo'):'')}
  else if(p.k==='pausa')c=tit('Pausa','Levante, beba água e descanse os olhos.')+prox('Voltei. Próximo passo');
  else if(p.k==='quest'){const l=ids(t),z=placar(g,l);if(!g.cur||(g.r[g.cur]&&!g.ver))g.cur=l.find(i=>!g.r[i]);
    if(!g.cur)c=tit(`Saldo ${sinal(z.ok-z.er)}`,`${z.ok} certos, ${z.er} errados e ${z.b} em branco. Na prova, cada erro tira um ponto.`)+prox();
    else{const q=QV(g.cur),r=g.r[g.cur],ok=r===vale(q);c=lb(`Questão ${l.indexOf(g.cur)+1} de ${l.length}`)+cartao(q,r,'spMarca',r!=null)+(r!=null?`<div class="fb" style="background:${ok?'var(--y)':'var(--r)'};color:${ok?'var(--n)':'#fff'}"><div style="flex:1"><div style="font-weight:800;font-size:26px;letter-spacing:-.03em">${ok?'Acertou!':'Errou'}</div><div class="small" style="font-weight:700">Saldo do bloco: ${sinal(z.ok-z.er)}</div></div><button class="pill ${ok?'dark':'yel'}" data-sp="segue" style="min-height:52px;font-size:16px">${z.n<l.length?'Próxima':'Terminar'}</button></div>${comentario(q)}`:`<button class="pill flat" data-sp="pula" style="width:100%">Deixar em branco</button>`)+(z.n>=l.length*.6&&z.n<l.length?`<button class="pill flat" data-sp="prox" style="width:100%">Parar por aqui e ver os erros</button>`:'')}}
  else if(p.k==='erros'){const l=errosDe(t),k=l.find(i=>!g.mot[i]);if(!l.length)c=tit('Nenhum erro para revisar')+prox();else if(!k)c=tit('Erros entendidos','Eles voltam no caderno de erros.')+prox();
    else{const q=QV(k),r=g.r[k]||(vale(q)==='C'?'E':'C');c=tit(`Por que você errou? <small>${l.indexOf(k)+1} de ${l.length}</small>`)+cartao(q,r,'',true)+comentario(q)+`<div class="pl-b">${Object.entries(MOT).map(([m,n])=>`<button class="pill" data-sp="motivo" data-t="${E(k)}" data-v="${m}">${n}</button>`).join('')}</div>`+(l.length>12?prox('Parar por aqui','flat'):'')}}
  else if(p.k==='ensina')c=tit(E(p.q),'Escreva como se explicasse para um colega que vai fazer a mesma prova.')+`<textarea class="pl-t" id="sp-txt" maxlength="8000" aria-label="Sua explicação" style="min-height:170px">${E(g.txt)}</textarea><div class="msg" id="sp-m" role="alert"></div>`+prox();
  else if(p.k==='sim'){const s=fezSim(t);c=tit(E(t.t),s?`Entregue: ${s.certos} certos, ${s.errados} errados e ${s.brancos} em branco. Saldo ${sinal(s.certos-s.errados)}.`:'Celular no silencioso e sem consulta. Na dúvida total, deixe em branco. O gabarito só aparece na entrega.')+(s?prox():`<button class="pill yel pl-go" data-sp="sim">${g.ini?'Continuar':'Começar'}</button>`)}
  else if(p.k==='texto')c=tit(p.h)+(p.tema?`<div class="card yel"><b style="font-size:17px;line-height:1.5">${E(p.tema)}</b></div>`:'')+`<div class="pl-ch">${p.l.map((x,j)=>{const on=g.chk[g.i+'-'+j];return `<button data-sp="marca" data-v="${g.i}-${j}" aria-pressed="${!!on}" class="${on?'on':''}"><i></i><span>${E(x)}</span></button>`}).join('')}</div>`+(p.ler?`<button class="pill lin pl-go" data-sp="modelo">Ver roteiro e modelos</button>`:'')+prox();
  else{const z=placar(g,g.ids||[]);c=tit('Bloco terminado',(z.n?`Saldo ${sinal(z.ok-z.er)} em ${z.n} questões. `:'')+(t.tipo==='conteudo'?'Este assunto volta amanhã, em 7 dias e em 30 dias.':''))+`<div class="msg" id="sp-m" role="alert"></div><button class="pill yel pl-go" data-sp="conclui">Salvar e concluir</button>`}
  return `<div class="pl-f1"><button class="pill" data-sp="sai">Sair</button><div class="pl-pg" role="img" aria-label="Passo ${g.i+1} de ${ps.length}">${ps.map((_,k)=>`<i class="${k<g.i?'ok':k===g.i?'at':''}"></i>`).join('')}</div><span class="pl-clk" role="timer" aria-label="Tempo deste passo"></span></div><div class="pl-in">${c}<p class="pl-tz" id="sp-tz" hidden>O tempo deste passo acabou. Termine o que está fazendo e siga.</p></div>${g.i?'<button class="pill flat" data-sp="ant" style="width:100%;margin-top:14px">Voltar um passo</button>':''}`}

/* ---------- cronômetro ---------- */
const mmss=s=>{const h=Math.floor(s/3600);return(h?h+':'+String(Math.floor(s/60)%60).padStart(2,'0'):Math.floor(s/60))+':'+String(s%60).padStart(2,'0')};
function bate(){const g=EST&&L?.andamento.b[EST],t=g&&achaT(EST);if(!t||g.i<0||!g.t0)return;const p=passos(t)[g.i];if(!p)return;const s=Math.round(p.min*60-(Date.now()-g.t0)/1000),z=s<=0;document.querySelectorAll('.pl-clk').forEach(e=>{e.textContent=z?'Tempo!':mmss(s);e.classList.toggle('z',z)});const m=document.getElementById('sp-tz');if(m)m.hidden=!z}
/* chamado a cada desenho da área: foco esconde o menu e liga o relógio */
function depois(qual){const f=!!EST&&!!P&&(qual==='plano'||qual==='sim')&&location.hash==='#sedf';document.body.classList.toggle('sp-foco',f);clearInterval(TB);TB=null;if(f){setTimeout(bate,0);TB=setInterval(bate,1000)}}
const barra=()=>EST&&passos(achaT(EST)||{id:EST,tipo:'erros'})[est().i]?.k==='sim'?`<div class="pl-f1"><button class="pill yel" data-sp="volta">Voltar ao bloco</button><span style="flex:1"></span><span class="pl-clk" role="timer"></span></div>`:'';

/* ---------- ações ---------- */
const topo=()=>{render();window.scrollTo(0,0)},passo=i=>{const g=est();g.i=i;g.t0=Date.now();guarda();topo()};
const aviso=(id,s)=>{const m=document.getElementById(id);if(m){m.textContent=s;m.style.color='#FF9AA8'}};
const abre=(l,c,o)=>{LV.abrir('sedf-'+l,null,{so:c,...o});bate()};
app.addEventListener('click',async e=>{const b=e.target.closest('[data-sp],[data-sd=spMarca]');if(!b)return;e.stopPropagation();const k=b.dataset.sp||'spMarca',v=b.dataset.v,id=b.dataset.t;
  if(k==='abrir'){EST=null;ABA='hoje';return ir('plano')}
  if(k==='tenta'){erro='';render();await carregar();return render()}
  if(!P)return;
  if(k==='aba'){ABA=v;return render()}if(k==='ok'){MSG='';return render()}if(k==='ajuste'){AJ=!AJ;return render()}
  if(k==='bloco'){const t=achaT(id);if(!t)return;EST=id;const g=est();if(g.i<0)g.rev=revHoje().length>0;else if(passos(t)[g.i]?.k!=='sim')g.t0=Date.now();guarda();return ir('plano')}
  if(k==='sai'){EST=null;return topo()}if(k==='volta')return ir('plano');
  if(k==='mostra'||k==='branco'){const c='sp-'+id;if(k==='branco')RAS[c]='Não lembrei desta vez.';if((RAS[c]||'').trim().length<10)return aviso(c+'-m','Escreva pelo menos uma frase.');CONF[id]=1;return render()}
  if(k==='confere'){const u=UN[id];return u&&abre(u.l,u.c,{de:u.de,ate:u.ate,rot:'Conferi'})}
  const t=EST&&achaT(EST),g=t&&est(),ps=t&&passos(t),p=t&&ps[g.i];
  if(t){
    if(k==='vai')return passo(0);if(k==='ant')return passo(Math.max(0,g.i-1));
    if(k==='prox'){if(p.k==='ensina'&&g.txt.trim().length<20)return aviso('sp-m','Escreva pelo menos uma frase completa.');return passo(Math.min(ps.length-1,g.i+1))}
    if(k==='ler'){const i=g.i;return abre(p.l,p.c,{de:p.de,ate:p.ate,pos:g.pos[i]||0,rot:'Terminei de ler',em:n=>{g.pos[i]=n;guarda()},fim:()=>{g.feito[i]=1;g.pos[i]=0;passo(i+1)}})}
    if(k==='modelo')return abre('demais',['Provas discursivas: redação e estudo de caso'],{rot:'Voltar ao bloco'});
    if(k==='spMarca'){if(p.k!=='quest'||g.r[g.cur]||b.disabled)return;g.r[g.cur]=v;g.ver=1;registrar([[Q.get(g.cur),v]],'banco');guarda();return render()}
    if(k==='pula'){g.r[g.cur]='-';g.cur=null;g.ver=0;guarda();return topo()}
    if(k==='segue'){g.cur=null;g.ver=0;guarda();return topo()}
    if(k==='motivo'){g.mot[id]=v;guarda();return topo()}
    if(k==='marca'){g.chk[v]=!g.chk[v];guarda();return render()}
    if(k==='sim'){g.ini??=Date.now();guarda();return simular(t.sim)}}
  if(ocup)return;ocup=true;b.disabled=true;
  try{
    if(k==='espalha'){await recalcula('Pronto: os pendentes foram espalhados a partir de hoje.');render()}
    if(k==='carga'){await recalcula(`Plano recalculado para ${TEMPO[+v]} por dia.`,{ciclos:+v});render()}
    if(k==='folga'){await recalcula(`Plano recalculado com folga ${+v===0||+v===6?'no':'na'} ${DIA[+v]}.`,{folga:+v});render()}
    if(k==='desfaz'){const{error}=await sb.from('sedf_feitos').delete().eq('user_id',uid).eq('item_id',id);if(error)throw error;delete F[id];monta();render()}
    if(k==='rev'){const h=hojeL(),c='sp-'+id,{error}=await sb.from('sedf_revisoes').insert({user_id:uid,item_id:id,feito_em:h,resultado:v,resposta:(RAS[c]||'').trim()});if(error)throw error;F[id].hist.push({data:h,r:v});delete RAS[c];delete CONF[id];monta();topo()}
    if(k==='conclui'&&t){if(t.tipo==='conteudo'&&g.txt.trim().length<20)return aviso('sp-m','Falta o passo de ensinar. Volte um passo e escreva uma frase.');
      const s=t.sim&&t.tipo!=='correcao'?fezSim(t):null;if(t.sim&&t.tipo!=='correcao'&&!s)return aviso('sp-m','Falta entregar o simulado. Volte um passo.');
      const z=placar(g,g.ids||[]),mot={};Object.values(g.mot).forEach(x=>mot[x]=(mot[x]||0)+1);
      const row={user_id:uid,item_id:t.id,feito_em:hojeL(),tipo:t.tipo,materia:t.m,titulo:t.t.slice(0,400),certos:s?s.certos:z.ok,errados:s?s.errados:z.er,brancos:s?s.brancos:z.b,explicacao:g.txt.trim(),motivos:mot};
      const{error}=await sb.from('sedf_feitos').insert(row);if(error&&error.code!=='23505')return aviso('sp-m','Não salvou. Confira a internet e toque de novo.');
      if(error)await carregar();else{F[t.id]=linha1(row);monta()}EST=null;ABA='hoje';guarda();toast('Bloco concluído!');topo()}
  }catch(x){console.warn(x);toast('Não deu certo. Confira a internet e tente de novo.')}finally{ocup=false;b.disabled=false}
},{capture:true,signal});
app.addEventListener('input',e=>{const i=e.target.id||'';if(i==='sp-txt'&&EST){est().txt=e.target.value;guarda()}else if(i.startsWith('sp-'))RAS[i]=e.target.value},{signal});
addEventListener('hashchange',()=>{if(location.hash!=='#sedf'){EST=null;depois('')}},{signal});
let ULT=hojeL();document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&hojeL()!==ULT&&P&&!EST){ULT=hojeL();monta();if(location.hash==='#sedf')render()}},{signal});

/* cartão na entrada da área */
function inicio(){window.MPPlano.css();if(erro||!P)return `<button class="card dark row press" style="width:100%;text-align:left;margin-top:14px" data-sp="abrir"><b style="flex:1">Meu plano de estudos</b></button>`;
  const h=hojeL(),d=P.dias.find(x=>x.data===h),t=d?.tarefas.find(x=>!F[x.id]);return `<h2 class="sec">Plano de hoje</h2>${t?cartaoT(t):`<div class="card"><b>${d?'Bloco de hoje concluído.':'Hoje é folga.'}</b></div>`}${(n=>n?`<p class="small mut" style="margin:10px 0 0">${n===1?'1 bloco pendente espera':n+' blocos pendentes esperam'} por você no plano.</p>`:'')(atrasos().length)}<button class="pill" data-sp="abrir" style="width:100%;margin-top:10px">Ver o plano completo</button>`}
return{tela,inicio,depois,barra,carregar,foco:()=>!!EST,sair(){clearInterval(TB);clearTimeout(TS);document.body.classList.remove('sp-foco')},_:{gerar}}}
