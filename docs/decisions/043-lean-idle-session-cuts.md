# ADR-043: Round 2 idle session cuts (single D-Bus, opt-in a11y, on-demand GVfs/portals/PipeWire)

**Status:** Accepted (benchmarked in QEMU alongside ADR-042)
**Date:** 2026-12-31

## Context

ADR-042 replaced the always-running Quickshell desktop shell with `waybar`, `fuzzel`, `mako`, and `swaybg`, cutting live ISO idle RAM from 961 MiB to 606 MiB (`free -m used`) and Total PSS from 746.9 MiB to 399.5 MiB.

Profiling the idle process tree of ADR-042 revealed ~15 background processes still running at idle that nothing on a quiet desktop uses:
1. A duplicate D-Bus session bus (`dbus-run-session` + `dbus-daemon`) running alongside `systemd --user`'s `dbus-broker`.
2. Three accessibility bus processes (`at-spi-bus-launcher`, its private `dbus-daemon`, `at-spi2-registryd`) woken by GTK3.
3. `gvfsd` and `gvfsd-fuse` (~5.5 MiB PSS) woken by GTK3/GLib in `waybar` and `polkit-gnome`.
4. Four portal processes (`xdg-desktop-portal`, `xdg-desktop-portal-gtk`, `xdg-permission-store`, `xdg-document-portal`, ~17 MiB PSS) woken at startup by `waybar::Portal` and GTK3's settings portal check.
5. `pipewire` and `wireplumber` (~11.8 MiB PSS) woken at startup by `waybar`'s built-in `wireplumber` module.
6. `ModemManager.service` (6.6 MiB PSS), inherited from stock archiso for cellular WWAN modems.
7. Two idle `sh -c` wrapper shells spawned by `hyprland.lua` around `axiom-shell` and `hypridle`.

## Alternatives Evaluated

- **Status bar replacement (`yambar`, `sfwbar`, `sandbar`, `ironbar`, `nwg-panel`):**
  `iso/phase3/pacman.conf` installs only from official Arch `[core]` and `[extra]`. `yambar`, `sfwbar`, and `sandbar` are not packaged in official Arch repos. The only other Wayland bars in `[extra]` are `ironbar` (GTK4/Rust) and `nwg-panel` (Python/GTK3), both heavier than C++ GTK3 `waybar`. We therefore keep `waybar`, drop its `wireplumber` and `tray` modules, and replace volume with a non-waking `custom/volume` script.
- **Polkit agent replacement (`hyprpolkitagent`, `lxqt-policykit`, `mate-polkit`, `polkit-kde-agent`):**
  All official Arch alternatives pull Qt6/QML/KDE or the same GTK3 stack as `polkit-gnome`. Because `polkitd` does not D-Bus-activate agents on demand, `polkit-gnome-authentication-agent-1` stays running (sharing GTK3/GLib pages with `waybar`) and is isolated from the session D-Bus/GVfs/portal triggers while talking to `polkitd` over the system bus.

## Decision

1. **Single D-Bus session bus:** `axiom-session` reuses `systemd --user`'s `$XDG_RUNTIME_DIR/bus` (`dbus-broker`) directly and only falls back to `dbus-run-session` if no user bus socket exists.
2. **Opt-in accessibility bus:** `axiom-session` exports `NO_AT_BRIDGE=1` and `GTK_A11Y=none` unless `AXIOM_A11Y=1` or `~/.config/axiom/a11y` is present.
3. **On-demand GVfs and XDG desktop portals:** `axiom-shell` launches the two idle GTK3 daemons (`waybar` and `polkit-gnome`) with `GIO_USE_VFS=local GTK_USE_PORTAL=0 DBUS_SESSION_BUS_ADDRESS=unix:path=/dev/null`. The user session itself (`Hyprland`, `mako`, `fuzzel`, terminals, browsers, file managers) keeps the real `DBUS_SESSION_BUS_ADDRESS` and default GVfs, so notifications, file managers, Trash, MTP, file pickers, and portal screenshots activate on demand.
4. **Socket-activated PipeWire & WirePlumber:** Ship `/etc/systemd/user-preset/50-axiom-lean.preset` disabling `pipewire.service`/`pipewire-pulse.service` while enabling `pipewire.socket`, `pipewire-pulse.socket`, and `wireplumber.service`. Replace `waybar`'s `wireplumber` module with `custom/volume` calling `/usr/local/bin/axiom-volume` (60 s interval + `SIGRTMIN+8` on click/scroll/media keys), which reports `VOL --` without touching PipeWire's socket when PipeWire is parked.
5. **Disable `ModemManager` autostart** on the live ISO (users with cellular modems can run `systemctl enable --now ModemManager`).
6. **Eliminate idle `sh -c` wrappers** in `hyprland.lua` with `exec`, and fix `axiom-session`'s readiness check to detect `waybar` as well as `quickshell`.

## Consequences

- Every cut is reversible without reinstalling packages: audio starts automatically on first playback or volume key; portals and GVfs start automatically when an app requests them; accessibility is one env var or file away (`AXIOM_A11Y=1`).
- System tray icons are not shown in the default lean bar; users who want a tray can add `"tray"` back to `waybar/config.jsonc`.
- Hyprland remains the single largest idle process (~218 MiB PSS under QEMU software rendering); moving below ~200 MiB total PSS would require a lighter compositor such as Sway.
