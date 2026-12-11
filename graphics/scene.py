import math
import cairo

from graphics.mitigation import draw_drainage, draw_added_vegetation
from graphics.hierarchy import SceneNode


def _polygon(ctx, points, color):
    ctx.new_path()
    ctx.move_to(*points[0])
    for x, y in points[1:]:
        ctx.line_to(x, y)
    ctx.close_path()
    ctx.set_source_rgb(*color)
    ctx.fill()


def _draw_rocks(ctx, surf_y, flow=0.0):
    """Menggambar batu di dalam lapisan tanah dengan gerak yang sama seperti tanah."""
    # base_x = posisi awal batu, depth_offset = kedalaman dari permukaan,
    # scale = ukuran batu. Jarak antarposisi dibuat tetap agar batu tidak bertabrakan.
    rocks = [
        (175, 66, 1.80),
        (365, 88, 0.85),
        (590, 99, 1.10),
        (830, 110, 2.55),
    ]

    for base_x, depth_offset, scale in rocks:
        # Semua batu memakai flow yang sama dengan tekstur tanah dan objek lahan.
        # Ketika keluar dari kiri, modulo membuatnya muncul kembali dari kanan.
        x = _slope_wrap(base_x - flow)
        # Batu tetap tertanam pada kedalaman yang sama di bawah permukaan tanah.
        y = surf_y(x) + depth_offset

        # Bentuk utama batu.
        _polygon(ctx, [
            (x - 22 * scale, y + 4 * scale),
            (x - 19 * scale, y - 7 * scale),
            (x - 8 * scale, y - 15 * scale),
            (x + 8 * scale, y - 14 * scale),
            (x + 21 * scale, y - 4 * scale),
            (x + 18 * scale, y + 7 * scale),
            (x + 3 * scale, y + 11 * scale),
            (x - 13 * scale, y + 9 * scale),
        ], (0.38, 0.39, 0.36))

        # Sisi terang untuk memberi kesan bentuk batu.
        _polygon(ctx, [
            (x - 16 * scale, y - 6 * scale),
            (x - 7 * scale, y - 13 * scale),
            (x + 5 * scale, y - 12 * scale),
            (x - 2 * scale, y - 5 * scale),
        ], (0.57, 0.57, 0.51))


def _draw_tree(ctx, x, y, scale=1.0, canopy_rgb=(0.15, 0.36, 0.21)):
    """Pohon hierarkis: node induk memiliki batang dan tajuk sebagai anak."""
    def draw_trunk(c):
        c.set_source_rgb(0.34, 0.23, 0.16)
        c.rectangle(-3.5, -18, 7, 18)
        c.fill()

    def draw_leaf(c, cx, cy, radius):
        c.set_source_rgb(*canopy_rgb)
        c.arc(cx, cy, radius, 0, math.tau)
        c.fill()

    tree = SceneNode(x, y, scale)
    tree.add_child(SceneNode(draw=draw_trunk))

    canopy = tree.add_child(SceneNode(0, -25))
    canopy.add_child(SceneNode(draw=lambda c: draw_leaf(c, 0, 0, 15)))
    canopy.add_child(SceneNode(draw=lambda c: draw_leaf(c, -9, 6, 10)))
    canopy.add_child(SceneNode(draw=lambda c: draw_leaf(c, 9, 6, 10)))
    tree.render(ctx)


def _draw_shrub(ctx, x, y, scale=1.0):
    """Semak hierarkis: node induk berisi tiga bagian tajuk."""
    shrub = SceneNode(x, y, scale)
    for dx, dy, radius in [(-8, -3, 9), (0, -8, 11), (8, -3, 9)]:
        def draw_part(c, px=dx, py=dy, r=radius):
            c.set_source_rgb(0.24, 0.44, 0.23)
            c.arc(px, py, r, 0, math.tau)
            c.fill()
        shrub.add_child(SceneNode(draw=draw_part))
    shrub.render(ctx)


