/**
 * DOIS CARTÕES-RESPOSTA POR FOLHA (economia de papel).
 *
 * Cada cartão A4 é reduzido para A5 (fator 1/√2, a proporção não muda) e dois
 * ficam lado a lado numa folha A4 deitada, com uma linha tracejada para recortar.
 * Depois de recortado, cada metade é um cartão completo (4 quadrados pretos,
 * código, nome do aluno), e a câmera lê igual ao cartão de folha inteira:
 * a leitura se alinha pelos quadrados, então o tamanho impresso não importa.
 */
import { PDFDocument, StandardFonts, degrees, rgb } from "pdf-lib";
import { A4 } from "./common";

export const TWO_UP_SCALE = Math.SQRT1_2;

export async function twoUpPdf(bytes: Uint8Array, title?: string): Promise<Uint8Array> {
  const src = await PDFDocument.load(bytes);
  const out = await PDFDocument.create();
  out.setTitle(title ?? src.getTitle() ?? "Cartões-resposta");
  out.setCreator("Deixa que eu Corrijo");
  const font = await out.embedFont(StandardFonts.Helvetica);
  const cards = await out.embedPages(src.getPages());

  const pageW = A4.h; // A4 deitada
  const pageH = A4.w;
  const half = pageW / 2;
  const s = TWO_UP_SCALE;
  for (let i = 0; i < cards.length; i += 2) {
    const page = out.addPage([pageW, pageH]);
    [cards[i], cards[i + 1]].forEach((card, k) => {
      if (!card) return;
      const w = card.width * s;
      const h = card.height * s;
      page.drawPage(card, { x: k * half + (half - w) / 2, y: (pageH - h) / 2, xScale: s, yScale: s });
    });
    // Linha de recorte no meio (só quando há cartão dos dois lados).
    if (cards[i + 1]) {
      page.drawLine({
        start: { x: half, y: 14 }, end: { x: half, y: pageH - 14 },
        thickness: 0.5, color: rgb(0.62, 0.65, 0.64), dashArray: [4, 3],
      });
      const t = "recorte aqui";
      const tw = font.widthOfTextAtSize(t, 6);
      page.drawRectangle({ x: half - 4, y: pageH / 2 - tw / 2 - 3, width: 8, height: tw + 6, color: rgb(1, 1, 1) });
      page.drawText(t, { x: half + 2.2, y: pageH / 2 - tw / 2, size: 6, font, color: rgb(0.5, 0.53, 0.52), rotate: degrees(90) });
    }
  }
  return out.save();
}
