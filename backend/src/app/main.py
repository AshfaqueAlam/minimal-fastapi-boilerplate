import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_v1_router
from app.config import settings
from app.core.exceptions import setup_exception_handlers
from app.core.middlewares import CorrelationIdMiddleware, RequestLoggerMiddleware

app = FastAPI(title=settings.PROJECT_NAME, debug=settings.DEBUG, description="Minimal FastAPI Boilerplate Core API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_BASE_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(RequestLoggerMiddleware)

setup_exception_handlers(app)
app.include_router(api_v1_router)


@app.get("/health", tags=["Monitoring"])
async def health_check():
    return {"success": True, "status": "Ok", "message": "API is healthy!"}


if __name__ == "__main__":
    # Executed via `python src/app/main.py`
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
