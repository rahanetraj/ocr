"use client";
// ── Toast container component ─────────────────────────────────────────────────
import type { Toast } from "../lib/useToasts";

const ICONS: Record<Toast["type"], string> = {
  success: "✓",
  error:   "✕",
  info:    "ℹ",
};

interface Props {
  toasts: Toast[];
  dismiss: (id: string) => void;
}

export default function Toasts({ toasts, dismiss }: Props) {
  if (toasts.length === 0) return null;

  return (
    <div className="toasts" role="alert" aria-live="polite">
      {toasts.map((t) => (
        <div
          key={t.id}
          className={`toast toast-${t.type}`}
          onClick={() => dismiss(t.id)}
          role="status"
          tabIndex={0}
          onKeyDown={(e) => e.key === "Enter" && dismiss(t.id)}
          title="Cliquer pour fermer"
        >
          <span style={{ fontSize: 16, fontWeight: 700 }}>{ICONS[t.type]}</span>
          <span>{t.message}</span>
        </div>
      ))}
    </div>
  );
}
