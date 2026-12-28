/* Montagem do site na Vercel: baixa o app do ramo mentoria-apostilas (no commit V) e publica como página comum.
   Sem document.write e com os scripts no próprio endereço, para abrir também no navegador do Instagram e do TikTok. */
import {mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const V='%%V%%';
const RAW=process.env.MP_RAW||'https://raw.githubusercontent.com/fillipepacheco-ops/Deixa-que-eu-corrijo-/'+V+'/';
const B='https://cdn.jsdelivr.net/gh/fillipepacheco-ops/Deixa-que-eu-corrijo-@'+V+'/';
const baixa=async f=>{for(let i=0;;i++){try{const r=await fetch(RAW+f);if(!r.ok)throw new Error(f+': '+r.status);return await r.text()}catch(e){if(i>4)throw e;await new Promise(k=>setTimeout(k,3000))}}};
const dir='js/'+V.slice(0,12)+'/';await mkdir('public/'+dir,{recursive:true});
for(const f of ['supabase.js','leitor.js','plano.js','loja.js']){const t=(await baixa(f)).split('%%MPBASE%%').join(B);if(t.length<20000)throw new Error(f+' veio incompleto');await writeFile('public/'+dir+f,t);console.log(f,t.length,createHash('sha1').update(t).digest('hex'))}
let h=await baixa('app/index.html');if(!h.includes('%%MPJS%%')||!h.trimEnd().endsWith('</html>'))throw new Error('index.html inesperado');
/* o V='...' abaixo é lido pelas telas já abertas para saber que há versão nova */
h=h.split('%%MPJS%%').join('/'+dir).split('%%MPBASE%%').join(B).replace('<meta charset="utf-8">',"<meta charset=\"utf-8\">\n<!-- V='"+V+"' -->");
await writeFile('public/index.html',h);console.log('index.html',h.length);
