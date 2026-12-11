/**
 * LEITURA DO CARTÃO-RESPOSTA PELA FOTO (OMR) — roda no próprio celular.
 *
 * 1. Acha os 4 quadrados pretos dos cantos numa cópia reduzida da foto (rápido),
 *    com dois limiares (global e adaptativo, para foto com sombra) e testando as
 *    combinações de 4 quadrados que formam um cartão. Funciona com o cartão de
 *    cabeça para baixo, deitado e com a folha de dois cartões ainda sem recortar.
 * 2. Ajusta os cantos na foto inteira e calcula a perspectiva.
 * 3. Lê a faixa de código (número do cartão + CRC → aluno e avaliação).
 * 4. Mede cada bolha contra o papel EM VOLTA dela (sombra e luz desigual não
 *    atrapalham) e tolera o cartão um pouco torto/curvado.
 * 5. Decide comparando as bolhas da mesma questão entre si e com o padrão do
 *    próprio aluno (caneta forte ou lápis fraco, X, bolinha incompleta):
 *    marcada, em branco, dupla marcação ou INCERTA (o professor confirma).
 */
import { decodeSheetNumber, encodeSheetNumber } from "@/lib/answer-sheet/code";
import { FIDUCIAL_SIZE, FIDUCIALS, codeCellsLayout, sheetLayout, type SheetQuestionSpec } from "@/lib/answer-sheet/layout";
import { MULTIPLE_MARKS, UNCERTAIN } from "@/lib/grading/grading";
import { applyHomography, computeHomography, type Homography, type Point } from "./homography";

export interface GrayImage {
  width: number;
  height: number;
  data: Uint8Array | Uint8ClampedArray; // 1 byte por pixel, 0 = preto
}

/** Preenchimento a partir do qual uma bolha conta como marcada (0 = papel, 1 = preto impresso). */
export const MARKED_MIN = 0.5;
export const EMPTY_MAX = 0.25;

export interface QuestionRead {
  number: number;
  answer: string | null; // letra, null (branco), "*" (dupla) ou "?" (incerta)
  fills: Record<string, number>;
  confidence: number; // 0–1
  /** Bolhas que o leitor considerou pintadas (para o comprovante). */
  marked?: string[];
}

export interface ReadResult {
  ok: boolean;
  error?: string;
  sheetNumber: number | null;
  rollNumber: number | null;
  /** Versão pintada pelo aluno (0 = A); null = nenhuma, mais de uma ou duvidosa (ver versionMark). */
  examVersion?: number | null;
  versionMark?: "none" | "ok" | "multiple" | "uncertain" | "n/a";
  answers: Record<number, string | null>;
  questions: QuestionRead[];
  problems: string[];
  /** Cantos encontrados na foto (para desenhar o enquadramento na tela). */
  corners?: Point[];
  /** Transformação mm do cartão → pixel da foto (para desenhar a correção). */
  homography?: Homography;
}

/**
 * Tipo B: um algarismo por coluna (C, D, U) → "042".
 * Tudo em branco = null; duas marcas na mesma coluna = "*"; coluna sem marca = "_".
 */
export function numericAnswer(marked: string[]): string | null {
  if (!marked.length) return null;
  let out = "";
  for (const p of ["C", "D", "U"]) {
    const m = marked.filter((l) => l[0] === p);
    if (m.length > 1) return MULTIPLE_MARKS;
    out += m.length ? m[0].slice(1) : "_";
  }
  return out;
}

/** Converte RGBA (canvas) em tons de cinza. */
export function toGray(rgba: Uint8ClampedArray, width: number, height: number): GrayImage {
  const data = new Uint8Array(width * height);
  for (let i = 0, j = 0; j < data.length; i += 4, j++) {
    data[j] = (rgba[i] * 299 + rgba[i + 1] * 587 + rgba[i + 2] * 114) / 1000;
  }
  return { width, height, data };
}

// ------------------------------------------------------------------ imagem

/** Cópia reduzida (média de blocos) com o maior lado ≤ maxSide. */
function downscale(img: GrayImage, maxSide: number): { img: GrayImage; f: number } {
  const f = Math.max(1, Math.ceil(Math.max(img.width, img.height) / maxSide));
  if (f === 1) return { img, f: 1 };
  const W = Math.floor(img.width / f);
  const H = Math.floor(img.height / f);
  const out = new Uint8Array(W * H);
  const n = f * f;
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      let s = 0;
      for (let dy = 0; dy < f; dy++) {
        const row = (y * f + dy) * img.width + x * f;
        for (let dx = 0; dx < f; dx++) s += img.data[row + dx];
      }
      out[y * W + x] = s / n;
    }
  }
  return { img: { width: W, height: H, data: out }, f };
}

function otsu(data: ArrayLike<number>, len: number): number {
  const hist = new Array(256).fill(0) as number[];
  for (let i = 0; i < len; i++) hist[data[i]]++;
  let sum = 0;
  for (let i = 0; i < 256; i++) sum += i * hist[i];
  let sumB = 0, wB = 0, best = 0, threshold = 128;
  for (let t = 0; t < 256; t++) {
    wB += hist[t];
    if (!wB) continue;
    const wF = len - wB;
    if (!wF) break;
    sumB += t * hist[t];
    const mB = sumB / wB;
    const mF = (sum - sumB) / wF;
    const between = wB * wF * (mB - mF) ** 2;
    if (between > best) {
      best = between;
      threshold = t;
    }
  }
  return threshold;
}