def _draw_house(ctx, x, y, scale=1.0):
    """Rumah hierarkis: badan, atap, dan pintu menjadi anak node rumah."""
    def draw_body(c):
        c.set_source_rgb(0.86, 0.78, 0.64)
        c.rectangle(-16, -22, 32, 22)
        c.fill()

    def draw_roof(c):
        _polygon(c, [(-20, -22), (0, -37), (20, -22)], (0.48, 0.27, 0.18))

    def draw_door(c):
        c.set_source_rgb(0.32, 0.22, 0.16)
        c.rectangle(-4, -12, 8, 12)
        c.fill()

    house = SceneNode(x, y, scale)
    house.add_child(SceneNode(draw=draw_body))
    house.add_child(SceneNode(draw=draw_roof))
    house.add_child(SceneNode(draw=draw_door))
    house.render(ctx)


def _draw_crop(ctx, x, y, scale=1.0):
    """Tanaman hierarkis: batang dan dua daun berada di bawah node tanaman."""
    def draw_stem(c):
        c.set_line_width(2.2)
        c.set_source_rgb(0.24, 0.42, 0.19)
        c.move_to(0, 0)
        c.line_to(0, -18)
        c.stroke()

    def draw_leaf(c, cx, cy):
        c.set_source_rgb(0.54, 0.70, 0.30)
        c.arc(cx, cy, 5.5, 0, math.tau)
        c.fill()

    crop = SceneNode(x, y, scale)
    crop.add_child(SceneNode(draw=draw_stem))
    leaves = crop.add_child(SceneNode(0, 0))
    leaves.add_child(SceneNode(draw=lambda c: draw_leaf(c, -5, -13)))
    leaves.add_child(SceneNode(draw=lambda c: draw_leaf(c, 5, -16)))
    crop.render(ctx)


def _slope_wrap(x, span=1080.0):
    # Mengulang posisi di sepanjang bidang miring lereng (-40 s.d. 1040) tanpa lompat
    return -40.0 + ((x + 40.0) % span)


def _draw_land_use(ctx, land_score, land_index, surf_y, flow):
    idx = int(land_index) if land_index is not None else None
    if idx is None:
        fallback = {1: 0, 2: 2, 3: 3, 4: 5, 5: 6}
        idx = fallback.get(int(round(land_score)), 5)

    # Setiap objek bergerak menyusuri bidang miring (x bergeser ke kiri, y selalu terkunci di surf_y(x))
    if idx == 0:  # Hutan
        for i in range(18):
            x = _slope_wrap(30 + i * 60 - flow)
            _draw_tree(ctx, x, surf_y(x), 0.85 + (i % 3) * 0.12, (0.12, 0.31, 0.18))
    elif idx == 1:  # Kebun
        for i in range(12):
            x = _slope_wrap(45 + i * 90 - flow)
            _draw_tree(ctx, x, surf_y(x), 0.75, (0.20, 0.44, 0.22))
            cx = _slope_wrap(x + 30)
            _draw_crop(ctx, cx, surf_y(cx) + 2, 0.8)
    elif idx == 2:  # Semak belukar
        for i in range(22):
            x = _slope_wrap(20 + i * 49 - flow)
            _draw_shrub(ctx, x, surf_y(x), 0.85 + (i % 3) * 0.12)
    elif idx == 3:  # Permukiman
        for base_x in (110, 326, 542, 758, 974):
            x = _slope_wrap(base_x - flow)
            _draw_house(ctx, x, surf_y(x), 0.92)
            tx = _slope_wrap(x + 108)
            _draw_tree(ctx, tx, surf_y(tx), 0.65)
    elif idx == 4:  # Sawah irigasi
        for row in range(3):
            for col in range(12):
                x = _slope_wrap(30 + col * 90 - flow)
                y = surf_y(x) + 3 + row * 10
                ctx.set_source_rgba(0.36, 0.62, 0.56, 0.65)
                ctx.rectangle(x - 14, y, 56, 5)
                ctx.fill()
                _draw_crop(ctx, x, y + 1, 0.65)
    elif idx == 5:  # Tegalan
        for row in range(3):
            for col in range(15):
                x = _slope_wrap(30 + col * 72 - flow)
                y = surf_y(x) + 2 + row * 11
                _draw_crop(ctx, x, y, 0.85)
    else:  # Lahan terbuka (6)
        for i in range(14):
            x = _slope_wrap(50 + i * 77 - flow)
            y = surf_y(x) + 4
            ctx.set_source_rgba(0.35, 0.24, 0.16, 0.55)
            ctx.arc(x, y, 2.5, 0, math.tau)
            ctx.fill()


