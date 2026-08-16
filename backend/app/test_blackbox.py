import sys
import os
import json

# Taktik bypass relative import: Daftarkan folder backend ke sistem path Python
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Import skema input pydantic langsung dari file proyek Anda
from app.schemas import SimpleTripInput
from pydantic import ValidationError

# Daftar 6 Test Case (TC) murni menggunakan tipe data primitif (string/int)
# Sama persis seperti data JSON yang dikirimkan oleh pengguna/frontend lewat HTTP POST
test_cases = [
    {
        "id": "TC-01",
        "deskripsi": "Kirim Data Normal (Valid)",
        "ekspektasi": "VALID (200 OK)",
        "payload": {
            "tanggal": "2025-10-15",
            "jam": 17,
            "jarak_km": 12.5,
            "kondisi_lalu_lintas": "sedang",
            "zona_asal": 2,
            "zona_tujuan": 0
        }
    },
    {
        "id": "TC-02",
        "deskripsi": "Anomali Jarak Negatif (-5.0 km)",
        "ekspektasi": "INVALID (422 Unprocessable)",
        "payload": {
            "tanggal": "2026-10-15",
            "jam": 17,
            "jarak_km": -5.0,
            "kondisi_lalu_lintas": "sedang",
            "zona_asal": 2,
            "zona_tujuan": 0
        }
    },
    {
        "id": "TC-03",
        "deskripsi": "Anomali Waktu/Jam di Luar Batas (Jam 25)",
        "ekspektasi": "INVALID (422 Unprocessable)",
        "payload": {
            "tanggal": "2026-10-15",
            "jam": 25,
            "jarak_km": 12.5,
            "kondisi_lalu_lintas": "sedang",
            "zona_asal": 2,
            "zona_tujuan": 0
        }
    },
    {
        "id": "TC-04",
        "deskripsi": "Anomali Format Tanggal Salah (Bukan YYYY-MM-DD)",
        "ekspektasi": "INVALID (422 Unprocessable)",
        "payload": {
            "tanggal": "15-10-2026",
            "jam": 17,
            "jarak_km": 12.5,
            "kondisi_lalu_lintas": "sedang",
            "zona_asal": 2,
            "zona_tujuan": 0
        }
    },
    {
        "id": "TC-05",
        "deskripsi": "Anomali Kondisi Lalu Lintas Tidak Valid (Kategori Ngawur)",
        "ekspektasi": "INVALID (422 Unprocessable)",
        "payload": {
            "tanggal": "2026-10-15",
            "jam": 17,
            "jarak_km": 12.5,
            "kondisi_lalu_lintas": "super_macet_parah",
            "zona_asal": 2,
            "zona_tujuan": 0
        }
    },
    {
        "id": "TC-06",
        "deskripsi": "Anomali Tipe Data Zona Asal (Mengirim String)",
        "ekspektasi": "INVALID (422 Unprocessable)",
        "payload": {
            "tanggal": "2026-10-15",
            "jam": 17,
            "jarak_km": 12.5,
            "kondisi_lalu_lintas": "sedang",
            "zona_asal": "ZONA_X",
            "zona_tujuan": 0
        }
    }
]

print("\n" + "="*80)
print("          MEMULAI PENGUJIAN BLACK-BOX VALIDASI API (SUBBAB 4.6.2)")
print("="*80)

lolos_semua = True

for tc in test_cases:
    print(f"\n[{tc['id']}] {tc['deskripsi']}")
    try:
        # Menggunakan model_validate untuk memproses dictionary data primitif secara penuh 
        # mirip seperti saat FastAPI menerima string JSON dari jaringan
        SimpleTripInput.model_validate(tc['payload'])
        
        status_aktual = "VALID (200 OK)"
        status_uji = "PASSED (SUKSES)" if tc['ekspektasi'] == "VALID (200 OK)" else "FAILED (GAGAL)"
        
    except ValidationError:
        status_aktual = "INVALID (422 Unprocessable)"
        status_uji = "PASSED (SUKSES)" if tc['ekspektasi'] == "INVALID (422 Unprocessable)" else "FAILED (GAGAL)"
        
    if status_uji == "FAILED (GAGAL)":
        lolos_semua = False
        
    print(f"    - Ekspektasi Lapisan API : {tc['ekspektasi']}")
    print(f"    - Respon Aktual Validasi : {status_aktual}")
    print(f"    - Status Verifikasi Blok : {status_uji}")

print("\n" + "="*80)
print(f"KESIMPULAN: {'SEMUA TEST CASE LOLOS VERIFIKASI SEKURITAS' if lolos_semua else 'ADA TEST CASE YANG GAGAL'}")
print("="*80)
