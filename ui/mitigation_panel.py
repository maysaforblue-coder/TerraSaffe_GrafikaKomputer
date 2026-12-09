import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from logic.mitigation import MITIGATION_NONE, MITIGATION_OPTIONS


def create_mitigation_panel(on_apply_mitigation, on_back_to_params):
    panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)

    title = Gtk.Label(label="TINDAKAN MITIGASI", xalign=0)
    title.get_style_context().add_class("panel-title")

    hint = Gtk.Label(
        label="Pilih jenis mitigasi lalu klik Jalankan Mitigasi untuk memperbarui visual dan skor.",
        xalign=0,
    )
    hint.set_line_wrap(True)
    hint.get_style_context().add_class("muted")

    combo = Gtk.ComboBoxText()
    combo.get_style_context().add_class("combo")
    combo.set_hexpand(True)

    modes = []
    for mode_key, mode_label in MITIGATION_OPTIONS:
        combo.append_text(mode_label)
        modes.append(mode_key)

    combo.set_active(0)

    apply_btn = Gtk.Button(label="Jalankan Mitigasi")
    apply_btn.get_style_context().add_class("primary-btn")

    back_btn = Gtk.Button(label="← Kembali ke Parameter")
    back_btn.get_style_context().add_class("secondary-btn")

    def get_selected_mode():
        idx = combo.get_active()
        if 0 <= idx < len(modes):
            return modes[idx]
        return MITIGATION_NONE

    apply_btn.connect(
        "clicked",
        lambda _btn: on_apply_mitigation(get_selected_mode()) if callable(on_apply_mitigation) else None,
    )
    back_btn.connect(
        "clicked",
        lambda _btn: on_back_to_params() if callable(on_back_to_params) else None,
    )

    panel.pack_start(title, False, False, 0)
    panel.pack_start(hint, False, False, 0)
    panel.pack_start(combo, False, False, 0)
    panel.pack_start(apply_btn, False, False, 0)
    panel.pack_start(back_btn, False, False, 0)

    def set_selected_mode(mode):
        if mode in modes:
            combo.set_active(modes.index(mode))
        else:
            combo.set_active(0)

    panel.set_selected_mode = set_selected_mode
    panel.get_selected_mode = get_selected_mode
    return panel