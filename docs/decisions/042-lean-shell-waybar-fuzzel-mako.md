# ADR-042: Replace Always-Running Quickshell Desktop Shell with Waybar, Fuzzel, Mako, and Swaybg

- **Status:** Accepted
- **Date:** 2026-12-30
- **Amends:** ADR-029 (Hyprland Glass Desktop), ADR-031 (Hyprland Default Session), phase3-shell-architecture

## Context

Axiom targets programmers, server operators, and security work on modest hardware (including 8 GB laptops). Reverse-engineering Omarchy v4.0.0.alpha and auditing Axiom's current stack showed where desktop idle RAM and CPU wakeups actually come from:

- **Omarchy v4 full desktop [Measured, DHH Tiny PR]:** ~2,500–3,000 MB PSS idle (~2.55 GB in v4.5), driven by its monolithic 22-plugin Quickshell process (688 MB PSS), background autostarts (~700 MB, including ~380 MB for `omarchy-browser-prewarm.service`), compositor/shell GPU buffers (~400 MB), Hyprland (206 MB), and Xwayland (83 MB).
- **Axiom's prior Quickshell shell [Measured in QEMU]:** 389 MB PSS with Hyprland shadows, 16 px rounding, and macOS-style animations enabled.
- **Compositor GPU cost [Measured ref., Eco Mode Manager on AMD Ryzen iGPU]:** multi-pass blur, transparency, and animations raise laptop power draw from ~5–7 W to ~11–16 W.

## Decision

Adopt **Track A (native lean Wayland shell)** for the always-running desktop session while keeping on-demand QML apps (`axiom-app`: Developer Hub, Installer, Settings, Files) and the graphical greeter intact:

1. **Always-running desktop shell (`/usr/local/bin/axiom-shell`):**
   - **Bar:** `waybar` (`/etc/axiom/waybar/config.jsonc`, `style.css`) using event-driven modules (Hyprland workspaces, PipeWire `wireplumber`, Netlink `network`, `tray`) and 60-second clock/battery intervals — zero fast polling loops.
   - **Launcher:** `fuzzel` (`/etc/axiom/fuzzel/fuzzel.ini`), 0 MB idle until invoked on `Super+D` / `Super+Space`.
   - **Notifications:** `mako` (`/etc/axiom/mako/config`), ~3–6 MB idle [Est.].
   - **Background:** `swaybg -c "#111518"` (solid dark background, ~3–5 MB [Est.] vs Qt6 wallpaper buffer; lighter than `hyprpaper` and works identically under both Hyprland and labwc).
   - **Screen lock:** `swaylock` via `hypridle` (`/etc/axiom/hypridle.conf`), 0 MB idle until locked, compatible with both Hyprland and labwc via `ext-session-lock-v1`.
   - **Power menu:** `axiom-power-menu` (`fuzzel --dmenu`), 0 MB idle.
   - **Polkit agent:** `polkit-gnome-authentication-agent-1` started by `axiom-shell`.
2. **Lean Hyprland config (`/etc/axiom/hypr/hyprland.lua`):**
   - `animations:enabled = false`, `decoration:blur:enabled = false`, `decoration:shadow:enabled = false`, `decoration:rounding = 0`, `misc:vfr = true`, `misc:vrr = 0`.
   - `cursor:sync_gsettings_theme = false` (harvested from Omarchy to prevent D-Bus-activating `gvfsd`, `gvfsd-fuse`, and `dconf-service` at login).
   - `xwayland:enabled = false` by default (~83 MB PSS saved [Measured]); opt in by setting `AXIOM_XWAYLAND=1`.
3. **Services & opt-in daemons:**
   - **No browser prewarm.**
   - **Socket activation:** `cups.socket` enabled by default (0 MB idle); `docker.socket` used instead of `docker.service` when Docker is installed.
   - **Opt-in only:** `avahi-daemon`, `fcitx5`, and `udiskie` (automount gated on `AXIOM_AUTOMOUNT=1` or `~/.config/axiom/automount`).
   - **On-demand package helper:** `axiom-pkgd` remains a `pkexec` shell script (0 MB idle).
4. **Fallback compositor (`labwc`):**
   - `/etc/axiom/labwc/autostart` and `rc.xml` use the exact same `axiom-shell`, `fuzzel`, `mako`, `swaylock`, `axiom-power-menu`, `wpctl`, and `brightnessctl` stack, with `cornerRadius=0` and `dropShadows=no`.

## Expected Impact (Estimates)

- **Idle RAM (PSS):** ~420–580 MB [Est.] vs ~2,550 MB on Omarchy v4 full (-77% to -83% [Est.]).
- **Idle CPU wakeups:** -65% to -80% [Est.] by removing 60+ QML timers and resident watchers.
- **AMD Ryzen iGPU power:** ~50% lower (~5–7 W vs ~11–16 W [Measured ref.]) with blur/shadows/animations disabled.
- **On-demand QML apps:** `quickshell` remains installed for `axiom-app` (Hub, Installer, Settings, Files) and `greeter`, consuming **0 MB at desktop idle** because none of them run at login.

## Consequences

- **Positive:** Leaves ~7.4 GB free on an 8 GB laptop for coding agents, containers, and the planned local AI PC; instant keyboard-first UX; zero Qt6/QML background memory leaks.
- **Trade-off:** No animated dock, glass/blur effects, or QML desktop overlays by default. Real bare-metal verification (`smem`, `powertop`, `perf`, `hyprctl`) is required on target hardware to replace estimates with measured numbers.
