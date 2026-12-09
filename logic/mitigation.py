from logic.scoring import calculate_score, classify_risk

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
    baseline = max(1.0, float(base_score))
    adjusted_values = dict(base_values)
    veg_active = has_vegetation(mode)
    drain_active = has_drainage(mode)

    if mode == MITIGATION_NONE or (not veg_active and not drain_active):
        final_score = baseline
    else:
        candidate_score = baseline

        if veg_active:
            current_land = int(round(float(adjusted_values.get("penggunaan_lahan", 3))))
            # Menyesuaikan tutupan lahan ke rentang vegetasi yang lebih baik (1-2)
            target_land = min(current_land, 2) if current_land >= 1 else 1
            adjusted_values["penggunaan_lahan"] = target_land
            veg_score = float(calculate_score(adjusted_values))
            candidate_score = min(candidate_score, veg_score)

        if drain_active:
            rain_score = float(adjusted_values.get("curah_hujan", 3))
            # Drainase mengurangi aliran permukaan/tekanan air lereng secara preventif
            if rain_score >= 4.0:
                drain_reduction = 0.35
            elif rain_score >= 3.0:
                drain_reduction = 0.22
            else:
                drain_reduction = 0.12
            candidate_score = min(candidate_score, candidate_score - drain_reduction)

        final_score = max(1.0, min(baseline, round(candidate_score, 2)))

    risk_category = classify_risk(final_score)
    landslide_active = risk_category == "Sangat Tinggi"

    return {
        "mode": mode,
        "vegetasi_aktif": veg_active,
        "drainase_aktif": drain_active,
        "values": adjusted_values,
        "score": final_score,
        "delta": round(final_score - baseline, 2),
        "risk_category": risk_category,
        "landslide_active": landslide_active,
    }