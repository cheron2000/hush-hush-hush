from fastapi import FastAPI

from app.api.routes import router
from app.config import get_settings

settings = get_settings()
settings.output_dir.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="AI Video Studio", version="0.1.0")
app.include_router(router, prefix="/api/v1")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ai-video-studio"}
