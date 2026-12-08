import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from ui.parameter_panel import create_parameter_panel
from logic.parameters import get_default_values
from logic.scoring import calculate_score
from graphics.scene import draw_scene


def make_label(text, style=None, wrap=False):
    item = Gtk.Label(label=text)
    item.set_xalign(0)
    item.set_line_wrap(wrap)
    if style:
        item.get_style_context().add_class(style)
    return item


def create_simulation_page(stack, on_continue=None):
    outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    outer.pack_start(scroll, True, True, 0)

    page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=17)
    page.get_style_context().add_class("page")
    page.set_margin_top(8)
    page.set_margin_bottom(8)
    scroll.add(page)

    top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
    back = Gtk.Button(label="←  Beranda")
    back.get_style_context().add_class("secondary-btn")
    back.connect("clicked", lambda _button: stack.set_visible_child_name("home"))
    top.pack_start(back, False, False, 0)

    step = Gtk.Label(label="TAHAP 02  /  SIMULASI KONDISI AWAL")
    step.set_xalign(1)
    step.get_style_context().add_class("eyebrow")
    top.pack_end(step, True, True, 0)
    page.pack_start(top, False, False, 0)

    page.pack_start(make_label("Simulasi kondisi lingkungan", "heading"), False, False, 0)
    page.pack_start(
        make_label(
            "Atur lima parameter lingkungan, lalu jalankan simulasi untuk melihat "
            "gambaran kondisi awal lahan sebelum mencoba tindakan mitigasi.",
            "subheading", True
        ),
        False, False, 0
    )

    values = get_default_values()
    displayed_values = dict(values)
    current_score = None

    content = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
    content.set_homogeneous(False)
    page.pack_start(content, True, True, 0)

    left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    left.set_hexpand(True)
    left.set_vexpand(True)
    left.get_style_context().add_class("panel")
    left.pack_start(make_label("VISUALISASI KONDISI LINGKUNGAN", "panel-title"), False, False, 0)
    left.pack_start(
        make_label("Visual akan diperbarui setelah tombol Jalankan Simulasi dipilih.", "muted", True),
        False, False, 0
    )

    scene = Gtk.DrawingArea()
    scene.set_size_request(650, 420)
    scene.set_hexpand(True)
    scene.set_vexpand(True)

    def draw_current_scene(area, ctx):
        draw_scene(
            ctx,
            area.get_allocated_width(),
            area.get_allocated_height(),
            displayed_values
        )
        return False

    scene.connect("draw", draw_current_scene)
    left.pack_start(scene, True, True, 0)
    left.pack_start(
        make_label(
            "Ilustrasi edukasi berdasarkan kategori parameter, bukan prediksi "
            "kejadian longsor atau peta resmi kerawanan.",
            "footer-note", True
        ),
        False, False, 0
    )
    content.pack_start(left, True, True, 0)

    right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    right.set_size_request(360, -1)
    right.get_style_context().add_class("panel")
    right.pack_start(make_label("PENGATURAN PARAMETER", "panel-title"), False, False, 0)
    right.pack_start(
        make_label(
            "Pilih satu kategori untuk setiap parameter. Bobot digunakan dalam "
            "perhitungan skor simulasi.",
            "muted", True
        ),
        False, False, 0
    )

    # Callback hanya menyimpan pilihan. Hasil baru dihitung saat tombol dijalankan.
    def update_pending_values(new_values):
        values.update(new_values)
        status_label.set_text("Parameter berubah — jalankan simulasi untuk memperbarui hasil.")
        status_label.set_visible(True)
        continue_button.set_sensitive(False)

    parameter_panel = create_parameter_panel(update_pending_values, values)
    right.pack_start(parameter_panel, False, False, 0)

    separator = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
    right.pack_start(separator, False, False, 3)

    right.pack_start(make_label("HASIL SIMULASI AWAL", "panel-title"), False, False, 0)
    score_value = make_label("—", "metric-value")
    right.pack_start(score_value, False, False, 0)
    score_caption = make_label(
        "Belum ada simulasi yang dijalankan.",
        "muted", True
    )
    right.pack_start(score_caption, False, False, 0)

    run_button = Gtk.Button(label="Jalankan Simulasi")
    run_button.get_style_context().add_class("primary-btn")
    run_button.set_size_request(-1, 43)

    status_label = make_label("", "muted", True)
    status_label.set_visible(False)

    continue_button = Gtk.Button(label="Lanjut ke Mitigasi  →")
    continue_button.get_style_context().add_class("primary-btn")
    continue_button.set_size_request(-1, 43)
    continue_button.set_sensitive(False)

    def run_simulation(_button):
        nonlocal current_score
        displayed_values.clear()
        displayed_values.update(values)
        current_score = calculate_score(displayed_values)
        score_value.set_text(f"{current_score:.2f} / 5.00")
        score_caption.set_text(
            "Skor pembobotan dari lima parameter. Simpan sebagai kondisi awal "
            "untuk dibandingkan dengan hasil setelah mitigasi."
        )
        status_label.set_text("Simulasi berhasil dijalankan. Kondisi awal siap diteruskan.")
        status_label.set_visible(True)
        continue_button.set_sensitive(True)
        scene.queue_draw()

    def continue_to_mitigation(_button):
        if current_score is None:
            return
        if on_continue:
            on_continue(dict(displayed_values), current_score)
        stack.set_visible_child_name("mitigasi")

    run_button.connect("clicked", run_simulation)
    continue_button.connect("clicked", continue_to_mitigation)

    right.pack_start(run_button, False, False, 2)
    right.pack_start(status_label, False, False, 0)
    right.pack_start(continue_button, False, False, 2)
    content.pack_start(right, False, False, 0)

    page.pack_end(
        make_label(
            "TERRASAFE  /  SIMULASI EDUKASI MITIGASI LINGKUNGAN",
            "footer-note"
        ),
        False, False, 0
    )
    return outer
