import lightgbm as lgb
import pandas as pd
import json
import os

# Setup Path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")

MODEL_PATH = os.path.join(ARTIFACTS_DIR, "lgbm_final_18fitur_split7030_weatherfix_v2.txt")
FEATURES_PATH = os.path.join(ARTIFACTS_DIR, "features_final_18fitur.json")

print("[INFO] Loading LightGBM Model...")
model = lgb.Booster(model_file=MODEL_PATH)

with open(FEATURES_PATH, 'r') as f:
    expected_features = json.load(f)

# ---------------------------------------------------------
# KONDISI REFERENSI NETRAL (BASELINE)
# HARUS SAMA PERSIS dengan kalibrasi yang divalidasi di Colab.
# ---------------------------------------------------------
BASELINE = {
    'hour': 12,
    'day_of_week': 2,
    'is_weekend': 0,
    'is_rush_hour': 0,
    'is_night': 0,
    'is_special_event': 0,
    'temp_min_c': 24,
    'temp_max_c': 32,
    'temp_avg_c': 28,
    'humidity_avg_pct': 70,
    'precipitation_mm': 0,
    'windspeed_avg_ms': 2,
}

def predict_multiplier(input_data: dict) -> float:
    """
    Multiplier = prediksi kondisi AKTUAL / prediksi kondisi BASELINE (netral).
    Kondisi spasial & karakteristik trip (trip_miles, trip_time_min, month,
    jakarta_cluster_pu/do, is_cross_zone) TETAP aktual di kedua prediksi —
    yang dinetralkan cuma variabel temporal & cuaca.
    """
    input_data = input_data.copy()
    
    # Translasi KM ke Miles sesuai kebutuhan model
    input_data['trip_miles'] = input_data['jarak_km'] / 1.60934

    # 1. Baris kondisi AKTUAL (sesuai input dari UX yang diterjemahkan)
    row_actual = pd.DataFrame([input_data])[expected_features]

    # 2. Baris kondisi BASELINE (sama persis, tapi 12 kolom waktu/cuaca dinetralkan)
    row_baseline = row_actual.copy()
    for col, val in BASELINE.items():
        row_baseline[col] = val

    # 3. Model memprediksi kedua skenario (output berupa harga mentah USD)
    pred_actual = model.predict(row_actual)[0]
    pred_baseline = model.predict(row_baseline)[0]

    # 4. Return rasio (multiplier)
    return float(pred_actual / pred_baseline)