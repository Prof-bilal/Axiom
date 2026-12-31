# ADR 039: Coding-agent integration without a privileged AI path

Status: Proposed 2026-11-27. Scope: Release 0.1 only; the typed-grant broker (ADR-023, Phase 12) is not part of it.

## Context
Omarchy ships an agent launcher, a usage/limits panel, shared instructions and skills, and local models. Reviewing it showed
parts that conflict with Axiom's rules: permission-bypass flags (`--dangerously-skip-permissions`, `--yolo`,
`bypassPermissions`), a passwordless polkit install allowlist, `pkexec pacman -S`, and `curl | sh` vendor installers.

## Decision
Ship: Hub installs of Claude Code, Codex and OpenCode (user-prefix npm, no root); a hotkey launcher; a usage panel built on
user-space collectors; shared `~/.agents/AGENTS.md` and skills by symlink; rootless podman for local models.
Never ship: auto-approve flags, root or sudo for agents, passwordless privileged installs, vendor install scripts without
pinned checksums, remote credential copy. Agents run in the user's normal shell with their own permission prompts.
Privileged setup (for example podman, GPU container support) goes through a typed `axiom-pkgd` method.

## Consequences
The desktop works with no agent installed. Agents cannot change the system except through the same polkit-gated paths as
the user. Usage collectors send the user's own token to the vendor endpoint they already use; this is documented and opt-in.
Rollback: remove the panel plugin and Hub items.
