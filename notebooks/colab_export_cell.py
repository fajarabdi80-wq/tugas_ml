# ============================================================
# Tempel sebagai sel TERAKHIR di notebook Google Colab (Part 1),
# lalu jalankan setelah semua sel sebelumnya selesai.
# Sel ini menyimpan model final (pipeline XGBoost tuned) dan
# mengunduhnya ke komputer. Ambil screenshot hasilnya untuk laporan.
# ============================================================
import joblib, json, sklearn, xgboost

final_model = tuned_models['XGBoost']            # pipeline: preprocessing + XGBoost (hasil GridSearchCV)
joblib.dump(final_model, 'churn_model.joblib', compress=3)

metadata = {
    'model': 'XGBoost (tuned)',
    'best_params': best_params['XGBoost'],
    'versions': {'scikit-learn': sklearn.__version__, 'xgboost': xgboost.__version__},
}
json.dump(metadata, open('churn_model_info.json', 'w'), indent=2)

!ls -lh churn_model.joblib churn_model_info.json   # bukti file model terbentuk (untuk screenshot)

from google.colab import files
files.download('churn_model.joblib')             # proses download -> screenshot kotak dialog/unduhan
files.download('churn_model_info.json')
