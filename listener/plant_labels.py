"""Türkçe, sunum dostu metinler — teknik kod adlarından bağımsız."""

from __future__ import annotations

DECISION_TR = {
    "healthy": ("Sağlıklı", "ok", "Koşullar genel olarak uygun görünüyor."),
    "needs_water": ("Sulama gerekli", "warn", "Toprak sensörü kuruluğu gösteriyor."),
    "overwatered": ("Çok ıslak", "warn", "Toprak fazla nemli; sulamayı azaltın."),
    "temperature_stress": ("Sıcaklık stresi", "warn", "Ortam sıcaklığı bitki için uygun değil."),
    "low_humidity": ("Hava kuru", "warn", "Ortam nemi düşük."),
    "low_light": ("Işık az", "warn", "Ortam ışığı yetersiz olabilir."),
    "unknown": ("Belirsiz", "muted", "Sensör okunamadı veya veri eksik."),
    "offline": ("Bağlantı yok", "muted", "Cihaz sunucuya ulaşamadı."),
}

SOURCE_TR = {
    "edge": "Cihazda (Edge)",
    "cloud": "Bilgisayarda (Cloud)",
    "none": "—",
}

SCENARIO_TR = {
    1: "Wi-Fi sürekli açık · karar bilgisayarda",
    2: "Wi-Fi sürekli açık · karar cihazda",
    3: "Wi-Fi ara sıra açık · karar bilgisayarda",
    4: "Wi-Fi ara sıra açık · karar cihazda",
}


def soil_moisture_text(soil: float | None) -> dict:
    """Kapasitif toprak sensörü: yüksek ADC ≈ kuru, düşük ADC ≈ ıslak."""
    if soil is None:
        return {
            "level": "bilinmiyor",
            "percent_wet": None,
            "short": "Veri yok",
            "explain": "Toprak sensöründen henüz okuma gelmedi.",
        }

    # 4095 kuru, 1500 çok ıslak — sunum için yüzde (ıslaklık)
    wet = max(0.0, min(100.0, (4095.0 - soil) / (4095.0 - 1500.0) * 100.0))

    if soil >= 3500:
        level, short = "kuru", "Kuru — sulama düşünülebilir"
    elif soil <= 1500:
        level, short = "çok ıslak", "Çok ıslak"
    elif soil <= 2500:
        level, short = "nemli", "Nemli — genelde iyi"
    else:
        level, short = "orta", "Orta kuruluk"

    explain = (
        "Toprak sensörü dirençle çalışır: toprak ıslakken iletkenlik artar, "
        "okunan sayı düşer. Grafikte sayı yükseldikçe toprak kurur, "
        "düştükçe nem artar."
    )
    return {
        "level": level,
        "percent_wet": round(wet, 0),
        "short": short,
        "explain": explain,
        "raw": soil,
    }


def decision_display(label: str | None) -> dict:
    key = (label or "unknown").lower()
    title, tone, advice = DECISION_TR.get(key, DECISION_TR["unknown"])
    return {"key": key, "title": title, "tone": tone, "advice": advice}


def source_display(source: str | None) -> str:
    return SOURCE_TR.get((source or "").lower(), source or "—")


def scenario_display(scenario: int | None) -> str:
    if scenario is None:
        return "Belirtilmedi"
    return SCENARIO_TR.get(scenario, f"Senaryo {scenario}")


def build_insight(
    temp: float | None,
    humidity: float | None,
    light: float | None,
    soil: float | None,
    decision: str | None,
    decision_source: str | None,
    scenario: int | None,
) -> dict:
    soil_info = soil_moisture_text(soil)
    dec = decision_display(decision)
    return {
        "plant_status": dec["title"],
        "plant_advice": dec["advice"],
        "status_tone": dec["tone"],
        "decision_source_tr": source_display(decision_source),
        "scenario_tr": scenario_display(scenario),
        "soil": soil_info,
        "sensors": {
            "temp_c": temp,
            "humidity_pct": humidity,
            "light": light,
            "soil_raw": soil,
        },
    }
