# ADR 041: Desktop keyring

Status: Proposed 2026-11-27. Closes a Phase 8 P1 gap.

## Decision
Ship `gnome-keyring` (Secret Service) unlocked by the greeter login via PAM, so browsers, agents and the Hub store tokens in
the keyring, not in plain files. The pacman keyring is separate and is regenerated per machine on first boot (ADR-038).

## Consequences
Auto-login must not be offered with an encrypted-keyring unlock; an empty-password account gets a locked keyring and a
prompt. Test in QEMU: secret stored after login, unavailable to another user, survives reboot.
Rollback: drop the PAM lines and package.
