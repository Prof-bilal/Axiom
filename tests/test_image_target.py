import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "provision"))
from axiom_image_target import trusted  # noqa: E402


def test_owned_private_file_is_trusted(tmp_path):
    f = tmp_path / "queue"
    f.write_text("x")
    f.chmod(0o644)
    assert trusted(str(f))


def test_missing_path_is_not_trusted(tmp_path):
    assert not trusted(str(tmp_path / "nope"))


def test_symlink_is_not_trusted(tmp_path):
    real = tmp_path / "real"
    real.write_text("x")
    link = tmp_path / "link"
    link.symlink_to(real)
    assert not trusted(str(link))


def test_group_or_world_writable_is_not_trusted(tmp_path):
    for mode in (0o664, 0o646, 0o666):
        f = tmp_path / f"q{mode:o}"
        f.write_text("x")
        f.chmod(mode)
        assert not trusted(str(f)), oct(mode)


def test_wrong_owner_is_not_trusted(tmp_path):
    f = tmp_path / "queue"
    f.write_text("x")
    f.chmod(0o644)
    assert not trusted(str(f), euid=os.geteuid() + 1)
