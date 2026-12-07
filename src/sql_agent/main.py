from fastapi import FastAPI
from sql_agent.controller import cred, sql_controller, admin   # ← adjust if your folder isn't "controller"
from fastapi.middleware.cors import CORSMiddleware

import logging
import time

from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session


from sql_agent.database.database_conn import get_db
from sql_agent.logging_config import setup_logging

setup_logging()

logger = logging.getLogger("sql_agent.request")


app = FastAPI(title="SQL Agent API")


app.add_middleware( 
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(cred.router)
app.include_router(sql_controller.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {"message": "SQL Agent API is running"}

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        duration_ms = (time.perf_counter() - start) * 1000
        logger.exception(
            "method=%s path=%s status=500 duration_ms=%.1f",
            request.method, request.url.path, duration_ms,
        )
        raise

    duration_ms = (time.perf_counter() - start) * 1000
    logger.info(
        "method=%s path=%s status=%d duration_ms=%.1f",
        request.method, request.url.path, response.status_code, duration_ms,
    )
    return response


@app.get("/health", tags=["Health"])
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        logger.exception("health_check database=down")
        return JSONResponse(status_code=503, content={"status": "unhealthy", "database": "down"})
    return {"status": "ok", "database": "up"}