/** Máscara de "escuro": limiar global (Otsu) ou adaptativo (mais escuro que a vizinhança). */
function darkMask(img: GrayImage, mode: "global" | "adaptive"): Uint8Array {
  const { width: W, height: H, data } = img;
  const mask = new Uint8Array(W * H);
  if (mode === "global") {
    const t = otsu(data, data.length);
    for (let i = 0; i < mask.length; i++) mask[i] = data[i] < t ? 1 : 0;
    return mask;
  }
  // imagem integral; janela ~1/7 do menor lado (maior que um quadrado do canto)
  const I = new Float64Array((W + 1) * (H + 1));
  for (let y = 0; y < H; y++) {
    let row = 0;
    for (let x = 0; x < W; x++) {
      row += data[y * W + x];
      I[(y + 1) * (W + 1) + x + 1] = I[y * (W + 1) + x + 1] + row;
    }
  }
  const r = Math.max(6, Math.round(Math.min(W, H) / 14));
  for (let y = 0; y < H; y++) {
    const y0 = Math.max(0, y - r), y1 = Math.min(H, y + r + 1);
    for (let x = 0; x < W; x++) {
      const x0 = Math.max(0, x - r), x1 = Math.min(W, x + r + 1);
      const s = I[y1 * (W + 1) + x1] - I[y0 * (W + 1) + x1] - I[y1 * (W + 1) + x0] + I[y0 * (W + 1) + x0];
      const mean = s / ((x1 - x0) * (y1 - y0));
      mask[y * W + x] = data[y * W + x] < mean * 0.72 ? 1 : 0;
    }
  }
  return mask;
}

interface Blob {
  area: number;
  cx: number;
  cy: number;
  w: number;
  h: number;
}

/** Componentes conexos da máscara: só os parecidos com um quadrado sólido. */
function squareBlobs(mask: Uint8Array, W: number, H: number, minSide: number): Blob[] {
  const seen = new Uint8Array(W * H);
  const stack = new Int32Array(W * H);
  const out: Blob[] = [];
  const maxSide = Math.min(W, H) * 0.2;
  for (let start = 0; start < W * H; start++) {
    if (!mask[start] || seen[start]) continue;
    let sp = 0;
    stack[sp++] = start;
    seen[start] = 1;
    let area = 0, sx = 0, sy = 0, minX = W, maxX = 0, minY = H, maxY = 0;
    while (sp) {
      const p = stack[--sp];
      const x = p % W;
      const y = (p - x) / W;
      area++;
      sx += x;
      sy += y;
      if (x < minX) minX = x;
      if (x > maxX) maxX = x;
      if (y < minY) minY = y;
      if (y > maxY) maxY = y;
      if (x > 0 && mask[p - 1] && !seen[p - 1]) { seen[p - 1] = 1; stack[sp++] = p - 1; }
      if (x < W - 1 && mask[p + 1] && !seen[p + 1]) { seen[p + 1] = 1; stack[sp++] = p + 1; }
      if (y > 0 && mask[p - W] && !seen[p - W]) { seen[p - W] = 1; stack[sp++] = p - W; }
      if (y < H - 1 && mask[p + W] && !seen[p + W]) { seen[p + W] = 1; stack[sp++] = p + W; }
    }
    const w = maxX - minX + 1;
    const h = maxY - minY + 1;
    if (minX === 0 || minY === 0 || maxX === W - 1 || maxY === H - 1) continue;
    if (w < minSide || h < minSide || w > maxSide || h > maxSide) continue;
    const ratio = w / h;
    // quadrado inclinado até 45°: caixa ~quadrada e área ≥ 50% da caixa
    if (ratio < 0.6 || ratio > 1.67 || area / (w * h) < 0.5) continue;
    out.push({ area, cx: sx / area, cy: sy / area, w, h });
  }
  return out;
}

const dist = (a: Point, b: Point) => Math.hypot(a.x - b.x, a.y - b.y);

/** Os 4 marcadores (na ordem TL, TR, BR, BL do cartão) formam um retângulo parecido com o do cartão? */
function plausibleCard([tl, tr, br, bl]: Point[]): boolean {
  const top = dist(tl, tr);
  const bottom = dist(bl, br);
  const left = dist(tl, bl);
  const right = dist(tr, br);
  if (Math.min(top, bottom, left, right) < 30) return false;
  if (Math.max(top, bottom) / Math.min(top, bottom) > 1.6) return false;
  if (Math.max(left, right) / Math.min(left, right) > 1.6) return false;
  // proporção entre marcadores no cartão: 269 mm / 182 mm ≈ 1,48
  const ratio = (left + right) / (top + bottom);
  if (ratio < 1.1 || ratio > 2.0) return false;
  // cantos perto de 90° (a foto inclinada entorta um pouco, mas não vira losango)
  const quad = [tl, tr, br, bl];
  for (let i = 0; i < 4; i++) {
    const p = quad[i], a = quad[(i + 1) % 4], b = quad[(i + 3) % 4];
    const cos = ((a.x - p.x) * (b.x - p.x) + (a.y - p.y) * (b.y - p.y)) / (dist(a, p) * dist(b, p));
    if (Math.abs(cos) > 0.42) return false;
  }
  const cross = (o: Point, a: Point, b: Point) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
  const signs = [cross(tl, tr, br), cross(tr, br, bl), cross(br, bl, tl), cross(bl, tl, tr)].map(Math.sign);
  return signs.every((s) => s === signs[0] && s !== 0);
}

