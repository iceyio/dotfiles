from ranger.gui.colorscheme import ColorScheme
from ranger.gui.color import *

class Monochrome(ColorScheme):
    progress_bar_color = white

    def use(self, context):
        fg, bg, attr = default_colors
        if context.reset:
            return default_colors

        if context.in_browser:
            fg = white
            bg = black
        if context.selected:
            attr |= reverse
        return fg, bg, attr
