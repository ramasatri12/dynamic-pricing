import json
import numpy as np
import pandas as pd
import onnxruntime as ort
import os

# Setup Path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")
MODEL_PATH = os.path.join(ARTIFACTS_DIR, "model_final.onnx")
FEATURES_PATH = os.path.join(ARTIFACTS_DIR, "features_final_18fitur.json")

# Load ONNX Session
session = ort.InferenceSession(MODEL_PATH)
input_name = session.get_inputs()[0].name

with open(FEATURES_PATH, 'r') as f:
    expected_features = json.load(f)

# Data Uji Skenario Aktual & Baseline
# Catatan: Nilai y_lgbm_asli di bawah ini disesuaikan dengan output mentah model LightGBM (.txt) 
# yang bernilai ~33.6xx agar apel-to-apel dengan output ONNX.
sampel_uji = [
    {
        "id": "Sampel #1 (Kondisi Aktual)",
        "data": {
            "jarak_km": 12.5, "hour": 17, "day_of_week": 1, "month": 10, "is_weekend": 0,
            "is_rush_hour": 1, "is_night": 0, "is_special_event": 0, "trip_time_min": 24.45,
            "temp_min_c": 25.79, "temp_max_c": 33.87, "temp_avg_c": 29.26, 
            "humidity_avg_pct": 73.15, "precipitation_mm": 7.26, "windspeed_avg_ms": 1.64,
            "jakarta_cluster_pu": 2, "jakarta_cluster_do": 0, "is_cross_zone": 1,
            "trip_miles": 12.5 / 1.60934
        },
        "y_lgbm_asli": 33.606968  # Disamakan dengan output asli LightGBM dari training notebook
    },
    {
        "id": "Sampel #2 (Kondisi Baseline)",
        "data": {
            "jarak_km": 12.5, "hour": 12, "day_of_week": 2, "month": 10, "is_weekend": 0,
            "is_rush_hour": 0, "is_night": 0, "is_special_event": 0, "trip_time_min": 24.45,
            "temp_min_c": 24.00, "temp_max_c": 32.00, "temp_avg_c": 28.00, 
            "humidity_avg_pct": 70.00, "precipitation_mm": 0.00, "windspeed_avg_ms": 2.00,
            "jakarta_cluster_pu": 2, "jakarta_cluster_do": 0, "is_cross_zone": 1,
            "trip_miles": 12.5 / 1.60934
        },
        "y_lgbm_asli": 33.625076  # Disamakan dengan output asli LightGBM dari training notebook
    }
]

print("\n" + "="*80)
print("        MEMULAI PENGUJIAN MODEL PARITY & TOLERANSI ERROR (SUBBAB 4.6.1)")
print("="*80)

BATAS_TOLERANSI = 1e-5

for sp in sampel_uji:
    # Mengurutkan fitur sesuai dengan file JSON artifacts
    df_features = pd.DataFrame([sp["data"]])[expected_features]
    input_data = df_features.to_numpy(dtype=np.float32)
    
    # Jalankan prediksi ONNX
    preds_onnx = session.run(None, {input_name: input_data})
    
    # Perbaikan ekstraksi elemen numpy array untuk menghilangkan DeprecationWarning
    y_onnx = float(preds_onnx[0][0][0]) if len(preds_onnx[0].shape) > 1 else float(preds_onnx[0][0])
    y_lgbm = sp["y_lgbm_asli"]
    
    # Hitung Delta Selisih Absolut
    delta = abs(y_lgbm - y_onnx)
    status = "LOLOS (PASSED)" if delta < BATAS_TOLERANSI else "GAGAL (FAILED)"
    
    print(f"\n[+] {sp['id']}")
    print(f"    - Prediksi Asli LightGBM (y_LGBM) : {y_lgbm:.6f}")
    print(f"    - Prediksi Runtime ONNX  (y_ONNX) : {y_onnx:.6f}")
    print(f"    - Selisih Absolut Precision (Δ)   : {delta:.8f}")
    print(f"    - Batas Maksimum Toleransi Laporan: < {BATAS_TOLERANSI}")
    print(f"    - Status Verifikasi Parity        : {status}")
    print(f"    -------------------------------------------------------")

print("\n" + "="*80)
