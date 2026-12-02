#!/usr/bin/env python3
"""Center all floating windows of the active workspace as one canvas."""

import os
import socket

from hypr_ipc import hyprctl_json, move_window_exact_lua, batch, desktop_lock
from navigate_windows import get_monitor_center, resolve_positions


def notify_parallax(dx, dy):
    if not dx and not dy:
        return
    path = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "qs-parallax.sock")
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as sock:
            sock.setblocking(False)
            sock.sendto(f"{dx} {dy}".encode(), path)
    except OSError:
        pass


def main():
    with desktop_lock():
        workspace = hyprctl_json(["activeworkspace"])
        monitors = hyprctl_json(["monitors"]) or []
        clients = hyprctl_json(["clients"]) or []
        if not workspace:
            return

        monitor = next((m for m in monitors if m.get("focused")), None)
        if not monitor:
            return

        windows = [w for w in clients
                   if w.get("workspace", {}).get("id") == workspace.get("id")
                   and w.get("floating") and not w.get("pinned") and not w.get("fullscreen")]
        if not windows:
            return

        target_x, target_y = get_monitor_center()
        positions = resolve_positions(windows)
        left = min(positions[w["address"]][0] for w in windows)
        top = min(positions[w["address"]][1] for w in windows)
        right = max(positions[w["address"]][0] + w["size"][0] for w in windows)
        bottom = max(positions[w["address"]][1] + w["size"][1] for w in windows)
        dx = round(target_x - (left + right) / 2)
        dy = round(target_y - (top + bottom) / 2)

        batch([move_window_exact_lua(positions[w["address"]][0] + dx, positions[w["address"]][1] + dy, w["address"])
                     for w in windows])
        notify_parallax(dx, dy)


if __name__ == "__main__":
    main()
