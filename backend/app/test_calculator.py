import json
# Mengimport fungsi kalkulasi harga dari calculator.py
from calculator import calculate_price 

# Menyiapkan 3 skenario uji coba nyata di Jakarta
# Untuk memicu surge_factor / multiplier yang berbeda, kita sesuaikan jam & harinya
skenarios = [
    {
        "id": 1,
        "nama": "Skenario 1: Pagi Jam Sibuk Hujan / Macet",
        "jarak_km": 10.0,
        "hour": 7,              # Pukul 07:00 pagi (Jam sibuk kerja)
        "day_of_week": 0,       # Hari Senin (0 = Senin)
        "multiplier": 1.15       # Multiplier LightGBM kondisi hujan/macet
    },
    {
        "id": 2,
        "nama": "Skenario 2: Siang Reguler / Lancar",
        "jarak_km": 10.0,
        "hour": 12,             # Pukul 12:00 siang (Jam istirahat netral)
        "day_of_week": 2,       # Hari Rabu (2 = Rabu)
        "multiplier": 1.00       # Multiplier normal
    },
    {
        "id": 3,
        "nama": "Skenario 3: Larut Malam Sepi",
        "jarak_km": 15.0,
        "hour": 2,              # Pukul 02:00 dini hari
        "day_of_week": 3,       # Hari Kamis (3 = Kamis)
        "multiplier": 0.95       # Contoh multiplier malam sepi
    }
]

print("\n" + "="*80)
print("     MEMULAI SIMULASI KALIBRASI TARIF RIIL MULTI-SKENARIO (SUBBAB 4.5.4)")
print("="*80)

for sc in skenarios:
    print(f"\n[+] {sc['nama']}")
    print(f"    - Input Jarak       : {sc['jarak_km']} km")
    print(f"    - Input Waktu/Hari  : Jam {sc['hour']:02d}:00, Day-{sc['day_of_week']}")
    print(f"    - Input Multiplier  : {sc['multiplier']}x")
    
    # Memanggil modul calculator proyek kamu
    hasil = calculate_price(
        jarak_km=sc['jarak_km'],
        hour=sc['hour'],
        day_of_week=sc['day_of_week'],
        multiplier=sc['multiplier']
    )
    
    # Mencetak rincian formula matematika riil untuk transparansi pengujian
    print(f"    -------------------------------------------------------")
    print(f"    > Base Fare (Jarak x Rp4.750) : Rp {hasil['base_fare']:,.2f}")
    print(f"    > Multiplier LightGBM Model   : {hasil['multiplier']:.4f}x")
    print(f"    > Surge Factor (Matriks Parquet): {hasil['surge_factor']:.2f}x")
    print(f"    > FORMULA TARIF AKHIR         : Base Fare x Multiplier x Surge Factor")
    print(f"    > HASIL TARIF AKHIR           : Rp {hasil['harga_akhir']:,.2f}")
    print(f"    -------------------------------------------------------")

print("\n" + "="*80)
print("Simulasi selesai. Salin data rincian di atas ke Tabel Laporan Anda.")
print("="*80)
