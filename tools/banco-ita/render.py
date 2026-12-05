import sys, os, pypdfium2 as pdfium
y, f = sys.argv[1], sys.argv[2]
out = f"/tmp/ita/pages/{y}"; os.makedirs(out, exist_ok=True)
pdf = pdfium.PdfDocument(f)
for i in range(len(pdf)):
    p = pdf[i]
    img = p.render(scale=200/72, grayscale=True).to_pil()
    img.save(f"{out}/p{i+1:03d}.png")
print(y, len(pdf))
