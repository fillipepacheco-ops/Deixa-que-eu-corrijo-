# Arquivos da Mentoria PAS (ramo só de arquivos, sem deploy na Vercel)

Servido pelo jsDelivr para o app Mentoria PAS (mentoria-pas.vercel.app). O index.html da Vercel é um carregador
que busca `app/index.html` deste ramo num commit fixo e troca `%%MPBASE%%` pelo endereço desse commit.

- `app/index.html`: o app inteiro
- `leitor.js`: estante 3D (PAS 1, 2 e 3) e leitor de apostilas com página que vira em 3D. A lista `PRONTOS` diz quais livros estão na estante.
- `livros/<etapa>-<materia>.html`: conteúdo de cada apostila para o leitor
- `capa-<etapa>.webp`: capa base de cada etapa (o nome da matéria é desenhado por cima)
- `fontes/`: apostila original em HTML e mapa capítulo → temas do banco de questões
- `ferramentas/livro_fragment.py`: gera `livros/...html` a partir de `fontes/`
