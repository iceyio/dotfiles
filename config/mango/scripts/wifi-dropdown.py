#!/usr/bin/env python3
import fcntl
import json
import os
import signal
import subprocess
import sys
import threading

import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1")

from gi.repository import Gdk, GLib, Gtk, GtkLayerShell, Pango

DROPDOWN_WIDTH = 310
RUNTIME_DIR = os.environ.get("XDG_RUNTIME_DIR") or "/tmp"
LOCK_PATH = os.path.join(RUNTIME_DIR, "wifi-dropdown.lock")
PID_PATH = os.path.join(RUNTIME_DIR, "wifi-dropdown.pid")

CSS = """
window#wifi-window,
window#wifi-backdrop {
  background-color: transparent;
}

#wifi-card {
  background-color: rgba(0, 0, 0, 0.92);
  border: 1px solid #ffffff;
  border-radius: 0px;
  color: #ffffff;
  font-family: "CaskaydiaCove Nerd Font Mono", "Geist", monospace;
  font-size: 12px;
}

#wifi-header {
  border-bottom: 1px solid #333333;
  padding: 8px 10px;
}

#wifi-title {
  color: #ffffff;
  font-weight: bold;
  font-size: 13px;
}

#wifi-status {
  color: #aaaaaa;
  font-size: 11px;
  padding: 4px 10px 2px 10px;
}

#wifi-status.error {
  color: #ff6b6b;
}

button.icon-btn {
  background: transparent;
  background-image: none;
  border: 1px solid transparent;
  border-radius: 0px;
  color: #ffffff;
  padding: 2px 7px;
  min-height: 0px;
  min-width: 0px;
  box-shadow: none;
}

button.icon-btn:hover {
  background-color: #ffffff;
  color: #000000;
}

button.icon-btn:disabled {
  color: #666666;
}

switch {
  background-color: #222222;
  background-image: none;
  border: 1px solid #666666;
  border-radius: 0px;
  color: transparent;
  min-width: 38px;
  min-height: 18px;
}

switch:checked {
  background-color: #ffffff;
  border-color: #ffffff;
}

switch slider {
  background-color: #ffffff;
  background-image: none;
  border: none;
  border-radius: 0px;
  min-width: 16px;
  min-height: 16px;
  margin: 1px;
}

switch:checked slider {
  background-color: #000000;
}

#wifi-scroll {
  background-color: transparent;
}

#wifi-list {
  padding: 4px 0px;
}

.wifi-row-active {
  background-color: rgba(255, 255, 255, 0.12);
  padding: 6px 10px;
  margin: 1px 4px;
}

button.wifi-row {
  background: transparent;
  background-image: none;
  border: none;
  border-radius: 0px;
  color: #ffffff;
  padding: 6px 10px;
  margin: 1px 4px;
  box-shadow: none;
}

button.wifi-row:hover {
  background-color: #ffffff;
  color: #000000;
}

button.wifi-row:hover label {
  color: #000000;
}

button.small-action {
  background: transparent;
  background-image: none;
  border: 1px solid #666666;
  border-radius: 0px;
  color: #ffffff;
  font-size: 11px;
  padding: 2px 8px;
  min-height: 0px;
  box-shadow: none;
}

button.small-action:hover {
  background-color: #ffffff;
  border-color: #ffffff;
  color: #000000;
}

#wifi-password-box {
  border-top: 1px solid #333333;
  padding: 8px 10px 10px 10px;
  background-color: rgba(12, 12, 12, 0.96);
}

#wifi-password-label {
  color: #ffffff;
  font-size: 11px;
}

entry#wifi-password-entry {
  background-color: #111111;
  background-image: none;
  color: #ffffff;
  caret-color: #ffffff;
  border: 1px solid #ffffff;
  border-radius: 0px;
  padding: 4px 6px;
  min-height: 24px;
  box-shadow: none;
}

.wifi-muted {
  color: #888888;
  font-size: 11px;
}
"""


