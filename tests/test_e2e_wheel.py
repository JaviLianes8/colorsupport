"""Build the wheel, install it in a throwaway venv and drive the installed package.

Slow and needs the build backend, so it runs only with COLORSUPPORT_E2E=1.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest
from _upgrade import CHANGES, SNAPSHOT

ROOT = Path(__file__).resolve().parents[1]

pytestmark = pytest.mark.skipif(
    os.environ.get("COLORSUPPORT_E2E") != "1", reason="set COLORSUPPORT_E2E=1 to build and install"
)

PROGRAM = """
import importlib.metadata, importlib.resources, io
import colorsupport
from colorsupport import ColorLevel, Detection, detect, enable_vt, level, supports_color
from colorsupport import terminfo_colors

assert "site-packages" in colorsupport.__file__, colorsupport.__file__
assert importlib.metadata.version("colorsupport") == colorsupport.__version__
assert colorsupport.__version__ == "1.0.0"
assert importlib.resources.files("colorsupport").joinpath("py.typed").is_file()

class Tty:
    def isatty(self):
        return True

found = detect(Tty(), env={"TERM": "xterm-256color"}, platform="linux", terminfo=lambda t: None)
assert found == Detection(ColorLevel.ANSI256, "TERM=xterm-256color"), found
assert level(io.StringIO(), env={"FORCE_COLOR": "3"}) is ColorLevel.TRUECOLOR
assert not supports_color(Tty(), env={"NO_COLOR": "1"})
assert level(Tty(), env={}, platform="win32", vt=False) is ColorLevel.NONE
assert enable_vt(io.StringIO()) is False
assert terminfo_colors("../outside", {}) is None
assert ColorLevel.parse("truecolor").colors == 16777216
try:
    detect(env={}, when="sometimes")
except ValueError:
    pass
else:
    raise AssertionError("when was not checked")
