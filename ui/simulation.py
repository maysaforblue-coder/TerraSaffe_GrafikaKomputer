import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

from ui.parameter_panel import create_parameter_panel
from logic.parameters import get_default_values
from logic.scoring import calculate_score
from graphics.scene import SceneAnimator


def make_label(text, style=None, wrap=False):
    item = Gtk.Label(label=text)
    item.set_xalign(0)
    item.set_line_wrap(wrap)
    if style:
        item.get_style_context().add_class(style)
    return item


def create_simulation_page(stack, on_continue=None, mitigation_panel=None):
    outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    outer.pack_start(scroll, True, True, 0)

    page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    page.get_style_context().add_class("page")
    page.set_margin_top(12)
    page.set_margin_bottom(12)
    page.set_margin_start(18)
    page.set_margin_end(18)
    scroll.add(page)

    # Header atas ringkas
    top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
    back = Gtk.Button(label="← Beranda")
    back.get_style_context().add_class("secondary-btn")
    back.connect("clicked", lambda _btn: stack.set_visible_child_name("home"))
    top.pack_start(back, False, False, 0)

    step = make_label("SIMULASI KONDISI LERENG", "eyebrow")
    step.set_xalign(1)
    top.pack_end(step, True, True, 0)
    page.pack_start(top, False, False, 0)

    page.pack_start(make_label("Simulasi Kondisi Lingkungan", "heading"), False, False, 0)

    values = get_default_values()
    displayed_values = dict(values)
    current_score = None
    has_run = False

    animator = SceneAnimator(displayed_values)

    content = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=18)
    content.set_homogeneous(False)
    page.pack_start(content, True, True, 0)

    # Kiri: Fokus pada visualisasi lereng (tanpa teks bawah gambar)
    left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    left.set_hexpand(True)
    left.set_vexpand(True)
    left.get_style_context().add_class("panel")
    left.pack_start(make_label("VISUALISASI LERENG", "panel-title"), False, False, 0)

    scene = Gtk.DrawingArea()
    scene.set_size_request(680, 450)
    scene.set_hexpand(True)
    scene.set_vexpand(True)

    def draw_current_scene(area, ctx):
        animator.draw(
            ctx,
            area.get_allocated_width(),
            area.get_allocated_height(),
        )
        return False

    scene.connect("draw", draw_current_scene)
    left.pack_start(scene, True, True, 0)
    content.pack_start(left, True, True, 0)

    # Kanan: Fokus pada 5 parameter & tombol aksi
    right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    right.set_size_request(380, -1)
    right.get_style_context().add_class("panel")
    right.pack_start(make_label("PARAMETER LINGKUNGAN", "panel-title"), False, False, 0)

    continue_button = Gtk.Button(label="Lanjut ke Mitigasi →")
    continue_button.get_style_context().add_class("primary-btn")
    continue_button.set_size_request(-1, 46)
    continue_button.set_sensitive(False)
    if mitigation_panel is not None:
        mitigation_panel.set_sensitive(False)

    def update_pending_values(new_values):
        nonlocal has_run
        values.update(new_values)
        # Kunci mitigasi lagi saat parameter berubah hingga tombol Jalankan ditekan
        has_run = False
        continue_button.set_sensitive(False)
        if mitigation_panel is not None:
            mitigation_panel.set_sensitive(False)

    parameter_panel = create_parameter_panel(update_pending_values, values)
    right.pack_start(parameter_panel, False, False, 0)

    right.pack_start(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL), False, False, 4)

    right.pack_start(make_label("SKOR SIMULASI", "panel-title"), False, False, 0)
    score_value = make_label("—", "metric-value")
    right.pack_start(score_value, False, False, 0)

    run_button = Gtk.Button(label="Jalankan Simulasi")
    run_button.get_style_context().add_class("primary-btn")
    run_button.set_size_request(-1, 46)

    def run_simulation(_button):
        nonlocal current_score, has_run
        displayed_values.clear()
        displayed_values.update(values)
        current_score = calculate_score(displayed_values)
        has_run = True
        score_value.set_text(f"{current_score:.2f} / 5.00")
        animator.set_targets(displayed_values, current_score)
        continue_button.set_sensitive(True)
        if mitigation_panel is not None:
            mitigation_panel.set_sensitive(True)

    def continue_to_mitigation(_button):
        if not has_run or current_score is None:
            return
        if on_continue:
            on_continue(dict(displayed_values), current_score)
        stack.set_visible_child_name("mitigasi")

    run_button.connect("clicked", run_simulation)
    continue_button.connect("clicked", continue_to_mitigation)

    right.pack_start(run_button, False, False, 2)
    right.pack_start(continue_button, False, False, 2)
    content.pack_start(right, False, False, 0)

    # Satu loop timer terpusat untuk animasi halus
    def on_tick():
        animator.step(1.0 / 30.0)
        scene.queue_draw()
        return True

    timer_id = GLib.timeout_add(33, on_tick)
    outer.connect("destroy", lambda _w: GLib.source_remove(timer_id))

    return outer