#zera
# Data parameter simulasi TerraSafe

PARAMETERS = {
    "kedalaman_tanah": {
        "nama": "Kedalaman Tanah",
        "bobot": 0.15,
        "satuan": "meter (m)",
        "kategori": [
            ("Sangat dangkal (0 - <5 m)", 1),
            ("Dangkal (5 - <10 m)", 2),
            ("Sedang (10 - <15 m)", 3),
            ("Dalam (15 - <20 m)", 4),
            ("Sangat dalam (>20 m)", 5),
        ]
    },

    "curah_hujan": {
        "nama": "Curah Hujan",
        "bobot": 0.20,
        "satuan": "milimeter per tahun (mm)",
        "kategori": [
            ("Sangat rendah (<1.000 mm)", 1),
            ("Rendah (1.000 - <2.000 mm)", 2),
            ("Sedang (2.000 - <2.500 mm)", 3),
            ("Tinggi (2.500 - <3.000 mm)", 4),
            ("Sangat tinggi (>3.000 mm)", 5),
        ]
    },

    "kemiringan_lereng": {
        "nama": "Kemiringan Lereng",
        "bobot": 0.35,
        "satuan": "persen (%)",
        "kategori": [
            ("Datar (0 - <8%)", 1),
            ("Landai (8 - <15%)", 2),
            ("Agak curam (15 - <25%)", 3),
            ("Curam (25 - <45%)", 4),
            ("Sangat curam (>45%)", 5),
        ]
    },

    "jenis_tanah": {
        "nama": "Jenis Tanah",
        "bobot": 0.15,
        "satuan": "klasifikasi kepekaan tanah",
        "kategori": [
            ("Aluvial, Gleisol - Tidak peka", 1),
            ("Latosol - Agak peka", 2),
            ("Kambisol, Non Calcis Brown - Kurang peka", 3),
            ("Andosol, Laterit, Grumosol, Podsol, Litosol - Peka", 4),
            ("Organosol, Rensina - Sangat peka", 5),
        ]
    },

    "penggunaan_lahan": {
        "nama": "Penggunaan Lahan",
        "bobot": 0.15,
        "satuan": "jenis tutupan lahan",
        "kategori": [
            ("Hutan", 1),
            ("Kebun", 1),
            ("Semak belukar", 2),
            ("Permukiman", 3),
            ("Sawah irigasi", 4),
            ("Tegalan", 4),
            ("Lahan terbuka", 5),
        ]
    }
}


# Nilai awal untuk simulasi contoh
# Nilai ini bukan hasil pengukuran lapangan.
INITIAL_VALUES = {
    "kedalaman_tanah": 3,
    "curah_hujan": 3,
    "kemiringan_lereng": 3,
    "jenis_tanah": 3,
    "penggunaan_lahan": 3,
}


def get_default_values():
    """Mengembalikan salinan nilai awal parameter."""
    return INITIAL_VALUES.copy()
