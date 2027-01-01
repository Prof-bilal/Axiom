# Axiom security architecture

Status: Phase 0 design contract; enforcement implementation is not authorized
until Phase 6. Security applies to the base, compositor/session, shell, apps,
services and AI even when the feature is not yet implemented.

## Invariants

1. AI never receives unrestricted root, sudo or arbitrary shell passthrough.
2. UI and shell code run as the user; privileged code exposes narrow APIs.
3. Every privileged request independently authenticates caller, operation and
   target; missing, expired or invalid authority denies.
4. Secrets stay out of repository files, prompts, telemetry and routine text.
5. Wayland and portal consent are preserved; no hidden input/capture fallback.
6. Core desktop operation works without cloud AI or network access.
7. Every mutation verifies its result and states recovery limits honestly.
8. Models, MCP output, files, web pages and downloaded artifacts are untrusted
   data and cannot grant authority.

## Boundaries

The base system uses standard kernel/systemd/udev/device/network/audio/graphics
interfaces. The compositor/session owns display and input policy, but does not
authorize agent actions. The shell presents trusted controls as unprivileged
code. Apps and platform services receive least-privilege filesystem, network,
secret and subprocess scopes. A future system broker uses versioned D-Bus
interfaces and existing Polkit/service authorization where possible.

The AI runtime may propose a typed capability request. A deterministic policy
layer binds it to caller, target, scope, expiry and audit ID. A Warden adapter
may enforce the approved request after its own Linux bypass matrix passes; it is
never the authority and is not yet a dependency.

## Data and audit

User metadata may use per-user SQLite/FTS5. System mutation audit belongs at the
privileged boundary and records actor/session, capability version, normalized
request digest, authorization, affected resources, verification and recovery
reference. Redact secrets, file contents, full environments and provider
payloads. Interrupted mutations are reconciled, never silently replayed. Local
root can tamper with local logs; do not claim tamper-proof history.

## Packaged security updates

Security updates use reviewed Arch package definitions with pinned upstream and
patch checksums. A package that backports a published fix is installed with
pacman signature verification; the candidate `xdg-utils 1.2.1-3` backport of
CVE-2020-27748 uses a temporary keyring containing a dedicated review key and
`LocalFileSigLevel = Required`. The installed system's keyring and
`pacman.conf` are not widened. This review key is not a production trust anchor;
release key custody remains Phase 10. See
[`packages/xdg-utils/README.md`](../../packages/xdg-utils/README.md). A backport
does not resolve unrelated advisories in other packages.

### Production signing and key rotation

No production Axiom package or ISO signing key exists in this repository, and
production key custody is unavailable in the current Phase 8/PR 5 candidate.
This is a release blocker: do not ship a release signed only by the temporary
PR 5 review key. Production signing, key custody, rotation, revocation and
publication approvals remain Phase 10 gates.

Production requirements:

- Generate package-signing and ISO/rootfs-signing keys in a dedicated,
  access-controlled environment. Keep private key material offline or in a
  reviewed hardware security module or secret store. Never commit, export or
  log private keys, and never expose signing credentials to pull-request CI.
- Publish only the public keys and a signed fingerprint record through a
  reviewed Axiom release channel. Verify a detached signature against the
  recorded fingerprint before publication.
- Rotate keys on a documented schedule and immediately after suspected
  compromise. Publish the new signed fingerprint record, preserve the old
  public key with its revocation status and do not rewrite past release
  evidence. Record the key identifier used for each release artifact.
- Replace the PR 5 review key with a production key and re-sign the reviewed
  package and ISO before release. The review key remains isolated to the
  temporary live verification keyring and must not be added to installed-system
  trust or promoted to a production trust anchor.

## Required future review

Review app permissions, agent filesystem/network scopes, secret handling,
subprocesses, portals, lock-screen behavior, sandbox ABI, audit failure,
symlink/TOCTOU/path traversal, caller races, denial/replay and recovery before
enabling mutation. See [permissions](PERMISSIONS.md), [threat model](THREAT_MODEL.md),
[sandboxing](SANDBOXING.md) and [Warden integration](WARDEN_INTEGRATION.md).
