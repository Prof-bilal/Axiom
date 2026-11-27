# How an image-based install works, and how Axiom builds one

Learning document, 2026-11-27. Sources read in the pinned Omarchy snapshot `2ebf597`:
`docs/file-layout.md:63`, `docs/boot.md:69`, `install/helpers/image-target.sh`,
`bin/omarchy-provision-hardware`, `bin/omarchy-provision-owner`. Axiom side:
`installer/axiom_install.py`, `provision/axiom-provision`. Nothing here was run or timed.

## 1. Why a normal install is slow

A package-based install (Axiom's `archinstall` path today) does five slow things on the *target* machine:

| Step | Cost | Why it is slow |
| --- | --- | --- |
| Download | network-bound | hundreds of MB over the internet |
| Verify signatures | CPU | every package is GPG-checked |
| Unpack + write | many small files | ~900 packages, each its own transaction, thousands of file creates |
| Run package hooks | CPU, serial | `ldconfig`, `fc-cache`, icon caches, `mkinitcpio` (compresses an initramfs) |
| Configure | serial | user, services, hardware, bootloader |

Everything is repeated on every machine, although the result is **almost identical every time**.
The first idea: do the identical part once, ship the result.

## 2. The core idea: build once, copy many

An image is the *finished* root filesystem, already unpacked, hooks already run, caches built.
Installing becomes: partition the disk, copy one big sequential stream, make it bootable.
Sequential writes run at disk speed instead of at "thousands of tiny transactions" speed.
This is the same reason a disk clone beats reinstalling Windows.

The hard part is **what must NOT be identical**. Omarchy's design is mostly a catalogue of
those things and where it moves each one:

| Machine-specific thing | Problem if baked into the image | Omarchy's answer |
| --- | --- | --- |
| Hardware quirks (NVIDIA, Framework, touchpad) | the build host's hardware is not the target's | queue the steps at build time, run them on first boot (`deferred-steps`) |
| pacman master key | every machine flashed from the image would share one key: a security hole | image carries none; a request file makes the key on first boot |
| User account, password, language | unknown until the buyer sets up the machine | `provisioning/pending` marker; first boot asks, creates the user |
| Disk encryption key | the install-time key was a throwaway | re-key LUKS to the user's password at first boot |
| Initramfs | built for the build host's hardware (autodetect) | ship a generic one (no autodetect); the first kernel update builds the tailored one |
| Machine id, SSH host keys, fs UUIDs | duplicates across machines | generated at first boot / install |

**Rule to remember:** an image install is only as safe as its list of "things that must be
regenerated per machine". Missing one (a shared key, a shared machine-id) is a bug that
appears only at scale.

## 3. How Omarchy's first-boot queue works (and why it is built so carefully)

Files: `install/helpers/image-target.sh`, `bin/omarchy-provision-hardware`.

1. **Build time.** The builder writes a *manifest*, `/var/lib/omarchy/image/target`
   (`format=1`, `platform=x86`). While it exists, the normal hardware setup does not run;
   each step is appended to `deferred-steps` instead, and a systemd unit is armed.
2. **First boot, before login.** The unit runs `omarchy-provision-hardware`. It takes a lock,
   renames the manifest to `target.booted` (so this runs once), then runs the queued steps in order.
3. **Crash safety.** A step that succeeds is removed from the queue. A failure stops the run
   with exit code 75, and the next boot resumes at that step. Power loss mid-way is therefore harmless.
4. **One initramfs rebuild at the end**, only if a step changed its inputs. The script hashes the
   inputs (`cksum` of mkinitcpio and modprobe configs, kernel command line) before and after,
   so it rebuilds once instead of after every step.
5. **Offline.** The image already carries the sync databases and the packages its steps need.

### The security detail worth studying: `omarchy_image_trusted`

The queue is a list of commands that root will run. If an attacker could edit that file,
they would get root. So the code refuses to use state unless it is:

- **owned by the running user** (root), so nobody else wrote it,
- **not a symlink**, so it cannot point to attacker-controlled data,
- **not group- or world-writable** (`mode & 022 == 0`), so nobody else can change it later.

It also ignores environment variables for root: only a non-root *test* may move the paths.
Otherwise `OMARCHY_IMAGE_ROOT=/tmp/evil` would redirect root's behaviour. This is the same class
of rule as Axiom's `AGENTS.md`: "Deny missing/invalid authority."

## 4. Deferred user creation

`omarchy-provision-owner` (tty1, before the greeter) runs when `provisioning/pending` exists:
ask language, keyboard, account; create the user; re-key LUKS from the throwaway install
passphrase to the user's own; hand off to the login screen. Why: one image can be written to
many machines (or sold pre-installed, hence the OEM branding hooks) before anyone knows who owns it.
It also shortens the *install*, because the questions that need a human move out of the install.

## 5. Where "5 seconds" could come from

Speed is limited by (a) bytes written and (b) disk speed. A compressed image of ~2 GB on a fast NVMe
over USB 3 can write in tens of seconds; a few seconds needs the *timed step* to be only part of the
work (for example, only the copy, with first-boot setup excluded). I could not read the X post, so I
cannot say what it timed. Treat any number as unverified until measured end to end: power on the
installer to first usable login.

## 6. How Axiom implements this

Today (`installer/axiom_install.py`): `archinstall`, `offline: False`, two pacstrap rounds.
`axiom-provision` exists but serves a different job: it installs Hub items and *needs the network*
(exit 75 means "offline, retry"). So Axiom has the first-boot hook but not the deferred-hardware queue.

### Design

1. **Build the image** in the ISO build: take the package set, install into a directory, run hooks,
   remove per-machine state (machine-id, SSH host keys, pacman gnupg, journal), write the manifest,
   pack as squashfs or btrfs send stream. Axiom's live ISO already contains such a squashfs, so
   step zero is checking it is clean enough to reuse.
2. **Installer** = partition, LUKS, btrfs subvolumes (Axiom's snapper layout so ADR-033/036
   rollback still works), copy the image, `bootctl install`, write fstab with the new UUIDs.
3. **First boot unit** `axiom-firstboot`: port the image-target contract (manifest, queue, lock,
   75-on-retry, trust checks), then create the user and re-key LUKS.
4. **Generic initramfs** in the image; build the tailored one on the first kernel update.
5. **Measure** in QEMU with retained logs: total time, bytes written, time per stage.

### Risks specific to Axiom

- The privilege boundary: Axiom's installer privilege model is ADR-026/035. A first-boot root
  queue is a new privileged component and needs its own ADR (AGENTS.md: "every new privileged
  component requires justification").
- LUKS re-keying is destructive if interrupted; Omarchy keeps a state file (`luks-rekey.state`) for
  resumability. Test power loss in QEMU before trusting it.
- Secure Boot and TPM are out of scope for v1; do not claim them.

## 7. Suggested learning path

1. Read `image-target.sh` top comment, then `omarchy_image_trusted`.
2. Run the prototype test in `tests/test_image_target.py` (it fails until the trust check is written).
3. Then read `omarchy-provision-hardware` from "remaining=()" to the end and sketch the Axiom queue loop.