/** Ordena 4 pontos no sentido do cartão; devolve as duas leituras possíveis (em pé e de cabeça para baixo). */
function orderings(pts: Point[]): Point[][] {
  const c = { x: pts.reduce((s, p) => s + p.x, 0) / 4, y: pts.reduce((s, p) => s + p.y, 0) / 4 };
  const cyc = [...pts].sort((a, b) => Math.atan2(a.y - c.y, a.x - c.x) - Math.atan2(b.y - c.y, b.x - c.x)); // horário na imagem
  // o lado de cima do cartão é um lado CURTO
  const side = (i: number) => dist(cyc[i], cyc[(i + 1) % 4]);
  const start = side(0) + side(2) < side(1) + side(3) ? 0 : 1;
  const rot = (k: number) => [0, 1, 2, 3].map((i) => cyc[(k + i) % 4]);
  return [rot(start), rot(start + 2)];
}

interface Candidate {
  pts: Blob[];
  score: number;
}

/** Todas as combinações de 4 quadrados que formam um cartão, da melhor para a pior. */
function cardCandidates(blobs: Blob[]): Candidate[] {
  const top = [...blobs].sort((a, b) => b.area - a.area).slice(0, 14);
  const out: Candidate[] = [];
  const n = top.length;
  for (let a = 0; a < n; a++)
    for (let b = a + 1; b < n; b++)
      for (let c = b + 1; c < n; c++)
        for (let d = c + 1; d < n; d++) {
          const q = [top[a], top[b], top[c], top[d]];
          const areas = q.map((x) => x.area);
          const amin = Math.min(...areas);
          const amax = Math.max(...areas);
          if (amax / amin > 3.2) continue;
          const pts = q.map((x) => ({ x: x.cx, y: x.cy }));
          const [o] = orderings(pts);
          if (!plausibleCard(o)) continue;
          // o quadrado do canto mede 8 mm e a distância entre eles 182 × 269 mm
          const side = Math.sqrt((areas.reduce((s, v) => s + v, 0) / 4));
          const span = (dist(o[0], o[1]) + dist(o[3], o[2])) / 2;
          const expected = (span / 182) * FIDUCIAL_SIZE;
          const sizeFit = Math.min(side, expected) / Math.max(side, expected);
          if (sizeFit < 0.45) continue;
          out.push({ pts: q, score: span * (0.5 + sizeFit) * (amin / amax + 1) });
        }
  return out.sort((x, y) => y.score - x.score);
}

/** Ajusta o centro de um quadrado do canto na foto inteira (a busca foi na cópia reduzida). */
function refineCorner(img: GrayImage, p: Point, halfSide: number): Point {
  const r = Math.ceil(halfSide * 1.8);
  const x0 = Math.max(0, Math.round(p.x - r)), x1 = Math.min(img.width - 1, Math.round(p.x + r));
  const y0 = Math.max(0, Math.round(p.y - r)), y1 = Math.min(img.height - 1, Math.round(p.y + r));
  let lo = 255, hi = 0;
  for (let y = y0; y <= y1; y++)
    for (let x = x0; x <= x1; x++) {
      const g = img.data[y * img.width + x];
      if (g < lo) lo = g;
      if (g > hi) hi = g;
    }
  if (hi - lo < 25) return p;
  const t = (lo + hi) / 2;
  // pixels escuros ligados ao centro
  const W = x1 - x0 + 1, H = y1 - y0 + 1;
  const seen = new Uint8Array(W * H);
  const stack: number[] = [];
  const cx = Math.round(p.x) - x0, cy = Math.round(p.y) - y0;
  let best = -1, bestD = Infinity;
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      if (img.data[(y + y0) * img.width + x + x0] >= t) continue;
      const d = (x - cx) ** 2 + (y - cy) ** 2;
      if (d < bestD) { bestD = d; best = y * W + x; }
    }
  if (best < 0) return p;
  stack.push(best);
  seen[best] = 1;
  let n = 0, sx = 0, sy = 0;
  while (stack.length) {
    const q = stack.pop()!;
    const x = q % W, y = (q - x) / W;
    n++; sx += x; sy += y;
    for (const [nx, ny] of [[x - 1, y], [x + 1, y], [x, y - 1], [x, y + 1]]) {
      if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
      const k = ny * W + nx;
      if (seen[k] || img.data[(ny + y0) * img.width + nx + x0] >= t) continue;
      seen[k] = 1;
      stack.push(k);
    }
  }
  if (n < halfSide * halfSide) return p; // achou outra coisa: fica com o centro da busca
  return { x: x0 + sx / n, y: y0 + sy / n };
}

