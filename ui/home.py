import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk


def create_home_page(stack):
    halaman = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=18
    )

    halaman.set_halign(Gtk.Align.CENTER)
    halaman.set_valign(Gtk.Align.CENTER)
    halaman.set_margin_top(40)
    halaman.set_margin_bottom(40)
    halaman.set_margin_start(30)
    halaman.set_margin_end(30)

    judul = Gtk.Label()
    judul.set_markup("<span size='28000' weight='bold'>TerraSafe</span>")

    subjudul = Gtk.Label(
        label="Simulasi Interaktif Mitigasi Risiko Tanah Longsor"
    )

    deskripsi = Gtk.Label(
        label=(
            "Pelajari pengaruh kondisi lingkungan terhadap risiko "
            "longsor melalui simulasi pada lahan pertanian lereng."
        )
    )
    deskripsi.set_line_wrap(True)
    deskripsi.set_justify(Gtk.Justification.CENTER)
    deskripsi.set_max_width_chars(55)

    tombol_mulai = Gtk.Button(label="Mulai Simulasi")
    tombol_mulai.set_size_request(180, 45)
    tombol_mulai.connect(
        "clicked",
        lambda tombol: stack.set_visible_child_name("simulasi")
    )

    halaman.pack_start(judul, False, False, 0)
    halaman.pack_start(subjudul, False, False, 0)
    halaman.pack_start(deskripsi, False, False, 10)
    halaman.pack_start(tombol_mulai, False, False, 10)

    return halaman