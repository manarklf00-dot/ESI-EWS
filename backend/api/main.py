"""FastAPI entrypoint — cloud API with scheduled refresh."""

import logging
import os
import threading
from contextlib import asynccontextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes.esi import router as esi_router
from backend.cloud_refresh import run_cloud_refresh

log = logging.getLogger("esi")
REFRESH_ON_START = os.environ.get("ESI_REFRESH_ON_START", "true").lower() == "true"
REFRESH_CRON_DAY = os.environ.get("ESI_REFRESH_DAY", "fri")
REFRESH_CRON_HOUR = int(os.environ.get("ESI_REFRESH_HOUR", "12"))


def _refresh_async():
    try:
        run_cloud_refresh()
    except Exception:
        log.exception("Background refresh failed")


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = BackgroundScheduler(timezone="UTC")
    scheduler.add_job(run_cloud_refresh, "cron", day_of_week=REFRESH_CRON_DAY, hour=REFRESH_CRON_HOUR, id="weekly_refresh")
    scheduler.start()
    if REFRESH_ON_START:
        threading.Thread(target=_refresh_async, daemon=True).start()
    yield
    scheduler.shutdown()


app = FastAPI(title="ESI-EWS", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://esi-ews.pages.dev",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(esi_router)


@app.get("/health")
def health():
    from backend.cloud_refresh import get_refresh_status

    return {"status": "ok", "system": "ESI-EWS", "refresh": get_refresh_status()}
