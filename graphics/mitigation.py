import math
import cairo

def _draw_circles(ctx, items, rgb):
    ctx.set_source_rgb(*rgb)
    for dx, dy, r in items:
        ctx.arc(dx, dy, r, 0, math.tau)
    ctx.fill()

def _draw_mini_tree(ctx, x, y, scale=1.0, canopy_rgb=(0.13, 0.37, 0.19)):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)

    ctx.set_source_rgb(0.33, 0.21, 0.13)
    ctx.rectangle(-3.0, -16, 6.0, 16)
    ctx.fill()

    _draw_circles(ctx, [(0, -23, 13.5), (-8.5, -17, 9.5), (8.5, -17, 9.5)], canopy_rgb)
    ctx.restore()

def _draw_mini_shrub(ctx, x, y, scale=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    _draw_circles(ctx, [(-7.0, -3.0, 8.0), (0.0, -7.5, 9.8), (7.0, -3.0, 8.0)], (0.20, 0.45, 0.21))
    ctx.restore()


def _draw_mini_plant(ctx, x, y, scale=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)

    ctx.set_line_width(2.2)
    ctx.set_source_rgb(0.20, 0.42, 0.17)
    ctx.move_to(0, 0)
    ctx.line_to(0, -15)
    ctx.stroke()

    _draw_circles(ctx, [(-4.5, -11, 5.0), (4.5, -13.5, 5.0)], (0.46, 0.68, 0.26))
    ctx.restore()

def _wrap_x(x, span=1080.0):
    return -40.0 + ((x + 40.0) % span)


def draw_added_vegetation(ctx, surf_y, flow=0.0, enabled=False, anim_progress=1.0):
    """
    Vegetasi tambahan campuran (pohon, semak, tumbuhan) lebih rapat & rapi
    mengikuti garis permukaan lereng surf_y(x).
    """
    if not enabled and anim_progress <= 0.01:
        return

    scale = max(0.0, min(1.0, anim_progress if enabled else 1.0 - anim_progress))
    if scale <= 0.01:
        return

    for i in range(38):
        x = _wrap_x(8.0 + i * 28.5 - flow)
        y = surf_y(x)
        kind = i % 3
        if kind == 0:
            _draw_mini_tree(
                ctx,
                x,
                y,
                scale=0.84 * scale,
                canopy_rgb=(0.11, 0.35, 0.18) if i % 2 == 0 else (0.16, 0.43, 0.22),
            )
        elif kind == 1:
            _draw_mini_shrub(ctx, x, y, scale=0.88 * scale)
        else:
            _draw_mini_plant(ctx, x, y + 1.0, scale=0.90 * scale)


def _draw_single_drain(ctx, x_top, y_top, x_bot, y_bot, flow_phase=0.0):
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)

    # Selubung saluran yang lembut (tidak terlalu mencolok)
    ctx.set_source_rgba(0.76, 0.82, 0.85, 0.65)
    ctx.set_line_width(11.0)
    ctx.move_to(x_top, y_top)
    ctx.line_to(x_bot, y_bot)
    ctx.stroke()

    # Aliran air lurus menyambung dengan gradasi biru lembut
    grad = cairo.LinearGradient(x_top, y_top, x_bot, y_bot)
    grad.add_color_stop_rgba(0.0, 0.36, 0.72, 0.90, 0.78)
    grad.add_color_stop_rgba(0.5, 0.18, 0.56, 0.82, 0.85)
    grad.add_color_stop_rgba(1.0, 0.12, 0.42, 0.68, 0.88)

    ctx.set_source(grad)
    ctx.set_line_width(6.0)
    ctx.move_to(x_top, y_top)
    ctx.line_to(x_bot, y_bot)
    ctx.stroke()

    # Motif gelombang kecil di atas aliran lurus yang bergerak turun
    dx = x_bot - x_top
    dy = y_bot - y_top
    length = math.hypot(dx, dy)
    if length > 1.0:
        ux, uy = dx / length, dy / length
        nx, ny = -uy, ux

        ctx.save()
        ctx.set_source_rgba(0.82, 0.95, 1.0, 0.72)
        ctx.set_line_width(1.6)

        steps = 48
        wave_freq = 0.085
        wave_amp = 1.6
        phase_shift = (flow_phase % 1.0) * math.tau

        first = True
        for s in range(steps + 1):
            t = s / steps
            dist = t * length
            wave = math.sin(dist * wave_freq - phase_shift) * wave_amp
            px = x_top + ux * dist + nx * wave
            py = y_top + uy * dist + ny * wave
            if first:
                ctx.move_to(px, py)
                first = False
            else:
                ctx.line_to(px, py)
        ctx.stroke()
        ctx.restore()

    ctx.restore()


def draw_drainage(ctx, surf_y, enabled=False, flow_phase=0.0):
    if not enabled:
        return

    drains = [
        (235.0, 35.0, 620.0),
        (515.0, 315.0, 620.0),
        (795.0, 595.0, 620.0),
    ]

    for x_top, x_bot, y_bot in drains:
        # Mulai tepat di bawah lapisan rumput atas (surf_y + 12) agar tampak di balik permukaan
        y_top = surf_y(x_top) + 12.0
        _draw_single_drain(ctx, x_top, y_top, x_bot, y_bot, flow_phase=flow_phase)


def draw_mitigation_overlay(
    ctx,
    surf_y,
    applied_mode="none",
    flow=0.0,
    veg_anim_progress=1.0,
    drain_flow_phase=0.0,
):
    veg_active = applied_mode in ("vegetation", "both")
    drain_active = applied_mode in ("drainage", "both")

    draw_drainage(ctx, surf_y, enabled=drain_active, flow_phase=drain_flow_phase)
    draw_added_vegetation(
        ctx,
        surf_y,
        flow=flow,
        enabled=veg_active,
        anim_progress=veg_anim_progress,
    )