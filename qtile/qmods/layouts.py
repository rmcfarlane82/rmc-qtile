from libqtile import layout


layouts = [
    # layout.Columns(border_focus_stack=["#d75f5f", "#8f3d3d"], border_width=4),
    # layout.Max(),
    # Try more layouts by unleashing below layouts.
    # layout.Stack(num_stacks=2),
    # layout.Bsp(),
    # layout.Matrix(),
    layout.MonadTall(
        margin=15,
        border_width=2,
        border_focus="#ff55e5ff",
        border_normal="#444444",
        ratio=0.55,  # starting width for master pane (0.0 - 1.0)
        min_ratio=0.25,  # don't let it get smaller than 25%
        max_ratio=0.75,  # don't let it get bigger than 75%
        change_ratio=0.1,  # how much grow/shrink changes each step
    ),
    # layout.MonadWide(
    #     margin=15,
    #     border_width=2,
    #     border_focus="#ff55e5ff",
    #     border_normal="#444444",
    # ),
    # layout.Columns(
    #     margin=8,
    #     border_width=2,
    #     border_focus="#ff55e5ff",
    #     border_normal="#444444",
    # ),
    # layout.Stack(
    #     num_stacks=2,
    #     border_width=2,
    #     border_focus="#ff55e5ff",
    #     border_normal="#444444",
    #     margin=10,
    # ),
    layout.Max(),
    # layout.RatioTile(),
    # layout.Tile(),
    # layout.TreeTab(),
    # layout.VerticalTile(),
    # layout.Zoomy(),
]
