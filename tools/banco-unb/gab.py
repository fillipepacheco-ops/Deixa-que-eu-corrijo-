"""Gabaritos definitivos do Vestibular UnB -> gabaritos.json {"2023-2": {"1": "C", ..., "83": "32", "84": "TIPOD"}}
Caderno 2 = Prova de Conhecimentos II, caderno 3 = Prova de Conhecimentos III. A língua estrangeira
(Conhecimentos I, itens 1 a 30 de cada língua) fica de fora: vale a última sequência que começa em 1.
X = anulado; TIPOD = discursivo."""
import json, re, subprocess
U = "/mnt/user-data/uploads/"
F = {"2019-2": "6d89a2b5-GAB_DEFINITIVO_MATRIZ_430_VEST2019_001.PDF", "2019-3": "98ecb11b-GAB_DEFINITIVO_MATRIZ_430_VEST2019_002.PDF",
     "2022-2": "6fbb98b4-GAB_DEFINITIVO_649_VEST22_002_01.PDF", "2022-3": "efd5c678-GAB_DEFINITIVO_650_VEST22_003_01.PDF",
     "2023-2": "02997454-GAB_DEFINITIVO_751_VESTUNB23_001_01.PDF", "2023-3": "b38e87a9-GAB_DEFINITIVO_751_VESTUNB23_002_01.PDF",
     "2024-2": "5cb69bd7-GAB_DEFINITIVO_901_VEST_UNB_2024_002_01.PDF", "2024-3": "c158a592-GAB_DEFINITIVO_902_VEST_UNB_2024_003_01.PDF",
     "2025-2": "e4dc0392-GAB_DEFINITIVO_009_VEST_UNB_2025_002_01.PDF", "2025-3": "19db28c5-GAB_DEFINITIVO_009_VEST_UNB_2025_003_01.PDF",
     "2026-2": "3cc13ff6-Gab2026.pdf", "2026-3": "ec9bceae-Gab26.pdf"}
out = {}
for k, f in F.items():
    t = subprocess.run(["pdftotext", "-layout", U + f, "-"], capture_output=True, text=True).stdout
    lines = t.split("\n")
    pairs = []
    for i, l in enumerate(lines):
        if l.strip().startswith("Item"):
            items = l.split()[1:]
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            g = re.sub(r"(?i)tipo\s*d", "TIPOD", lines[j]).split()
            if g and g[0] == "Gabarito":
                pairs += list(zip(items, g[1:]))
    pairs = [(a, b) for a, b in pairs if a != "0"]
    start = max((i for i, (a, _) in enumerate(pairs) if a == "1"), default=0)  # 2026 (Conhecimentos II): começa no item 21
    d = {a: b.upper() for a, b in pairs[start:] if a.isdigit()}
    out[k] = d
    print(k, len(d), "anulados", sum(v == "X" for v in d.values()), "outros", {n: v for n, v in d.items() if v not in "CEX"})
json.dump(out, open("gabaritos.json", "w"), indent=1)
