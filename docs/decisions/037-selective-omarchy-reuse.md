# ADR 037: Selective reuse of Omarchy components

Status: Accepted 2026-11-27 (owner chose "harvest parts"). Amends [ADR-001](001-remove-omarchy.md); does not reverse it.

## Context
ADR-001 removed Omarchy as Axiom's product foundation so Axiom would own its shell, apps, installer and security model.
Axiom still lacks mature daily-driver plumbing (hardware quirks, printing, removable media, firewall, idle lock, input
methods, themes, update migrations). Omarchy (`Prof-bilal/Axiom-omarchy`, a fork of `omacom/omarchy`, MIT, snapshot
`2ebf597`, version 4.0.0.alpha) has tested versions of these. Full comparison: `docs/engineering/OMARCHY_REUSE_PLAN.md`.

## Decision
Axiom **harvests** proven Omarchy parts into Axiom-owned paths, renamed `axiom-*`, with attribution. It does not fork or
rebase on Omarchy and does not track it.

Allowed to copy or adapt: hardware quirk scripts, package lists (repo packages only), service enablement, theme
generator, icon and web-app tooling, update-migration pattern, documentation for the user manual.

Stays Axiom's: shell, core apps, Hub, installer, greeter, boot UI, `axiom-pkgd`, security model, AI boundary.

## Rules for ported code
- Every privileged action goes through `axiom-pkgd`/polkit with narrow authorization. No passwordless sudo.
- No AUR-only packages in the base image; ship repo packages or vendored, signed builds.
- Keep the MIT notice (see `THIRD_PARTY_NOTICES.md`); mark each ported file's origin in a header comment.
- No runtime fetch from third-party services by default (for example no Google favicon fallback).
- Each ported feature needs a QEMU checklist test; hardware quirks also need a real-device result.

## Consequences
Faster path to a complete distro; Axiom takes on maintenance of the copied code. Snapshot is pinned, not tracked.
Rollback: delete the ported files; nothing depends on Omarchy at runtime.
