/* Montagem do site na Vercel: baixa o ramo mentoria-apostilas no commit V e publica o app inteiro no próprio endereço
   (página, scripts, capas, livros cifrados), para abrir também no navegador do Instagram e do TikTok.
   A pasta /v/@<commit>/ precisa ter o "@": o app lê o commit ali para saber se há versão nova. */
import {mkdir,writeFile,readFile,cp,stat,readdir} from 'node:fs/promises';
import {execSync} from 'node:child_process';
const V='%%V%%';
const TGZ=process.env.MP_TGZ||'https://codeload.github.com/fillipepacheco-ops/Deixa-que-eu-corrijo-/tar.gz/'+V;
let buf;for(let i=0;;i++){try{const r=await fetch(TGZ);if(!r.ok)throw new Error('GitHub: '+r.status);buf=Buffer.from(await r.arrayBuffer());break}catch(e){if(i>4)throw e;await new Promise(k=>setTimeout(k,3000))}}
await writeFile('ramo.tgz',buf);execSync('mkdir -p ramo && tar -xzf ramo.tgz -C ramo --strip-components=1');
const B='/v/@'+V+'/',D='public'+B;await mkdir(D,{recursive:true});
for(const f of ['supabase.js','leitor.js','plano.js','loja.js','sedf.js','sedf_plano.js','concursos.js','logica.js','capa-pas1.webp','capa-pas2.webp','capa-pas3.webp']){
  if((await stat('ramo/'+f)).size<5000)throw new Error(f+' veio incompleto');await cp('ramo/'+f,D+f)}
for(const p of ['capas','livros','comentarios','math','sedf','concursos']){
  await cp('ramo/'+p,D+p,{recursive:true,filter:s=>!s.endsWith('.html')});console.log(p,(await readdir(D+p)).length)}
let h=await readFile('ramo/app/index.html','utf8');if(!h.trimEnd().endsWith('</html>')||h.includes('%%MPJS%%'))throw new Error('index.html inesperado');
/* o V='...' abaixo é lido pelas telas já abertas para saber que há versão nova */
h=h.split('%%MPBASE%%').join(B).replace('<meta charset="utf-8">',"<meta charset=\"utf-8\">\n<!-- V='"+V+"' -->");
await writeFile('public/index.html',h);console.log('index.html',h.length);
