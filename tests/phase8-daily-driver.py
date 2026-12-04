#!/usr/bin/env python3
"""Phase 8 daily-driver acceptance on an installed btrfs system (Stage 3, ADR-040).

    tests/phase8-daily-driver.py INSTALL_DIR OUTDIR

INSTALL_DIR is the Phase 6 install stage's output (disk.qcow2 and OVMF_VARS.fd). The guest boots the
installed disk with user-mode networking, logs in as the installer-created user and reaches a root shell
through sudo, as the other installed-system tests do.

Checks, in order:
  1. the packages the daily-driver features need are installed
  2. firewall: ufw is active with inbound denied by default (ADR-040)
  3. printing: cups is listening; a job to the cups-pdf printer produces a PDF for the user
  4. viewers: the default apps for images, video and PDF are the ones shipped
  5. Hub runtimes: npm, pipx and fuse2 are present for the user (user-scope installs)
  6. idle lock: hypridle is configured to lock before sleep; the config is in the installed image
  7. graphical checks (idle lock trigger, screenshot): run only if the Axiom Shell answers over IPC;
     otherwise they are reported as SKIP, never as PASS

Exit codes: 0 all checks pass, 1 a check failed, 2 usage, 3 the guest never reached a login prompt.
A SKIP is printed as such and does not fail the run; it must be read as "not proven".
Evidence: OUTDIR/transcript.txt (every root command with rc and output), serial log and screendump.
"""
import os
import re
import shlex
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qemu_lib import Guest  # noqa: E402

USER = os.environ.get("AXIOM_TEST_USER", "dev")
PW = os.environ.get("AXIOM_TEST_PASSWORD", "correct-horse-9")
if len(sys.argv) != 3 or not os.path.isdir(sys.argv[1]):
    print(__doc__)
    sys.exit(2)
INST, OUT = sys.argv[1], sys.argv[2]
DISK = os.path.join(INST, "disk.qcow2")
VARS = os.path.join(INST, "OVMF_VARS.fd")
os.makedirs(OUT, exist_ok=True)

PACKAGES = ["hypridle", "ufw", "cups", "cups-pdf", "cups-pk-helper", "system-config-printer", "avahi",
            "udisks2", "udiskie", "gvfs-mtp", "imv", "mpv", "zathura", "zathura-pdf-mupdf", "npm", "python-pipx", "fuse2"]


def boot():
    g = Guest(None, OUT, mem=2560, smp=2)
    g.vars_src = VARS
    g.extra = ["-nic", "user,model=virtio-net-pci",
               "-drive", f"file={DISK},if=virtio,format=qcow2,cache=unsafe"]
    g.start()
    return g


def serial_root(g, mark=0):
    """Log in as the installed user, then reach a root shell through sudo (root is locked)."""
    if not g.wait_for("login:", 420, mark):
        return False
    time.sleep(3)
    g._write(USER + "\n"); time.sleep(2)
    g._write(PW + "\n"); time.sleep(5)
    g._write("sudo -S -p '' -i\n"); time.sleep(2)
    g._write(PW + "\n"); time.sleep(3)
    g._write("exec sh\n"); time.sleep(2)
    g._write("stty -echo; PS1=; PS2=\n"); time.sleep(1.5)
    return g.sh("id -u", 15)[1].strip() == "0"


def as_user(g, cmd, timeout=60):
    """Run as the installed user with the session's runtime directory, the way the desktop runs apps."""
    env = f"XDG_RUNTIME_DIR=/run/user/$(id -u {USER}) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u {USER})/bus"
    return g.sh(f"su {USER} -s /bin/sh -c {shlex.quote(env + ' ' + cmd)}", timeout)


def skip(msg):
    print("SKIP:", msg, flush=True)