def _is_own_instance(pid: int) -> bool:
    if pid <= 0 or pid == os.getpid():
        return False
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            cmdline = f.read().decode("utf-8", errors="replace")
        return "wifi-dropdown.py" in cmdline
    except OSError:
        return False


def acquire_single_instance_or_toggle() -> bool:
    """Return True if this process should run, False if it toggled an existing one off."""
    lock_fd = open(LOCK_PATH, "w")
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX)
        existing_pid = None
        if os.path.exists(PID_PATH):
            try:
                with open(PID_PATH, "r") as pf:
                    existing_pid = int(pf.read().strip())
            except (OSError, ValueError):
                existing_pid = None

        if existing_pid and _is_own_instance(existing_pid):
            try:
                os.kill(existing_pid, signal.SIGTERM)
            except OSError:
                pass
            return False

        with open(PID_PATH, "w") as pf:
            pf.write(str(os.getpid()))
        return True
    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        lock_fd.close()


def cleanup_pidfile() -> None:
    try:
        lock_fd = open(LOCK_PATH, "w")
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
            if os.path.exists(PID_PATH):
                try:
                    with open(PID_PATH, "r") as pf:
                        pid = int(pf.read().strip())
                except (OSError, ValueError):
                    pid = None
                if pid == os.getpid():
                    os.unlink(PID_PATH)
        finally:
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
            lock_fd.close()
    except OSError:
        pass


def signal_icon(sig: int) -> str:
    if sig >= 75:
        return "󰤨"
    if sig >= 50:
        return "󰤥"
    if sig >= 25:
        return "󰤢"
    return "󰤟"


def run_cmd(args: list[str], timeout: float = 15.0) -> tuple[int, str, str]:
    try:
        res = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return res.returncode, res.stdout.strip("\n"), res.stderr.strip()
    except subprocess.TimeoutExpired:
        return 124, "", "Command timed out"
    except OSError as exc:
        return 1, "", str(exc)


def refresh_bar() -> None:
    subprocess.run(["pkill", "-RTMIN+8", "mangobar"], check=False)


def unescape_nm(value: str) -> str:
    return value.replace("\\\\", "\\").replace("\\:", ":")


def split_unescaped_prefix(line: str, count: int) -> list[str]:
    """Split line on the first `count` unescaped colons, keeping remainder intact."""
    parts: list[str] = []
    start = 0
    i = 0
    n = len(line)
    while i < n and len(parts) < count:
        if line[i] == "\\":
            i += 2
            continue
        if line[i] == ":":
            parts.append(line[start:i])
            start = i + 1
        i += 1
    parts.append(line[start:])
    return parts


def query_wifi_state(rescan: bool) -> dict:
    _, radio_out, _ = run_cmd(["nmcli", "radio", "wifi"], timeout=3.0)
    radio_enabled = radio_out != "disabled"

    wifi_dev = ""
    conn_state = ""
    current_ssid = ""
    rc, dev_out, _ = run_cmd(
        ["nmcli", "-t", "-f", "DEVICE,TYPE,STATE,CONNECTION", "dev", "status"],
        timeout=3.0,
    )
    if rc == 0 and dev_out:
        for line in dev_out.splitlines():
            cols = split_unescaped_prefix(line, 3)
            if len(cols) == 4 and cols[1] == "wifi":
                wifi_dev = unescape_nm(cols[0])
                conn_state = cols[2]
                if conn_state == "connected":
                    current_ssid = unescape_nm(cols[3])
                break

    networks: list[dict] = []
    scan_err = ""
    if radio_enabled:
        flag = "yes" if rescan else "no"
        rc, list_out, err = run_cmd(
            [
                "nmcli",
                "-t",
                "-f",
                "IN-USE,SIGNAL,SECURITY,SSID",
                "device",
                "wifi",
                "list",
                "--rescan",
                flag,
            ],
            timeout=15.0 if rescan else 4.0,
        )
        if rc != 0 and rescan:
            scan_err = err or "Wi-Fi scan failed"
        dedup: dict[str, dict] = {}
        for line in list_out.splitlines():
            cols = split_unescaped_prefix(line, 3)
            if len(cols) != 4:
                continue
            in_use = cols[0].strip() == "*"
            try:
                sig = int(cols[1].strip() or "0")
            except ValueError:
                sig = 0
            sec = unescape_nm(cols[2].strip())
            ssid = unescape_nm(cols[3])
            if not ssid:
                continue
            prev = dedup.get(ssid)
            if (
                prev is None
                or (in_use and not prev["active"])
                or (in_use == prev["active"] and sig > prev["signal"])
            ):
                dedup[ssid] = {
                    "ssid": ssid,
                    "signal": sig,
                    "security": sec,
                    "active": in_use,
                }
        networks = sorted(
            dedup.values(),
            key=lambda item: (not item["active"], -item["signal"], item["ssid"].lower()),
        )

    return {
        "radio_enabled": radio_enabled,
        "wifi_dev": wifi_dev,
        "conn_state": conn_state,
        "current_ssid": current_ssid,
        "networks": networks,
        "scan_err": scan_err,
    }


