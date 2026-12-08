import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

from ui.home import create_home_page
from ui.simulation import create_simulation_page


CSS = """
* { font-family: 'Segoe UI', 'Cantarell', sans-serif; }
window, .app-bg { background: #f4f3ec; color: #26382d; }
.header { background: #173d2d; color: #f5f1e5; padding: 15px 24px; }
.brand { color: #f5f1e5; font-size: 18px; font-weight: 800; letter-spacing: 1px; }
.brand-sub { color: #c8d5c5; font-size: 10px; letter-spacing: 2px; }
.page { background: #f4f3ec; padding: 26px; }
.eyebrow { color: #71866f; font-size: 11px; font-weight: 800; letter-spacing: 2px; }
.heading { color: #203c2d; font-size: 27px; font-weight: 800; }
.subheading { color: #718075; font-size: 13px; }
.hero { background: #e5eadc; border-radius: 18px; padding: 30px; }
.hero-title { color: #173d2d; font-size: 42px; font-weight: 800; }
.hero-copy { color: #526456; font-size: 14px; }
.primary-btn button { background: #28583d; color: #ffffff; border: 0; border-radius: 9px; padding: 12px 23px; font-weight: 700; }
.primary-btn button:hover { background: #1d462f; }
.primary-btn button:disabled { background: #9aa99b; color: #f5f5f0; }
.secondary-btn button { background: #e5eadf; color: #28583d; border: 1px solid #cbd7c8; border-radius: 8px; padding: 8px 15px; }
.panel { background: #ffffff; border: 1px solid #e2e5dc; border-radius: 13px; padding: 17px; }
.panel-title { color: #294a35; font-size: 15px; font-weight: 800; }
.muted { color: #78847a; font-size: 12px; }
.metric { background: #edf2e9; border-radius: 11px; padding: 14px; }
.metric-value { color: #214b33; font-size: 25px; font-weight: 800; }
.metric-label { color: #718075; font-size: 10px; font-weight: 700; letter-spacing: 1px; }
.parameter-label { color: #354b3b; font-size: 12px; font-weight: 700; }
.combo { min-height: 34px; }
.footer-note { color: #849087; font-size: 10px; }
.step-pill { background: #e5eadf; color: #31583d; border-radius: 12px; padding: 7px 11px; font-size: 11px; font-weight: 700; }
"""


def apply_styles():
    provider = Gtk.CssProvider()
    provider.load_from_data(CSS.encode("utf-8"))

    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(),
        provider,
        Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
    )


def create_mitigation_handoff_page(stack, get_initial_result):
    """
    Halaman penghubung sementara menuju fitur mitigasi.
    Panel vegetasi dan drainase akan diintegrasikan dari pekerjaan Anggota 3.
    """

    page = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=18
    )

    page.get_style_context().add_class("page")
    page.set_margin_top(18)
    page.set_margin_start(24)
    page.set_margin_end(24)

    # Navigasi kembali
    top = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=12
    )

    back_button = Gtk.Button(label="←  Kembali ke Simulasi")
    back_button.get_style_context().add_class("secondary-btn")

    back_button.connect(
        "clicked",
        lambda button: stack.set_visible_child_name("simulasi")
    )

    top.pack_start(back_button, False, False, 0)

    stage_label = Gtk.Label(label="TAHAP 03  /  MITIGASI")
    top.pack_end(stage_label, False, False, 0)

    page.pack_start(top, False, False, 0)

    # Judul halaman
    title = Gtk.Label(label="Simulasi tindakan mitigasi")
    title.set_xalign(0)
    title.get_style_context().add_class("heading")

    page.pack_start(title, False, False, 0)

    description = Gtk.Label(
        label=(
            "Pada tahap ini, pengguna dapat mencoba tindakan mitigasi "
            "untuk melihat perubahan kondisi lingkungan pada lahan lereng."
        )
    )

    description.set_xalign(0)
    description.set_line_wrap(True)
    description.get_style_context().add_class("subheading")

    page.pack_start(description, False, False, 0)

    # Ringkasan kondisi awal
    card = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=12
    )

    card.get_style_context().add_class("panel")

    card_title = Gtk.Label(label="RINGKASAN KONDISI AWAL")
    card_title.set_xalign(0)
    card_title.get_style_context().add_class("panel-title")

    card.pack_start(card_title, False, False, 0)

    result_label = Gtk.Label()
    result_label.set_xalign(0)
    result_label.set_line_wrap(True)
    result_label.set_selectable(True)
    result_label.get_style_context().add_class("muted")

    card.pack_start(result_label, False, False, 0)

    page.pack_start(card, False, False, 0)

    # Memperbarui ringkasan saat halaman dibuka
    def refresh_summary():
        values, score = get_initial_result()

        if values is None or score is None:
            result_label.set_text(
                "Belum ada hasil simulasi. "
                "Silakan kembali dan jalankan simulasi terlebih dahulu."
            )
            return

        ordered = [
            ("Curah hujan", "curah_hujan"),
            ("Kemiringan lereng", "kemiringan_lereng"),
            ("Kedalaman tanah", "kedalaman_tanah"),
            ("Jenis tanah", "jenis_tanah"),
            ("Penggunaan lahan", "penggunaan_lahan")
        ]

        lines = []

        for label, key in ordered:
            value = values.get(key, "-")
            lines.append(f"{label}: skor {value}")

        lines.append("")
        lines.append(f"Skor kondisi awal: {score:.2f} / 5.00")

        result_label.set_text("\n".join(lines))

    # Area integrasi fitur milik anggota lain
    notice = Gtk.Label(
        label=(
            "Pilihan penambahan vegetasi dan perbaikan drainase "
            "akan ditampilkan pada area ini setelah komponen mitigasi "
            "diintegrasikan."
        )
    )

    notice.set_xalign(0)
    notice.set_line_wrap(True)
    notice.get_style_context().add_class("footer-note")

    page.pack_start(notice, False, False, 0)

    return page, refresh_summary


