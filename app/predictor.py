"""Memuat model dan menghasilkan prediksi + faktor pendorong per pelanggan."""
import json
from pathlib import Path

import joblib
import pandas as pd
import xgboost as xgb

MODEL_DIR = Path(__file__).resolve().parent.parent / "model"


class ChurnPredictor:
    def __init__(self, model_dir: Path = MODEL_DIR):
        self.model = joblib.load(model_dir / "churn_model.joblib")
        self.meta = json.loads((model_dir / "metadata.json").read_text())
        # Model dilatih dengan class weighting, sehingga skornya lebih tinggi dari
        # proporsi churn sebenarnya (~26,5%) dan dipakai sebagai skor peringkat risiko.
        self.low_max = self.meta["risk_thresholds"]["low_max"]
        self.mid_max = self.meta["risk_thresholds"]["mid_max"]
        prep = self.model.named_steps["prep"]
        self.feature_names = list(prep.get_feature_names_out())
        self.columns = list(self.meta["numeric"]) + list(self.meta["categorical"])
        # urutkan dari nama terpanjang agar pencocokan awalan tidak ambigu
        self._cat_cols = sorted(self.meta["categorical"], key=len, reverse=True)

    def _origin(self, transformed_name: str) -> str:
        if transformed_name.startswith("num__"):
            return transformed_name[5:]
        body = transformed_name[5:]
        for c in self._cat_cols:
            if body.startswith(c + "_"):
                return c
        return body

    def level(self, score: float) -> str:
        return "rendah" if score < self.low_max else "sedang" if score < self.mid_max else "tinggi"

    def predict(self, record: dict, top_k: int = 5) -> dict:
        row = dict(record)
        row["SeniorCitizen"] = str(int(row["SeniorCitizen"]))     # dilatih sebagai kategori "0"/"1"
        df = pd.DataFrame([row])[self.columns]
        score = float(self.model.predict_proba(df)[0, 1])

        # kontribusi tiap fitur (nilai SHAP bawaan XGBoost) -> digabung per kolom asli
        Xt = self.model.named_steps["prep"].transform(df)
        booster = self.model.named_steps["clf"].get_booster()
        contrib = booster.predict(xgb.DMatrix(Xt), pred_contribs=True)[0][:-1]
        agg = {}
        for name, c in zip(self.feature_names, contrib):
            col = self._origin(name)
            agg[col] = agg.get(col, 0.0) + float(c)
        top = sorted(agg.items(), key=lambda kv: abs(kv[1]), reverse=True)[:top_k]
        factors = [{"feature": f, "value": str(record[f]), "impact": round(v, 4),
                    "direction": "naik" if v > 0 else "turun"} for f, v in top]

        return {"risk_score": round(score, 4), "risk_level": self.level(score),
                "predicted_churn": bool(score >= 0.5), "factors": factors}
