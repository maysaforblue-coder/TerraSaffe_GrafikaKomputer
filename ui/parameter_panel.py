
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from logic.parameters import PARAMETERS, get_default_values
from logic.rainfall_data import (
    load_rainfall_data,
    get_silo_rainfall_average,
    get_rainfall_score
)


def create_parameter_panel(on_parameter_changed, initial_values=None):
    values = get_default_values()

    if initial_values:
        values.update(initial_values)

    # Mengambil data curah hujan stasiun Silo
    rainfall_records = load_rainfall_data()

    rainfall_average, rainfall_years = get_silo_rainfall_average(
        rainfall_records
    )

    # Menentukan skor awal berdasarkan rata-rata 3 tahun
    rainfall_score = get_rainfall_score(rainfall_average)

    # Skor awal bisa diubah oleh pengguna
    values["curah_hujan"] = rainfall_score

    panel = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=12
    )

    panel.set_margin_top(8)
    panel.set_margin_bottom(8)
    panel.set_margin_start(10)
    panel.set_margin_end(10)

    combo_boxes = {}

    grid = Gtk.Grid()
    grid.set_column_spacing(12)
    grid.set_row_spacing(11)

    panel.pack_start(grid, False, False, 0)

    # =====================================
    # PARAMETER CURAH HUJAN
    # =====================================

    rainfall_data = PARAMETERS["curah_hujan"]

    label_curah = Gtk.Label(
        label=f"{rainfall_data['nama']} · "
              f"{rainfall_data['bobot'] * 100:.0f}%"
    )

    label_curah.set_xalign(0)
    label_curah.get_style_context().add_class("parameter-label")

    combo_curah = Gtk.ComboBoxText()
    combo_curah.get_style_context().add_class("combo")
    combo_curah.set_hexpand(True)

    rainfall_categories = rainfall_data["kategori"]

    active_index = 0

    for index, (category, score) in enumerate(rainfall_categories):
        combo_curah.append_text(
            f"{category} — Skor {score}"
        )

        if score == rainfall_score:
            active_index = index

    combo_curah.set_active(active_index)

    combo_boxes["curah_hujan"] = combo_curah

    grid.attach(label_curah, 0, 0, 1, 1)
    grid.attach(combo_curah, 1, 0, 1, 1)

    # Informasi rata-rata data BPS
    tahun_text = ", ".join(rainfall_years)

    label_total = Gtk.Label()
    label_total.set_xalign(0)
    label_total.set_line_wrap(True)
    label_total.get_style_context().add_class("muted")

    panel.pack_start(
        label_total,
        False,
        False,
        5
    )

    def perbarui_informasi_curah_hujan():
        index = combo_curah.get_active()

        if index < 0:
            return

        category, score = rainfall_categories[index]

        label_total.set_text(
            f"Data BPS Stasiun Silo ({tahun_text})\n"
            f"Rata-rata curah hujan: "
            f"{rainfall_average:g} mm/tahun\n"
            f"Kategori terpilih: {category} | "
            f"Skor: {score}"
        )

    # =====================================
    # PARAMETER LINGKUNGAN LAINNYA
    # =====================================

    row = 1

    for key, data in PARAMETERS.items():

        if key == "curah_hujan":
            continue

        title = Gtk.Label(
            label=f"{data['nama']} · "
                  f"{data['bobot'] * 100:.0f}%"
        )

        title.set_xalign(0)
        title.get_style_context().add_class("parameter-label")

        combo = Gtk.ComboBoxText()
        combo.get_style_context().add_class("combo")

        active_index = 0

        for index, (category, score) in enumerate(data["kategori"]):
            combo.append_text(
                f"{category} — Skor {score}"
            )

            if score == values[key]:
                active_index = index

        combo.set_active(active_index)
        combo.set_hexpand(True)

        combo_boxes[key] = combo

        grid.attach(title, 0, row, 1, 1)
        grid.attach(combo, 1, row, 1, 1)

        row += 1

    # =====================================
    # MENGAMBIL SEMUA NILAI PARAMETER
    # =====================================

    def get_values():
        result = dict(values)

        for key, combo in combo_boxes.items():

            index = combo.get_active()

            if index >= 0:
                result[key] = PARAMETERS[key]["kategori"][index][1]

        return result

    # =====================================
    # CALLBACK PERUBAHAN PARAMETER
    # =====================================

    def changed(_combo):
        perbarui_informasi_curah_hujan()
        on_parameter_changed(get_values())

    for combo in combo_boxes.values():
        combo.connect("changed", changed)

    # Menampilkan informasi awal
    perbarui_informasi_curah_hujan()

    # Mengirim nilai awal ke simulasi
    on_parameter_changed(get_values())

    return panel

