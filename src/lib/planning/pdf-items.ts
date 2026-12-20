/**
 * Pedaços de texto de um PDF com posição (pdf.js), página a página.
 * Usado no navegador (ao subir o arquivo) e nos testes (Node).
 */
type PdfJs = typeof import("pdfjs-dist/legacy/build/pdf.mjs");

export interface PdfItem {
  page: number; // 1, 2, ...
  str: string;
  x: number;
  y: number; // linha de base, a partir de baixo
  w: number;
  h: number;
  font: string;
}

export interface PdfPageSize {
  width: number;
  height: number;
}

export interface PdfItems {
  pages: PdfPageSize[];
  items: PdfItem[];
}

export async function readPdfItems(pdfjs: PdfJs, data: ArrayBuffer | Uint8Array): Promise<PdfItems> {
  const bytes = new Uint8Array(data instanceof Uint8Array ? data : new Uint8Array(data)).slice();
  const task = pdfjs.getDocument({ data: bytes });
  const doc = await task.promise;
  const pages: PdfPageSize[] = [];
  const items: PdfItem[] = [];
  try {
    for (let i = 1; i <= doc.numPages; i++) {
      const page = await doc.getPage(i);
      const vp = page.getViewport({ scale: 1 });
      pages.push({ width: vp.width, height: vp.height });
      const tc = await page.getTextContent();
      for (const raw of tc.items) {
        if (!("str" in raw) || !raw.str.trim()) continue;
        const t = raw.transform as number[];
        items.push({
          page: i,
          str: raw.str,
          x: t[4],
          y: t[5],
          w: raw.width,
          h: raw.height || Math.abs(t[3]) || 10,
          font: raw.fontName ?? "",
        });
      }
      page.cleanup();
    }
  } finally {
    await task.destroy();
  }
  return { pages, items };
}
