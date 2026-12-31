# Axiom v1 plan: reuse Omarchy to finish a complete distro

Date: 2026-11-27. Status: **D1 (harvest) accepted 2026-11-27; recorded as [ADR-037](../decisions/037-selective-omarchy-reuse.md). D3 default (keep Axiom shell) stands unless you object.**
Compared: Axiom `main` against `Prof-bilal/Axiom-omarchy` (HEAD `2ebf597`, version
`4.0.0.alpha`, upstream `omacom/omarchy`, MIT, copyright DHH).

Evidence labels: *Verified* = read in the repo this session. *Inferred* = from names
and file counts, not read in depth. Nothing here was built or booted.

## 1. What each project actually is

| | Omarchy | Axiom today |
| --- | --- | --- |
| Shape | ~660 `omarchy-*` CLI scripts + config + Quickshell (QML) shell on Hyprland, Arch packages, ~246 packages | Own installer, own QML shell and apps (Files, Settings, Hub, Software), `axiom-pkgd` root helper, archiso build, QEMU evidence per phase |
| Strength | Mature daily-driver: themes, hardware quirks, migrations, updates, dev tooling, apps | Typed/attributed system changes, installer, rollback design, Hub catalog (93 icons, 81 items) |
| Weakness | Opinionated DHH setup; ISO builder lives in a separate repo (not in this one) | Phase 8 to 13 daily-driver gaps; installed system diverges from live ISO; audit findings H1 to H6 |

Verified conflict: [ADR-001](../decisions/001-remove-omarchy.md) (2026-10-29) removed
Omarchy as the product foundation, and `AGENTS.md` forbids replacing core tech without
an ADR. Reuse is allowed by the MIT license (keep the copyright notice in
`THIRD_PARTY_NOTICES.md`), but it must be recorded.

## 2. Decisions needed from you (these change the whole plan)

