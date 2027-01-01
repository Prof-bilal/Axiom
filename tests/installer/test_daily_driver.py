"""Phase 8 daily driver: the live image and the installed system agree on packages and wiring."""
import configparser
import os
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "installer"))
import axiom_install as ai  # noqa: E402

ROOTFS = os.path.join(REPO, "iso/phase3/airootfs")
PACKAGES = ["sway", "swayidle", "zram-generator", "iwd",
            "ufw", "cups", "cups-pdf", "cups-pk-helper", "system-config-printer", "avahi",
            "udisks2", "udiskie", "gvfs-mtp", "imv", "mpv", "zathura", "zathura-pdf-mupdf",
            "npm", "python-pipx", "fuse2",
            "fuzzel", "mako", "swaybg", "swaylock", "slurp"]


def read(path):
    with open(os.path.join(REPO, path)) as fh:
        return fh.read()


class DailyDriver(unittest.TestCase):
    def test_packages_on_live_and_installed(self):
        live = read("iso/phase3/packages.x86_64").split("\n")
        for pkg in PACKAGES:
            self.assertIn(pkg, live)
            self.assertIn(pkg, ai.BASE_PACKAGES)

    def test_firewall_network_and_socket_activated_print_services_are_enabled(self):
        for svc in ("systemd-networkd", "systemd-resolved", "iwd", "ufw", "cups.socket"):
            self.assertIn(svc, ai.SERVICES)
        # ADR-042/044: NetworkManager, power-profiles-daemon, avahi-daemon, fcitx5 are not enabled.
        for dropped in ("NetworkManager", "power-profiles-daemon", "avahi-daemon", "fcitx5"):
            self.assertNotIn(dropped, ai.SERVICES)
        self.assertIn("ENABLED=yes", ai.FIREWALL_SETUP[0])

    def test_resolver_policy_ships_on_live_and_installed_systems(self):
        directory = "/etc/systemd/resolved.conf.d"
        self.assertIn(directory, ai.OVERLAY)
        config = configparser.ConfigParser()
        config.read_string(read("iso/phase3/airootfs" + directory + "/archiso.conf"))
        self.assertFalse(config.getboolean("Resolve", "LLMNR"))
        self.assertTrue(config.getboolean("Resolve", "MulticastDNS"))

    def test_both_compositors_start_swayidle_lock_and_opt_in_automount(self):
        for path in ("etc/axiom/sway/config", "etc/axiom/labwc/autostart"):
            text = read("iso/phase3/airootfs/" + path)
            self.assertIn("swayidle -w", text)
            self.assertIn("swaylock -f", text)
            self.assertIn("AXIOM_AUTOMOUNT", text)
            self.assertIn("udiskie --no-tray", text)

    def test_zram_and_thp_config_ship_installed(self):
        zram = read("iso/phase3/airootfs/etc/systemd/zram-generator.conf")
        self.assertIn("compression-algorithm = zstd", zram)
        self.assertIn("/etc/systemd/zram-generator.conf", ai.OVERLAY)
        self.assertIn("/etc/sysctl.d/99-axiom-zram.conf", ai.OVERLAY)
        self.assertIn("/etc/axiom", ai.OVERLAY)


if __name__ == "__main__":
    unittest.main()
