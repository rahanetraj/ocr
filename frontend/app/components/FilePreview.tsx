"use client";
// ── File preview component ─────────────────────────────────────────────────
import { useEffect, useState } from "react";

interface Props {
  file: File;
  onRemove: () => void;
}

export default function FilePreview({ file, onRemove }: Props) {
  const [objectUrl, setObjectUrl] = useState<string | null>(null);
  const isPdf = file.type === "application/pdf";

  useEffect(() => {
    if (!isPdf) {
      const url = URL.createObjectURL(file);
      setObjectUrl(url);
      return () => URL.revokeObjectURL(url);
    }
  }, [file, isPdf]);

  return (
    <div className="preview-area" role="img" aria-label={`Aperçu du fichier : ${file.name}`}>
      {isPdf ? (
        <div className="preview-pdf-badge">
          <span style={{ fontSize: 56 }}>📋</span>
          <strong style={{ fontSize: 13 }}>{file.name}</strong>
          <span style={{ fontSize: 12, color: "var(--text-muted)" }}>
            PDF — {(file.size / 1024).toFixed(0)} Ko
          </span>
        </div>
      ) : objectUrl ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img
          src={objectUrl}
          alt={`Aperçu : ${file.name}`}
          className="preview-img"
        />
      ) : null}

      <button
        className="preview-remove"
        onClick={onRemove}
        aria-label="Supprimer le fichier sélectionné"
        title="Supprimer"
      >
        ✕
      </button>
    </div>
  );
}
