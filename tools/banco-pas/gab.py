"""Gabaritos definitivos do PAS 1 -> gabaritos.json {ano: {"11": "C", ..., "48": "625", "62": "D*"}}
Só a Parte II (itens de 11 em diante). X = anulado; TIPOD = discursivo."""
import json, re, subprocess
F = {2015: "524f0994-pas-1-gabarito-2015.pdf", 2016: "853aff7d-2016_gab.pdf", 2017: "6950fc1d-Gab_Definitivo_PAS1313_001_01.PDF", 2018: "18f6c6d0-Gab_Definitivo_405_PAS1_001_01.PDF",
     2019: "835e5a39-Gab_Definitivo_461_PAS_1_2019_Matriz.PDF", 2020: "1cc3cb69-Gab_Definitivo_570_PAS1_002_01.PDF", 2021: "f0bae409-Gab_Definitivo_637_PAS1_002_01.PDF",
     2022: "21153029-Gab_Definitivo_760_PAS1_001_01.PDF", 2023: "0ca8fa26-Gab_Definitivo_882_PAS1_001_01.PDF",
     2024: "26651c70-Gab_Definitivo_985_PAS1_001_01.PDF", 2025: "9e8052de-2025_GAB.pdf"}
out = {}
for y, f in F.items():
    t = subprocess.run(["pdftotext", "-layout", "/mnt/user-data/uploads/" + f, "-"], capture_output=True, text=True).stdout
    lines = t.split("\n")
    pairs = []
    for i, l in enumerate(lines):
        if l.strip().startswith("Item"):
            items = l.split()[1:]
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            g = re.sub(r"(?i)tipo\s+d", "TIPOD", lines[j]).split()
            if g and g[0] == "Gabarito":
                pairs += list(zip(items, g[1:]))
    # a Parte II começa no primeiro "11" depois dos blocos de 1 a 10
    start = next(k for k, (it, _) in enumerate(pairs) if it == "11")
    d = {}
    for it, g in pairs[start:]:
        if it == "0" or not it.isdigit():
            continue
        d[it] = g.upper()
    out[str(y)] = d
    print(y, len(d), sum(v == "X" for v in d.values()), "anulados")
json.dump(out, open("gabaritos.json", "w"), indent=1)
