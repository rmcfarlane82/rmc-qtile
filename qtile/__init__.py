# ~/.config/qtile/config/__init__.py
import importlib

# Import your modules normally first
import qmods.helpers
import qmods.keys
import qmods.layouts
import qmods.mouse
import qmods.screens

# Force reload when Qtile reloads config (mod+Ctrl+r)
importlib.reload(qmods.helpers)
importlib.reload(qmods.keys)
importlib.reload(qmods.layouts)
importlib.reload(qmods.mouse)
importlib.reload(qmods.screens)

# Expose keys so config.py can just do `from config import keys`
keys = qmods.keys.keys
layouts = qmods.layouts.layouts
screens = qmods.screens.screens
mouse = qmods.mouse.mouse