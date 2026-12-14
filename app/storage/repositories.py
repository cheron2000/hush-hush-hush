import json
from typing import Any

from app.storage.database import Database


class JobRepository:
    def __init__(self, database: Database):
        self.database = database

    def create(self, job_id: str, request: dict[str, Any]) -> None:
        with self.database.connection() as conn:
            conn.execute(
                "INSERT INTO jobs(job_id, status, progress, request_json) VALUES (?, ?, ?, ?)",
                (job_id, "QUEUED", 0, json.dumps(request)),
            )

    def get(self, job_id: str) -> dict[str, Any] | None:
        with self.database.connection() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
        return dict(row) if row else None

    def update(
        self,
        job_id: str,
        *,
        status: str,
        progress: int,
        error: str | None = None,
        output_path: str | None = None,
    ) -> None:
        with self.database.connection() as conn:
            conn.execute(
                """UPDATE jobs SET status=?, progress=?, error=?, output_path=?,
                   updated_at=CURRENT_TIMESTAMP WHERE job_id=?""",
                (status, progress, error, output_path, job_id),
            )