def graphical_checks(out):
    """Boot a copy of the installed disk, log in at the greeter by keyboard, then check the lock and a screenshot.

    Returns the number of failed checks in this boot (the Guest records them in its own list).
    """
    import shutil
    gdir = os.path.join(out, "graphical")
    os.makedirs(gdir, exist_ok=True)
    shutil.copy(DISK, os.path.join(gdir, "disk.qcow2"))
    shutil.copy(VARS, os.path.join(gdir, "OVMF_VARS.fd"))
    gg = Guest(None, gdir, mem=2560, smp=2)
    gg.vars_src = VARS
    gg.duser = USER
    gg.extra = ["-nic", "user,model=virtio-net-pci",
                "-drive", f"file={os.path.join(gdir, 'disk.qcow2')},if=virtio,format=qcow2,cache=unsafe"]
    # Firmware sometimes stalls at its boot menu before the disk boots (see tests/qemu-boot.sh); retry those.
    reached = False
    for attempt in range(1, 4):
        gg.start()
        if gg.wait_for("login:", 420):
            reached = True
            break
        print(f"graphical boot attempt {attempt} ended without a login prompt; retrying", flush=True)
        gg.kill()
    if not reached:
        gg.check(False, "graphical boot reached the system")
        return 1
    try:
        time.sleep(60)  # greetd draws the greeter on the DRM console; the serial console has no prompt for it
        start = len(gg.raw)
        gg.type(PW, 0.8)
        gg.key("ret", 2)
        ok = gg.wait_for("AXIOM_SHELL_READY", 240, start)
        gg.check(ok, "greeter login starts the Axiom Shell (AXIOM_SHELL_READY)")
        if not ok:
            return len(gg.failures)
        time.sleep(10)
        rc, out1 = as_user(gg, f"qs ipc call axiom isLocked", 40)
        gg.check(out1.strip().splitlines()[-1].strip() == "false", "the desktop starts unlocked")
        as_user(gg, "qs ipc call axiom lock", 30)
        time.sleep(4)
        rc, out2 = as_user(gg, "qs ipc call axiom isLocked", 40)
        gg.check(out2.strip().splitlines()[-1].strip() == "true", "the lock command locks the session")
        gg.shot("locked")
        gg.type("not-the-password", 0.6)
        gg.key("ret", 4)
        rc, out3 = as_user(gg, "qs ipc call axiom isLocked", 40)
        gg.check(out3.strip().splitlines()[-1].strip() == "true", "a wrong password keeps the session locked")
        gg.type(PW, 0.6)
        gg.key("ret", 5)
        rc, out4 = as_user(gg, "qs ipc call axiom isLocked", 40)
        gg.check(out4.strip().splitlines()[-1].strip() == "false", "the right password unlocks the session")
        as_user(gg, "grim /tmp/axiom-shot.png", 60)
        rc, sig = as_user(gg, "head -c 4 /tmp/axiom-shot.png | od -An -tx1 | tr -s ' '", 30)
        gg.check(sig.strip() == "89 50 4e 47", f"a screenshot is taken with grim (PNG signature, got {sig.strip()!r})")
        gg.shot("unlocked")
    finally:
        gg.kill()
    return len(gg.failures)

g = boot()
for attempt in range(1, 4):  # firmware can stall at its boot menu (see tests/qemu-boot.sh); retry those
    if g.wait_for("login:", 420):
        break
    print(f"boot attempt {attempt} ended without a login prompt; retrying", flush=True)
    g.kill()
    g = boot()
else:
    g.kill()
    sys.exit(3)
if not serial_root(g):
    g.check(False, "root shell reached through the installed user's sudo")
    g.kill()
    sys.exit(1)
g.check(True, "root shell reached through the installed user's sudo")

# 1. packages
missing = []
for pkg in PACKAGES:
    rc, _ = g.sh(f"pacman -Qq {pkg}", 20)
    if rc != 0:
        missing.append(pkg)
g.check(not missing, f"daily-driver packages are installed (missing: {missing or 'none'})")

# 2. firewall (ADR-040)
rc, out = g.sh("ufw status verbose", 30)
g.check("Status: active" in out, "ufw is active")
g.check("Default: deny (incoming)" in out, "ufw denies incoming connections by default")

