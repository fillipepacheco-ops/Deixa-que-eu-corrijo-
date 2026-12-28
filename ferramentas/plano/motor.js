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

/* intensivo (quem começa tarde): só os blocos que mais caem, no mínimo 3 por matéria, com as bases sempre dentro, e mais tempo para treinar */
const BASES=['matematica-04','fisica-01','quimica-06','quimica-11','quimica-13','biologia-03','sociologia-01','gramatica-14','literatura-02'];
function gerarPlano({base,prova,ciclos=1,folgas=[0],feitos={},intensivo=false}){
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
  const X=Math.max(R-fazer.length,Math.round(R*(intensivo?.15:.08))),K=Math.max(0,R-X);
  let fica=fazer;
  if(K<fazer.length){const semOf=fazer.filter(u=>!u.o);
    if(intensivo){const n={},s=new Set(),bs=u=>BASES.includes(u.id)?1:0,ord=[...semOf].sort((a,b)=>bs(b)-bs(a)||b.v-a.v);U.forEach(u=>{if(feitos[u.id])n[u.m]=(n[u.m]||0)+1});
      ord.forEach(u=>{if((bs(u)||(n[u.m]||0)<3)&&s.size<K){s.add(u);n[u.m]=(n[u.m]||0)+1}});ord.forEach(u=>{if(s.size<K)s.add(u)});fica=fazer.filter(u=>s.has(u))}
    else if(K>=semOf.length){const of=fazer.filter(u=>u.o).slice(0,K-semOf.length);const s=new Set([...semOf,...of]);fica=fazer.filter(u=>s.has(u))}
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
      else if(intensivo||s.c===0||!s.d.tarefas.length)s.d.tarefas.push({id:'treino-'+sg+(intensivo&&s.c?'-'+(s.c+1):''),tipo:'treino',t:'Treino misturado: as matérias em que você mais erra'});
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

  const vv=U.filter(u=>!u.o),sv=l=>l.reduce((a,u)=>a+u.v,0),cob=Math.round(100*sv(vv.filter(u=>feitos[u.id]||fica.includes(u)))/sv(vv));
  return{dias,fora,intensivo,resumo:{cob,N,conteudos:fica.length,obras:usaOb.length,provas:cand.length,redacoes:dias.flatMap(d=>d.tarefas).filter(t=>t.tipo==='redacao').length,final:fim.length?fim[0].data:null}};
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
/* começou tarde: nem em 3h por dia cabe tudo (8 blocos ou mais ficariam de fora) */
const eIntensivo=(o,c)=>c===2&&gerarPlano({...o,ciclos:2}).fora.filter(x=>x.tipo==='conteudo').length>=8;
