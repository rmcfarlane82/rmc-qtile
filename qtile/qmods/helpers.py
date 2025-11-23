# ~/.config/qtile/qmods/helpers.py

# ---------- screen helpers ----------

def _push_window_to_edge(qtile, win, direction: str, max_steps: int = 50):
    """
    Shuffle a specific window to the extreme 'left' or 'right' edge of the layout,
    keeping focus on that same window. Works on layouts that implement shuffle_*.
    """
    layout = qtile.current_layout
    if not layout or win is None:
        return

    if direction == "left" and hasattr(layout, "cmd_shuffle_left"):
        do_shuffle = layout.cmd_shuffle_left
    elif direction == "right" and hasattr(layout, "cmd_shuffle_right"):
        do_shuffle = layout.cmd_shuffle_right
    else:
        return

    def geom(w):
        info = w.info()
        return int(info.get("x", 0) or 0), int(info.get("y", 0) or 0)

    # make sure the target window is focused before shuffling
    try:
        win.focus(warp=False)
    except Exception:
        pass

    # shuffle until geometry stops changing (or we hit a safety limit)
    for _ in range(max_steps):
        x0, y0 = geom(win)
        do_shuffle()
        # re-focus the same window in case the layout changed focus
        try:
            win.focus(warp=False)
        except Exception:
            pass
        x1, y1 = geom(win)
        if (x0, y0) == (x1, y1):
            break

def screens_wrap_index(qtile, offset: int):
    screens = qtile.screens
    if not screens:
        return None
    current = screens.index(qtile.current_screen)
    return (current + offset) % len(screens)

def focus_screen_by_offset(qtile, offset: int):
    idx = screens_wrap_index(qtile, offset)
    if idx is not None:
        qtile.focus_screen(idx)

def current_screen_has_windows(qtile) -> bool:
    screen = getattr(qtile, "current_screen", None)
    grp = getattr(screen, "group", None)
    if grp is None:
        return False
    # grp.floating_layout may exist; but be defensive
    floating_clients = []
    fl = getattr(grp, "floating_layout", None)
    if fl is not None:
        floating_clients = list(getattr(fl, "clients", []))
    return bool(getattr(grp, "windows", [])) or bool(floating_clients)

# ---------- horizontal (left/right) helpers ----------
def move_to_edge(qtile, direction: str):
    """
    Repeatedly move focus to the extreme edge in 'left' or 'right'.
    No-op if the layout doesn't support it.
    """
    layout = qtile.current_layout
    if not layout:
        return

    if direction == "left" and hasattr(layout, "cmd_left"):
        step = layout.cmd_left
    elif direction == "right" and hasattr(layout, "cmd_right"):
        step = layout.cmd_right
    else:
        return

    while True:
        before = qtile.current_window
        step()
        after = qtile.current_window
        if before is after:
            break

def step_focus_with_wrap(direction: str):
    """
    Move focus left/right within current screen.
    If at edge OR current screen has no windows, hop ONE screen in that direction (wrap),
    then nudge to the opposite edge so repeated presses feel continuous.
    """
    def _inner(qtile):
        layout = qtile.current_layout
        if not layout:
            return

        if direction == "left":
            cmd = getattr(layout, "cmd_left", None)
            screen_offset = -1
            edge_on_arrival = "right"
        else:  # "right"
            cmd = getattr(layout, "cmd_right", None)
            screen_offset = +1
            edge_on_arrival = "left"

        # If the current screen is empty, hop once and stop
        if not current_screen_has_windows(qtile):
            focus_screen_by_offset(qtile, screen_offset)
            move_to_edge(qtile, edge_on_arrival)
            return

        # Try moving once in the layout; if it didn't move, hop screens
        if cmd is not None:
            before = qtile.current_window
            cmd()
            after = qtile.current_window
            if before is after:
                focus_screen_by_offset(qtile, screen_offset)
                move_to_edge(qtile, edge_on_arrival)
        else:
            focus_screen_by_offset(qtile, screen_offset)
            move_to_edge(qtile, edge_on_arrival)
    return _inner

# ---------- strict vertical (up/down) helpers ----------
def _geom(w):
    info = w.info()
    x = int(info.get("x", 0) or 0)
    y = int(info.get("y", 0) or 0)
    wdt = int(info.get("width", 0) or 0)
    hgt = int(info.get("height", 0) or 0)
    return x, y, wdt, hgt

def _horiz_overlap_ratio(ax1, ax2, bx1, bx2):
    overlap = max(0, min(ax2, bx2) - max(ax1, bx1))
    base = max(1, min(ax2 - ax1, bx2 - bx1))  # normalize by smaller width
    return overlap / base

