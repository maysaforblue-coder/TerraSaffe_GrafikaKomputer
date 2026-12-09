from logic.scoring import calculate_score

MITIGATION_NONE = "none"
MITIGATION_VEGETATION = "vegetation"
MITIGATION_DRAINAGE = "drainage"
MITIGATION_BOTH = "both"

MITIGATION_OPTIONS = [
    (MITIGATION_NONE, "Tanpa Mitigasi"),
    (MITIGATION_VEGETATION, "Penambahan Vegetasi"),
    (MITIGATION_DRAINAGE, "Pengelolaan Drainase"),
    (MITIGATION_BOTH, "Vegetasi & Drainase"),
]


def has_vegetation(mode: str) -> bool:
    return mode in (MITIGATION_VEGETATION, MITIGATION_BOTH)


def has_drainage(mode: str) -> bool:
    return mode in (MITIGATION_DRAINAGE, MITIGATION_BOTH)


def apply_mitigation(base_values: dict, base_score: float, mode: str) -> dict:
    """
    Menghitung nilai parameter dan skor mitigasi.
    Aturan utama: skor mitigasi selalu <= base_score (dan >= 1.00)
    karena mitigasi bersifat pencegahan.
    """
    baseline = max(1.0, float(base_score))
    adjusted_values = dict(base_values)
    veg_active = has_vegetation(mode)
    drain_active = has_drainage(mode)

    if mode == MITIGATION_NONE or (not veg_active and not drain_active):
        final_score = baseline
    else:
        candidate_score = baseline

        if veg_active:
            current_land = int(adjusted_values.get("penggunaan_lahan", 3))
            # Menyesuaikan tutupan lahan ke rentang 1-2
            target_land = min(current_land, 2) if current_land >= 1 else 1
            adjusted_values["penggunaan_lahan"] = target_land
            veg_score = float(calculate_score(adjusted_values))
            candidate_score = min(candidate_score, veg_score)

        if drain_active:
            rain_score = int(adjusted_values.get("curah_hujan", 3))
            # Efek preventif drainase: lebih terasa saat curah hujan tinggi, minimal tetap aman
            drain_reduction = 0.25 if rain_score >= 4 else (0.18 if rain_score == 3 else 0.10)
            candidate_score = min(candidate_score, candidate_score - drain_reduction)

        # Pastikan tidak lebih tinggi dari skor awal dan tidak kurang dari 1.00
        final_score = max(1.0, min(baseline, round(candidate_score, 2)))

    return {
        "mode": mode,
        "vegetasi_aktif": veg_active,
        "drainase_aktif": drain_active,
        "values": adjusted_values,
        "score": final_score,
        "delta": round(final_score - baseline, 2),
    }