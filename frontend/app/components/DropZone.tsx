"use client";
// ── Drop zone + file picker component ────────────────────────────────────────
import { useCallback, useRef, useState } from "react";

const ACCEPTED = ".jpg,.jpeg,.png,.webp,.tiff,.tif,.pdf";

interface Props {
  onFile: (file: File) => void;
  disabled?: boolean;
}

export default function DropZone({ onFile, disabled }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [over, setOver] = useState(false);

  const handleFiles = useCallback(
    (files: FileList | null) => {
      if (files && files.length > 0) onFile(files[0]);
    },
    [onFile]
  );

  return (
    <div
      className={`dropzone ${over ? "dragover" : ""} ${disabled ? "disabled" : ""}`}
      role="button"
      tabIndex={0}
      aria-label="Zone de dépôt de fichier. Cliquer ou glisser-déposer un fichier."
      onClick={() => !disabled && inputRef.current?.click()}
      onKeyDown={(e) => e.key === "Enter" && !disabled && inputRef.current?.click()}
      onDragOver={(e) => { e.preventDefault(); setOver(true); }}
      onDragLeave={() => setOver(false)}
      onDrop={(e) => {
        e.preventDefault();
        setOver(false);
        if (!disabled) handleFiles(e.dataTransfer.files);
      }}
      style={{ pointerEvents: disabled ? "none" : undefined, opacity: disabled ? 0.5 : 1 }}
    >
      <span className="dropzone-icon" aria-hidden="true">📄</span>
      <p className="dropzone-title">Glissez votre document ici</p>
      <p className="dropzone-subtitle">ou cliquez pour sélectionner un fichier</p>
      <div className="dropzone-formats" aria-label="Formats acceptés">
        {["JPG", "PNG", "WEBP", "TIFF", "PDF"].map((f) => (
          <span key={f} className="format-badge">{f}</span>
        ))}
      </div>
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPTED}
        className="sr-only"
        aria-hidden="true"
        tabIndex={-1}
        onChange={(e) => handleFiles(e.target.files)}
      />
    </div>
  );
}
