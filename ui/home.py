import gi
import cairo
import math

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk


def make_label(text, style=None, wrap=False):
    widget = Gtk.Label(label=text)
    widget.set_xalign(0)
    widget.set_line_wrap(wrap)

    if style:
        widget.get_style_context().add_class(style)

    return widget


def create_home_page(stack):

    # =====================================================
    # HALAMAN UTAMA
    # =====================================================

    page = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=0
    )

    page.get_style_context().add_class("page")

    page.set_margin_top(28)
    page.set_margin_bottom(28)
    page.set_margin_start(34)
    page.set_margin_end(34)

    # =====================================================
    # HERO SECTION
    # =====================================================

    hero = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=30
    )

    hero.get_style_context().add_class("hero")
    hero.set_hexpand(True)
    hero.set_vexpand(True)

    # =====================================================
    # BAGIAN KIRI: IDENTITAS DAN TOMBOL
    # =====================================================

    left = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=17
    )

    left.set_hexpand(True)
    left.set_valign(Gtk.Align.CENTER)
    left.set_margin_start(12)

    eyebrow = make_label(
        "SIMULASI LINGKUNGAN  •  SILO, JEMBER",
        "eyebrow"
    )

    title = make_label(
        "TerraSafe",
        "hero-title"
    )

    subtitle = make_label(
        "Coba memahami kondisi lereng,\n"
        "dan membangun kesadaran mitigasi.",
        "panel-title",
        True
    )

    description = make_label(
        "Simulasikan pengaruh kondisi lingkungan "
        "terhadap lahan pertanian di wilayah lereng.",
        "hero-copy",
        True
    )

    description.set_max_width_chars(48)

    # Tombol mulai
    button = Gtk.Button(
        label="Mulai Simulasi   →"
    )

    button.get_style_context().add_class("primary-btn")
    button.set_halign(Gtk.Align.START)
    button.set_size_request(185, 46)

    button.connect(
        "clicked",
        lambda _button: stack.set_visible_child_name("simulasi")
    )

    left.pack_start(eyebrow, False, False, 0)
    left.pack_start(title, False, False, 0)
    left.pack_start(subtitle, False, False, 0)
    left.pack_start(description, False, False, 8)
    left.pack_start(button, False, False, 8)

    # =====================================================
    # BAGIAN KANAN: ILUSTRASI LANSKAP
    # =====================================================

    illustration = Gtk.DrawingArea()

    illustration.set_size_request(500, 330)
    illustration.set_hexpand(True)
    illustration.set_valign(Gtk.Align.CENTER)

    illustration.connect(
        "draw",
        draw_home_landscape
    )

    hero.pack_start(
        left,
        True,
        True,
        12
    )

    hero.pack_end(
        illustration,
        True,
        True,
        0
    )

    page.pack_start(
        hero,
        True,
        True,
        0
    )

    return page


# =========================================================
# ILUSTRASI LANSKAP
# =========================================================