// ------------------------------------------------------------------ amostragem

function sampleGray(img: GrayImage, p: Point): number {
  // bilinear (bolhas pequenas em foto de longe)
  const x = Math.min(img.width - 1.001, Math.max(0, p.x));
  const y = Math.min(img.height - 1.001, Math.max(0, p.y));
  const x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0;
  const i = y0 * img.width + x0, d = img.data;
  return d[i] * (1 - fx) * (1 - fy) + d[i + 1] * fx * (1 - fy) + d[i + img.width] * (1 - fx) * fy + d[i + img.width + 1] * fx * fy;
}

/** Pontos de um disco (em mm), pré-calculados. */
const DISC = (() => {
  const pts: Point[] = [];
  const steps = 7;
  for (let i = 0; i < steps; i++)
    for (let j = 0; j < steps; j++) {
      const dx = (i / (steps - 1)) * 2 - 1;
      const dy = (j / (steps - 1)) * 2 - 1;
      if (dx * dx + dy * dy <= 1.0001) pts.push({ x: dx, y: dy });
    }
  return pts;
})();
const RING = Array.from({ length: 16 }, (_, k) => ({ x: Math.cos((k * Math.PI) / 8), y: Math.sin((k * Math.PI) / 8) }));

function meanGrayDisc(img: GrayImage, h: Homography, cx: number, cy: number, r: number): number {
  let s = 0;
  for (const d of DISC) s += sampleGray(img, applyHomography(h, { x: cx + d.x * r, y: cy + d.y * r }));
  return s / DISC.length;
}

/** Branco do papel em volta de um ponto (percentil alto de um anel: ignora riscos e letras). */
function paperAround(img: GrayImage, h: Homography, cx: number, cy: number, rIn: number, rOut: number): number {
  const v: number[] = [];
  for (const r of [rIn, rOut]) for (const d of RING) v.push(sampleGray(img, applyHomography(h, { x: cx + d.x * r, y: cy + d.y * r })));
  v.sort((a, b) => a - b);
  return v[Math.floor(v.length * 0.75)];
}

interface Calib {
  white: number;
  black: number;
}

/** Preenchimento 0–1 de uma bolha, comparando com o papel em volta dela. */
function bubbleFill(img: GrayImage, h: Homography, cal: Calib, x: number, y: number, r: number): number {
  const local = paperAround(img, h, x, y, r + 0.6, r + 1.0);
  // luz multiplicativa: na sombra o preto também fica mais escuro
  const black = cal.black * (local / cal.white);
  const span = Math.max(12, local - black);
  // tolera cartão levemente torto/curvo: o centro mais escuro entre 5 posições
  let best = 0;
  const off = Math.min(0.45, r * 0.28);
  for (const [dx, dy] of [[0, 0], [off, 0], [-off, 0], [0, off], [0, -off]]) {
    const g = meanGrayDisc(img, h, x + dx, y + dy, r * 0.5);
    best = Math.max(best, (local - g) / span);
  }
  return Math.min(1, Math.max(0, best));
}

// ------------------------------------------------------------------ cartão na foto

export interface Located {
  corners: Point[];
  homography: Homography;
  calib: Calib;
}

/**
 * Acha os cartões na foto (um, ou os dois de uma folha sem recortar),
 * já com a perspectiva e o branco/preto calibrados.
 */
export function locateCards(img: GrayImage, max = 2): Located[] {
  const small = downscale(img, 640);
  const W = small.img.width, H = small.img.height;
  const minSide = Math.max(4, Math.min(W, H) * 0.01);
  const minSpan = Math.min(W, H) * 0.2; // o cartão ocupa boa parte da foto
  const found: (Located & { score: number })[] = [];
  for (const mode of ["global", "adaptive"] as const) {
    const blobs = squareBlobs(darkMask(small.img, mode), W, H, minSide);
    if (blobs.length < 4) continue;
    let tries = 0;
    for (const cand of cardCandidates(blobs)) {
      if (tries++ > 16) break;
      const o = orderings(cand.pts.map((b) => ({ x: b.cx, y: b.cy })))[0];
      if (dist(o[0], o[1]) < minSpan) continue;
      const loc = finishCard(img, small.f, cand.pts);
      if (!loc) continue;
      // código do cartão lido com CRC certo = alinhamento confirmado no topo
      if (readSheetCode(img, loc) !== null) loc.score *= 3;
      found.push(loc);
    }
  }
  // os melhores, sem repetir o mesmo cartão (achado pelos dois limiares)
  found.sort((a, b) => b.score - a.score);
  const out: Located[] = [];
  for (const f of found) {
    if (out.length >= max) break;
    const overlaps = out.some((r) => f.corners.some((p) => r.corners.some((q) => dist(p, q) < dist(r.corners[0], r.corners[1]) * 0.15)));
    if (!overlaps) out.push({ corners: f.corners, homography: f.homography, calib: f.calib });
  }
  return out;
}

