from fastapi import FastAPI

from app.api.routes_health import router as health_router
from app.api.routes_jobs import router as jobs_router
from app.api.routes_tasks import router as tasks_router

app = FastAPI(title="Isaac Lab UI Bridge")
app.include_router(health_router)
app.include_router(tasks_router)
app.include_router(jobs_router)
