from fastapi import FastAPI

from app.api.routes_tasks import router as tasks_router

app = FastAPI(title="Isaac Lab UI Bridge")
app.include_router(tasks_router)


@app.get('/api/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}
