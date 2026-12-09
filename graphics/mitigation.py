import math


def draw_added_vegetation(ctx, width, height, enabled, anim_progress=1.0):
    if not enabled and anim_progress <= 0.01:
        return
    scale = max(0.0, min(1.0, anim_progress if enabled else 1.0 - anim_progress))
    if scale <= 0.01:
        return

    ctx.save()
    ctx.scale(width / 1000.0, height / 600.0)
    for x, y, sc in ((250, 318, 0.85), (450, 282, 0.9), (780, 222, 0.85)):
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(sc * scale, sc * scale)

        ctx.set_source_rgb(0.38, 0.22, 0.12)
        ctx.rectangle(-6, 0, 12, 48)
        ctx.fill()

        ctx.set_source_rgb(0.15, 0.48, 0.22)
        ctx.arc(0, -14, 24, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()
    ctx.restore()


def draw_drainage(ctx, width, height, enabled, flow_phase=0.0):
    if not enabled:
        return

    ctx.save()
    ctx.scale(width / 1000.0, height / 600.0)

    ctx.set_source_rgb(0.25, 0.35, 0.45)
    ctx.set_line_width(10)
    ctx.move_to(120, 332)
    ctx.line_to(900, 202)
    ctx.stroke()

    ctx.set_source_rgb(0.20, 0.62, 0.95)
    ctx.set_line_width(5)
    ctx.move_to(120, 332)
    ctx.line_to(900, 202)
    ctx.stroke()

    ctx.set_source_rgb(0.85, 0.96, 1.0)
    ctx.set_line_width(2)
    for i in range(8):
        t = ((i * 0.125) + (flow_phase % 1.0)) % 1.0
        x = 120 + 780 * t
        y = 332 + (202 - 332) * t
        ctx.move_to(x, y)
        ctx.line_to(x + 18, y - 3)
        ctx.stroke()

    ctx.restore()


def draw_mitigation_overlay(
    ctx,
    width,
    height,
    applied_mode="none",
    anim_progress=1.0,
    flow_phase=0.0,
):
    veg_active = applied_mode in ("vegetation", "both")
    drain_active = applied_mode in ("drainage", "both")
    draw_drainage(ctx, width, height, drain_active, flow_phase=flow_phase)
    draw_added_vegetation(ctx, width, height, veg_active, anim_progress=anim_progress)