from datetime import date


MONTHLY_WEATHER = {
    1:  {"temp_min_c": 25.04, "temp_max_c": 31.53, "temp_avg_c": 27.79, "humidity_avg_pct": 81.07, "precipitation_mm": 14.52, "windspeed_avg_ms": 1.50},
    2:  {"temp_min_c": 25.21, "temp_max_c": 31.44, "temp_avg_c": 27.92, "humidity_avg_pct": 81.82, "precipitation_mm": 10.71, "windspeed_avg_ms": 1.78},
    3:  {"temp_min_c": 25.50, "temp_max_c": 32.44, "temp_avg_c": 28.52, "humidity_avg_pct": 79.12, "precipitation_mm": 4.68,  "windspeed_avg_ms": 2.08},
    4:  {"temp_min_c": 25.56, "temp_max_c": 32.64, "temp_avg_c": 28.55, "humidity_avg_pct": 79.28, "precipitation_mm": 8.59,  "windspeed_avg_ms": 1.43},
    5:  {"temp_min_c": 25.73, "temp_max_c": 32.97, "temp_avg_c": 28.73, "humidity_avg_pct": 80.76, "precipitation_mm": 10.04, "windspeed_avg_ms": 1.39},
    6:  {"temp_min_c": 25.56, "temp_max_c": 32.42, "temp_avg_c": 28.39, "humidity_avg_pct": 79.74, "precipitation_mm": 4.36,  "windspeed_avg_ms": 1.56},
    7:  {"temp_min_c": 25.18, "temp_max_c": 32.94, "temp_avg_c": 28.48, "humidity_avg_pct": 75.79, "precipitation_mm": 9.17,  "windspeed_avg_ms": 1.53},
    8:  {"temp_min_c": 25.01, "temp_max_c": 32.61, "temp_avg_c": 28.17, "humidity_avg_pct": 76.89, "precipitation_mm": 6.04,  "windspeed_avg_ms": 1.61},
    9:  {"temp_min_c": 25.66, "temp_max_c": 33.01, "temp_avg_c": 28.71, "humidity_avg_pct": 73.47, "precipitation_mm": 8.02,  "windspeed_avg_ms": 1.69},
    10: {"temp_min_c": 25.79, "temp_max_c": 33.87, "temp_avg_c": 29.26, "humidity_avg_pct": 73.15, "precipitation_mm": 7.26,  "windspeed_avg_ms": 1.64},
    11: {"temp_min_c": 25.36, "temp_max_c": 33.05, "temp_avg_c": 28.70, "humidity_avg_pct": 73.29, "precipitation_mm": 7.95,  "windspeed_avg_ms": 2.38},
    12: {"temp_min_c": 25.05, "temp_max_c": 32.05, "temp_avg_c": 28.03, "humidity_avg_pct": 78.23, "precipitation_mm": 10.72, "windspeed_avg_ms": 2.25},
}

TRAFFIC_SPEED_KMH = {
    "macet":  10.26,
    "sedang": 30.68,
    "lancar": 49.13,
}

RUSH_HOUR_RANGES = [(6, 8), (16, 18)]
NIGHT_HOURS = {0, 1, 2, 3, 4, 22, 23}

SPECIAL_EVENTS_2025 = [
    # Ramadan 2025: 1 Mar - 29 Mar (perkiraan, BIMAS Islam)
    (date(2025, 3, 1),  date(2025, 3, 29),  'ramadan'),
    # Lebaran window: H-3 s/d H+7
    (date(2025, 3, 28), date(2025, 4, 7),   'lebaran'),
    # Nataru: 24 Des - 31 Des 2025
    (date(2025, 12, 24), date(2025, 12, 31), 'nataru'),
    # HUT RI window: 15-17 Agustus
    (date(2025, 8, 15), date(2025, 8, 17),  'hut_ri'),
]

def get_is_special_event(tanggal: date) -> int:
    return int(any(start <= tanggal <= end for start, end, _label in SPECIAL_EVENTS_2025))



def is_rush_hour(hour: int) -> int:
    return int(any(start <= hour <= end for start, end in RUSH_HOUR_RANGES))


def is_night(hour: int) -> int:
    return int(hour in NIGHT_HOURS)


def derive_features(tanggal: date, jam: int, zona_asal: int, zona_tujuan: int,
                     jarak_km: float, kondisi_lalu_lintas: str) -> dict:
    month = tanggal.month
    day_of_week = tanggal.weekday()
    is_weekend = int(day_of_week in (5, 6))

    kecepatan_kmh = TRAFFIC_SPEED_KMH[kondisi_lalu_lintas]
    trip_time_min = (jarak_km / kecepatan_kmh) * 60

    weather = MONTHLY_WEATHER[month]

    return {
        "jarak_km": jarak_km,
        "hour": jam,
        "day_of_week": day_of_week,
        "month": month,
        "is_weekend": is_weekend,
        "is_rush_hour": is_rush_hour(jam),
        "is_night": is_night(jam),
        "is_special_event": get_is_special_event(tanggal),
        "trip_time_min": round(trip_time_min, 2),
        "temp_min_c": weather["temp_min_c"],
        "temp_max_c": weather["temp_max_c"],
        "temp_avg_c": weather["temp_avg_c"],
        "humidity_avg_pct": weather["humidity_avg_pct"],
        "precipitation_mm": weather["precipitation_mm"],
        "windspeed_avg_ms": weather["windspeed_avg_ms"],
        "jakarta_cluster_pu": zona_asal,
        "jakarta_cluster_do": zona_tujuan,
        "is_cross_zone": int(zona_asal != zona_tujuan),
    }