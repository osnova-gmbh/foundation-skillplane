"""Guarded, bounded reads for project inventory evidence."""

from __future__ import annotations

from contextlib import contextmanager
import os
from pathlib import Path, PurePosixPath
import re
import stat


MAX_FILE = 96 * 1024
SECRET = re.compile(
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"
    r"|\b(?:gh[pousr]_|github_pat_|sk-(?:proj-|ant-)?|xox[baprs]-)[a-z0-9_-]{10,}"
    r"|\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"
    r"|\b(?:bearer|basic)[ \t]+[a-z0-9._+/=~-]{12,}"
    r"|\beyJ[a-z0-9_-]+\.[a-z0-9_-]+\.[a-z0-9_-]+"
    r"|\b(?:[a-z_][a-z0-9_.-]*)?"
    r"(?:token|secret|password|passwd|cookie|api[_-]?key|access[_-]?key|private[_-]?key)"
    r"""["']?\s*[:=]\s*["']?[a-z0-9._+/-]{8,}"""
    r"|https?://[^\s/:@]+:[^\s/:@]+@",
    re.IGNORECASE | re.ASCII,
)
PRIVATE_PATH = re.compile(
    r"(?:^|[._-])(?:auth|credentials?|creds?|secrets?|tokens?|passwords?|passwd|"
    r"keystore|service[-_]account|transcripts?|sessions?)(?:[._-]|$)",
    re.IGNORECASE | re.ASCII,
)
SKIP_PARTS = {
    ".git", ".hg", ".svn", ".ssh", ".aws", ".gnupg", ".factory-local", ".cache", ".venv",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox", "__pycache__", "venv", "node_modules",
    "vendor", "vendored", "dist", "build", "_build", "target", "coverage", "artifacts", "logs",
    "pilot-runs", "workspaces", "recordings",
}
SKIP_SUFFIXES = {
    ".pem", ".key", ".p12", ".pfx", ".sqlite", ".sqlite3", ".db", ".jsonl", ".log",
    ".zip", ".7z", ".gz", ".tar", ".rar", ".exe", ".dll", ".so", ".bin", ".pdf",
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp3", ".wav", ".mp4", ".docx", ".xlsx",
}


class Excluded(Exception):
    """An inventory candidate was withheld for a stated reason."""

    def __init__(self, reason: str, inspected_bytes: int = 0):
        super().__init__(reason)
        self.reason = reason
        self.inspected_bytes = inspected_bytes


def check_relative(name: str) -> tuple[str, ...]:
    path = PurePosixPath(name)
    if (
        not path.parts or len(name) > 300 or path.is_absolute() or name != path.as_posix()
        or any(c in name for c in "\\:") or any(ord(c) < 32 or ord(c) == 127 for c in name)
        or any(0xD800 <= ord(c) <= 0xDFFF for c in name)
        or any(p in {".", ".."} or p.endswith((".", " ")) for p in path.parts)
    ):
        raise Excluded("unsafe_path")
    for part in path.parts:
        value = part.casefold()
        if (
            value in SKIP_PARTS or value == ".env" or value.startswith((".env.", "id_rsa", "id_ed25519"))
            or PurePosixPath(value).suffix in SKIP_SUFFIXES or PRIVATE_PATH.search(value)
            or SECRET.search(part)
        ):
            raise Excluded("sensitive_or_generated")
    return path.parts


def _plain(info: os.stat_result) -> bool:
    return not stat.S_ISLNK(info.st_mode) and not (
        getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    )


def plain_directory(path: Path) -> bool:
    try:
        info = path.lstat()
        return _plain(info) and stat.S_ISDIR(info.st_mode)
    except OSError:
        return False


def _windows_path(fd: int) -> Path:
    import ctypes
    from ctypes import wintypes
    import msvcrt

    query = ctypes.WinDLL("kernel32", use_last_error=True).GetFinalPathNameByHandleW
    query.argtypes = (wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD)
    query.restype = wintypes.DWORD
    buffer = ctypes.create_unicode_buffer(32768)
    length = query(msvcrt.get_osfhandle(fd), buffer, len(buffer), 0)
    if not length or length >= len(buffer):
        raise Excluded("unsafe_path")
    name = buffer.value
    if name.startswith("\\\\?\\UNC\\"):
        name = "\\\\" + name[8:]
    elif name.startswith("\\\\?\\"):
        name = name[4:]
    return Path(name)


@contextmanager
def _open_regular(root: Path, parts: tuple[str, ...]):
    directories = []
    fd = None
    try:
        if os.name == "posix":
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            directories.append(os.open(root, flags))
            for part in parts[:-1]:
                directories.append(os.open(part, flags, dir_fd=directories[-1]))
            fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                         dir_fd=directories[-1])
        elif os.name == "nt":
            current = root
            for part in parts[:-1]:
                current /= part
                if not plain_directory(current):
                    raise Excluded("unsafe_path")
            path = current / parts[-1]
            before = path.lstat()
            if not _plain(before) or not stat.S_ISREG(before.st_mode):
                raise Excluded("unsafe_path")
            fd = os.open(path, os.O_RDONLY | os.O_BINARY)
            if _windows_path(fd) != path or not os.path.samestat(before, os.fstat(fd)):
                raise Excluded("unsafe_path")
        else:
            raise Excluded("unsupported_platform")
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise Excluded("unsafe_path")
        yield fd, info
    except OSError:
        raise Excluded("unavailable_or_unsafe") from None
    finally:
        if fd is not None:
            os.close(fd)
        for directory in reversed(directories):
            os.close(directory)


def read_text(root: Path, name: str, budget: int = MAX_FILE) -> tuple[str, int]:
    parts = check_relative(name)
    with _open_regular(root, parts) as (fd, info):
        if info.st_size > MAX_FILE:
            raise Excluded("oversized")
        if info.st_size > budget:
            raise Excluded("read_budget")
        with os.fdopen(fd, "rb", closefd=False) as f:
            raw = f.read(min(MAX_FILE, budget) + 1)
    if len(raw) > min(MAX_FILE, budget):
        raise Excluded("read_budget", len(raw))
    if any(byte < 32 and byte not in (9, 10, 13) or byte == 127 for byte in raw):
        raise Excluded("binary", len(raw))
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Excluded("binary", len(raw)) from None
    if SECRET.search(text):
        raise Excluded("suspected_secret", len(raw))
    return text, len(raw)
