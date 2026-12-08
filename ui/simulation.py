import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from ui.parameter_panel import create_parameter_panel
from logic.scoring import calculate_score
from graphics.scene import draw_scene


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

    # Membuat area untuk menggambar scene
    area_gambar = Gtk.DrawingArea()
    area_gambar.set_size_request(900, 360)
    area_gambar.set_hexpand(True)

    # Fungsi untuk menggambar scene
    def on_draw(area, ctx):

        ukuran = area.get_allocation()

        draw_scene(
            ctx,
            ukuran.width,
            ukuran.height
        )

        return False

    area_gambar.connect("draw", on_draw)

    # Frame visualisasi
    frame_scene = Gtk.Frame(label="Visualisasi Kondisi Lereng")
    frame_scene.add(area_gambar)

    # Label hasil simulasi
    hasil_label = Gtk.Label(
        label="Nilai parameter akan ditampilkan di sini."
    )
    hasil_label.set_halign(Gtk.Align.START)
    hasil_label.set_line_wrap(True)

    # Fungsi menerima perubahan parameter
    def on_parameter_changed(values):

        print("Parameter terbaru:", values)

        skor = calculate_score(values)

        hasil_label.set_text(
            f"Nilai parameter: {values}\n"
            f"Skor simulasi: {skor}"
        )

    # Membuat panel parameter
    parameter_panel = create_parameter_panel(
        on_parameter_changed
    )

    # Frame pengaturan parameter
    frame_parameter = Gtk.Frame(label="Pengaturan Parameter")
    frame_parameter.add(parameter_panel)

    # Menampilkan komponen ke halaman
    halaman.pack_start(tombol_kembali, False, False, 0)
    halaman.pack_start(judul, False, False, 5)
    halaman.pack_start(keterangan, False, False, 5)
    halaman.pack_start(frame_scene, False, False, 5)
    halaman.pack_start(frame_parameter, False, False, 5)
    halaman.pack_start(hasil_label, False, False, 5)

    # Membuat halaman bisa di-scroll
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(
        Gtk.PolicyType.AUTOMATIC,
        Gtk.PolicyType.AUTOMATIC
    )
    scroll.add(halaman)

    return scroll
