"""ADR-042/043/044 verification: lean Sway + swaybar + mako + fuzzel stack, session authentication, zram, THP=never, iwd+networkd."""
import os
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


class LeanShellTests(unittest.TestCase):
    def test_sway_config_is_lean_with_swaybar_and_keybinds(self):
        cfg = read("etc/axiom/sway/config")
        self.assertNotIn("qs ipc", cfg)
        self.assertIn("xwayland disable", cfg)
        self.assertIn("status_command /usr/local/bin/axiom-status", cfg)
        self.assertIn("fuzzel --config /etc/axiom/fuzzel/fuzzel.ini", cfg)
        self.assertIn("makoctl", cfg)
        self.assertIn("swayidle -w", cfg)
        self.assertIn("swaylock -f", cfg)
        self.assertIn("axiom-power-menu", cfg)
        self.assertIn("grim", cfg)
        self.assertIn("pkill -USR1 -f axiom-status", cfg)

    def test_hyprland_lua_still_loads_as_optional_config(self):
        lua_bin = shutil.which("lua5.4") or shutil.which("lua") or shutil.which("lua5.3")
        if not lua_bin:
            self.skipTest("lua interpreter not installed")
        path = os.path.join(ROOTFS, "etc/axiom/hypr/hyprland.lua")
        subprocess.run([lua_bin, "-e", "assert(loadfile(%r))" % path], check=True)

    def test_labwc_rc_xml_valid_and_has_no_qs_ipc(self):
        raw = read("etc/axiom/labwc/rc.xml")
        self.assertNotIn("qs ipc", raw)
        root = ET.fromstring(raw)
        self.assertEqual(root.tag, "labwc_config")
        self.assertIn("<cornerRadius>0</cornerRadius>", raw)
        self.assertIn("<dropShadows>no</dropShadows>", raw)

    def test_axiom_shell_provides_desktop_authentication_without_waybar(self):
        script = read("usr/local/bin/axiom-shell")
        self.assertNotIn("quickshell", script)
        self.assertNotIn("waybar -c", script)
        self.assertIn("mako -c /etc/axiom/mako/config", script)
        self.assertIn("AXIOM_POLKIT_RESIDENT:-1", script)
        self.assertIn("polkit-gnome-authentication-agent-1", script)
        menu = read("usr/local/bin/axiom-power-menu")
        self.assertIn("swaylock -f", menu)
        self.assertNotIn("loginctl lock-session", menu)
        # mako must receive the real session D-Bus for notifications.
        for line in script.splitlines():
            if "mako -c" in line:
                self.assertNotIn("DBUS_SESSION_BUS_ADDRESS=unix:path=/dev/null", line)

    def test_on_demand_pkexec_wrapper_uses_isolated_polkit_gnome(self):
        script = read("usr/local/bin/pkexec")
        self.assertIn("polkit-gnome-authentication-agent-1", script)
        self.assertIn("GIO_USE_VFS=local", script)
        self.assertIn("GTK_USE_PORTAL=0", script)
        self.assertIn("DBUS_SESSION_BUS_ADDRESS=unix:path=/dev/null", script)
        self.assertIn("exec /usr/bin/pkexec \"$@\"", script)
        self.assertIn("PATH=/usr/bin:/bin", script)
        self.assertIn("unset LD_PRELOAD", script)
        self.assertIn("started_pid=$agent_pid", script)

    def test_axiom_status_is_non_waking_and_slow_polling(self):
        script = read("usr/local/bin/axiom-status")
        self.assertIn("pgrep", script)
        self.assertIn("pipewire", script)
        self.assertIn("VOL --", script)
        self.assertIn("sleep 60", script)
        self.assertIn("USR1", script)

    def test_single_dbus_and_opt_in_a11y(self):
        sess = read("usr/local/bin/axiom-session")
        self.assertIn("DBUS_SESSION_BUS_ADDRESS", sess)
        self.assertIn("NO_AT_BRIDGE=1", sess)
        self.assertIn("GTK_A11Y=none", sess)
        self.assertIn("AXIOM_A11Y", sess)

    def test_pipewire_socket_activation(self):
        preset = read("etc/systemd/user-preset/50-axiom-lean.preset")
        self.assertIn("enable pipewire.socket", preset)
        self.assertIn("enable pipewire-pulse.socket", preset)
        self.assertIn("enable wireplumber.service", preset)
        self.assertIn("disable pipewire.service", preset)
        self.assertIn("disable pipewire-pulse.service", preset)

    def test_thp_never_in_live_iso_boot_entries(self):
        iso = os.path.join(REPO, "iso/phase3")
        for rel in (
            "efiboot/loader/entries/01-archiso-linux.conf",
            "grub/grub.cfg",
            "syslinux/archiso_sys-linux.cfg",
        ):
            with open(os.path.join(iso, rel), encoding="utf-8") as fh:
                self.assertIn("transparent_hugepage=never", fh.read(), f"Missing THP=never in {rel}")

    def test_trimmed_services_masked_and_network_switched_to_iwd_networkd(self):
        cust = read("root/customize_airootfs.sh")
        self.assertIn("systemctl enable systemd-networkd.service systemd-resolved.service iwd.service", cust)
        self.assertNotIn("systemctl enable NetworkManager.service", cust)
        for svc in ("systemd-homed.service", "systemd-userdbd.service", "systemd-nsresourced.service", "systemd-coredump.socket"):
            self.assertIn(svc, cust)
            self.assertIn(svc, ai.MASKED_SERVICES)

    def test_no_browser_prewarm_and_lean_packages(self):
        with open(os.path.join(REPO, "iso/phase3/packages.x86_64"), encoding="utf-8") as fh:
            pkgs = set(l.strip() for l in fh if l.strip() and not l.strip().startswith("#"))
        for removed in ("hyprland", "waybar", "networkmanager", "power-profiles-daemon", "hypridle"):
            self.assertNotIn(removed, pkgs)
            self.assertNotIn(removed, ai.BASE_PACKAGES)
        for added in ("sway", "swayidle", "zram-generator", "iwd"):
            self.assertIn(added, pkgs)
            self.assertIn(added, ai.BASE_PACKAGES)

    def test_on_demand_apps_still_work_without_desktop_shell(self):
        app_launcher = read("usr/local/bin/axiom-app")
        self.assertIn("exec quickshell -p", app_launcher)
        self.assertIn("hub|installer", app_launcher)


if __name__ == "__main__":
    unittest.main()
