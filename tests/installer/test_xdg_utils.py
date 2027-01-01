"""Regression checks for the xdg-utils 1.2.1-3 CVE-2020-27748 backport (AVG-1420)."""
import hashlib
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
import sys
sys.path.insert(0, os.path.join(REPO, "installer"))
import axiom_install as ai  # noqa: E402

PACKAGE_DIR = Path(REPO) / "packages" / "xdg-utils"
PATCHES = [
    "5f3f563d69ae72bbefe9031c68d8167935abcba5.patch",
    "be7c2ce232472ed9f090eb5aac62db5481eb2fbc.patch",
    "592cf2fd21dbe0c3df84006e075fb593d35df930.patch",
    "9043ac2e8fb729b51bcccf85af536c6d2fc166ae.patch",
]


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


class Packaging(unittest.TestCase):
    def setUp(self):
        self.pkgbuild = (PACKAGE_DIR / "PKGBUILD").read_text()

    def test_version_and_sources_are_pinned(self):
        self.assertIn("pkgver=1.2.1", self.pkgbuild)
        self.assertIn("pkgrel=3", self.pkgbuild)
        self.assertIn("https://gitlab.freedesktop.org/xdg/xdg-utils/-/archive/v${pkgver}/xdg-utils-v${pkgver}.tar.gz",
                      self.pkgbuild)
        self.assertIn("f6b648c064464c2636884c05746e80428110a576f8daacf46ef2e554dcfdae75", self.pkgbuild)
        self.assertNotIn("SKIP", self.pkgbuild)
        self.assertNotRegex(self.pkgbuild, r"(?m)^\s*(curl|wget)\b")

    def test_patch_files_match_the_pinned_checksums(self):
        for name in PATCHES:
            path = PACKAGE_DIR / name
            self.assertTrue(path.is_file(), name)
            self.assertRegex(path.read_text(errors="replace"), r"(?s)\AFrom [0-9a-f]{40} ")
            self.assertIn(_sha256(path), self.pkgbuild)
        self.assertEqual(self.pkgbuild.count("patch -Np1 -i"), 4)

    def test_review_key_matches_installer_pin(self):
        self.assertEqual((PACKAGE_DIR / "review-key-fingerprint.txt").read_text().strip(),
                         ai.LOCAL_PACKAGE_KEY_FPR)
        key = (PACKAGE_DIR / "review-signing-key.asc").read_text()
        self.assertIn("BEGIN PGP PUBLIC KEY BLOCK", key)
        self.assertNotIn("PRIVATE KEY", key)
        self.assertEqual(ai.LOCAL_PACKAGE_KEY,
                         "/usr/local/lib/axiom-installer/xdg-utils-review-signing.asc")

    def test_build_script_stages_key_and_signed_package(self):
        build = (Path(REPO) / "scripts" / "build-phase3-iso.sh").read_text()
        self.assertIn("packages/xdg-utils/review-signing-key.asc", build)
        self.assertIn("AXIOM_XDG_UTILS_PACKAGE", build)

    def test_installer_installs_security_update_before_signature_policy_is_applied(self):
        src = (Path(REPO) / "installer" / "axiom_install.py").read_text()
        self.assertLess(src.index("install_local_packages(target)"), src.index("require_local_signatures(target)"))
        self.assertIn("LocalFileSigLevel = Required", src)


class LocalPackageInstall(unittest.TestCase):
    def _fixture(self, tmp):
        root = Path(tmp)
        source = root / "packages"
        source.mkdir()
        key = root / "review.asc"
        key.write_text("-----BEGIN PGP PUBLIC KEY BLOCK-----\n")
        package = source / "xdg-utils-1.2.1-3-any.pkg.tar.zst"
        package.write_bytes(b"fixture package")
        package.with_name(package.name + ".sig").write_bytes(b"fixture sig")
        return source, key, package

    def test_install_uses_temporary_required_keyring_and_does_not_modify_target_conf(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, key, package = self._fixture(tmp)
            target = Path(tmp) / "target"
            (target / "etc").mkdir(parents=True)
            conf = target / "etc" / "pacman.conf"
            conf.write_text("[options]\nSigLevel = Required DatabaseOptional\n")
            before = conf.read_text()
            commands = []
            configs = []

            def fake_run(cmd, **kw):
                commands.append(cmd)
                if cmd[0] == "pacman":
                    configs.append(Path(cmd[cmd.index("--config") + 1]).read_text())
                return None

            with mock.patch.object(ai, "run", fake_run):
                ai.install_local_packages(target=str(target), source=str(source), key=str(key),
                                          fingerprint="FINGERPRINT", workdir=tmp,
                                          packages=(("xdg-utils", "1.2.1-3", package.name, _sha256(package)),))
            self.assertEqual(conf.read_text(), before)
            self.assertEqual(commands[0][0], "pacman-key")
            self.assertIn("--init", commands[0])
            self.assertEqual(commands[1][0], "pacman-key")
            self.assertIn("--add", commands[1])
            self.assertIn(str(key), commands[1])
            self.assertEqual(commands[2][-2:], ["--lsign-key", "FINGERPRINT"])
            self.assertEqual(commands[3][0], "pacman")
            self.assertIn("LocalFileSigLevel = Required", configs[0])
            self.assertIn("SigLevel = Required DatabaseOptional", configs[0])
            self.assertIn(str(package), commands[3])
            hook = commands[3][commands[3].index("--hookdir") + 1]
            self.assertNotEqual(hook, str(target / "etc" / "pacman.d" / "hooks"))
            self.assertFalse((target / "etc" / "pacman.d" / "hooks").exists())

    def test_checksum_mismatch_and_missing_signature_are_rejected_before_pacman_upgrade(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, key, package = self._fixture(tmp)
            with mock.patch.object(ai, "run") as run:
                with self.assertRaises(RuntimeError):
                    ai.install_local_packages(target=tmp, source=str(source), key=str(key),
                                               fingerprint="FINGERPRINT", workdir=tmp,
                                               packages=(("xdg-utils", "1.2.1-3", package.name, "0" * 64),))
            run.assert_not_called()
            package.with_name(package.name + ".sig").unlink()
            with mock.patch.object(ai, "run") as run:
                with self.assertRaises(RuntimeError):
                    ai.install_local_packages(target=tmp, source=str(source), key=str(key),
                                               fingerprint="FINGERPRINT", workdir=tmp,
                                               packages=(("xdg-utils", "1.2.1-3", package.name, _sha256(package)),))
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