function finishCard(img: GrayImage, f: number, blobs: Blob[]): (Located & { score: number }) | null {
  const pts = blobs.map((b) => ({ x: (b.cx + 0.5) * f - 0.5, y: (b.cy + 0.5) * f - 0.5 }));
  const half = (Math.sqrt(blobs.reduce((s, b) => s + b.area, 0) / 4) * f) / 2;
  const refined = pts.map((p) => refineCorner(img, p, half));
  const src = FIDUCIALS.map((q) => ({ x: q.x, y: q.y }));
  const { cells, guards } = codeCellsLayout();
  let best: (Located & { score: number }) | null = null;
  for (const order of orderings(refined)) {
    if (!plausibleCard(order)) continue;
    let H: Homography;
    try {
      H = computeHomography(src, order);
    } catch {
      continue;
    }
    // em pé ou de cabeça para baixo? as guias do código (pretas) ficam no topo
    const fid = FIDUCIALS.map((q) => meanGrayDisc(img, H, q.x, q.y, FIDUCIAL_SIZE * 0.3));
    const fidPaper = FIDUCIALS.map((q) => paperAround(img, H, q.x, q.y, 6.2, 7));
    const guard = guards.map((g) => meanGrayDisc(img, H, g.x, g.y, g.size * 0.3));
    const guardPaper = guards.map((g) => Math.max(paperAround(img, H, g.x, g.y - 3.3, 0.1, 0.6), paperAround(img, H, g.x, g.y + 3.3, 0.1, 0.6)));
    const paperPts = [30, 70, 110, 150, 185].map((x) => ({ x, y: 272 }));
    const paperVals = [...paperPts.map((p) => paperAround(img, H, p.x, p.y, 1, 2)), ...cells.map((c) => paperAround(img, H, c.x, c.y, 3.2, 3.6))].sort((a, b) => a - b);
    const white = paperVals[Math.floor(paperVals.length / 2)];
    const black = Math.min(...fid, ...guard);
    // conferência: cada quadrado e cada guia bem mais escuros que o papel em volta
    const contrast = Math.min(...fid.map((g, i) => (fidPaper[i] - g) / Math.max(1, fidPaper[i])), ...guard.map((g, i) => (guardPaper[i] - g) / Math.max(1, guardPaper[i])));
    if (contrast < 0.3) continue;
    const span = dist(order[0], order[1]);
    // quanto mais "retangular", mais provável ser o cartão de verdade (e não cantos de dois cartões vizinhos)
    let cosSum = 0;
    for (let i = 0; i < 4; i++) {
      const p = order[i], a = order[(i + 1) % 4], b = order[(i + 3) % 4];
      cosSum += Math.abs(((a.x - p.x) * (b.x - p.x) + (a.y - p.y) * (b.y - p.y)) / (dist(a, p) * dist(b, p)));
    }
    const score = contrast * span * Math.max(0.05, 1 - 2 * (cosSum / 4));
    if (!best || score > best.score) best = { corners: order, homography: H, calib: { white, black }, score };
  }
  return best;
}

/** Separa cheios de vazios pelo maior salto entre os valores e decodifica (CRC). */
function decodeFills(fills: number[]): number | null {
  const sorted = [...fills].sort((a, b) => a - b);
  let gap = 0, cut = MARKED_MIN;
  for (let i = 1; i < sorted.length; i++) {
    const d = sorted[i] - sorted[i - 1];
    const mid = (sorted[i] + sorted[i - 1]) / 2;
    if (d > gap && mid > 0.15 && mid < 0.85) {
      gap = d;
      cut = mid;
    }
  }
  if (gap < 0.18) return null;
  return decodeSheetNumber(fills.map((v) => (v >= cut ? 1 : 0)));
}

function discMeanPx(img: GrayImage, c: Point, r: number): number {
  let s = 0;
  for (const d of DISC) s += sampleGray(img, { x: c.x + d.x * r, y: c.y + d.y * r });
  return s / DISC.length;
}

/** Centro de um quadradinho escuro perto de p (centroide ponderado pela escuridão). */
function refineDark(img: GrayImage, p: Point, r: number): Point {
  let c = p;
  for (let it = 0; it < 3; it++) {
    const x0 = Math.max(0, Math.floor(c.x - r)), x1 = Math.min(img.width - 1, Math.ceil(c.x + r));
    const y0 = Math.max(0, Math.floor(c.y - r)), y1 = Math.min(img.height - 1, Math.ceil(c.y + r));
    let lo = 255, hi = 0;
    for (let y = y0; y <= y1; y++)
      for (let x = x0; x <= x1; x++) {
        const g = img.data[y * img.width + x];
        if (g < lo) lo = g;
        if (g > hi) hi = g;
      }
    if (hi - lo < 20) return c;
    const t = (lo + hi) / 2;
    let w = 0, sx = 0, sy = 0;
    for (let y = y0; y <= y1; y++)
      for (let x = x0; x <= x1; x++) {
        const v = t - img.data[y * img.width + x];
        if (v <= 0) continue;
        w += v;
        sx += v * x;
        sy += v * y;
      }
    if (!w) return c;
    c = { x: sx / w, y: sy / w };
  }
  return c;
}

