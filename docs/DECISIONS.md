# Architecture decisions

Accepted direction means the project chooses a technology subject to integration tests. It does not assert successful implementation. Accepted invariants constrain every phase. Changes require a new/superseding record; never silently edit history to reverse a decision. Decision date: 2026-10-18. No ADR authorizes implementation beyond current scope.

## ADR-001: Arch Linux base

**Status:** Accepted direction.

**Context:** Need upstream packages and developer control.

**Options:** Arch; Debian stable; Fedora.

**Decision:** Arch x86-64 with controlled build inputs.

**Reasons:** Aligns requested tooling and avoids a base fork.

**Tradeoffs:** Rolling integration burden and support costs.

**Risks:** Partial upgrades and mirror drift.

**Revisit When:** Update/recovery maintenance cannot meet declared support gates.

## ADR-002: Upstream kernel, systemd and UEFI boot

**Status:** Accepted direction; the systemd-boot half is re-opened for investigation by [ADR-013](#adr-013-omarchy-derived-archhyprlandquickshell-foundation) because Omarchy ships a Limine/UKI boot chain. Kernel direction (upstream `linux` + `linux-lts`) is unchanged.

**Context:** Need a maintainable boot baseline.

**Options:** Upstream linux/LTS and systemd-boot; kernel/compositor/init forks; GRUB.

**Decision:** linux plus linux-lts, systemd, systemd-boot for initial UEFI target.

**Reasons:** Reuse mature components; no V1 forks.

**Tradeoffs:** systemd-boot excludes legacy BIOS; Secure Boot integration needs proof.

**Risks:** ESP/root divergence and firmware variance.

**Revisit When:** Supported hardware requires a different loader; document migration first.

## ADR-003: Plasma Wayland desktop

**Status:** SUPERSEDED by [ADR-013](#adr-013-omarchy-derived-archhyprlandquickshell-foundation) (2026-10-27). The record below is preserved as history; do not base new work on it.

**Context:** Need cohesive UI without compositor ownership.

**Options:** Plasma/KWin; GNOME; new compositor.

**Decision:** Plasma 6 KWin Wayland and Qt 6/QML customization.

**Reasons:** Reuse desktop integration while developing original identity.

**Tradeoffs:** Plasma API compatibility and extension maintenance.

**Risks:** Automation pressure might tempt weakened isolation.

**Revisit When:** Verified integration gaps cannot be solved through portals/upstream APIs.

## ADR-004: Typed capabilities and least privilege

**Status:** Accepted invariant.

**Context:** Model output and tool content are untrusted.

**Options:** Typed broker; shell+sudo automation.

**Decision:** Small typed API with deterministic validation and independently enforced authorization.

**Reasons:** Constrains authority and produces attributable outcomes.

**Tradeoffs:** Requires deliberate contracts per operation.

**Risks:** Confused deputy and TOCTOU remain implementation concerns.

**Revisit When:** Only narrow contracts may evolve; unrestricted root is never a valid replacement.

## ADR-005: Btrfs with Snapper recovery

**Status:** Accepted direction; recovery unproven.

**Context:** Need practical recovery for eligible changes.

**Options:** Btrfs/Snapper; image-based atomic OS; backups only.

**Decision:** Btrfs/Snapper first; serialized verified jobs and explicit exclusions.

**Reasons:** Uses established snapshot tooling.

**Tradeoffs:** Not atomic across boot assets, external effects or excluded subvolumes.

**Risks:** Inconsistent pacman database, rollback bypass and lost audit history.

**Revisit When:** Recovery experiments fail; compare image-based options with migration evidence.

## ADR-006: Local modular runtime and replaceable providers

**Status:** Accepted direction.

**Context:** Need cloud-optional desktop and portable AI integration.

**Options:** Provider-neutral modules; one-vendor SDK throughout; many services.

**Decision:** Rust session orchestration, D-Bus first, SQLite/FTS5; one cloud plus Ollama proof.

**Reasons:** Avoids distributed infrastructure and provider lock-in.

**Tradeoffs:** Adapter conformance and local resource costs.

**Risks:** Credentials/egress and SQLite privilege boundaries.

**Revisit When:** Measured need exceeds current IPC/storage/process design.

## ADR-007: Warden integration conditional

**Status:** Research gate.

**Context:** Name alone does not identify enforceable upstream behavior.

**Options:** Identify and validate Warden; rely on unsupported assumptions; record unsuitable outcome.

**Decision:** No Warden dependency until repo/revision/license/Linux tests established.

**Progress (2026-10-24; re-verified 2026-10-27):** Repository and license identified ([Prof-bilal/Warden](https://github.com/Prof-bilal/Warden), MIT) and its Linux backend inspected statically; see [sandboxing](security/SANDBOXING.md). Corrected revision: `main` `f7c9793167398c86a61148c746cb4d934be11727`; the earlier `cd5e8bf2…` reference is the `axiom/integration` branch tip, not `main` or the `v0.1.17` tag. The Linux backend uses bubblewrap + setpriv `no_new_privs` + strace, with no seccomp filter and no Landlock. Our own namespace/seccomp/Landlock/network bypass tests on mainline and LTS remain **NOT RUN**, so the dependency gate is unchanged.

**Reasons:** Prevents invented security properties; avoids duplicate sandbox architecture.

**Tradeoffs:** Evaluation can delay enforcement integration.

**Risks:** Unsupported platform, bypasses and maintenance gaps.

**Revisit When:** Exact implementation passes adversarial tests or documented ADR rejects it.

## ADR-008: Portable repository knowledge

**Status:** Accepted invariant.

**Context:** Multiple AI tools must share durable architecture.

**Options:** AGENTS.md+docs+portable skills; vendor-only memory.

**Decision:** Canonical AGENTS.md, docs/SUBAGENTS.md and .agents/skills; thin adapters.

**Reasons:** Keeps knowledge independent of model/tool.

**Tradeoffs:** Discovery varies; read-only mount currently requires durable staging.

**Risks:** Adapter drift and hidden permissions.

**Revisit When:** Tool format changes; update adapter without forking project knowledge.

## ADR-009: Existing performance and connectivity primitives first

**Status:** Accepted direction; tuning/connectivity research.

**Context:** Avoid speculative persistent agents and phone promises.

**Options:** Existing Linux/KDE services; new daemons/protocols.

**Decision:** Measure existing controls; Android later via KDE Connect evaluation.

**Reasons:** Reduces security surface and maintenance.

**Tradeoffs:** Upstream API/platform limitations.

**Risks:** Unmeasured claims, privacy leakage and pairing mistakes.

**Revisit When:** Measured unmet requirement justifies scoped replacement.

## ADR-010: Axiom Flow resource orchestration

**Status:** Accepted direction, design only (2026-10-18); resource defaults, automation and flowd persistence remain experimental.

**Context:** ADR-009's existing-controls direction needs a named owner and measurable policy for foreground responsiveness under mixed developer/agent load. The old speculative performanced proposal has no implemented lifecycle to migrate.

**Options:** A: deterministic Flow orchestration over systemd/cgroups/PSI; B: uncoordinated tweaks or a new scheduler/AI scheduling daemon. Compare on-demand collection/manual control with one per-user flowd; persistence is not presumed.

**Decision:** A; one canonical FLOW.md, existing performance/profile/benchmark documents updated in place. Logical workloads, soft controls, explicit budgets and user overrides. No LLM hot path, global RAM-cleaner objective, normal app-kill loop or combined Flow/Shield/Sentinel daemon. Replace the speculative performanced name with a conditional flowd candidate, not an additional service.

**Reasons:** Addresses responsiveness, attribution and controllable background work while preserving mature Linux primitives and tool-neutral contracts. [Research Q8–Q9](RESEARCH.md) and [FLOW.md](system/FLOW.md) provide evidence and constraints.

**Tradeoffs:** Accurate app identity, activity vetoes, effective hierarchical controls and cleanup are harder than PID-level tweaks. Manual/observe-first MVP defers convenient but unsafe automation.

**Security / compatibility impact:** Explicit own-user bounded weight enrollment fits NORMAL grants; reclaim/memory protection/freezer/service actions stay SENSITIVE per-request V1, root/system policy CRITICAL. No general resource API is exposed to models. Shield authority and Sentinel execution stay separate. Missing controllers/delegation or app hints disable affected policies; no privileged fallback. No actual Shield/Sentinel implementation is assumed in this checkout.

**Migration cost:** Documentation and future interfaces only; no implementation exists. One future controller owns its settings and must coexist with existing power/system managers.

**Performance impact:** NOT YET MEASURED. Validate offered/completed workload, latency, stalls, energy and Flow overhead; lower RAM alone does not validate the decision.

**Rollback strategy:** Disable Flow, restore only still-owned runtime controls, thaw only identified Flow-owned units through a proven independent recovery path. Configuration experiments revert via planned test reboot when needed. No promise to undo external timeout, discarded working sets, OOM kills or unsaved-work loss.

**Risks:** Grouping error, starvation, protection-induced OOM, reclaim thrash, freeze orphaning, oomd collateral kills, privacy and overhead. Tests/gates precede automation.

**Revisit When:** E13–E20 show no net responsiveness benefit or unacceptable overhead/compatibility; new persistent process or broader authority requires documented alternatives and independent review. DAMON/MGLRU tuning/CRIU/eBPF are later experiments, not automatic additions.

## ADR-011: One parent AI system with bounded child agents

**Status:** Research direction; no runtime. Design in [agent system](ai/AGENT_SYSTEM.md).

**Context:** The product needs many specialised capabilities. Two shapes are possible: many
peer agents that coordinate, or one parent that delegates to bounded workers. Peer designs
compound errors, bloat context, obscure accountability and create agent-to-agent trust
problems; the existing architecture already names a single unprivileged orchestrator.

**Options:** A: one parent (`assistantd`) + a bounded, declarative child catalogue, children
re-entering the same policy/executor path; B: many peer agents with direct handoffs.

**Decision:** A. Children are ephemeral, least-privilege, budgeted and attributable; they never
self-authorize and cannot exceed the parent's authority. No child-to-child channels in V1. A
proposed built-in catalogue of about twelve children, and user-authored children as declarative
metadata + prompt with inherited ceilings and explicit approval.

**Reasons:** Linear accountability, smallest privilege, reuse of the existing
permission/audit contracts, and no new daemon.

**Tradeoffs:** The parent is a bottleneck and a single point of failure; delegation adds hops
and latency; a fixed catalogue may not cover every specialist need until user agents exist.

**Risks:** Runaway loops, cost blow-up, context bloat, unclear partial success, purpose
collisions between children. Mitigations are recorded in the agent-system document.

**Revisit When:** Measured latency/cost makes delegation worse than a single loop, or a
verified need for peer handoff appears with a documented trust model.

## ADR-012: First-party components co-evolve with Axiom

**Status:** Research direction; no component is a dependency and none is bundled.

**Context:** Five sibling projects share Axiom's author and map onto Axiom's sandbox,
code-context, context-versioning, model-evaluation and customization subsystems. They are
first-party components to be shaped to Axiom's contracts, not third-party products to be
accepted as-is — but the unverified-dependency risk recorded for Warden in ADR-007 still
applies to their behaviour.

**Options:** A: co-evolve each into an Axiom subsystem behind a versioned adapter
(CLI/SDK/MCP/library), core desktop works when all are absent, each shaped to a stated
capability; B: adopt them as-is or make them hard dependencies.

**Decision:** A. Ownership settles licence *permission* (the owner can add or change licences;
ModelCheck still needs a licence file added, and every shipped artifact still needs a declared
licence for the release inventory gate). It does **not** settle evidence: pinned revisions,
Warden's bypass matrix, Morphix's unimplemented rollback engine and RepoSpine's runtime floor
remain gates. Mapping and required shaping in [ecosystem](ai/ECOSYSTEM.md).

**Reasons:** Ownership is an unusual advantage — the products can be reshaped to fit Axiom's
contracts (e.g. Warden enforcing policies generated from approved typed requests) instead of
being bent around a fixed upstream API. Adapters keep the core desktop independent and
preserve ADR-008 replaceability.

**Tradeoffs:** Six projects maintained by one author; adapter layers cost work; deep coupling
is tempting and must be a recorded decision each time.

**Risks:** Concentration risk on a single maintainer; behavioural claims asserted merely
because the code is ours (the ADR-007 mistake in a new form); API drift across six repos.

**Revisit When:** A component passes a pinned-revision experiment, or a deeper coupling (for
example Warden as a required execution layer) is proposed and needs its own decision.

## ADR-013: Omarchy-derived Arch/Hyprland/Quickshell foundation

**Status:** **SUPERSEDED 2026-10-29** by [architecture reset decision 001](decisions/001-remove-omarchy.md). Retained as historical research; it no longer authorizes an Omarchy-derived product or runtime.

**Context:** Axiom needs a cohesive Arch-based desktop it can shape without maintaining a compositor or a shell toolkit from scratch. The earlier direction built on Plasma 6/KWin. Omarchy now provides a mature, actively maintained Arch/Hyprland/Quickshell foundation with installer, update, hardware, theme and recovery tooling. Axiom's existing documentation was written around Plasma and contains stale assumptions; the migration must be update-first, not a rewrite.

**Options:**

- A: raw Arch + Plasma/KWin (the previous direction). Mature shell components and accessibility, but Axiom's custom shell work becomes Plasma-extension work and the product identity is constrained by a large upstream desktop.
- B: raw Arch + custom Hyprland/Quickshell. Maximum control, but Axiom would rebuild installer, update, hardware and shell foundations that already exist.
- C: Omarchy-derived Arch/Hyprland/Quickshell foundation with Axiom-owned shell, AI runtime, Shield, Sentinel, Flow, system APIs and identity.

**Decision:** C, as a researched direction. Omarchy is upstream infrastructure, never the product. Axiom consumes pinned upstream revisions and replaces identity, shell UX, security behavior and agent integration.

**Evidence:** historical migration report (removed from the repository). Stable upstream pin `omacom/omarchy` `v4.0.6` (`237f1b40`) with `quattro` (`39d56653`) tracked read-only; `omarchy-iso` `main` `3c36557f`; Quickshell `v0.3.2` (`4f508be5`, LGPL-3.0-only); Hyprland `v0.56.2` (BSD-3-Clause). This evidence is retained for the superseded decision only.

**Benefits:** reuse of proven Arch/Hyprland/Quickshell infrastructure; smaller foundation surface to own; an original Axiom Shell rather than Plasma extensions; clear separation between upstream infrastructure and product; upstream update/hardware work can be reviewed and ported deliberately.

**Costs:** a large documentation migration; Hyprland/Quickshell API churn and private-Qt rebuild requirements; loss of Plasma/KWin-specific work; new shell, installer and recovery research; Quickshell LGPL obligations; no inherited Secure Boot/TPM path.

**Security implications:** Hyprland's permission model, Quickshell as trusted shell code, Omarchy's documented Secure Boot/TPM limitation and opt-in passwordless sudo all require review. Axiom keeps its authorization invariants: Warden enforces, Axiom authorizes. No upstream agent bypass mode is inherited.

**Maintenance implications:** pin upstream release tags plus package versions and a pinned Quickshell build; track `quattro` read-only; classify every upstream change and port deliberately. Axiom will diverge substantially, so no auto-merge.

**Upstream strategy:** review diff → classify → Axiom compatibility review → security/performance/boot tests → port or reject. Upstream repositories (`omarchy`, `omarchy-iso`, `omarchy-pkgs`) form a pinned set.

**Migration strategy:** update the existing docs in place, preserve Phase 0/1 evidence, delete the abandoned `branding/` scaffold, mark Plasma work SUPERSEDED, and run the Foundation POC (E26) before any rebranding or code migration.

**Rollback strategy:** all migration work lives on `migration/omarchy-foundation`; upstream references are isolated under gitignored `workspace/upstream/`; ADR-003 is preserved and can be reinstated by a new superseding ADR rather than by rewriting history.

**Revisit when:** historical only. Any reuse of an individual component requires a new, component-scoped decision under the reset architecture.

## ADR-014: Axiom-owned desktop architecture after the reset

**Status:** Accepted 2026-10-29; Phase 0 implementation gate.

The product must be an original desktop built on standard Linux infrastructure.
The visible compositor/session behavior, shell, core applications and product
services belong to Axiom. A temporary existing Wayland compositor may be used
as a disposable bring-up harness, but no upstream desktop project, theme or
dotfiles tree is a product dependency. The options and migration analysis are
maintained in [decision 001](decisions/001-remove-omarchy.md).

This decision keeps Linux, systemd, udev, networking, PipeWire, Mesa, Wayland,
libc, package management, drivers and boot technologies upstream. It changes the
roadmap to architecture reset → bootable base → graphical session → shell MVP →
apps → system experience → security → AI → hardware → distribution.

## Change proposal requirements

Explain why current architecture is insufficient; alternatives and primary evidence; replacement; migration cost; compatibility; security; measured or proposed performance impact; rollback strategy; owner and affected contracts. Independent review is required for trust-boundary changes. [Research](RESEARCH.md) records experiments; [phases](PHASES.md) records gates.

## ADR-015: Phase 3 shell architecture

Quickshell/QML Axiom Shell behind Axiom service adapters, on a temporary
compositor harness. Full record: [decisions/phase3-shell-architecture.md](decisions/phase3-shell-architecture.md).

## ADR-016: labwc as the Phase 3 compositor harness

labwc replaces Sway so application windows get real Axiom title bars (icon,
minimize/maximize/close, rounded corners, focus glow); the workspace adapter
moves to the standard ext-workspace protocol. Full record:
[decisions/016-labwc-compositor-harness.md](decisions/016-labwc-compositor-harness.md).

## ADR-017: Core apps as Quickshell/QML apps sharing the shell's config root

Files, Settings, Terminal integration and Software Center run as one Quickshell
process each, reusing the shell's design tokens and window chrome; no new
daemon, runtime or toolchain. Full record:
[decisions/017-core-app-runtime.md](decisions/017-core-app-runtime.md).

## ADR-018: Axiom settings store (proposed)

A per-user JSON file watched by the shell and apps, written only by Settings.
Full record: [decisions/018-axiom-settings-store.md](decisions/018-axiom-settings-store.md).

## ADR-022: Usable core first, differentiators after, extension seams (proposed)

Finish Phases 7 to 10 as planned, then add profiles and maker tools in a phase
D, and apply nine extension-seam rules to all new code now so later work is
additive; no security or privacy rule weakened. Full record:
[decisions/022-differentiation-direction.md](decisions/022-differentiation-direction.md).

## ADR-023: AI system direction (Jarvis) and rules (accepted, defaults)

Jarvis is a user-owned agent platform, not an AGI: user-built agents are data
with typed authority enforced by a deterministic broker; Duet first, then Team;
lessons are structured and verified, never video; Shikigami is an optional
external app; sessions reuse ContextGit headless behind a sandbox. Full record:
[decisions/023-ai-system-direction.md](decisions/023-ai-system-direction.md).
Synthesis: [research/ai-synthesis.md](research/ai-synthesis.md).

## ADR-024: Graphical greeter (Quickshell over greetd, labwc, curses fallback)

The Phase 6 curses login is replaced by a Quickshell greeter over the real
Greetd API under a minimal labwc session, in the lock screen's visual language.
The greetd command path is unchanged: `axiom-greeter` runs the graphical
greeter first and falls back to the curses screen if the graphical stack cannot
start, so a broken Wayland setup never locks the user out. Full record:
[decisions/024-graphical-greeter.md](decisions/024-graphical-greeter.md).

## ADR-029: Hyprland replaces labwc for the glass desktop (superseded by ADR-016 on 2026-11-16)

The glassmorphism direction needs backdrop blur, which labwc cannot do. The user
session moves to Hyprland; blur is compositor-side only and Quickshell surfaces
stay plain translucent rectangles. Not verified in QEMU yet, so labwc remains
the shipped compositor until it is. Full record:
[decisions/029-hyprland-glass-desktop.md](decisions/029-hyprland-glass-desktop.md).
ADR-025 to ADR-028 have full records in `decisions/` but no entry in this index.

## ADR-030: Screenshots and screen recording use grim and wf-recorder, driven by the shell (proposed)

The shell's capture bar (Print, Super+Shift+S) builds the argument list and runs `grim` (image),
`wf-recorder` (video) and `wl-clipboard`. No new daemon or privileged component; recording shows a
visible Stop pill. Full record: [decisions/030-screen-capture.md](decisions/030-screen-capture.md).

## ADR-016 amendment (2026-11-16): labwc is the default compositor again
Blur and glass were dropped, so labwc is the default; Hyprland is opt-in. The shell is compositor-neutral
(Quickshell ToplevelManager and WindowManager). See [decisions/016-labwc-compositor-harness.md](decisions/016-labwc-compositor-harness.md).

## ADR-035: The installer runs from the live desktop as a native QML app (proposed)

The boot menu shows only the Axiom live desktop. An Install Axiom icon on that desktop opens
`apps/liveinstaller` (Welcome, Network, Locale, Partitioning, Identity, Installation, Finish). The UI runs as the
live user; the one root step is `axiom-install-run` through `pkexec` and polkit, live medium only. This replaces
the `axiom-installd` daemon of ADR-026. Full record: [decisions/035-live-desktop-installer.md](decisions/035-live-desktop-installer.md).

## ADR-016 amendment (2026-11-24): Hyprland is the default compositor again
Per the pre-Phase-8 audit (R1) and the user's decision, `axiom-session` defaults to Hyprland; labwc is the fallback and the
opt-out (`/etc/axiom/compositor` = `labwc`). ADR-031 is Accepted as the default; the idle RAM/CPU comparison is still to be recorded.

## ADR-037: Axiom Hub 2.0, a universal software store (proposed)

Keep the current Hub UI and replace the engine with live search over the Arch
sync database and the Flathub AppStream index. Privileged installs stay in
`axiom-pkgd`. Full record: [decisions/037-universal-software-store.md](decisions/037-universal-software-store.md).

## ADR-042: Replace always-running Quickshell desktop shell with Waybar, Fuzzel, Mako, and Swaybg (accepted)

Replaces the always-running Quickshell desktop shell with `waybar`, `fuzzel`, `mako`, `swaybg`, and `swaylock`, applies a lean Hyprland config (no animations/blur/shadows/rounding, `vfr = true`, `cursor.sync_gsettings_theme = false`, opt-in Xwayland), and makes `avahi-daemon`, `fcitx5`, and `udiskie` opt-in while keeping on-demand QML apps (`axiom-app`) and `axiom-pkgd` at 0 MB idle. Full record: [decisions/042-lean-shell-waybar-fuzzel-mako.md](decisions/042-lean-shell-waybar-fuzzel-mako.md).

## ADR-043: Round 2 idle session cuts (accepted)

Eliminates duplicate D-Bus session buses, makes `at-spi` opt-in (`AXIOM_A11Y=1`), keeps `gvfsd`, `xdg-desktop-portal`, and `pipewire`/`wireplumber` strictly on-demand/socket-activated (with a non-waking `axiom-volume` waybar module), disables `ModemManager` autostart, and removes idle wrapper shells. Full record: [decisions/043-lean-idle-session-cuts.md](decisions/043-lean-idle-session-cuts.md).

## ADR-044: Round 3 lean Sway default, swaybar, on-demand polkit agent, zram, THP=never, iwd + networkd (accepted)

Makes Sway the default compositor with swaybar and `axiom-status`, starts the polkit-gnome agent only during `pkexec` calls, disables transparent huge pages, enables zram swap, masks optional systemd services, and replaces NetworkManager with iwd + systemd-networkd + systemd-resolved (`axiom-wifi` / `iwctl`). Installed QEMU idle `free -m used` measured 461 to 479 MiB, above the 400 MiB target, while total PSS fell to about 96 MiB. Full record: [decisions/044-lean-sway-sub-400mb.md](decisions/044-lean-sway-sub-400mb.md).

## ADR-045: Selective reuse of Omarchy components (accepted)

Axiom harvests proven Omarchy plumbing (hardware quirks, packages, themes, migrations) into `axiom-*` paths with MIT attribution; it does not fork or rebase. Amends ADR-001. Full record: [decisions/045-selective-omarchy-reuse.md](decisions/045-selective-omarchy-reuse.md).

## ADR-046: Image-based installer with deferred first-boot setup (proposed)

Install from a prebuilt root image; machine-specific work runs in a trusted first-boot queue. Full record: [decisions/046-image-based-installer.md](decisions/046-image-based-installer.md).

## ADR-047: Coding-agent integration without a privileged AI path (proposed)

Launcher, usage panel, skills and local models for 0.1; no auto-approve flags, no root agents. Full record: [decisions/047-agent-integration.md](decisions/047-agent-integration.md).

## ADR-048: Default-deny firewall (proposed)

`ufw` default-deny inbound, changes through polkit-gated `axiom-pkgd`. Full record: [decisions/048-firewall.md](decisions/048-firewall.md).

## ADR-049: Desktop keyring (proposed)

`gnome-keyring` unlocked at login via PAM. Full record: [decisions/049-keyring.md](decisions/049-keyring.md).
