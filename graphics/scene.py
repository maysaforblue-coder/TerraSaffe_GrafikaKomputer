import cairo

def draw_cloud(ctx, x, y, scale=1):
    """Menggambar awan dari beberapa bentuk lingkaran."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)

    ctx.set_source_rgb(1.0, 1.0, 1.0)

    ctx.arc(0, 10, 22, 0, 2 * 3.14159)
    ctx.arc(25, 0, 28, 0, 2 * 3.14159)
    ctx.arc(52, 10, 22, 0, 2 * 3.14159)
    ctx.rectangle(0, 10, 52, 22)
    ctx.fill()

    ctx.restore()


def draw_tree(ctx, x, y, scale=1):
    """Menggambar pohon menggunakan persegi panjang dan lingkaran."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)

    # Batang pohon
    ctx.set_source_rgb(0.40, 0.23, 0.12)
    ctx.rectangle(-7, 0, 14, 55)
    ctx.fill()

    # Daun pohon
    ctx.set_source_rgb(0.16, 0.42, 0.20)
    ctx.arc(0, -15, 27, 0, 2 * 3.14159)
    ctx.fill()

    ctx.set_source_rgb(0.22, 0.52, 0.25)
    ctx.arc(-17, -5, 18, 0, 2 * 3.14159)
    ctx.arc(17, -5, 18, 0, 2 * 3.14159)
    ctx.fill()

    ctx.restore()


def draw_crop(ctx, x, y, scale=1):
    """Menggambar tanaman kecil di lahan pertanian."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)

    # Batang
    ctx.set_source_rgb(0.20, 0.40, 0.15)
    ctx.set_line_width(4)
    ctx.move_to(0, 0)
    ctx.line_to(0, -28)
    ctx.stroke()

    # Daun kiri dan kanan
    ctx.set_source_rgb(0.25, 0.55, 0.20)

    ctx.move_to(0, -12)
    ctx.curve_to(-20, -30, -25, -10, 0, -8)
    ctx.fill()

    ctx.move_to(0, -20)
    ctx.curve_to(20, -38, 25, -15, 0, -15)
    ctx.fill()

    ctx.restore()


def draw_scene(ctx, width, height):
    """Menggabungkan seluruh objek menjadi satu pemandangan TerraSafe."""

    # Gunakan ukuran dasar agar gambar menyesuaikan ukuran jendela.
    ctx.save()
    ctx.scale(width / 1000, height / 600)

    # 1. Background langit
    ctx.set_source_rgb(0.68, 0.84, 0.94)
    ctx.paint()

    # 2. Matahari
    ctx.set_source_rgb(1.0, 0.82, 0.25)
    ctx.arc(820, 90, 42, 0, 2 * 3.14159)
    ctx.fill()

    # 3. Awan
    draw_cloud(ctx, 120, 100, 1.1)
    draw_cloud(ctx, 380, 75, 0.9)
    draw_cloud(ctx, 650, 135, 0.8)

    # 4. Lapisan batuan bagian bawah
    ctx.set_source_rgb(0.48, 0.39, 0.30)
    ctx.move_to(0, 420)
    ctx.line_to(1000, 260)
    ctx.line_to(1000, 600)
    ctx.line_to(0, 600)
    ctx.close_path()
    ctx.fill()

    # 5. Lapisan tanah bagian tengah
    ctx.set_source_rgb(0.65, 0.43, 0.27)
    ctx.move_to(0, 380)
    ctx.line_to(1000, 220)
    ctx.line_to(1000, 390)
    ctx.line_to(0, 550)
    ctx.close_path()
    ctx.fill()

    # 6. Lapisan tanah bagian atas
    ctx.set_source_rgb(0.48, 0.32, 0.19)
    ctx.move_to(0, 340)
    ctx.line_to(1000, 180)
    ctx.line_to(1000, 220)
    ctx.line_to(0, 380)
    ctx.close_path()
    ctx.fill()

    # 7. Permukaan lahan
    ctx.set_source_rgb(0.36, 0.55, 0.25)
    ctx.move_to(0, 340)
    ctx.line_to(1000, 180)
    ctx.line_to(1000, 215)
    ctx.line_to(0, 375)
    ctx.close_path()
    ctx.fill()

    # 8. Vegetasi di lereng
    draw_tree(ctx, 160, 335, 0.9)
    draw_tree(ctx, 350, 300, 0.75)
    draw_tree(ctx, 850, 205, 0.85)

    # 9. Tanaman pertanian
    draw_crop(ctx, 530, 282, 0.9)
    draw_crop(ctx, 590, 272, 0.9)
    draw_crop(ctx, 650, 262, 0.9)
    draw_crop(ctx, 710, 252, 0.9)

    # 10. Garis pembatas lapisan tanah
    ctx.set_source_rgb(0.35, 0.23, 0.16)
    ctx.set_line_width(2)

    ctx.move_to(0, 380)
    ctx.line_to(1000, 220)
    ctx.stroke()

    ctx.move_to(0, 420)
    ctx.line_to(1000, 260)
    ctx.stroke()

    ctx.restore()
