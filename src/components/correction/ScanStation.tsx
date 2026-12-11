"use client";
/* eslint-disable @next/next/no-img-element */

/**
 * LEITURA CONTÍNUA DOS CARTÕES-RESPOSTA.
 *
 * A câmera fica ligada o tempo todo. Cada cartão diz, pelo código do topo, de qual
 * avaliação e de qual aluno ele é: o app busca a turma sozinho, corrige, mostra a nota
 * e salva em segundo plano, já pronto para o próximo cartão (de qualquer turma).
 * Só para quando há dúvida de verdade (marca fraca, aluno não identificado).
 */
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { AlertTriangle, Camera, CheckCircle2, Flashlight, ImageUp, Loader2, RefreshCw, RotateCcw, Save, SkipForward } from "lucide-react";
import { createClient } from "@/lib/supabase/client";
import { gradeSubmission, formatScore, UNCERTAIN, type AnswerKeyItem, type GivenAnswer, type GradeResult } from "@/lib/grading/grading";
import { LAYOUT_VERSION, printedLayout, type SheetQuestionSpec } from "@/lib/answer-sheet/layout";
import { codeFills, decodeAveragedCode, locateCards, matchSheetCode, readAnswerSheet, readSheetCode, toGray, type GrayImage, type Located, type ReadResult } from "@/lib/omr/reader";
import { buildProof } from "@/lib/correction/proof";
import { loadImage, toCanvas } from "@/lib/correction/capture";
import { compactProof, friendlyError, postCorrection, withRetry } from "@/lib/correction/save-client";
import { answersToBase, keyForVersion, versionLabel } from "@/lib/versions/versions";
import type { CorrectionContext } from "@/services/correction-context";

type Student = CorrectionContext["students"][number];

interface Shot {
  id: string;
  /** A foto só fica guardada nos últimos cartões (memória do celular); depois fica só o comprovante. */
  photo: HTMLCanvasElement | null;
  read: ReadResult;
  ctxId: string;
  version: number;
  versionFrom: "marked" | "card" | "none";
  wrongMark: number | null;
  layoutVersion: number;
}

interface LogItem {
  id: string;
  shot: Shot;
  studentId: string;
  name: string;
  className: string;
  title: string;
  status: "saving" | "saved" | "error" | "already";
  score: number | null;
  proof?: string;
  error?: string;
  answers: Record<number, GivenAnswer>;
}

const FRAME_SIDE = 1920; // a mesma foto serve para achar, ler e guardar (sem reduzir a câmera)
const TICK_MS = 220;
const SAME_CARD_MS = 5000;
const KEEP_PHOTOS = 8; // fotos guardadas para "Revisar" (o resto vira só o comprovante)

/** Libera a foto dos cartões mais antigos da lista (cada foto ocupa ~8 MB). */
function trim(list: LogItem[]): LogItem[] {
  return list.slice(0, 200).map((x, i) => (i >= KEEP_PHOTOS && x.shot.photo ? { ...x, shot: { ...x.shot, photo: null } } : x));
} // o cartão que acabou de ser lido só é lido de novo depois de sair da frente

let audio: AudioContext | null = null;
function unlockAudio() {
  try {
    const Ctx = window.AudioContext ?? (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
    audio ??= new Ctx();
    if (audio.state === "suspended") audio.resume().catch(() => {});
  } catch {
    /* sem som */
  }
}
function beep(ok = true) {
  try {
    navigator.vibrate?.(ok ? 60 : [60, 60, 60]);
    if (!audio) return;
    const o = audio.createOscillator();
    const g = audio.createGain();
    o.frequency.value = ok ? 1046 : 330;
    g.gain.setValueAtTime(0.14, audio.currentTime);
    g.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 0.18);
    o.connect(g).connect(audio.destination);
    o.start();
    o.stop(audio.currentTime + 0.2);
  } catch {
    /* sem som: tudo bem */
  }
}

const uid = () => Math.random().toString(36).slice(2);

function cloneCanvas(src: HTMLCanvasElement) {
  const c = document.createElement("canvas");
  c.width = src.width;
  c.height = src.height;
  c.getContext("2d")!.drawImage(src, 0, 0);
  return c;
}

function grayOf(c: HTMLCanvasElement): GrayImage {
  const ctx = c.getContext("2d", { willReadFrequently: true })!;
  return toGray(ctx.getImageData(0, 0, c.width, c.height).data, c.width, c.height);
}