/**
 * Só o número do cartão (para a correção sem escolher turma).
 * Mede a faixa de código de dois jeitos: pela perspectiva do cartão e "ajustada" pelas
 * duas guias pretas das pontas (corrige foto de longe, papel curvo e canto mal achado).
 */
export function readSheetCode(img: GrayImage, loc: Located): number | null {
  for (const f of codeFills(img, loc)) {
    const n = decodeFills(f);
    if (n !== null) return n;
  }
  return null;
}

/** Junta a faixa de código de vários quadros seguidos do mesmo cartão (vídeo com ruído). */
export function decodeAveragedCode(frames: number[][][]): number | null {
  if (!frames.length) return null;
  for (let k = 0; k < frames[0].length; k++) {
    const avg = frames[0][k].map((_, i) => frames.reduce((s, f) => s + (f[k]?.[i] ?? 0), 0) / frames.length);
    const n = decodeFills(avg);
    if (n !== null) return n;
  }
  return null;
}

/**
 * Código ilegível pelo CRC (uma célula borrada)? Compara com os cartões que JÁ
 * se sabe que existem (os das provas abertas): aceita só se um deles bate quase
 * perfeitamente e nenhum outro chega perto.
 */
export function matchSheetCode(variants: number[][], candidates: number[]): number | null {
  if (!candidates.length) return null;
  const codes = [...new Set(candidates)].map((n) => ({ n, bits: encodeSheetNumber(n) }));
  for (const f of variants) {
    const scored = codes
      .map((c) => ({
        n: c.n,
        soft: c.bits.reduce((s, b, i) => s + Math.abs(b - (f[i] ?? 0)), 0),
        hard: c.bits.reduce((s, b, i) => s + (b !== (f[i] >= 0.5 ? 1 : 0) ? 1 : 0), 0),
      }))
      .sort((a, b) => a.soft - b.soft);
    const best = scored[0];
    const second = scored[1];
    // o CRC garante distância ≥ 4 entre cartões: com 1 célula errada a escolha é segura
    const secondHard = second ? Math.min(...scored.slice(1).map((x) => x.hard)) : 99;
    if (best.hard <= 1 && secondHard >= 3 && (!second || second.soft - best.soft >= 1.5)) return best.n;
  }
  return null;
}

/** Preenchimento de cada célula do código, medido de dois jeitos (perspectiva e guias). */
export function codeFills(img: GrayImage, loc: Located): number[][] {
  const { cells, guards } = codeCellsLayout();
  const H = loc.homography;
  const byH = cells.map((c) => {
    const local = Math.max(paperAround(img, H, c.x, c.y - 3.3, 0.1, 0.6), paperAround(img, H, c.x, c.y + 3.3, 0.1, 0.6));
    const black = loc.calib.black * (local / loc.calib.white);
    const g = meanGrayDisc(img, H, c.x, c.y, c.size * 0.3);
    return Math.min(1, Math.max(0, (local - g) / Math.max(12, local - black)));
  });
  const out = [byH];

  // pelas guias: cada célula fica em fração fixa entre as duas guias pretas das pontas
  const g0 = applyHomography(H, guards[0]);
  const g1 = applyHomography(H, guards[1]);
  const span = guards[1].x - guards[0].x;
  const pxPerMm = dist(g0, g1) / span;
  if (pxPerMm < 1) return out;
  const a = refineDark(img, g0, 1.9 * pxPerMm);
  const b = refineDark(img, g1, 1.9 * pxPerMm);
  const len = dist(a, b);
  if (Math.abs(len / pxPerMm - span) > span * 0.12) return out; // guias mal achadas
  const ux = (b.x - a.x) / len, uy = (b.y - a.y) / len;
  const down = applyHomography(H, { x: guards[0].x, y: guards[0].y + 1 });
  const sgn = Math.sign((down.x - g0.x) * -uy + (down.y - g0.y) * ux) || 1;
  const nx = -uy * sgn, ny = ux * sgn;
  const step = len / (cells.length + 1);
  const off = 3.3 * pxPerMm;
  const rr = cells[0].size * 0.3 * pxPerMm;
  const guardDark = Math.min(discMeanPx(img, a, rr), discMeanPx(img, b, rr));
  out.push(
    cells.map((_, i) => {
      const c = { x: a.x + ux * step * (i + 1), y: a.y + uy * step * (i + 1) };
      const up = discMeanPx(img, { x: c.x - nx * off, y: c.y - ny * off }, rr);
      const dn = discMeanPx(img, { x: c.x + nx * off, y: c.y + ny * off }, rr);
      const local = Math.max(up, dn);
      const black = Math.min(guardDark, loc.calib.black * (local / loc.calib.white));
      return Math.min(1, Math.max(0, (local - discMeanPx(img, c, rr)) / Math.max(12, local - black)));
    }),
  );
  return out;
}

// ------------------------------------------------------------------ decisão

