"""
TerraSafe - Scene Renderer
Penerapan Grafika Komputer:
- Primitive 2D: garis, lingkaran, poligon, persegi panjang, kurva.
- Transformasi: translasi, scaling, rotasi.
- Pewarnaan: RGB, RGBA, linear gradient.
- Scene Graph sederhana: objek dikelompokkan dalam node dan digambar berurutan.
- Procedural Modeling: pohon, tanaman, awan, hujan dibuat melalui fungsi parametrik.

Catatan integrasi:
Renderer menerima nilai skor dari parameter_panel.py yang sekarang.
Jika panel nantinya mengirim indeks kategori, renderer juga menerima:
  jenis_tanah_index (0-4) dan penggunaan_lahan_index (0-6).
Tanpa indeks kategori, beberapa pilihan dengan skor sama tidak bisa dibedakan
secara akurat hanya dari nilai skor.
"""

import math
import cairo


# Palet warna
SKY_TOP = (0.66, 0.79, 0.76)
SKY_BOTTOM = (0.94, 0.89, 0.76)
FOREST_DARK = (0.13, 0.30, 0.20)
FOREST_MID = (0.25, 0.43, 0.27)
SOIL_TOP = (0.43, 0.29, 0.20)
ROCK = (0.29, 0.25, 0.22)


def _polygon(ctx, points, color):
    ctx.new_path()
    ctx.move_to(*points[0])
    for point in points[1:]:
        ctx.line_to(*point)
    ctx.close_path()
    ctx.set_source_rgb(*color)
    ctx.fill()


def _stroke_curve(ctx, points, color, line_width=2):
    """Menggambar kurva kubik Bezier dari empat titik kontrol."""
    ctx.new_path()
    ctx.move_to(*points[0])
    ctx.curve_to(*points[1], *points[2], *points[3])
    ctx.set_source_rgb(*color)
    ctx.set_line_width(line_width)
    ctx.stroke()


def _draw_cloud(ctx, x, y, scale=1.0, opacity=0.9):
    # Transformasi translasi dan scaling untuk satu objek awan.
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.set_source_rgba(0.94, 0.95, 0.87, opacity)
    ctx.new_path()
    ctx.arc(-25, 8, 19, 0, math.tau)
    ctx.arc(0, -2, 25, 0, math.tau)
    ctx.arc(27, 7, 20, 0, math.tau)
    ctx.rectangle(-44, 7, 90, 23)
    ctx.fill()
    ctx.restore()


def _draw_sun(ctx, x, y, radius=31):
    ctx.save()
    ctx.set_source_rgba(0.98, 0.78, 0.40, 0.22)
    ctx.arc(x, y, radius * 1.55, 0, math.tau)
    ctx.fill()
    ctx.set_source_rgb(0.96, 0.75, 0.39)
    ctx.arc(x, y, radius, 0, math.tau)
    ctx.fill()
    ctx.restore()


