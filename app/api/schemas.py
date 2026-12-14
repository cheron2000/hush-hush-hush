from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


class ProjectRequest(BaseModel):
    prompt: str = Field(min_length=10, max_length=4000)
    duration_seconds: int = Field(default=15, ge=10, le=180)
    language: str = Field(default="en", min_length=2, max_length=12)
    visual_style: Literal["roblox"] = "roblox"
    resolution: tuple[int, int] = (720, 1280)
    fps: Literal[30] = 30

    @field_validator("resolution")
    @classmethod
    def validate_resolution(cls, value: tuple[int, int]) -> tuple[int, int]:
        width, height = value
        if width < 320 or height < 320 or width > 2160 or height > 3840:
            raise ValueError("Resolution must be between 320px and 2160x3840.")
        return value


class JobCreated(BaseModel):
    job_id: str
    status: str
    progress: int
    message: str


class JobStatus(BaseModel):
    job_id: str
    status: str
    progress: int
    error: str | None = None
    output_path: str | None = None


def new_job_id() -> str:
    return f"job_{uuid4().hex[:12]}"
