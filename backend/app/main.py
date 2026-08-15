from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .schemas import TripInput, SimpleTripInput, PriceResponse
from .ml_engine import predict_multiplier
from .calculator import calculate_price
from .feature_derivation import derive_features

app = FastAPI(
    title="Taxi Pricing API",
    description="API dynamic pricing ride-hailing Jakarta - LightGBM + kalibrasi tarif regulasi mobil Zona I.",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://dynamic-pricing-omega.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "API berjalan lancar!", "docs_url": "/docs"}


@app.post("/predict", response_model=PriceResponse)
def predict_price(trip_data: TripInput):
    """
    Endpoint internal/debug - nerima 18 fitur teknis mentah langsung.
    Dipakai buat cross-check model & formula terhadap hasil validasi Colab,
    BUKAN dipanggil frontend PWA.
    """
    try:
        input_dict = trip_data.model_dump()
        multiplier = predict_multiplier(input_dict)
        hasil = calculate_price(
            jarak_km=input_dict['jarak_km'],
            hour=input_dict['hour'],
            day_of_week=input_dict['day_of_week'],
            multiplier=multiplier
        )
        return hasil
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/estimate", response_model=PriceResponse)
def estimate_price(trip_data: SimpleTripInput):
    """
    Endpoint publik untuk frontend PWA.
    Nerima input sederhana (tanggal, jam, zona, jarak, kondisi lalu lintas),
    otomatis nurunin 17 fitur teknis lewat feature_derivation.py, lalu hitung
    harga lewat pipeline yang sama dengan /predict.
    """
    try:
        derived = derive_features(
            tanggal=trip_data.tanggal,
            jam=trip_data.jam,
            zona_asal=trip_data.zona_asal,
            zona_tujuan=trip_data.zona_tujuan,
            jarak_km=trip_data.jarak_km,
            kondisi_lalu_lintas=trip_data.kondisi_lalu_lintas,
        )
        multiplier = predict_multiplier(derived)
        hasil = calculate_price(
            jarak_km=derived['jarak_km'],
            hour=derived['hour'],
            day_of_week=derived['day_of_week'],
            multiplier=multiplier
        )
        return hasil
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))