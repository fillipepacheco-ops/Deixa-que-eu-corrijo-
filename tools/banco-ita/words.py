"""Palavras de cada página em px (200 dpi): camada de texto do PDF ou OCR (tesseract tsv)."""
import json, os, sys, glob, csv
import pdfplumber
S = 200 / 72
FILES = {"2019": "373720df-2019_fase1.pdf", "2020": None, "2021": "ce2002ea-2021_fase1.pdf", "2022": "d3dfc159-2022_fase1.pdf",
         "2023": "79c7795c-2023_fase1.pdf", "2024": "fbe5be2d-2024_fase1.pdf", "2025": "5afb2c95-2025_fase1.pdf", "2026": None}
os.makedirs("words", exist_ok=True)
def ocr(y, i):
    ws = []
    with open(f"ocr/{y}_p{i:03d}.tsv", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            t = (r.get("text") or "").strip()
            if r["level"] == "5" and t and float(r["conf"]) > -1:
                x, yy, w, h = int(r["left"]), int(r["top"]), int(r["width"]), int(r["height"])
                ws.append([t, x, yy, x + w, yy + h])
    return ws
for y in sys.argv[1:]:
    pages = []
    if FILES[y]:
        pdf = pdfplumber.open("/mnt/user-data/uploads/" + FILES[y])
        for p in pdf.pages:
            ws = p.extract_words(x_tolerance=1.5, y_tolerance=2, keep_blank_chars=False, use_text_flow=False)
            if len(ws) >= 60:
                pages.append([[w["text"], round(w["x0"] * S), round(w["top"] * S), round(w["x1"] * S), round(w["bottom"] * S)] for w in ws])
            else:
                pages.append(ocr(y, len(pages) + 1))
    else:
        n = len(glob.glob(f"pages/{y}/p*.png"))
        for i in range(1, n + 1):
            pages.append(ocr(y, i))
    json.dump(pages, open(f"words/{y}.json", "w"), ensure_ascii=False)
    print(y, len(pages), sum(map(len, pages)))