def strict_vertical_focus(qtile, direction: str, min_overlap: float = 0.3):
    """
    Focus only windows strictly above/below by edges, requiring horizontal overlap.
    Does nothing if no candidate in that direction (no lateral wrap).
    """
    screen = getattr(qtile, "current_screen", None)
    grp = getattr(screen, "group", None)
    cur = getattr(qtile, "current_window", None)
    if grp is None or cur is None:
        return

    wins = list(getattr(grp, "windows", []))
    fl = getattr(grp, "floating_layout", None)
    if fl is not None:
        wins += list(getattr(fl, "clients", []))
    wins = [w for w in wins if w is not cur]
    if not wins:
        return

    cx, cy, cw, ch = _geom(cur)
    cur_top, cur_bottom = cy, cy + ch
    cur_left, cur_right = cx, cx + cw
    cur_cx = cx + cw / 2

    candidates = []
    for w in wins:
        wx, wy, ww, wh = _geom(w)
        w_top, w_bottom = wy, wy + wh
        w_left, w_right = wx, wx + ww

        # require enough horizontal overlap to stay in the same column
        if _horiz_overlap_ratio(cur_left, cur_right, w_left, w_right) < min_overlap:
            continue

        if direction == "up" and w_bottom <= cur_top:
            vdist = cur_top - w_bottom
            hdist = abs((w_left + w_right) / 2 - cur_cx)
            candidates.append((vdist, hdist, w))
        elif direction == "down" and w_top >= cur_bottom:
            vdist = w_top - cur_bottom
            hdist = abs((w_left + w_right) / 2 - cur_cx)
            candidates.append((vdist, hdist, w))

    candidates.sort(key=lambda t: (t[0], t[1]))
    if candidates:
        candidates[0][2].focus(warp=True)


# --- Move focused window left/right; at edge send to adjacent screen ----------

def _send_window_to_screen(qtile, offset: int, follow: bool = True, arrive_edge: str | None = None):
    """Send the focused window to the screen at current+offset (wrapped)."""
    win = getattr(qtile, "current_window", None)
    if win is None:
        return
    screens = qtile.screens
    if not screens:
        return
    cur_idx = screens.index(qtile.current_screen)
    tgt_idx = (cur_idx + offset) % len(screens)
    tgt_group = screens[tgt_idx].group
    if tgt_group is None:
        return

    # Move the window to the target group's workspace
    win.togroup(tgt_group.name, switch_group=False)

    if follow:
        # Follow the window to its new screen and keep it focused
        qtile.focus_screen(tgt_idx)
        try:
            win.focus(warp=True)
        except Exception:
            pass

        # IMPORTANT: push THIS window to the edge (without moving focus away)
        if arrive_edge in ("left", "right"):
            _push_window_to_edge(qtile, win, arrive_edge)
            # After shuffling, re-focus it once more just to be sure
            try:
                win.focus(warp=False)
            except Exception:
                pass

def window_bump_or_send(direction: str, follow: bool = True):
    """
    Try to shuffle the focused window left/right within the current layout.
    If there's no neighbor in that direction (edge), send it to the adjacent screen (wrap).
    Always refocus the original window before acting to avoid moving the wrong client.
    """
    def _inner(qtile):
        win = getattr(qtile, "current_window", None)
        if win is None:
            return

        layout = qtile.current_layout
        if not layout:
            return

        if direction == "left":
            shuffle_cmd = getattr(layout, "cmd_shuffle_left", None)
            probe_cmd   = getattr(layout, "cmd_left", None)   # test neighbor exists
            undo_cmd    = getattr(layout, "cmd_right", None)  # restore focus after probe
            screen_offset = -1
            arrive_edge   = "right"
        else:  # "right"
            shuffle_cmd = getattr(layout, "cmd_shuffle_right", None)
            probe_cmd   = getattr(layout, "cmd_right", None)
            undo_cmd    = getattr(layout, "cmd_left", None)
            screen_offset = +1
            arrive_edge   = "left"

        # If floating or no shuffle/probe support: just send across screens.
        if getattr(win, "floating", False) or shuffle_cmd is None or probe_cmd is None or undo_cmd is None:
            _send_window_to_screen(qtile, screen_offset, follow=follow, arrive_edge=arrive_edge)
            return

        # --- Probe for neighbor without losing the original focus target ---
        original = win
        probe_cmd()
        neighbor_exists = (qtile.current_window is not original)

        # Restore focus explicitly to the original window (important!)
        try:
            original.focus(warp=False)
        except Exception:
            pass

        # If probe moved focus, undo that movement as well (belt & braces)
        if neighbor_exists and undo_cmd is not None:
            undo_cmd()
            try:
                original.focus(warp=False)
            except Exception:
                pass

        if neighbor_exists:
            # Now that original is refocused, shuffle acts on the correct client
            shuffle_cmd()
            # Optionally re-focus the moved window (some layouts can momentarily change focus)
            try:
                original.focus(warp=False)
            except Exception:
                pass
        else:
            # At edge -> send window to adjacent screen and follow
            _send_window_to_screen(qtile, screen_offset, follow=follow, arrive_edge=arrive_edge)
    return _inner