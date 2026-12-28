# Como publicar a Mentoria (desde 27/12/2026)
1. `git fetch`, partir da ponta do ramo `mentoria-apostilas`, commit e push. V = esse commit.
2. create_deployment (name e project `mentoria-pas`, target production, skipAutoDetectionConfirmation "1") com 5 arquivos:
   - `vercel.json` e `build.mjs` desta pasta (utf-8), trocando `%%V%%` por V no build.mjs;
   - `public/professor.jpg` (sha 66a004967ebbf58caf05978b9d18df10a17fd4be, 26249), `public/sw.js` (sha 6bffa4d3ca2d88b48b7c5ec143b7101c20aa0c87, 773), `public/manifest.webmanifest` (sha 9ccbd3aff4fd174bcf29bc22559b559fa9ded1e3, 249).
3. A Vercel baixa o app do GitHub no commit V e publica como página comum. Esperar READY e conferir `V='...'` no começo da página. Se a montagem falhar, o site antigo continua no ar.

O build publica página, scripts, capas, livros cifrados, comentários, math e sedf em `/v/@<V>/`; `%%MPBASE%%` vira esse endereço. Arquivo ou pasta nova que o app use: acrescentar à lista do build.mjs. Quem está com a versão anterior aberta é atendido pelo jsDelivr (rewrite do vercel.json).
Não voltar a usar document.write nem `<script type="module">`. O antigo carregador (`ferramentas/carregador-vercel.html`) não serve mais.
CUIDADO: clonar o ramo inteiro. Em 27/12/2026 um `git add ferramentas` numa cópia parcial apagou as ferramentas do ramo (restauradas).
