"""Evidence must never echo the credentials used by the acceptance driver."""
import runpy
from pathlib import Path


def test_installed_transcript_redacts_commands_and_results(tmp_path):
    driver = runpy.run_path(str(Path(__file__).parents[1] / "phase6-install.py"))
    guest = driver["Installed"](str(tmp_path), None, None).g
    guest._log("check " + driver["PW"], 1, "error " + driver["LUKS_PW"])
    guest._transcript.close()
    assert (tmp_path / "transcript.txt").read_text() == (
        "$ check [redacted]\n[rc=1]\nerror [redacted]\n\n"
    )


def test_new_account_does_not_get_raw_input_or_tty_access(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "installer"))
    import axiom_install as installer
    monkeypatch.setattr(installer, "hash_password", lambda _: "unused")
    account = installer.build_creds({"username": "dev", "password": "", "luks": False})["users"][0]
    assert not {"input", "tty"}.intersection(account["groups"])


def test_greeter_waits_for_complete_screendump(tmp_path, monkeypatch):
    driver = runpy.run_path(str(Path(__file__).parents[1] / "phase6-install.py"))
    guest = driver["Installed"](str(tmp_path), None, None).g
    frame = tmp_path / "login.ppm"
    partial = b"P6\n2 1\n255\n" + bytes.fromhex("ff9418")
    monkeypatch.setattr(guest, "monitor", lambda *a, **kw: frame.write_bytes(partial))
    monkeypatch.setattr(driver["time"], "sleep", lambda _: frame.write_bytes(partial + bytes(3)))
    counts = driver["screen_colours"](guest, "login", driver["LOGIN_COLOURS"], step=1)
    assert counts == {"wordmark": 0, "box": 1, "error": 0}
