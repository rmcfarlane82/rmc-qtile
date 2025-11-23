# ~/.config/qtile/qmods/keys.py

from libqtile.config import Key
from libqtile.lazy import lazy
from .helpers import step_focus_with_wrap, strict_vertical_focus, window_bump_or_send
from libqtile.utils import guess_terminal
import os

mod = "mod4"

keys = []

# --------------------Navigation-----------------------------#

keys += [
    # Left/Right with screen hop
    Key([mod], "Left", lazy.function(step_focus_with_wrap("left")), desc="Focus left with screen hop"),
    Key([mod], "Right", lazy.function(step_focus_with_wrap("right")), desc="Focus right with screen hop"),

    # Strict vertical focus
    Key([mod], "Up", lazy.function(lambda q: strict_vertical_focus(q, "up")), desc="Focus strictly up"),
    Key([mod], "Down", lazy.function(lambda q: strict_vertical_focus(q, "down")), desc="Focus strictly down"),

    # Left/Right with screen hop
    Key([mod], "h", lazy.function(step_focus_with_wrap("left")), desc="Focus left with screen hop"),
    Key([mod], "l", lazy.function(step_focus_with_wrap("right")), desc="Focus right with screen hop"),

    # Strict vertical focus
    Key([mod], "k", lazy.function(lambda q: strict_vertical_focus(q, "up")), desc="Focus strictly up"),
    Key([mod], "j", lazy.function(lambda q: strict_vertical_focus(q, "down")), desc="Focus strictly down"),
]

# Move the focused window within layout; at edge send to adjacent screen
keys += [
    Key([mod, "shift"], "Left",
        lazy.function(window_bump_or_send("left", follow=True)),
        desc="Move window left; if at edge send to left screen and follow"),
    Key([mod, "shift"], "Right",
        lazy.function(window_bump_or_send("right", follow=True)),
        desc="Move window right; if at edge send to right screen and follow"),

    Key([mod, "shift"], "h",
        lazy.function(window_bump_or_send("left", follow=True)),
        desc="Move window left; if at edge send to left screen and follow"),
    Key([mod, "shift"], "l",
        lazy.function(window_bump_or_send("right", follow=True)),
        desc="Move window right; if at edge send to right screen and follow"),
]

# -------------------Layout Size---------------------------------#

keys += [
    Key([mod], "equal", lazy.layout.grow(), desc="Grow window to the left"),
    Key([mod],"minus",lazy.layout.shrink(),desc="Grow window to the right"),
    Key([mod], "n", lazy.layout.reset(),  desc="Reset master area to default"),
]

# Switch to next/previous layout
keys += [
    Key([mod], "Tab", lazy.next_layout(), desc="Switch to next layout"),
    Key([mod, "shift"], "Tab", lazy.prev_layout(), desc="Switch to previous layout"),
]

# -------------------Actions-------------------------------------#

keys += [
    Key([mod],             "q", lazy.window.kill(), desc="Kill focused window"),
    Key([mod],             "f", lazy.window.toggle_fullscreen(),desc="Toggle fullscreen on the focused window"),
    Key([mod,  "control"], "r", lazy.spawn("qtile cmd-obj -o cmd -f restart"), desc="Reload the config"),
    #Key([mod,  "control"], "r", lazy.reload_config(), desc="Reload the config"),
    Key([mod,  "control"], "q", lazy.shutdown(), desc="Shutdown Qtile"),
]

# -------------------Applications--------------------------------#

terminal = "qterminal"

keys += [
    Key([mod], "t", lazy.spawn(terminal), desc="Launch terminal"),
    Key([mod], "Return", lazy.spawn(terminal), desc="Launch terminal"),
    Key([mod], "w", lazy.spawn("brave-browser"), desc="Lunch Brave Browser"),
    Key([mod], "e", lazy.spawn(f"{terminal} -e ranger"), desc="Launch Ranger"),
]

# ------------------Rofi-----------------------------------------#
keys += [
        Key(["control", "mod1"], "Delete", lazy.spawn(os.path.expanduser("~/.config/rofi/scripts/powermenu_t4"))),
        Key([mod],"d",lazy.spawn(os.path.expanduser("~/.config/rofi/scripts/launcher_t6")),desc="Launch Rofi Application Launcher"),
        Key([mod], "b", lazy.spawn(os.path.expanduser("~/.config/qtile/scripts/wallpaper-picker.sh")), desc="Pick wallpaper via Rofi"),
]
