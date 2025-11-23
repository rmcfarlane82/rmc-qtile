from libqtile.config import Screen
from libqtile import bar, widget
from libqtile.lazy import lazy
import os


bar_space = widget.TextBox(
    text=" ",
    border_width=5,
    border_color="#000000",  # Match bar background
)

power_icon = widget.TextBox(
    text="  ⏻  ",
    fontsize=30,
    mouse_callbacks={
        "Button1": lazy.spawn(os.path.expanduser("~/.config/rofi/scripts/powermenu_t4"))
    },
)

def _last_wallpaper():
    p = os.path.expanduser("~/.config/qtile/state/last_wallpaper.txt")
    if os.path.isfile(p):
        with open(p) as f:
            wp = f.read().strip()
        wp = os.path.realpath(os.path.expanduser(wp))
        if os.path.isfile(wp):
            return wp
    return ""

wallpaper = _last_wallpaper()

top_bar = bar.Bar(
    [
        bar_space,
        # widget.CurrentLayout(),
        widget.GroupBox(),
        widget.Prompt(),
        widget.Chord(
            chords_colors={
                "launch": ("#ff0000", "#ffffff"),
            },
            name_transform=lambda name: name.upper(),
        ),
        widget.Spacer(),
        widget.Systray(
            icon_size=45
        ),
        #widget.CPUGraph(width=150),
        bar_space,
        widget.Clock(format="%d/%m/%Y %a %H:%M"),
        bar_space
        #power_icon,
    ],
    70,
    background="#15151500",
    margin=[10, 10, 10, 10],
)

screen1 = Screen(
    wallpaper=wallpaper,
    wallpaper_mode="fill",
)

screen2 = Screen(
     wallpaper=wallpaper,
    wallpaper_mode="fill",
    
)

screen3 = Screen(
    wallpaper=wallpaper,
    wallpaper_mode="fill",
    top=top_bar,
)

screens = [ screen2, screen3, screen1 ]