export function ScanStation({ contexts: initial, focusId }: { contexts: CorrectionContext[]; focusId?: string }) {
  // ---------- avaliações conhecidas (as que vêm da página + as descobertas pelos cartões) ----------
  const ctxs = useRef(new Map<string, CorrectionContext>(initial.map((c) => [c.assessmentId, c])));
  const bySheet = useRef(new Map<number, string>());
  const missing = useRef(new Map<number, { at: number; error: string }>());
  const [, bump] = useState(0);
  const indexCtx = useCallback((c: CorrectionContext) => {
    ctxs.current.set(c.assessmentId, c);
    for (const s of c.sheets) bySheet.current.set(s.sheet_number, c.assessmentId);
  }, []);
  useEffect(() => {
    initial.forEach(indexCtx);
    bump((n) => n + 1);
  }, [initial, indexCtx]);

  const contextOf = useCallback(
    async (sheet: number): Promise<CorrectionContext | { error: string }> => {
      const known = bySheet.current.get(sheet);
      if (known && ctxs.current.get(known)) return ctxs.current.get(known)!;
      const miss = missing.current.get(sheet);
      if (miss && Date.now() - miss.at < 30000) return { error: miss.error };
      try {
        const r = await withRetry(() => fetch(`/api/correcao/cartao/${sheet}`, { cache: "no-store" }).then((x) => x.json()));
        if (!r.ok) {
          missing.current.set(sheet, { at: Date.now(), error: r.error });
          return { error: r.error as string };
        }
        indexCtx(r.context as CorrectionContext);
        bump((n) => n + 1);
        return r.context as CorrectionContext;
      } catch (e) {
        return { error: friendlyError(e) };
      }
    },
    [indexCtx],
  );

  // ---------- regras ----------
  const studentOf = (ctx: CorrectionContext, r: ReadResult): { id: string; source: "" | "code" | "roll" } => {
    if (r.sheetNumber !== null) {
      const sheet = ctx.sheets.find((s) => s.sheet_number === r.sheetNumber);
      if (sheet?.student_id && ctx.students.some((s) => s.id === sheet.student_id)) return { id: sheet.student_id, source: "code" };
    }
    if (r.rollNumber !== null) {
      const st = ctx.students.find((s) => s.roll_number === r.rollNumber);
      if (st) return { id: st.id, source: "roll" };
    }
    return { id: "", source: "" };
  };
  const ordersOf = (ctx: CorrectionContext) => (ctx.versionOrders && ctx.versionOrders.length > 1 ? ctx.versionOrders : null);
  const keyOf = (ctx: CorrectionContext, v: number): AnswerKeyItem[] => {
    const o = ordersOf(ctx);
    return o?.[v] ? keyForVersion(ctx.answerKey, o[v]) : ctx.answerKey;
  };
  const assignedVersion = (ctx: CorrectionContext, studentId: string | null, sheetNumber: number | null): number | null => {
    const o = ordersOf(ctx);
    if (!o) return null;
    let sheet = sheetNumber !== null ? ctx.sheets.find((x) => x.sheet_number === sheetNumber && x.student_id) : undefined;
    if (!sheet && studentId) sheet = ctx.sheets.find((x) => x.student_id === studentId);
    const v = sheet?.version;
    return v !== undefined && v >= 0 && v < o.length ? v : null;
  };
  const versionOfRead = (ctx: CorrectionContext, r: ReadResult, studentId: string) => {
    const o = ordersOf(ctx);
    if (!o) return { version: 0, from: "card" as const, wrongMark: null };
    const marked = r.versionMark === "ok" && r.examVersion !== null && r.examVersion !== undefined && r.examVersion < o.length ? r.examVersion : null;
    const assigned = assignedVersion(ctx, studentId || null, r.sheetNumber);
    if (assigned !== null) return { version: assigned, from: "card" as const, wrongMark: marked !== null && marked !== assigned ? marked : null };
    if (marked !== null) return { version: marked, from: "marked" as const, wrongMark: null };
    return { version: 0, from: "none" as const, wrongMark: null };
  };
  const gradeOf = (ctx: CorrectionContext, answers: Record<number, GivenAnswer>, version: number) =>
    gradeSubmission(keyOf(ctx, version), answers, { maxScore: ctx.maxScore, annulPolicy: ctx.annulPolicy });

  // logo da escola de cada avaliação (para o comprovante)
  const logos = useRef(new Map<string, HTMLImageElement | null>());
  const logoOf = (ctx: CorrectionContext) => {
    if (!ctx.schoolLogoUrl) return null;
    if (!logos.current.has(ctx.assessmentId)) {
      logos.current.set(ctx.assessmentId, null);
      const img = new Image();
      img.crossOrigin = "anonymous";
      img.onload = () => logos.current.set(ctx.assessmentId, img);
      img.src = ctx.schoolLogoUrl;
    }
    return logos.current.get(ctx.assessmentId) ?? null;
  };

  const proofOf = (shot: Shot, ctx: CorrectionContext, answers: Record<number, GivenAnswer>, grade: GradeResult, name: string) =>
    buildProof({
      photo: shot.photo!,
      homography: shot.read.homography!,
      specs: ctx.specs,
      key: keyOf(ctx, shot.version),
      layoutVersion: shot.layoutVersion,
      answers,
      marked: Object.fromEntries(shot.read.questions.map((q) => [q.number, q.marked ?? []])),
      grade,
      studentName: name,
      assessmentTitle: `${ctx.title}${ctx.className ? ` · ${ctx.className}` : ""}`,
      when: new Date(),
      logo: logoOf(ctx),
    }).toDataURL("image/jpeg", 0.85);

  // ---------- fila de gravação (não trava a câmera) ----------
  const [log, setLog] = useState<LogItem[]>([]);
  const queue = useRef<{ item: LogItem; ctx: CorrectionContext }[]>([]);
  const working = useRef(false);
  const patch = (id: string, p: Partial<LogItem>) => setLog((l) => l.map((x) => (x.id === id ? { ...x, ...p } : x)));

  const persist = useCallback(async (shot: Shot, ctx: CorrectionContext, studentId: string, answers: Record<number, GivenAnswer>, proof: string) => {
    const supabase = createClient();
    const {
      data: { session },
    } = await supabase.auth.getSession();
    const userId = session?.user.id;
    if (!userId) throw new Error("401 session");
    let path: string | null = `${userId}/${ctx.assessmentId}/${studentId}-${Date.now()}.jpg`;
    try {
      const blob = await compactProof(proof).catch(async () => (await fetch(proof)).blob());
      await withRetry(async () => {
        const { error } = await supabase.storage.from("answer-sheet-photos").upload(path!, blob, { contentType: "image/jpeg" });
        if (error && !/exist|duplicate/i.test(error.message)) throw new Error(error.message);
      });
    } catch {
      path = null; // a nota é salva assim mesmo
    }
    const order = ordersOf(ctx)?.[shot.version];
    const base = order ? answersToBase(answers, order) : answers;
    const res = await withRetry(() =>
      postCorrection(ctx.assessmentId, {
        studentId,
        sheetNumber: shot.read.sheetNumber,
        answers: Object.fromEntries(Object.entries(base).map(([k, v]) => [k, v ?? null])),
        readDetails: shot.read.questions.map((q) => ({ n: order?.[q.number - 1] ?? q.number, printed: q.number, version: shot.version, fills: q.fills, conf: q.confidence })),
        imagePath: path,
      }),
    );
    if (!res.ok) throw new Error(res.error);
    ctx.corrected[studentId] = res.score;
    return res.score;
  }, []);

  const pump = useCallback(async () => {
    if (working.current) return;
    working.current = true;
    try {
      while (queue.current.length) {
        const { item, ctx } = queue.current.shift()!;
        try {
          const score = await persist(item.shot, ctx, item.studentId, item.answers, item.proof!);
          patch(item.id, { status: "saved", score, error: undefined });
          bump((n) => n + 1);
        } catch (e) {
          patch(item.id, { status: "error", error: friendlyError(e) });
        }
      }
    } finally {
      working.current = false;
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [persist]);

  const enqueue = useCallback(
    (shot: Shot, ctx: CorrectionContext, studentId: string, answers: Record<number, GivenAnswer>) => {
      const st = ctx.students.find((s) => s.id === studentId);
      const grade = gradeOf(ctx, answers, shot.version);
      const name = st?.name ?? "Aluno";
      const item: LogItem = {
        id: shot.id,
        shot,
        studentId,
        name,
        className: ctx.className,
        title: ctx.title,
        status: "saving",
        score: grade.score,
        answers,
        proof: proofOf(shot, ctx, answers, grade, name), // já monta: a fila não depende da foto
      };
      setLog((l) => trim([item, ...l.filter((x) => !(x.studentId === studentId && x.shot.ctxId === ctx.assessmentId))]));
      queue.current.push({ item, ctx });
      void pump();
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [pump],
  );

  const retry = (item: LogItem) => {
    const ctx = ctxs.current.get(item.shot.ctxId);
    if (!ctx) return;
    patch(item.id, { status: "saving", error: undefined });
    queue.current.push({ item: { ...item, status: "saving" }, ctx });
    void pump();
  };

  // ---------- conferência (só quando há dúvida) ----------
  const [reviews, setReviews] = useState<Shot[]>([]);
  const review = reviews[0] ?? null;
  const pausedRef = useRef(false);
  pausedRef.current = reviews.length > 0;
  const openReview = (shot: Shot) => setReviews((r) => (r.some((x) => x.id === shot.id) ? r : [...r, shot]));

  // ---------- câmera ----------
  const video = useRef<HTMLVideoElement>(null);
  const overlay = useRef<HTMLCanvasElement>(null);
  const frame = useRef<HTMLCanvasElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const [cameraError, setCameraError] = useState("");
  const [torch, setTorch] = useState<boolean | null>(null); // null = não suportado
  const [hint, setHint] = useState("Aponte a câmera para o cartão-resposta, com os 4 quadrados pretos aparecendo.");
  const [flash, setFlash] = useState<{ kind: "ok" | "warn" | "err"; title: string; text: string; score?: number } | null>(null);
  const flashTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const showFlash = (f: NonNullable<typeof flash>) => {
    setFlash(f);
    if (flashTimer.current) clearTimeout(flashTimer.current);
    flashTimer.current = setTimeout(() => setFlash(null), f.kind === "ok" ? 2600 : 4000);
  };

  const startCamera = useCallback(async () => {
    streamRef.current?.getTracks().forEach((t) => t.stop());
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        // 4:3 em alta: o cartão (em pé) ocupa mais pixels que no vídeo 16:9
        video: { facingMode: { ideal: "environment" }, width: { ideal: 1920 }, height: { ideal: 1440 }, aspectRatio: { ideal: 4 / 3 } },
        audio: false,
      });
      streamRef.current = stream;
      const track = stream.getVideoTracks()[0];
      try {
        await track.applyConstraints({ advanced: [{ focusMode: "continuous" } as unknown as MediaTrackConstraintSet] });
      } catch {
        /* sem foco contínuo */
      }
      const caps = (track.getCapabilities?.() ?? {}) as { torch?: boolean };
      setTorch(caps.torch ? false : null);
      if (video.current) {
        video.current.srcObject = stream;
        await video.current.play().catch(() => {});
        const v = video.current;
        const show = () => v.videoWidth && setRes(`${v.videoWidth}×${v.videoHeight}`);
        v.onloadedmetadata = show;
        v.onresize = show;
        show();
      }
      setCameraError("");
    } catch {
      setCameraError("Não foi possível abrir a câmera. Libere o acesso à câmera para este site ou use “Escolher fotos”.");
    }
  }, []);

  useEffect(() => {
    void startCamera();
    const onVisible = () => {
      if (document.visibilityState !== "visible") return;
      const t = streamRef.current?.getVideoTracks()[0];
      if (!t || t.readyState === "ended") void startCamera();
    };
    document.addEventListener("visibilitychange", onVisible);
    return () => {
      document.removeEventListener("visibilitychange", onVisible);
      streamRef.current?.getTracks().forEach((t) => t.stop());
    };
  }, [startCamera]);

  async function toggleTorch() {
    const t = streamRef.current?.getVideoTracks()[0];
    if (!t || torch === null) return;
    try {
      await t.applyConstraints({ advanced: [{ torch: !torch } as unknown as MediaTrackConstraintSet] });
      setTorch(!torch);
    } catch {
      setTorch(null);
    }
  }

  /** Desenha o contorno dos cartões achados por cima do vídeo. */
  function drawQuads(quads: { pts: { x: number; y: number }[]; color: string }[], fw: number, fh: number) {
    const v = video.current;
    const c = overlay.current;
    if (!v || !c) return;
    const W = v.clientWidth;
    const H = v.clientHeight;
    if (c.width !== W) c.width = W;
    if (c.height !== H) c.height = H;
    const g = c.getContext("2d")!;
    g.clearRect(0, 0, W, H);
    const s = Math.max(W / fw, H / fh); // object-cover
    const ox = (W - fw * s) / 2;
    const oy = (H - fh * s) / 2;
    for (const q of quads) {
      g.beginPath();
      q.pts.forEach((p, i) => (i ? g.lineTo(ox + p.x * s, oy + p.y * s) : g.moveTo(ox + p.x * s, oy + p.y * s)));
      g.closePath();
      g.lineWidth = 4;
      g.strokeStyle = q.color;
      g.fillStyle = `${q.color}22`;
      g.fill();
      g.stroke();
    }
  }

  const handled = useRef(new Map<number, number>()); // cartão → última vez visto depois de lido
  const codeBuf = useRef<{ corners: { x: number; y: number }[]; fills: number[][] }[]>([]);
  const codeMiss = useRef(0);
  const [res, setRes] = useState("");
  const seen = useRef(new Map<number, number>()); // cartão → quadros seguidos com o código lido

  /**
   * Processa um cartão achado na foto. Devolve o que aconteceu (para a dica na tela).
   * live = vindo da câmera (espera o cartão ficar firme por 2 quadros).
   */
  const processCard = useCallback(
    async (gray: GrayImage, canvas: HTMLCanvasElement, loc: Located, live: boolean): Promise<"wait" | "done" | "review" | "skip"> => {
      let code = readSheetCode(gray, loc);
      if (code === null && live) {
        // junta os últimos quadros do mesmo cartão parado: o ruído do vídeo se cancela
        const buf = codeBuf.current;
        const near = buf.length && loc.corners.every((p, i) => Math.hypot(p.x - buf[buf.length - 1].corners[i].x, p.y - buf[buf.length - 1].corners[i].y) < gray.width * 0.03);
        if (!near) buf.length = 0;
        buf.push({ corners: loc.corners, fills: codeFills(gray, loc) });
        if (buf.length > 6) buf.shift();
        if (buf.length >= 3) code = decodeAveragedCode(buf.map((b) => b.fills));
      }
      if (code === null) {
        // compara com os cartões das provas já abertas (tolera 1–2 células borradas)
        const known = [...ctxs.current.values()].flatMap((c) => c.sheets.map((x) => x.sheet_number));
        const buf = codeBuf.current;
        const variants = buf.length >= 2 ? buf[0].fills.map((_, k) => buf[0].fills[k].map((__, i) => buf.reduce((t, b) => t + (b.fills[k]?.[i] ?? 0), 0) / buf.length)) : codeFills(gray, loc);
        if (!live || buf.length >= 2) code = matchSheetCode(variants, known);
      }
      if (code === null) {
        codeMiss.current++;
        setHint(
          codeMiss.current > 12
            ? "Não estou conseguindo ler o código do topo deste cartão. Toque em “Ler agora” para escolher o aluno."
            : "Cartão encontrado. Segure parado, sem sombra no topo do cartão, para ler o código.",
        );
        return "wait";
      }
      codeMiss.current = 0;
      codeBuf.current = [];
      const last = handled.current.get(code);
      if (last && Date.now() - last < SAME_CARD_MS) {
        handled.current.set(code, Date.now());
        setHint("Cartão já lido. Tire-o e coloque o próximo.");
        return "skip";
      }
      if (live) {
        const n = (seen.current.get(code) ?? 0) + 1;
        seen.current.set(code, n);
        if (n < 2) {
          setHint("Segure firme…");
          return "wait";
        }
      }
      seen.current.delete(code);
      const ctx = await contextOf(code);
      if ("error" in ctx) {
        handled.current.set(code, Date.now());
        showFlash({ kind: "err", title: `Cartão nº ${code}`, text: ctx.error });
        beep(false);
        return "skip";
      }
      if (!ctx.specs.length) {
        handled.current.set(code, Date.now());
        showFlash({ kind: "err", title: ctx.title, text: "Esta avaliação não tem questões objetivas para corrigir pelo cartão." });
        return "skip";
      }
      const printed = ctx.sheets.find((s) => s.sheet_number === code);
      const layoutVersion = printed ? printedLayout(printed.layout_version) : LAYOUT_VERSION;
      const versions = ordersOf(ctx)?.length ?? 1;
      const read = readAnswerSheet(gray, ctx.specs, { versions, layoutVersion, located: loc });
      if (!read.ok || !read.homography) {
        setHint(read.error ?? "Não consegui ler o cartão. Segure firme e enquadre o cartão inteiro.");
        return "wait";
      }
      read.sheetNumber = code;
      const who = studentOf(ctx, read);
      const v = versionOfRead(ctx, read, who.id);
      const shot: Shot = { id: uid(), photo: cloneCanvas(canvas), read, ctxId: ctx.assessmentId, version: v.version, versionFrom: v.from, wrongMark: v.wrongMark, layoutVersion };
      handled.current.set(code, Date.now());
      const answers = { ...read.answers };
      const grade = gradeOf(ctx, answers, v.version);
      const versionDoubt = !!ordersOf(ctx) && v.from === "none";
      if (!who.id || grade.needsReview || versionDoubt) {
        beep(false);
        openReview(shot);
        return "review";
      }
      const st = ctx.students.find((s) => s.id === who.id)!;
      const sessionItem = log.find((x) => x.studentId === who.id && x.shot.ctxId === ctx.assessmentId);
      const before = ctx.corrected[who.id];
      if (before !== undefined && !sessionItem) {
        // já tinha nota (de outro dia): não troca sozinho
        setLog((l) =>
          trim([{ id: shot.id, shot, studentId: who.id, name: st.name, className: ctx.className, title: ctx.title, status: "already", score: before, answers }, ...l]),
        );
        showFlash({ kind: "warn", title: st.name, text: `${ctx.className} · já tinha nota ${formatScore(before)}. Toque em “Corrigir de novo” na lista, se quiser trocar.` });
        beep(false);
        return "done";
      }
      if (sessionItem && sessionItem.status !== "error" && !sessionItem.shot.photo) {
        // lido há mais tempo (a foto antiga já foi liberada): abre para conferir de novo
        openReview(shot);
        return "review";
      }
      if (sessionItem && sessionItem.status !== "error") {
        showFlash({ kind: "warn", title: st.name, text: `${ctx.className} · já lido agora há pouco (nota ${formatScore(sessionItem.score)}).` });
        return "done";
      }
      enqueue(shot, ctx, who.id, answers);
      beep(true);
      showFlash({ kind: "ok", title: st.name, text: `${ctx.className} · ${ctx.title}`, score: grade.score });
      return "done";
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [contextOf, enqueue, log],
  );
  const processRef = useRef(processCard);
  processRef.current = processCard;

  // leitura contínua
  useEffect(() => {
    let stop = false;
    let timer: ReturnType<typeof setTimeout>;
    const tick = async () => {
      if (stop) return;
      const v = video.current;
      if (!pausedRef.current && v && v.readyState >= 2 && v.videoWidth) {
        try {
          frame.current = toCanvas(v, FRAME_SIDE, frame.current ?? undefined);
          const gray = grayOf(frame.current);
          const locs = locateCards(gray, 2);
          drawQuads(
            locs.map((l) => ({ pts: l.corners, color: "#4ade80" })),
            frame.current.width,
            frame.current.height,
          );
          if (!locs.length) {
            seen.current.clear();
            setHint("Procurando o cartão… enquadre os 4 quadrados pretos dos cantos.");
          }
          for (const l of locs) {
            const r = await processRef.current(gray, frame.current, l, true);
            if (r === "review") break;
          }
        } catch {
          /* quadro ruim: tenta o próximo */
        }
      }
      timer = setTimeout(tick, TICK_MS);
    };
    timer = setTimeout(tick, 400);
    return () => {
      stop = true;
      clearTimeout(timer);
    };
  }, []);

  // fotos da galeria (pode escolher várias de uma vez)
  const [galleryBusy, setGalleryBusy] = useState("");
  async function fromGallery(files: FileList | null) {
    if (!files?.length) return;
    unlockAudio();
    const list = [...files];
    let notFound = 0;
    for (let i = 0; i < list.length; i++) {
      setGalleryBusy(`Lendo foto ${i + 1} de ${list.length}…`);
      try {
        const canvas = toCanvas(await loadImage(list[i]), FRAME_SIDE);
        const gray = grayOf(canvas);
        const locs = locateCards(gray, 2);
        if (!locs.length) notFound++;
        for (const l of locs) {
          handled.current.delete(readSheetCode(gray, l) ?? -1);
          const r = await processCard(gray, canvas, l, false);
          if (r === "wait") notFound++;
        }
      } catch {
        notFound++;
      }
    }
    setGalleryBusy("");
    if (notFound) showFlash({ kind: "err", title: "Algumas fotos não foram lidas", text: `${notFound} foto(s) sem cartão legível. Fotografe de novo com o cartão inteiro e boa luz.` });
  }

  async function snapNow() {
    unlockAudio();
    const v = video.current;
    if (!v || !v.videoWidth) return;
    const canvas = toCanvas(v, FRAME_SIDE);
    const gray = grayOf(canvas);
    const locs = locateCards(gray, 2);
    if (!locs.length) {
      setHint("Não encontrei os 4 quadrados pretos. Enquadre o cartão inteiro, com boa luz.");
      return;
    }
    for (const l of locs) {
      handled.current.delete(readSheetCode(gray, l) ?? -1);
      const r = await processCard(gray, canvas, l, false);
      if (r === "wait") {
        // sem código legível: o professor escolhe a turma/aluno na conferência
        const first = [...ctxs.current.values()][0];
        if (!first) setHint("Não consegui ler o código deste cartão. Abra a correção da avaliação da turma dele para escolher o aluno à mão.");
        if (first) {
          const read = readAnswerSheet(gray, first.specs, { located: l });
          if (read.ok) openReview({ id: uid(), photo: cloneCanvas(canvas), read, ctxId: first.assessmentId, version: 0, versionFrom: "none", wrongMark: null, layoutVersion: LAYOUT_VERSION });
        }
      }
    }
  }

  // ---------- resumo ----------
  const focus = focusId ? ctxs.current.get(focusId) : undefined;
  const focusDone = focus ? Object.keys(focus.corrected).length : 0;
  const byClass = useMemo(() => {
    const m = new Map<string, number>();
    for (const it of log) if (it.status === "saved" || it.status === "saving") m.set(it.className || "Sem turma", (m.get(it.className || "Sem turma") ?? 0) + 1);
    return [...m.entries()];
  }, [log]);
  const pending = log.filter((x) => x.status === "saving").length;
  const failed = log.filter((x) => x.status === "error");

  return (
    <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_380px]" onPointerDown={unlockAudio}>
      <div className="min-w-0">
        <div className={`relative overflow-hidden rounded-3xl bg-black transition-all ${review ? "max-h-40" : ""}`}>
          <video ref={video} playsInline muted autoPlay className="block aspect-[3/4] w-full object-cover" />
          <canvas ref={overlay} className="pointer-events-none absolute inset-0 h-full w-full" />
          {flash && (
            <div
              className={`absolute inset-x-3 top-3 rounded-2xl px-4 py-3 shadow-lg ${
                flash.kind === "ok" ? "bg-green-600 text-white" : flash.kind === "warn" ? "bg-amber-500 text-white" : "bg-red-600 text-white"
              }`}
            >
              <div className="flex items-center gap-3">
                <div className="min-w-0 flex-1">
                  <p className="flex items-center gap-1.5 text-[12px] font-semibold opacity-90">
                    {flash.kind === "ok" ? <CheckCircle2 size={15} /> : <AlertTriangle size={15} />}
                    {flash.kind === "ok" ? "Corrigido — salvando" : flash.kind === "warn" ? "Atenção" : "Não deu para corrigir"}
                  </p>
                  <p className="truncate text-[17px] font-extrabold">{flash.title}</p>
                  <p className="text-[12px] font-semibold opacity-95">{flash.text}</p>
                </div>
                {flash.score !== undefined && (
                  <div className="text-right">
                    <p className="text-[11px] font-bold uppercase opacity-80">Nota</p>
                    <p className="text-3xl font-extrabold tabular-nums">{formatScore(flash.score)}</p>
                  </div>
                )}
              </div>
            </div>
          )}
          {!review && <p className="absolute inset-x-3 bottom-3 rounded-xl bg-black/60 px-3 py-2 text-center text-[13px] font-semibold text-white backdrop-blur">{galleryBusy || hint}</p>}
          {torch !== null && !review && (
            <button
              type="button"
              onClick={toggleTorch}
              className={`absolute right-3 top-1/2 grid h-11 w-11 -translate-y-1/2 place-items-center rounded-full ${torch ? "bg-yellow-300 text-black" : "bg-black/50 text-white"}`}
              aria-label="Lanterna"
            >
              <Flashlight size={20} />
            </button>
          )}
        </div>
        {cameraError && (
          <p className="mt-3 rounded-xl bg-red-50 px-4 py-3 text-sm text-red-800">
            {cameraError}{" "}
            <button type="button" className="font-bold underline" onClick={() => startCamera()}>
              Tentar de novo
            </button>
          </p>
        )}

        {review ? (
          <ReviewPanel
            key={review.id}
            shot={review}
            ctxs={ctxs.current}
            remaining={reviews.length - 1}
            studentOf={studentOf}
            gradeOf={gradeOf}
            keyOf={keyOf}
            ordersOf={ordersOf}
            assignedVersion={assignedVersion}
            proofOf={proofOf}
            onSave={(shot, ctx, studentId, answers) => {
              enqueue(shot, ctx, studentId, answers);
              beep(true);
              setReviews((r) => r.slice(1));
            }}
            onSkip={() => setReviews((r) => r.slice(1))}
          />
        ) : (
          <div className="mt-4 grid grid-cols-3 gap-2">
            <button onClick={snapNow} className="flex items-center justify-center gap-2 rounded-xl bg-brand-900 px-3 py-3.5 text-[14px] font-bold text-white active:scale-[0.98]">
              <Camera size={19} /> Ler agora
            </button>
            <label className="flex cursor-pointer items-center justify-center gap-2 rounded-xl border border-line bg-white px-3 py-3.5 text-[14px] font-semibold text-brand-900 active:scale-[0.98]">
              <ImageUp size={19} /> Escolher fotos
              <input type="file" accept="image/*" multiple className="hidden" onChange={(e) => fromGallery(e.target.files).finally(() => (e.target.value = ""))} />
            </label>
            <button
              type="button"
              onClick={() => startCamera()}
              className="flex items-center justify-center gap-2 rounded-xl border border-line bg-white px-3 py-3.5 text-[14px] font-semibold text-brand-900 active:scale-[0.98]"
            >
              <RefreshCw size={18} /> Câmera
            </button>
          </div>
        )}
        <p className="mt-3 text-center text-[13px] text-muted">
          {res && <span className="mr-1 text-[11px] opacity-70">Câmera {res} ·</span>}
          Pode misturar cartões de turmas e provas diferentes: o app reconhece cada cartão pelo código do topo. Se houver dúvida, ele para e pergunta.
        </p>
      </div>

      <aside className="space-y-3">
        {focus && (
          <div className="rounded-2xl bg-brand-50 px-4 py-3 text-[13px] text-brand-900">
            <strong>{focus.title}</strong> · {focus.className}: <strong>{focusDone}</strong> de {focus.students.length} corrigidos
          </div>
        )}
        <div className="rounded-2xl border border-line bg-white p-4">
          <div className="flex items-center justify-between">
            <p className="text-[14px] font-extrabold text-brand-900">Lidos agora</p>
            {pending > 0 && (
              <span className="flex items-center gap-1 text-[12px] font-semibold text-muted">
                <Loader2 size={14} className="animate-spin" /> salvando {pending}
              </span>
            )}
          </div>
          {byClass.length > 0 && (
            <div className="mt-2 flex flex-wrap gap-1.5">
              {byClass.map(([c, n]) => (
                <span key={c} className="rounded-full bg-brand-50 px-2.5 py-1 text-[12px] font-bold text-brand-800">
                  {c}: {n}
                </span>
              ))}
            </div>
          )}
          {failed.length > 0 && (
            <p className="mt-2 rounded-lg bg-red-50 px-3 py-2 text-[12px] text-red-800">
              {failed.length} correção(ões) não foram salvas. Toque em “Tentar de novo”.
            </p>
          )}
          {log.length === 0 ? (
            <p className="mt-2 text-[13px] text-muted">Os cartões lidos aparecem aqui, com a turma e a nota.</p>
          ) : (
            <ul className="mt-2 max-h-[60vh] divide-y divide-line overflow-y-auto">
              {log.map((it) => (
                <li key={it.id} className="flex items-center gap-3 py-2.5">
                  {it.proof ? (
                    <img src={it.proof} alt="" className="h-12 w-9 shrink-0 rounded bg-brand-50 object-cover object-top" />
                  ) : (
                    <span className="h-12 w-9 shrink-0 rounded bg-brand-50" />
                  )}
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-[14px] font-bold text-brand-900">{it.name}</p>
                    <p className="truncate text-[12px] text-muted">
                      {it.className} · {it.title}
                    </p>
                    {it.status === "error" && <p className="text-[12px] text-red-700">{it.error}</p>}
                    {it.status === "already" && <p className="text-[12px] text-amber-700">Já tinha nota: não foi trocada.</p>}
                  </div>
                  <div className="text-right">
                    <p className="text-[18px] font-extrabold tabular-nums text-brand-900">{formatScore(it.score)}</p>
                    {it.status === "saving" && <Loader2 size={14} className="ml-auto animate-spin text-muted" />}
                    {it.status === "saved" && <CheckCircle2 size={15} className="ml-auto text-green-600" />}
                    {it.status === "error" && (
                      <button type="button" onClick={() => retry(it)} className="text-[12px] font-bold text-red-700 underline">
                        Tentar de novo
                      </button>
                    )}
                    {(it.status === "saved" || it.status === "already") && it.shot.photo && (
                      <button type="button" onClick={() => openReview(it.shot)} className="text-[11px] font-semibold text-brand-700 underline">
                        {it.status === "already" ? "Corrigir de novo" : "Revisar"}
                      </button>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </aside>
    </div>
  );
}

// ---------------------------------------------------------------------- conferência

function ReviewPanel(props: {
  shot: Shot;
  ctxs: Map<string, CorrectionContext>;
  remaining: number;
  studentOf: (ctx: CorrectionContext, r: ReadResult) => { id: string; source: "" | "code" | "roll" };
  gradeOf: (ctx: CorrectionContext, a: Record<number, GivenAnswer>, v: number) => GradeResult;
  keyOf: (ctx: CorrectionContext, v: number) => AnswerKeyItem[];
  ordersOf: (ctx: CorrectionContext) => number[][] | null;
  assignedVersion: (ctx: CorrectionContext, studentId: string | null, sheet: number | null) => number | null;
  proofOf: (shot: Shot, ctx: CorrectionContext, answers: Record<number, GivenAnswer>, grade: GradeResult, name: string) => string;
  onSave: (shot: Shot, ctx: CorrectionContext, studentId: string, answers: Record<number, GivenAnswer>) => void;
  onSkip: () => void;
}) {
  const { ctxs } = props;
  const [ctxId, setCtxId] = useState(props.shot.ctxId);
  const ctx = ctxs.get(ctxId) ?? ctxs.get(props.shot.ctxId)!;
  const ident = useMemo(() => props.studentOf(ctx, props.shot.read), [ctx, props]);
  const [studentId, setStudentId] = useState(ident.id);
  const [answers, setAnswers] = useState<Record<number, GivenAnswer>>({ ...props.shot.read.answers });
  const [version, setVersion] = useState({ v: props.shot.version, from: props.shot.versionFrom, wrong: props.shot.wrongMark });
  const orders = props.ordersOf(ctx);

  // aluno escolhido: a versão passa a ser a dele
  useEffect(() => {
    if (!studentId) return;
    const v = props.assignedVersion(ctx, studentId, null);
    if (v !== null) setVersion((cur) => (cur.v === v && cur.from === "card" ? cur : { v, from: "card", wrong: null }));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [studentId, ctxId]);

  const shot: Shot = { ...props.shot, ctxId: ctx.assessmentId, version: version.v, versionFrom: version.from, wrongMark: version.wrong };
  const grade = props.gradeOf(ctx, answers, version.v);
  const student = ctx.students.find((s) => s.id === studentId);
  const proofUrl = useMemo(
    () => props.proofOf(shot, ctx, answers, grade, student?.name ?? ""),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [ctxId, studentId, answers, version.v],
  );
  const uncertain = grade.questions.filter((q) => q.status === "uncertain");
  const already = studentId && ctx.corrected[studentId] !== undefined;
  const otherCtxs = [...ctxs.values()].filter((c) => c.specs.length);

  return (
    <div className="mt-4 grid gap-4 md:grid-cols-[minmax(0,1fr)_320px]">
      <div className="overflow-hidden rounded-2xl border border-line bg-white">
        <img src={proofUrl} alt="Cartão corrigido" className="block w-full" />
      </div>
      <div className="space-y-3">
        <div className="rounded-2xl bg-brand-900 p-4 text-white">
          <p className="text-[12px] font-bold uppercase tracking-wider text-lime">Confira este cartão{props.remaining > 0 ? ` · mais ${props.remaining} na fila` : ""}</p>
          <p className="text-4xl font-extrabold tabular-nums">
            {formatScore(grade.score)} <span className="text-base font-semibold text-brand-100/70">/ {formatScore(grade.maxScore)}</span>
          </p>
          <p className="mt-1 text-[13px] text-brand-100/85">
            {grade.correctCount} certas · {grade.wrongCount} erradas · {grade.blankCount} em branco
          </p>
        </div>

        <div className="rounded-2xl border border-line bg-white p-4">
          {props.shot.read.sheetNumber === null && otherCtxs.length > 1 && (
            <>
              <label className="label">Avaliação / turma</label>
              <select className="field mb-3" value={ctxId} onChange={(e) => setCtxId(e.target.value)}>
                {otherCtxs.map((c) => (
                  <option key={c.assessmentId} value={c.assessmentId}>
                    {c.className} · {c.title}
                  </option>
                ))}
              </select>
            </>
          )}
          <p className="mb-2 text-[13px] font-semibold text-brand-900">
            {ctx.className} · {ctx.title}
          </p>
          <label className="label">Aluno</label>
          <select className="field" value={studentId} onChange={(e) => setStudentId(e.target.value)}>
            <option value="">Selecione o aluno…</option>
            {ctx.students.map((s) => (
              <option key={s.id} value={s.id}>
                {s.roll_number ? `${s.roll_number}. ` : ""}
                {s.name}
                {ctx.corrected[s.id] !== undefined ? " ✓" : ""}
              </option>
            ))}
          </select>
          <p className="mt-1.5 text-[12px] text-muted">
            {ident.source === "code" && "Identificado pelo código do cartão."}
            {ident.source === "roll" && `Identificado pelo nº de chamada (${props.shot.read.rollNumber}).`}
            {ident.source === "" && "Não deu para saber o aluno pelo cartão. Escolha na lista."}
          </p>
          {already && (
            <p className="mt-2 rounded-lg bg-amber-50 px-3 py-2 text-[12px] text-amber-900">
              Este aluno já tem nota {formatScore(ctx.corrected[studentId])}. Salvar vai substituir.
            </p>
          )}
        </div>

        {uncertain.length > 0 && (
          <div className="rounded-2xl border border-amber-300 bg-amber-50 p-4">
            <p className="text-[13px] font-bold text-amber-900">Olhe o cartão e toque na resposta do aluno:</p>
            {uncertain.map((q) => {
              const spec = ctx.specs.find((s) => s.number === q.number);
              return (
                <div key={q.number} className="mt-3">
                  <p className="text-[13px] font-semibold text-amber-900">Questão {q.number}</p>
                  {spec?.numeric ? (
                    <NumericFix onSet={(v) => setAnswers((a) => ({ ...a, [q.number]: v }))} />
                  ) : (
                    <div className="mt-1.5 flex flex-wrap gap-1.5">
                      {[...(spec?.labels ?? []), "Em branco", "Duas"].map((l) => (
                        <button
                          key={l}
                          type="button"
                          onClick={() => setAnswers((a) => ({ ...a, [q.number]: l === "Em branco" ? null : l === "Duas" ? "*" : l }))}
                          className="min-w-11 rounded-lg border border-amber-300 bg-white px-3 py-2 text-[14px] font-bold text-amber-900 active:scale-95"
                        >
                          {l}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}

        {orders && (
          <div className={`rounded-2xl p-4 ${version.from !== "none" && version.wrong === null ? "bg-brand-50" : "border border-amber-300 bg-amber-50"}`}>
            <p className="text-[13px] font-bold text-brand-900">
              {version.from === "card"
                ? version.wrong !== null
                  ? `Versão ${versionLabel(version.v)} (a do aluno). Ele pintou ${versionLabel(version.wrong)} por engano.`
                  : `Versão da prova: ${versionLabel(version.v)} (a do aluno)`
                : version.from === "marked"
                  ? `Versão da prova: ${versionLabel(version.v)} (pintada pelo aluno)`
                  : "Qual VERSÃO DA PROVA o aluno fez? Confira na capa."}
            </p>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {orders.map((_, v) => (
                <button
                  key={v}
                  type="button"
                  onClick={() => setVersion({ v, from: "marked", wrong: null })}
                  className={`h-10 w-10 rounded-full text-[15px] font-extrabold ${version.v === v && version.from !== "none" ? "bg-brand-900 text-white" : "border border-line bg-white text-brand-900"}`}
                >
                  {versionLabel(v)}
                </button>
              ))}
            </div>
          </div>
        )}

        <QuestionGrid grade={grade} specs={ctx.specs} answerKey={props.keyOf(ctx, version.v)} />

        <button
          onClick={() => student && props.onSave(shot, ctx, student.id, answers)}
          disabled={!student || uncertain.length > 0 || (!!orders && version.from === "none")}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-brand-900 px-4 py-3.5 text-[15px] font-bold text-white disabled:opacity-50 active:scale-[0.98]"
        >
          <Save size={20} />
          {!student ? "Escolha o aluno" : uncertain.length ? "Responda as questões em amarelo" : !!orders && version.from === "none" ? "Escolha a versão" : "Salvar e continuar lendo"}
        </button>
        <button
          onClick={props.onSkip}
          className="flex w-full items-center justify-center gap-2 rounded-xl border border-line bg-white px-4 py-3 text-[14px] font-semibold text-brand-900"
        >
          {props.remaining > 0 ? <SkipForward size={18} /> : <RotateCcw size={18} />} Pular este cartão
        </button>
      </div>
    </div>
  );
}

function QuestionGrid({ grade, specs, answerKey }: { grade: GradeResult; specs: SheetQuestionSpec[]; answerKey: AnswerKeyItem[] }) {
  return (
    <div className="rounded-2xl border border-line bg-white p-4">
      <p className="mb-2 text-[13px] font-bold text-brand-900">Questão por questão</p>
      <div className="grid grid-cols-6 gap-1.5 sm:grid-cols-8 md:grid-cols-5">
        {grade.questions
          .filter((q) => specs.some((s) => s.number === q.number))
          .map((q) => {
            const cls =
              q.status === "correct"
                ? "bg-green-100 text-green-800 border-green-300"
                : q.status === "uncertain"
                  ? "bg-amber-100 text-amber-900 border-amber-300"
                  : q.status === "annulled"
                    ? "bg-gray-100 text-gray-500 border-gray-200"
                    : "bg-red-100 text-red-800 border-red-300";
            const k = answerKey.find((x) => x.number === q.number);
            const given = q.given === null || q.given === undefined ? "–" : q.given === UNCERTAIN ? "?" : q.given === "*" ? "2+" : q.given;
            return (
              <div key={q.number} className={`rounded-lg border px-1 py-1 text-center ${cls}`} title={`Gabarito: ${k?.accepted.join("/") || "—"}`}>
                <p className="text-[10px] font-semibold opacity-70">{String(q.number).padStart(2, "0")}</p>
                <p className="text-[14px] font-extrabold">{given}</p>
              </div>
            );
          })}
      </div>
    </div>
  );
}

function NumericFix({ onSet }: { onSet: (v: string | null) => void }) {
  const [v, setV] = useState("");
  return (
    <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
      <input
        inputMode="numeric"
        maxLength={3}
        value={v}
        onChange={(e) => setV(e.target.value.replace(/\D/g, ""))}
        placeholder="Ex.: 042"
        className="w-24 rounded-lg border border-amber-300 bg-white px-3 py-2 text-[16px] font-bold text-amber-900"
      />
      <button type="button" disabled={!v} onClick={() => onSet(v.padStart(3, "0"))} className="rounded-lg border border-amber-300 bg-white px-3 py-2 text-[14px] font-bold text-amber-900 disabled:opacity-50">
        Confirmar
      </button>
      <button type="button" onClick={() => onSet(null)} className="rounded-lg border border-amber-300 bg-white px-3 py-2 text-[14px] font-bold text-amber-900">
        Em branco
      </button>
    </div>
  );
}
