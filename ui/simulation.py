
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from ui.parameter_panel import create_parameter_panel


def create_simulation_page(stack):

    halaman = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=15
    )

    halaman.set_margin_top(20)
    halaman.set_margin_bottom(20)
    halaman.set_margin_start(30)
    halaman.set_margin_end(30)

    # Tombol kembali ke halaman utama
    tombol_kembali = Gtk.Button(label="← Kembali")
    tombol_kembali.set_halign(Gtk.Align.START)

    tombol_kembali.connect(
        "clicked",
        lambda tombol: stack.set_visible_child_name("home")
    )

    # Judul halaman
    judul = Gtk.Label()
    judul.set_markup(
        "<span size='22000' weight='bold'>Halaman Simulasi TerraSafe</span>"
    )

    # Keterangan halaman
    keterangan = Gtk.Label(
        label="Atur kondisi lingkungan untuk melihat perubahan parameter simulasi."
    )
    keterangan.set_line_wrap(True)

    # Label untuk melihat hasil callback
    hasil_label = Gtk.Label(
        label="Nilai parameter akan ditampilkan di sini."
    )
    hasil_label.set_halign(Gtk.Align.START)

    # Fungsi untuk menerima perubahan parameter
    def on_parameter_changed(values):

        print("Parameter terbaru:", values)

        hasil_label.set_text(
            f"Nilai parameter: {values}"
        )

    # Membuat panel parameter
    parameter_panel = create_parameter_panel(
        on_parameter_changed
    )

    # Memasukkan panel ke dalam Frame
    frame = Gtk.Frame(label="Pengaturan Parameter")
    frame.add(parameter_panel)

    # Menampilkan seluruh komponen
    halaman.pack_start(tombol_kembali, False, False, 0)
    halaman.pack_start(judul, False, False, 5)
    halaman.pack_start(keterangan, False, False, 5)
    halaman.pack_start(frame, False, False, 5)
    halaman.pack_start(hasil_label, False, False, 5)

    return halaman
