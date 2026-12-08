import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk


def create_simulation_page(stack):
    halaman = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=20
    )

    halaman.set_margin_top(30)
    halaman.set_margin_bottom(30)
    halaman.set_margin_start(30)
    halaman.set_margin_end(30)

    tombol_kembali = Gtk.Button(label="← Kembali")
    tombol_kembali.set_halign(Gtk.Align.START)
    tombol_kembali.connect(
        "clicked",
        lambda tombol: stack.set_visible_child_name("home")
    )

    judul = Gtk.Label()
    judul.set_markup("<span size='22000' weight='bold'>Halaman Simulasi TerraSafe</span>")

    keterangan = Gtk.Label(
        label="Area visualisasi lingkungan dan pengaturan parameter akan dibuat di sini."
    )
    keterangan.set_line_wrap(True)

    halaman.pack_start(tombol_kembali, False, False, 0)
    halaman.pack_start(judul, False, False, 10)
    halaman.pack_start(keterangan, False, False, 0)

    return halaman