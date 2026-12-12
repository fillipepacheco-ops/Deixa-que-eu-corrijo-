# Banco de Questões — Vestibular UnB

Provas de Conhecimentos II e III do Vestibular UnB (Cebraspe) de 2019, 2022, 2023, 2024 e 2025.
A língua estrangeira (Conhecimentos I) fica de fora, como no PAS.

1. Os cadernos ficam em `/tmp/unbpdf/ANO-CAD.pdf` (CAD 2 = Conhecimentos II, 3 = Conhecimentos III).
   Nos anos em que o caderno do 1º dia traz a língua estrangeira junto (2019 e 2023), só entram as
   páginas a partir de "PROVA DE CONHECIMENTOS II".
2. `unb_extract.py ANO-CAD caderno.pdf out` extrai itens, textos-base e figuras (mesmo extrator do PAS).
3. `gab.py` lê os gabaritos definitivos → `gabaritos.json` (X = anulado, TIPOD = discursivo).
4. `manual.txt` é a classificação revisada item a item (códigos de `../banco-enem/taxonomy.py`).
5. `package_unb.py` junta tudo (recortes das alternativas que são figura e correções da fonte
   matemática de 2023) e grava `src/data/banco/unb.json`, `unb_textos.json` e `public/banco/unb/`.
6. `check.py` e `cover.py` conferem gabarito × alternativas e se o texto do PDF foi todo extraído.
