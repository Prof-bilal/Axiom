# ADR 038: Image-based installer with deferred first-boot setup

Status: Proposed 2026-11-27. Amends ADR-021, ADR-026 and ADR-035; builds on ADR-037. Learning notes: `docs/engineering/FAST_INSTALL_EXPLAINED.md`.

## Context
The installer runs `archinstall` online in two pacstrap rounds, so an install downloads and unpacks hundreds of packages on
every machine and the installed system can drift from the live ISO (audit H1). Omarchy installs from a prebuilt image and
defers machine-specific work to the first boot (MIT, snapshot `2ebf597`).

## Decision
1. The ISO build produces one root image from the live package set, with per-machine state removed (machine-id, SSH host
   keys, pacman keyring, journal) and a root-owned manifest `/var/lib/axiom/image/target`.
2. The installer partitions, creates LUKS and the existing btrfs/snapper layout, copies the image, runs `bootctl install` and
   writes fstab. No network is needed.
3. A new root unit `axiom-firstboot` runs a queue of deferred steps (hardware quirks, keyring, user creation, LUKS re-key).
   Queue and manifest are used only if root-owned, not symlinks and not group/world-writable
   (`provision/axiom_image_target.py`); no environment variable moves these paths; a failed step exits 75 and is retried next boot.
4. The image carries a generic initramfs; the tailored one is built on the first kernel update.

## Justification of the new privileged component
The first-boot unit runs fixed, image-shipped steps only; it accepts no user-supplied commands. It replaces the installer's
online root work rather than adding to it.

## Consequences and rollback
Install time becomes disk-bound (to be measured in QEMU, no claim until then). Power loss during LUKS re-key must be tested.
Rollback: keep the archinstall path behind a flag until the image path passes the Phase 6 install test.
