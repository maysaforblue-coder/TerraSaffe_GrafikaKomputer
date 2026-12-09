
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from logic.parameters import PARAMETERS, get_default_values
from logic.rainfall_data import load_rainfall_data, get_rainfall_score


def create_parameter_panel(on_parameter_changed, initial_values=None):
    values = get_default_values()

    if initial_values:
        values.update(initial_values)

    # Membaca dataset curah hujan
    rainfall_records = load_rainfall_data()

    daftar_tahun = sorted(set(item["tahun"] for item in rainfall_records))
    daftar_stasiun = sorted(set(item["stasiun"] for item in rainfall_records))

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

    # Pilihan tahun dan stasiun curah hujan
    combo_tahun = Gtk.ComboBoxText()
    combo_stasiun = Gtk.ComboBoxText()

    for tahun in daftar_tahun:
        combo_tahun.append_text(str(tahun))

    for stasiun in daftar_stasiun:
        combo_stasiun.append_text(stasiun)

    # Menentukan pilihan awal curah hujan
    record_awal = None

    for item in rainfall_records:
        total = float(item["total_curah_hujan"])
        if get_rainfall_score(total) == values["curah_hujan"]:
            record_awal = item
            break

    if record_awal is None and rainfall_records:
        record_awal = rainfall_records[0]

    if record_awal:
        combo_tahun.set_active(
            daftar_tahun.index(record_awal["tahun"])
        )
        combo_stasiun.set_active(
            daftar_stasiun.index(record_awal["stasiun"])
        )

    # Label curah hujan
    label_curah = Gtk.Label(label="Curah Hujan · 20%")
    label_curah.set_xalign(0)

    grid.attach(label_curah, 0, 0, 1, 1)
    grid.attach(combo_tahun, 1, 0, 1, 1)
    grid.attach(combo_stasiun, 2, 0, 1, 1)

    combo_boxes["curah_hujan"] = (combo_tahun, combo_stasiun)

    # Informasi total curah hujan
    label_total = Gtk.Label(
        label="Pilih tahun dan stasiun curah hujan."
    )
    label_total.set_xalign(0)
    label_total.set_line_wrap(True)
    panel.pack_start(label_total, False, False, 5)

    # Membuat pilihan parameter lainnya
    row = 1

    for key, data in PARAMETERS.items():
        if key == "curah_hujan":
            continue

        title = Gtk.Label(
            label=f"{data['nama']}  ·  {data['bobot'] * 100:.0f}%"
        )
        title.set_xalign(0)
        title.get_style_context().add_class("parameter-label")

        combo = Gtk.ComboBoxText()
        combo.get_style_context().add_class("combo")

        active_index = 0

        for index, (category, score) in enumerate(data["kategori"]):
            combo.append_text(f"{category}  —  Skor {score}")

            if score == values[key]:
                active_index = index

        combo.set_active(active_index)
        combo.set_hexpand(True)

        combo_boxes[key] = combo

        grid.attach(title, 0, row, 1, 1)
        grid.attach(combo, 1, row, 1, 1)

        row += 1

    # Mengambil data curah hujan berdasarkan pilihan
    def ambil_record_curah_hujan():
        index_tahun = combo_tahun.get_active()
        index_stasiun = combo_stasiun.get_active()

        if index_tahun < 0 or index_stasiun < 0:
            return None

        tahun = daftar_tahun[index_tahun]
        stasiun = daftar_stasiun[index_stasiun]

        for item in rainfall_records:
            if (
                item["tahun"] == tahun
                and item["stasiun"] == stasiun
            ):
                return item

        return None

    # Mengambil semua nilai parameter
    def get_values():
        result = dict(values)

        item = ambil_record_curah_hujan()

        if item is not None:
            total = float(item["total_curah_hujan"])
            result["curah_hujan"] = get_rainfall_score(total)

        for key, combo in combo_boxes.items():
            if key == "curah_hujan":
                continue

            index = combo.get_active()

            if index >= 0:
                result[key] = PARAMETERS[key]["kategori"][index][1]

        return result

    # Memperbarui informasi curah hujan
    def perbarui_informasi_curah_hujan():
        item = ambil_record_curah_hujan()

        if item is None:
            label_total.set_text("Data curah hujan tidak ditemukan.")
            return

        total = float(item["total_curah_hujan"])
        skor = get_rainfall_score(total)

        label_total.set_text(
            f"Tahun {item['tahun']} | "
            f"Stasiun {item['stasiun']} | "
            f"Total: {total:g} mm/tahun | "
            f"Skor: {skor}"
        )

    # Callback ketika parameter berubah
    def changed(_combo):
        perbarui_informasi_curah_hujan()
        on_parameter_changed(get_values())

    combo_tahun.connect("changed", changed)
    combo_stasiun.connect("changed", changed)

    for key, combo in combo_boxes.items():
        if key != "curah_hujan":
            combo.connect("changed", changed)

    # Menampilkan informasi awal
    perbarui_informasi_curah_hujan()
    on_parameter_changed(get_values())

    return panel
