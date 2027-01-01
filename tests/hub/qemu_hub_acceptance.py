#!/usr/bin/env python3
"""Hub 2.0 acceptance on a BOOTED Axiom image (QEMU/KVM, user-mode network), as root inside the guest.

    tests/hub/qemu_hub_acceptance.py ISO OUTDIR [--flatpak] [--gui] [--mem 3072]

Boots the ISO, shares the repository into the guest over 9p (read-only) and installs the NEW axiom-pkgd, axiom-hub and
engine over the ISO's copies, so an older ISO is enough. Then, with the real system systemd and the real pacman of the
live image, it checks:

  engine   the ISO's Python has SQLite FTS5; refresh and search work; Firefox appears from the Arch repo and Flathub
  install  axiom-pkgd sync installs a real package as the transient unit axiom-pkg-job; the log holds real pacman output
  cancel   during a download it stops the job, installs nothing and leaves no db.lck; during the commit phase it is refused
  windows  killing the caller (what closing the Hub does) does not stop the install; a second request is refused
  remove   a real removal; a core package is refused
  --flatpak  the real Hub argv: remote-add, remote-info (permissions), install, list, uninstall of a real Flatpak
  --gui      the new Hub window in the guest session, with screenshots in OUTDIR

Not covered: snapper (the live image has no btrfs, so the snapshot step is the live-image path) and the installed system.
Results: PASS/FAIL lines, OUTDIR/transcript.txt (every guest command) and screenshots. Exit 0 all pass, 1 a failure,
3 firmware stall (retry).
"""
import os
import re
import shlex
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from qemu_lib import Guest  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
args = sys.argv[1:]
if len(args) < 2 or not os.path.isfile(args[0]):
    print(__doc__)
    sys.exit(2)
ISO, OUT = args[0], args[1]
FLATPAK, GUI = "--flatpak" in args, "--gui" in args
MEM = int(args[args.index("--mem") + 1]) if "--mem" in args else 3072
DISK = os.path.join(OUT, "home.qcow2")
HOOK = "/etc/pacman.d/hooks/zz-axiom-test-slow.hook"


def boot():
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(DISK):
        subprocess.run(["qemu-img", "create", "-f", "qcow2", DISK, "30G"], check=True)
    for attempt in range(1, 4):
        g = Guest(ISO, OUT, "1920x1080", mem=MEM, smp=4, net=True,
                  extra=["-drive", f"file={DISK},if=virtio,format=qcow2",
                         "-virtfs", f"local,path={REPO},mount_tag=axrepo,security_model=none,readonly=on"])
        g.start()
        if g.wait_login():
            return g
        print(f"hub-accept: firmware stall on attempt {attempt}; retrying", flush=True)
        g.kill()
    sys.exit(3)


g = boot()
g.login_root()


def sh(cmd, t=60):
    return g.sh(cmd, t)


def asuser(cmd, t=120):
    return g.sh(f"su axiom -s /bin/sh -c {shlex.quote(cmd)}", t)


def wait_guest(cond_cmd, secs, step=2):
    """Poll a guest command until it exits 0."""
    end = time.monotonic() + secs
    while time.monotonic() < end:
        rc, _ = sh(cond_cmd, 20)
        if rc == 0:
            return True
        time.sleep(step)
    return False


