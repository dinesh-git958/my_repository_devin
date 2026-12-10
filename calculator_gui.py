#!/usr/bin/env python3
"""GUI calculator application built with GTK 3 (PyGObject).

Run with:  ./calculator_gui.py   or   python3 calculator_gui.py
"""

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

from calculator import CalculationError, evaluate

WINDOW_TITLE = "Calculator"
WINDOW_SIZE = (320, 480)

# (label, css class, action)
BUTTONS = [
    [("C", "danger", "clear"), ("(", "", "append"), (")", "", "append"), ("/", "op", "append")],
    [("7", "", "append"), ("8", "", "append"), ("9", "", "append"), ("*", "op", "append")],
    [("4", "", "append"), ("5", "", "append"), ("6", "", "append"), ("-", "op", "append")],
    [("1", "", "append"), ("2", "", "append"), ("3", "", "append"), ("+", "op", "append")],
    [("%", "", "append"), ("**", "op", "append"), (".", "", "append"), ("=", "equals", "equals")],
    [("⌫", "danger", "backspace"), ("0", "", "append")],
]

CSS = b"""
window { background-color: #1e1e2e; }
.display {
    font-size: 28px;
    padding: 16px;
}
button.calc {
    font-size: 20px;
    padding: 12px;
    margin: 2px;
    border-radius: 8px;
    background-color: #313244;
    color: #cdd6f4;
}
button.calc:hover { background-color: #45475a; }
button.calc:active { background-color: #585b70; }
button.danger { background-color: #f38ba8; color: #1e1e2e; }
button.danger:hover { background-color: #eba0b7; }
button.op { background-color: #89b4fa; color: #1e1e2e; }
button.op:hover { background-color: #a6c8fa; }
button.equals { background-color: #a6e3a1; color: #1e1e2e; }
button.equals:hover { background-color: #b7eec1; }
"""


class CalculatorApp(Gtk.Window):
    def __init__(self):
        super().__init__(title=WINDOW_TITLE)
        self.set_default_size(*WINDOW_SIZE)
        self.set_resizable(False)

        css_provider = Gtk.CssProvider()
        css_provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        self.expression = ""

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        outer.set_margin_top(12)
        outer.set_margin_bottom(12)
        outer.set_margin_start(12)
        outer.set_margin_end(12)
        self.add(outer)

        self.display = Gtk.Entry()
        self.display.set_editable(False)
        self.display.get_style_context().add_class("display")
        self.display.set_alignment(1.0)
        self.display.set_placeholder_text("0")
        outer.pack_start(self.display, False, False, 0)

        grid = Gtk.Grid()
        grid.set_row_spacing(4)
        grid.set_column_spacing(4)
        outer.pack_start(grid, True, True, 0)

        for row, buttons in enumerate(BUTTONS):
            for col, (label, css_class, action) in enumerate(buttons):
                button = Gtk.Button(label=label)
                button.get_style_context().add_class("calc")
                if css_class:
                    button.get_style_context().add_class(css_class)
                button.connect("clicked", self.on_button_clicked, label, action)
                grid.attach(button, col, row, 1, 1)

        self.connect("destroy", Gtk.main_quit)

    def on_button_clicked(self, _button, label, action):
        if action == "clear":
            self.expression = ""
        elif action == "backspace":
            self.expression = self.expression[:-1]
        elif action == "equals":
            self._equals()
            return
        else:
            self.expression += label
        self._refresh_display()

    def _equals(self):
        try:
            result = evaluate(self.expression)
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self.expression = str(result)
        except CalculationError as exc:
            self.expression = ""
            self.display.set_placeholder_text(f"Error: {exc}")
            return
        self._refresh_display()

    def _refresh_display(self):
        self.display.set_text(self.expression)
        self.display.set_placeholder_text("0")


def main():
    app = CalculatorApp()
    app.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
