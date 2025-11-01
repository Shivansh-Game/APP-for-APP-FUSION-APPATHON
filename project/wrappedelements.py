import kivy
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.graphics import Color, RoundedRectangle

# === RDR2 Inspired Colors ===
BACKGROUND = get_color_from_hex("#2B1B13")
PRIMARY = get_color_from_hex("#B22222")      # blood red
SECONDARY = get_color_from_hex("#D2B48C")    # tan beige
TEXT = get_color_from_hex("#F8EBD7")
DARK_BORDER = get_color_from_hex("#3A241A")


class WrappedLabel(Label):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.size_hint_y = None
        self.color = TEXT
        self.font_name = "Georgia"
        self.halign = "left"
        self.valign = "middle"
        self.padding = (dp(10), dp(10))

        self.bind(width=self.on_width_change)
        self.bind(texture_size=self.on_texture_change)

        with self.canvas.before:
            Color(*DARK_BORDER)
            self.rect_border = RoundedRectangle(radius=[dp(8)])
            Color(*BACKGROUND)
            self.rect_bg = RoundedRectangle(radius=[dp(8)])

        self.bind(pos=self.update_graphics, size=self.update_graphics)

    def update_graphics(self, *args):
        self.rect_bg.pos = self.pos
        self.rect_bg.size = self.size
        self.rect_border.pos = self.pos
        self.rect_border.size = self.size

    def on_width_change(self, instance, width):
        self.text_size = (width - self.padding[0] * 2, None)

    def on_texture_change(self, instance, texture_size):
        self.height = texture_size[1] + self.padding[1] * 2


class WrappedButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.size_hint_y = None
        self.halign = "center"
        self.valign = "middle"
        self.padding = (dp(10), dp(10))
        self.font_name = "Georgia"
        self.font_size = "18sp"
        self.color = TEXT
        self.background_normal = ''
        self.background_down = ''
        self.background_color = (0, 0, 0, 0)

        # Rounded RDR2-style background
        with self.canvas.before:
            Color(*PRIMARY)
            self.rect_bg = RoundedRectangle(radius=[dp(10)])
        self.bind(pos=self.update_graphics, size=self.update_graphics)
        self.bind(width=self.on_width_change)
        self.bind(texture_size=self.on_texture_change)

    def update_graphics(self, *args):
        self.rect_bg.pos = self.pos
        self.rect_bg.size = self.size

    def on_width_change(self, instance, width):
        """Recalculate wrapping width whenever button width changes."""
        # The key: restrict text width so Kivy wraps it
        self.text_size = (width - self.padding[0] * 2, None)
        # Force refresh layout
        self.texture_update()

    def on_texture_change(self, instance, texture_size):
        """Adjust button height based on rendered text height."""
        # Add vertical padding to fit text comfortably
        self.height = texture_size[1] + self.padding[1] * 2