def _draw_rain(ctx, rain_level, phase, active):
    """Menggambar hujan yang tersebar penuh di area visualisasi saat simulasi aktif."""
    if not active:
        return

    level = max(1.0, min(5.0, float(rain_level)))
    count = int(42 + (level - 1.0) * 32)
    length = 13.0 + (level - 1.0) * 3.5
    opacity = min(0.88, 0.38 + (level - 1.0) * 0.12)
    vertical_spacing = 600.0 / count

    ctx.save()
    ctx.set_line_width(1.5 + (level - 1.0) * 0.35)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(0.25, 0.51, 0.76, opacity)

    for i in range(count):
        x = (i * 137.0 + 19.0 + phase * 0.25) % 1000.0
        y = (i * vertical_spacing + phase) % 600.0

        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(-0.18 - (level - 1.0) * 0.025)
        ctx.move_to(0, 0)
        ctx.line_to(-3.5, length + (i % 4))
        ctx.stroke()
        ctx.restore()

    ctx.restore()


def _draw_sun(ctx):
    """Matahari tetap pada posisi yang sama di langit."""
    ctx.save()
    ctx.set_source_rgba(1.0, 0.78, 0.25, 0.22)
    ctx.arc(850, 88, 39, 0, math.tau)
    ctx.fill()
    ctx.set_source_rgb(1.0, 0.78, 0.25)
    ctx.arc(850, 88, 27, 0, math.tau)
    ctx.fill()
    ctx.restore()


def _draw_cloud(ctx, x, y, scale=1.0):
    """Awan hierarkis: tiga gumpalan dan bidang bawah menjadi anak node awan."""
    def draw_circle(c, cx, cy, radius):
        c.set_source_rgba(0.97, 0.99, 0.98, 0.94)
        c.arc(cx, cy, radius, 0, math.tau)
        c.fill()

    def draw_base(c):
        c.set_source_rgba(0.97, 0.99, 0.98, 0.94)
        c.rectangle(-22, 1, 37, 17)
        c.fill()

    cloud = SceneNode(x, y, scale)
    cloud.add_child(SceneNode(draw=lambda c: draw_circle(c, -22, 3, 15)))
    cloud.add_child(SceneNode(draw=lambda c: draw_circle(c, -5, -7, 19)))
    cloud.add_child(SceneNode(draw=lambda c: draw_circle(c, 15, 1, 16)))
    cloud.add_child(SceneNode(draw=draw_base))
    cloud.render(ctx)


def _draw_clouds(ctx, cloud_phase):
    """Tiga awan bergerak perlahan dengan kecepatan mandiri."""
    clouds = [
        (125, 105, 0.90, 0.16),
        (430, 72, 0.72, 0.11),
        (690, 145, 1.00, 0.13),
    ]
    for base_x, y, scale, speed_factor in clouds:
        x = (base_x + cloud_phase * speed_factor) % 1160 - 80
        _draw_cloud(ctx, x, y, scale)


