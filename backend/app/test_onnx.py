import time
import json
# Mengimport fungsi yang benar dari ml_engine.py
from ml_engine import predict_multiplier 

# Vektor 18 fitur hasil keluaran Langkah 2 sebelumnya
fitur_18 = {
    "jarak_km": 12.5,
    "hour": 17,
    "day_of_week": 1,
    "month": 10,
    "is_weekend": 0,
    "is_rush_hour": 1,
    "is_night": 0,
    "is_special_event": 0,
    "trip_time_min": 24.45,
    "temp_min_c": 25.79,
    "temp_max_c": 33.87,
    "temp_avg_c": 29.26,
    "humidity_avg_pct": 73.15,
    "precipitation_mm": 7.26,
    "windspeed_avg_ms": 1.64,
    "jakarta_cluster_pu": 2,
    "jakarta_cluster_do": 0,
    "is_cross_zone": 1
}

print("\n=== MEMULAI PENGUJIAN DUAL-INFERENCE & LATENSI ONNX ===")

# Menjalankan pengujian berulang (10 kali loop) untuk mendapatkan rata-rata latensi
JUMLAH_PENGUJIAN = 10
total_latency = 0.0

# Variabel penampung hasil inferensi terakhir
multiplier_final, skor_aktual, skor_baseline = 0.0, 0.0, 0.0

for i in range(1, JUMLAH_PENGUJIAN + 1):
    start_time = time.time()
    
    # Memanggil fungsi mesin ML ONNX yang sudah disesuaikan namanya
    multiplier, aktual, baseline = predict_multiplier(fitur_18)
    
    latency_ms = (time.time() - start_time) * 1000
    total_latency += latency_ms
    
    if i == JUMLAH_PENGUJIAN:
        multiplier_final, skor_aktual, skor_baseline = multiplier, aktual, baseline
        
    print(f"Iterasi #{i:02d} -> Latensi: {latency_ms:.2f} ms")

rata_rata_latensi = total_latency / JUMLAH_PENGUJIAN

print("\n=== HASIL EVALUASI DUAL-INFERENCE ===")
print(f"Skor Prediksi Aktual  : {skor_aktual:.4f}")
print(f"Skor Prediksi Baseline: {skor_baseline:.4f}")
print(f"Multiplier Akhir      : {multiplier_final:.2f}x")
print(f"Rata-rata Latensi ({JUMLAH_PENGUJIAN}x Run): {rata_rata_latensi:.2f} ms")
