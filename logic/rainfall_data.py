import csv
from pathlib import Path


DATASET_PATH = (
    Path(__file__).resolve().parent.parent
    / "dataset"
    / "curah_hujan.csv"
)


def load_rainfall_data():
    """Membaca dataset curah hujan dari file CSV."""
    with open(DATASET_PATH, "r", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        return list(reader)


def get_silo_rainfall_average(records):
    """
    Menghitung rata-rata curah hujan tahunan
    dari stasiun Silo selama tahun yang tersedia.
    """

    silo_records = [
        item for item in records
        if item["kecamatan"].strip().lower() == "silo"
        and item["stasiun"].strip().lower() == "silo"
    ]

    if not silo_records:
        raise ValueError("Data curah hujan stasiun Silo tidak ditemukan.")

    # Memastikan tidak ada tahun yang tercatat dua kali
    years = [item["tahun"] for item in silo_records]

    if len(years) != len(set(years)):
        raise ValueError("Terdapat data tahun yang duplikat.")

    total = sum(
        float(item["total_curah_hujan"])
        for item in silo_records
    )

    average = total / len(silo_records)

    return round(average, 2), sorted(years)


def get_rainfall_score(total):
    """
    Mengubah rata-rata curah hujan menjadi skor 1 sampai 5.
    """

    if total < 1000:
        return 1
    elif total < 2000:
        return 2
    elif total < 2500:
        return 3
    elif total < 3000:
        return 4
    else:
        return 5