# 3. printing: cups answers, a PDF printer is created with no errors hidden, and a job produces a PDF
rc, out = g.sh("systemctl is-active cups.socket cups.service 2>/dev/null | head -n 1", 30)
g.check(out.strip() == "active", f"cups is active (got {out.strip()!r})")
rc, ppd = g.sh("ls /usr/share/cups/model/*[Pp][Dd][Ff]*.ppd* 2>/dev/null | head -n 1; test -x /usr/lib/cups/backend/cups-pdf; echo BACKEND_RC=$?", 30)
ppd_path = ppd.split("\n")[0].strip()
g.check("BACKEND_RC=0" in ppd, "the cups-pdf backend is installed")
g.check(bool(ppd_path) and ppd_path.endswith(".ppd"), f"a cups-pdf PPD is installed ({ppd_path or 'none'})")
rc, out = g.sh(f"lpadmin -p TestPDF -E -v cups-pdf:/ -P {shlex.quote(ppd_path)}; echo RC=$?", 60)
g.check("RC=0" in out, "the PDF printer is created (lpadmin exit 0, errors shown)")
rc, out = g.sh("lpstat -p TestPDF 2>&1; echo RC=$?", 30)
g.check("RC=0" in out and "TestPDF" in out, "CUPS lists the TestPDF printer")
g.sh("printf 'axiom print test\\n' > /tmp/print-test.txt; chmod 644 /tmp/print-test.txt", 20)
rc, out = g.sh(f"su {USER} -s /bin/sh -c 'lp -d TestPDF /tmp/print-test.txt' ; echo RC=$?", 60)
g.check("RC=0" in out and "request id is" in out, "a print job is accepted by TestPDF")
pdf = ""
for _ in range(12):  # up to 60 s for the backend to write the file
    time.sleep(5)
    rc, out = g.sh(f"find /home/{USER} /var/spool/cups-pdf -name '*.pdf' 2>/dev/null | head -n 1", 30)
    pdf = out.strip()
    if pdf:
        break
g.check(bool(pdf), f"the print job produced a PDF ({pdf or 'none within 60 s'})")
rc, out = g.sh("grep -i -e 'pdf' -e 'error' /var/log/cups/error_log 2>/dev/null | tail -n 5", 30)
if not pdf:
    print("INFO: cups error_log:", out.strip(), flush=True)

# 4. viewers: the defaults shipped in mimeapps.list
for mime, want in (("image/png", "imv.desktop"), ("video/mp4", "mpv.desktop"),
                   ("application/pdf", "org.pwmt.zathura-pdf-mupdf.desktop")):
    rc, out = as_user(g, f"xdg-mime query default {mime}", 30)
    g.check(out.strip() == want, f"default app for {mime} is {want} (got {out.strip()!r})")

# 5. Hub runtimes can run as the user without root
rc, out = as_user(g, "npm --version && pipx --version && fusermount --version >/dev/null 2>&1; echo RC=$?", 60)
g.check("RC=0" in out, "npm and pipx run for the user; fuse2 is present")

# 6. idle lock is configured to lock before sleep (the config ships in the image)
rc, out = g.sh("grep -c 'before_sleep_cmd = qs ipc call axiom lock' /etc/axiom/hypridle.conf", 20)
g.check(out.strip() == "1", "hypridle locks before sleep (config installed)")
rc, out = g.sh("grep -c 'hypridle -c /etc/axiom/hypridle.conf' /etc/axiom/hypr/hyprland.lua /etc/axiom/labwc/autostart", 20)
g.check(all(l.endswith(":1") for l in out.split()), "both compositors start hypridle")

# 7. graphical checks run in their own boot: the greeter logs in, the Axiom Shell starts, then lock and screenshot
g.kill()
gfail = graphical_checks(OUT)
sys.exit(1 if (g.failures or gfail) else 0)