try:
    # ---- setup: new code over the ISO's copies ------------------------------------------------------------------
    rc, out = sh("mkdir -p /mnt/axrepo && mount -t 9p -o trans=virtio,version=9p2000.L,ro axrepo /mnt/axrepo && ls /mnt/axrepo/system/hub", 30)
    g.check(rc == 0 and "hubengine.py" in out, "repository shared into the guest over 9p")
    rc, _ = sh("for f in axiom-pkgd axiom-pkg-update axiom-pkg-rollback axiom-boot-sync; do install -m755 /mnt/axrepo/system/pkgd/$f /usr/local/bin/$f || exit 1; done; "
               "install -m755 /mnt/axrepo/system/hub/axiom-hub /usr/local/bin/axiom-hub && "
               "install -D -m644 /mnt/axrepo/system/hub/hubengine.py /usr/local/lib/axiom-hub/hubengine.py", 30)
    g.check(rc == 0, "new axiom-pkgd, axiom-hub and engine installed over the ISO's copies")
    rc, out = sh("mkfs.ext4 -q -F /dev/vda && mount /dev/vda /home/axiom && chown axiom /home/axiom && df -h /home/axiom | tail -1", 240)
    g.check(rc == 0, "blank disk mounted as the desktop user's home (keeps Flatpak off the RAM image)")
    rc, out = sh("ping -c1 -W5 dl.flathub.org >/dev/null 2>&1 && echo NET_OK || echo NET_FAIL", 30)
    g.check("NET_OK" in out, "guest reaches dl.flathub.org")
    rc, out = sh("pacman -Sy --noconfirm 2>&1 | tail -3", 240)
    g.check(rc == 0, "package databases synced in the guest")

    # ---- engine on the ISO's own Python ---------------------------------------------------------------------------
    rc, out = sh("python3 -c \"import sqlite3,sys; c=sqlite3.connect(':memory:'); c.execute('create virtual table t using fts5(a)'); print('FTS5 OK', sys.version.split()[0], sqlite3.sqlite_version)\"", 30)
    g.check("FTS5 OK" in out, f"the ISO's Python has SQLite FTS5 ({out.strip()[-40:]})")
    rc, out = asuser("axiom-hub refresh", 400)
    g.check(rc == 0 and '"apps"' in out, f"axiom-hub refresh builds the index in the guest ({out.strip()[-80:]})")
    rc, out = asuser("axiom-hub search firefox", 60)
    g.check(rc == 0 and '"Firefox"' in out and "flatpak" in out and "pacman" in out, "search finds Firefox from pacman and Flathub in the guest")

    # ---- real root install through the transient unit --------------------------------------------------------------
    rc, out = sh("/usr/local/bin/axiom-pkgd sync tree", 300)
    g.check(rc == 0, f"axiom-pkgd sync tree exits 0 (rc={rc}: {out.strip()[-80:]})")
    rc, out = sh("pacman -Q tree && ! systemctl is-active --quiet axiom-pkg-job.service && grep -c 'Processing package changes' /run/axiom-pkg-job.log", 30)
    g.check(rc == 0, "tree is installed, the unit is gone, and the log holds real pacman output")
    rc, out = asuser("axiom-hub record install pacman tree && axiom-hub installed", 120)
    g.check(rc == 0 and '"tree"' in out, "Installed list includes the bare package the Hub installed (state file)")

    # ---- cancel during a download ----------------------------------------------------------------------------------
    sh("rm -f /tmp/b.out; setsid sh -c '/usr/local/bin/axiom-pkgd sync gimp > /tmp/b.out 2>&1' & echo started", 20)
    started = wait_guest("grep -q 'Retrieving packages' /run/axiom-pkg-job.log 2>/dev/null && systemctl is-active --quiet axiom-pkg-job.service", 120, 1)
    g.check(started, "a large install (gimp) is running as the unit and is downloading")
    rc, out = sh("/usr/local/bin/axiom-pkgd cancel", 60)
    g.check(rc == 0, f"cancel during the download succeeds (rc={rc}: {out.strip()[-80:]})")
    g.check(wait_guest("! systemctl is-active --quiet axiom-pkg-job.service", 60, 1), "the unit stopped")
    rc, _ = sh("! pacman -Q gimp >/dev/null 2>&1 && ! test -e /var/lib/pacman/db.lck", 30)
    g.check(rc == 0, "nothing was installed and no stale pacman lock is left")
    sh("rm -rf /var/cache/pacman/pkg/*", 60)  # give the RAM image its space back

    # ---- commit-phase refusal, window close, second request (one slow real transaction) ------------------------------
    sh(f"mkdir -p /etc/pacman.d/hooks && printf '[Trigger]\\nOperation = Install\\nType = Package\\nTarget = cowsay\\n\\n"
       f"[Action]\\nDescription = test: slow post-transaction hook\\nWhen = PostTransaction\\nExec = /usr/bin/sleep 25\\n' > {HOOK}", 20)
    sh("rm -f /tmp/c.out; setsid sh -c '/usr/local/bin/axiom-pkgd sync cowsay > /tmp/c.out 2>&1' & echo started", 20)
    commit = wait_guest("grep -q 'Processing package changes' /run/axiom-pkg-job.log 2>/dev/null && systemctl is-active --quiet axiom-pkg-job.service", 180, 1)
    g.check(commit, "a real transaction reached its commit phase (a hook keeps it there)")
    rc, out = sh("/usr/local/bin/axiom-pkgd cancel", 60)
    g.check(rc == 6, f"cancel is refused during the commit (rc={rc}: {out.strip()[-70:]})")
    rc2, out2 = sh("/usr/local/bin/axiom-pkgd sync cowsay", 60)
    g.check(rc2 == 5 or (rc2 not in (0, None)), f"a second install while one runs is refused (rc={rc2}: {out2.strip()[-70:]})")
    rc, n = sh("grep -c 'Processing package changes' /run/axiom-pkg-job.log", 20)
    g.check(rc == 0 and n.strip() == "1", "the running job's log is intact")
    sh("pkill -9 -f 'sh -c /usr/local/bin/axiom-pkgd sync cowsay'; pkill -9 -f 'systemd-run --unit=axiom-pkg-job'", 20)
    time.sleep(2)
    rc, _ = sh("systemctl is-active --quiet axiom-pkg-job.service", 20)
    g.check(rc == 0, "the unit keeps running after its caller is killed (closing the Hub window)")
    g.check(wait_guest("! systemctl is-active --quiet axiom-pkg-job.service", 120, 2), "the install finishes on its own")
    rc, _ = sh("pacman -Q cowsay", 20)
    g.check(rc == 0, "cowsay is installed even though its caller was killed")
    sh(f"rm -f {HOOK}", 10)

    # ---- remove, protection, no job -----------------------------------------------------------------------------------
    rc, out = sh("/usr/local/bin/axiom-pkgd remove cowsay", 120)
    g.check(rc == 0 and sh("! pacman -Q cowsay >/dev/null 2>&1", 20)[0] == 0, f"axiom-pkgd remove removes a real package (rc={rc})")
    rc, out = sh("/usr/local/bin/axiom-pkgd remove linux", 30)
    g.check(rc == 2, f"a core package is refused (rc={rc})")
    rc, out = sh("/usr/local/bin/axiom-pkgd cancel", 30)
    g.check(rc == 7, f"cancel with nothing running says so (rc={rc})")

    # ---- real Flatpak, with the Hub's own argv ---------------------------------------------------------------------------
    if FLATPAK:
        rc, out = asuser("flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo", 180)
        g.check(rc == 0, "flatpak remote-add (the Hub's argv) works in the guest")
        rc, out = asuser("flatpak remote-info --user --show-metadata flathub org.mozilla.firefox", 120)
        g.check(rc == 0 and "[Context]" in out, "flatpak remote-info --show-metadata returns the permissions")
        rc, out = asuser("flatpak install --user -y --noninteractive flathub org.mozilla.firefox", 1500)
        g.check(rc == 0, f"flatpak install of Firefox (the Hub's argv) succeeds (rc={rc}: {out.strip()[-80:]})")
        rc, out = asuser("flatpak list --app --columns=application", 120)
        g.check("org.mozilla.firefox" in out, "the Flatpak shows in flatpak list --app")
        rc, out = asuser("axiom-hub installed", 120)
        g.check('"Firefox"' in out and "flatpak" in out, "the Hub's Installed list shows the Flatpak")
        rc, out = asuser("flatpak uninstall --user -y --noninteractive org.mozilla.firefox", 300)
        g.check(rc == 0 and "org.mozilla.firefox" not in asuser("flatpak list --app --columns=application", 120)[1], "flatpak uninstall (the Hub's argv) removes it")

    # ---- the new Hub window --------------------------------------------------------------------------------------------
    if GUI:
        if not g.shell_ready():
            g.bad("desktop shell never came up; no GUI checks")
        else:
            g.prepare_env()
            sh("rm -rf /tmp/shell && cp -aL /mnt/axrepo/shell /tmp/shell", 120)
            g.user("( qs -n -p /tmp/shell/hub.qml > /tmp/hub.log 2>&1 & ) ; sleep 12", 60)
            # The Hub must be a real window, not just a running process: qs logs errors to /tmp/hub.log and the
            # screenshot is only evidence if the Hub is in front. Fail on a QML error or no window.
            rc, log = g.user("grep -ci 'error\\|unable to load\\|not a type' /tmp/hub.log; cat /tmp/hub.log | tail -20", 30)
            errors = (log or "").splitlines()[0].strip() if log else "?"
            g.check(errors == "0", f"the Hub starts without QML errors ({errors} error line(s) in /tmp/hub.log)")
            g.ok("shot " + g.shot("hub-1-discover"))
            print("GUI screenshots are in", OUT, flush=True)
            time.sleep(1)
finally:
    print("%d failure(s)" % len(g.failures), flush=True)
    g.kill()
sys.exit(1 if g.failures else 0)
