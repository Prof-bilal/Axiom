"""ADR-042 verification: lean waybar/fuzzel/mako/swaybg shell and lean Hyprland/labwc configs."""
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOTFS = os.path.join(REPO, "iso/phase3/airootfs")
sys.path.insert(0, os.path.join(REPO, "installer"))
import axiom_install as ai  # noqa: E402


def read(relpath):
    with open(os.path.join(ROOTFS, relpath), encoding="utf-8") as fh:
        return fh.read()


def strip_jsonc_comments(text):
    lines = []
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("//"):
            continue
        lines.append(line)
    return "\n".join(lines)


class LeanShellTests(unittest.TestCase):
    def test_waybar_jsonc_valid_and_no_fast_polling(self):
        raw = read("etc/axiom/waybar/config.jsonc")
        cfg = json.loads(strip_jsonc_comments(raw))
        self.assertIn("hyprland/workspaces", cfg["modules-left"])
        self.assertIn("clock", cfg["modules-center"])
        # No module may poll faster than 30 seconds.
        for key, val in cfg.items():
            if isinstance(val, dict) and "interval" in val:
                self.assertGreaterEqual(val["interval"], 30, f"Module {key} polls too fast")

    def test_waybar_css_has_balanced_braces_and_no_animations(self):
        css = read("etc/axiom/waybar/style.css")
        self.assertEqual(css.count("{"), css.count("}"))
        self.assertNotIn("@keyframes", css)
        self.assertIn("transition: none", css)

    def test_hyprland_lua_is_lean_and_has_no_qs_ipc(self):
        lua = read("etc/axiom/hypr/hyprland.lua")
        self.assertNotIn("qs ipc", lua)
        self.assertNotIn("hl.curve", lua)
        self.assertNotIn("hl.animation", lua)
        self.assertIn("rounding = 0", lua)
        self.assertIn("shadow = { enabled = false }", lua)
        self.assertIn("blur = { enabled = false }", lua)
        self.assertIn("enabled = false", lua)
        self.assertIn("vfr = true", lua)
        self.assertIn("sync_gsettings_theme = false", lua)
        self.assertIn('os.getenv("AXIOM_XWAYLAND") == "1"', lua)
        self.assertIn("fuzzel --config /etc/axiom/fuzzel/fuzzel.ini", lua)
        self.assertIn("makoctl", lua)

    def test_hyprland_lua_loads(self):
        # Hyprland 0.56 loads this file as Lua. Shell commands that embed double
        # quotes must be long strings, or the compositor cannot start.
        lua_bin = shutil.which("lua5.4") or shutil.which("lua") or shutil.which("lua5.3")
        if not lua_bin:
            self.skipTest("lua interpreter not installed")
        path = os.path.join(ROOTFS, "etc/axiom/hypr/hyprland.lua")
        subprocess.run(
            [lua_bin, "-e", "assert(loadfile(%r))" % path],
            check=True,
        )

    def test_labwc_rc_xml_valid_and_has_no_qs_ipc(self):
        raw = read("etc/axiom/labwc/rc.xml")
        self.assertNotIn("qs ipc", raw)
        root = ET.fromstring(raw)
        self.assertEqual(root.tag, "labwc_config")
        self.assertIn("<cornerRadius>0</cornerRadius>", raw)
        self.assertIn("<dropShadows>no</dropShadows>", raw)
        self.assertIn("fuzzel --config /etc/axiom/fuzzel/fuzzel.ini", raw)
        self.assertIn("makoctl", raw)

    def test_axiom_shell_replaces_quickshell_with_waybar_mako_swaybg(self):
        script = read("usr/local/bin/axiom-shell")
        self.assertNotIn("quickshell", script)
        self.assertIn("waybar -c /etc/axiom/waybar/config.jsonc", script)
        self.assertIn("mako -c /etc/axiom/mako/config", script)
        self.assertIn("swaybg", script)
        self.assertIn("polkit-gnome-authentication-agent-1", script)

    def test_axiom_terminal_has_no_qs_ipc(self):
        script = read("usr/local/bin/axiom-terminal")
        self.assertNotIn("qs ipc", script)

    def test_on_demand_apps_still_work_without_desktop_shell(self):
        app_launcher = read("usr/local/bin/axiom-app")
        self.assertIn("exec quickshell -p", app_launcher)
        self.assertIn("hub|installer", app_launcher)

    def test_no_browser_prewarm_and_lean_services(self):
        for svc in ai.SERVICES:
            self.assertNotIn("prewarm", svc)
            self.assertNotIn("avahi", svc)
            self.assertNotIn("fcitx", svc)
            self.assertNotIn("docker.service", svc)
        self.assertIn("cups.socket", ai.SERVICES)
        self.assertIn("/usr/local/bin/axiom-power-menu", ai.OVERLAY)


    def test_single_dbus_session_and_opt_in_a11y(self):
        session = read("usr/local/bin/axiom-session")
        self.assertIn('$XDG_RUNTIME_DIR/bus', session)
        self.assertIn("exec_with_bus", session)
        self.assertIn("NO_AT_BRIDGE=1", session)
        self.assertIn("GTK_A11Y=none", session)
        self.assertIn("AXIOM_A11Y", session)
        self.assertIn("pgrep -x waybar", session)

    def test_idle_gtk_daemons_isolated_from_gvfs_and_portals(self):
        shell_script = read("usr/local/bin/axiom-shell")
        self.assertGreaterEqual(shell_script.count("GIO_USE_VFS=local"), 2)
        self.assertGreaterEqual(shell_script.count("GTK_USE_PORTAL=0"), 2)
        self.assertGreaterEqual(shell_script.count("DBUS_SESSION_BUS_ADDRESS=unix:path=/dev/null"), 2)
        # mako must still receive the real session D-Bus for notifications.
        for line in shell_script.splitlines():
            if "mako -c" in line:
                self.assertNotIn("DBUS_SESSION_BUS_ADDRESS=unix:path=/dev/null", line)

    def test_pipewire_socket_activation_and_non_waking_volume(self):
        preset = read("etc/systemd/user-preset/50-axiom-lean.preset")
        self.assertIn("enable pipewire.socket", preset)
        self.assertIn("enable pipewire-pulse.socket", preset)
        self.assertIn("enable wireplumber.service", preset)
        self.assertIn("disable pipewire.service", preset)
        self.assertIn("disable pipewire-pulse.service", preset)

        vol = read("usr/local/bin/axiom-volume")
        self.assertIn("pgrep", vol)
        self.assertIn("pipewire", vol)
        self.assertIn("VOL --", vol)

        cfg = read("etc/axiom/waybar/config.jsonc")
        self.assertNotIn('"wireplumber"', cfg)
        self.assertNotIn('"tray"', cfg)
        self.assertIn('"custom/volume"', cfg)
        self.assertIn("/usr/local/bin/axiom-volume", cfg)

    def test_modemmanager_disabled_and_no_idle_shell_wrappers(self):
        self.assertFalse(os.path.exists(os.path.join(ROOTFS, "etc/systemd/system/multi-user.target.wants/ModemManager.service")))
        self.assertFalse(os.path.exists(os.path.join(ROOTFS, "etc/systemd/system/dbus-org.freedesktop.ModemManager1.service")))
        lua = read("etc/axiom/hypr/hyprland.lua")
        self.assertIn('exec /usr/local/bin/axiom-shell', lua)
        self.assertIn('exec hypridle -c /etc/axiom/hypridle.conf', lua)


if __name__ == "__main__":
    unittest.main()
