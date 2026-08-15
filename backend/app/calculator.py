import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")

MATRIX_PATH = os.path.join(ARTIFACTS_DIR, "demand_matrix_train_weatherfix_v2.parquet")

print("[INFO] Loading Demand Matrix...")
try:
    demand_matrix = pd.read_parquet(MATRIX_PATH)
except Exception as e:
    print(f"[WARNING] Gagal load parquet. Error: {e}")
    demand_matrix = pd.DataFrame()

def calculate_price(jarak_km: float, hour: int, day_of_week: int, multiplier: float) -> dict:
    # Base Fare regulasi mobil Zona I (Permenhub 118/2018): Rp4.750/km, tanpa minimum
    base_fare = jarak_km * 4750

    surge_factor = 1.0
    if not demand_matrix.empty:
        row = demand_matrix[
            (demand_matrix['hour'] == hour) &
            (demand_matrix['day_of_week'] == day_of_week)
        ]
        if not row.empty:
            surge_factor = float(row.iloc[0]['surge_factor'])

    harga_akhir = base_fare * multiplier * surge_factor

    return {
        "harga_akhir": round(harga_akhir, 2),
        "base_fare": round(base_fare, 2),
        "multiplier": round(multiplier, 4),
        "surge_factor": round(surge_factor, 2)
    }