class TerraSafeApp(Gtk.Application):

    def __init__(self):
        super().__init__(
            application_id="com.terrasafe.simulasi"
        )

        self.initial_values = None
        self.initial_score = None

    def do_activate(self):

        apply_styles()

        window = Gtk.ApplicationWindow(application=self)
        window.set_title("TerraSafe | Simulasi Lingkungan Lereng")
        window.set_default_size(1280, 820)
        window.set_position(Gtk.WindowPosition.CENTER)

        # Kontainer utama
        root = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=0
        )

        root.get_style_context().add_class("app-bg")

        # Header aplikasi
        header = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=10
        )

        header.get_style_context().add_class("header")

        brand_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=1
        )

        brand = Gtk.Label(label="TERRASAFE")
        brand.set_xalign(0)
        brand.get_style_context().add_class("brand")

        tagline = Gtk.Label(
            label="LANDSLIDE MITIGATION SIMULATOR"
        )

        tagline.set_xalign(0)
        tagline.get_style_context().add_class("brand-sub")

        brand_box.pack_start(brand, False, False, 0)
        brand_box.pack_start(tagline, False, False, 0)

        header.pack_start(brand_box, False, False, 0)

        location_label = Gtk.Label(
            label="SIMULASI EDUKASI  •  KECAMATAN SILO, JEMBER"
        )

        header.pack_end(location_label, False, False, 0)

        root.pack_start(header, False, False, 0)

        # Stack untuk perpindahan halaman
        stack = Gtk.Stack()

        stack.set_transition_type(
            Gtk.StackTransitionType.CROSSFADE
        )

        stack.set_transition_duration(180)

        # Menyimpan hasil simulasi awal
        def save_initial_result(values, score):

            self.initial_values = dict(values)
            self.initial_score = score

            # Perbarui ringkasan jika halaman mitigasi sudah tersedia
            mitigation_refresh()

        def get_initial_result():

            return (
                self.initial_values,
                self.initial_score
            )

        # Membuat halaman
        home = create_home_page(stack)

        simulation = create_simulation_page(
            stack,
            on_continue=save_initial_result
        )

        mitigation_page, mitigation_refresh = (
            create_mitigation_handoff_page(
                stack,
                get_initial_result
            )
        )

        # Mendaftarkan halaman ke stack
        stack.add_named(home, "home")
        stack.add_named(simulation, "simulasi")
        stack.add_named(mitigation_page, "mitigasi")

        root.pack_start(stack, True, True, 0)

        window.add(root)
        window.show_all()

        # Pastikan aplikasi dimulai dari halaman beranda
        stack.set_visible_child_name("home")


if __name__ == "__main__":

    app = TerraSafeApp()
    app.run(None)