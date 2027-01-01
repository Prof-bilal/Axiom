#!/bin/bash
# Axiom Phase 3 live-session customization (runs inside the airootfs chroot).
set -euo pipefail

# Unprivileged desktop user. The Axiom UI must never run as root.
if ! id axiom >/dev/null 2>&1; then
  useradd -m -u 1000 -s /usr/bin/zsh axiom
  passwd -d axiom
fi
# `tty` is required so the session can write its readiness marker to the serial
# console (used only for QEMU evidence, never a product dependency).
groupadd -f axiom-users
# wheel is live-only: polkit admin identities are wheel, so Hub installs on the live image need it (audit S1).
# The installer gives the installed user a password and wheel; the live user has no password by design.
usermod -aG wheel,video,input,audio,rfkill,tty,axiom-users axiom
# Rootless podman (click-to-install .deb in distrobox, ADR-028) needs subordinate ID ranges.
grep -q '^axiom:' /etc/subuid 2>/dev/null || echo 'axiom:100000:65536' >> /etc/subuid
grep -q '^axiom:' /etc/subgid 2>/dev/null || echo 'axiom:100000:65536' >> /etc/subgid

# Compile the Axiom GSettings overrides (window button layout for GTK title bars).
glib-compile-schemas /usr/share/glib-2.0/schemas
# Axiom app icons are copied into hicolor after the package hooks ran; rebuild its cache so they resolve.
gtk-update-icon-cache -q -f -t /usr/share/icons/hicolor

# Session entry points are executable.
chmod 0755 /usr/local/bin/axiom-session /usr/local/bin/axiom-shell /usr/local/bin/axiom-status /usr/local/bin/axiom-power-menu /usr/local/bin/axiom-volume /usr/local/bin/axiom-wifi /usr/local/bin/pkexec /usr/local/bin/axiom-greeting /usr/local/bin/axiom-terminal

# OS identity. /etc/os-release takes precedence over /usr/lib/os-release
# (os-release(5)); Axiom keeps ID_LIKE=arch so Arch-aware tools still work.
# Written here, not shipped in airootfs/etc, because the `filesystem` package
# owns the /etc/os-release symlink.
rm -f /etc/os-release
install -m 0644 /etc/axiom/os-release /etc/os-release

# Shell tree is readable by the user, owned by root.
if [ -d /usr/local/share/axiom ]; then
  chown -R root:root /usr/local/share/axiom
  chmod -R a+rX /usr/local/share/axiom
fi

# Axiom interactive shell config (greeting + prompt). Not shipped through
# /etc/skel because grml-zsh-config owns /etc/skel/.zshrc.
install -m 0644 /etc/axiom/zshrc /home/axiom/.zshrc

# Home ownership (useradd -m copies /etc/skel, including .zprofile).
chown -R 1000:1000 /home/axiom

# Services used by the session (no browser prewarm, no avahi/fcitx5 by default;
# cups and docker use socket activation when installed).
# Networking: iwd + systemd-networkd + systemd-resolved (replaces NetworkManager, ADR-044).
systemctl enable systemd-networkd.service systemd-resolved.service iwd.service
# /etc/resolv.conf is bind-mounted during arch-chroot; symlink is shipped in airootfs/etc/resolv.conf
# Mask optional services not used by Axiom (ADR-044).
systemctl mask systemd-homed.service systemd-homed-activate.service \
  systemd-userdbd.service systemd-userdbd.socket \
  systemd-nsresourced.service systemd-nsresourced.socket \
  systemd-coredump.socket ModemManager.service \
  systemd-networkd-wait-online.service || true
systemctl enable systemd-timesyncd.service || true
# Socket-activate PipeWire/WirePlumber so audio stays at 0 MB idle (ADR-043).
systemctl --global disable pipewire.service pipewire-pulse.service || true
systemctl --global enable pipewire.socket pipewire-pulse.socket wireplumber.service || true

# Install the signed xdg-utils security backport into the live rootfs. Use a
# temporary keyring and Required signature policy; the packaged pacman keyring
# and pacman.conf are not changed.
if [ -f /usr/share/axiom/packages/xdg-utils-1.2.1-3-any.pkg.tar.zst ]; then
  tmpgpg="$(mktemp -d /run/axiom-package-XXXXXX)"
  tmpconf="/run/axiom-package-pacman.conf"
  pacman-key --gpgdir "$tmpgpg" --init
  pacman-key --gpgdir "$tmpgpg" --add /usr/local/lib/axiom-installer/xdg-utils-review-signing.asc
  pacman-key --gpgdir "$tmpgpg" --lsign-key "$(cat /usr/share/axiom/packages/xdg-utils-key-fingerprint.txt)"
  printf '[options]\nArchitecture = auto\nSigLevel = Required DatabaseOptional\nLocalFileSigLevel = Required\n' > "$tmpconf"
  pacman -U --noconfirm --gpgdir "$tmpgpg" --config "$tmpconf" \
    /usr/share/axiom/packages/xdg-utils-1.2.1-3-any.pkg.tar.zst
  rm -rf "$tmpgpg" "$tmpconf"
else
  echo "customize_airootfs: missing signed xdg-utils 1.2.1-3 payload" >&2
  exit 1
fi

# The build injects a build-host GPGDir into the profile pacman.conf; the guest
# must not carry a build-time path. Drop it so pacman uses the packaged keyring.
if [ -f /etc/pacman.conf ]; then
  sed -i '/^GPGDir = /d' /etc/pacman.conf
fi
