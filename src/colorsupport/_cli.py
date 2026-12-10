"""The `colorsupport` command: print the detected level and reason, or check it."""

from __future__ import annotations

import argparse
import errno
import json
import os
import stat
import sys
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, NoReturn

from ._detect import detect
from ._level import ColorLevel

if TYPE_CHECKING:
    from _typeshed import SupportsWrite


def _closed_output(stream: SupportsWrite[str], error: ValueError | OSError) -> bool:
    if getattr(stream, "closed", False) is True:
        return True
    if not isinstance(error, OSError):
        return False
    if error.errno == errno.EPIPE or getattr(error, "winerror", None) in (109, 232):
        return True
    # The Windows CRT can report EINVAL when writing to a pipe with no reader.
    if sys.platform == "win32" and error.errno == errno.EINVAL:
        try:
            return stat.S_ISFIFO(os.fstat(stream.fileno()).st_mode)  # type: ignore[attr-defined]
        except (AttributeError, OSError, ValueError):
            pass
    return False


def _silence_at_exit(stream: SupportsWrite[str]) -> None:
    # Python flushes the real standard streams again at exit. Do not retry a failed write.
    if stream is not sys.__stdout__ and stream is not sys.__stderr__:
        return
    try:
        fd = stream.fileno()
        null = os.open(os.devnull, os.O_WRONLY)
        if null != fd:
            try:
                os.dup2(null, fd)
            finally:
                os.close(null)
    except (AttributeError, OSError, ValueError):
        pass


def _write(stream: SupportsWrite[str] | None, text: str) -> bool:
    if stream is None:
        return True
    try:
        stream.write(text)
        stream.flush()  # type: ignore[attr-defined]
    except (OSError, ValueError) as error:
        closed = _closed_output(stream, error)
        _silence_at_exit(stream)
        return closed
    return True


def _report_stdout_failure() -> None:
    _write(sys.stderr, "colorsupport: could not write standard output\n")


class _Parser(argparse.ArgumentParser):
    def _print_message(self, message: str | None, file: SupportsWrite[str] | None = None) -> None:
        if file is None:
            file = sys.stderr
        if message and not _write(file, message):
            if file is sys.stdout:
                _report_stdout_failure()
            raise SystemExit(2)

    def _get_formatter(self) -> argparse.HelpFormatter:
        if sys.version_info >= (3, 14):
            # Some 3.14 builds probe stdout before the parser passes on its color option.
            plain: dict[str, Any] = {"color": False}
            return argparse.HelpFormatter(self.prog, **plain)
        return super()._get_formatter()

    def error(self, message: str) -> NoReturn:
        # Parser diagnostics must not echo untrusted command-line values.
        super().error(
            "invalid arguments; --when expects auto, always, never; "
            "--check expected one of none, 16, 256, truecolor; see --help"
        )


def _parser() -> argparse.ArgumentParser:
    # Python 3.14 colors usage and help by the state of stdout, even when they go to stderr;
    # the command prints the same plain text on every Python instead.
    plain: dict[str, Any] = {"color": False} if sys.version_info >= (3, 14) else {}
    parser = _Parser(
        prog="colorsupport",
        description="Report how much color the terminal on stdout (or stderr) can show.",
        **plain,
    )
    parser.add_argument("--stderr", action="store_true", help="look at stderr, not stdout")
    parser.add_argument(
        "--when",
        choices=("auto", "always", "never"),
        default="auto",
        help="the --color choice of the calling program (default: auto)",
    )
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="print level, colors and reason")
    output.add_argument(
        "--check",
        metavar="LEVEL",
        # argparse turns the ValueError of an unknown level into a usage error (exit 2).
        type=ColorLevel.parse,
        help="print nothing; exit 0 if at least LEVEL (none, 16, 256, truecolor), else 1",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line and return its exit code."""
    args = _parser().parse_args(argv)
    stream = sys.stderr if args.stderr else sys.stdout
    found = detect(stream, when=args.when)
    if args.check is not None:
        return 0 if found.level >= args.check else 1
    if args.json:
        record = {"level": found.level.label, "colors": found.level.colors, "reason": found.reason}
        line = json.dumps(record)
    else:
        line = str(found)
    if not _write(sys.stdout, line + "\n"):
        _report_stdout_failure()
        return 2
    return 0