def find_saved_connection(target_ssid: str) -> str | None:
    rc, out, _ = run_cmd(["nmcli", "-t", "-f", "NAME,TYPE", "connection", "show"], timeout=4.0)
    if rc != 0 or not out:
        return None
    for line in out.splitlines():
        if not line.endswith(":802-11-wireless"):
            continue
        conn_name = unescape_nm(line[: -len(":802-11-wireless")])
        rc2, ssid_out, _ = run_cmd(
            ["nmcli", "-g", "802-11-wireless.ssid", "connection", "show", conn_name],
            timeout=3.0,
        )
        if (rc2 == 0 and ssid_out == target_ssid) or conn_name == target_ssid:
            return conn_name
    return None


def reconnect_with_password(conn: str, password: str) -> tuple[int, str]:
    """Try a new password on a saved connection; restore the old one on failure."""
    show = ["nmcli", "-s", "-e", "no", "-g"]
    rc, key_mgmt, err = run_cmd(
        [*show, "802-11-wireless-security.key-mgmt", "connection", "show", "id", conn],
        timeout=4.0,
    )
    if rc != 0:
        return rc, err
    prop = {
        "wpa-eap": "802-1x.password",
        "none": "802-11-wireless-security.wep-key0",
    }.get(key_mgmt, "802-11-wireless-security.psk")
    rc, old, err = run_cmd([*show, prop, "connection", "show", "id", conn], timeout=4.0)
    if rc != 0:
        return rc, err

    modify = ["nmcli", "connection", "modify", "id", conn, prop]
    rc, _, err = run_cmd([*modify, password], timeout=5.0)
    if rc != 0:
        return rc, err
    rc, _, err = run_cmd(["nmcli", "connection", "up", "id", conn], timeout=25.0)
    if rc != 0:
        restore_rc, _, restore_err = run_cmd([*modify, old], timeout=5.0)
        if restore_rc != 0:
            err = f"{err}\nCould not restore the old password: {restore_err}"
    return rc, err


def get_cursor_margin_left(width: int) -> int | None:
    try:
        rc1, pos_out, _ = run_cmd(["mmsg", "get", "cursorpos"], timeout=1.0)
        rc2, mon_out, _ = run_cmd(["mmsg", "get", "all-monitors"], timeout=1.0)
        if rc1 != 0 or rc2 != 0:
            return None
        pos = json.loads(pos_out)
        mons = json.loads(mon_out).get("monitors", [])
        mon_name = pos.get("monitor")
        mon = next((m for m in mons if m.get("name") == mon_name), None)
        if mon is None:
            mon = next((m for m in mons if m.get("active")), None)
        if mon is None and mons:
            mon = mons[0]
        if mon is None:
            return None
        cursor_x = float(pos["x"]) - float(mon.get("x", 0))
        mon_w = int(mon.get("width", 1920))
        margin_left = int(cursor_x - width / 2)
        return max(8, min(margin_left, max(8, mon_w - width - 8)))
    except Exception:
        return None


