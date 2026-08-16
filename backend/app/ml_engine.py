import os
import json
import numpy as np
import pandas as pd
import onnxruntime as ort

# Setup Path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")

MODEL_PATH = os.path.join(ARTIFACTS_DIR, "model_final.onnx")
FEATURES_PATH = os.path.join(ARTIFACTS_DIR, "features_final_18fitur.json")

print("[INFO] Loading ONNX Model...")
session = ort.InferenceSession(MODEL_PATH)
input_name = session.get_inputs()[0].name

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

def _run_onnx_predict(df_features: pd.DataFrame) -> float:
    # Konversi DataFrame ke numpy array float32 untuk input ONNX
    data = df_features.to_numpy(dtype=np.float32)
    preds = session.run(None, {input_name: data})
    return float(preds[0][0])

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

    # 3. Model memprediksi kedua skenario via ONNX runtime
    pred_actual = _run_onnx_predict(row_actual)
    pred_baseline = _run_onnx_predict(row_baseline)

    # 4. Return rasio (multiplier)
    multiplier = float(pred_actual / pred_baseline)

    return multiplier, pred_actual, pred_baseline