/** Padrão do aluno: quanto uma bolha vazia e uma pintada "pesam" nesta foto. */
function sheetBaseline(groups: number[][]): { empty: number; full: number } {
  const empties: number[] = [];
  const fulls: number[] = [];
  for (const g of groups) {
    const s = [...g].sort((a, b) => b - a);
    for (const v of s.slice(1)) if (v < 0.3) empties.push(v);
    if (s.length > 1 && s[0] - s[1] > 0.3 && s[0] > 0.35) fulls.push(s[0]);
    else if (s.length === 1 && s[0] > 0.6) fulls.push(s[0]);
  }
  const med = (a: number[], d: number) => (a.length ? [...a].sort((x, y) => x - y)[Math.floor(a.length / 2)] : d);
  const empty = Math.min(0.25, med(empties, 0.08));
  const full = Math.max(empty + 0.3, Math.min(0.95, med(fulls, 0.8)));
  return { empty, full };
}

type Decision = { kind: "one"; label: string; conf: number } | { kind: "none"; conf: number } | { kind: "many"; labels: string[]; conf: number } | { kind: "doubt" };

/** Decide um grupo de bolhas em que só uma deveria estar pintada. */
function decide(fills: Record<string, number>, base: { empty: number; full: number }): Decision {
  // marcas fracas no cartão todo (lápis claro, foto desfocada): qualquer destaque vira dúvida
  const weak = base.full - base.empty < 0.42;
  const t = Object.entries(fills)
    .map(([l, f]) => ({ l, v: (f - base.empty) / (base.full - base.empty) }))
    .sort((a, b) => b.v - a.v);
  const t1 = t[0]?.v ?? 0;
  const t2 = t[1]?.v ?? -1;
  if (t1 < 0.3) {
    // nada pintado… a não ser uma marca fraca destacada das outras (lápis claro): o professor confere
    const raw = Object.values(fills).sort((a, b) => b - a);
    if (raw.length > 1 && raw[0] >= 0.15 && raw[0] - raw[1] >= (weak ? 0.05 : 0.1)) return { kind: "doubt" };
    return { kind: "none", conf: Math.min(1, (0.3 - t1) / 0.3) };
  }
  const strong = t.filter((x) => x.v >= 0.62);
  if (strong.length >= 2 && strong[1].v >= 0.75 * t1) return { kind: "many", labels: strong.map((x) => x.l), conf: Math.min(1, (strong[1].v - 0.62) / 0.3) };
  // uma pintada, bem destacada das outras (uma rasura fraca ao lado é aceita)
  if (t1 >= 0.45 && t2 < 0.42 && t1 - t2 >= 0.4) return { kind: "one", label: t[0].l, conf: Math.min(1, (t1 - t2 - 0.4) / 0.35 + 0.3) };
  return { kind: "doubt" };
}

// ------------------------------------------------------------------ leitura completa

/** Nitidez: quanto o contorno das bolhas se destaca do papel (foto tremida/desfocada → baixo). */
export function sharpness(img: GrayImage, h: Homography, bubbles: { x: number; y: number; r: number }[]): number {
  const step = Math.max(1, Math.floor(bubbles.length / 80));
  const v: number[] = [];
  for (let i = 0; i < bubbles.length; i += step) {
    const b = bubbles[i];
    let line = 0, paper = 0, inside = 0;
    for (const d of RING) {
      line += sampleGray(img, applyHomography(h, { x: b.x + d.x * b.r, y: b.y + d.y * b.r }));
      paper += sampleGray(img, applyHomography(h, { x: b.x + d.x * (b.r + 0.75), y: b.y + d.y * (b.r + 0.75) }));
      inside += sampleGray(img, applyHomography(h, { x: b.x + d.x * b.r * 0.55, y: b.y + d.y * b.r * 0.55 }));
    }
    // só bolhas vazias (por dentro claras como o papel)
    if (inside > paper * 0.9) v.push((paper - line) / paper);
  }
  if (!v.length) return 1;
  v.sort((a, b) => a - b);
  return v[Math.floor(v.length / 2)];
}

/**
 * Conferência do alinhamento: o contorno impresso de cada bolha tem de aparecer
 * onde o desenho diz. Foto com canto cortado/errado não passa (evita nota errada).
 */
export function outlineScore(img: GrayImage, h: Homography, bubbles: { x: number; y: number; r: number }[]): number {
  if (!bubbles.length) return 1;
  const step = Math.max(1, Math.floor(bubbles.length / 120));
  let ok = 0, n = 0;
  for (let i = 0; i < bubbles.length; i += step) {
    const b = bubbles[i];
    let line = 0, paper = 0;
    for (const d of RING) {
      line += sampleGray(img, applyHomography(h, { x: b.x + d.x * b.r, y: b.y + d.y * b.r }));
      paper += sampleGray(img, applyHomography(h, { x: b.x + d.x * (b.r + 0.75), y: b.y + d.y * (b.r + 0.75) }));
    }
    n++;
    if (line < paper * 0.97) ok++;
  }
  return ok / n;
}

