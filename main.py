import asyncio
import logging
import os
import re
from pathlib import Path
import httpx
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

logger = logging.getLogger("central_hub")

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


def _clean_url(raw: str) -> str:
    s = (raw or "").strip().strip('"').strip("'")
    m = re.search(r"https?://[^\s\)\]>\"']+", s)
    return (m.group(0) if m else s).rstrip("/")


SSO_URL = _clean_url(os.getenv("SSO_URL", "https://central-sso.onrender.com"))
DA1_URL = _clean_url(os.getenv("DA1_URL", "https://iris-fastapi-5myq.onrender.com"))
DA2_URL = _clean_url(os.getenv("DA2_URL", "https://breast-cancer-svm-api-f3vr.onrender.com"))
DA3_URL = _clean_url(os.getenv("DA3_URL", "https://air-quality-forecast-platform-818y.onrender.com"))
DA4_URL = _clean_url(os.getenv("DA4_URL", "https://moviematch-kxlm.onrender.com"))

SERVICES = [
    {"id": "sso", "name": "Central SSO", "url": SSO_URL, "health_paths": ("/health", "/")},
    {"id": "da1", "name": "Iris Classification (da1)", "url": DA1_URL, "health_paths": ("/health", "/")},
    {"id": "da2", "name": "Breast Cancer SVM (da2)", "url": DA2_URL, "health_paths": ("/health", "/")},
    {"id": "da3", "name": "Air Quality Forecast (da3)", "url": DA3_URL, "health_paths": ("/health", "/")},
    {"id": "da4", "name": "MovieMatch (da4)", "url": DA4_URL, "health_paths": ("/health", "/")},
]

app = FastAPI(
    title="ML Portfolio Central Hub",
    description="Cổng trung tâm giới thiệu và điều hướng hệ thống ứng dụng học máy",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.head("/")
def home_head():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/config")
def get_config():
    return {
        "sso_url": SSO_URL,
        "projects": {
            "da1": DA1_URL,
            "da2": DA2_URL,
            "da3": DA3_URL,
            "da4": DA4_URL,
        },
    }


async def _probe_service(client: httpx.AsyncClient, svc: dict) -> dict:
    base_url = svc["url"].rstrip("/")
    last_status = None
    last_error = None

    for path in svc["health_paths"]:
        target = f"{base_url}{path}"
        try:
            resp = await client.get(target)
            last_status = resp.status_code
            if resp.status_code < 500 and resp.status_code != 404:
                return {
                    "id": svc["id"],
                    "name": svc["name"],
                    "url": svc["url"],
                    "online": True,
                    "status_code": resp.status_code,
                }
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            logger.warning("Status probe failed for %s (%s): %s", svc["id"], target, last_error)

    return {
        "id": svc["id"],
        "name": svc["name"],
        "url": svc["url"],
        "online": False,
        "status_code": last_status,
        "error": last_error,
    }


@app.get("/api/status")
async def check_status():
    timeout = httpx.Timeout(connect=6.0, read=10.0, write=6.0, pool=6.0)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
        results = await asyncio.gather(*(_probe_service(client, svc) for svc in SERVICES))
    return {"services": list(results)}