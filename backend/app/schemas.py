from pydantic import BaseModel, Field, field_validator
from datetime import date

class TripInput(BaseModel):
    """
    Schema 18 fitur mentah - untuk endpoint internal/debug (/predict).
    Dipakai buat tes model secara terisolasi, bukan dipanggil frontend.
    """
    jarak_km: float = Field(..., gt=0)
    hour: int = Field(..., ge=0, le=23)
    day_of_week: int = Field(..., ge=0, le=6, description="0=Senin, 6=Minggu")
    month: int = Field(..., ge=1, le=12)
    is_weekend: int = Field(..., ge=0, le=1)
    is_rush_hour: int = Field(..., ge=0, le=1)
    is_night: int = Field(..., ge=0, le=1)
    is_special_event: int = Field(..., ge=0, le=1)
    trip_time_min: float = Field(..., gt=0)
    temp_min_c: float
    temp_max_c: float
    temp_avg_c: float
    humidity_avg_pct: float
    precipitation_mm: float
    windspeed_avg_ms: float
    jakarta_cluster_pu: int = Field(..., ge=0, le=2)
    jakarta_cluster_do: int = Field(..., ge=0, le=2)
    is_cross_zone: int = Field(..., ge=0, le=1)

    class Config:
        json_schema_extra = {
            "example": {
                "jarak_km": 5.5, "hour": 17, "day_of_week": 4, "month": 8,
                "is_weekend": 0, "is_rush_hour": 1, "is_night": 0, "is_special_event": 0,
                "trip_time_min": 15.0, "temp_min_c": 26.0, "temp_max_c": 33.0,
                "temp_avg_c": 29.5, "humidity_avg_pct": 75.0, "precipitation_mm": 0.0,
                "windspeed_avg_ms": 2.5, "jakarta_cluster_pu": 1, "jakarta_cluster_do": 2,
                "is_cross_zone": 1
            }
        }


class SimpleTripInput(BaseModel):
    """
    Schema input sederhana dari frontend PWA - endpoint publik (/estimate).
    """
    tanggal: date = Field(..., description="Tanggal simulasi trip (dibatasi tahun 2025)")
    jam: int = Field(..., ge=0, le=23)
    zona_asal: int = Field(..., ge=0, le=2, description="0=Utara/Pusat, 1=Barat, 2=Selatan")
    zona_tujuan: int = Field(..., ge=0, le=2, description="0=Utara/Pusat, 1=Barat, 2=Selatan")
    jarak_km: float = Field(..., gt=0)
    kondisi_lalu_lintas: str = Field(..., description="'macet', 'sedang', atau 'lancar'")

    @field_validator("tanggal")
    @classmethod
    def tanggal_harus_2025(cls, v: date) -> date:
        if v.year != 2025:
            raise ValueError("Tanggal harus dalam tahun 2025 (cakupan data training model)")
        return v

    @field_validator("kondisi_lalu_lintas")
    @classmethod
    def validasi_kondisi(cls, v: str) -> str:
        v = v.lower()
        if v not in ("macet", "sedang", "lancar"):
            raise ValueError("kondisi_lalu_lintas harus 'macet', 'sedang', atau 'lancar'")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "tanggal": "2025-08-15", "jam": 17, "zona_asal": 0,
                "zona_tujuan": 2, "jarak_km": 5.5, "kondisi_lalu_lintas": "macet"
            }
        }


class PriceResponse(BaseModel):
    harga_akhir: float
    base_fare: float
    multiplier: float
    surge_factor: float