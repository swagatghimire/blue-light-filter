#!/usr/bin/env python3
"""Persistent GUI menu for Redshift color temperature (no terminal)."""
import json
import os
import subprocess
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

PRESETS = [("Off", 6500), ("Mild", 5200), ("Medium", 4200), ("Warm", 3300), ("Extra Warm", 2600)]
CONFIG = os.path.expanduser("~/.config/blue-light-filter/config.json")


def load_config():
    try:
        with open(CONFIG) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_config(cfg):
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    with open(CONFIG, "w") as f:
        json.dump(cfg, f, indent=2)


def run(*args):
    return subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)


def ensure_redshift_conf():
    path = os.path.expanduser("~/.config/redshift.conf")
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write("[redshift]\nadjustment-method=randr\n")


def stop_daemon():
    for name in ("redshift-gtk", "redshift"):
        subprocess.run(["pkill", "-x", name],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)


def apply_temp(kelvin):
    stop_daemon()
    if kelvin >= 6500:
        run("redshift", "-x")
    else:
        run("redshift", "-P", "-O", str(kelvin))
    cfg = load_config()
    cfg["last"] = kelvin
    save_config(cfg)


class BlueLightWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="Blue Light Filter")
        self.set_default_size(340, 300)
        self.set_border_width(14)
        self.timer = None
        self.cfg = load_config()

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.add(box)

        self.status = Gtk.Label(label="Pick a preset or drag the slider")
        box.pack_start(self.status, False, False, 0)

        box.pack_start(Gtk.Label(label="Default presets", halign=Gtk.Align.START), False, False, 0)
        self.presets_box = Gtk.Grid(row_spacing=6, column_spacing=6, halign=Gtk.Align.CENTER)
        box.pack_start(self.presets_box, False, False, 0)
        for i, (name, kelvin) in enumerate(PRESETS):
            self.add_preset_button(name, kelvin, i)

        self.custom_label = Gtk.Label(label="Custom presets (Save as…)", halign=Gtk.Align.START)
        box.pack_start(self.custom_label, False, False, 0)
        self.custom_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.pack_start(self.custom_box, False, False, 0)

        self.scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 2500, 6500, 100)
        self.scale.set_value(self.cfg.get("last", 4200))
        self.scale.set_digits(0)
        self.scale.connect("value-changed", self.on_scale_changed)
        box.pack_start(self.scale, False, False, 0)

        actions = Gtk.Box(spacing=6)
        save_btn = Gtk.Button(label="Save as preset…")
        save_btn.connect("clicked", self.on_save_as)
        auto = Gtk.Button(label="Auto schedule")
        auto.connect("clicked", self.on_auto)
        exit_btn = Gtk.Button(label="Exit")
        exit_btn.connect("clicked", lambda _: Gtk.main_quit())
        for b in (save_btn, auto, exit_btn):
            actions.pack_start(b, True, True, 0)
        box.pack_start(actions, False, False, 0)

        self.icon = Gtk.StatusIcon.new_from_icon_name("redshift")
        self.icon.set_tooltip_text("Blue Light Filter")
        self.icon.connect("activate", lambda _: self.present())

        self.connect("delete-event", self.on_close)
        self.render_custom()
        last = self.cfg.get("last")
        if last is not None:
            apply_temp(last)
            self.status.set_text(f"Restored {last} K")

    def add_preset_button(self, name, kelvin, index):
        btn = Gtk.Button(label=name)
        btn.connect("clicked", lambda _: self.set_kelvin(kelvin))
        self.presets_box.attach(btn, index % 2, index // 2, 1, 1)

    def render_custom(self):
        for child in self.custom_box.get_children():
            self.custom_box.remove(child)
            child.destroy()
        presets = self.cfg.get("presets", {})
        row = None
        for i, (name, kelvin) in enumerate(presets.items()):
            if i % 3 == 0:
                row = Gtk.Box(spacing=4)
                self.custom_box.pack_start(row, False, False, 0)
            btn = Gtk.Button(label=f"{name} ({kelvin}K)")
            btn.connect("clicked", lambda _, k=kelvin: self.set_kelvin(k))
            row.pack_start(btn, True, True, 0)

    def on_scale_changed(self, scale):
        self.status.set_text(f"{int(scale.get_value())} K")
        if self.timer:
            GLib.source_remove(self.timer)
        self.timer = GLib.timeout_add(200, self.apply_scale)

    def apply_scale(self):
        self.timer = None
        apply_temp(int(self.scale.get_value()))
        return False

    def set_kelvin(self, kelvin):
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = None
        self.scale.set_value(kelvin)
        apply_temp(kelvin)
        self.status.set_text("Off (normal colors)" if kelvin >= 6500 else f"{kelvin} K applied")

    def on_save_as(self, _btn):
        dialog = Gtk.Dialog(title="Save Color Preset", transient_for=self, flags=0)
        dialog.add_buttons("Cancel", Gtk.ResponseType.CANCEL, "Save", Gtk.ResponseType.OK)
        entry = Gtk.Entry()
        entry.set_text(f"Custom {int(self.scale.get_value())}K")
        dialog.get_content_area().pack_start(entry, False, False, 8)
        dialog.show_all()
        if dialog.run() == Gtk.ResponseType.OK:
            name = entry.get_text().strip()
            if name:
                self.cfg.setdefault("presets", {})[name] = int(self.scale.get_value())
                save_config(self.cfg)
                self.render_custom()
                self.status.set_text(f"Saved preset '{name}'")
        dialog.destroy()

    def on_auto(self, _btn):
        stop_daemon()
        subprocess.Popen(["redshift-gtk"], start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cfg = load_config()
        cfg.pop("last", None)
        save_config(cfg)
        self.status.set_text("Auto schedule running")

    def on_close(self, _widget, _event):
        self.hide()  # never close from the window X; use Exit button
        return True


if __name__ == "__main__":
    ensure_redshift_conf()
    win = BlueLightWindow()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
