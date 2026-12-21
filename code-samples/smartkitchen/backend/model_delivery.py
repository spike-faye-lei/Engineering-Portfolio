"""Safe model-artifact lookup — sanitized teaching example.

Adapted from the private project's path-containment and raw-manifest rules.
This file is not the production endpoint and contains no real manifest data.

Two small invariants matter in the real system:

1. A caller-supplied version/name must never be able to escape the model root.
   We validate a simple allowlist *and* check the fully resolved path, which
   also covers symlinks.
2. A signed manifest must be returned byte-for-byte. Re-serialising JSON can
   change whitespace/key order and silently break the client's signature or
   SHA-256 scope.

This example has no FastAPI/SQLite dependency, so it can be reviewed and
tested without the project environment.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

_VERSION_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$")
_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
DEFAULT_MAX_MANIFEST_BYTES = 1 * 1024 * 1024  # 1 MiB is ample for this metadata


class ArtifactError(LookupError):
    """Base error for lookup failures; callers may map this to HTTP 404."""


class InvalidArtifactName(ArtifactError):
    """A version/file name is outside the small allowlist."""


class ArtifactNotFound(ArtifactError):
    """The artifact does not exist inside the configured root."""


def _resolve_inside(root: Path, *parts: str) -> Path:
    """Resolve *parts* beneath *root* and reject anything that escapes it."""
    base = Path(root).resolve()
    target = base.joinpath(*parts).resolve()
    try:
        target.relative_to(base)
    except ValueError as exc:
        raise ArtifactNotFound("artifact is outside the model root") from exc
    if target == base:
        raise ArtifactNotFound("artifact must name a file")
    return target


def resolve_artifact(root: Path, version: str, name: str) -> Path:
    """Return a regular file for a valid version/name pair, else raise.

    Rejects traversal, nested paths, hidden names, spaces, backslashes and
    symlink escapes. This is deliberately stricter than "no '..' in string".
    """
    if not _VERSION_RE.fullmatch(version) or not _NAME_RE.fullmatch(name):
        raise InvalidArtifactName("invalid model version or file name")
    target = _resolve_inside(root, version, name)
    if not target.is_file():
        raise ArtifactNotFound("model artifact not found")
    return target


def read_manifest_exact(root: Path, *, max_bytes: int = DEFAULT_MAX_MANIFEST_BYTES) -> bytes:
    """Return the on-disk manifest bytes without parsing or rewriting them."""
    path = _resolve_inside(root, "manifest.json")
    if not path.is_file():
        raise ArtifactNotFound("manifest not found")
    size = path.stat().st_size
    if size > max_bytes:
        raise ArtifactError("manifest exceeds the configured size limit")
    return path.read_bytes()


def sha256_file(path: Path, *, chunk_size: int = 1024 * 1024) -> str:
    """Stream a SHA-256 digest without loading a large artifact into memory."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()
