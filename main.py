import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

from ui.home import create_home_page
from ui.simulation import create_simulation_page


CSS = """
* {
    font-family: 'Segoe UI', 'Cantarell', sans-serif;
    font-size: 14px;
}
window, .app-bg { background: #f4f3ec; color: #26382d; }
.header { background: #173d2d; color: #f5f1e5; padding: 17px 28px; }
.brand { color: #f5f1e5; font-size: 21px; font-weight: 800; letter-spacing: 1.2px; }
.brand-sub { color: #c8d5c5; font-size: 11px; letter-spacing: 2px; }
.page { background: #f4f3ec; padding: 26px; }
.eyebrow { color: #71866f; font-size: 13px; font-weight: 800; letter-spacing: 1.7px; }
.heading { color: #203c2d; font-size: 32px; font-weight: 800; }
.subheading { color: #657568; font-size: 15px; }
.hero { background: #e5eadc; border-radius: 20px; padding: 34px; }
.hero-title { color: #173d2d; font-size: 48px; font-weight: 800; }
.hero-copy { color: #526456; font-size: 16px; }
.primary-btn button { background: #28583d; color: #ffffff; border: 0; border-radius: 9px; padding: 13px 24px; font-size: 15px; font-weight: 700; }
.primary-btn button:hover { background: #1d462f; }
.primary-btn button:disabled { background: #9aa99b; color: #f5f5f0; }
.secondary-btn button { background: #e5eadf; color: #28583d; border: 1px solid #cbd7c8; border-radius: 8px; padding: 9px 16px; font-size: 14px; }
.panel { background: #ffffff; border: 1px solid #e2e5dc; border-radius: 15px; padding: 20px; }
.panel-title { color: #294a35; font-size: 18px; font-weight: 800; }
.muted { color: #68766b; font-size: 14px; }
.metric { background: #edf2e9; border-radius: 11px; padding: 15px; }
.metric-value { color: #214b33; font-size: 30px; font-weight: 800; }
.metric-label { color: #718075; font-size: 12px; font-weight: 700; letter-spacing: 1px; }
.parameter-label { color: #354b3b; font-size: 14px; font-weight: 700; }
.combo { min-height: 42px; font-size: 14px; }
.step-pill { background: #e5eadf; color: #31583d; border-radius: 12px; padding: 8px 12px; font-size: 12px; font-weight: 700; }
"""


def apply_styles():
    provider = Gtk.CssProvider()
    provider.load_from_data(CSS.encode("utf-8"))

    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(),
        provider,
        Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
    )


class TerraSafeApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="com.terrasafe.simulasi")

    def do_activate(self):
        apply_styles()

        window = Gtk.ApplicationWindow(application=self)
        window.set_title("TerraSafe | Simulasi Lingkungan Lereng")

        screen = Gdk.Screen.get_default()
        if screen is not None:
            win_w = min(1152, int(screen.get_width() * 0.85))
            win_h = min(680, int(screen.get_height() * 0.85))
        else:
            win_w, win_h = 1152, 680

        window.set_default_size(max(960, win_w), max(600, win_h))
        window.set_position(Gtk.WindowPosition.CENTER)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        root.get_style_context().add_class("app-bg")

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        header.get_style_context().add_class("header")

        brand_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        brand = Gtk.Label(label="TERRASAFE")
        brand.set_xalign(0)
        brand.get_style_context().add_class("brand")

        brand_box.pack_start(brand, False, False, 0)
        header.pack_start(brand_box, False, False, 0)

        location_label = Gtk.Label(label="SIMULASI EDUKASI  •  KECAMATAN SILO, JEMBER")
        header.pack_end(location_label, False, False, 0)

        root.pack_start(header, False, False, 0)

        stack = Gtk.Stack()
        stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        stack.set_transition_duration(180)

        home = create_home_page(stack)
        simulation = create_simulation_page(stack)

        stack.add_named(home, "home")
        stack.add_named(simulation, "simulasi")

        root.pack_start(stack, True, True, 0)
        window.add(root)
        window.show_all()

        stack.set_visible_child_name("home")


if __name__ == "__main__":
    app = TerraSafeApp()
    app.run(None)