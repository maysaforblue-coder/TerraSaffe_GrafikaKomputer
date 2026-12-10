import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

from ui.parameter_panel import create_parameter_panel
# BAGIANNYA MAYSA: Import panel mitigasi & logika mitigasi
from ui.mitigation_panel import create_mitigation_panel
from logic.parameters import get_default_values
from logic.scoring import calculate_score, classify_risk
from logic.mitigation import MITIGATION_NONE, apply_mitigation
from graphics.scene import SceneAnimator

CANVAS_W = 700
CANVAS_H = 420


def make_label(text, style=None):
    lbl = Gtk.Label(label=text)
    lbl.set_xalign(0)

    if style:
        lbl.get_style_context().add_class(style)

    return lbl


def create_simulation_page(stack):
    outer = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=0
    )

    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(
        Gtk.PolicyType.NEVER,
        Gtk.PolicyType.AUTOMATIC
    )
    outer.pack_start(scroll, True, True, 0)

    page = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=14
    )
    page.get_style_context().add_class("page")
    scroll.add(page)

    # Tombol kembali
    top = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=12
    )

    back = Gtk.Button(label="← Beranda")
    back.get_style_context().add_class("secondary-btn")
    back.connect(
        "clicked",
        lambda _b: stack.set_visible_child_name("home")
    )

    top.pack_start(back, False, False, 0)
    page.pack_start(top, False, False, 0)

    page.pack_start(
        make_label("Simulasi Kondisi Lingkungan", "heading"),
        False,
        False,
        0
    )

    # Nilai awal parameter
    values = get_default_values()
    displayed = dict(values)

    base_score = None
    active_score = None
    # BAGIANNYA MAYSA: Menyimpan mode mitigasi yang sedang diterapkan
    applied_mitigation_mode = MITIGATION_NONE
    has_run = False

    animator = SceneAnimator(displayed)

    content = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=16
    )
    content.set_halign(Gtk.Align.CENTER)
    page.pack_start(content, False, False, 0)

    # Panel kiri: Visualisasi lereng (ukuran canvas dikunci agar seragam di semua laptop)
    left = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=10
    )
    left.get_style_context().add_class("panel")
    left.set_valign(Gtk.Align.START)

    left.pack_start(
        make_label("VISUALISASI LERENG", "panel-title"),
        False,
        False,
        0
    )

    canvas_holder = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=0
    )
    canvas_holder.set_size_request(CANVAS_W, CANVAS_H)
    canvas_holder.set_halign(Gtk.Align.CENTER)
    canvas_holder.set_valign(Gtk.Align.CENTER)

    scene = Gtk.DrawingArea()
    scene.set_size_request(CANVAS_W, CANVAS_H)
    scene.set_halign(Gtk.Align.CENTER)
    scene.set_valign(Gtk.Align.CENTER)

    scene.connect(
        "draw",
        lambda _area, ctx: (
            animator.draw(ctx, CANVAS_W, CANVAS_H),
            False,
        )[1],
    )

    canvas_holder.pack_start(scene, False, False, 0)
    left.pack_start(canvas_holder, False, False, 0)
    content.pack_start(left, False, False, 0)

    # Panel kanan
    right = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=12
    )
    right.set_size_request(380, -1)
    right.get_style_context().add_class("panel")
    right.set_valign(Gtk.Align.START)

    score_lbl = make_label("—", "metric-value")

    status_lbl = make_label(
        "Jalankan simulasi untuk melihat skor.",
        "muted"
    )
    status_lbl.set_line_wrap(True)

    # Panel parameter
    param_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=12
    )

    param_box.pack_start(
        make_label("PARAMETER LINGKUNGAN", "panel-title"),
        False,
        False,
        0
    )

    # BAGIANNYA MAYSA: Tombol untuk membuka panel mitigasi setelah simulasi dijalankan
    open_mitigation_btn = Gtk.Button(label="Mitigasi")
    open_mitigation_btn.get_style_context().add_class(
        "secondary-btn"
    )
    open_mitigation_btn.set_sensitive(False)

    # Callback perubahan parameter
    def on_param_change(new_values):
        nonlocal has_run
        nonlocal base_score
        nonlocal active_score
        nonlocal applied_mitigation_mode

        values.update(new_values)

        # Hentikan animasi dan jangan ubah target visualisasi saat pengguna
        # masih memilih parameter. Scene tetap pada kondisi terakhirnya.
        animator.pause()

        has_run = False
        base_score = None
        active_score = None
        applied_mitigation_mode = MITIGATION_NONE  # BAGIANNYA MAYSA

        open_mitigation_btn.set_sensitive(False)
        score_lbl.set_text("—")
        status_lbl.set_text(
            "Parameter berubah. Klik Jalankan Simulasi."
        )

    param_box.pack_start(
        create_parameter_panel(on_param_change, values),
        False,
        False,
        0
    )

    # Tombol menjalankan simulasi
    run_btn = Gtk.Button(label="Jalankan Simulasi")
    run_btn.get_style_context().add_class("primary-btn")

    def on_run(_btn):
        nonlocal base_score
        nonlocal active_score
        nonlocal applied_mitigation_mode
        nonlocal has_run

        displayed.clear()
        displayed.update(values)

        base_score = calculate_score(values)
        active_score = base_score
        applied_mitigation_mode = MITIGATION_NONE  # BAGIANNYA MAYSA
        has_run = True

        score_lbl.set_text(
            f"{active_score:.2f} / 5.00"
        )

        risk = classify_risk(active_score)

        status_lbl.set_text(
            f"Simulasi awal dijalankan.\n"
            f"Tingkat Kerawanan: {risk}"
        )

        open_mitigation_btn.set_sensitive(True)

        animator.set_targets(
            displayed,
            active_score,
            risk,
            enable_landslide=True,
            mitigation_mode=applied_mitigation_mode,  # BAGIANNYA MAYSA
        )

    run_btn.connect("clicked", on_run)

    param_box.pack_start(
        run_btn,
        False,
        False,
        0
    )

    param_box.pack_start(
        open_mitigation_btn,
        False,
        False,
        0
    )

    # BAGIANNYA MAYSA: Container panel mitigasi (awalnya disembunyikan)
    mitigation_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=12
    )

    # BAGIANNYA MAYSA: Handler saat tombol Jalankan Mitigasi ditekan
    def on_apply_mitigation(selected_mode):
        nonlocal active_score
        nonlocal applied_mitigation_mode

        if not has_run or base_score is None:
            return

        result = apply_mitigation(
            values,
            base_score,
            selected_mode
        )

        applied_mitigation_mode = result["mode"]
        active_score = result["score"]

        displayed.clear()
        displayed.update(result["values"])

        score_lbl.set_text(
            f"{active_score:.2f} / 5.00"
        )

        risk = classify_risk(active_score)

        if result["delta"] < 0:
            status_lbl.set_text(
                f"Mitigasi diterapkan: skor turun dari "
                f"{base_score:.2f} menjadi {active_score:.2f}.\n"
                f"Tingkat Kerawanan: {risk}"
            )
        else:
            status_lbl.set_text(
                f"Mitigasi diterapkan: skor tetap di "
                f"{active_score:.2f}.\n"
                f"Tingkat Kerawanan: {risk}"
            )

        animator.set_targets(
            displayed,
            active_score,
            risk,
            enable_landslide=True,
            mitigation_mode=applied_mitigation_mode,
        )

    # BAGIANNYA MAYSA: Kembali dari panel mitigasi ke panel parameter
    def on_back_to_params():
        # Kembali menampilkan pengaturan lima parameter.
        right_stack.set_visible_child_name("parameters")
        param_box.show_all()

    # BAGIANNYA MAYSA: Membuat widget panel mitigasi dan memasukkannya ke mitigation_box
    mitigation_panel = create_mitigation_panel(
        on_apply_mitigation,
        on_back_to_params
    )

    mitigation_box.pack_start(
        mitigation_panel,
        False,
        False,
        0
    )

    # BAGIANNYA MAYSA: Membuka panel mitigasi saat tombol Mitigasi diklik
    def on_open_mitigation(_btn):
        if not has_run:
            return

        mitigation_panel.set_selected_mode(
            applied_mitigation_mode
        )

        # Berpindah halaman di dalam panel kanan tanpa mengosongkan panel.
        right_stack.set_visible_child_name("mitigasi")
        mitigation_panel.show_all()

    open_mitigation_btn.connect(
        "clicked",
        on_open_mitigation
    )

    # Panel kanan memakai Gtk.Stack agar halaman parameter dan mitigasi
    # bergantian tampil dengan benar. Bagian skor tetap berada di bawahnya.
    right_stack = Gtk.Stack()
    right_stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
    right_stack.set_transition_duration(180)
    right_stack.add_named(param_box, "parameters")
    right_stack.add_named(mitigation_box, "mitigasi")
    right_stack.set_visible_child_name("parameters")

    right.pack_start(right_stack, False, False, 0)

    right.pack_start(
        make_label("SKOR SIMULASI", "panel-title"),
        False,
        False,
        0
    )

    right.pack_start(score_lbl, False, False, 0)
    right.pack_start(status_lbl, False, False, 0)

    content.pack_start(right, False, False, 0)

    # Animasi visualisasi
    def on_tick():
        animator.step(1.0 / 30.0)
        scene.queue_draw()
        return True

    timer_id = GLib.timeout_add(33, on_tick)

    outer.connect(
        "destroy",
        lambda _w: GLib.source_remove(timer_id)
    )

    return outer