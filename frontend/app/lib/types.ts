// ── Shared TypeScript types — mirroring backend schemas ──────────────────────

export type OcrEngineId = "tesseract" | "pytesseract" | "paddle" | "olmocr";

export interface BBox {
  x: number;
  y: number;
  w: number;
  h: number;
}

export interface OcrBlock {
  text: string;
  bbox: BBox;
  confidence: number;
  page: number;
}

export interface OcrField {
  key: string;
  value: string;
  confidence: number;
  source: string;
}

export interface PageMeta {
  page: number;
  width: number;
  height: number;
  warnings: string[];
}

export interface OcrResponse {
  engine: string;
  text: string;
  blocks: OcrBlock[];
  fields: OcrField[];
  pages: PageMeta[];
  warnings: string[];
}

export interface EngineInfo {
  name: OcrEngineId;
  available: boolean;
  reason: string;
}

export interface SupportedEnginesResponse {
  engines: EngineInfo[];
  active_engine: string;
}

export interface JobCreatedResponse {
  job_id: string;
  status: string;
  message: string;
}

export interface JobStatusResponse {
  job_id: string;
  status: "pending" | "processing" | "done" | "error";
  filename: string;
  engine: string;
  created_at: string;
  updated_at: string;
  result: OcrResponse | null;
  error: string | null;
}

export type ProcessingStatus = "idle" | "uploading" | "processing" | "done" | "error";

export const ENGINE_META: Record<OcrEngineId, { label: string; desc: string }> = {
  tesseract:   { label: "Tesseract CLI",   desc: "Open-source, rapide, bon support Latin" },
  pytesseract: { label: "PyTesseract",     desc: "Liaison Python vers Tesseract" },
  paddle:      { label: "PaddleOCR",       desc: "IA avancée, excellent pour CJK & français" },
  olmocr:      { label: "OlmOCR (LLM)",    desc: "Multimodal via OpenRouter — clé API requise" },
};
