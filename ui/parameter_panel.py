
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from logic.parameters import PARAMETERS, get_default_values


def create_parameter_panel(on_parameter_changed, initial_values=None):

    # Mengambil nilai awal parameter
    values = get_default_values()

    # Jika ada nilai awal dari halaman simulasi,
    # gunakan nilai tersebut
    if initial_values:
        values.update(initial_values)

    # Kotak utama panel
    panel = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=12
    )

    panel.set_margin_top(10)
    panel.set_margin_bottom(10)
    panel.set_margin_start(10)
    panel.set_margin_end(10)

    # Judul panel
    judul = Gtk.Label()
    judul.set_markup(
        "<span size='large' weight='bold'>Parameter Lingkungan</span>"
    )
    judul.set_halign(Gtk.Align.START)

    panel.pack_start(judul, False, False, 5)

    # Keterangan panel
    keterangan = Gtk.Label(
        label="Pilih kondisi lingkungan untuk simulasi tanah longsor."
    )
    keterangan.set_halign(Gtk.Align.START)
    keterangan.set_line_wrap(True)

    panel.pack_start(keterangan, False, False, 5)

    # Grid untuk menyusun label dan pilihan kategori
    grid = Gtk.Grid()
    grid.set_column_spacing(15)
    grid.set_row_spacing(12)

    panel.pack_start(grid, False, False, 5)

    # Menyimpan semua ComboBox
    combo_boxes = {}

    # Membuat pilihan untuk setiap parameter
    for baris, (key, data) in enumerate(PARAMETERS.items()):

        # Label nama parameter dan bobot
        label = Gtk.Label(
            label=f"{data['nama']} ({data['bobot'] * 100:.0f}%)"
        )
        label.set_halign(Gtk.Align.START)

        # Membuat ComboBox
        combo = Gtk.ComboBoxText()

        # Memasukkan daftar kategori
        for nama_kategori, skor in data["kategori"]:
            combo.append_text(
                f"{nama_kategori} - Skor {skor}"
            )

        # Menentukan pilihan awal berdasarkan skor
        nilai_awal = values[key]

        for index, kategori in enumerate(data["kategori"]):
            if kategori[1] == nilai_awal:
                combo.set_active(index)
                break

        # Menyimpan ComboBox berdasarkan nama parameter
        combo_boxes[key] = combo

        # Memasukkan label dan ComboBox ke Grid
        grid.attach(label, 0, baris, 1, 1)
        grid.attach(combo, 1, baris, 1, 1)

    # Mengambil seluruh nilai parameter terbaru
    def ambil_nilai_parameter():

        hasil = {}

        for key, combo in combo_boxes.items():

            index = combo.get_active()

            if index >= 0:
                kategori = PARAMETERS[key]["kategori"][index]
                hasil[key] = kategori[1]

        return hasil

    # Fungsi ketika pilihan pengguna berubah
    def saat_parameter_berubah(combo):

        nilai_terbaru = ambil_nilai_parameter()

        # Mengirim dictionary ke callback
        on_parameter_changed(nilai_terbaru)

    # Menghubungkan perubahan setiap ComboBox
    for combo in combo_boxes.values():
        combo.connect("changed", saat_parameter_berubah)

    # Mengirim nilai awal ke callback
    on_parameter_changed(ambil_nilai_parameter())

    return panel
