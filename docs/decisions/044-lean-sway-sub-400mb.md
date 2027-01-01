# ADR-044: Round 3 lean Sway default, swaybar, on-demand polkit agent, zram, THP=never, iwd + networkd

**Status:** Accepted (implemented and benchmarked in QEMU; the 400 MiB `free -m used` target was not reached on the installed image)
**Date:** 2026-12-31

## Context

ADR-043 (Round 2) brought the live ISO to about 570 MiB `free -m used` (classic free formula about 302 MiB, total PSS about 364 MiB). Hyprland was about 60% of the remaining process memory. Round 3 research measured an installed Sway experiment (E1: Sway + waybar + `transparent_hugepage=never`) at 436.2 MiB `free -m used`, 188.4 MiB by the classic formula, and 156.2 MiB total PSS, and estimated that Sway plus smaller trims could land near 380 to 395 MiB. The target for this round was 300 to 400 MiB.

## Decision

1. **Sway is the default compositor.** `/etc/axiom/compositor` is `sway`, with `/etc/axiom/sway/config`. Hyprland is removed from the default package list; its small config stays for optional installs. labwc remains the fallback. Xwayland stays opt-in (`AXIOM_XWAYLAND=1`).
2. **swaybar replaces waybar.** `/usr/local/bin/axiom-status` feeds swaybar. It refreshes on SIGUSR1 and otherwise at most every 60 s, and reports `VOL --` while PipeWire is parked, so it does not wake audio.
3. **No GTK3 at idle: on-demand polkit agent.** `/usr/local/bin/pkexec` sits before `/usr/bin/pkexec` in PATH. In a Wayland session it starts `polkit-gnome-authentication-agent-1` only for the duration of a `pkexec` call and stops it afterwards. `AXIOM_POLKIT_RESIDENT=1` or `~/.config/axiom/polkit-resident` keeps the agent resident.
   - Review fix: the first version looked for the agent with `pgrep -x polkit-gnome-authentication-agent-1`. Process names are cut to 15 characters (`polkit-gnome-au`), so that check never matched. The wrapper now matches the agent's full command line, calls every helper by absolute path with a fixed `PATH` and `IFS`, drops `LD_*`, execs `/usr/bin/pkexec` with the original arguments, and only stops an agent that it started itself.
   - Trade-off: shadowing `pkexec` is PATH-dependent. Programs that call `/usr/bin/pkexec` by absolute path, and polkit requests that do not go through `pkexec` (for example some GUI apps using the polkit library directly), do not start the agent. Those prompts fall back to `pkexec`'s text agent when a terminal is attached, or fail. Users who need a resident GUI agent can opt in as above. A separate `axiom-pkexec` helper was considered and rejected because Axiom's own apps and third-party launchers call `pkexec` by name.
4. **Transparent huge pages off.** `transparent_hugepage=never` is on all live boot entries and is applied to installed systems by the installer.
5. **zram swap.** `zram-generator` creates zstd zram sized `min(ram / 2, 4096 MiB)`, priority 100, with `vm.swappiness=180`.
6. **Trimmed services.** `systemd-homed`, `systemd-userdbd`, `systemd-nsresourced`, `systemd-coredump.socket`, `ModemManager`, and `systemd-networkd-wait-online` are masked; `power-profiles-daemon` is removed; core dumps are disabled in `coredump.conf.d`.
7. **Networking: iwd + systemd-networkd + systemd-resolved** replace NetworkManager and wpa_supplicant.

## Wi-Fi usage

NetworkManager and `nmcli` are no longer installed. Use iwd:

- `axiom-wifi` shows the Wi-Fi device status, scans, and lists networks.
- `axiom-wifi connect <SSID>` connects (asks for the passphrase).
- `axiom-wifi interactive` opens `iwctl`.
- Directly: `iwctl station wlan0 scan`, `iwctl station wlan0 get-networks`, `iwctl station wlan0 connect <SSID>`.

On live and installed systems, systemd-resolved uses the DNS stub and disables
LLMNR globally. This avoids broadcasting unresolved single-label names over
LLMNR or accepting local replies on port 5355. Keep mDNS enabled for local
discovery on Ethernet and Wi-Fi. Names queried over mDNS remain visible on
the local link. Check `resolvectl status`, DNS resolution and both TCP and UDP
sockets after boot.

