"""Trust check for first-boot image state (ADR-045 prototype).

Adapted from Omarchy `install/helpers/image-target.sh` (MIT, Copyright (c) David Heinemeier Hansson),
function `omarchy_image_trusted`. Root will run whatever the deferred-step queue names, so the queue and
its manifest must be provably ours before they are read.
"""
import os
import stat


def trusted(path, euid=None):
    """True only if `path` is a real file or directory (not a symlink), owned by `euid` (default: the
    running user), and writable by nobody else (neither group nor others). Missing paths are not trusted.
    """
    if euid is None:
        euid = os.geteuid()
    try:
        info = os.lstat(path)
    except OSError:
        return False
    if stat.S_ISLNK(info.st_mode):
        return False
    if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
        return False
    if info.st_uid != euid:
        return False
    if info.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
        return False
    return True
