"""Names the connected monitors, so the sidebar is pinned to a screen rather than to a position in a list.

The order GDK lists monitors in follows the order the outputs came up in, so an index can
point at the laptop panel one boot and the external screen the next. A name does not move.
"""

from gi.repository import Gdk


def connected():
    """Returns every monitor GDK knows about, in its own order."""
    display = Gdk.Display.get_default()
    if display is None:
        return []
    return [display.get_monitor(index) for index in range(display.get_n_monitors())]


# GTK 3 reports the RandR output (HDMI-A-0, eDP) as the model on X11, and the output's own
# model string on Wayland.
def name(monitor):
    """Returns the name a monitor is chosen by."""
    return monitor.get_model() or monitor.get_manufacturer() or ""


def find(wanted):
    """Returns the connected monitor of the given name, or None."""
    if not isinstance(wanted, str) or not wanted:
        return None
    for monitor in connected():
        if name(monitor) == wanted:
            return monitor
    return None


def choices(current):
    """Returns (name, label) for automatic placement, each connected monitor, and the chosen one if it is unplugged."""
    rows = [("", "Automatic, where the pointer is")]
    for monitor in connected():
        geometry = monitor.get_geometry()
        maker = monitor.get_manufacturer()
        detail = "%s, %d×%d" % (maker, geometry.width, geometry.height) if maker \
            else "%d×%d" % (geometry.width, geometry.height)
        rows.append((name(monitor), "%s (%s)" % (name(monitor), detail)))
    if current and all(ident != current for ident, _label in rows):
        rows.append((current, "%s (not connected)" % current))
    return rows


def from_index(value):
    """Turns a monitor index from an older settings file into the name of the monitor at it now."""
    monitors = connected()
    if isinstance(value, int) and not isinstance(value, bool) and 0 <= value < len(monitors):
        return name(monitors[value])
    return ""