def _draw_scene(ctx, st, active):
    slope = st["kemiringan_lereng"]
    depth = st["kedalaman_tanah"]
    soil = st["jenis_tanah"]
    land = st["penggunaan_lahan"]
    flow = st["flow"] if active else 0.0

    sky = cairo.LinearGradient(0, 0, 0, 600)
    sky.add_color_stop_rgb(0, 0.66, 0.79, 0.76)
    sky.add_color_stop_rgb(1, 0.94, 0.89, 0.76)
    ctx.set_source(sky)
    ctx.paint()

    # Elemen langit: matahari diam dan awan bergerak perlahan.
    _draw_sun(ctx)
    _draw_clouds(ctx, st["cloud_phase"])

    # Nilai kemiringan 1 menghasilkan permukaan benar-benar datar.
    # Semakin tinggi nilainya, semakin tinggi sisi kanan lereng.
    top_y = 415 - (slope - 1.0) * 30.0

    def surf_y(x):
        return 415 + (top_y - 415) * (x / 1000.0)

    thickness = 48.0 + (depth - 1.0) * 22.0
    soil_colors = [
        (0.67, 0.52, 0.35),
        (0.58, 0.37, 0.25),
        (0.64, 0.43, 0.29),
        (0.70, 0.43, 0.25),
        (0.35, 0.25, 0.20),
    ]
    soil_rgb = soil_colors[max(0, min(4, int(round(soil)) - 1))]

    # Lapisan tanah utama (cokelat muda/sesuai jenis tanah) menutup sampai batas bawah 600
    _polygon(ctx, [
        (-80, surf_y(-80)),
        (1080, surf_y(1080)),
        (1080, 600),
        (-80, 600),
    ], soil_rgb)

    # Batu besar berada di dalam lapisan tanah untuk jenis tanah dengan skor 4.
    # Saat longsor, batu ikut bergeser bersama flow lapisan tanah.
    if int(round(soil)) == 4:
        _draw_rocks(ctx, surf_y, flow)

    # BAGIANNYA MAYSA: Drainase digambar sebelum lapisan hijau atas agar ujung atasnya
    # berada di balik permukaan tanah hijau dan ujung bawahnya tidak menonjol keluar.
    drain_active = st.get("mitigation_mode", "none") in ("drainage", "both")
    draw_drainage(ctx, surf_y, enabled=drain_active, flow_phase=st.get("drain_flow_phase", 0.0))

    # Lapisan permukaan tanah paling atas (warna hijau)
    _polygon(ctx, [
        (-80, surf_y(-80)),
        (1080, surf_y(1080)),
        (1080, surf_y(1080) + 12),
        (-80, surf_y(-80) + 12),
    ], (0.27, 0.45, 0.25))

    # Tekstur butiran tanah bergerak menyusuri bidang miring lereng secara kontinu
    for i in range(75):
        bx = _slope_wrap((i * 89 + 27) - flow)
        by = surf_y(bx) + 20 + ((i * 31) % max(25, int(thickness + 95)))
        ctx.set_source_rgba(0.18, 0.11, 0.07, 0.45)
        ctx.arc(bx, by, 2.2 + (i % 3) * 0.8, 0, math.tau)
        ctx.fill()

    # Objek di permukaan bergerak menyusuri lereng & selalu menempel tepat di atas surf_y(x)
    _draw_land_use(ctx, land, st.get("penggunaan_lahan_index"), surf_y, flow)

    # BAGIANNYA MAYSA: Vegetasi tambahan mitigasi di permukaan lereng
    veg_active = st.get("mitigation_mode", "none") in ("vegetation", "both")
    draw_added_vegetation(
        ctx,
        surf_y,
        flow=flow,
        enabled=veg_active,
        anim_progress=st.get("veg_anim_progress", 1.0),
    )

    # Hujan digambar paling depan agar terlihat di atas lereng, vegetasi, dan drainase.
    _draw_rain(ctx, st["curah_hujan"], st["phase"], st["running"])


