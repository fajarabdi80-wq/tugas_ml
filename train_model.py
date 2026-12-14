"""Melatih ulang model final (XGBoost tuned, hasil Part 1) dan menyimpannya untuk aplikasi.

Pemakaian:
    python train_model.py                      # memakai data/Telco-Customer-Churn.csv
    python train_model.py --data path/file.csv

Keluaran:
    model/churn_model.joblib   -> Pipeline scikit-learn (preprocessing + XGBoost)
    model/metadata.json        -> skema fitur, hyperparameter, dan metrik data uji
"""
import argparse, json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import xgboost
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

RANDOM_STATE = 42
# Ambang tingkat risiko pada skor model (dipakai aplikasi)
RISK_THRESHOLDS = {"low_max": 0.35, "mid_max": 0.65}
NUM_COLS = ["tenure", "MonthlyCharges", "TotalCharges"]
# Hyperparameter terbaik dari GridSearchCV (5-fold, metrik F1) pada Part 1
BEST_PARAMS = {"learning_rate": 0.03, "max_depth": 2, "n_estimators": 300, "subsample": 0.8}

ROOT = Path(__file__).resolve().parent


def load_data(path: Path):
    df = pd.read_csv(path)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)  # tenure 0 -> 0
    df = df.drop(columns="customerID")
    df["Churn"] = df["Churn"].map({"No": 0, "Yes": 1})
    df["SeniorCitizen"] = df["SeniorCitizen"].astype(str)
    return df.drop(columns="Churn"), df["Churn"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data" / "Telco-Customer-Churn.csv"))
    args = ap.parse_args()

    X, y = load_data(Path(args.data))
    cat_cols = [c for c in X.columns if c not in NUM_COLS]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)

    spw = float((y_train == 0).sum() / (y_train == 1).sum())
    pre = ColumnTransformer([("num", StandardScaler(), NUM_COLS),
                             ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols)])
    clf = XGBClassifier(**BEST_PARAMS, scale_pos_weight=spw, eval_metric="logloss",
                        random_state=RANDOM_STATE, n_jobs=-1)
    model = Pipeline([("prep", pre), ("clf", clf)]).fit(X_train, y_train)

    pred, proba = model.predict(X_test), model.predict_proba(X_test)[:, 1]
    metrics = {"accuracy": accuracy_score(y_test, pred), "precision": precision_score(y_test, pred),
               "recall": recall_score(y_test, pred), "f1": f1_score(y_test, pred),
               "roc_auc": roc_auc_score(y_test, proba)}
    metrics = {k: round(float(v), 4) for k, v in metrics.items()}

    # tingkat churn nyata per tingkat risiko, dihitung HANYA pada data uji
    lvl = np.where(proba < RISK_THRESHOLDS["low_max"], "rendah",
                   np.where(proba < RISK_THRESHOLDS["mid_max"], "sedang", "tinggi"))
    level_stats = {k: {"n": int((lvl == k).sum()),
                       "actual_churn_rate": round(float(y_test.to_numpy()[lvl == k].mean()), 4)}
                   for k in ["rendah", "sedang", "tinggi"]}

    meta = {
        "model": "XGBoost (tuned)", "best_params": BEST_PARAMS, "scale_pos_weight": round(spw, 4),
        "test_metrics": metrics,
        "risk_thresholds": RISK_THRESHOLDS, "risk_level_stats_test": level_stats, "n_train": int(len(X_train)), "n_test": int(len(X_test)),
        "numeric": {c: {"min": float(X[c].min()), "max": float(X[c].max()), "median": float(X[c].median())}
                    for c in NUM_COLS},
        "categorical": {c: sorted(X[c].unique().tolist()) for c in cat_cols},
        "versions": {"scikit-learn": sklearn.__version__, "xgboost": xgboost.__version__,
                     "numpy": np.__version__, "pandas": pd.__version__},
    }
    out = ROOT / "model"
    out.mkdir(exist_ok=True)
    joblib.dump(model, out / "churn_model.joblib", compress=3)
    (out / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    print("Metrik data uji:", metrics)
    print("Tingkat churn per level (data uji):", level_stats)
    print("Tersimpan di:", out)


if __name__ == "__main__":
    main()
