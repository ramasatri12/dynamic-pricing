import json
from datetime import datetime
# Mengimport fungsi dari file feature_derivation.py
from feature_derivation import derive_features 

# 6 Masukan dari penguji
sample_input = {
    "tanggal": "2025-10-15",
    "jam": 17,
    "jarak_km": 12.5,
    "kondisi_lalin": "sedang",
    "cluster_pu": 2,
    "cluster_do": 0
}

print("=== MEMULAI PENGUJIAN DERIVASI FITUR ===")
print(f"Input Penguji (6 Fitur): {json.dumps(sample_input, indent=2)}\n")

try:
    # 1. Konversi string tanggal "2024-10-15" menjadi objek date Python
    tanggal_obj = datetime.strptime(sample_input["tanggal"], "%Y-%m-%d").date()
    
    # 2. Pecah input dictionary ke dalam parameter fungsi yang sesuai
    fitur_18 = derive_features(
        tanggal=tanggal_obj,
        jam=sample_input["jam"],
        zona_asal=sample_input["cluster_pu"],
        zona_tujuan=sample_input["cluster_do"],
        jarak_km=sample_input["jarak_km"],
        kondisi_lalu_lintas=sample_input["kondisi_lalin"]
    )
    
    # 3. Cetak hasil untuk kebutuhan Tabel Matriks Transformasi Fitur
    print("=== HASIL TRANSFORMASI (18 FITUR NUMERIK) ===")
    print(f"Total Fitur Dihasilkan: {len(fitur_18)}")
    print(json.dumps(fitur_18, indent=2))
        
except Exception as e:
    print(f"Terjadi error saat derivasi: {e}")