def _draw_tree(ctx, x, y, scale=1.0, canopy=FOREST_DARK):
    """Pohon prosedural: batang dan beberapa lingkaran tajuk."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)

    # Batang
    ctx.set_source_rgb(0.34, 0.23, 0.16)
    ctx.rectangle(-4, -5, 8, 29)
    ctx.fill()

    # Tajuk pohon
    ctx.set_source_rgb(*canopy)
    ctx.arc(0, -27, 20, 0, math.tau)
    ctx.fill()
    ctx.set_source_rgb(0.30, 0.49, 0.30)
    ctx.arc(-10, -32, 12, 0, math.tau)
    ctx.arc(10, -37, 13, 0, math.tau)
    ctx.fill()
    ctx.restore()


def _draw_crop(ctx, x, y, scale=1.0, rotation=0.0):
    """Tanaman prosedural dengan transformasi translasi, scaling, dan rotasi."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rotation)
    ctx.scale(scale, scale)

    ctx.set_line_width(2.2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(0.25, 0.39, 0.21)
    ctx.move_to(0, 0)
    ctx.line_to(0, -22)
    ctx.stroke()

    # Daun dibuat menggunakan kurva Bezier.
    ctx.set_source_rgb(0.53, 0.68, 0.35)
    ctx.move_to(0, -8)
    ctx.curve_to(-16, -23, -22, -10, 0, -7)
    ctx.fill()
    ctx.move_to(0, -15)
    ctx.curve_to(15, -31, 22, -17, 0, -13)
    ctx.fill()
    ctx.restore()


def _draw_house(ctx, x, y, scale=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.set_source_rgb(0.84, 0.76, 0.62)
    ctx.rectangle(-18, -27, 36, 27)
    ctx.fill()
    _polygon(ctx, [(-23, -26), (0, -45), (23, -26)], (0.43, 0.28, 0.20))
    ctx.set_source_rgb(0.34, 0.24, 0.18)
    ctx.rectangle(-4, -15, 8, 15)
    ctx.fill()
    ctx.restore()


def _draw_shrub(ctx, x, y, scale=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.set_source_rgb(0.27, 0.43, 0.25)
    for dx, dy, radius in [(-8, -3, 10), (3, -8, 12), (13, -2, 9)]:
        ctx.arc(dx, dy, radius, 0, math.tau)
    ctx.fill()
    ctx.restore()


def _draw_rain(ctx, rain_level):
    """Jumlah garis hujan meningkat sesuai skor curah hujan."""
    if rain_level < 2:
        return
    count = (0, 24, 48, 76, 105)[max(0, min(4, rain_level - 1))]
    opacity = 0.25 + rain_level * 0.10
    ctx.save()
    ctx.set_line_width(1.5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(count):
        x = (i * 97 + 23) % 1000
        y = 118 + (i * 43) % 245
        # Rotasi lokal kecil pada setiap garis hujan.
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(-0.16)
        ctx.set_source_rgba(0.39, 0.58, 0.66, opacity)
        ctx.move_to(0, 0)
        ctx.line_to(-3, 14 + (i % 4) * 2)
        ctx.stroke()
        ctx.restore()
    ctx.restore()


def _draw_drainage(ctx, slope_level, rain_level):
    """Saluran permukaan sederhana; lebih terlihat saat hujan tinggi."""
    if rain_level < 3:
        return
    ctx.save()
    ctx.set_line_width(5 if slope_level >= 4 else 3)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(0.25, 0.48, 0.57, 0.78)
    ctx.move_to(680, 350)
    ctx.curve_to(755, 365, 820, 385, 900, 402)
    ctx.stroke()
    ctx.set_line_width(1.2)
    ctx.set_source_rgba(0.78, 0.89, 0.88, 0.8)
    ctx.move_to(680, 347)
    ctx.curve_to(755, 362, 820, 382, 900, 399)
    ctx.stroke()
    ctx.restore()


def _soil_palette(soil_score, soil_index=None):
    """Warna ilustratif kategori tanah, bukan representasi hasil uji laboratorium."""
    if soil_index is not None:
        palettes = [
            ((0.67, 0.52, 0.35), (0.52, 0.39, 0.28)),  # Aluvial/Gleisol
            ((0.58, 0.37, 0.25), (0.43, 0.29, 0.22)),  # Latosol
            ((0.64, 0.43, 0.29), (0.47, 0.32, 0.24)),  # Kambisol
            ((0.70, 0.43, 0.25), (0.52, 0.30, 0.20)),  # kelompok peka
            ((0.35, 0.25, 0.20), (0.25, 0.19, 0.16)),  # Organosol/Rensina
        ]
        return palettes[max(0, min(4, int(soil_index)))]
    palettes = [
        ((0.67, 0.52, 0.35), (0.52, 0.39, 0.28)),
        ((0.58, 0.37, 0.25), (0.43, 0.29, 0.22)),
        ((0.64, 0.43, 0.29), (0.47, 0.32, 0.24)),
        ((0.70, 0.43, 0.25), (0.52, 0.30, 0.20)),
        ((0.35, 0.25, 0.20), (0.25, 0.19, 0.16)),
    ]
    return palettes[max(0, min(4, int(soil_score) - 1))]


# ----------------------- SCENE GRAPH -----------------------
# Node-node berikut membentuk hierarki visual dan menentukan urutan rendering.

class SceneNode:
    def __init__(self, name, draw_function=None, children=None):
        self.name = name
        self.draw_function = draw_function
        self.children = children or []

    def render(self, ctx, state):
        ctx.save()
        if self.draw_function:
            self.draw_function(ctx, state)
        for child in self.children:
            child.render(ctx, state)
        ctx.restore()


def _draw_background(ctx, state):
    rain = state["curah_hujan"]
    ctx.set_source(cairo.LinearGradient(0, 0, 0, 600))
    sky = cairo.LinearGradient(0, 0, 0, 600)
    sky.add_color_stop_rgb(0, *SKY_TOP)
    sky.add_color_stop_rgb(1, *SKY_BOTTOM)
    ctx.set_source(sky)
    ctx.paint()

    if rain <= 2:
        _draw_sun(ctx, 835, 92, 30)
    cloud_opacity = 0.76 if rain >= 4 else 0.92
    _draw_cloud(ctx, 135, 105, 1.0, cloud_opacity)
    _draw_cloud(ctx, 410, 82, 0.84, cloud_opacity)
    _draw_cloud(ctx, 710, 112, 1.08, cloud_opacity)
    if rain >= 4:
        _draw_cloud(ctx, 900, 78, 0.75, cloud_opacity)


def _draw_hills(ctx, state):
    _polygon(ctx,
        [(0,330),(0,250),(150,190),(290,235),(440,175),
         (600,225),(760,170),(1000,220),(1000,600)],
        (0.49,0.62,0.49))
    _polygon(ctx,
        [(0,370),(130,290),(300,315),(470,250),(650,295),
         (820,235),(1000,270),(1000,600),(0,600)],
        (0.35,0.51,0.38))


def _draw_terrain(ctx, state):
    slope = state["kemiringan_lereng"]
    depth = state["kedalaman_tanah"]
    top_y = 365 - (slope - 1) * 31

    def surface(x):
        return 405 + (top_y - 405) * (x / 1000.0)

    thickness = 58 + (depth - 1) * 23
    soil_top, soil_deep = _soil_palette(
        state["jenis_tanah"], state.get("jenis_tanah_index")
    )

    # Lapisan batuan dasar.
    _polygon(ctx, [
        (0, surface(0)+155), (1000, surface(1000)+155),
        (1000, 600), (0, 600)
    ], ROCK)

    # Lapisan tanah bawah.
    _polygon(ctx, [
        (0, surface(0)+20+thickness),
        (1000, surface(1000)+20+thickness),
        (1000, surface(1000)+155),
        (0, surface(0)+155)
    ], soil_deep)

    # Lapisan tanah atas.
    _polygon(ctx, [
        (0, surface(0)+12), (1000, surface(1000)+12),
        (1000, surface(1000)+20+thickness),
        (0, surface(0)+20+thickness)
    ], soil_top)

    # Permukaan vegetasi.
    _polygon(ctx, [
        (0, surface(0)), (1000, surface(1000)),
        (1000, surface(1000)+13), (0, surface(0)+13)
    ], (0.27,0.41,0.25))

    # Tekstur tanah deterministik agar hasil stabil dan redraw ringan.
    for i in range(42):
        x = (i * 83 + 31) % 1000
        y = surface(x) + 35 + ((i * 29) % max(30, int(thickness + 55)))
        ctx.set_source_rgba(0.91, 0.72, 0.51, 0.30)
        ctx.arc(x, y, 1.3 + (i % 3) * 0.45, 0, math.tau)
        ctx.fill()

    # Batas lapisan digambar sebagai kurva Bezier.
    for offset in (31, 31 + thickness):
        _stroke_curve(ctx, [
            (0, surface(0)+offset),
            (300, surface(300)+offset-5),
            (700, surface(700)+offset+5),
            (1000, surface(1000)+offset)
        ], (0.25,0.18,0.13), 1.5)

    # Simpan fungsi surface untuk node vegetasi dan drainase.
    state["surface_fn"] = surface


def _draw_vegetation(ctx, state):
    land_score = state["penggunaan_lahan"]
    land_index = state.get("penggunaan_lahan_index")
    surface = state["surface_fn"]

    # Jika indeks kategori tersedia, kategori yang skornya sama tetap berbeda.
    if land_index is not None:
        category = int(land_index)
    else:
        category = None

    if category == 0 or (category is None and land_score == 1):
        for i in range(25):
            x = 20 + i * 40
            _draw_tree(ctx, x, surface(x)-3, 0.62 + (i % 3)*0.10)
    elif category == 1:
        for i in range(18):
            x = 30 + i * 53
            _draw_tree(ctx, x, surface(x)-2, 0.48 + (i % 3)*0.07,
                       canopy=(0.22,0.39,0.22))
            _draw_shrub(ctx, x+15, surface(x+15), 0.48)
    elif category == 2 or (category is None and land_score == 2):
        for i in range(27):
            x = 20 + i * 37
            _draw_shrub(ctx, x, surface(x), 0.65 + (i % 3)*0.08)
    elif category == 3 or (category is None and land_score == 3):
        for x in (390, 510, 630, 750, 870, 950):
            _draw_house(ctx, x, surface(x), 0.88)
        for x in (340, 570, 800):
            _draw_tree(ctx, x, surface(x)-2, 0.55)
    elif category in (4, 5) or (category is None and land_score == 4):
        # Sawah dibuat berupa petak berbaris; tegalan berupa tanaman terpisah.
        if category == 4:
            for row in range(3):
                for col in range(13):
                    x = 35 + col * 72
                    y = surface(x) - 5 + row * 13
                    ctx.set_source_rgba(0.40, 0.61, 0.48, 0.55)
                    ctx.rectangle(x-8, y+3, 52, 5)
                    ctx.fill()
        else:
            for row in range(3):
                for col in range(16):
                    x = 25 + col * 61
                    y = surface(x) - 5 + row * 14
                    _draw_crop(ctx, x, y, 0.70, rotation=(-0.08 if col % 2 else 0.08))
    else:
        # Lahan terbuka: minim vegetasi, permukaan tanah lebih terlihat.
        for i in range(32):
            x = 370 + (i * 19) % 600
            y = surface(x) + 3 + (i % 4) * 2
            ctx.set_source_rgba(0.28, 0.20, 0.14, 0.55)
            ctx.arc(x, y, 1.5, 0, math.tau)
            ctx.fill()


def _draw_water(ctx, state):
    _draw_rain(ctx, state["curah_hujan"])
    _draw_drainage(ctx, state["kemiringan_lereng"], state["curah_hujan"])


def _draw_overlay(ctx, state):
    ctx.set_source_rgba(0.10, 0.22, 0.16, 0.82)
    ctx.rectangle(20, 18, 225, 48)
    ctx.fill()
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(17)
    ctx.set_source_rgb(0.96, 0.94, 0.85)
    ctx.move_to(34, 40)
    ctx.show_text("TERRASAFE")
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(9)
    ctx.move_to(34, 55)
    ctx.show_text("LANDSCAPE SIMULATION")


def _build_scene_graph():
    return SceneNode("TerraSafe Scene", children=[
        SceneNode("Background", _draw_background),
        SceneNode("Terrain and Hills", _draw_hills, children=[
            SceneNode("Soil Layers", _draw_terrain)
        ]),
        SceneNode("Vegetation", _draw_vegetation),
        SceneNode("Water System", _draw_water),
        SceneNode("Information Overlay", _draw_overlay),
    ])


_SCENE = _build_scene_graph()


def draw_scene(ctx, width, height, values=None):
    """Entry point yang kompatibel dengan ui/simulation.py saat ini."""
    if width <= 0 or height <= 0:
        return

    state = {
        "kedalaman_tanah": 3,
        "curah_hujan": 3,
        "kemiringan_lereng": 3,
        "jenis_tanah": 3,
        "penggunaan_lahan": 3,
    }
    if values:
        state.update(values)

    # Nilai skor dibatasi 1-5 untuk menjaga indeks dan geometri tetap valid.
    for key in ("kedalaman_tanah", "curah_hujan",
                "kemiringan_lereng", "jenis_tanah",
                "penggunaan_lahan"):
        state[key] = max(1, min(5, int(state[key])))

    ctx.save()
    ctx.scale(width / 1000.0, height / 600.0)
    _SCENE.render(ctx, state)
    ctx.restore()

class SceneAnimator:
    """Mengelola animasi bertahap (lerp) dan gerakan hujan/lereng berbasis parameter."""

    def __init__(self, initial_values=None):
        base = {
            "kedalaman_tanah": 3.0,
            "curah_hujan": 3.0,
            "kemiringan_lereng": 3.0,
            "jenis_tanah": 3.0,
            "penggunaan_lahan": 3.0,
            "geser": 0.0,
        }
        if initial_values:
            for k in ("kedalaman_tanah", "curah_hujan", "kemiringan_lereng", "jenis_tanah", "penggunaan_lahan"):
                if k in initial_values:
                    base[k] = float(initial_values[k])

        self.cur = dict(base)
        self.dst = dict(base)
        self.rain_phase = 0.0
        self.extra = {}

    def set_targets(self, values: dict, score: float = 0.0):
        for k in ("kedalaman_tanah", "curah_hujan", "kemiringan_lereng", "jenis_tanah", "penggunaan_lahan"):
            if k in values:
                self.dst[k] = float(max(1, min(5, values[k])))
        for idx_key in ("jenis_tanah_index", "penggunaan_lahan_index"):
            if idx_key in values:
                self.extra[idx_key] = values[idx_key]

        # Efek pergeseran/longsor meningkat saat skor risiko tinggi
        self.dst["geser"] = max(0.0, min(1.0, (float(score) - 3.6) / 1.4))

    def reset(self, values=None):
        self.set_targets(values or {"kedalaman_tanah": 3, "curah_hujan": 3, "kemiringan_lereng": 3, "jenis_tanah": 3, "penggunaan_lahan": 3}, 0.0)
        self.cur = dict(self.dst)
        self.cur["geser"] = 0.0
        self.rain_phase = 0.0

    def step(self, dt: float = 1.0 / 30.0):
        speed = min(1.0, dt * 5.0)
        for key in ("kedalaman_tanah", "curah_hujan", "kemiringan_lereng", "jenis_tanah", "penggunaan_lahan", "geser"):
            self.cur[key] += (self.dst[key] - self.cur[key]) * speed

        # Gerakan hujan kontinu sesuai tingkat curah hujan
        rain_speed = 45.0 + max(0.0, self.cur["curah_hujan"] - 1.0) * 55.0
        self.rain_phase = (self.rain_phase + rain_speed * dt) % 245.0

    def draw(self, ctx, width, height):
        if width <= 0 or height <= 0:
            return

        state = {
            "kedalaman_tanah": max(1, min(5, int(round(self.cur["kedalaman_tanah"])))),
            "curah_hujan": max(1, min(5, int(round(self.cur["curah_hujan"])))),
            "kemiringan_lereng": max(1, min(5, int(round(self.cur["kemiringan_lereng"])))),
            "jenis_tanah": max(1, min(5, int(round(self.cur["jenis_tanah"])))),
            "penggunaan_lahan": max(1, min(5, int(round(self.cur["penggunaan_lahan"])))),
        }
        state.update(self.extra)

        ctx.save()
        ctx.scale(width / 1000.0, height / 600.0)

        # Pergeseran/ketidakstabilan lereng halus saat skor tinggi
        slide_x = self.cur["geser"] * 24.0
        slide_y = self.cur["geser"] * 18.0
        ctx.save()
        ctx.translate(slide_x, slide_y)
        _SCENE.render(ctx, state)
        ctx.restore()

        # Lapisan butiran hujan animasi kontinu
        if self.cur["curah_hujan"] > 1.15:
            drops = int(18 + (self.cur["curah_hujan"] - 1.0) * 20)
            ctx.set_line_width(2.0)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for i in range(drops):
                x = (i * 97 + 23) % 1000
                y = 118 + ((i * 43 + self.rain_phase) % 245)
                ctx.save()
                ctx.translate(x, y)
                ctx.rotate(-0.16)
                ctx.set_source_rgba(0.32, 0.56, 0.72, 0.55)
                ctx.move_to(0, 0)
                ctx.line_to(-4, 16)
                ctx.stroke()
                ctx.restore()

        ctx.restore()