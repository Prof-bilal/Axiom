#!/usr/bin/env bash
# Harmless fixture checks for the CVE-2020-27748 xdg-email backport.
# Usage: packages/xdg-utils/test-fixture.sh /path/to/xdg-email
set -uo pipefail

XDG_EMAIL="${1:-/usr/bin/xdg-email}"
XDG_EMAIL="$(realpath "$XDG_EMAIL")"
T="$(mktemp -d "${TMPDIR:-/tmp}/xdg-email-fixture.XXXXXX")"
trap 'rm -rf "$T"' EXIT
failures=0
check() {
  if "$@"; then return 0; fi
  echo "FAIL: $*" >&2
  failures=$((failures + 1))
}

mkdir -p "$T"/{bin,otherbin,hookbin,share/applications,home,work,logs}
cat > "$T/bin/xdg-mime" <<'SH'
#!/bin/sh
if [ "$1 $2 $3" = "query default x-scheme-handler/mailto" ]; then
  printf '%s\n' "${MAILTO_DESKTOP:-thunderbird.desktop}"
  exit 0
fi
exit 1
SH
cat > "$T/bin/xdg-open" <<'SH'
#!/bin/sh
printf '%s\n' "$@" > "${TEST_LOG_DIR}/xdg-open.args"
exit 0
SH
cat > "$T/bin/thunderbird" <<'SH'
#!/bin/sh
printf 'argc=%s\n' "$#" > "${TEST_LOG_DIR}/thunderbird.args"
for a in "$@"; do printf 'arg=%s\n' "$a" >> "${TEST_LOG_DIR}/thunderbird.args"; done
exit 0
SH
cat > "$T/bin/fake-mailer" <<'SH'
#!/bin/sh
printf '%s\n' "$@" > "${TEST_LOG_DIR}/fake-mailer.args"
exit 0
SH
cat > "$T/hookbin/xdg-email-hook.sh" <<'SH'
#!/bin/sh
printf '%s\n' "$@" > "${TEST_LOG_DIR}/hook.args"
exit 0
SH
cat > "$T/bin/exo-open" <<'SH'
#!/bin/sh
printf '%s\n' "$@" > "${TEST_LOG_DIR}/exo-open.args"
exit 0
SH
chmod +x "$T/bin/"* "$T/hookbin/"*
cat > "$T/share/applications/thunderbird.desktop" <<'SH'
[Desktop Entry]
Type=Application
Name=Thunderbird
Exec=thunderbird %u
SH
printf 'harmless fixture\n' > "$T/work/benign.txt"
python3 - "$T/work" <<'PY'
from pathlib import Path
import sys
Path(sys.argv[1], "evil'; touch PWNED; '.txt").write_text("harmless tricky fixture\n")
PY

run_email() {
  local path="$1"; shift
  rm -f "$T/logs/"* "$T/PWNED"
  env -i PATH="$path:/usr/bin:/bin" HOME="$T/home" \
    XDG_DATA_HOME="$T/home/share" XDG_DATA_DIRS="$T/share" \
    XDG_CURRENT_DESKTOP="${DESKTOP:-X-Generic}" TEST_LOG_DIR="$T/logs" \
    MAILTO_DESKTOP="${MAILTO_DESKTOP:-thunderbird.desktop}" \
    ${MAILER:+MAILER="$MAILER"} "$XDG_EMAIL" "$@" \
    >"$T/logs/stdout" 2>"$T/logs/stderr"
}

# 1. Legitimate Thunderbird attachment: fields stay in one -compose argument.
run_email "$T/bin" --attach "$T/work/benign.txt" --cc 'cc@example.org' \
  --bcc 'bcc@example.org' --subject 'fixture subject' 'to@example.org'
check test "$?" -eq 0
check test ! -s "$T/logs/stderr"
check grep -qx 'argc=2' "$T/logs/thunderbird.args"
check grep -qx 'arg=-compose' "$T/logs/thunderbird.args"
check grep -Fq "to='to@example.org,'" "$T/logs/thunderbird.args"
check grep -Fq "cc='cc@example.org,'" "$T/logs/thunderbird.args"
check grep -Fq "bcc='bcc@example.org,'" "$T/logs/thunderbird.args"
check grep -Fq 'subject=fixture%20subject' "$T/logs/thunderbird.args"
check grep -Fq "attachment='$T/work/benign.txt'" "$T/logs/thunderbird.args"
check test ! -e "$T/logs/xdg-open.args"

# 2. Attachment filename with shell metacharacters is URL-encoded, never executed.
run_email "$T/bin" --attach "$T/work/evil'; touch PWNED; '.txt" --subject 'fixture subject' 'user@example.org'
check test "$?" -eq 0
check test ! -e "$T/PWNED"
check grep -Fq '%27%3B%20touch%20PWNED%3B%20%27' "$T/logs/thunderbird.args"
if grep -Fq "'; touch PWNED; '" "$T/logs/thunderbird.args"; then
  echo 'FAIL: raw shell metacharacters reached Thunderbird' >&2
  failures=$((failures + 1))
fi

# 3. --attach with MAILER is refused.
MAILER="$T/bin/fake-mailer" run_email "$T/bin" --attach "$T/work/benign.txt" 'user@example.org'
check test "$?" -eq 3
check grep -Fq 'Unable to use --attach with the MAILER' "$T/logs/stderr"
check test ! -e "$T/logs/fake-mailer.args"

# 4. MAILER without --attach still opens a normal mailto URI.
MAILER="$T/bin/fake-mailer" run_email "$T/bin" --subject 'fixture subject' 'user@example.org'
check test "$?" -eq 0
check grep -qx 'mailto:user@example.org?subject=fixture%20subject' "$T/logs/fake-mailer.args"

# 5. Hook script receives the new --attach-files option and no attach= URI parameter.
run_email "$T/hookbin:$T/bin" --attach "$T/work/benign.txt" 'user@example.org'
check test "$?" -eq 0
check test "$(wc -l < "$T/logs/hook.args")" -eq 3
check grep -qx 'mailto:user@example.org' "$T/logs/hook.args"
check grep -qx -- '--attach-files' "$T/logs/hook.args"
check grep -Fq "$T/work/benign.txt" "$T/logs/hook.args"

# 6. Hook script without an attachment gets only the mailto URI.
run_email "$T/hookbin:$T/bin" 'user@example.org'
check test "$?" -eq 0
check test "$(wc -l < "$T/logs/hook.args")" -eq 1
check grep -qx 'mailto:user@example.org' "$T/logs/hook.args"

# 7. Generic non-Thunderbird desktop integration still opens a normal mailto URI.
MAILTO_DESKTOP=other-mail.desktop run_email "$T/bin" --subject 'fixture subject' 'user@example.org'
check test "$?" -eq 0
check grep -qx "mailto:user@example.org?subject=fixture%20subject" "$T/logs/xdg-open.args"

# 8. Xfce with --attach is refused before exo-open runs.
DESKTOP=XFCE run_email "$T/bin" --attach "$T/work/benign.txt" 'user@example.org'
check test "$?" -eq 3
check grep -Fq 'Unable to use --attach with the Xfce opener' "$T/logs/stderr"
check test ! -e "$T/logs/exo-open.args"

if [ "$failures" -ne 0 ]; then
  echo "xdg-email fixture checks: $failures failure(s)" >&2
  exit 1
fi
echo "xdg-email fixture checks: PASS"
