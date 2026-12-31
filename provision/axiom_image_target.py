"""Trust check for first-boot image state (ADR-037 prototype).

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
    # TODO(human): implement this check (see the guidance in the request).
    raise NotImplementedError
