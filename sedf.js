/* Área de estudo SEDF: banco de questões da Quadrix, apostilas e simulados. Só abre para quem tem linha em public.sedf_acesso.
   Este arquivo é só a tela. O conteúdo fica em sedf/*.bin, cifrado, e a chave vem do banco, onde a regra de acesso (RLS)
   só entrega a linha do próprio usuário. Gerado por ferramentas/sedf_build.mjs. */
export default function abrirSedf(ctx){
const {uid,retorno,sb,app,base,chave,esc,store,render,esfera,donutMulti,legend,hbars,clock,toast,SVG,IC}=ctx;
const fimEscuta=new AbortController();
let PLN=null;
let B=null,Q=new Map(),carga=null,erro=false,vivo=true;
let resp=[],sims=[],tela=retorno?.sedf||'home',M=store.get('sedf_sim',null),L=store.get('sedf_lista',null),relogio=null;
const F=Object.assign({o:'todas',s:'todas'},store.get('sedf_filtro',{}));
const META=30;
const vale=q=>q.h||q.g;                       /* a lei mudou depois de algumas provas: corrige pela regra de hoje */
const CE={C:'Certo',E:'Errado'};
const pct=(a,n)=>n?Math.round(100*a/n):0;
const sinal=n=>(n>0?'+':n<0?'−':'')+Math.abs(n);
const salvaL=()=>store.set('sedf_lista',L),salvaM=()=>store.set('sedf_sim',M);

/* ---------- carga ---------- */
async function arquivo(nome,k){
  const u=base+'sedf/'+nome+'.bin',reserva=u.replace(/^https:\/\/cdn\.jsdelivr\.net\/gh\/([^@]+)@([^/]+)\//,'https://raw.githubusercontent.com/$1/$2/');
  const pega=x=>fetch(x).then(r=>{if(!r.ok)throw new Error('arquivo '+nome);return r.arrayBuffer()});
  const b=await pega(u).catch(()=>pega(reserva));
  const z=await crypto.subtle.decrypt({name:'AES-GCM',iv:b.slice(0,12)},k,b.slice(12));
  return new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).json()}
/* arrastar para atualizar: busca de novo só as respostas e os simulados feitos */
async function atualizar(){if(!B)return;await enviar();const [r,s]=await Promise.all(MEUS());resp=[...fila(),...r];sims=s;if(PLN&&!PLN.foco())await PLN.carregar()}
const MEUS=()=>[todas('sedf_respostas','questao,marcou,acertou,criado_em'),todas('sedf_simulados','simulado,certos,errados,brancos,duracao_seg,criado_em')];
async function todas(tabela,campos){const r=[];for(let i=0;;i+=1000){const {data,error}=await sb.from(tabela).select(campos).order('criado_em',{ascending:false}).order('id',{ascending:false}).range(i,i+999);if(error)throw error;r.push(...data);if(data.length<1000)return r}}
function carregar(){if(carga)return;erro=false;
  carga=(async()=>{const k=await crypto.subtle.importKey('raw',Uint8Array.from(atob(chave),c=>c.charCodeAt(0)),'AES-GCM',false,['decrypt']);
    await enviar();
    const [b,mat,dem,r,s,pl,mp]=await Promise.all([arquivo('banco',k),arquivo('mat',k),arquivo('demais',k),...MEUS(),arquivo('plano',k).catch(()=>null),import(base+'sedf_plano.js').catch(e=>{console.warn(e);return null})]);
    if(!vivo)return;
    B=b;Q=new Map(b.qs.map(q=>[q.i,q]));resp=[...fila(),...r];sims=s;
    if(L&&!L.ids.every(i=>Q.has(i))){L=null;salvaL()}
    if(M&&!(B.sims.some(x=>x.id===M.id)&&Object.keys(M.r).every(i=>Q.has(i)))){M=null;salvaM()}
    window.MPLivros.registrar([mat,dem].map(l=>({k:'sedf-'+l.k,e:'sedf',en:'SEDF 2027',t:l.t,a:l.a,html:l.html,capa:l.capa,c:l.k==='mat'?'#1BA65E':'#E72F77',treinar})));
    if(pl&&mp&&window.MPPlano&&!PLN){PLN=mp.default({sb,uid,B,Q,PL:pl,cartao,comentario,registrar,ultimas,sims:()=>sims,simular,store,esc,render,toast,vale,ir,app,signal:fimEscuta.signal});await PLN.carregar();if(!vivo)return}
    render();if(retorno?.livro?.startsWith('sedf-')){window.MPLivros.abrir(retorno.livro);retorno.livro=null}})().catch(e=>{console.warn(e);carga=null;erro=true;if(vivo)render()})}

/* ---------- respostas: guarda no aparelho e envia; se a internet cair, envia depois ---------- */
const fila=()=>store.get('sedf_pend',[]).slice().reverse();
let envio=Promise.resolve();
function enviar(){return envio=envio.then(async()=>{const p=store.get('sedf_pend',[]);if(!p.length)return;
  const {error}=await sb.from('sedf_respostas').insert(p);
  if(error){console.warn(error.message);return}
  store.set('sedf_pend',store.get('sedf_pend',[]).slice(p.length))}).catch(e=>console.warn(e))}
function registrar(itens,origem){const agora=new Date().toISOString();
  const rows=itens.map(([q,v])=>({questao:q.i,marcou:v,acertou:v===vale(q),origem,criado_em:agora}));if(!rows.length)return;
  resp.unshift(...rows.slice().reverse());store.set('sedf_pend',[...store.get('sedf_pend',[]),...rows]);enviar()}

/* ---------- contas ---------- */
function ultimas(){const m=new Map();for(const r of resp)if(!m.has(r.questao))m.set(r.questao,r.acertou);return m}
const erradas=u=>[...u].filter(([i,ok])=>!ok&&Q.has(i)).map(([i])=>i);
const doSimulado=()=>new Set(B.sims.filter(s=>s.tipo==='inedito').flatMap(s=>s.ids));
function doBanco(){const fora=doSimulado(),u=ultimas();
  return B.qs.filter(q=>!fora.has(q.i)&&(F.o==='todas'||(F.o==='provas'?q.y:F.o==='cargos'?q.f?.startsWith('SEDF'):F.o==='outras'?q.f&&!q.f.startsWith('SEDF'):F.o==='ineditas'?!q.y&&!q.f:q.y===+F.o))&&(F.s==='todas'||(F.s==='novas'?!u.has(q.i):u.get(q.i)===false)))}
const temas=qs=>{const m=new Map();qs.forEach(q=>{const k=q.a+'|'+q.tm;if(!m.has(k))m.set(k,[]);m.get(k).push(q)});return m};
const dias=()=>Math.max(0,Math.ceil((new Date(B.prova+'T00:00:00')-new Date(new Date().toDateString()))/864e5));

/* ---------- lista de questões ---------- */
function abrirLista(nome,ids,{volta=null,primeiro=null}={}){
  const mesma=L&&!L.fim&&L.nome===nome&&L.ids.length===ids.length&&ids.every(i=>L.ids.includes(i));
  if(!mesma)L={nome,ids,r:{},cur:ids[0],fim:false};
  L.volta=volta;
  if(primeiro){delete L.r[primeiro];L.cur=primeiro}else if(mesma&&L.cur in L.r)seguir();
  salvaL();ir('lista')}
function seguir(){const n=L.ids.length,i=L.ids.indexOf(L.cur);for(let k=1;k<=n;k++){const c=L.ids[(i+k)%n];if(!(c in L.r)){L.cur=c;return}}L.fim=true}
function treinar({lista,sim,q,volta}){if(sim)simular(sim);else{const l=B.listas[lista];abrirLista(l.nome,l.ids,{volta,primeiro:q})}}
function ir(t){tela=t;if(location.hash==='#sedf')render();else location.hash='sedf';window.scrollTo(0,0)}
function embaralha(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}

function cartao(q,pick,attr,mostra){const g=vale(q),cls=v=>!mostra?(pick===v?'good':''):v===g?'good':v===pick?'bad':'dim';
  return `<div class="card"><div class="row" style="flex-wrap:wrap;gap:6px"><span class="tag" style="color:var(--y)">${q.y?`Quadrix · SEDF ${q.y} · item ${q.n}`:q.f?`Quadrix · ${esc(q.f)} · item ${q.n}`:'Inédita · estilo Quadrix'}</span><span class="small mut" style="font-weight:700">${esc(q.tm)}</span></div>
${q.f?`<div class="small mut" style="margin-top:8px;text-align:left">${q.f.startsWith('SEDF')?'Prova da SEDF para outro cargo de professor.':'Questão de outro concurso da Quadrix, fora da SEDF.'}</div>`:''}${q.x?`<div class="sd-base">${q.x}</div>`:''}<div class="q-st sd-q">${q.s}</div>
<div class="ce">${['C','E'].map(v=>`<button data-sd="${attr}" data-v="${v}" class="${cls(v)}" ${mostra?'disabled':''} aria-pressed="${pick===v}">${CE[v].toUpperCase()}</button>`).join('')}</div></div>`}
function comentario(q){const mudou=q.h&&q.h!==q.g;return `<div class="card sd-com" style="margin-top:12px"><b style="color:var(--y)">Gabarito: ${CE[vale(q)].toLowerCase()}</b>${mudou?`<div class="aviso" style="margin:10px 0 0">Na prova de ${q.y}, a resposta era <b>${CE[q.g].toLowerCase()}</b>. A regra mudou e hoje é <b>${CE[q.h].toLowerCase()}</b>.</div>`:''}<div class="sd-c">${q.c}</div>
<button class="pill" data-sd="teoria" data-q="${q.i}" style="width:100%;margin-top:12px">${IC.b.replace('<svg','<svg style="width:18px;height:18px"')}Rever na apostila</button></div>`}

/* ---------- telas ---------- */
const topo=(t,volta)=>`<div class="top"><h1 style="font-size:32px">${t}</h1><button class="pill" data-sd="${volta||'home'}">Voltar</button></div>`;
const T={};
T.plano=()=>PLN?PLN.tela():T.home();
T.home=()=>{const u=ultimas(),hoje=new Date().toDateString(),h=resp.filter(r=>new Date(r.criado_em).toDateString()===hoje).length;
  const n=resp.length,ok=resp.filter(r=>r.acertou).length,er=erradas(u),fora=doSimulado(),total=B.qs.length-fora.size,feitas=[...u.keys()].filter(i=>Q.has(i)&&!fora.has(i)).length;
  const fracos=[...temas(B.qs.filter(q=>u.has(q.i)))].map(([k,l])=>[k.split('|')[1],pct(l.filter(q=>u.get(q.i)).length,l.length),l.length]).filter(x=>x[2]>=3).sort((a,b)=>a[1]-b[1]).slice(0,5);
  const aberta=L&&!L.fim?Object.keys(L.r).length:-1;
  return `<div class="top"><div class="logo">Estudo <b>SEDF</b></div><a class="pill" href="#inicio">Voltar</a></div>
<div class="hj"><div><div class="dt">Professor de Matemática · Quadrix</div><h1 style="margin-top:8px">Faltam ${dias()} dias</h1><div class="mt">Prova objetiva em 16 de maio de 2027</div></div>${esfera(h,'de '+META+' hoje','g')}</div>
${PLN?PLN.inicio():''}
<h2 class="sec">Apostilas interativas</h2>${window.MPLivros.prateleira()}
<div class="vts">
<button class="vt o l" data-sd="banco"><span class="ci">${IC.q}</span><span class="tt"><b>Banco de questões da Quadrix</b><small>${feitas} de ${total} resolvidas</small></span></button>
${aberta>=0?`<button class="vt l" data-sd="lista"><span class="ci">${SVG('<path d="M7 4.5v15l12-7.5z"/>')}</span><span class="tt"><b>Continuar a lista</b><small>${esc(L.nome)} · ${aberta} de ${L.ids.length}</small></span></button>`:''}
<button class="vt m" data-sd="erros" ${er.length?'':'disabled'}><span class="ci">${SVG('<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>')}</span><span><b>Refazer meus erros</b><small>${er.length?er.length+(er.length===1?' questão':' questões'):'nenhum por enquanto'}</small></span></button>
<button class="vt m" data-sd="sims"><span class="ci">${IC.s}</span><span><b>Simulados</b><small>${M&&!M.fim?'um em andamento':'provas reais e inéditos'}</small></span></button>
</div>
<h2 class="sec">Meu desempenho na SEDF</h2>
<div class="card">${n?`<div class="row" style="gap:16px;flex-wrap:wrap">${donutMulti([{v:ok,c:'var(--y)'},{v:n-ok,c:'#C2334B'}],120,11,`<b style="font-weight:800;font-size:28px">${pct(ok,n)}%</b>`)}<div style="flex:1 1 150px">${legend([{l:'Acertos',v:ok,c:'var(--y)'},{l:'Erros',v:n-ok,c:'#C2334B'}])}<p class="small" style="margin:8px 0 0;text-align:left">Saldo no critério da prova: <b>${sinal(2*ok-n)}</b> (cada erro tira um ponto).</p></div></div>${fracos.length?`<h3 style="margin:18px 0 10px;font-size:16px">Onde você mais erra</h3><div class="stack">${hbars(fracos.map(x=>[...x,'var(--y)']))}</div>`:''}`:'<p class="small mut" style="margin:0;text-align:left">Resolva as primeiras questões e seus números aparecem aqui. Eles ficam separados do seu desempenho no PAS.</p>'}</div>`};

T.banco=()=>{const qs=doBanco(),u=ultimas(),g=temas(qs),chip=(k,v,l)=>`<button class="pill ${F[k]===v?'on':''}" data-sd="filtro" data-k="${k}" data-v="${v}" aria-pressed="${F[k]===v}">${l}</button>`;
  return topo('Banco Quadrix')+`<div class="chips">${[['todas','Todas'],['provas','SEDF Matemática'],['2025','2025'],['2022','2022'],['2021','2021'],['2018','2018'],['cargos','SEDF outros cargos'],['outras','Outros concursos'],['ineditas','Inéditas']].map(x=>chip('o',...x)).join('')}</div>
<div class="chips">${[['todas','Feitas ou não'],['novas','Ainda não fiz'],['erradas','Errei por último']].map(x=>chip('s',...x)).join('')}</div>
${qs.length?`<button class="pill yel cta" data-sd="todas" style="margin-top:8px">Resolver ${qs.length===1?'1 questão':`as ${qs.length} questões`}</button>`:'<div class="card empty small" style="margin-top:8px">Nenhuma questão com esse filtro.</div>'}
${['Matemática','Demais disciplinas'].map(a=>{const l=[...g].filter(([k])=>k.startsWith(a+'|'));return l.length?`<h2 class="sec">${a}</h2><div class="stack gr">${l.map(([k,x])=>{const f=x.filter(q=>u.has(q.i)),ok=f.filter(q=>u.get(q.i)).length;return `<button class="card press sd-tema" data-sd="tema" data-k="${esc(k)}"><span class="row" style="justify-content:space-between"><b>${esc(k.split('|')[1])}</b><span class="tag">${x.length}</span></span><span class="bar"><i style="width:${pct(f.length,x.length)}%"></i></span><small class="mut">${f.length?`${f.length} resolvidas · ${pct(ok,f.length)}% de acerto`:'Nenhuma resolvida ainda'}</small></button>`}).join('')}</div>`:''}).join('')}
<p class="small mut" style="margin-top:16px;text-align:left">As questões dos dois simulados inéditos ficam só nos simulados, para você não ver antes.</p>`};

T.lista=()=>{if(!L)return T.home();const n=L.ids.length,feitas=Object.keys(L.r).length;
  const volta=L.volta?'<button class="pill dark" data-sd="livro" style="width:100%;margin-bottom:12px">← Voltar à apostila</button>':'';
  if(L.fim){const x=L.ids.map(i=>[Q.get(i),L.r[i]]),v=x.filter(([,r])=>r&&r!=='-'),ok=v.filter(([q,r])=>r===vale(q)).length,er=v.length-ok;
    return topo('Resultado')+volta+placar(L.nome,ok,er,n-v.length)+`<div class="stack" style="margin-top:14px;gap:10px">${er?'<button class="pill yel" data-sd="refazErros" style="width:100%;min-height:52px">Refazer só os erros desta lista</button>':''}<button class="pill" data-sd="refaz" style="width:100%">Refazer a lista inteira</button><button class="pill" data-sd="banco" style="width:100%">Escolher outro tema</button></div>${itens(x)}`}
  const q=Q.get(L.cur),r=L.r[L.cur],mostra=r!=null,ok=r===vale(q),ultima=feitas>=n;
  return topo('Questões')+volta+`<div class="card small" style="margin-bottom:12px;text-align:left"><div class="row" style="justify-content:space-between"><b>${esc(L.nome)}</b><span class="mut" style="white-space:nowrap">${feitas} de ${n}</span></div><div class="bar" style="margin-top:8px"><i style="width:${pct(feitas,n)}%"></i></div></div>
${cartao(q,r,'marca',mostra)}
${mostra?`<div class="fb" style="background:${ok?'var(--y)':'var(--r)'};color:${ok?'var(--n)':'#fff'}"><div style="flex:1"><div style="font-weight:800;font-size:26px;letter-spacing:-.03em">${ok?'ACERTOU!':'ERROU'}</div><div class="small" style="font-weight:700">${ok?'+1 ponto':'−1 ponto'} na prova</div></div><button class="pill ${ok?'dark':'yel'}" data-sd="proxima" style="min-height:52px;font-size:16px">${ultima?'Ver resultado →':'Próxima →'}</button></div>${comentario(q)}`:'<button class="pill flat" data-sd="pula" style="width:100%;margin-top:10px">Deixar em branco</button>'}`};
function placar(nome,ok,er,br,extra=''){const p=ok-er;return `<div class="card yel" style="display:flex;gap:16px;align-items:center;flex-wrap:wrap;padding:20px">${donutMulti([{v:ok,c:'var(--y)'},{v:er,c:'#C2334B'},{v:br,c:'#5A6480'}],130,12,`<b style="font-weight:800;font-size:34px;letter-spacing:-.03em">${sinal(p)}</b><div style="font-size:12px;font-weight:600;color:var(--mut)">ponto${Math.abs(p)===1?'':'s'}</div>`)}<div style="flex:1 1 160px"><b style="font-size:20px">${esc(nome)}</b><div style="margin-top:8px">${legend([{l:'Certos',v:ok,c:'var(--y)'},{l:'Errados',v:er,c:'#C2334B'},{l:'Em branco',v:br,c:'#5A6480'}])}</div><div class="small" style="margin-top:8px;font-weight:600">Pontos = certos − errados, como na prova da Quadrix.${extra}</div></div></div>`}
const itens=x=>`<h2 class="sec">Item por item</h2><div class="stack" style="gap:8px">${x.map(([q,r],k)=>{const v=r&&r!=='-',ok=v&&r===vale(q);return `<details class="txt sd-it" style="margin:0"><summary><span>${q.y?`${q.y} · ${q.n}`:q.f?`${esc(q.f)} · ${q.n}`:k+1}</span><span class="tag" style="${v?`background:${ok?'var(--y)':'var(--r)'};color:${ok?'var(--n)':'#fff'}`:''}">${v?(ok?'Acertou':'Errou'):'Em branco'}</span></summary>${q.x?`<div class="sd-base">${q.x}</div>`:''}<div class="sd-q" style="margin:10px 0">${q.s}</div>${comentario(q)}</details>`}).join('')}</div>`;

/* ---------- simulados ---------- */
const simDe=id=>B.sims.find(s=>s.id===id);
const hm=m=>m>=60?`${Math.floor(m/60)} h${m%60?' '+m%60+' min':''}`:m+' min';
function simular(id){if(M&&!M.fim&&M.id!==id&&Object.keys(M.r).length&&!confirmaTroca){confirmaTroca=id;ir('sims');toast('Você tem um simulado em andamento. Toque de novo para trocar.');return}
  confirmaTroca=null;if(!M||M.fim||M.id!==id){M={id,r:{},cur:0,ini:Date.now(),fim:0};salvaM()}ir('sim')}
let confirmaTroca=null;
T.sims=()=>topo('Simulados')+[['real','Provas da Quadrix para a SEDF'],['inedito','Inéditos no estilo da banca']].map(([tp,t])=>`<h2 class="sec">${t}</h2><div class="stack gr">${B.sims.filter(s=>s.tipo===tp).map(s=>{const h=sims.filter(x=>x.simulado===s.id),and=M&&!M.fim&&M.id===s.id;return `<button class="card row press" style="text-align:left;width:100%" data-sd="simular" data-id="${s.id}"><span style="flex:1"><b style="font-size:17px">${esc(s.nome)}</b><br><small class="mut">${s.sub?esc(s.sub)+' · ':''}${s.ids.length} itens · ${hm(s.min)}</small>${h.length?`<br><small style="color:var(--y);font-weight:700">Melhor: ${sinal(Math.max(...h.map(x=>x.certos-x.errados)))} · feito ${h.length}x</small>`:''}</span><span class="pill ${and?'yel':'lin'}">${confirmaTroca===s.id?'Trocar':and?'Continuar':'Fazer'}</span></button>`}).join('')}</div>`).join('')+'<p class="small mut" style="margin-top:14px;text-align:left">Nas provas reais ficaram de fora os itens anulados pela banca e o item 92 de 2022, que tem gabarito em dúvida. O tempo segue o ritmo do edital de 2027: 120 itens em 3 horas. O gabarito só aparece quando você entrega.</p>';
T.sim=()=>{if(!M)return T.sims();const s=simDe(M.id),q=Q.get(s.ids[M.cur]),n=s.ids.length,f=Object.keys(M.r).length;
  if(M.fim){const x=s.ids.map(i=>[Q.get(i),M.r[i]]),conta=l=>{const v=l.filter(([,r])=>r),ok=v.filter(([q,r])=>r===vale(q)).length;return[ok,v.length-ok,l.length-v.length]};
    const areas=['Matemática','Demais disciplinas'].map(a=>[a,x.filter(([q])=>q.a===a)]).filter(z=>z[1].length);
    return topo('Resultado','sims')+placar(s.nome,...conta(x),` Tempo: ${clock(M.fim-M.ini)}.`)+(areas.length>1?`<div class="kpis" style="margin-top:12px">${areas.map(([a,l])=>{const[c,e,b]=conta(l);return `<div class="kpi"><div class="lbl">${a}</div><div class="k">${sinal(c-e)}</div><div class="small mut">${c} certos, ${e} errados, ${b} em branco</div></div>`}).join('')}</div>`:'')+itens(x)}
  return `<div class="top"><h1 style="font-size:26px">${esc(s.nome)}</h1><button class="pill" data-sd="sims">Pausar</button></div>
<div class="card dark row" style="justify-content:space-between"><div><div class="lbl" style="color:var(--y)">Tempo sugerido: ${hm(s.min)}</div><div class="k" id="sdClock" style="font-variant-numeric:tabular-nums">${clock(Date.now()-M.ini)}</div></div>${esfera(f,'de '+n,'p')}</div>
<div style="margin-top:14px">${cartao(q,M.r[q.i],'marcaSim',false)}</div>
<div class="row" style="margin-top:12px"><button class="pill" data-sd="simVai" data-n="${M.cur-1}" style="flex:1" ${M.cur?'':'disabled'}>← Anterior</button><button class="pill dark" data-sd="simVai" data-n="${M.cur+1}" style="flex:1" ${M.cur<n-1?'':'disabled'}>Próximo →</button></div>
${M.r[q.i]?'<button class="pill flat" data-sd="simBranco" style="width:100%;margin-top:6px">Deixar em branco</button>':''}
<h2 class="sec">Folha de respostas</h2><div class="sheet">${s.ids.map((i,k)=>{const z=Q.get(i);return `<button data-sd="simVai" data-n="${k}" class="${M.r[i]?'ans':''} ${k===M.cur?'cur':''}" aria-label="Item ${z.n||k+1}"><small>${z.n||k+1}</small><b>${M.r[i]||'·'}</b></button>`}).join('')}</div>
<button class="pill grn" data-sd="simFim" style="width:100%;margin-top:16px;min-height:54px;font-size:16px">Entregar a prova</button>`};
async function entregar(){const s=simDe(M.id),v=s.ids.filter(i=>M.r[i]).map(i=>[Q.get(i),M.r[i]]),ok=v.filter(([q,r])=>r===vale(q)).length;M.fim=Date.now();salvaM();
  registrar(v,'simulado');const row={simulado:s.id,certos:ok,errados:v.length-ok,brancos:s.ids.length-v.length,duracao_seg:Math.round((M.fim-M.ini)/1000)};
  sims.unshift({...row,criado_em:new Date().toISOString()});render();window.scrollTo(0,0);
  const {error}=await sb.from('sedf_simulados').insert(row);if(error){console.warn(error.message);toast('O resultado do simulado não foi salvo na sua conta. Confira a internet.')}}

/* ---------- ações ---------- */
app.addEventListener('click',e=>{const t=e.target.closest('[data-sd]');if(!t||!B&&t.dataset.sd!=='tentar')return;e.stopPropagation();const d=t.dataset,a=d.sd;
  if(a==='tentar'){erro=false;render();return}
  if(a==='home'||a==='banco'||a==='lista'||a==='sims'){if(a!=='sims')confirmaTroca=null;ir(a);return}
  if(a==='filtro'){F[d.k]=d.v;store.set('sedf_filtro',F);render();return}
  if(a==='todas'){const q=doBanco(),anoSo=/^\d+$/.test(F.o);abrirLista('Banco Quadrix'+(anoSo?' · prova de '+F.o:''),anoSo?q.sort((x,y)=>x.n-y.n).map(x=>x.i):embaralha(q.map(x=>x.i)));return}
  if(a==='tema'){abrirLista(d.k.split('|')[1],temas(doBanco()).get(d.k).map(q=>q.i));return}
  if(a==='erros'){abrirLista('Meus erros',erradas(ultimas()));return}
  if(a==='livro'){window.MPLivros.abrir(L.volta.id,L.volta.p);return}
  if(a==='teoria'){const q=Q.get(d.q);window.MPLivros.abrir('sedf-'+q.l,q.tm);return}
  if(a==='marca'){if(L.cur in L.r)return;L.r[L.cur]=d.v;salvaL();registrar([[Q.get(L.cur),d.v]],'banco');render();return}
  if(a==='pula'){L.r[L.cur]='-';seguir();salvaL();ir('lista');return}
  if(a==='proxima'){seguir();salvaL();ir('lista');return}
  if(a==='refaz'){const v=L.volta;L={nome:L.nome,ids:L.ids,r:{},cur:L.ids[0],fim:false,volta:v};salvaL();ir('lista');return}
  if(a==='refazErros'){const v=L.volta;abrirLista(L.nome.replace(/ · só os erros$/,'')+' · só os erros',L.ids.filter(i=>L.r[i]&&L.r[i]!=='-'&&L.r[i]!==vale(Q.get(i))),{volta:v});return}
  if(a==='simular'){simular(d.id);return}
  if(!M)return;const s=simDe(M.id);
  if(a==='marcaSim'){M.r[s.ids[M.cur]]=d.v;salvaM();render();return}
  if(a==='simBranco'){delete M.r[s.ids[M.cur]];salvaM();render();return}
  if(a==='simVai'){M.cur=Math.max(0,Math.min(s.ids.length-1,+d.n));salvaM();render();window.scrollTo(0,0);return}
  if(a==='simFim'){if(!d.sure){t.dataset.sure=1;const b=s.ids.length-Object.keys(M.r).length;t.textContent=b?`${b} em branco. Toque de novo para entregar`:'Toque de novo para entregar';return}entregar()}
},{capture:true,signal:fimEscuta.signal});
addEventListener('hashchange',()=>{if(location.hash!=='#sedf'&&!(tela==='sim'&&M&&!M.fim))tela='home'},{signal:fimEscuta.signal});
addEventListener('online',()=>enviar(),{signal:fimEscuta.signal});

const css=document.createElement('style');css.textContent=`
.sd-q{font-size:17px;line-height:1.55;font-weight:500;white-space:normal}.sd-c{margin-top:8px;font-size:15px;line-height:1.55;color:var(--par);overflow-x:auto}
.sd-base{margin-top:12px;padding:10px 14px;border-left:3px solid var(--y);border-radius:0 12px 12px 0;background:rgba(255,255,255,.05);font-size:15px;line-height:1.5;color:var(--par)}
.sd-q,.sd-base{overflow-x:auto;overflow-y:hidden}.sd-c .fig{background:#fff;border-radius:12px;padding:8px;margin:0 0 10px;text-align:center}.sd-c .fig svg{max-width:100%;height:auto}
.app math{font-size:1.08em}.sd-c code,.sd-q code{font-family:inherit}
.sd-tema{display:flex;flex-direction:column;gap:8px;width:100%;text-align:left}.sd-tema .bar{display:block}
.sd-it summary{display:flex;justify-content:space-between;align-items:center;gap:10px}.sd-it .sd-com{padding:12px}
button.vt{font:inherit;text-align:left;cursor:pointer}button.vt[disabled]{opacity:.55;cursor:default}
.ce button[aria-pressed=true]:not(.bad){background:var(--y);color:var(--n)}
.pg .fig{text-align:center;margin:8px 0}.pg .bq-r b{min-width:52px}.pg .bq-r.fora b{white-space:nowrap}`;
document.head.appendChild(css);

function tela_(){clearInterval(relogio);
  if(!B){if(!erro)carregar();return `<div class="top"><div class="logo">Estudo <b>SEDF</b></div><a class="pill" href="#inicio">Voltar</a></div>`+(erro?'<div class="card empty"><h2 style="font-size:24px">Não foi possível abrir sua área</h2><p class="mut">Confira a internet.</p><button class="pill dark" data-sd="tentar">Tentar de novo</button></div>':'<div class="card empty"><p style="font-weight:800">Abrindo sua área de estudo…</p></div>')}
  if(tela==='sim'&&M&&!M.fim)relogio=setInterval(()=>{const c=document.getElementById('sdClock');if(c)c.textContent=clock(Date.now()-M.ini);else clearInterval(relogio)},1000);
  PLN?.depois(tela);return (tela==='sim'&&PLN?PLN.barra():'')+T[tela]()}
return {tela:tela_,atualizar,onde:()=>tela,sair(){vivo=false;PLN?.sair();clearInterval(relogio);fimEscuta.abort();css.remove();window.MPLivros?.fechar();window.MPLivros?.registrar([])}};
}
