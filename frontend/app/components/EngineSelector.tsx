"use client";
// ── Engine selector component ──────────────────────────────────────────────
import type { EngineInfo, OcrEngineId } from "../lib/types";
import { ENGINE_META } from "../lib/types";

interface Props {
  engines: EngineInfo[];
  activeEngine: string;
  selected: OcrEngineId;
  onChange: (id: OcrEngineId) => void;
  disabled?: boolean;
}

export default function EngineSelector({ engines, activeEngine, selected, onChange, disabled }: Props) {
  return (
    <div className="engine-selector" role="radiogroup" aria-label="Sélection du moteur OCR">
      {engines.map((eng) => {
        const meta = ENGINE_META[eng.name] ?? { label: eng.name, desc: "" };
        const isSelected = selected === eng.name;
        const isActive = activeEngine === eng.name;

        return (
          <div
            key={eng.name}
            className={`engine-option ${isSelected ? "selected" : ""} ${!eng.available ? "disabled" : ""}`}
            role="radio"
            aria-checked={isSelected}
            aria-disabled={!eng.available}
            tabIndex={eng.available && !disabled ? 0 : -1}
            onClick={() => eng.available && !disabled && onChange(eng.name)}
            onKeyDown={(e) => {
              if ((e.key === "Enter" || e.key === " ") && eng.available && !disabled)
                onChange(eng.name);
            }}
          >
            <div className="engine-radio" aria-hidden="true" />
            <div className="engine-info">
              <div className="engine-name">{meta.label}</div>
              {eng.available && eng.reason && (
                <div className="engine-desc">{eng.reason}</div>
              )}
              {!eng.available && (
                <div className="engine-desc" style={{ color: "var(--error)" }}>
                  {eng.reason === "missing_openrouter_api_key"
                    ? "⚠ Clé OPENROUTER_API_KEY manquante"
                    : eng.reason || "Moteur indisponible"}
                </div>
              )}
              {eng.available && !eng.reason && (
                <div className="engine-desc">{meta.desc}</div>
              )}
            </div>
            <div style={{ display: "flex", gap: 6, flexShrink: 0 }}>
              {isActive && (
                <span className="engine-badge badge-active" aria-label="Moteur actif par défaut">
                  actif
                </span>
              )}
              <span
                className={`engine-badge ${eng.available ? "badge-available" : "badge-unavailable"}`}
                aria-label={eng.available ? "Disponible" : "Indisponible"}
              >
                {eng.available ? "✓ dispo" : "✕ absent"}
              </span>
            </div>
          </div>
        );
      })}
    </div>
  );
}
