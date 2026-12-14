# Churn Predictor - Aplikasi Prediksi Churn Pelanggan Telekomunikasi

Aplikasi web untuk memprediksi **risiko pelanggan telekomunikasi berhenti berlangganan (churn)**.
Ini lanjutan Tugas Besar Machine Learning: model **XGBoost (tuned)** dari Google Colab (Part 1) dipasang
di dalam aplikasi berbentuk **API FastAPI + antarmuka Vue 3**.

| Bagian | Teknologi |
|---|---|
| Model | scikit-learn `Pipeline` (StandardScaler + OneHotEncoder + XGBoost), disimpan `joblib` |
| Backend | FastAPI (validasi input dengan Pydantic) |
| UI | Vue 3 (build global, sudah disertakan di `app/static`, tanpa CDN dan tanpa Node) |
| Data | Telco Customer Churn (IBM Sample Data Sets / Kaggle `blastchar/telco-customer-churn`) |

## Fitur
- Form 19 atribut pelanggan dengan aturan ketergantungan otomatis (tanpa internet / tanpa telepon).
- **Skor risiko 0-100**, tingkat risiko (rendah / sedang / tinggi), dan saran tindak lanjut.
- **Faktor utama** per pelanggan (kontribusi SHAP bawaan XGBoost) agar hasil dapat dijelaskan.
- Tombol contoh pelanggan risiko tinggi / rendah untuk demo cepat.
- Dokumentasi API otomatis di `/docs`, endpoint kesehatan `/health`, info model `/api/model-info`.

## Menjalankan
Butuh Python 3.11 atau lebih baru.

**Windows (cara termudah):** klik dua kali `jalankan.bat`. Skrip ini membuat lingkungan virtual, memasang library,
membuat model, lalu membuka aplikasi di browser.

**Manual:**

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python train_model.py              # membuat model dengan library di komputer ini
python -m uvicorn app.main:app --reload
```
Buka http://127.0.0.1:8000 di browser.

Jika muncul error saat memuat model (beda versi library), buat ulang model di komputer Anda:
```bash
python train_model.py
```

## Struktur
```
app/
  main.py         # FastAPI: halaman UI + endpoint API
  schemas.py      # skema dan validasi input/output
  predictor.py    # memuat model, prediksi, faktor penjelas
  static/         # UI Vue (index.html, app.js, style.css, vue.global.prod.js)
jalankan.bat      # Windows: pasang library + siapkan model + jalankan aplikasi
model/
  churn_model.joblib   # model hasil pelatihan (sudah termasuk dalam source code)
  metadata.json        # hyperparameter, metrik data uji, ambang risiko, versi library
data/Telco-Customer-Churn.csv
train_model.py    # melatih ulang model dengan hyperparameter terbaik Part 1
notebooks/colab_export_cell.py   # sel Colab untuk menyimpan dan mengunduh model
tests/test_api.py                # pytest
```

## API
`POST /api/predict` dengan JSON satu pelanggan:
```json
{"gender":"Female","SeniorCitizen":0,"Partner":"No","Dependents":"No","tenure":2,
 "PhoneService":"Yes","MultipleLines":"No","InternetService":"Fiber optic",
 "OnlineSecurity":"No","OnlineBackup":"No","DeviceProtection":"No","TechSupport":"No",
 "StreamingTV":"No","StreamingMovies":"No","Contract":"Month-to-month",
 "PaperlessBilling":"Yes","PaymentMethod":"Electronic check",
 "MonthlyCharges":85.5,"TotalCharges":171.0}
```
Respons: `risk_score` (0-1), `risk_level`, `predicted_churn`, dan `factors` (5 faktor teratas).

## Model dan hasil (data uji 1.409 pelanggan)
| Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|
| 0,7438 | 0,5111 | 0,8021 | 0,6243 | 0,8463 |

Hyperparameter (GridSearchCV, 5-fold, metrik F1): `learning_rate=0.03, max_depth=2, n_estimators=300, subsample=0.8`,
`scale_pos_weight` = rasio kelas latih.

Catatan penting:
- Model dilatih dengan *class weighting* sehingga **skor adalah peringkat risiko, bukan probabilitas terkalibrasi**.
  Pada data uji, pelanggan tingkat rendah / sedang / tinggi benar-benar churn sekitar 6% / 27% / 59%.
- Precision sekitar 0,51: sekitar separuh pelanggan yang ditandai berisiko sebenarnya tidak akan churn.
- Dataset berasal dari perusahaan telekomunikasi fiktif di AS; model ini untuk keperluan pembelajaran, bukan keputusan bisnis nyata.

## Pengujian
```bash
pip install -r requirements-dev.txt
pytest
```

## Format model: `.joblib`, bukan `.pth`
File `.pth` adalah format bobot **PyTorch**. Model proyek ini adalah pipeline scikit-learn + XGBoost
sehingga disimpan dengan `joblib` (`.joblib`), format standar untuk model jenis ini.
