"""Gabaritos definitivos do PAS 1 -> gabaritos.json {ano: {"11": "C", ..., "48": "625", "62": "D*"}}
Só a Parte II (itens de 11 em diante). X = anulado; TIPOD = discursivo."""
import json, re, subprocess
F = {2016: "5234063b-Gab2016.pdf", 2017: "46430738-Gab2017.PDF", 2018: "54fd9b4e-Gab2018.PDF", 2019: "c9a01a26-Gab2019.PDF", 2020: "50e1d1d5-Gab2020.pdf",
     2021: "d59419f7-Gab2021.PDF", 2022: "9853f15b-Gab2022.PDF", 2023: "2203b621-Gab2023.PDF", 2024: "b5877b48-Gab2024.PDF", 2025: "d17f064e-Gab2025.pdf"}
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
