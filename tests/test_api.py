import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.main import app  # noqa: E402

HIGH = dict(gender="Female", SeniorCitizen=0, Partner="No", Dependents="No", tenure=2,
            PhoneService="Yes", MultipleLines="No", InternetService="Fiber optic",
            OnlineSecurity="No", OnlineBackup="No", DeviceProtection="No", TechSupport="No",
            StreamingTV="No", StreamingMovies="No", Contract="Month-to-month",
            PaperlessBilling="Yes", PaymentMethod="Electronic check",
            MonthlyCharges=85.5, TotalCharges=171.0)
LOW = dict(HIGH, gender="Male", Partner="Yes", Dependents="Yes", tenure=60, MultipleLines="Yes",
           InternetService="DSL", OnlineSecurity="Yes", OnlineBackup="Yes", DeviceProtection="Yes",
           TechSupport="Yes", Contract="Two year", PaperlessBilling="No",
           PaymentMethod="Bank transfer (automatic)", MonthlyCharges=70.0, TotalCharges=4200.0)


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:      # menjalankan lifespan -> model dimuat
        yield c


def test_health_and_index(client):
    assert client.get("/health").json() == {"status": "ok", "model_loaded": True}
    r = client.get("/")
    assert r.status_code == 200 and "Churn Predictor" in r.text


def test_model_info_reports_part1_metrics(client):
    m = client.get("/api/model-info").json()["test_metrics"]
    assert m["f1"] == 0.6243 and m["roc_auc"] == 0.8463 and m["recall"] == 0.8021


def test_predict_response_shape(client):
    r = client.post("/api/predict", json=HIGH)
    assert r.status_code == 200
    d = r.json()
    assert 0 <= d["risk_score"] <= 1
    assert d["risk_level"] in {"rendah", "sedang", "tinggi"}
    assert len(d["factors"]) == 5
    assert all(f["direction"] in {"naik", "turun"} for f in d["factors"])


def test_high_risk_scores_above_low_risk(client):
    hi = client.post("/api/predict", json=HIGH).json()
    lo = client.post("/api/predict", json=LOW).json()
    assert hi["risk_score"] > 0.65 and hi["risk_level"] == "tinggi" and hi["predicted_churn"] is True
    assert lo["risk_score"] < 0.35 and lo["risk_level"] == "rendah" and lo["predicted_churn"] is False


def test_unknown_category_rejected(client):
    assert client.post("/api/predict", json=dict(HIGH, Contract="Weekly")).status_code == 422


def test_negative_number_rejected(client):
    assert client.post("/api/predict", json=dict(HIGH, tenure=-1)).status_code == 422


def test_missing_field_rejected(client):
    bad = {k: v for k, v in HIGH.items() if k != "Contract"}
    assert client.post("/api/predict", json=bad).status_code == 422


def test_inconsistent_combination_rejected(client):
    r = client.post("/api/predict", json=dict(HIGH, InternetService="No"))
    assert r.status_code == 422
    r = client.post("/api/predict", json=dict(HIGH, PhoneService="No"))
    assert r.status_code == 422
