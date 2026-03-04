// ── API client — typed fetch wrappers ────────────────────────────────────────
import type {
    JobCreatedResponse,
    JobStatusResponse,
    OcrEngineId,
    OcrResponse,
    SupportedEnginesResponse,
} from "./types";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, init);
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    const msg =
      typeof body.detail === "string"
        ? body.detail
        : body.detail?.error ?? JSON.stringify(body.detail);
    throw new Error(msg);
  }
  return res.json() as Promise<T>;
}

// ── Sync OCR ─────────────────────────────────────────────────────────────────

export async function ocrSync(
  file: File,
  engine?: OcrEngineId
): Promise<OcrResponse> {
  const form = new FormData();
  form.append("file", file);
  const url = engine ? `/v1/ocr?engine=${engine}` : "/v1/ocr";
  return request<OcrResponse>(url, { method: "POST", body: form });
}

// ── Async jobs ────────────────────────────────────────────────────────────────

export async function createJob(
  file: File,
  engine?: OcrEngineId
): Promise<JobCreatedResponse> {
  const form = new FormData();
  form.append("file", file);
  const url = engine ? `/v1/ocr/jobs?engine=${engine}` : "/v1/ocr/jobs";
  return request<JobCreatedResponse>(url, { method: "POST", body: form });
}

export async function getJob(jobId: string): Promise<JobStatusResponse> {
  return request<JobStatusResponse>(`/v1/ocr/jobs/${jobId}`);
}

export async function pollJob(
  jobId: string,
  onUpdate: (job: JobStatusResponse) => void,
  intervalMs = 1200
): Promise<JobStatusResponse> {
  return new Promise((resolve, reject) => {
    const timer = setInterval(async () => {
      try {
        const job = await getJob(jobId);
        onUpdate(job);
        if (job.status === "done" || job.status === "error") {
          clearInterval(timer);
          resolve(job);
        }
      } catch (err) {
        clearInterval(timer);
        reject(err);
      }
    }, intervalMs);
  });
}

// ── Meta endpoints ────────────────────────────────────────────────────────────

export async function getSupportedEngines(): Promise<SupportedEnginesResponse> {
  return request<SupportedEnginesResponse>("/v1/supported-engines");
}

export async function getHealth(): Promise<{ status: string; version: string; engine: string }> {
  return request("/v1/health");
}
