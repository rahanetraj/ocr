"use client";
// ── OCR Studio — main page ────────────────────────────────────────────────────
import { useCallback, useEffect, useState } from "react";
import DropZone from "./components/DropZone";
import EngineSelector from "./components/EngineSelector";
import FilePreview from "./components/FilePreview";
import ResultTabs from "./components/ResultTabs";
import Toasts from "./components/Toasts";
import { getSupportedEngines, ocrSync } from "./lib/api";
import type { EngineInfo, OcrEngineId, OcrResponse, ProcessingStatus } from "./lib/types";
import { useToasts } from "./lib/useToasts";

const STATUS_LABELS: Record<ProcessingStatus, string> = {
  idle:       "En attente",
  uploading:  "Envoi…",
  processing: "Analyse en cours…",
  done:       "Terminé",
  error:      "Erreur",
};

const STATUS_DOTS: Record<ProcessingStatus, string> = {
  idle:       "",
  uploading:  "pulse",
  processing: "pulse",
  done:       "",
  error:      "",
};

export default function OcrStudioPage() {
  const [file, setFile]           = useState<File | null>(null);
  const [engines, setEngines]     = useState<EngineInfo[]>([]);
  const [activeEngine, setActiveEngine] = useState<string>("tesseract");
  const [selectedEngine, setSelectedEngine] = useState<OcrEngineId>("tesseract");
  const [status, setStatus]       = useState<ProcessingStatus>("idle");
  const [result, setResult]       = useState<OcrResponse | null>(null);
  const [errorMsg, setErrorMsg]   = useState<string | null>(null);
  const [progress, setProgress]   = useState<number>(0);
  const { toasts, push, dismiss } = useToasts();

  // Load available engines on mount
  useEffect(() => {
    getSupportedEngines()
      .then(({ engines: list, active_engine }) => {
        setEngines(list);
        setActiveEngine(active_engine);
        // Auto-select first available engine
        const first = list.find((e) => e.available);
        if (first) setSelectedEngine(first.name);
      })
      .catch(() => {
        push("Impossible de contacter le backend. Vérifiez qu'il tourne sur :8000", "error");
      });
  }, [push]);

  const handleFile = useCallback((f: File) => {
    setFile(f);
    setResult(null);
    setErrorMsg(null);
    setStatus("idle");
    setProgress(0);
  }, []);

  const handleRemoveFile = useCallback(() => {
    setFile(null);
    setResult(null);
    setErrorMsg(null);
    setStatus("idle");
    setProgress(0);
  }, []);

  const handleSubmit = useCallback(async () => {
    if (!file) return;

    setStatus("uploading");
    setProgress(20);
    setErrorMsg(null);
    setResult(null);

    try {
      // Fake progress animation during OCR
      const ticker = setInterval(() => {
        setProgress((p) => Math.min(p + 8, 88));
      }, 400);

      setStatus("processing");

      const res = await ocrSync(file, selectedEngine);

      clearInterval(ticker);
      setProgress(100);
      setStatus("done");
      setResult(res);
      push(`✓ Extraction réussie — ${res.fields.length} champ(s) détecté(s)`, "success");
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Erreur inconnue";
      setStatus("error");
      setErrorMsg(msg);
      setProgress(0);
      push(`Erreur: ${msg}`, "error");
    }
  }, [file, selectedEngine, push]);

  const isProcessing = status === "uploading" || status === "processing";

  return (
    <>
      {/* ── Header ── */}
      <header className="header" role="banner">
        <div className="header-logo" aria-hidden="true">🔍</div>
        <h1 className="header-title">OCR Studio</h1>
        <span className="header-subtitle">Extraction intelligente de documents</span>
      </header>

      <main className="main-content" id="main-content">
        {/* ── Status bar ── */}
        {status !== "idle" && (
          <div style={{ marginBottom: 20 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 8 }}>
              {isProcessing && <div className="spinner" aria-hidden="true" />}
              <span
                className={`status-badge status-${status}`}
                role="status"
                aria-live="polite"
              >
                <span className={STATUS_DOTS[status] ? "pulse" : ""} style={{ width: 6, height: 6, borderRadius: "50%", background: "currentColor", display: "inline-block" }} />
                {STATUS_LABELS[status]}
              </span>
              {status === "done" && result && (
                <span className="chip">
                  moteur: {result.engine}
                </span>
              )}
            </div>
            {(isProcessing || status === "done") && (
              <div className="progress-bar-wrap" role="progressbar" aria-valuenow={progress} aria-valuemin={0} aria-valuemax={100}>
                <div
                  className={`progress-bar-fill ${isProcessing && progress < 90 ? "indeterminate" : ""}`}
                  style={{ width: isProcessing ? undefined : `${progress}%` }}
                />
              </div>
            )}
          </div>
        )}

        {/* ── Error alert ── */}
        {errorMsg && (
          <div className="alert alert-error" style={{ marginBottom: 20 }} role="alert">
            <span>⚠</span>
            <div>
              <strong>Erreur d&apos;extraction</strong>
              <p style={{ marginTop: 2, fontSize: 12, opacity: 0.85 }}>{errorMsg}</p>
            </div>
          </div>
        )}

        {/* ── Main two-column layout ── */}
        <div className="two-col">
          {/* ── Left panel ── */}
          <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>

            {/* Upload area */}
            <section className="panel" aria-labelledby="upload-heading">
              <div className="section-header">
                <h2 className="section-title" id="upload-heading">Document</h2>
                {file && (
                  <span className="chip">
                    {(file.size / 1024).toFixed(0)} Ko
                  </span>
                )}
              </div>

              {!file ? (
                <DropZone onFile={handleFile} disabled={isProcessing} />
              ) : (
                <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                  <FilePreview file={file} onRemove={handleRemoveFile} />
                  <div style={{ display: "flex", gap: 8 }}>
                    <button
                      className="btn btn-primary btn-lg"
                      style={{ flex: 1 }}
                      onClick={handleSubmit}
                      disabled={isProcessing}
                      aria-busy={isProcessing}
                      id="btn-extract"
                    >
                      {isProcessing
                        ? <><div className="spinner" aria-hidden="true" /> Analyse…</>
                        : <><span aria-hidden="true">⚡</span> Extraire</>
                      }
                    </button>
                    <button
                      className="btn btn-ghost"
                      onClick={handleRemoveFile}
                      disabled={isProcessing}
                      aria-label="Changer de fichier"
                    >
                      ↩
                    </button>
                  </div>
                </div>
              )}
            </section>

            {/* Engine selector */}
            <section className="panel" aria-labelledby="engine-heading">
              <div className="section-header" style={{ marginBottom: 14 }}>
                <h2 className="section-title" id="engine-heading">Moteur OCR</h2>
                <span className="chip" aria-label="Moteur actif">
                  actif: {activeEngine}
                </span>
              </div>

              {engines.length === 0 ? (
                <div className="empty-state">
                  <div className="spinner" style={{ margin: "0 auto 8px" }} />
                  <p className="empty-state-text">Chargement des moteurs…</p>
                </div>
              ) : (
                <EngineSelector
                  engines={engines}
                  activeEngine={activeEngine}
                  selected={selectedEngine}
                  onChange={setSelectedEngine}
                  disabled={isProcessing}
                />
              )}
            </section>
          </div>

          {/* ── Right panel — Results ── */}
          <section className="panel" aria-labelledby="results-heading" style={{ minHeight: 400 }}>
            <div className="section-header" style={{ marginBottom: 20 }}>
              <h2 className="section-title" id="results-heading">Résultats</h2>
              {result && (
                <span className="chip">
                  {result.blocks.length} bloc(s)
                </span>
              )}
            </div>

            {!result ? (
              <div className="empty-state">
                <span className="empty-state-icon">
                  {status === "processing" || status === "uploading" ? "⏳" : "📋"}
                </span>
                <p className="empty-state-text">
                  {isProcessing
                    ? "Extraction en cours, merci de patienter…"
                    : "Uploadez un document et lancez l'extraction."}
                </p>
              </div>
            ) : (
              <ResultTabs result={result} />
            )}
          </section>
        </div>
      </main>

      {/* ── Toasts ── */}
      <Toasts toasts={toasts} dismiss={dismiss} />
    </>
  );
}
