import os
from pathlib import Path
import httpx
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

SSO_URL = os.getenv("SSO_URL", "https://central-sso.onrender.com")
DA1_URL = os.getenv("DA1_URL", "https://iris-fastapi-5myq.onrender.com")
DA2_URL = os.getenv("DA2_URL", "https://breast-cancer-svm-api-f3vr.onrender.com")
DA3_URL = os.getenv("DA3_URL", "https://air-quality-forecast-platform-818y.onrender.com")
DA4_URL = os.getenv("DA4_URL", "https://moviematch-kxlm.onrender.com")

SERVICES = [
    {"id": "sso", "name": "Central SSO", "url": SSO_URL, "health_path": "/health"},
    {"id": "da1", "name": "Iris Classification (da1)", "url": DA1_URL, "health_path": "/health"},
    {"id": "da2", "name": "Breast Cancer SVM (da2)", "url": DA2_URL, "health_path": "/health"},
    {"id": "da3", "name": "Air Quality Forecast (da3)", "url": DA3_URL, "health_path": "/health"},
    {"id": "da4", "name": "MovieMatch (da4)", "url": DA4_URL, "health_path": "/health"},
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


@app.get("/api/status")
async def check_status():
    results = []
    async with httpx.AsyncClient(timeout=2.5) as client:
        for svc in SERVICES:
            target = f"{svc['url'].rstrip('/')}{svc['health_path']}"
            try:
                resp = await client.get(target)
                online = resp.status_code < 500
                results.append({
                    "id": svc["id"],
                    "name": svc["name"],
                    "url": svc["url"],
                    "online": online,
                    "status_code": resp.status_code,
                })
            except Exception:
                results.append({
                    "id": svc["id"],
                    "name": svc["name"],
                    "url": svc["url"],
                    "online": False,
                    "status_code": None,
                })
    return {"services": results}