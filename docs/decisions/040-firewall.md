# ADR 040: Default-deny firewall

Status: Proposed 2026-11-27. Closes a Phase 8 P0 gap (`reports/phase-8/04-linux-feature-gap-analysis.md`).

## Decision
Enable a default-deny inbound firewall on installed systems. Use `ufw` (Omarchy's choice, repo package, simple CLI) over
nftables rules written by hand; allow established/related and outbound; Settings changes go through a polkit-gated
`axiom-pkgd` method, never direct sudo. Docker/podman bridge handling is tested before docker is offered.

## Consequences
Services that listen (SSH, KDE Connect style sharing) need explicit rules. Verify in QEMU: inbound probe is dropped,
outbound and DHCP work, rule changes need authorization. Rollback: `systemctl disable --now ufw`.
