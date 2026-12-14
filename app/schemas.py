"""Skema input/output API beserta validasi nilai yang dikenal model."""
from typing import List, Literal

from pydantic import BaseModel, Field, model_validator

YesNo = Literal["Yes", "No"]
YesNoInternet = Literal["Yes", "No", "No internet service"]

INTERNET_DEPENDENT = ["OnlineSecurity", "OnlineBackup", "DeviceProtection",
                      "TechSupport", "StreamingTV", "StreamingMovies"]


class CustomerIn(BaseModel):
    """Satu pelanggan. Nama field sama dengan kolom dataset Telco Customer Churn."""
    gender: Literal["Female", "Male"]
    SeniorCitizen: Literal[0, 1] = Field(description="1 = pelanggan senior")
    Partner: YesNo
    Dependents: YesNo
    tenure: int = Field(ge=0, le=120, description="Lama berlangganan (bulan)")
    PhoneService: YesNo
    MultipleLines: Literal["Yes", "No", "No phone service"]
    InternetService: Literal["DSL", "Fiber optic", "No"]
    OnlineSecurity: YesNoInternet
    OnlineBackup: YesNoInternet
    DeviceProtection: YesNoInternet
    TechSupport: YesNoInternet
    StreamingTV: YesNoInternet
    StreamingMovies: YesNoInternet
    Contract: Literal["Month-to-month", "One year", "Two year"]
    PaperlessBilling: YesNo
    PaymentMethod: Literal["Electronic check", "Mailed check",
                           "Bank transfer (automatic)", "Credit card (automatic)"]
    MonthlyCharges: float = Field(ge=0, le=500)
    TotalCharges: float = Field(ge=0, le=100000)

    @model_validator(mode="after")
    def check_consistency(self):
        """Kombinasi yang mustahil di data latih ditolak agar prediksi tidak menyesatkan."""
        if self.PhoneService == "No" and self.MultipleLines != "No phone service":
            raise ValueError("Jika PhoneService = No, MultipleLines harus 'No phone service'.")
        if self.PhoneService == "Yes" and self.MultipleLines == "No phone service":
            raise ValueError("Jika PhoneService = Yes, MultipleLines tidak boleh 'No phone service'.")
        for f in INTERNET_DEPENDENT:
            v = getattr(self, f)
            if self.InternetService == "No" and v != "No internet service":
                raise ValueError(f"Jika InternetService = No, {f} harus 'No internet service'.")
            if self.InternetService != "No" and v == "No internet service":
                raise ValueError(f"{f} tidak boleh 'No internet service' jika pelanggan memakai internet.")
        return self


class Factor(BaseModel):
    feature: str
    value: str
    impact: float = Field(description="Kontribusi terhadap skor (log-odds). Positif = menaikkan risiko.")
    direction: Literal["naik", "turun"]


class PredictionOut(BaseModel):
    risk_score: float = Field(description="Skor risiko churn 0-1 (bukan probabilitas terkalibrasi).")
    risk_level: Literal["rendah", "sedang", "tinggi"]
    predicted_churn: bool = Field(description="True bila skor >= 0.5 (sama dengan model.predict).")
    factors: List[Factor]
