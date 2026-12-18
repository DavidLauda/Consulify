"""Data simulasi yang disengaja; sama sekali tidak mendeteksi kondisi foto."""
SCENARIOS = {
    "Jerawat ringan": {"count": 12, "level": 1, "area_pct": 0.3},
    "Jerawat sedang": {"count": 32, "level": 2, "area_pct": 0.4},
    "Jerawat level tinggi": {"count": 62, "level": 3, "area_pct": 0.5},
    "Flek di atas ambang": {"count": 3, "level": 0, "area_pct": 2.5},
    "Flek belum dianalisis": {"count": 12, "level": 1, "area_pct": None},
    "Model opsional belum tersedia": {"count": 12, "level": 1, "area_pct": None, "skin_type": None},
}


def analyze(image, scenario="Jerawat sedang"):
    if scenario not in SCENARIOS:
        raise ValueError("Skenario simulasi tidak dikenal.")
    sample = SCENARIOS[scenario]
    return {
        "mode": "simulation", "quality": {"passed": True, "face_found": None},
        "skin_type": {"label": sample.get("skin_type", "oily"),
                      "confidence": None if sample.get("skin_type", "oily") is None else 0.55},
        "acne": {"count": sample["count"], "level": sample["level"]},
        "pigmentation": {"area_pct": sample["area_pct"]},
        "notes": ["Angka tetap berdasarkan skenario uji; tidak dihitung dari foto.",
                  "Tidak ada deteksi wajah pada MVP."],
    }
