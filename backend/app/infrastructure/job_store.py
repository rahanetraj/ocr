"""In-memory async job store — abstracted for future Redis backend."""
from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Optional

from app.domain.models import JobStatus, OcrJob, OcrResult


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ── Abstract interface ────────────────────────────────────────────────────────

class AbstractJobStore(ABC):
    @abstractmethod
    async def create(self, job_id: str, filename: str, engine: str) -> OcrJob: ...

    @abstractmethod
    async def get(self, job_id: str) -> Optional[OcrJob]: ...

    @abstractmethod
    async def set_processing(self, job_id: str) -> None: ...

    @abstractmethod
    async def set_done(self, job_id: str, result: OcrResult) -> None: ...

    @abstractmethod
    async def set_error(self, job_id: str, error: str) -> None: ...


# ── In-memory implementation ──────────────────────────────────────────────────

class InMemoryJobStore(AbstractJobStore):
    def __init__(self) -> None:
        self._store: dict[str, OcrJob] = {}
        self._lock = asyncio.Lock()

    async def create(self, job_id: str, filename: str, engine: str) -> OcrJob:
        job = OcrJob(
            id=job_id,
            status=JobStatus.pending,
            filename=filename,
            engine=engine,
            created_at=_now(),
            updated_at=_now(),
        )
        async with self._lock:
            self._store[job_id] = job
        return job

    async def get(self, job_id: str) -> Optional[OcrJob]:
        return self._store.get(job_id)

    async def set_processing(self, job_id: str) -> None:
        async with self._lock:
            job = self._store[job_id]
            job.status = JobStatus.processing
            job.updated_at = _now()

    async def set_done(self, job_id: str, result: OcrResult) -> None:
        async with self._lock:
            job = self._store[job_id]
            job.status = JobStatus.done
            job.result = result
            job.updated_at = _now()

    async def set_error(self, job_id: str, error: str) -> None:
        async with self._lock:
            job = self._store[job_id]
            job.status = JobStatus.error
            job.error = error
            job.updated_at = _now()


# ── Singleton ─────────────────────────────────────────────────────────────────

_store: AbstractJobStore = InMemoryJobStore()


def get_job_store() -> AbstractJobStore:
    return _store