print("e2e ok")
"""


def _run(*cmd: str | Path, cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(c) for c in cmd],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=240,
    )


@pytest.mark.parametrize("upgrade", [False, True], ids=["fresh", "pypi-upgrade"])
def test_installed_wheel_end_to_end(tmp_path: Path, upgrade: bool) -> None:
    import venv

    env = {k: v for k, v in os.environ.items() if not k.startswith(("NO_COLOR", "CLICOLOR"))}
    env.pop("FORCE_COLOR", None)
    dist = tmp_path / "dist"
    built = _run(sys.executable, "-m", "build", "--outdir", dist, ROOT, cwd=tmp_path, env=env)
    assert built.returncode == 0, built.stderr
    (wheel,) = dist.glob("colorsupport-*.whl")
    (sdist,) = dist.glob("colorsupport-*.tar.gz")
    names = zipfile.ZipFile(wheel).namelist()
    assert "colorsupport/py.typed" in names
    assert "colorsupport/__main__.py" in names
    assert any(name.endswith("/licenses/LICENSE") for name in names)
    assert not any(name.startswith("tests/") for name in names)
    assert not any("__pycache__" in name or name.endswith(".pyc") for name in names)
    listing = _run(sys.executable, "-m", "tarfile", "-l", sdist, cwd=tmp_path, env=env).stdout
    assert "IMPROVEMENTS-round" not in listing
    assert "tests/upstream/MANIFEST.json" in listing
    assert "supports-color.js" not in listing
    assert "no-color.md" not in listing
    assert "tests/test_upstream.py" in listing
    assert "scripts/fetch_upstream.py" in listing
    assert "GUIDE.md" in listing and "LICENSE" in listing
    assert "CERT-1.0-REPORT" not in listing
    assert "__pycache__" not in listing and ".pytest_cache" not in listing

    env_dir = tmp_path / "venv"
    venv.create(env_dir, with_pip=True)
    bindir = env_dir / ("Scripts" if sys.platform == "win32" else "bin")
    python = bindir / "python"
    work = tmp_path / "work"
    work.mkdir()
    old_output = ""
    if upgrade:
        installed = _run(
            python, "-m", "pip", "install", "-q", "colorsupport==0.1.0", cwd=work, env=env
        )
        assert installed.returncode == 0, installed.stderr
        previous = _run(python, "-I", "-c", SNAPSHOT, cwd=work, env=env)
        assert previous.returncode == 0, previous.stderr
        old_output = previous.stdout
        changes = _run(python, "-I", "-c", CHANGES, cwd=work, env=env)
        assert changes.returncode == 0, changes.stderr
        bad = _run(python, "-m", "colorsupport", "--when", "secret-token", cwd=work, env=env)
        assert bad.returncode == 2 and "secret-token" in bad.stderr
    installed = _run(python, "-m", "pip", "install", "-q", wheel, cwd=tmp_path, env=env)
    assert installed.returncode == 0, installed.stderr

    # Run from an empty folder so the source tree cannot shadow the install.
    result = _run(python, "-I", "-c", PROGRAM, cwd=work, env=env)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "e2e ok"
    if upgrade:
        current = _run(python, "-I", "-c", SNAPSHOT, cwd=work, env=env)
        assert current.returncode == 0, current.stderr
        assert current.stdout == old_output
        changes = _run(python, "-I", "-c", CHANGES, cwd=work, env=env)
        assert changes.returncode == 0, changes.stderr
        checked = _run(python, "-m", "pip", "check", cwd=work, env=env)
        assert checked.returncode == 0, checked.stdout + checked.stderr

    script = bindir / ("colorsupport.exe" if sys.platform == "win32" else "colorsupport")
    piped = _run(script, "--json", cwd=work, env=env)
    assert json.loads(piped.stdout) == {
        "level": "none",
        "colors": 0,
        "reason": "the stream is not a terminal",
    }
    forced = _run(python, "-m", "colorsupport", cwd=work, env={**env, "FORCE_COLOR": "2"})
    assert forced.stdout == "256: FORCE_COLOR=2 asks for 256 colors\n"
    assert _run(script, "--check", "16", cwd=work, env=env).returncode == 1
    assert _run(script, "--check", "8", cwd=work, env=env).returncode == 2
    assert _run(script, "--when", "never", "--check", "none", cwd=work, env=env).returncode == 0
    stderr = _run(script, "--stderr", "--json", cwd=work, env={**env, "FORCE_COLOR": "3"})
    assert stderr.returncode == 0 and json.loads(stderr.stdout)["level"] == "truecolor"
    bad = _run(script, "--when", "secret-token", cwd=work, env=env)
    assert bad.returncode == 2 and "secret-token" not in bad.stderr

    help_env = {**env, "FORCE_COLOR": "3"}
    for command in ((script,), (python, "-I", "-m", "colorsupport")):
        help_out = _run(*command, "--help", cwd=work, env=help_env)
        assert help_out.returncode == 0 and "usage: colorsupport" in help_out.stdout
        assert "\x1b" not in help_out.stdout and not help_out.stderr
        invalid = _run(*command, "--bogus", cwd=work, env=help_env)
        assert invalid.returncode == 2 and "usage: colorsupport" in invalid.stderr
        assert "\x1b" not in invalid.stderr and "--bogus" not in invalid.stderr
        for args, target, status in (
            ([], "stdout", 0),
            (["--json"], "stdout", 0),
            (["--help"], "stdout", 0),
            (["--bogus"], "stderr", 2),
        ):
            reader, writer = os.pipe()
            os.close(reader)
            with os.fdopen(writer, "wb") as pipe:
                closed = subprocess.run(
                    [*command, *args],
                    cwd=work,
                    env=help_env,
                    check=False,
                    timeout=30,
                    stdout=pipe if target == "stdout" else subprocess.PIPE,
                    stderr=pipe if target == "stderr" else subprocess.PIPE,
                )
            assert closed.returncode == status, (command, args, closed)
            assert not closed.stdout and not closed.stderr
