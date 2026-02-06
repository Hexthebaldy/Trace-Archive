from fastapi import FastAPI

from app.api.routes import router as api_router
from app.config import settings
from app.mcp.routes import mcp_router

app = FastAPI(title=settings.app_name)
app.include_router(api_router)
app.include_router(mcp_router)


@app.get("/healthz")
def healthz():
    return {"ok": True}