export function readAnswerSheet(
  img: GrayImage,
  questions: SheetQuestionSpec[],
  opts: { versions?: number; legacy?: boolean; layoutVersion?: number; located?: Located } = {},
): ReadResult {
  const empty: ReadResult = { ok: false, sheetNumber: null, rollNumber: null, answers: {}, questions: [], problems: [] };
  const loc = opts.located ?? locateCards(img, 1)[0];
  if (!loc) {
    return { ...empty, error: "Não encontrei os 4 quadrados pretos dos cantos. Enquadre o cartão inteiro, com boa luz." };
  }
  const { corners, homography: H, calib } = loc;
  if (calib.white - calib.black < 30) {
    return { ...empty, corners, error: "Foto com pouco contraste. Procure um lugar mais iluminado e evite sombra sobre o cartão." };
  }
  const layout = sheetLayout(questions, opts);
  const aligned = outlineScore(img, H, layout.bubbles);
  if (aligned < 0.6) {
    return { ...empty, corners, error: "O cartão saiu cortado ou torto na foto. Enquadre o cartão inteiro, com os 4 quadrados pretos aparecendo." };
  }

  const sheetNumber = readSheetCode(img, loc);
  const problems: string[] = [];
  if (sheetNumber === null) problems.push("Não consegui ler o código do cartão (faixa superior). Selecione o aluno manualmente.");

  // Bolhas das questões (medidas antes de decidir: o padrão do aluno sai de todas).
  const fillsOf = new Map<number, Record<string, number>>();
  for (const b of layout.bubbles) {
    const m = fillsOf.get(b.question) ?? {};
    m[b.label] = bubbleFill(img, H, calib, b.x, b.y, b.r);
    fillsOf.set(b.question, m);
  }
  const groups: number[][] = [];
  for (const q of questions) {
    const f = fillsOf.get(q.number) ?? {};
    if (q.numeric) for (const p of ["C", "D", "U"]) groups.push(Object.entries(f).filter(([l]) => l[0] === p).map(([, v]) => v));
    else groups.push(Object.values(f));
  }
  const base = sheetBaseline(groups);

  // Nº de chamada (cartões em branco).
  let rollNumber: number | null = null;
  const digits = [0, 1].map((d) => {
    const fills: Record<string, number> = {};
    for (const b of layout.rollBubbles.filter((x) => x.digit === d)) fills[String(b.value)] = bubbleFill(img, H, calib, b.x, b.y, b.r);
    const r = decide(fills, base);
    return r.kind === "one" ? Number(r.label) : null;
  });
  if (digits[0] !== null && digits[1] !== null) rollNumber = digits[0] * 10 + digits[1];

  // Versão da prova pintada pelo aluno.
  let examVersion: number | null = null;
  let versionMark: ReadResult["versionMark"] = "n/a";
  if (layout.versionBubbles.length) {
    const fills: Record<string, number> = {};
    for (const b of layout.versionBubbles) fills[String(b.version)] = bubbleFill(img, H, calib, b.x, b.y, b.r);
    const r = decide(fills, base);
    if (r.kind === "one") {
      versionMark = "ok";
      examVersion = Number(r.label);
    } else versionMark = r.kind === "none" ? "none" : r.kind === "many" ? "multiple" : "uncertain";
  }

  const reads: QuestionRead[] = [];
  const answers: Record<number, string | null> = {};
  for (const q of questions) {
    const raw = fillsOf.get(q.number) ?? {};
    const fills = Object.fromEntries(Object.entries(raw).map(([l, v]) => [l, Math.round(v * 100) / 100]));
    let answer: string | null;
    let confidence = 0;
    let marked: string[] = [];
    if (q.numeric) {
      let doubt = false;
      let conf = 1;
      for (const p of ["C", "D", "U"]) {
        const r = decide(Object.fromEntries(Object.entries(raw).filter(([l]) => l[0] === p)), base);
        if (r.kind === "doubt") doubt = true;
        else {
          conf = Math.min(conf, r.conf);
          if (r.kind === "one") marked.push(r.label);
          if (r.kind === "many") marked.push(...r.labels);
        }
      }
      answer = doubt ? UNCERTAIN : numericAnswer(marked);
      confidence = doubt ? 0 : conf;
    } else {
      const r = decide(raw, base);
      if (r.kind === "doubt") answer = UNCERTAIN;
      else if (r.kind === "none") answer = null;
      else if (r.kind === "one") {
        answer = r.label;
        marked = [r.label];
      } else {
        answer = MULTIPLE_MARKS;
        marked = r.labels;
      }
      confidence = r.kind === "doubt" ? 0 : r.conf;
    }
    if (answer === UNCERTAIN) problems.push(`Não foi possível identificar com segurança a questão ${q.number}.`);
    answers[q.number] = answer;
    reads.push({ number: q.number, answer, fills, confidence: Math.round(confidence * 100) / 100, marked });
  }

  return { ok: true, sheetNumber, rollNumber, examVersion, versionMark, answers, questions: reads, problems, corners, homography: H };
}

/** Compatibilidade: os 4 cantos do primeiro cartão da foto. */
export function findFiducials(img: GrayImage): Point[] | null {
  return locateCards(img, 1)[0]?.corners ?? null;
}
