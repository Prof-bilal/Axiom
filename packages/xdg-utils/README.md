# xdg-utils security backport

This directory carries a reproducible Arch package definition for
`xdg-utils 1.2.1-3`. It backports the four commits listed by the Debian security
tracker as fixing CVE-2020-27748 against upstream v1.2.1
(`356c380ad6fecc9ce6bea1f6a77986ba67402c80`).

- Source archive: `https://gitlab.freedesktop.org/xdg/xdg-utils/-/archive/v1.2.1/xdg-utils-v1.2.1.tar.gz`
  SHA-256 `f6b648c064464c2636884c05746e80428110a576f8daacf46ef2e554dcfdae75`
- Patch files are copied from the upstream commits and pinned in `sha256sums`:
  `5f3f563d` (separate attachment handling), `be7c2ce2` (hook option),
  `592cf2fd` and `9043ac2e` (documentation).
- The upstream tests need a display and interactive mail clients. The harmless
  fixture test is `test-fixture.sh <path-to-built-xdg-email>`.

## Build and sign

Build only from a reviewed checkout. The package is signed with a candidate
review key; its public key and fingerprint are recorded in
`review-signing-key.asc` and `review-key-fingerprint.txt`. This is not a
production Axiom release key; key custody and release signing remain Phase 10.

```sh
makepkg --verifysource
makepkg --printsrcinfo
makepkg --sign
```

The ISO build takes the signed package path through
`AXIOM_XDG_UTILS_PACKAGE` and requires its `.sig` sidecar. The live image and
installer verify the package with pacman using a temporary keyring that contains
the recorded review key and `LocalFileSigLevel = Required`. The installed
system's keyring and `pacman.conf` are not widened.

The reviewed package artifact is
`xdg-utils-1.2.1-3-any.pkg.tar.zst`, SHA-256
`7def24c25bdd1f8fc15d49bf088e34d80e895a57f56d92bd80fd3d3b59db9592`, signed by
`4467C8C79CD940029EBE418A1B549E71BC3BA236`. The reviewed build used
`PACKAGER='Axiom PR 5 review build <review@axiom.invalid>'` and
`SOURCE_DATE_EPOCH=1798787763`. Two builds from the same checkout path produced
identical package archives; the detached signatures differ because the signing
operation records a timestamp. The build script pins the package SHA-256, so a
rebuild that changes it must be reviewed first.

## Production signing and key rotation

The review key recorded here is dedicated to this PR 5 candidate and is not a
production trust anchor. Production key custody is unavailable, so release
signing is a release blocker until Phase 10 completes. Production requirements:

- Create dedicated package-signing and ISO/rootfs-signing keys in a controlled
  environment. Keep private keys offline or in a reviewed HSM or secret store;
  never commit, export or log private keys, and never give them to pull-request
  CI.
- Publish public keys and a signed fingerprint record through a reviewed Axiom
  release channel. Verify each detached signature against that record before
  publication.
- Rotate keys on a documented schedule and immediately on suspected compromise.
  Publish the new signed fingerprint record, keep the old public key with its
  revocation status, do not rewrite past evidence, and record the signing key
  identifier with release artifacts.
- Before release, replace this review key with a production key, re-sign the
  reviewed package and ISO, and confirm that installed systems do not trust the
  review key or any build-only keyring. The temporary review keyring is used
  only to verify the candidate payload and must not widen target trust.

## Test

```sh
packages/xdg-utils/test-fixture.sh /path/to/extracted/usr/bin/xdg-email
```
