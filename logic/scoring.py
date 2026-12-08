from logic.parameters import PARAMETERS

def calculate_score(values):
    """
    Menghitung skor simulasi berdasarkan lima parameter lingkungan.

    values berisi nilai skor dari setiap parameter (1 sampai 5).
    Hasil perhitungan merupakan skor berbobot.
    """

    # Memastikan semua parameter sudah tersedia
    for key in PARAMETERS:
        if key not in values:
            raise ValueError(f"Parameter {key} belum diisi.")

    total_score = 0

    # Menghitung skor berdasarkan bobot setiap parameter
    for key, data in PARAMETERS.items():
        score = values[key]

        # Memastikan nilai berupa angka, bukan boolean
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValueError(f"Nilai {key} harus berupa angka.")

        # Memastikan skor berada di rentang 1 sampai 5
        if not 1 <= score <= 5:
            raise ValueError(f"Nilai {key} harus antara 1 sampai 5.")

        total_score += score * data["bobot"]

    return round(total_score, 2)
