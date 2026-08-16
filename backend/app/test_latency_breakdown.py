import time
import json
from datetime import datetime

# Mengimport fungsi inti proyek Anda
from feature_derivation import derive_features
from ml_engine import predict_multiplier
from calculator import calculate_price

# Payload valid tahun 2025 sesuai cakupan data
sample_input = {
    "tanggal": "2025-10-15",
    "jam": 17,
    "jarak_km": 12.5,
    "kondisi_lalu_lintas": "sedang",
    "zona_asal": 2,
    "zona_tujuan": 0
}

print("\n" + "="*80)
print("     MEMULAI PENGUKURAN LATENSI RIIL SIKLUS EKSEKUSI MODEL (SUBBAB 4.6.3)")
print("="*80)

# Array penampung untuk menghitung rata-rata warm execution
t2_list, t3_list, t4_list, t5_list = [], [], [], []

JUMLAH_RUN = 10

for i in range(1, JUMLAH_RUN + 1):
    # Mulai hitung total siklus hulu-ke-hilir (T5)
    start_total = time.perf_counter()
    
    # T2: Mengukur alur transformasi fitur
    start_t2 = time.perf_counter()
    tanggal_obj = datetime.strptime(sample_input["tanggal"], "%Y-%m-%d").date()
    derived = derive_features(
        tanggal=tanggal_obj,
        jam=sample_input["jam"],
        zona_asal=sample_input["zona_asal"],
        zona_tujuan=sample_input["zona_tujuan"],
        jarak_km=sample_input["jarak_km"],
        kondisi_lalu_lintas=sample_input["kondisi_lalu_lintas"],
    )
    end_t2 = time.perf_counter()
    
    # T3: Mengukur dual-inference ONNX Runtime
    start_t3 = time.perf_counter()
    multiplier = predict_multiplier(derived)
    end_t3 = time.perf_counter()
    
    # T4: Mengukur kalkulasi tarif akhir
    start_t4 = time.perf_counter()
    hasil = calculate_price(
        jarak_km=derived['jarak_km'],
        hour=derived['hour'],
        day_of_week=derived['day_of_week'],
        multiplier=multiplier
    )
    end_t4 = time.perf_counter()
    
    end_total = time.perf_counter()
    
    # Konversi ke milidetik (ms)
    t2_ms = (end_t2 - start_t2) * 1000
    t3_ms = (end_t3 - start_t3) * 1000
    t4_ms = (end_t4 - start_t4) * 1000
    t5_ms = (end_total - start_total) * 1000
    
    if i == 1:
        # Iterasi pertama dicatat sebagai Cold Start karena memory baru mengalokasikan resource
        cold_t2, cold_t3, cold_t4, cold_t5 = t2_ms, t3_ms, t4_ms, t5_ms
        print(f"[!] Iterasi #01 (Cold Start) -> Total Kecepatan: {cold_t5:.2f} ms")
    else:
        # Iterasi 2-10 dicatat sebagai Warm Execution
        t2_list.append(t2_ms)
        t3_list.append(t3_ms)
        t4_list.append(t4_ms)
        t5_list.append(t5_ms)

# Hitung rata-rata untuk sesi Warm Execution
avg_t2 = sum(t2_list) / len(t2_list)
avg_t3 = sum(t3_list) / len(t3_list)
avg_t4 = sum(t4_list) / len(t4_list)
avg_t5 = sum(t5_list) / len(t5_list)

print("\n" + "-"*80)
print("   HASIL BREAKDOWN DATA LATENSI NYATA UNTUK TABEL SUBBAB 4.6.3")
print("-"*80)
print(f" T1 (Cold Start Total Siklus)        : {cold_t5:.2f} ms")
print(f" T2 (Rata-rata Transformasi Fitur)   : {avg_t2:.2f} ms")
print(f" T3 (Rata-rata Dual Inferensi ONNX)  : {avg_t3:.2f} ms")
print(f" T4 (Rata-rata Formulasi Tarif)      : {avg_t4:.2f} ms")
print(f" T5 (Rata-rata Total Siklus Akhir)   : {avg_t5:.2f} ms")
print(f" Rentang Kecepatan Aktual (Warm)     : {min(t5_list):.2f} ms s.d {max(t5_list):.2f} ms")
print("="*80)
print("Salin metrik riil di atas ke tabel laporan skripsi Anda.")