class SceneAnimator:
    def __init__(self, initial_values=None):
        base = {
            "kedalaman_tanah": 3.0,
            "curah_hujan": 3.0,
            "kemiringan_lereng": 3.0,
            "jenis_tanah": 3.0,
            "penggunaan_lahan": 3.0,
        }
        if initial_values:
            for k in ("kedalaman_tanah", "curah_hujan", "kemiringan_lereng", "jenis_tanah", "penggunaan_lahan"):
                if k in initial_values:
                    base[k] = float(initial_values[k])
        self.cur = dict(base)
        self.dst = dict(base)
        self.extra = {}
        self.phase = 0.0
        self.cloud_phase = 0.0
        self.running = False
        self.sim_active = False
        self.flow = 0.0
        self.flow_speed = 0.0
        self.active = False

        # BAGIANNYA MAYSA: State mode mitigasi & progres animasi vegetasi/aliran drainase
        self.mitigation_mode = "none"
        self.veg_anim_progress = 0.0
        self.drain_flow_phase = 0.0

    def set_targets(
        self,
        values: dict,
        score: float = 0.0,
        risk_category: str = "Rendah",
        enable_landslide: bool = False,
        mitigation_mode: str = "none",  # BAGIANNYA MAYSA
    ):
        """
        Memperbarui target visualisasi.
        Seluruh perubahan & animasi visualisasi hanya berjalan saat simulasi aktif.
        """
        for k in (
            "kedalaman_tanah",
            "curah_hujan",
            "kemiringan_lereng",
            "jenis_tanah",
            "penggunaan_lahan",
        ):
            if k in values:
                self.dst[k] = float(max(1, min(5, values[k])))

        if "penggunaan_lahan_index" in values:
            self.extra["penggunaan_lahan_index"] = values["penggunaan_lahan_index"]

        self.mitigation_mode = mitigation_mode or "none"
        self.sim_active = bool(enable_landslide)
        self.active = bool(enable_landslide and risk_category == "Sangat Tinggi")
        self.running = self.sim_active

        if self.active:
            risk = max(0.2, min(1.0, (float(score) - 1.5) / 3.5))
            self.flow_speed = 24.0 + risk * 60.0
        else:
            self.flow_speed = 0.0
            self.flow = 0.0

    def pause(self):
        """Menghentikan seluruh gerakan sampai simulasi dijalankan kembali."""
        self.running = False

    def step(self, dt: float = 1.0 / 30.0):
        if not (self.running and self.sim_active):
            return

        safe_dt = min(float(dt), 0.05)

        # Perubahan bentuk/parameter lereng hanya berjalan saat simulasi aktif.
        rate = min(1.0, safe_dt * 3.5)
        for k in (
            "kedalaman_tanah",
            "curah_hujan",
            "kemiringan_lereng",
            "jenis_tanah",
            "penggunaan_lahan",
        ):
            self.cur[k] += (self.dst[k] - self.cur[k]) * rate

        self.cloud_phase += 20.0 * safe_dt

        if self.active:
            self.flow = (self.flow + self.flow_speed * safe_dt) % 1080.0
        else:
            self.flow = 0.0

        # BAGIANNYA MAYSA: Animasi kemunculan vegetasi & aliran air drainase
        veg_target = 1.0 if self.mitigation_mode in ("vegetation", "both") else 0.0
        self.veg_anim_progress += (veg_target - self.veg_anim_progress) * min(1.0, safe_dt * 4.0)

        if self.mitigation_mode in ("drainage", "both"):
            self.drain_flow_phase = (self.drain_flow_phase + safe_dt * 0.65) % 1.0

        # Kecepatan hujan mengikuti nilai curah hujan yang dipilih pengguna.
        rain_speed = 45.0 + max(0.0, self.cur["curah_hujan"] - 1.0) * 85.0
        self.phase = (self.phase + rain_speed * safe_dt) % 600.0

    def draw(self, ctx, width, height):
        if width <= 0 or height <= 0:
            return
        ctx.save()
        # Pertahankan rasio 1000:600 agar ilustrasi tetap landscape dan tidak gepeng.
        scale = min(width / 1000.0, height / 600.0)
        offset_x = (width - 1000.0 * scale) / 2.0
        offset_y = (height - 600.0 * scale) / 2.0
        ctx.translate(offset_x, offset_y)
        ctx.scale(scale, scale)

        # Potong gambar tepat di batas area virtual 1000x600 agar tidak keluar bingkai
        ctx.rectangle(0.0, 0.0, 1000.0, 600.0)
        ctx.clip()

        state = {
            **self.cur,
            **self.extra,
            "phase": self.phase,
            "cloud_phase": self.cloud_phase,
            "running": self.running and self.sim_active,
            "flow": self.flow,
            # BAGIANNYA MAYSA: Kirim data mitigasi ke _draw_scene
            "mitigation_mode": self.mitigation_mode,
            "veg_anim_progress": self.veg_anim_progress,
            "drain_flow_phase": self.drain_flow_phase,
        }
        _draw_scene(ctx, state, self.active)
        ctx.restore()