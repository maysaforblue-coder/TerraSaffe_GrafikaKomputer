import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from ui.home import create_home_page
from ui.simulation import create_simulation_page


class TerraSafeApp(Gtk.Application):

    def __init__(self):
        super().__init__(application_id="com.terrasafe.simulasi")

    def do_activate(self):
        window = Gtk.ApplicationWindow(application=self)

        window.set_title("TerraSafe - Simulasi Tanah Longsor")
        window.set_default_size(1000, 650)
        window.set_position(Gtk.WindowPosition.CENTER)

        stack = Gtk.Stack()
        stack.set_transition_type(
            Gtk.StackTransitionType.SLIDE_LEFT_RIGHT
        )
        stack.set_transition_duration(300)

        halaman_home = create_home_page(stack)
        halaman_simulasi = create_simulation_page(stack)

        stack.add_named(halaman_home, "home")
        stack.add_named(halaman_simulasi, "simulasi")

        window.add(stack)
        window.show_all()


if __name__ == "__main__":
    aplikasi = TerraSafeApp()
    aplikasi.run(None)