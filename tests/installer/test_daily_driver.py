"""Phase 8 daily driver: the live image and the installed system agree on packages and wiring."""
import os
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "installer"))
import axiom_install as ai  # noqa: E402

ROOTFS = os.path.join(REPO, "iso/phase3/airootfs")
PACKAGES = ["hypridle", "ufw", "cups", "cups-pdf", "cups-pk-helper", "system-config-printer", "avahi",
            "udisks2", "udiskie", "gvfs-mtp", "imv", "mpv", "zathura", "zathura-pdf-mupdf",
            "npm", "python-pipx", "fuse2",
            "waybar", "fuzzel", "mako", "swaybg", "swaylock", "slurp"]


def read(path):
    with open(os.path.join(REPO, path)) as fh:
        return fh.read()


class DailyDriver(unittest.TestCase):
    def test_packages_on_live_and_installed(self):
        live = read("iso/phase3/packages.x86_64").split("\n")
        for pkg in PACKAGES:
            self.assertIn(pkg, live)
            self.assertIn(pkg, ai.BASE_PACKAGES)

    def test_firewall_and_socket_activated_print_services_are_enabled(self):
        for svc in ("ufw", "cups.socket"):
            self.assertIn(svc, ai.SERVICES)
        # ADR-042: avahi-daemon and fcitx5 are opt-in (not enabled by default).
        self.assertNotIn("avahi-daemon", ai.SERVICES)
        self.assertNotIn("fcitx5", ai.SERVICES)
        self.assertIn("ENABLED=yes", ai.FIREWALL_SETUP[0])

    def test_both_compositors_start_idle_lock_and_opt_in_automount(self):
        for path in ("etc/axiom/hypr/hyprland.lua", "etc/axiom/labwc/autostart"):
            text = read("iso/phase3/airootfs/" + path)
            self.assertIn("hypridle -c /etc/axiom/hypridle.conf", text)
            self.assertIn("AXIOM_AUTOMOUNT", text)
            self.assertIn("udiskie --no-tray", text)

    def test_idle_config_locks_before_sleep_with_swaylock_and_ships_installed(self):
        conf = read("iso/phase3/airootfs/etc/axiom/hypridle.conf")
        self.assertIn("swaylock", conf)
        self.assertIn("before_sleep_cmd = loginctl lock-session", conf)
        self.assertNotIn("qs ipc", conf)
        self.assertIn("/etc/axiom", ai.OVERLAY)


if __name__ == "__main__":
    unittest.main()
