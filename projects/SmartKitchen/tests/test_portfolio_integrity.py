"""Public-safety and integrity checks for this portfolio (stdlib + pytest only).

These tests validate the showcase artifact itself. They do not test SmartKitchen's
private product code. Run from the repository root:

    python -m pytest tests/ -q
"""
from __future__ import annotations

import re
import struct
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".md", ".py", ".mjs", ".svg"}
ALLOWED_SUFFIXES = TEXT_SUFFIXES | {".png"}
ALLOWED_TOP = {
    ".gitignore", ".gitattributes", "README.md", "README_EN.md", "COPYRIGHT.md", "SECURITY.md",
    "THIRD_PARTY_NOTICES.md", "docs", "benchmarks", "assets", "code-samples", "tests",
}
FORBIDDEN_METADATA_CHUNKS = {b"eXIf", b"tEXt", b"zTXt", b"iTXt", b"tIME", b"iCCP"}
SENSITIVE_PATTERNS = [
    re.compile(r"@qq\.com", re.I),
    re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/](?![\\/])"),
    re.compile(r"\bsk-[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
]


def all_repo_files() -> list[Path]:
    files = []
    for p in ROOT.rglob("*"):
        ignored = {".git", ".pytest_cache", "__pycache__", ".mypy_cache", ".ruff_cache", ".venv", "node_modules"}
        if p.is_file() and not (set(p.parts) & ignored):
            files.append(p)
    return sorted(files)


def text_files() -> list[Path]:
    return [p for p in all_repo_files() if p.suffix.lower() in TEXT_SUFFIXES or p.name == ".gitignore"]


def read_text(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def test_required_files_exist() -> None:
    required = [
        "README.md", "README_EN.md", "COPYRIGHT.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md",
        ".gitignore", "docs/architecture.md", "docs/technical-overview.md", "docs/ai-engineering.md",
        "docs/edge-cloud-design.md", "docs/engineering-workflow.md", "docs/project-status.md",
        "benchmarks/inference-performance.md", "benchmarks/model-evaluation.md",
        "benchmarks/test-methodology.md", "assets/diagrams/system-architecture.svg",
        "assets/diagrams/ai-model-decisions.svg", "assets/screenshots/README.md",
        "code-samples/README.md", "tests/test_portfolio_integrity.py",
    ]
    for rel in required:
        assert (ROOT / rel).is_file(), f"missing required file: {rel}"


def test_file_whitelist() -> None:
    for p in all_repo_files():
        rel = p.relative_to(ROOT)
        assert rel.parts[0] in ALLOWED_TOP, f"unexpected top-level entry: {rel}"
        assert p.suffix.lower() in ALLOWED_SUFFIXES or p.name in {".gitignore", ".gitattributes"}, f"unexpected file type: {rel}"
        assert not p.is_symlink(), f"symlink not allowed: {rel}"
        assert p.stat().st_size < 3_000_000, f"suspiciously large file: {rel}"


def test_no_sensitive_patterns_in_text() -> None:
    hits = []
    for p in text_files():
        content = read_text(p)
        for rx in SENSITIVE_PATTERNS:
            if rx.search(content):
                hits.append((str(p.relative_to(ROOT)), rx.pattern))
    assert not hits, f"sensitive pattern matches: {hits}"


def _markdown_targets(md: str) -> list[str]:
    # Do not parse examples inside fenced code blocks.
    md = re.sub(r"```.*?```", "", md, flags=re.S)
    targets = re.findall(r"!?\[[^\]\n]*\]\(([^)\n]+)\)", md)
    targets += re.findall(r'(?:src|href)="([^"]+)"', md)
    return targets


def test_all_relative_links_resolve() -> None:
    broken: list[tuple[str, str]] = []
    md_files = [p for p in all_repo_files() if p.suffix.lower() == ".md"]
    for p in md_files:
        for raw in _markdown_targets(read_text(p)):
            target = raw.strip().strip("<>").split()[0]
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            resolved = (p.parent / target).resolve()
            try:
                resolved.relative_to(ROOT.resolve())
            except ValueError:
                broken.append((str(p.relative_to(ROOT)), raw))
                continue
            if not resolved.exists():
                broken.append((str(p.relative_to(ROOT)), raw))
    assert not broken, f"broken/escaping relative links: {broken}"


def test_pngs_have_no_metadata_chunks() -> None:
    pngs = [p for p in all_repo_files() if p.suffix.lower() == ".png"]
    assert pngs, "expected reviewed screenshots"
    for p in pngs:
        data = p.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n", f"not a PNG: {p}"
        pos = 8
        chunks = []
        while pos + 8 <= len(data):
            length = struct.unpack(">I", data[pos:pos + 4])[0]
            kind = data[pos + 4:pos + 8]
            chunks.append(kind)
            pos += 12 + length
            if kind == b"IEND":
                break
        assert chunks and chunks[-1] == b"IEND", f"incomplete PNG: {p}"
        bad = [c for c in chunks if c in FORBIDDEN_METADATA_CHUNKS]
        assert not bad, f"metadata chunks {bad} in {p.relative_to(ROOT)}"


def test_svgs_have_no_active_content() -> None:
    svgs = [p for p in all_repo_files() if p.suffix.lower() == ".svg"]
    assert svgs, "expected original diagrams"
    for p in svgs:
        s = read_text(p)
        assert "<script" not in s.lower(), f"script in {p.name}"
        assert "<foreignObject" not in s, f"foreignObject in {p.name}"
        assert "javascript:" not in s.lower(), f"javascript URI in {p.name}"
        assert "<!ENTITY" not in s, f"entity in {p.name}"
        assert not re.search(r"\son[a-z]+\s*=", s, re.I), f"event handler in {p.name}"
        assert 'xlink:href="http' not in s and 'href="http' not in s.replace("http://www.w3.org/2000/svg", ""), f"external href in {p.name}"


def test_bilingual_key_claims_are_present() -> None:
    zh = read_text(ROOT / "README.md")
    en = read_text(ROOT / "README_EN.md")
    for token in ["93.76", "92.27", "206", "192", "24 / 25", "INT8", "COPYRIGHT.md"]:
        assert token in zh, f"README.md missing expected anchor: {token}"
    for token in ["93.76", "92.27", "206", "192", "24 / 25", "INT8", "COPYRIGHT.md"]:
        assert token in en, f"README_EN.md missing expected anchor: {token}"
    assert "未部署" in zh and "not deployed" in en.lower()


def test_screenshot_manifest_matches_files() -> None:
    shot_dir = ROOT / "assets" / "screenshots"
    expected = {
        "01-today.png", "02-on-device-recognition.png", "03-nutrition-history.png",
        "04-guided-cooking.png", "05-cooking-timer.png", "README.md",
    }
    actual = {p.name for p in shot_dir.iterdir() if p.is_file()}
    assert actual == expected
    evidence = ROOT / "benchmarks" / "evidence" / "ncnn-emulator-panel.png"
    assert evidence.is_file() and evidence.stat().st_size > 10_000