- **D1. Reuse model.** Recommended: **harvest, not fork.** Axiom keeps its identity,
  installer, `axiom-pkgd` and apps. We copy or adapt Omarchy's *proven parts* (hardware
  quirks, package lists, migrations, theming pipeline, icon/webapp tooling, update
  hooks) into Axiom paths, renamed `axiom-*`, with attribution. Alternative: rebase the
  whole product on Omarchy (fastest, but contradicts ADR-001 and makes Axiom "Omarchy
  with a theme", which is exactly what ADR-001 rejected).
- **D2. Supersede ADR-001 with a new ADR-037** ("selective reuse of Omarchy
  components") rather than silently editing it. Needed for the rule in `AGENTS.md`.
- **D3. Shell.** Omarchy's shell is Quickshell/QML; Axiom's is also QML. Recommended:
  keep Axiom's shell, port only missing *plugins* (clipboard, reminders, emoji,
  OSD, polkit, lock) where Axiom lacks them.

## 3. Gap matrix

### 3a. Omarchy has it, Axiom does not (adopt or adapt)

| Area | Omarchy source | Axiom state | Action |
| --- | --- | --- | --- |
| Hardware quirks (Framework, ASUS, Dell, Apple, Lenovo, NVIDIA, Intel, touchpad haptics, clamshell) | `install/config/hardware/*`, `bin/omarchy-hw-*` (46 scripts) | Phase 10 not started | **Adopt first**: biggest "works on real laptops" win for the least code |
| Printing (CUPS, cups-pk-helper, system-config-printer) | package list | missing (audit §4) | Adopt packages and service enablement |
| Removable media (udiskie, gvfs-mtp/smb/nfs, exfat, disk util) | package list | missing | Adopt |
| Idle/lock/suspend/hibernate, screensaver | `shell/plugins/lock`, `hibernation`, `toggle`/idle scripts | missing (no idle lock) | Adopt lock plugin + idle config |
| Clipboard history, emoji picker, reminders, notices | shell plugins + `wl-clipboard` | missing | Adopt plugins |
| Screenshots/recording/OCR/color picker | grim, slurp, gpu-screen-recorder, hyprpicker, tesseract | Axiom Capture exists but base packages miss `grim`/`wl-clipboard` (H1) | Fix H1, add picker + OCR |
| Input methods / i18n / regions / fonts | `fcitx5*`, `default/i18n`, `regions`, noto/cjk/emoji | missing | Adopt fcitx5 set + fonts |
| Firewall + hardening | `install/config/firewall.sh`, ufw, lockout, ssh defaults | missing | Adopt ufw default-deny; Axiom must still authorize via polkit |
| Snapshots | `snapper.sh`, limine-snapper flow | Axiom has own `axiom-pkg-rollback` | Compare, keep Axiom's if it passes the kernel-bump test (H5) |
| Update orchestration + migrations (351 migration scripts) | `omarchy-update`, `migrations/*.sh`, `docs/update-process.md` | `axiom-pkg-update` has no per-user migration model | Adopt the migration *pattern* (per-user markers in `~/.local/state`) |
| Theme pipeline (colors.toml generates every app's theme, 23 themes) | `themes/`, `omarchy-theme-*` | Axiom has look tokens, one theme | Adopt generator; port 5 to 8 themes |
| Browser/web apps | `omarchy-webapp-install`, 20 `.desktop` web apps, chromium policy | none | Adopt (see §4) |
| Dev environments | `omarchy-install-dev-env`, mise, docker, lazygit, nvim | Phase 9 not started | Adopt mise + docker + editors installers into Hub |
| Gaming | steam/heroic/lutris/retroarch installers | Hub has some | Adopt installers |
| Services | tailscale, 1password, dropbox, signal, nordvpn | not in Axiom | Optional Hub items |
| Plymouth/boot, limine, kmscon | `default/plymouth`, `omarchy-refresh-limine` | Axiom has own boot UI (ADR-025) | Keep Axiom's; borrow only quirks |
| Manual / docs (41 chapters) | `manual/` | docs are dev-facing only | Write user manual from it |
| Test practice | `docs/testing.md`, `oligarchy-tests` | 106 unit tests, CI runs none (H6) | Fix CI first |

### 3b. Axiom has it, Omarchy does not (keep, this is the product)

`axiom-pkgd` narrow polkit-gated root helper, typed/attributed actions, graphical
installer with disk encryption path, greeter, Hub store with verified catalog and
per-item docs, QEMU phase evidence, AppImage/deb-via-distrobox, Flatpak in Software
Center, AI-boundary design, landing page.

### 3c. Both have, Axiom behind (fix, do not import)

Installed-vs-live parity (H1), polkit rules matching only user `axiom` (H2),
signature trust root not shipped (H3), `pacman -Sy` partial upgrade (H4),
rollback ignores `/boot` (H5, ADR-036 claims a fix: re-verify in QEMU), CI runs no
tests (H6). Per the Stage 1 to 4 commits several of these have landed; **re-verify each
on an installed QEMU disk before calling it closed**.

## 4. Icons and "download" (your question)

Two separate things:

1. **App icons in the Hub.** Axiom ships 93 PNGs in `apps/hub/icons` and a
   `catalog/developer-hub.json`. Omarchy resolves icons through the hicolor theme
   (`~/.local/share/icons/hicolor/256x256/apps`), `gtk-update-icon-cache`, and an
   icon-set switcher (`omarchy-icons-*`: install from git, list, set, preview).
   *Plan:* make the Hub resolve icons from hicolor first, bundled PNG second, a generic
   glyph last; add a build-time check that every catalog item has an icon.
2. **Downloading icons/assets at runtime.** `omarchy-webapp-install` fetches a site's
   apple-touch-icon, falls back to `/favicon.ico`, then Google's favicon service, with
   `curl --max-time` limits and http(s)-only URL validation. *Plan:* reuse that logic
   for Axiom "Install as app" web apps, **but** drop the Google fallback by default
   (it leaks which sites the user installs; Axiom's privacy rule), cap size and type
   (PNG/SVG only, no executable content), store under `~/.local/share/icons`.
3. **Download progress/status icons** in the Hub Installing page: Axiom already has
   `InstallingPage.qml`; add states (queued, downloading, verifying, installing,
   done, failed) with real `axiom-pkgd` events, not timers.

## 5. Implementation plan

Order is chosen so each stage ends in a bootable, tested ISO. Every stage gate is
"fresh QEMU install, reboot, checklist item passes, evidence retained", per `AGENTS.md`.

**Stage 0: decisions and hygiene (1 to 2 days)**
- Answer D1 to D3; write ADR-037; add Omarchy MIT notice to `THIRD_PARTY_NOTICES.md`.
- Clear the 56 GB `iso/out-phase3-fix/evidence`; make CI run the 106 tests (H6).
- Pin the Omarchy snapshot used (commit `2ebf597`) in `docs/engineering/`.

**Stage 1: installed system = live system (H1 to H5 re-verify, 3 to 5 days)**
- Add missing base packages to `installer/axiom_install.py`; `xdg-desktop-portal-hyprland`.
- Install QEMU, run polkit/pkgd/rollback/kernel-bump checks on the *installed* disk.

**Stage 2: daily-driver packages and services (Phase 8, 1 to 2 weeks)**
- Port from Omarchy: CUPS, udiskie/gvfs, fcitx5 + fonts, ufw, idle/lock, clipboard,
  emoji, screenshots, color picker, OCR, keyring.
- Each gets a QEMU checklist test (print to PDF, mount USB image, lock after idle,
  firewall status, clipboard paste).

**Stage 3: hardware (Phase 10, 1 to 2 weeks plus real devices)**
- Port `omarchy-hw-*` quirks as `axiom-hw-*` detected by DMI at first boot, behind
  `axiom-provision`; NVIDIA/Intel/AMD driver selection; suspend/hibernate; HiDPI;
  multi-monitor. QEMU cannot prove real hardware: **test on at least one Intel, one AMD
  and one NVIDIA machine** and record results.

**Stage 4: look and identity (UI-M4 to UI-M6, 1 to 2 weeks)**
- Port the theme generator and 5 to 8 themes; icon set switcher; Hub icon resolution
  and download-state icons (§4); web app installer; Plymouth and greeter polish.

**Stage 5: developer edition and Hub breadth (Phase 9, 1 week)**
- mise, docker/podman, nvim/VS Code/Zed installers, git/lazygit, gaming installers as
  Hub items, each with an install verification that actually installs (fixes the
  "Install verified: 81" overclaim).

**Stage 6: updates, migrations, release (Phase 13, 2 weeks)**
- Per-user migration runner, update notifier, signed repo and channels (H3), recovery
  media, user manual adapted from Omarchy's 41 chapters, release checklist.

Rough total: **8 to 12 weeks** of focused work, dominated by hardware testing. That
estimate is mine, not measured.

## 6. Risks

- **Identity.** Too much harvest turns Axiom into Omarchy-with-a-skin. Mitigation: only
  system plumbing is copied; shell, apps, installer, security model stay Axiom's.
- **Trust boundary.** Omarchy scripts assume passwordless sudo and run user-level
  changes freely. Axiom rules forbid that: every ported privileged action must go through
  `axiom-pkgd`/polkit with narrow authorization. Do not copy `docs/passwordless-sudo.md`
  behaviour.
- **AUR dependence.** Omarchy's list has many AUR-only packages (omacut, folio, signed,
  owe...). Axiom must not depend on them for the base; ship only repo packages or
  vendored, signed builds.
- **Upstream drift.** Omarchy is alpha (4.0.0.alpha) and fast-moving; copy by snapshot,
  do not track it.
- **Unverified:** nothing in this plan has been run; ISO size will grow versus the
  audit's slimming goal (reports 03 vs 04).

## 7. Next action

Stage 0 is done except clearing the 56 GB evidence directory and making CI run the tests. Stage 1 is next.

## 8. Fast install: how Omarchy does it and the Axiom version

Source read: `docs/file-layout.md:63`, `docs/boot.md:69`, `bin/omarchy-provision-owner`,
`bin/omarchy-provision-hardware`, `install/helpers/image-target.sh` (all in the pinned snapshot).
The "5 second" figure is **unverified**; Omarchy's own site says 35 seconds at best.

Mechanism (verified in those files):
1. **Prebuilt root image.** The image is built once, elsewhere, with every package and the sync
   databases already inside. The installer lays it onto the disk instead of running pacstrap.
2. **Generic initramfs** built without autodetect and shipped in the image; no mkinitcpio run at install.
3. **Deferred hardware setup.** The build writes `/var/lib/omarchy/image/target`; hardware steps are
   queued in `deferred-steps` and run offline on the machine's first boot
   (`omarchy-provision-hardware.service`), before the login screen.
4. **Deferred user creation.** The install leaves `/var/lib/omarchy/provisioning/pending`; first boot
   asks for language, keyboard and account, creates the user and re-keys LUKS from a throwaway
   install key to the user's password (`omarchy-provision-owner`).
5. **Offline.** No network is needed at any step.

Axiom today: `archinstall` with `offline: False`, two pacstrap rounds, downloads packages.

Axiom plan (Stage 1.5, after Stage 1 verification):
- Build one root image from the live ISO's package set (Axiom already has the squashfs).
- Installer = partition, LUKS, btrfs subvolumes, write image, `bootctl install`, done.
- Move user creation, LUKS re-key and hardware quirks into first-boot units. Axiom already has
  `axiom-provision`; extend it, port the `image-target` queue contract with the same fixed-path,
  root-only trust checks.
- Use Axiom's own snapper layout so rollback (ADR-033, ADR-036) still applies.
- Gate: measure install time in QEMU before and after, retain the logs, then (and only then) claim a number.
- Needs its own ADR (installer privilege path, ADR-026 and ADR-035 are affected).