def draw_home_landscape(area, ctx):

    allocation = area.get_allocation()

    width = allocation.width
    height = allocation.height

    if width <= 1 or height <= 1:
        return False

    ctx.save()

    # Pertahankan rasio ilustrasi 5:4 agar tidak gepeng pada layar lebar.
    scale = min(width / 500.0, height / 330.0)
    offset_x = (width - 500.0 * scale) / 2.0
    offset_y = (height - 330.0 * scale) / 2.0
    ctx.translate(offset_x, offset_y)
    ctx.scale(scale, scale)

    # -----------------------------------------------------
    # LANGIT
    # -----------------------------------------------------

    gradient = cairo.LinearGradient(
        0, 0, 0, 330
    )

    gradient.add_color_stop_rgb(
        0, 0.70, 0.81, 0.75
    )

    gradient.add_color_stop_rgb(
        1, 0.91, 0.87, 0.75
    )

    ctx.rectangle(0, 0, 500, 330)
    ctx.set_source(gradient)
    ctx.fill()

    # -----------------------------------------------------
    # MATAHARI
    # -----------------------------------------------------

    ctx.arc(410, 65, 32, 0, math.tau)
    ctx.set_source_rgba(0.96, 0.80, 0.48, 0.30)
    ctx.fill()

    ctx.arc(410, 65, 20, 0, math.tau)
    ctx.set_source_rgb(0.94, 0.77, 0.43)
    ctx.fill()

    # -----------------------------------------------------
    # AWAN
    # -----------------------------------------------------

    def cloud(x, y, scale):

        ctx.save()
        ctx.translate(x, y)
        ctx.scale(scale, scale)

        ctx.set_source_rgba(
            0.97, 0.96, 0.87, 0.90
        )

        for cx, cy, radius in [
            (0, 10, 15),
            (18, 0, 21),
            (40, 7, 16)
        ]:
            ctx.arc(
                cx, cy, radius,
                0, math.tau
            )
            ctx.fill()

        ctx.rectangle(-10, 10, 60, 13)
        ctx.fill()

        ctx.restore()

    cloud(55, 65, 0.9)
    cloud(250, 90, 0.7)

    # -----------------------------------------------------
    # BUKIT BELAKANG
    # -----------------------------------------------------

    ctx.move_to(0, 205)

    ctx.curve_to(
        90, 105,
        160, 155,
        240, 145
    )

    ctx.curve_to(
        340, 75,
        420, 135,
        500, 105
    )

    ctx.line_to(500, 330)
    ctx.line_to(0, 330)
    ctx.close_path()

    ctx.set_source_rgb(
        0.53, 0.66, 0.51
    )

    ctx.fill()

    # -----------------------------------------------------
    # LERENG UTAMA
    # -----------------------------------------------------

    ctx.move_to(0, 235)

    ctx.curve_to(
        125, 220,
        255, 180,
        500, 115
    )

    ctx.line_to(500, 330)
    ctx.line_to(0, 330)
    ctx.close_path()

    gradient = cairo.LinearGradient(
        0, 150, 0, 330
    )

    gradient.add_color_stop_rgb(
        0, 0.36, 0.52, 0.32
    )

    gradient.add_color_stop_rgb(
        1, 0.19, 0.38, 0.25
    )

    ctx.set_source(gradient)
    ctx.fill()

    # -----------------------------------------------------
    # LAPISAN TANAH
    # -----------------------------------------------------

    ctx.move_to(0, 310)

    ctx.curve_to(
        130, 285,
        300, 235,
        500, 170
    )

    ctx.line_to(500, 330)
    ctx.line_to(0, 330)
    ctx.close_path()

    ctx.set_source_rgb(
        0.49, 0.34, 0.24
    )

    ctx.fill()

    # Garis lapisan tanah
    ctx.move_to(0, 340)

    ctx.curve_to(
        140, 312,
        300, 275,
        500, 210
    )

    ctx.set_line_width(4)
    ctx.set_source_rgb(
        0.66, 0.49, 0.32
    )

    ctx.stroke()

    # -----------------------------------------------------
    # VEGETASI
    # -----------------------------------------------------

    def tree(x, y, scale):

        ctx.save()
        ctx.translate(x, y)
        ctx.scale(scale, scale)

        # Batang
        ctx.set_source_rgb(
            0.30, 0.21, 0.15
        )

        ctx.rectangle(-3, -2, 6, 25)
        ctx.fill()

        # Daun
        ctx.set_source_rgb(
            0.14, 0.32, 0.21
        )

        ctx.arc(0, -17, 17, 0, math.tau)
        ctx.fill()

        ctx.set_source_rgb(
            0.31, 0.49, 0.29
        )

        ctx.arc(-8, -23, 9, 0, math.tau)
        ctx.fill()

        ctx.restore()

    # Pepohonan di lereng
    for x, y, scale in [
        (55, 218, 0.9),
        (100, 220, 0.75),
        (165, 195, 0.8),
        (220, 180, 0.65),
        (330, 150, 0.8),
        (375, 137, 0.7),
        (460, 122, 0.85)
    ]:
        tree(x, y, scale)

    # -----------------------------------------------------
    # BARISAN TANAMAN PERTANIAN
    # -----------------------------------------------------

    for row in range(3):

        for col in range(9):

            x = 30 + col * 53
            y = 275 + row * 27 - x * 0.19

            ctx.set_line_width(2)

            ctx.set_source_rgb(
                0.23, 0.36, 0.20
            )

            ctx.move_to(x, y)
            ctx.line_to(x, y - 12)
            ctx.stroke()

            ctx.set_source_rgb(
                0.58, 0.72, 0.39
            )

            ctx.arc(
                x - 5, y - 9,
                5, 0, math.tau
            )
            ctx.fill()

            ctx.arc(
                x + 5, y - 13,
                5, 0, math.tau
            )
            ctx.fill()

    # -----------------------------------------------------
    # PEMBATAS DAN DETAIL
    # -----------------------------------------------------

    ctx.move_to(0, 235)

    ctx.curve_to(
        125, 220,
        255, 180,
        500, 115
    )

    ctx.set_line_width(2)
    ctx.set_source_rgba(
        0.85, 0.89, 0.73, 0.65
    )

    ctx.stroke()

    ctx.restore()

    return False
