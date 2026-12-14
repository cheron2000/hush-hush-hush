from fastapi import APIRouter, HTTPException

from app.api.schemas import JobCreated, JobStatus, ProjectRequest, new_job_id
from app.config import get_settings
from app.storage.database import Database
from app.storage.repositories import JobRepository

router = APIRouter(tags=["projects"])
settings = get_settings()
jobs = JobRepository(Database(settings.database_path))


@router.post("/projects", response_model=JobCreated, status_code=202)
def create_project(request: ProjectRequest) -> JobCreated:
    job_id = new_job_id()
    jobs.create(job_id, request.model_dump())
    # The worker is intentionally added in the next implementation slice.
    return JobCreated(
        job_id=job_id,
        status="QUEUED",
        progress=0,
        message="Project accepted. Pipeline worker is not enabled yet.",
    )


@router.get("/jobs/{job_id}", response_model=JobStatus)
def get_job(job_id: str) -> JobStatus:
    record = jobs.get(job_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobStatus(
        job_id=record["job_id"],
        status=record["status"],
        progress=record["progress"],
        error=record["error"],
        output_path=record["output_path"],
    )