iwd stores known networks and reconnects automatically. systemd-networkd does DHCP and addressing (`/etc/iwd/main.conf` leaves network configuration to networkd). The Settings network page hints point to these commands.

## Measured results (QEMU, TCG, 4 GB RAM, 2 vCPU, 1920x1080, 150 s settle, 60 s measure)

All values MiB.

| Build | free -m used | free formula (total - free - buffers - cache) | Total PSS |
|---|---|---|---|
| Round 2 C-deep (live ISO, Hyprland) | 567.4 | 301.8 | 363.7 |
| Round 3 E1 (installed, Sway + waybar, THP=never) | 436.2 | 188.4 | 156.2 |
| Round 3 F1 (installed, this branch) | 471 | 160.33 | 95.87 |
| Round 3 F2 (installed, this branch) | 461 | 150.51 | 95.88 |
| Round 3 F1 earlier attempt (installed, idle only) | 479 | 164.07 | 96.31 |
| Round 3 F_ISO (live ISO, this branch) | 508 | 157.45 | 99.13 |

Installed `free -m used` is about 461 to 479 MiB, above the 400 MiB target, and higher than E1's 436.2 MiB, even though total PSS fell from 156.2 to about 95.9 MiB and the classic formula fell from 188.4 to about 150 to 164 MiB. `free -m used` is roughly total minus MemAvailable, so it also counts kernel memory that is not reclaimable and not in process PSS. Why it rose while process memory fell was not diagnosed in this round.

F1/F2 details: boot to desktop 77.0 s; idle CPU 0.48% / 0.53%; 14 running system services and 1 user service; THP `always madvise [never]`; zram0 zstd 1.9G active as swap (priority 100, 20K total at idle); swappiness 180; no GTK3 process resident; PipeWire parked; polkit-gnome not running at idle. Largest PSS: sway about 12.9, the measurement python3 about 10.5, swaybar about 7.3, systemd about 6.7, systemd-udevd about 6.0, polkitd about 4.8.

Functional checks (F1 and F2): sway, swaybar, mako, swayidle and axiom-status running; fuzzel launched (RC=124, still running at the 2 s timeout); notify-send delivered through mako; grim wrote a 1920x1080 PNG; `wpctl` activated PipeWire on demand; systemd-networkd, systemd-resolved and iwd active, wired enp0s1 UP with 10.0.2.15/24 and DNS via 10.0.2.3; zram active; THP never; systemd-homed, systemd-userdbd, systemd-nsresourced, systemd-coredump.socket and ModemManager inactive/masked; power-profiles-daemon and NetworkManager not installed.

The on-demand polkit check on F1 and F2 reported `LEAKED` after `pkexec --version`, but that check ran `pgrep -f` as the axiom user with the agent's name in its own shell command line, so it matched itself. F_ISO ran after the check was changed to match only a command line starting with the agent's path, and reported `AGENT_SEEN_DURING` while `pkexec` ran and `CLEAN_AFTER` / `CLEAN_AFTER_EXIT` afterwards. So on the live ISO the agent starts on demand and is stopped after the call. Whether it registers in time to show the GUI prompt was not tested, because `pkexec --version` needs no authentication. The ISO was built before the wrapper review fix, so the measured wrapper is the original one; the later source hardening (`exec /usr/bin/pkexec`, drop `LD_*`, stop only the agent this call started) is not yet in an ISO.

## Consequences

- Process memory is well below earlier rounds, but the headline `free -m used` figure is not under 400 MiB on the installed image.
- Wi-Fi is managed from the terminal (`axiom-wifi` / `iwctl`) instead of NetworkManager.
- GUI polkit prompts depend on the `pkexec` wrapper or the resident opt-in.

## Installed acceptance amendment

The session now starts the existing unprivileged polkit agent by default. Direct
clients could fail without a prompt when the wrapper had not started an agent.
Authorization still belongs to polkit. Setting `AXIOM_POLKIT_RESIDENT=0` with
no resident marker restores the previous on-demand behavior. Earlier idle
measurements predate this change and need repeating. The power menu launches
swaylock directly because an acknowledged logind request could leave Sway
unlocked. New accounts omit permanent input and tty memberships and own their
private configuration directory so applications can create profiles.
