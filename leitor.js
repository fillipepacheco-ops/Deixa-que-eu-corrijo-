/* Biblioteca da Mentoria PAS: estante 3D e leitor de apostilas com páginas que viram em 3D. */
(function(){
/* Catálogo: as 12 matérias se repetem em cada etapa. Línguas estrangeiras saíram a pedido do professor (27/12/2026); o Inglês do PAS 1 está pronto em livros/pas1-ingles.bin e volta com a linha em MATS e o id em PRONTOS. PRONTOS diz quais apostilas já estão na estante (arquivo livros/<etapa>-<id>.bin, fechado por ferramentas/apostilas_cifra.py). */
const MATS=[
 {id:'gramatica',t:'Gramática',a:'Língua Portuguesa',c:'#E72F77',p:'Linguagens'},
 {id:'literatura',t:'Literatura',a:'Literaturas e obras do PAS',c:'#E72F77',p:'Linguagens'},
 {id:'redacao',t:'Redação',a:'Prova de redação do PAS',c:'#E72F77',p:'Linguagens'},
 {id:'artes',t:'Artes',a:'Música, artes visuais e teatro',c:'#E72F77',p:'Linguagens'},
 {id:'historia',t:'História',a:'Humanidades',c:'#EFE61F',p:'Humanidades'},
 {id:'geografia',t:'Geografia',a:'Humanidades',c:'#EFE61F',p:'Humanidades'},
 {id:'filosofia',t:'Filosofia',a:'Humanidades',c:'#EFE61F',p:'Humanidades'},
 {id:'sociologia',t:'Sociologia',a:'Humanidades',c:'#EFE61F',p:'Humanidades'},
 {id:'matematica',t:'Matemática',a:'Matemática',c:'#1BA65E',p:'Matemática e Natureza'},
 {id:'fisica',t:'Física',a:'Ciências da Natureza',c:'#5DC5E2',p:'Matemática e Natureza'},
 {id:'quimica',t:'Química',a:'Ciências da Natureza',c:'#5DC5E2',p:'Matemática e Natureza'},
 {id:'biologia',t:'Biologia',a:'Ciências da Natureza',c:'#5DC5E2',p:'Matemática e Natureza'}];
const ETAPAS=[['pas1','PAS 1'],['pas2','PAS 2'],['pas3','PAS 3']];
const PRONTOS={pas1:['gramatica','literatura','redacao','artes','matematica','fisica','quimica','biologia','historia','geografia','filosofia','sociologia'],pas2:['gramatica','literatura','redacao','artes','matematica','fisica','quimica','biologia','historia','geografia','filosofia','sociologia'],pas3:[]};
const LIVROS=ETAPAS.flatMap(([e,en])=>MATS.map(m=>({...m,k:e+'-'+m.id,e,en,ok:PRONTOS[e].includes(m.id)})));
let ETAPA=(()=>{try{return localStorage.getItem('mpas_bib_etapa')||'pas1'}catch(e){return 'pas1'}})();
const PRAT=['Linguagens','Humanidades','Matemática e Natureza'];
const BASE=(document.currentScript&&document.currentScript.src)?new URL('.',document.currentScript.src).href:'';
const CAPA=e=>BASE+'capa-'+e+'.webp';
/* Livros particulares (área SEDF): o conteúdo vem na memória, e não entram na estante das etapas. */
const PRIV=[],CONC=[]; /* CONC: apostilas de Meus Concursos (concursos.js), fora da estante da SEDF */
function juntar(ls){ls.forEach(l=>{const n={p:'',c:'#F9D23C',ok:true,...l},i=CONC.findIndex(x=>x.k===l.k);if(i<0)CONC.push(n);else CONC[i]=n})}
function registrar(ls){PRIV.splice(0,PRIV.length,...ls.map(l=>({p:'',c:'#F9D23C',ok:true,...l})));for(const k in CACHE)if(!LIVROS.some(l=>k.startsWith(l.k+'|')))delete CACHE[k]}
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const st={get(k){try{return JSON.parse(localStorage.getItem('mpas_'+k))}catch(e){return null}},set(k,v){try{localStorage.setItem('mpas_'+k,JSON.stringify(v))}catch(e){}}};

/* ---------- estilos ---------- */
const CSS=`
@font-face{font-family:'MP Math';src:url(${BASE}math/mp-math.woff2) format('woff2');font-display:block}
.bib{color:#f2f2f2}
.bib h1{font-size:36px;color:#fff}.bib h1 b{font-weight:800;color:#F9D23C}
.bib .sub{font-size:14px;color:#A5ABBD;margin:6px 0 0;text-align:left}
.bib .et-tabs{display:flex;gap:4px;margin-top:18px;padding:4px;border-radius:30px;background:var(--vidro);border:var(--vidroB)}.bib .et-tabs button{flex:1;min-height:50px;padding:4px 10px;border-radius:26px;border:0;background:none;color:#fff;font:inherit;font-size:14px;font-weight:700;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.2}.bib .et-tabs button small{font-size:12px;font-weight:600;color:#A5ABBD}.bib .et-tabs button[aria-pressed=true]{background:#F9D23C;color:#070A14;box-shadow:0 0 22px rgba(var(--yr),.45)}.bib .et-tabs button[aria-pressed=true] small{color:#070A14}
.bib .prog{margin-top:12px;background:var(--vidro);border:var(--vidroB);border-radius:22px;padding:14px 16px}
.bib .prog .bar{height:6px;border-radius:99px;background:rgba(255,255,255,.12);overflow:hidden;margin-top:8px}.bib .prog .bar i{display:block;height:100%;background:#F9D23C}
.bib .pr h2{color:#fff;font-size:20px;margin:28px 4px 0}
.bib .fila{display:flex;gap:26px;overflow-x:auto;padding:30px 14px 0;scroll-snap-type:x mandatory;scrollbar-width:none}
.bib .tab{height:18px;margin:0 -2px;border-radius:4px;background:linear-gradient(rgba(var(--yr),.5),#2A3250 12%,#141A2C);box-shadow:0 16px 26px rgba(0,0,0,.6),0 -6px 26px rgba(var(--yr),.12)}
.lv{--w:118px;--h:167px;--d:24px;flex:none;width:calc(var(--w) + 16px);padding:0 0 4px 16px;background:none;border:0;text-align:left;color:#fff;scroll-snap-align:start;cursor:pointer}
.lv .b3{position:relative;width:var(--w);height:var(--h);transform-style:preserve-3d;transform:perspective(900px) rotateY(30deg);transition:transform .45s cubic-bezier(.2,.8,.2,1)}
.lv:hover .b3,.lv:focus-visible .b3{transform:perspective(900px) rotateY(8deg) translateY(-10px)}
.lv .b3>*{position:absolute;top:0;left:0}
.lv .cp{width:var(--w);height:var(--h);transform:translateZ(calc(var(--d)/2));border-radius:2px 4px 4px 2px;overflow:hidden}
.lv .cp::after{content:'';position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,.4),rgba(255,255,255,.14) 5%,transparent 12%,transparent 85%,rgba(0,0,0,.2))}
.lv .fd{width:var(--w);height:var(--h);background:#111;transform:rotateY(180deg) translateZ(calc(var(--d)/2))}
.lv .lb{width:var(--d);height:var(--h);left:calc((var(--w) - var(--d))/2);background:linear-gradient(90deg,#050506,#1b1b1f 50%,#050506);transform:rotateY(-90deg) translateZ(calc(var(--w)/2));display:flex;align-items:center;justify-content:center;box-shadow:inset 0 -22px 0 var(--c),inset 0 22px 0 var(--c)}
.lv .lb span{writing-mode:vertical-rl;transform:rotate(180deg);font:400 11px Anton,sans-serif;letter-spacing:1px;white-space:nowrap}
.lv .fo{width:var(--d);height:calc(var(--h) - 8px);top:4px;left:calc((var(--w) - var(--d))/2);background:repeating-linear-gradient(90deg,#f4f1e8 0 1px,#cfcabe 1px 2px);transform:rotateY(90deg) translateZ(calc(var(--w)/2 - 3px))}
.lv .et{margin-top:12px;display:flex;flex-direction:column;gap:3px;min-height:46px}.lv .et b{font-size:14px}
.lv .et span{align-self:flex-start;font-size:12px;font-weight:700;padding:2px 9px;border-radius:99px;background:rgba(255,255,255,.1);color:#C3C8D6}
.lv .et span.ok{background:rgba(var(--yr),.14);color:var(--y)}
.lv.off .cp img{filter:grayscale(.85) brightness(.5)}
.lv.off .cp::before{content:'EM PRODUÇÃO';position:absolute;z-index:2;top:44%;left:-8px;right:-8px;text-align:center;background:#F9D23C;color:#070A14;font:800 10px 'Plus Jakarta Sans',sans-serif;padding:4px 0;transform:rotate(-8deg)}
/* capa com título */
.cv{position:relative;width:100%;height:100%;background:#fff;overflow:hidden}
.cv img{width:100%;height:100%;object-fit:cover;display:block}
.cv .ct{position:absolute;box-sizing:border-box;left:7%;right:7%;top:80.8%;height:12.6%;background:#000;border:2px solid #fff;border-radius:999px;box-shadow:3px 3px 0 var(--c);display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1}
.cv .ct b{font:400 calc(var(--cw) * .08)/1.2 Anton,sans-serif;color:#fff;letter-spacing:.02em;white-space:nowrap}
.cv .ct span{font:800 calc(var(--cw) * .028)/1.2 Poppins,sans-serif;color:var(--c);text-transform:uppercase;margin-top:.65em;letter-spacing:.03em;white-space:nowrap}
/* capa pequena (estante e página de vendas): só o nome da matéria, maior */
.cv.mini .ct{border-width:1.5px;box-shadow:2px 2px 0 var(--c)}.cv.mini .ct b{font-size:calc(var(--cw) * .115)}.cv.mini .ct span{display:none}
/* leitor */
.ld{position:fixed;inset:0;z-index:9000;background:radial-gradient(70% 36% at 100% 0%,rgba(var(--yr),.26),transparent 70%),radial-gradient(60% 28% at 0% 100%,rgba(var(--yr),.12),transparent 70%),var(--bg);color:#fff;display:flex;flex-direction:column;font-family:'Plus Jakarta Sans',sans-serif;user-select:none;-webkit-user-select:none}
.ld-top{display:flex;align-items:center;gap:10px;padding:calc(10px + env(safe-area-inset-top)) 14px 8px}
.ld-top .tt{flex:1;min-width:0}.ld-top .tt small{display:block;font-size:11px;font-weight:700;letter-spacing:0;color:var(--y);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ld-top .tt b{display:block;font-size:17px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ld-bt{text-decoration:none;min-height:44px;padding:0 14px;border-radius:999px;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.07);color:#fff;font-weight:700;font-size:14px;display:inline-flex;align-items:center;gap:6px;cursor:pointer;flex:none}
.ld-bt.on{background:var(--y);border-color:var(--y);color:var(--n)}
.ld-bt svg{width:18px;height:18px}
.ld-bt.x{width:44px;padding:0;justify-content:center}
@media(max-width:700px){.ld-bt .lt{display:none}.ld-bt{padding:0 11px}.ld-top .tt b{font-size:15px}}
.ld-st{flex:1;position:relative;overflow:hidden;display:flex;align-items:center;justify-content:center;touch-action:none}
.ld-st.zoom{cursor:grab}
.ld-bk{position:absolute;left:0;top:0;transform-origin:0 0}
.ld-dica{position:absolute;left:50%;bottom:18px;transform:translateX(-50%);z-index:9;width:max-content;max-width:calc(100% - 32px);padding:10px 18px;border-radius:20px;background:rgba(7,10,20,.92);border:1px solid rgba(var(--yr),.5);font-size:14px;font-weight:600;text-align:center;pointer-events:none;transition:opacity .4s}
.ld-sp{position:absolute;top:0;display:flex;perspective:2600px}
.ld-sl{position:absolute;top:0;width:var(--pw);height:var(--ph)}
.ld-sh{position:absolute;inset:0;pointer-events:none}
.ld-sl.l .ld-sh{background:linear-gradient(270deg,rgba(0,0,0,.28),rgba(0,0,0,.08) 6%,transparent 14%)}
.ld-sl.r .ld-sh{background:linear-gradient(90deg,rgba(0,0,0,.28),rgba(0,0,0,.08) 6%,transparent 14%)}
.ld-bk.one .ld-sl .ld-sh{background:none}
.ld-lf{position:absolute;top:0;width:var(--pw);height:var(--ph);z-index:5;box-shadow:0 0 30px rgba(0,0,0,.35);will-change:transform}
.ld-lf .ld-dk{position:absolute;inset:0;pointer-events:none;background:linear-gradient(90deg,rgba(0,0,0,.5),rgba(0,0,0,.15));opacity:var(--dk,0);transition:opacity .33s}
.ld-ar{position:absolute;top:50%;transform:translateY(-50%);width:52px;height:52px;border-radius:50%;border:1px solid rgba(var(--yr),.5);background:rgba(7,10,20,.6);color:var(--y);display:flex;align-items:center;justify-content:center;cursor:pointer;z-index:8}
.ld-ar svg{width:24px;height:24px}.ld-ar.p{left:14px}.ld-ar.n{right:14px}
.ld-ar[disabled]{opacity:.25;cursor:default}
@media(max-width:700px){.ld-st .ld-ar{display:none}.ld-top .tt small{letter-spacing:1px}}
.ld-bot .ld-ar{position:static;transform:none;width:44px;height:44px;flex:none}.ld-bot .ld-ar svg{width:20px;height:20px}@media(min-width:701px){.ld-bot .ld-ar{display:none}}
.ld.z .ld-st .ld-ar{display:none}.ld.z .ld-bot .ld-ar{display:flex}
.ld-bot{display:flex;align-items:center;gap:14px;padding:8px 18px calc(12px + env(safe-area-inset-bottom))}
.ld-fim{display:none;padding:0 18px 6px}.ld.so.ult .ld-fim{display:block}.ld-fim button{width:100%;max-width:560px;display:block;margin:0 auto;min-height:52px;border:0;border-radius:999px;background:var(--y);color:var(--n);font:800 17px 'Plus Jakarta Sans',system-ui,sans-serif;cursor:pointer}.ld.so [data-a=fita],.ld.so [data-a=sum],.ld.so .bq{display:none}
.ld-bot input{flex:1;min-width:0;accent-color:var(--y);height:44px}
.ld-bot span{font-size:14px;font-weight:600;white-space:nowrap;color:#C3C8D6}
@media(max-width:380px){.ld-bot{gap:8px;padding-left:10px;padding-right:10px}.ld-bot span{font-size:12px}.ld-bot input{min-width:40px}}
.ld-fita{position:absolute;top:-10px;right:46px;width:18px;height:90px;background:linear-gradient(90deg,#6d1520,#a3283a,#6d1520);clip-path:polygon(0 0,100% 0,100% 100%,50% 86%,0 100%);z-index:6;filter:drop-shadow(0 3px 3px rgba(0,0,0,.4))}
.ld-sum{position:absolute;top:0;right:0;bottom:0;width:min(380px,90vw);background:#0D1222;border-left:1px solid rgba(255,255,255,.12);z-index:20;transform:translateX(105%);transition:transform .3s;display:flex;flex-direction:column}
.ld-sum.on{transform:none}
.ld-sum h3{color:#fff;font-size:22px;padding:16px 18px 8px}
.ld-sum ol{list-style:none;margin:0;padding:0 8px 20px;overflow:auto}
.ld-sum li button{width:100%;display:flex;gap:10px;align-items:baseline;text-align:left;background:none;border:0;color:#e6e8f0;padding:10px;border-radius:12px;font:600 14px 'Plus Jakarta Sans',sans-serif;cursor:pointer}
.ld-sum li button:hover,.ld-sum li button.cur{background:rgba(var(--yr),.14)}
.ld-sum li b{font-weight:800;color:var(--y);min-width:24px}
.ld-sum li em{margin-left:auto;font-style:normal;color:#A5ABBD;font-size:12px}
.ld-load{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;color:#C3C8D6;font-weight:700}
/* páginas */
.pg{position:relative;width:var(--pw);height:var(--ph);background:#fff;color:#141414;overflow:hidden;font:400 14px/1.5 Inter,system-ui,sans-serif;--ac:#E72F77;--am:#EFE61F;--vd:#1BA65E;--az:#5DC5E2;--pt:#0b0b0b}
.pg.cvp{background:#000}
.pgin{position:absolute;left:var(--px);right:var(--px);top:var(--py);height:var(--pih);overflow:hidden}
.pgft{position:absolute;left:var(--px);right:var(--px);bottom:14px;display:flex;justify-content:space-between;font:600 9px Inter,sans-serif;color:#8a8a8a;letter-spacing:.5px;text-transform:uppercase}
.pg .pgin{text-align:justify;hyphens:auto;-webkit-hyphens:auto;text-justify:inter-word}
.pg p,.pg li,.pg .item>div{text-align:justify;hyphens:auto;-webkit-hyphens:auto}
.pg p{margin:0 0 7px}
.pg h1,.pg h2,.pg h3,.pg th,.pg .bq-r,.pg .suml,.pg .box>b.t{text-align:left;hyphens:manual;-webkit-hyphens:manual}
/* pedido do professor (28/12/2026): todo texto corrido das apostilas é justificado, inclusive tabela, gabarito, alternativa e legenda. Só títulos e códigos ficam à esquerda. */
.pg td,.pg td>*,.pg .gab p,.pg .bq p,.pg .cap-topo p,.pg .item p.alt,.pg figcaption{text-align:justify!important;hyphens:auto!important;-webkit-hyphens:auto!important}
.pg td.cur,.pg td.cur>*{text-align:left!important;hyphens:manual!important;-webkit-hyphens:manual!important}/* célula de poucas palavras: justificar abriria buracos */
.pg .final,.pg .final p{text-align:center}
.pg strong{font-weight:700}.pg ul,.pg ol{margin:0 0 8px;padding-left:20px}.pg li{margin-bottom:3px}
.pg h1,.pg h2,.pg h3{text-transform:none}
.pg .cap-topo{background:var(--pt);color:#fff;border-radius:14px;padding:14px 16px 12px;margin-bottom:10px;position:relative}
.pg .cap-topo .num{display:inline-block;background:var(--ac);color:#fff;font:400 13px Anton,sans-serif;padding:1px 10px;border-radius:99px;letter-spacing:.6px}
.pg .cap-topo h1{font:400 26px/1.08 Anton,sans-serif;margin:6px 0 3px;color:#fff}
.pg .cap-topo p{color:#cfcfcf;margin:0;font-size:12.5px}
.pg .cap-topo .quad{position:absolute;right:14px;top:14px;display:grid;grid-template-columns:12px 12px;gap:3px}.pg .cap-topo .quad i{width:12px;height:12px;border-radius:3px;display:block}
.pg h2{font:400 19px/1.15 Anton,sans-serif;letter-spacing:.3px;margin:12px 0 6px;padding-bottom:6px;background:linear-gradient(var(--ac),var(--ac)) left bottom/34px 4px no-repeat;color:#111}
.pg h3{font:800 14px/1.3 Inter,sans-serif;margin:9px 0 4px}
.pg .box{border-radius:11px;padding:10px 13px 6px;margin:8px 0 10px}
.pg .box>b.t{display:inline-block;font:400 12px Anton,sans-serif;letter-spacing:.5px;padding:1px 9px;border-radius:99px;margin-bottom:6px}
.pg .pas{background:var(--pt);color:#fff}.pg .pas>b.t{background:var(--am);color:#000}.pg .pas p,.pg .pas li{color:#eee}.pg .pas strong{color:var(--am)}
.pg .pas h3{color:#EFE61F}
.pg .dica{border:2px solid var(--az);background:#eef9fd}.pg .dica>b.t{background:var(--az);color:#000}
.pg .pega{border:2px solid var(--ac);background:#fdeef4}.pg .pega>b.t{background:var(--ac);color:#fff}
.pg .ex{background:#f2f2f2;border-left:5px solid var(--vd);border-radius:0 11px 11px 0}.pg .ex>b.t{background:var(--vd);color:#fff}
.pg .resumo{border:2px dashed #111}.pg .resumo>b.t{background:#111;color:#fff}
.pg .apresenta{background:var(--pt);color:#fff;border-radius:12px;padding:14px 16px}.pg .apresenta b.t{font:400 17px Anton,sans-serif;color:var(--am);display:block;margin-bottom:5px}.pg .apresenta p{color:#eee}
.pg .poema{font:13px/1.5 Georgia,serif;background:#faf7ee;border-left:4px solid var(--am);padding:8px 13px;margin:6px 0 10px;border-radius:0 9px 9px 0}
.pg .poema .fonte,.pg .texto-base .fonte{display:block;font:11px Inter,sans-serif;color:#666;margin-top:4px}
.pg table{width:100%;border-collapse:collapse;margin:6px 0 10px;font-size:12px}
.pg th{background:var(--pt);color:#fff;text-align:left;padding:5px 7px;font-weight:700}
.pg td{padding:5px 7px;border-bottom:1px solid #ddd;vertical-align:top}
.pg tr:nth-child(even) td{background:#f7f7f7}
.pg .treino-h{background-image:linear-gradient(var(--am),var(--am))}
.pg .item{display:flex;gap:8px;padding:6px 0;border-bottom:1px solid #e3e3e3}
.pg .item .n{font:400 14px Anton,sans-serif;min-width:20px;color:var(--ac)}
.pg .item .ce{margin-left:auto;white-space:nowrap;font-size:10px;font-weight:700;color:#777;padding-left:8px}
.pg .item .ce span{display:inline-block;width:14px;height:14px;border:1.5px solid #777;border-radius:3px;margin-left:4px;vertical-align:middle}
.pg .texto-base{background:#f6f6f6;border-radius:9px;padding:9px 12px;font-size:13px;margin:6px 0 8px}
.pg .gab{background:#111;color:#fff;border-radius:11px;padding:10px 13px;margin-top:10px;font-size:12.5px}
.pg .gab>b.t{font:400 14px Anton,sans-serif;color:var(--am);display:block;margin-bottom:4px}
.pg .gab p{color:#eee;margin-bottom:4px}.pg .gab .C{color:#5be39a;font-weight:800}.pg .gab .E{color:#ff7aa9;font-weight:800}
.pg .final{text-align:center;padding-top:40%}.pg .final h1{font:400 34px Anton,sans-serif}.pg .final p{text-align:center;color:#444}
.pg .bq{background:#fbf7e8;border:2px solid #E8C547}.pg .bq>b.t{background:#0E1A3A;color:#E8C547}
.pg .bq p{font-size:12.5px}
.pg .bq-r{display:flex;gap:8px;align-items:flex-start;margin:4px 0}
.pg .bq-r b{flex:none;background:#0E1A3A;color:#fff;font:800 11px Poppins,sans-serif;border-radius:6px;padding:3px 7px;min-width:44px;text-align:center}
.pg .bq-r span{display:flex;flex-wrap:wrap;gap:4px}
.pg .bq-r i{font:700 11px Poppins,sans-serif;font-style:normal;border:1.5px solid #9aa3c0;border-radius:6px;padding:2px 6px;color:#0E1A3A;background:#fff;cursor:pointer}
.pg .bq-r i:hover{background:#EFE61F}
.pg .bq-go{display:block;width:100%;margin:8px 0 6px;min-height:40px;border-radius:99px;border:0;background:#0E1A3A;color:#EFE61F;font:800 13px Poppins,sans-serif;cursor:pointer}
.pg math{font-family:'MP Math','STIX Two Math','Cambria Math',math;font-size:1.13em;line-height:1;hyphens:manual;-webkit-hyphens:manual}
.pg .fm{margin:8px 0 10px;display:flex;justify-content:center;overflow-x:auto;overflow-y:hidden}.pg .fm math{font-size:1.25em}
.pg .gab span.C,.pg .gab span.E{margin-right:5px}
.pg td math{font-size:1.08em}.pg .gab math{font-size:1.05em}
.pg mfrac{padding:0 1px}
.pg figure{margin:8px 0 12px;padding:8px;border:1px solid #e3e3e3;border-radius:10px;background:#fff}.pg figure svg{display:block;width:100%;height:auto}.pg figcaption{font-size:11px;line-height:1.35;color:#555;margin-top:6px}
.pg .sumh{font:400 34px Anton,sans-serif;margin:0 0 4px}
.pg .sumb{height:5px;width:120px;background:var(--ac);margin-bottom:14px}
.pg .suml{display:flex;gap:10px;align-items:baseline;padding:6px 0;border-bottom:1px solid #ddd;font-weight:600;font-size:13.5px;cursor:pointer}
.pg .suml b{font:400 15px Anton,sans-serif;color:var(--ac);min-width:24px}.pg .suml em{margin-left:auto;font-style:normal;color:#777;font-weight:600}
`;
let cssOk=false;
function css(){if(cssOk)return;cssOk=true;const s=document.createElement('style');s.textContent=CSS;document.head.appendChild(s);
 const l=document.createElement('link');l.rel='stylesheet';l.href='https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap';document.head.appendChild(l)}
const SVG=p=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`;
const I={fita:SVG('<path d="M6 3h12v18l-6-4-6 4z"/>'),zoom:SVG('<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5M11 8v6M8 11h6"/>'),menos:SVG('<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5M8 11h6"/>'),sum:SVG('<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>'),x:SVG('<path d="M18 6 6 18M6 6l12 12"/>'),p:SVG('<path d="m15 18-6-6 6-6"/>'),n:SVG('<path d="m9 18 6-6-6-6"/>')};
const capa=(l,w)=>`<div class="cv${w<200?' mini':''}" style="--c:${l.c};--cw:${w}px"><img src="${l.capa||CAPA(l.e)}" alt=""><div class="ct"><b>${esc(l.t.toUpperCase())}</b><span>${esc(l.a)}</span></div></div>`;

/* ---------- estante ---------- */
const botao=l=>`<button class="lv ${l.ok?'':'off'}" data-livro="${l.k}" style="--c:${l.c}" aria-label="${esc(l.t)}${l.ok?'':', em produção'}"><div class="b3"><div class="fd"></div><div class="fo"></div><div class="lb"><span>${esc(l.t.toUpperCase())} · ${l.en}</span></div><div class="cp">${capa(l,118)}</div></div><div class="et"><b>${esc(l.t)}</b><span class="${l.ok?'ok':''}">${l.ok?'Disponível':'Em produção'}</span></div></button>`;
function prateleira(ls=PRIV){css();return `<div class="bib"><div class="fila">${ls.map(botao).join('')}</div><div class="tab"></div></div>`}
function estante(){css();const LS=LIVROS.filter(l=>l.e===ETAPA),en=ETAPAS.find(x=>x[0]===ETAPA)[1],prontas=LS.filter(l=>l.ok).length;
 return `<div class="bib"><div class="top"><div class="logo">Mentoria <b>PAS</b></div><a class="pill" href="#inicio">Voltar</a></div>
<h1>Estante <b>${en}</b></h1><p class="sub">Toque num livro para abrir e folhear. Cada capítulo termina com as questões do PAS sobre o tema, direto no banco de questões.</p>
<div class="et-tabs" role="group" aria-label="Etapa">${ETAPAS.map(([e,n])=>{const k=LIVROS.filter(l=>l.e===e&&l.ok).length;return `<button data-bib-etapa="${e}" aria-pressed="${e===ETAPA}">${n}<small>${k?k+(k>1?' prontas':' pronta'):'em breve'}</small></button>`}).join('')}</div>
<div class="prog"><b style="font-size:22px;font-weight:800">${prontas}/${LS.length}</b> <span style="color:#A5ABBD;font-size:13px">apostilas prontas do ${en}</span><div class="bar"><i style="width:${100*prontas/LS.length}%"></i></div></div>
${window.MPLivros.pode&&!window.MPLivros.pode(en)?window.MPLivros.trava(en):PRAT.map(p=>{const ls=LS.filter(l=>l.p===p);return `<section class="pr"><h2>${esc(p)}</h2><div class="fila">${ls.map(botao).join('')}</div><div class="tab"></div></section>`}).join('')}</div>`}
document.addEventListener('click',e=>{const b=e.target.closest('[data-bib-etapa]');if(!b)return;ETAPA=b.dataset.bibEtapa;try{localStorage.setItem('mpas_bib_etapa',ETAPA)}catch(x){}const el=document.querySelector('.bib');if(el)el.outerHTML=estante()});

/* ---------- paginação ---------- */
const CACHE={};
function dims(mode){return mode==='p'?{W:430,H:Math.round(430*Math.min(1.75,Math.max(1.42,(innerHeight-170)/(innerWidth-12)))),PX:24,PY:24}:{W:560,H:792,PX:38,PY:34}}
async function fonts(){try{await Promise.all(['400 14px Inter','700 14px Inter','800 14px Inter','400 20px Anton','700 12px Poppins','400 16px "MP Math"'].map(f=>document.fonts.load(f)));await document.fonts.ready}catch(e){}}
/* O livro vem fechado (AES-GCM). A chave da etapa só chega a quem tem acesso: vem do banco, em MPLivros.chave (ver app/index.html). */
async function baixar(l){const u=BASE+'livros/'+l.k+'.bin',res=u.replace(/^https:\/\/cdn\.jsdelivr\.net\/gh\/([^@]+)@([^/]+)\//,'https://raw.githubusercontent.com/$1/$2/');
 const pega=x=>fetch(x).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()});
 let c;try{c=await window.MPLivros.chave(l.en)}catch(e){throw new Error('Não foi possível conferir o seu acesso. Veja a internet e tente de novo.')}
 if(!c)throw new Error('Esta apostila é do curso do '+l.en+', e a sua conta não tem acesso a ele.');
 try{const b=await pega(u).catch(()=>pega(res)),k=await crypto.subtle.importKey('raw',Uint8Array.from(atob(c),x=>x.charCodeAt(0)),'AES-GCM',false,['decrypt']);
  return new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:b.slice(0,12)},k,b.slice(12)))}catch(e){throw new Error('Não foi possível abrir a apostila. Tente de novo.')}}
async function paginar(l,mode){const key=l.k+'|'+mode;if(CACHE[key])return CACHE[key];
 const html=l.html!=null?l.html:await baixar(l);
 await fonts();
 const d=dims(mode),PIH=d.H-d.PY-44;
 const host=document.createElement('div');host.style.cssText=`position:fixed;left:-20000px;top:0;--pw:${d.W}px;--ph:${d.H}px;--px:${d.PX}px;--py:${d.PY}px;--pih:${PIH}px`;document.body.appendChild(host);
 const src=document.createElement('div');src.innerHTML=html;src.querySelectorAll('td').forEach(t=>{if(t.textContent.trim().length<32)t.classList.add('cur')});
 const pages=[],caps=[];let pg,cur;
 const novo=()=>{pg=document.createElement('div');pg.className='pg';pg.lang='pt-BR';cur=document.createElement('div');cur.className='pgin';pg.appendChild(cur);host.appendChild(pg);pages.push(pg)};
 const cabe=()=>cur.scrollHeight<=cur.clientHeight+1;
 const vazio=()=>!cur.firstChild;
 const quebra=()=>{const last=cur.lastElementChild;const hold=last&&(/^H[23]$/.test(last.tagName));if(hold)cur.removeChild(last);novo();if(hold)cur.appendChild(last)};
 const dividir=el=>{if(el.tagName==='FIGURE')return null;if(el.tagName==='TABLE'){const rows=[...el.rows];const head=rows[0]&&rows[0].querySelector('th')?rows.shift():null;if(rows.length<2)return null;const m=Math.ceil(rows.length/2);return [rows.slice(0,m),rows.slice(m)].map(rs=>{const t=el.cloneNode(false);if(head)t.appendChild(head.cloneNode(true));rs.forEach(r=>t.appendChild(r.cloneNode(true)));return t})}
  const kids=[...el.childNodes].filter(n=>n.nodeType===1||(n.nodeType===3&&n.textContent.trim()));if(kids.length<2)return null;
  let lead=null;if(kids[0].nodeType===1&&kids[0].matches('b.t'))lead=kids.shift();if(kids.length<2)return null;const m=Math.ceil(kids.length/2);
  return [kids.slice(0,m),kids.slice(m)].map((ks,i)=>{const c=el.cloneNode(false);if(i===0&&lead)c.appendChild(lead.cloneNode(true));ks.forEach(k=>c.appendChild(k.cloneNode(true)));return c})};
 const por=el=>{cur.appendChild(el);if(cabe())return;cur.removeChild(el);
  if(!vazio()){const big=(()=>{cur.appendChild(el);const h=el.offsetHeight;cur.removeChild(el);return h>PIH*0.35})();
   if(big&&!(l.e==='bacen'&&el.matches('.item'))&&!el.matches('.bq,.pas,.dica,.pega,.ex,.resumo,.poema,.texto-base,figure')){const pp=dividir(el);if(pp){pp.forEach(por);return}}
   quebra();cur.appendChild(el);if(cabe())return;cur.removeChild(el)}
  const pp=dividir(el);if(pp){pp.forEach(por);return}
  cur.appendChild(el);const h=el.offsetHeight;if(h>PIH){el.style.zoom=(PIH/h*0.98).toFixed(3)}};
 const flat=el=>{if(el.matches('.treino,.cols'))return [...el.children].flatMap(flat);return [el]};
 /* livros particulares: fórmula ou tabela mais larga que a página encolhe até caber */
 if(l.html!=null){const m=document.createElement('div');m.className='pg';m.innerHTML='<div class="pgin"></div>';host.appendChild(m);const z=m.firstChild;z.appendChild(src);
  src.querySelectorAll('.fm,table').forEach(e=>{const w=e.tagName==='TABLE'?e.parentElement.clientWidth-(parseFloat(getComputedStyle(e.parentElement).paddingLeft)||0)*2:e.clientWidth,s=e.scrollWidth>e.offsetWidth?e.scrollWidth:e.offsetWidth;if(s>w+1)e.style.zoom=Math.max(.5,w/s*.98).toFixed(3)});m.remove()}
 [...src.children].forEach((sec,i)=>{novo();if(sec.dataset.t)caps.push({t:sec.dataset.t,p:pages.length-1});
  [...sec.children].flatMap(flat).forEach(b=>{if(b.matches('.treino>h2,h2')&&b.parentElement&&b.parentElement.classList.contains('treino'))b.classList.add('treino-h');por(b)})});
 /* limpa páginas vazias */
 for(let i=pages.length-1;i>=0;i--)if(!pages[i].querySelector('.pgin').firstChild){pages.splice(i,1);caps.forEach(c=>{if(c.p>i)c.p--})}
 const out=pages.map(p=>p.querySelector('.pgin').innerHTML);host.remove();
 const r={pages:out,caps,d};CACHE[key]=r;return r}

/* ---------- leitor ---------- */
let R=null;
function pagHtml(i){const d=R.d,n=R.all.length;
 if(i<0||i>=n)return `<div class="pg" style="background:transparent"></div>`;
 const pg=R.all[i];
 if(pg.cover)return `<div class="pg cvp">${capa(R.l,d.W)}</div>`;
 return `<div class="pg" lang="pt-BR"><div class="pgin">${pg.h}</div><div class="pgft"><span>CÁLCULO DE BALADA · ${R.l.en} · ${esc(R.l.t.toUpperCase())}</span><span>${i+1}</span></div></div>`}
/* Sumário em quantas páginas forem precisas: mede as linhas numa página do tamanho da tela e quebra quando não cabem. */
function sumarioPags(caps,d){const PIH=d.H-d.PY-44;
 const host=document.createElement('div');host.style.cssText=`position:fixed;left:-20000px;top:0;--pw:${d.W}px;--ph:${d.H}px;--px:${d.PX}px;--py:${d.PY}px;--pih:${PIH}px`;document.body.appendChild(host);
 const out=[];let cur;const novo=()=>{const pg=document.createElement('div');pg.className='pg';pg.lang='pt-BR';cur=document.createElement('div');cur.className='pgin';pg.appendChild(cur);host.appendChild(pg);out.push(cur)};
 novo();cur.innerHTML=`<div class="sumh">SUMÁRIO</div><div class="sumb"></div>`;
 caps.slice(1).forEach((c,k)=>{const t=document.createElement('div');t.innerHTML=`<div class="suml" data-go="${c.p}"><b>${k?String(R?.l.e==='bacen'?k:k-1).padStart(2,'0'):'·'}</b><span>${esc(c.t)}</span><em>${c.p+1}</em></div>`;const el=t.firstChild;
  cur.appendChild(el);if(cur.scrollHeight>cur.clientHeight+1&&cur.children.length>1){cur.removeChild(el);novo();cur.innerHTML=`<div class="sumh" style="font-size:22px">SUMÁRIO <span style="color:#888;font-size:15px">(continuação)</span></div><div class="sumb"></div>`;cur.appendChild(el)}});
 const r=out.map(x=>x.innerHTML);host.remove();return r}
function spreadOf(i){return R.two?(i===0?0:Math.floor((i+1)/2)):i}
function pagesOf(s){if(!R.two)return [s];if(s===0)return [-1,0];return [2*s-1,2*s]}
function nSpreads(){const n=R.all.length;return R.two?Math.floor(n/2)+1:n}
/* Livros particulares mudam de tamanho a cada atualização: a posição fica guardada como capítulo + página dentro dele. */
function ref(i){const c=R.l.html!=null&&i!=null?capOf(i):null;return c?{t:c.t,o:i-c.p}:i}
function acha(x){if(!x||typeof x!=='object')return x;const k=R.caps.findIndex(c=>c.t===x.t);return k<0?0:Math.min(R.caps[k].p+x.o,(R.caps[k+1]?.p??R.all.length)-1)}
function capOf(i){let c=null;R.caps.forEach(x=>{if(x.p<=i)c=x});return c}
/* Zoom: R.z = ampliação (1 = página inteira na tela), R.tx/R.ty = posição do livro. Pinça, dois toques, arrastar, roda do mouse e botão usam todos zoomEm/poe. */
const ZMAX=5;
function layout(){const st=R.el.querySelector('.ld-st'),bk=R.el.querySelector('.ld-bk'),d=R.d,W0=R.SW,H0=R.SH,s0=R.sc;
 R.SW=st.clientWidth;R.SH=st.clientHeight;R.bw=R.two?2*d.W:d.W;
 const W=R.SW-(R.two?140:(innerWidth<700?16:120)),H=R.SH-20;R.sc=Math.max(.2,Math.min(W/R.bw,H/d.H));
 bk.style.width=R.bw+'px';bk.style.height=d.H+'px';
 /* girou a tela com zoom: o ponto do meio continua no meio */
 if(R.z>1&&s0){const k=R.sc/s0;R.tx=R.SW/2-(W0/2-R.tx)*k;R.ty=R.SH/2-(H0/2-R.ty)*k}
 poe()}
/* O iPad às vezes muda o tamanho da área sem avisar (teclado, giro, volta de outro app): aí o livro ficava grande, cortado e parado.
   confere() mede de novo e refaz o encaixe; é chamado por ResizeObserver, ao voltar ao app e antes de cada toque. */
function confere(){if(!R||!R.all||R.busy)return;const s=R.el.querySelector('.ld-st'),w=s.clientWidth,h=s.clientHeight;if(!w||!h||(w===R.SW&&h===R.SH))return;
 const two=w>=900&&w/h>1.15;if(two!==R.two){const i=Math.max(0,pagesOf(R.s).find(x=>x>=0)??0);R.two=two;R.s=spreadOf(i);R.z=1;layout();desenha()}else layout()}
/* limites do arrasto: só as páginas que existem (sem o lado vazio da capa) */
function limites(){const s=R.sc*R.z,n=R.all.length,m=12;let a=0,b=R.bw;if(R.two){const [i,j]=pagesOf(R.s);if(i<0)a=R.d.W;if(j>=n)b=R.d.W}
 const w=(b-a)*s,h=R.d.H*s,x=[m,R.SW-w-m],y=[m,R.SH-h-m];return {larga:w>R.SW-2*m,x0:Math.min(...x)-a*s,x1:Math.max(...x)-a*s,y0:Math.min(...y),y1:Math.max(...y)}}
function poe(suave){const st=R.el.querySelector('.ld-st'),bk=R.el.querySelector('.ld-bk'),s=R.sc*R.z,on=R.z>1;
 if(on){const l=limites();R.tx=Math.max(l.x0,Math.min(l.x1,R.tx));R.ty=Math.max(l.y0,Math.min(l.y1,R.ty))}
 else{R.tx=(R.SW-R.bw*s)/2;R.ty=(R.SH-R.d.H*s)/2}
 bk.style.transition=suave&&!matchMedia('(prefers-reduced-motion: reduce)').matches?'transform .22s ease-out':'none';
 bk.style.transform=`translate(${R.tx}px,${R.ty}px) scale(${s})`;
 if(R.on!==on){R.on=on;st.classList.toggle('zoom',on);R.el.classList.toggle('z',on);const b=R.el.querySelector('[data-a=zoom]'),t=on?'Tamanho normal':'Ampliar';b.innerHTML=(on?I.menos:I.zoom)+`<span class="lt">${t}</span>`;b.setAttribute('aria-label',t)}}
/* amplia para z mantendo parado o ponto (x,y) da tela */
function zoomEm(z,x,y,suave){z=Math.max(1,Math.min(ZMAX,z));const k=z/R.z;R.tx=x-(x-R.tx)*k;R.ty=y-(y-R.ty)*k;R.z=z;poe(suave)}
/* página nova com zoom: mantém o tamanho e volta para o começo da página */
function topo(){if(R.z<=1)return;const l=limites();R.ty=1e6;if(l.larga)R.tx=l.x1;poe()}
function desenha(){const bk=R.el.querySelector('.ld-bk'),d=R.d;const [a,b]=pagesOf(R.s);
 const sl=(i,cl,x)=>`<div class="ld-sl ${cl}" style="left:${x}px" data-pg="${i}">${pagHtml(i)}<div class="ld-sh"></div>${R.fita===i&&i>=0?'<div class="ld-fita"></div>':''}</div>`;
 bk.className='ld-bk '+(R.two?'two':'one');
 bk.innerHTML=R.two?sl(a,'l',0)+sl(b,'r',d.W):sl(a,'r',0);
 const n=R.all.length,ps=pagesOf(R.s).filter(i=>i>=0&&i<n);
 R.el.querySelector('.ld-bot input').max=nSpreads()-1;R.el.querySelector('.ld-bot input').value=R.s;
 R.el.querySelector('.ld-bot span').textContent=(ps.length>1?`Páginas ${ps[0]+1}–${ps[1]+1}`:`Página ${(ps[0]??0)+1}`)+` de ${n}`;
 const c=capOf(ps[ps.length-1]??0);R.el.querySelector('.tt b').textContent=c?c.t:'Capa';
 R.el.querySelectorAll('.ld-ar.p').forEach(b=>b.disabled=R.s<=0);R.el.querySelectorAll('.ld-ar.n').forEach(b=>b.disabled=R.s>=nSpreads()-1);
 const fb=R.el.querySelector('[data-a=fita]');const tem=ps.includes(R.fita);fb.classList.toggle('on',tem);fb.querySelector('.lt').textContent=tem?'Tirar a fita':'Marcar página';
 R.el.querySelectorAll('.ld-sum button').forEach(x=>x.classList.toggle('cur',capOf(ps[0]??0)?.p===+x.dataset.go));
 if(R.foco){R.el.classList.toggle('ult',R.s>=nSpreads()-1);R.foco.em?.(ps[0]??0)}else st.set('pos_'+R.l.k,ref(ps[0]??0))}
function vai(alvo,anim=true){alvo=Math.max(0,Math.min(nSpreads()-1,alvo));if(alvo===R.s||R.busy)return;
 const red=matchMedia('(prefers-reduced-motion: reduce)').matches;
 if(!anim||red||Math.abs(alvo-R.s)>1){R.s=alvo;desenha();topo();return}
 const fwd=alvo>R.s,d=R.d,bk=R.el.querySelector('.ld-bk'),dono=R.el;R.busy=true;
 const old=pagesOf(R.s),nw=pagesOf(alvo),T=330;
 const lf=document.createElement('div');lf.className='ld-lf';
 const fase=(left,origin,html,from,to,ease)=>new Promise(res=>{lf.style.transition='none';lf.style.left=left+'px';lf.style.transformOrigin=origin;lf.innerHTML=html+'<i class="ld-dk"></i>';
  lf.style.transform=`perspective(2200px) rotateY(${from}deg)`;lf.style.setProperty('--dk',Math.abs(from)>45?'.35':'0');void lf.offsetWidth;
  lf.style.transition=`transform ${T}ms ${ease}`;lf.style.transform=`perspective(2200px) rotateY(${to}deg)`;lf.style.setProperty('--dk',Math.abs(to)>45?'.35':'0');
  let ok=false;const fim=()=>{if(ok)return;ok=true;res()};lf.addEventListener('transitionend',fim,{once:true});setTimeout(fim,T+120)});
 bk.appendChild(lf);
 const fim=()=>{lf.remove();if(!R||R.el!==dono)return;R.busy=false;R.s=alvo;desenha();topo();confere()};
 let p;
 if(R.two){const L=bk.querySelector('.ld-sl.l'),Rr=bk.querySelector('.ld-sl.r');
  if(fwd){Rr.innerHTML=pagHtml(nw[1])+'<div class="ld-sh"></div>';
   p=fase(d.W,'left center',pagHtml(old[1]),0,-90,'ease-in').then(()=>fase(0,'right center',pagHtml(nw[0]),90,0,'ease-out'))}
  else{L.innerHTML=pagHtml(nw[0])+'<div class="ld-sh"></div>';
   p=fase(0,'right center',pagHtml(old[0]),0,90,'ease-in').then(()=>fase(d.W,'left center',pagHtml(nw[1]),-90,0,'ease-out'))}}
 else{const S=bk.querySelector('.ld-sl');
  if(fwd){S.innerHTML=pagHtml(nw[0]);p=fase(0,'left center',pagHtml(old[0]),0,-90,'ease-in')}
  else{p=fase(0,'left center',pagHtml(nw[0]),-90,0,'ease-out')}}
 p.then(fim,fim)}
/* foco = {so:[títulos], rot, fim}: abre só esses capítulos, sem capa, sumário nem marcação; o botão da última página chama fim() */
async function abrir(id,pagina,foco){const l=LIVROS.find(x=>x.k===id)||PRIV.find(x=>x.k===id)||CONC.find(x=>x.k===id)||LIVROS.find(x=>x.e==='pas1'&&x.id===id);if(!l||!l.ok)return;if(l.html==null&&window.MPLivros.pode&&!window.MPLivros.pode(l.en)){location.hash='comprar';return}css();fechar(true);document.activeElement?.blur?.();
 const el=document.createElement('div');el.className='ld';el.setAttribute('role','dialog');el.setAttribute('aria-label','Apostila de '+l.t);
 el.innerHTML=`<div class="ld-top"><div class="tt"><small>${esc(l.t)} · ${l.en}</small><b>Abrindo…</b></div>
${foco?'<span class="pl-clk"></span>':''}<button class="ld-bt" data-a="fita">${I.fita}<span class="lt">Marcar página</span></button><button class="ld-bt" data-a="zoom">${I.zoom}<span class="lt">Ampliar</span></button><button class="ld-bt" data-a="sum">${I.sum}<span class="lt">Sumário</span></button><button class="ld-bt x" data-a="x" aria-label="Fechar">${I.x}</button></div>
<div class="ld-st"><div class="ld-load"><div>Preparando a apostila…</div></div><div class="ld-bk"></div><button class="ld-ar p" data-a="p" aria-label="Página anterior">${I.p}</button><button class="ld-ar n" data-a="n" aria-label="Próxima página">${I.n}</button>
<div class="ld-sum"><h3>SUMÁRIO</h3><ol></ol></div></div>
<div class="ld-bot"><button class="ld-ar p" data-a="p" aria-label="Página anterior">${I.p}</button><input type="range" min="0" max="0" value="0" aria-label="Página"><span></span><button class="ld-ar n" data-a="n" aria-label="Próxima página">${I.n}</button></div>`;
 document.body.appendChild(el);document.body.style.overflow='hidden';
 R={l,el,s:0,z:1,tx:0,ty:0,on:false,foco,fita:foco?null:st.get('fita_'+l.k)};if(foco){el.classList.add('so');el.querySelector('.ld-bot').insertAdjacentHTML('beforebegin',`<div class="ld-fim"><button data-a="fim">${esc(foco.rot||'Terminei de ler')}</button></div>`)}
 try{if(await montar(pagina)===false)return}catch(e){if(R?.el!==el)return;el.querySelector('.ld-load').innerHTML=`<div>${esc(e.message||'Erro ao abrir.')}</div><button class="ld-bt" data-a="x">Fechar</button>`}
 bind(el)}
async function montar(pagina){const el=R.el,st0=el.querySelector('.ld-st');const two=st0.clientWidth>=900&&st0.clientWidth/st0.clientHeight>1.15;const mode=innerWidth<600?'p':'g';
 const eu=R,P=await paginar(R.l,mode);if(R!==eu)return false;R.d=P.d;R.two=two;
 let k=1,caps,sp;for(let t=0;t<4;t++){caps=[{t:'Sumário',p:1},...P.caps.map(c=>({t:c.t,p:c.p+1+k}))];sp=sumarioPags(caps,R.d);if(sp.length===k)break;k=sp.length}R.caps=caps;
 R.all=[{cover:1},...sp.map(h=>({h})),...P.pages.map(h=>({h}))];
 if(R.foco){const all=[],cs=[];for(const t of R.foco.so){const i=caps.findIndex(c=>c.t===t);if(i<0)continue;cs.push({t,p:all.length});let pg=R.all.slice(caps[i].p,caps[i+1]?caps[i+1].p:R.all.length);
   /* só um trecho do capítulo: do título `de` até a página em que começa o título `ate` */
   const ha=x=>pg.findIndex(q=>[...(q.h||'').matchAll(/<h2[^>]*>([\s\S]*?)<\/h2>/g)].some(m=>m[1].replace(/<[^>]+>/g,'').trim().startsWith(x)));const fi=R.foco.ate?ha(R.foco.ate):-1,co=R.foco.de?ha(R.foco.de):-1;if(fi>=0)pg=pg.slice(0,fi+1);if(co>0)pg=pg.slice(co);all.push(...pg)}
  if(!all.length)throw new Error('Não achei esse capítulo na apostila.');R.all=all;R.caps=caps=cs;pagina=R.foco.pos||0}
 const bk=el.querySelector('.ld-bk');bk.style.setProperty('--pw',R.d.W+'px');bk.style.setProperty('--ph',R.d.H+'px');bk.style.setProperty('--px',R.d.PX+'px');bk.style.setProperty('--py',R.d.PY+'px');bk.style.setProperty('--pih',(R.d.H-R.d.PY-44)+'px');
 el.querySelector('.ld-sum ol').innerHTML=caps.map((c,k)=>`<li><button data-go="${c.p}"><b>${k?String(R?.l.e==='bacen'?k:k-1).padStart(2,'0'):'·'}</b><span>${esc(c.t)}</span><em>pág. ${c.p+1}</em></button></li>`).join('');
 el.querySelector('.ld-load').remove();
 if(typeof pagina==='string'){const c=caps.find(x=>x.t===pagina);pagina=c?c.p:null}
 R.fita=acha(R.fita);const ini=acha(pagina!=null?pagina:st.get('pos_'+R.l.k))||0;R.s=spreadOf(Math.min(ini,R.all.length-1));layout();desenha()}
/* Gestos do leitor: pinça (tamanho livre), dois toques, arrastar com embalo; sem zoom, deslizar vira a página. Com zoom, deslizar a partir da borda também vira. */
function gestos(sg){const bk=sg.querySelector('.ld-bk'),vivo=()=>R&&R.all&&sg.isConnected,fora=t=>!vivo()||t.closest('.ld-sum,.ld-ar');
 let g=null,toque=null,quadro=0,anda=0;
 /* gesto do sistema (print, central, Apple Pencil) pode engolir o fim de um toque: o dedo que ficou "preso" na lista é ignorado, senão a pinça nunca mais funciona */
 const visto=new Map(),preso=new Set(),dedos=e=>[...e.touches].filter(t=>!preso.has(t.identifier));
 const chega=e=>{const n=performance.now(),nv=new Set([...e.changedTouches].map(t=>t.identifier)),ha=new Set([...e.touches].map(t=>t.identifier));
  for(const k of visto.keys())if(!ha.has(k)){visto.delete(k);preso.delete(k)}
  for(const t of e.touches){const k=t.identifier;if(nv.has(k)){preso.delete(k);visto.set(k,n)}else if(n-(visto.get(k)??0)>1500)preso.add(k)}};
 const sai=e=>{for(const t of e.changedTouches){visto.delete(t.identifier);preso.delete(t.identifier)}};
 const pt=t=>{const b=sg.getBoundingClientRect();return {x:t.clientX-b.left,y:t.clientY-b.top}};
 const pede=()=>{if(!quadro)quadro=requestAnimationFrame(()=>{quadro=0;if(vivo())poe()})};
 const para=()=>{cancelAnimationFrame(anda);anda=0};
 const par=T=>{const a=pt(T[0]),b=pt(T[1]);return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.max(20,Math.hypot(a.x-b.x,a.y-b.y))}};
 const um=(p,pin)=>{const l=R.z>1?limites():null;g={t:'um',x:p.x,y:p.y,px:p.x,py:p.y,tm:performance.now(),vx:0,vy:0,pin,esq:!l||R.tx>=l.x1-2,dir:!l||R.tx<=l.x0+2}};
 const arrasta=p=>{const n=performance.now(),dt=Math.max(1,n-g.tm),dx=p.x-g.px,dy=p.y-g.py;g.vx=.6*dx/dt+.4*g.vx;g.vy=.6*dy/dt+.4*g.vy;g.px=p.x;g.py=p.y;g.tm=n;if(R.z>1){R.tx+=dx;R.ty+=dy;pede()}};
 const embalo=()=>{let vx=g.vx,vy=g.vy,t=performance.now();if(t-g.tm>60||Math.hypot(vx,vy)<.15)return;
  const f=n=>{if(!vivo()||R.z<=1)return;const dt=Math.min(40,n-t);t=n;R.tx+=vx*dt;R.ty+=vy*dt;const k=Math.exp(-dt/280);vx*=k;vy*=k;poe();anda=Math.hypot(vx,vy)>.02?requestAnimationFrame(f):0};anda=requestAnimationFrame(f)};
 sg.addEventListener('touchstart',e=>{chega(e);if(fora(e.target)){g=null;return}para();confere();const T=dedos(e);
  if(T.length===2&&!R.busy){const p=par(T);bk.style.willChange='transform';g={t:'pin',...p,z:R.z};toque=null}
  else if(T.length===1)um(pt(T[0]),false)},{passive:true});
 sg.addEventListener('touchmove',e=>{const n=performance.now();for(const t of e.changedTouches)visto.set(t.identifier,n);if(!g||!vivo())return;const T=dedos(e);if(e.cancelable&&(e.touches.length>1||R.z>1))e.preventDefault();
  if(g.t==='pin'&&T.length>=2){const p=par(T),z=Math.max(1,Math.min(ZMAX,R.z*p.d/g.d)),k=z/R.z;R.tx=p.x-(g.x-R.tx)*k;R.ty=p.y-(g.y-R.ty)*k;R.z=z;g.x=p.x;g.y=p.y;g.d=p.d;pede()}
  else if(g.t==='um'&&T.length===1)arrasta(pt(T[0]))},{passive:false});
 sg.addEventListener('touchend',e=>{sai(e);if(!g||!vivo())return;const T=dedos(e);
  if(g.t==='pin'){if(T.length>=2)return;bk.style.willChange='';if(R.z<1.06)zoomEm(1,0,0,true);if(T.length===1)um(pt(T[0]),true);else g=null;return}
  if(T.length)return;
  const p=pt(e.changedTouches[0]),dx=p.x-g.x,dy=p.y-g.y,ag=performance.now(),q=g;
  if(!q.pin&&Math.hypot(dx,dy)<10){g=null;
   if(e.target.closest('button,i,[data-go],a')){toque=null;return}
   if(toque&&ag-toque.t<320&&Math.hypot(p.x-toque.x,p.y-toque.y)<40){toque=null;if(e.cancelable)e.preventDefault();if(R.z>1)zoomEm(1,0,0,true);else zoomEm(2,p.x,p.y,true)}
   else toque={t:ag,x:p.x,y:p.y};return}
  toque=null;const lim=R.z>1?80:45;
  if(!q.pin&&Math.abs(dx)>lim&&Math.abs(dx)>Math.abs(dy)*(R.z>1?1.6:1)&&(dx<0?q.dir:q.esq)){g=null;vai(R.s+(dx<0?1:-1));return}
  if(R.z>1)embalo();g=null},{passive:false});
 sg.addEventListener('touchcancel',e=>{sai(e);g=null;toque=null;bk.style.willChange='';if(vivo()&&R.z<1.06)zoomEm(1,0,0)});
 /* o Safari tem a própria pinça na página: aqui ela é do livro */
 ['gesturestart','gesturechange'].forEach(n=>R.el.addEventListener(n,e=>e.preventDefault()));
 /* computador: Ctrl + roda (ou pinça no trackpad) amplia, roda anda, mouse arrasta */
 sg.addEventListener('wheel',e=>{if(fora(e.target))return;if(e.ctrlKey||e.metaKey){e.preventDefault();para();const p=pt(e);zoomEm(R.z*Math.exp(-Math.max(-60,Math.min(60,e.deltaY))*.01),p.x,p.y)}else if(R.z>1){e.preventDefault();para();const u=e.deltaMode===1?16:1;R.tx-=e.deltaX*u;R.ty-=e.deltaY*u;pede()}},{passive:false});
 sg.addEventListener('mousedown',e=>{if(e.button||fora(e.target)||R.z<=1)return;para();e.preventDefault();um(pt(e),false);let foi=false;const i=pt(e);
  const mv=v=>{if(!g||!vivo())return;const p=pt(v);if(Math.hypot(p.x-i.x,p.y-i.y)>5)foi=true;arrasta(p)};
  const up=()=>{removeEventListener('mousemove',mv);removeEventListener('mouseup',up);g=null;if(foi){const c=k=>{k.stopPropagation();k.preventDefault()};sg.addEventListener('click',c,{capture:true,once:true});setTimeout(()=>sg.removeEventListener('click',c,true),0)}};
  addEventListener('mousemove',mv);addEventListener('mouseup',up)});
 if(matchMedia('(pointer:coarse)').matches&&!st.get('dica_pinca')){st.set('dica_pinca',1);const d=document.createElement('div');d.className='ld-dica';d.setAttribute('role','status');d.textContent='Abra dois dedos na página para ampliar. Dois toques voltam ao tamanho normal.';sg.appendChild(d);const some=()=>{d.style.opacity=0;setTimeout(()=>d.remove(),400)};setTimeout(some,5000);sg.addEventListener('touchmove',some,{once:true,passive:true})}}
function bind(el){
 el.addEventListener('click',e=>{const t=e.target;confere();
  const a=t.closest('[data-a]')?.dataset.a;
  if(a==='x'){fechar();return}
  if(a==='fim'){const f=R.foco?.fim;fechar();f?.();return}
  if(a==='p'){vai(R.s-1);return}if(a==='n'){vai(R.s+1);return}
  if(a==='sum'){el.querySelector('.ld-sum').classList.toggle('on');return}
  if(a==='zoom'){if(!R.all)return;if(R.z>1)zoomEm(1,0,0,true);else zoomEm(1.7,R.SW/2,0,true);return}
  if(a==='fita'){const ps=pagesOf(R.s).filter(i=>i>=0&&i<R.all.length);if(ps.includes(R.fita)){R.fita=null}else{R.fita=ps[ps.length-1]}st.set('fita_'+R.l.k,ref(R.fita));desenha();return}
  const go=t.closest('[data-go]');if(go){el.querySelector('.ld-sum').classList.remove('on');vai(spreadOf(+go.dataset.go),false);return}
  const chip=t.closest('.bq-r i');if(chip){const bx=chip.closest('.bq');treinar(bx,+chip.closest('.bq-r').dataset.y,+chip.textContent,chip.dataset.q);return}
  const go2=t.closest('.bq-go');if(go2){treinar(go2.closest('.bq'));return}
  if(el.querySelector('.ld-sum.on')&&!t.closest('.ld-sum'))el.querySelector('.ld-sum').classList.remove('on')});
 el.querySelector('.ld-bot input').addEventListener('input',e=>vai(+e.target.value,false));
 gestos(el.querySelector('.ld-st'));
 R.onkey=e=>{if(!R)return;if(e.key==='ArrowRight')vai(R.s+1);if(e.key==='ArrowLeft')vai(R.s-1);if(e.key==='Escape')fechar()};document.addEventListener('keydown',R.onkey);
 let tm=0;R.onrs=()=>{if(!R||!R.all)return;confere();clearTimeout(tm);tm=setTimeout(confere,400)};
 EV.forEach(([o,n])=>o?.addEventListener(n,R.onrs));if(window.ResizeObserver){R.ro=new ResizeObserver(R.onrs);R.ro.observe(el.querySelector('.ld-st'))}confere()}
const EV=[[window,'resize'],[window,'orientationchange'],[window,'pageshow'],[window,'focus'],[document,'visibilitychange'],[window.visualViewport,'resize']];
function treinar(bx,y,n,q){if(R.l.treinar){const f=R.l.treinar,o={lista:bx.dataset.s,sim:bx.dataset.sim,q,volta:{id:R.l.k,p:ref(pagesOf(R.s).filter(i=>i>=0)[0])}};fechar();f(o);return}
 let f=[],ids=null;try{f=JSON.parse(bx.dataset.f)}catch(e){}try{if(bx.dataset.i)ids=JSON.parse(bx.dataset.i)}catch(e){}
 if(!ids)ids=[...bx.querySelectorAll('.bq-r')].flatMap(rw=>[...rw.querySelectorAll('i')].map(i=>[+rw.dataset.y,+i.textContent]));
 const nome=bx.dataset.nome||(bx.querySelector('p strong')||{}).textContent||'';const pr=bx.dataset.p||R.l.e;
 const volta={id:R.l.k,p:pagesOf(R.s).filter(i=>i>=0)[0]};fechar();
 if(window.MPTreinar)window.MPTreinar({f,y,n,p:pr,volta,ids,nome})}
function fechar(silencioso){if(!R)return;document.removeEventListener('keydown',R.onkey);EV.forEach(([o,n])=>o?.removeEventListener(n,R.onrs));R.ro?.disconnect();R.el.remove();R=null;document.body.style.overflow=''}
window.MPLivros={capa:(l,w)=>{css();return capa(l,w)},aberto:()=>R?R.l.k:null,estante,abrir,fechar,LIVROS,registrar,juntar,prateleira};
})();
