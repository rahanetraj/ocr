"use client";
// ── Result tabs — Fields / Text / JSON ────────────────────────────────────
import { useState } from "react";
import type { OcrResponse } from "../lib/types";

interface Props {
  result: OcrResponse;
}

type Tab = "fields" | "text" | "json";

function ConfidenceFill({ value }: { value: number }) {
  const cls = value >= 0.8 ? "high" : value >= 0.55 ? "med" : "low";
  return (
    <>
      <div className="confidence-bar">
        <div className={`confidence-fill ${cls}`} style={{ width: `${value * 100}%` }} />
      </div>
      <span className="confidence-label">{(value * 100).toFixed(0)}%</span>
    </>
  );
}

function FieldsTab({ result }: { result: OcrResponse }) {
  if (result.fields.length === 0) {
    return (
      <div className="empty-state">
        <span className="empty-state-icon">🔍</span>
        <p className="empty-state-text">Aucun champ structuré détecté.</p>
        <p style={{ fontSize: 12, color: "var(--text-muted)", marginTop: 6 }}>
          Consultez l&apos;onglet Texte pour le contenu brut.
        </p>
      </div>
    );
  }

  return (
    <div>
      <p style={{ fontSize: 12, color: "var(--text-muted)", marginBottom: 16 }}>
        {result.fields.length} champ{result.fields.length > 1 ? "s" : ""} extrait{result.fields.length > 1 ? "s" : ""}
        {" "}via{" "}
        <span style={{ fontFamily: "var(--font-mono)", color: "var(--accent)" }}>
          {result.engine}
        </span>
      </p>
      <div className="fields-grid">
        {result.fields.map((field, i) => (
          <article key={i} className="field-card" aria-label={`Champ ${field.key}`}>
            <div className="field-key">{field.key.replace(/_/g, " ")}</div>
            <div className="field-value">{field.value}</div>
            <ConfidenceFill value={field.confidence} />
            <div style={{ marginTop: 4 }}>
              <span className="chip">source: {field.source}</span>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}

function TextTab({ result }: { result: OcrResponse }) {
  return (
    <div>
      {result.pages.length > 1 && (
        <p style={{ fontSize: 12, color: "var(--text-muted)", marginBottom: 10 }}>
          {result.pages.length} pages
        </p>
      )}
      {result.warnings.length > 0 && (
        <div className="alert alert-warning" style={{ marginBottom: 12 }}>
          <span>⚑</span>
          <span>{result.warnings.join(" · ")}</span>
        </div>
      )}
      <div className="text-output" role="region" aria-label="Texte extrait">
        {result.text || <em style={{ color: "var(--text-muted)" }}>Aucun texte extrait.</em>}
      </div>
    </div>
  );
}

function JsonTab({ result }: { result: OcrResponse }) {
  const json = JSON.stringify(result, null, 2);

  const copyJson = async () => {
    await navigator.clipboard.writeText(json);
  };

  const downloadJson = () => {
    const blob = new Blob([json], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `ocr-result-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div>
      <div className="section-header">
        <span className="section-title">Réponse JSON brute</span>
        <div style={{ display: "flex", gap: 8 }}>
          <button className="btn btn-ghost btn-sm" onClick={copyJson} aria-label="Copier le JSON">
            📋 Copier
          </button>
          <button className="btn btn-ghost btn-sm" onClick={downloadJson} aria-label="Télécharger le JSON">
            ⬇ Télécharger
          </button>
        </div>
      </div>
      <div className="json-output" role="region" aria-label="JSON résultat">
        {json}
      </div>
    </div>
  );
}

export default function ResultTabs({ result }: Props) {
  const [tab, setTab] = useState<Tab>("fields");

  const tabs: { id: Tab; label: string; count?: number }[] = [
    { id: "fields", label: "Champs extraits", count: result.fields.length },
    { id: "text",   label: "Texte" },
    { id: "json",   label: "JSON" },
  ];

  return (
    <section aria-label="Résultats OCR">
      <nav className="tabs" role="tablist" aria-label="Onglets résultats">
        {tabs.map((t) => (
          <button
            key={t.id}
            role="tab"
            aria-selected={tab === t.id}
            aria-controls={`panel-${t.id}`}
            id={`tab-${t.id}`}
            className={`tab-btn ${tab === t.id ? "active" : ""}`}
            onClick={() => setTab(t.id)}
          >
            {t.label}
            {t.count !== undefined && (
              <span
                style={{
                  marginLeft: 6,
                  fontSize: 10,
                  background: "var(--bg-elevated)",
                  border: "1px solid var(--border)",
                  borderRadius: 10,
                  padding: "1px 6px",
                }}
              >
                {t.count}
              </span>
            )}
          </button>
        ))}
      </nav>

      <div id={`panel-${tab}`} role="tabpanel" aria-labelledby={`tab-${tab}`}>
        {tab === "fields" && <FieldsTab result={result} />}
        {tab === "text"   && <TextTab result={result} />}
        {tab === "json"   && <JsonTab result={result} />}
      </div>
    </section>
  );
}
