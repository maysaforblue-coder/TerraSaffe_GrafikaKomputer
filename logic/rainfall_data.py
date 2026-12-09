
import csv
from pathlib import Path


DATASET_PATH = (
    Path(__file__).resolve().parent.parent
    / "dataset"
    / "curah_hujan.csv"
)


def load_rainfall_data():
    with open(DATASET_PATH, "r", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        print("Kolom CSV:", reader.fieldnames)

        return list(reader)


def get_rainfall_score(total):
    """Mengubah total curah hujan menjadi skor klasifikasi."""
    if total < 1000:
        return 1
    elif total < 2000:
        return 2
    elif total < 2500:
        return 3
    elif total < 3000:
        return 4
    elif total > 3000:
        return 5
    else:
        raise ValueError(
            "Curah hujan tepat 3000 mm belum memiliki klasifikasi."
        )
