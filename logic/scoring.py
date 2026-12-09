
from logic.parameters import PARAMETERS


def calculate_score(values):
    """
    Menghitung skor simulasi berdasarkan lima parameter lingkungan.
    Hasil perhitungan menggunakan bobot setiap parameter.
    """

    # Memastikan semua parameter tersedia
    for key in PARAMETERS:
        if key not in values:
            raise ValueError(f"Parameter {key} belum diisi.")

    total_score = 0

    # Menghitung skor berdasarkan bobot
    for key, data in PARAMETERS.items():

        score = values[key]

        # Memastikan nilai berupa angka
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValueError(f"Nilai {key} harus berupa angka.")

        # Memastikan skor antara 1 sampai 5
        if not 1 <= score <= 5:
            raise ValueError(f"Nilai {key} harus antara 1 sampai 5.")

        total_score += score * data["bobot"]

    return round(total_score, 2)


def classify_risk(score):
    """
    Mengubah skor simulasi menjadi kategori kerawanan.
    """

    if not 1 <= score <= 5:
        raise ValueError("Skor harus berada antara 1 sampai 5.")

    if score <= 2:
        return "Rendah"
    elif score <= 3:
        return "Sedang"
    elif score <= 4:
        return "Tinggi"
    else:
        return "Sangat Tinggi"

print("Tes klasifikasi:")
print("Skor 1.5:", classify_risk(1.5))
print("Skor 2.5:", classify_risk(2.5))
print("Skor 3.5:", classify_risk(3.5))
print("Skor 4.5:", classify_risk(4.5))