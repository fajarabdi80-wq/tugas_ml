"""Aplikasi web prediksi churn pelanggan telekomunikasi (FastAPI + antarmuka Vue).

Jalankan:  uvicorn app.main:app --reload     lalu buka http://127.0.0.1:8000
Dokumentasi API otomatis: http://127.0.0.1:8000/docs
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .predictor import ChurnPredictor
from .schemas import CustomerIn, PredictionOut

STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.predictor = ChurnPredictor()      # model dimuat sekali saat server start
    yield


app = FastAPI(title="Churn Predictor", version="1.0.0",
              description="Prediksi risiko churn pelanggan telekomunikasi (XGBoost tuned).",
              lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health(request: Request):
    return {"status": "ok", "model_loaded": request.app.state.predictor is not None}


@app.get("/api/model-info")
def model_info(request: Request):
    """Metrik data uji, hyperparameter, ambang risiko, dan versi library model."""
    return request.app.state.predictor.meta


@app.post("/api/predict", response_model=PredictionOut)
def predict(customer: CustomerIn, request: Request):
    return request.app.state.predictor.predict(customer.model_dump())
