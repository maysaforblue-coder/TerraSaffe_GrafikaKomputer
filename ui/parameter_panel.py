import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from logic.parameters import PARAMETERS, get_default_values


def create_parameter_panel(on_parameter_changed, initial_values=None):
    values = get_default_values()
    if initial_values:
        values.update(initial_values)

    panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    panel.set_margin_top(8); panel.set_margin_bottom(8)
    panel.set_margin_start(10); panel.set_margin_end(10)

    combo_boxes = {}
    grid = Gtk.Grid()
    grid.set_column_spacing(12)
    grid.set_row_spacing(11)
    panel.pack_start(grid, False, False, 0)

    for row, (key, data) in enumerate(PARAMETERS.items()):
        title = Gtk.Label(label=f"{data['nama']}  ·  {data['bobot']*100:.0f}%")
        title.set_xalign(0)
        title.get_style_context().add_class("parameter-label")
        combo = Gtk.ComboBoxText()
        combo.get_style_context().add_class("combo")
        active_index = 0
        for index, (category, score) in enumerate(data["kategori"]):
            combo.append_text(f"{category}  —  Skor {score}")
            if score == values[key] and active_index == 0:
                active_index = index
        combo.set_active(active_index)
        combo.set_hexpand(True)
        combo_boxes[key] = combo
        grid.attach(title, 0, row, 1, 1)
        grid.attach(combo, 1, row, 1, 1)

    def get_values():
        result = {}
        for key, combo in combo_boxes.items():
            index = combo.get_active()
            if index >= 0:
                result[key] = PARAMETERS[key]["kategori"][index][1]
        return result

    def changed(_combo):
        on_parameter_changed(get_values())

    for combo in combo_boxes.values():
        combo.connect("changed", changed)

    return panel
