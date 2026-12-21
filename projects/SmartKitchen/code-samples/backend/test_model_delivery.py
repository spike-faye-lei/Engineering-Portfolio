"""Tests for the sanitized model-delivery example (stdlib + pytest only)."""
from __future__ import annotations

import os
import sys
import hashlib
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model_delivery import (  # noqa: E402
    ArtifactError,
    ArtifactNotFound,
    InvalidArtifactName,
    read_manifest_exact,
    resolve_artifact,
    sha256_file,
)


@pytest.fixture()
def model_root(tmp_path: Path) -> Path:
    root = tmp_path / "models"
    version = root / "2026121901"
    version.mkdir(parents=True)
    (version / "dish25.param").write_bytes(b"param-data")
    (version / "dish25.bin").write_bytes(b"binary-model-data")
    (root / "manifest.json").write_bytes(b'{ "version" : "x",\n  "files" : [] }\n')
    return root


def test_valid_artifact_is_resolved_inside_root(model_root: Path) -> None:
    path = resolve_artifact(model_root, "2026121901", "dish25.bin")
    assert path == (model_root / "2026121901" / "dish25.bin").resolve()
    assert path.read_bytes() == b"binary-model-data"


@pytest.mark.parametrize(
    "version,name",
    [
        ("../", "manifest.json"),
        ("2026121901", "../manifest.json"),
        ("2026121901", "..\\manifest.json"),
        ("2026121901", ".hidden"),
        ("2026121901", "bad name.bin"),
        ("bad version", "dish25.bin"),
        ("2026121901/x", "dish25.bin"),
    ],
)
def test_invalid_names_are_rejected(model_root: Path, version: str, name: str) -> None:
    with pytest.raises(InvalidArtifactName):
        resolve_artifact(model_root, version, name)


def test_traversal_cannot_read_outside_file(model_root: Path, tmp_path: Path) -> None:
    (tmp_path / "outside.txt").write_text("outside-secret", encoding="utf-8")
    # Even if an attacker can place an allowlisted-looking target or symlink,
    # the resolved path must remain under the configured root.
    with pytest.raises(InvalidArtifactName):
        resolve_artifact(model_root, "..", "outside.txt")
    assert b"outside-secret" not in model_root.joinpath("manifest.json").read_bytes()


def test_symlink_escape_is_rejected(model_root: Path, tmp_path: Path) -> None:
    outside = tmp_path / "outside.bin"
    outside.write_bytes(b"not-a-model")
    link = model_root / "2026121901" / "link.bin"
    try:
        os.symlink(outside, link)
    except (OSError, NotImplementedError):
        pytest.skip("symlink creation is not permitted in this environment")
    with pytest.raises(ArtifactNotFound):
        resolve_artifact(model_root, "2026121901", "link.bin")


def test_manifest_is_returned_verbatim(model_root: Path) -> None:
    raw = read_manifest_exact(model_root)
    assert raw == b'{ "version" : "x",\n  "files" : [] }\n'
    # Deliberately non-canonical spacing proves no json.loads/json.dumps round-trip.
    assert raw.startswith(b'{ "version"')


def test_missing_artifact_and_manifest(model_root: Path) -> None:
    with pytest.raises(ArtifactNotFound):
        resolve_artifact(model_root, "2026121901", "missing.bin")
    with pytest.raises(ArtifactNotFound):
        read_manifest_exact(model_root / "nope")


def test_manifest_size_limit(model_root: Path) -> None:
    with pytest.raises(ArtifactError):
        read_manifest_exact(model_root, max_bytes=4)


def test_sha256_streams_file(model_root: Path) -> None:
    digest = sha256_file(model_root / "2026121901" / "dish25.bin")
    assert len(digest) == 64
    assert digest == hashlib.sha256(b"binary-model-data").hexdigest()