def apply_rgba_visual(win: Gtk.Window) -> None:
    screen = win.get_screen()
    visual = screen.get_rgba_visual()
    if visual is not None and screen.is_composited():
        win.set_visual(visual)
    win.set_app_paintable(True)


def on_transparent_draw(_widget: Gtk.Widget, cr: cairo.Context) -> bool:
    cr.save()
    cr.set_operator(cairo.OPERATOR_SOURCE)
    cr.set_source_rgba(0.0, 0.0, 0.0, 0.0)
    cr.paint()
    cr.restore()
    return False


class WifiDropdown:
    def __init__(self) -> None:
        self._updating_switch = False
        self._scanning = False
        self._busy = False
        self._wifi_dev = ""
        self._current_ssid = ""
        self._pending_ssid = ""
        self._stale_conn: str | None = None
        self._show_password = False

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS.encode("utf-8"))
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_USER,
        )

        # 1. Transparent full-screen click-outside backdrop (created & shown before dropdown)
        self.backdrop = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        self.backdrop.set_name("wifi-backdrop")
        self.backdrop.set_decorated(False)
        apply_rgba_visual(self.backdrop)
        self.backdrop.connect("draw", on_transparent_draw)
        self.backdrop.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
        self.backdrop.connect("button-press-event", lambda *_: self.quit())

        GtkLayerShell.init_for_window(self.backdrop)
        GtkLayerShell.set_layer(self.backdrop, GtkLayerShell.Layer.OVERLAY)
        GtkLayerShell.set_namespace(self.backdrop, "wifi-dropdown-backdrop")
        GtkLayerShell.set_exclusive_zone(self.backdrop, -1)
        GtkLayerShell.set_keyboard_mode(
            self.backdrop, GtkLayerShell.KeyboardMode.NONE
        )
        for edge in (
            GtkLayerShell.Edge.TOP,
            GtkLayerShell.Edge.BOTTOM,
            GtkLayerShell.Edge.LEFT,
            GtkLayerShell.Edge.RIGHT,
        ):
            GtkLayerShell.set_anchor(self.backdrop, edge, True)

        # 2. Dropdown window
        self.win = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        self.win.set_name("wifi-window")
        self.win.set_decorated(False)
        self.win.set_resizable(False)
        self.win.set_default_size(DROPDOWN_WIDTH, -1)
        apply_rgba_visual(self.win)
        self.win.connect("draw", on_transparent_draw)
        self.win.connect("key-press-event", self.on_key_press)
        self.win.connect("destroy", lambda *_: self.quit())

        GtkLayerShell.init_for_window(self.win)
        GtkLayerShell.set_layer(self.win, GtkLayerShell.Layer.OVERLAY)
        GtkLayerShell.set_namespace(self.win, "wifi-dropdown")
        GtkLayerShell.set_exclusive_zone(self.win, 0)
        GtkLayerShell.set_keyboard_mode(
            self.win, GtkLayerShell.KeyboardMode.EXCLUSIVE
        )
        GtkLayerShell.set_anchor(self.win, GtkLayerShell.Edge.TOP, True)
        GtkLayerShell.set_margin(self.win, GtkLayerShell.Edge.TOP, 6)

        margin_left = get_cursor_margin_left(DROPDOWN_WIDTH)
        if margin_left is not None:
            GtkLayerShell.set_anchor(self.win, GtkLayerShell.Edge.LEFT, True)
            GtkLayerShell.set_margin(self.win, GtkLayerShell.Edge.LEFT, margin_left)
        else:
            GtkLayerShell.set_anchor(self.win, GtkLayerShell.Edge.RIGHT, True)
            GtkLayerShell.set_margin(self.win, GtkLayerShell.Edge.RIGHT, 12)

        self._build_ui()

    def _build_ui(self) -> None:
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        card.set_name("wifi-card")
        card.set_size_request(DROPDOWN_WIDTH, -1)
        self.win.add(card)

        # Header
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        header.set_name("wifi-header")
        card.pack_start(header, False, False, 0)

        title = Gtk.Label(label="Wi-Fi")
        title.set_name("wifi-title")
        title.set_xalign(0.0)
        header.pack_start(title, True, True, 0)

        self.refresh_btn = Gtk.Button(label="󰑓")
        self.refresh_btn.get_style_context().add_class("icon-btn")
        self.refresh_btn.set_tooltip_text("Rescan networks")
        self.refresh_btn.connect("clicked", self.on_refresh_clicked)
        header.pack_start(self.refresh_btn, False, False, 0)

        settings_btn = Gtk.Button(label="󰒓")
        settings_btn.get_style_context().add_class("icon-btn")
        settings_btn.set_tooltip_text("Network settings")
        settings_btn.connect("clicked", self.on_settings_clicked)
        header.pack_start(settings_btn, False, False, 0)

        self.wifi_switch = Gtk.Switch()
        self.wifi_switch.set_valign(Gtk.Align.CENTER)
        self.wifi_switch.connect("state-set", self.on_switch_state_set)
        header.pack_start(self.wifi_switch, False, False, 0)

        # Status line
        self.status_label = Gtk.Label(label="Loading…")
        self.status_label.set_name("wifi-status")
        self.status_label.set_xalign(0.0)
        self.status_label.set_line_wrap(True)
        self.status_label.set_max_width_chars(38)
        card.pack_start(self.status_label, False, False, 0)

        # Scrollable list
        self.scroll = Gtk.ScrolledWindow()
        self.scroll.set_name("wifi-scroll")
        self.scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.scroll.set_max_content_height(320)
        self.scroll.set_propagate_natural_height(True)
        card.pack_start(self.scroll, True, True, 0)

        self.list_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.list_box.set_name("wifi-list")
        self.scroll.add(self.list_box)

        # Inline password box (hidden initially)
        self.pw_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.pw_box.set_name("wifi-password-box")
        self.pw_box.set_no_show_all(True)
        card.pack_start(self.pw_box, False, False, 0)

        self.pw_label = Gtk.Label(label="Password")
        self.pw_label.set_name("wifi-password-label")
        self.pw_label.set_xalign(0.0)
        self.pw_label.set_ellipsize(Pango.EllipsizeMode.END)
        self.pw_box.pack_start(self.pw_label, False, False, 0)

        pw_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        self.pw_box.pack_start(pw_row, False, False, 0)

        self.pw_entry = Gtk.Entry()
        self.pw_entry.set_name("wifi-password-entry")
        self.pw_entry.set_visibility(False)
        self.pw_entry.set_placeholder_text("Enter password")
        self.pw_entry.connect("activate", self.on_pw_submit)
        pw_row.pack_start(self.pw_entry, True, True, 0)

        self.pw_eye_btn = Gtk.Button(label="󰈈")
        self.pw_eye_btn.get_style_context().add_class("small-action")
        self.pw_eye_btn.set_tooltip_text("Show/hide password")
        self.pw_eye_btn.connect("clicked", self.on_toggle_pw_visibility)
        pw_row.pack_start(self.pw_eye_btn, False, False, 0)

        pw_actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        pw_actions.set_halign(Gtk.Align.END)
        self.pw_box.pack_start(pw_actions, False, False, 0)

        cancel_btn = Gtk.Button(label="Cancel")
        cancel_btn.get_style_context().add_class("small-action")
        cancel_btn.connect("clicked", lambda *_: self.hide_password_box())
        pw_actions.pack_start(cancel_btn, False, False, 0)

        connect_btn = Gtk.Button(label="Connect")
        connect_btn.get_style_context().add_class("small-action")
        connect_btn.connect("clicked", self.on_pw_submit)
        pw_actions.pack_start(connect_btn, False, False, 0)

    def show(self) -> None:
        self.backdrop.show_all()
        self.win.show_all()
        self.load_state(rescan=False, chain_rescan=True)

    def quit(self) -> None:
        Gtk.main_quit()

    def set_status(self, text: str, error: bool = False) -> None:
        ctx = self.status_label.get_style_context()
        if error:
            ctx.add_class("error")
        else:
            ctx.remove_class("error")
        if text:
            self.status_label.set_text(text)
            self.status_label.show()
        else:
            self.status_label.hide()

    def set_switch_state(self, enabled: bool) -> None:
        self._updating_switch = True
        self.wifi_switch.set_active(enabled)
        self.wifi_switch.set_state(enabled)
        self._updating_switch = False

    def load_state(self, rescan: bool, chain_rescan: bool = False) -> None:
        if rescan:
            if self._scanning:
                return
            self._scanning = True
            self.refresh_btn.set_sensitive(False)
            self.set_status("Scanning…")

        def worker() -> None:
            data = query_wifi_state(rescan=rescan)
            GLib.idle_add(self._apply_state, data, rescan, chain_rescan)

        threading.Thread(target=worker, daemon=True).start()

    def _apply_state(self, data: dict, was_rescan: bool, chain_rescan: bool) -> bool:
        if was_rescan:
            self._scanning = False
            self.refresh_btn.set_sensitive(True)

        self._wifi_dev = data["wifi_dev"]
        self._current_ssid = data["current_ssid"]
        radio_enabled = data["radio_enabled"]
        self.set_switch_state(radio_enabled)

        for child in self.list_box.get_children():
            self.list_box.remove(child)

        if not radio_enabled:
            self.set_status("Wi-Fi is turned off")
            lbl = Gtk.Label(label="Turn Wi-Fi on to see networks.")
            lbl.get_style_context().add_class("wifi-muted")
            lbl.set_xalign(0.0)
            lbl.set_margin_start(10)
            lbl.set_margin_end(10)
            lbl.set_margin_top(6)
            lbl.set_margin_bottom(8)
            self.list_box.pack_start(lbl, False, False, 0)
            self.list_box.show_all()
            return False

        networks = data["networks"]
        if data["scan_err"]:
            self.set_status(data["scan_err"], error=True)
        elif not self._busy:
            if was_rescan:
                self.set_status("")
            elif chain_rescan:
                self.set_status("Scanning…")

        if not networks:
            msg = "Scanning for networks…" if chain_rescan else "No Wi-Fi networks found."
            lbl = Gtk.Label(label=msg)
            lbl.get_style_context().add_class("wifi-muted")
            lbl.set_xalign(0.0)
            lbl.set_margin_start(10)
            lbl.set_margin_end(10)
            lbl.set_margin_top(6)
            lbl.set_margin_bottom(8)
            self.list_box.pack_start(lbl, False, False, 0)
        else:
            for net in networks:
                self.list_box.pack_start(self._make_network_row(net), False, False, 0)

        self.list_box.show_all()

        if chain_rescan and radio_enabled:
            self.load_state(rescan=True, chain_rescan=False)
        return False

    def _make_network_row(self, net: dict) -> Gtk.Widget:
        ssid = net["ssid"]
        sig = net["signal"]
        sec = net["security"]
        active = net["active"]
        secured = bool(sec) and sec != "--"
        icon = signal_icon(sig)

        if active:
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            row.get_style_context().add_class("wifi-row-active")

            lbl = Gtk.Label(label=f"● {icon} {ssid}")
            lbl.set_xalign(0.0)
            lbl.set_ellipsize(Pango.EllipsizeMode.END)
            row.pack_start(lbl, True, True, 0)

            sig_lbl = Gtk.Label(label=f"{sig}%")
            sig_lbl.get_style_context().add_class("wifi-muted")
            row.pack_start(sig_lbl, False, False, 0)

            disc_btn = Gtk.Button(label="Disconnect")
            disc_btn.get_style_context().add_class("small-action")
            disc_btn.connect("clicked", self.on_disconnect_clicked)
            row.pack_start(disc_btn, False, False, 0)
            return row

        btn = Gtk.Button()
        btn.get_style_context().add_class("wifi-row")
        inner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        btn.add(inner)

        lbl = Gtk.Label(label=f"{icon} {ssid}")
        lbl.set_xalign(0.0)
        lbl.set_ellipsize(Pango.EllipsizeMode.END)
        inner.pack_start(lbl, True, True, 0)

        right_text = f"󰌾 {sig}%" if secured else f"{sig}%"
        right_lbl = Gtk.Label(label=right_text)
        right_lbl.get_style_context().add_class("wifi-muted")
        inner.pack_start(right_lbl, False, False, 0)

        btn.connect("clicked", lambda *_: self.on_network_clicked(net))
        return btn

    def on_key_press(self, _win: Gtk.Window, event: Gdk.EventKey) -> bool:
        if event.keyval == Gdk.KEY_Escape:
            if self.pw_box.get_visible():
                self.hide_password_box()
            else:
                self.quit()
            return True
        return False

    def on_refresh_clicked(self, _btn: Gtk.Button) -> None:
        self.load_state(rescan=True)

    def on_settings_clicked(self, _btn: Gtk.Button) -> None:
        subprocess.Popen(
            ["nm-connection-editor"],
            start_new_session=True,
            close_fds=True,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.quit()

    def on_switch_state_set(self, _switch: Gtk.Switch, state: bool) -> bool:
        if self._updating_switch:
            return False
        if self._busy:
            self.set_switch_state(not state)
            return True

        self._busy = True
        self.hide_password_box()
        self.set_status("Enabling Wi-Fi…" if state else "Disabling Wi-Fi…")

        def worker() -> None:
            rc, _, err = run_cmd(
                ["nmcli", "radio", "wifi", "on" if state else "off"],
                timeout=8.0,
            )
            refresh_bar()
            GLib.idle_add(self._on_radio_toggled, state, rc, err)

        threading.Thread(target=worker, daemon=True).start()
        return True

    def _on_radio_toggled(self, desired: bool, rc: int, err: str) -> bool:
        self._busy = False
        if rc != 0:
            self.set_switch_state(not desired)
            self.set_status(err or "Failed to toggle Wi-Fi", error=True)
            return False
        self.set_switch_state(desired)
        if desired:
            self.load_state(rescan=True)
        else:
            self.load_state(rescan=False)
        return False

    def on_disconnect_clicked(self, _btn: Gtk.Button) -> None:
        if self._busy or not self._wifi_dev:
            return
        self._busy = True
        self.set_status(f"Disconnecting from {self._current_ssid}…")

        dev = self._wifi_dev

        def worker() -> None:
            rc, _, err = run_cmd(["nmcli", "dev", "disconnect", dev], timeout=10.0)
            refresh_bar()
            GLib.idle_add(self._on_action_done, rc, err, "Disconnected")

        threading.Thread(target=worker, daemon=True).start()

    def on_network_clicked(self, net: dict) -> None:
        if self._busy:
            return
        ssid = net["ssid"]
        sec = net["security"]
        secured = bool(sec) and sec != "--"

        self._busy = True
        self.hide_password_box()
        self.set_status(f"Connecting to {ssid}…")

        def worker() -> None:
            saved_conn = find_saved_connection(ssid)
            if saved_conn:
                rc, _, err = run_cmd(
                    ["nmcli", "connection", "up", "id", saved_conn],
                    timeout=20.0,
                )
                if rc == 0:
                    refresh_bar()
                    GLib.idle_add(self._on_action_done, 0, "", f"Connected to {ssid}")
                    return
                if secured:
                    GLib.idle_add(
                        self._prompt_password,
                        ssid,
                        saved_conn,
                        err or "Authentication failed; enter password",
                    )
                    return
                refresh_bar()
                GLib.idle_add(
                    self._on_action_done,
                    rc,
                    err or f"Failed to connect to {ssid}",
                    "",
                )
                return

            if not secured:
                rc, _, err = run_cmd(
                    ["nmcli", "device", "wifi", "connect", ssid],
                    timeout=20.0,
                )
                refresh_bar()
                GLib.idle_add(
                    self._on_action_done,
                    rc,
                    err or f"Failed to connect to {ssid}",
                    f"Connected to {ssid}",
                )
                return

            GLib.idle_add(self._prompt_password, ssid, None, "")

        threading.Thread(target=worker, daemon=True).start()

    def _prompt_password(
        self, ssid: str, stale_conn: str | None, err_msg: str
    ) -> bool:
        self._busy = False
        self._pending_ssid = ssid
        self._stale_conn = stale_conn
        self._show_password = False
        self.pw_entry.set_visibility(False)
        self.pw_eye_btn.set_label("󰈈")
        self.pw_entry.set_text("")
        self.pw_label.set_text(f"Password for {ssid}")
        if err_msg:
            self.set_status(err_msg, error=True)
        else:
            self.set_status("")
        self.pw_box.set_no_show_all(False)
        self.pw_box.show_all()
        self.pw_entry.grab_focus()
        return False

    def hide_password_box(self) -> None:
        self._pending_ssid = ""
        self._stale_conn = None
        self.pw_entry.set_text("")
        self.pw_box.hide()
        self.pw_box.set_no_show_all(True)

    def on_toggle_pw_visibility(self, _btn: Gtk.Button) -> None:
        self._show_password = not self._show_password
        self.pw_entry.set_visibility(self._show_password)
        self.pw_eye_btn.set_label("󰈉" if self._show_password else "󰈈")

    def on_pw_submit(self, _widget: Gtk.Widget) -> None:
        if self._busy or not self._pending_ssid:
            return
        password = self.pw_entry.get_text()
        if not password:
            self.set_status("Password cannot be empty", error=True)
            return

        ssid = self._pending_ssid
        stale_conn = self._stale_conn
        self._busy = True
        self.set_status(f"Connecting to {ssid}…")

        def worker() -> None:
            if stale_conn:
                rc, err = reconnect_with_password(stale_conn, password)
            else:
                rc, _, err = run_cmd(
                    ["nmcli", "device", "wifi", "connect", ssid, "password", password],
                    timeout=25.0,
                )
            refresh_bar()
            GLib.idle_add(self._on_pw_result, ssid, rc, err)

        threading.Thread(target=worker, daemon=True).start()

    def _on_pw_result(self, ssid: str, rc: int, err: str) -> bool:
        self._busy = False
        if rc == 0:
            self.hide_password_box()
            self.set_status(f"Connected to {ssid}")
            self.load_state(rescan=False)
        else:
            self._stale_conn = find_saved_connection(ssid)
            self.set_status(err or f"Failed to connect to {ssid}", error=True)
            self.pw_entry.grab_focus()
        return False

    def _on_action_done(self, rc: int, err: str, ok_msg: str) -> bool:
        self._busy = False
        if rc == 0:
            self.set_status(ok_msg)
        else:
            self.set_status(err or "Action failed", error=True)
        self.load_state(rescan=False)
        return False


def main() -> int:
    if not acquire_single_instance_or_toggle():
        return 0

    app = WifiDropdown()

    def handle_sig(*_args) -> bool:
        app.quit()
        return False

    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGTERM, handle_sig)
    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGINT, handle_sig)

    try:
        app.show()
        Gtk.main()
    finally:
        cleanup_pidfile()
    return 0


if __name__ == "__main__":
    sys.exit(main())
