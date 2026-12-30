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


if __name__ == "__main__":
    unittest.main()
