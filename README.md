# Arquivos da Mentoria PAS (ramo só de arquivos, sem deploy na Vercel)

Servido pelo jsDelivr para o app Mentoria PAS (mentoria-pas.vercel.app). O index.html da Vercel é um carregador
que busca `app/index.html` deste ramo num commit fixo e troca `%%MPBASE%%` pelo endereço desse commit.

- `app/index.html`: o app inteiro
- `loja.js`: página de vendas (#comprar), trava por etapa, checkout da InfinitePay e aba Gestão do professor. Quem libera é a função `loja` do Supabase.
- `leitor.js`: estante 3D (PAS 1, 2 e 3) e leitor de apostilas com página que vira em 3D. A lista `PRONTOS` diz quais livros estão na estante.
- `livros/<etapa>-<materia>.bin`: conteúdo de cada apostila, fechado (AES-GCM). A chave de cada etapa está em `public.apostila_chaves` (Supabase), que só responde a quem comprou a etapa. Nunca grave aqui a chave nem o `.html` aberto.
- `ferramentas/apostilas_cifra.py`: abre e fecha as apostilas (`abrir pas1`, `fechar pas1`)
- `capa-<etapa>.webp`: capa base de cada etapa (o nome da matéria é desenhado por cima)
- `fontes/`: apostila original (`.bin`, fechada do mesmo jeito) e mapa capítulo → temas do banco de questões
- `ferramentas/livro_fragment.py`: gera `livros/...html` a partir de `fontes/`
- `sedf.js` e `sedf/*.bin`: área de estudo SEDF, particular. Só aparece para quem tem linha em `public.sedf_acesso` (Supabase). O conteúdo é cifrado e a chave fica nessa tabela, protegida por RLS; nunca grave a chave aqui.
- `ferramentas/sedf_build.mjs`: gera `sedf/*.bin` a partir das fontes das apostilas da SEDF, que ficam fora deste repositório
