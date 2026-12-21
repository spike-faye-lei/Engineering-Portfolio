"""Integrity and public-safety checks for the consolidated Engineering-Portfolio.

These tests validate the showcase artifact itself. They are not tests of the
original SmartKitchen or Hanlin Console systems.

Run from the repository root:

    python -m pytest tests/ -q -p no:cacheprovider
"""
from __future__ import annotations

import csv
import re
import struct
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
IGNORED = {".git", ".pytest_cache", "__pycache__", ".mypy_cache", ".ruff_cache", ".venv", "node_modules"}
ALLOWED_TOP = {
    "README.md", "README_EN.md", "COPYRIGHT.md", "THIRD_PARTY_NOTICES.md", "SECURITY.md",
    ".gitignore", ".gitattributes", "projects", "architecture", "benchmarks", "code-samples",
    "screenshots", "demos", "tests",
}
TEXT_SUFFIXES = {".md", ".py", ".mjs", ".svg", ".srt", ".csv", ".json", ".txt", ".yml", ".yaml"}
BINARY_SUFFIXES = {".png", ".gif", ".mp4"}
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_VIDEO_BYTES = 16 * 1024 * 1024
FORBIDDEN_METADATA_CHUNKS = {b"eXIf", b"tEXt", b"zTXt", b"iTXt", b"tIME", b"iCCP"}

# Only generic patterns. Deliberately no concrete account, organisation,
# repository slug, local directory or synthetic-label literals.
SENSITIVE_PATTERNS = [
    re.compile(r"@qq\.com\b", re.I),
    re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/](?![\\/])"),
    re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
]

REQUIRED = [
    "README.md", "README_EN.md", "COPYRIGHT.md", "THIRD_PARTY_NOTICES.md", "SECURITY.md",
    ".gitignore", ".gitattributes",
    "projects/SmartKitchen/README.md", "projects/SmartKitchen/README_EN.md",
    "projects/Multi-Agent/README.md", "projects/Multi-Agent/README_EN.md",
    "projects/Other-Projects/README.md", "projects/Other-Projects/README_EN.md",
    "architecture/README.md", "architecture/portfolio-overview.svg",
    "architecture/smartkitchen-system.svg", "architecture/smartkitchen-ai-decisions.svg",
    "architecture/hanlin-console-system.svg", "architecture/other-projects.svg",
    "benchmarks/README.md", "benchmarks/smartkitchen-model-evaluation.md",
    "benchmarks/smartkitchen-inference-performance.md", "benchmarks/hanlin-verification-evidence.md",
    "benchmarks/data/README.md", "benchmarks/data/smartkitchen_model_evaluation.csv",
    "benchmarks/data/smartkitchen_thread_profile.csv", "benchmarks/data/smartkitchen_cpu_runs.csv",
    "benchmarks/data/smartkitchen_encoder_cpu_cuda.csv", "benchmarks/data/smartkitchen_04ra_http.csv",
    "benchmarks/data/hanlin_test_runs.csv",
    "code-samples/README.md", "code-samples/smartkitchen/backend/model_delivery.py",
    "code-samples/smartkitchen/backend/test_model_delivery.py",
    "code-samples/smartkitchen/inference/recognizer_contract.py",
    "code-samples/smartkitchen/inference/test_recognizer_contract.py",
    "code-samples/smartkitchen/client/request_guard.mjs",
    "code-samples/smartkitchen/client/request_guard.test.mjs",
    "code-samples/hanlin/approval_policy.py", "code-samples/hanlin/test_approval_policy.py",
    "code-samples/hanlin/openai_sse.py", "code-samples/hanlin/test_openai_sse.py",
    "screenshots/README.md", "screenshots/portfolio-hero.svg",
    "screenshots/01-smartkitchen-today.png", "screenshots/02-smartkitchen-on-device-recognition.png",
    "screenshots/03-smartkitchen-nutrition-history.png", "screenshots/04-smartkitchen-guided-cooking.png",
    "screenshots/05-smartkitchen-cooking-timer.png", "screenshots/06-smartkitchen-ncnn-emulator-panel.png",
    "screenshots/07-hanlin-console-synthetic-demo.png",
    "demos/README.md", "demos/engineering-portfolio-walkthrough.mp4", "demos/demo-poster.png",
    "demos/preview.gif", "demos/captions.en.srt", "demos/captions.zh.srt",
    "tests/test_portfolio_integrity.py",
]


def all_repo_files() -> list[Path]:
    files = []
    for p in ROOT.rglob("*"):
        if p.is_file() and not (set(p.parts) & IGNORED):
            files.append(p)
    return sorted(files)


def text_files() -> list[Path]:
    return [
        p for p in all_repo_files()
        if p.suffix.lower() in TEXT_SUFFIXES or p.name in {".gitignore", ".gitattributes"}
    ]


def read_text(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def test_required_files_exist() -> None:
    for rel in REQUIRED:
        assert (ROOT / rel).is_file(), f"missing required file: {rel}"
    assert not (ROOT / "LICENSE").exists(), "portfolio is all-rights-reserved; no open-source LICENSE"


def test_top_level_structure_and_whitelist() -> None:
    assert {p.name for p in ROOT.iterdir() if p.name not in IGNORED} == ALLOWED_TOP
    for p in all_repo_files():
        rel = p.relative_to(ROOT)
        assert rel.parts[0] in ALLOWED_TOP, f"unexpected top-level entry: {rel}"
        assert not p.is_symlink(), f"symlink not allowed: {rel}"
        assert p.stat().st_size <= (MAX_VIDEO_BYTES if p.suffix == ".mp4" else MAX_FILE_BYTES), f"file too large: {rel}"
        assert p.suffix.lower() in (TEXT_SUFFIXES | BINARY_SUFFIXES) or p.name in {".gitignore", ".gitattributes"}, f"unexpected file type: {rel}"


def test_sensitive_patterns_absent() -> None:
    warnings = []
    for p in text_files():
        rel = p.relative_to(ROOT).as_posix()
        if rel.endswith("tests/test_portfolio_integrity.py"):
            continue  # contains only the generic detection patterns themselves
        s = read_text(p)
        for pat in SENSITIVE_PATTERNS:
            for m in pat.finditer(s):
                warnings.append(f"{rel}: pattern {pat.pattern[:30]} at {m.start()}")
    assert not warnings, "\n".join(warnings)


def test_no_model_weight_data_or_archive_files() -> None:
    forbidden = {".pt", ".pth", ".onnx", ".bin", ".param", ".npy", ".db", ".sqlite", ".sqlite3", ".zip", ".tar", ".gz", ".7z", ".pem", ".key", ".p12", ".jks"}
    for p in all_repo_files():
        assert p.suffix.lower() not in forbidden, f"forbidden artifact type: {p.relative_to(ROOT)}"


def _links_from_markdown(text: str) -> list[str]:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    targets = re.findall(r"!?\[[^\]\n]*\]\(([^)\n]+)\)", text)
    targets += re.findall(r"""(?:src|href)\s*=\s*["']([^"']+)["']""", text)
    return targets


def test_relative_links_and_media_exist() -> None:
    bad = []
    for p in ROOT.rglob("*.md"):
        if set(p.parts) & IGNORED:
            continue
        s = read_text(p)
        for raw in _links_from_markdown(s):
            target = raw.strip().strip("<>").split()[0]
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = target.split("#", 1)[0].split("?", 1)[0]
            if not target:
                continue
            if not (p.parent / target).resolve().exists():
                bad.append(f"{p.relative_to(ROOT).as_posix()} -> {raw}")
    assert not bad, "\n".join(bad)


def test_external_links_are_only_the_public_profile() -> None:
    allowed = {"https://github.com/spike-faye-lei"}
    for rel in ["README.md", "README_EN.md", "COPYRIGHT.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md",
                "projects/Other-Projects/README.md", "projects/Other-Projects/README_EN.md",
                "architecture/README.md", "benchmarks/README.md", "benchmarks/data/README.md",
                "code-samples/README.md", "screenshots/README.md", "demos/README.md"]:
        s = read_text(ROOT / rel)
        for raw in _links_from_markdown(s):
            target = raw.strip().strip("<>").split()[0]
            if target.startswith(("http://", "https://")):
                assert target.rstrip("/") in allowed, f"unexpected external link in {rel}: {target}"


def test_bilingual_readmes_share_key_numbers() -> None:
    zh = read_text(ROOT / "README.md")
    en = read_text(ROOT / "README_EN.md")
    for s in (zh, en):
        for anchor in ["93.76", "2,511", "2,678", "92.27", "98.66", "24 / 25", "1 / 25",
                       "160.41", "207.95", "85.10", "65.52", "258.47", "272.89",
                       "58 passed", "6 passed", "dsh-harmonyos-arkts", "dsh-draft-counter",
                       "portfolio-hero.svg", "engineering-portfolio-walkthrough.mp4"]:
            assert anchor in s, f"missing bilingual anchor {anchor!r}"
        assert "not an autonomous planner" in s or "不是自主 planner" in s
        assert "Do not" not in s or "does not" in s or "不包含" in s
    for s in (zh, en):
        assert "COPYRIGHT.md" in s and "THIRD_PARTY_NOTICES.md" in s
        assert "github.com/spike-faye-lei/Engineering-Portfolio" in s


def test_screenshots_dimensions_and_png_chunks() -> None:
    dims = {
        "01-smartkitchen-today.png": (280, 620),
        "02-smartkitchen-on-device-recognition.png": (280, 620),
        "03-smartkitchen-nutrition-history.png": (280, 620),
        "04-smartkitchen-guided-cooking.png": (280, 620),
        "05-smartkitchen-cooking-timer.png": (280, 620),
        "06-smartkitchen-ncnn-emulator-panel.png": (224, 496),
        "07-hanlin-console-synthetic-demo.png": (1440, 900),
    }
    for name, expected in dims.items():
        p = ROOT / "screenshots" / name
        raw = p.read_bytes()
        assert raw[:8] == b"\x89PNG\r\n\x1a\n"
        pos = 8
        chunks = []
        while pos < len(raw):
            (length,) = struct.unpack(">I", raw[pos:pos + 4])
            kind = raw[pos + 4:pos + 8]
            chunks.append(kind)
            pos += 12 + length
            if kind == b"IEND":
                break
        assert pos == len(raw), f"trailing bytes in {name}"
        assert not (set(chunks) & FORBIDDEN_METADATA_CHUNKS), f"metadata chunk in {name}: {set(chunks) & FORBIDDEN_METADATA_CHUNKS}"
        assert raw[:8] == b"\x89PNG\r\n\x1a\n" and chunks[0] == b"IHDR"
        assert struct.unpack(">II", raw[16:24]) == expected, f"{name}: dimensions changed"


def test_poster_and_gif() -> None:
    poster = ROOT / "demos" / "demo-poster.png"
    raw = poster.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    assert raw[12:16] == b"IHDR" and struct.unpack(">II", raw[16:24]) == (1280, 720)
    for chunk in [b"eXIf", b"tEXt", b"zTXt", b"iTXt", b"tIME", b"iCCP"]:
        assert chunk not in raw, f"metadata chunk in poster: {chunk!r}"
    gif = (ROOT / "demos" / "preview.gif").read_bytes()
    assert gif[:6] in (b"GIF87a", b"GIF89a")
    assert struct.unpack("<HH", gif[6:10]) == (960, 540)
    assert gif.count(b"\x21\xf9\x04") == 8, "expected eight GIF frames"


def test_video_container_and_captions() -> None:
    video = ROOT / "demos" / "engineering-portfolio-walkthrough.mp4"
    raw = video.read_bytes()
    assert len(raw) > 2_000_000 and len(raw) < MAX_VIDEO_BYTES
    assert raw[4:8] == b"ftyp", "not an MP4 container"
    assert b"moov" in raw[:2_000_000], "moov atom not found near start"
    assert b"mdat" in raw
    en = read_text(ROOT / "demos" / "captions.en.srt")
    zh = read_text(ROOT / "demos" / "captions.zh.srt")
    assert en.count("-->") == zh.count("-->") == 10
    for s in (en, zh):
        for anchor in ["93.76", "92.27", "24/25", "1/25", "187", "186", "185", "dsh-harmonyos-arkts", "dsh-draft-counter"]:
            assert anchor in s, f"caption missing {anchor}"
    assert en.strip().endswith("github.com/spike-faye-lei/Engineering-Portfolio")


def test_svgs_have_no_active_content() -> None:
    forbidden = [
        re.compile(r"<script\b", re.I), re.compile(r"<foreignObject\b", re.I),
        re.compile(r"\son[a-z]+\s*=", re.I), re.compile(r"javascript\s*:", re.I),
        re.compile(r"<iframe\b", re.I), re.compile(r"<object\b", re.I), re.compile(r"<embed\b", re.I),
        re.compile(r"""href\s*=\s*["']\s*(?:https?:|data:)""", re.I),
    ]
    for p in ROOT.rglob("*.svg"):
        if set(p.parts) & IGNORED:
            continue
        s = read_text(p)
        assert s.lstrip().startswith("<svg"), f"unexpected SVG root: {p.relative_to(ROOT)}"
        for pat in forbidden:
            assert not pat.search(s), f"active content in {p.relative_to(ROOT)}: {pat.pattern}"


def _csv(name: str) -> list[dict[str, str]]:
    with (ROOT / "benchmarks" / "data" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_csv_shape_and_key_values() -> None:
    model = _csv("smartkitchen_model_evaluation.csv")
    assert len(model) == 20
    by_id = {r["id"]: r for r in model}
    assert by_id["ME01"]["value"] == "93.76" and by_id["ME01"]["n"] == "2678"
    assert by_id["ME04"]["value"] == "92.27" and by_id["ME04"]["model_or_path"] == "student_v10_mobilenetv3_large"
    assert by_id["ME04"]["scope"].startswith("PC evaluation")
    assert by_id["ME11"]["value"] == "24" and by_id["ME13"]["value"] == "1"
    assert by_id["ME13"]["status"] == "rejected"
    assert by_id["ME14"]["value"] == "0.503" and by_id["ME15"]["value"] == "0.364"
    assert by_id["ME16"]["value"] == "0.0077"
    assert by_id["ME17"]["value"] == "12.0"
    assert by_id["ME19"]["value"] == "74.44" and by_id["ME20"]["status"] == "abandoned"

    threads = {r["threads"]: r for r in _csv("smartkitchen_thread_profile.csv")}
    assert threads["4"]["mean_ms"] == "160.41" and threads["4"]["load_s"] == "10.46"
    assert threads["24"]["mean_ms"] == "207.95" and threads["24"]["load_s"] == "8.03"
    assert threads["4"]["scope"].startswith("Same one-run profiling")
    cpu = {r["run"]: r for r in _csv("smartkitchen_cpu_runs.csv")}
    assert cpu["B"]["load_s"] == "85.10" and cpu["C"]["load_s"] == "65.52"
    assert cpu["B"]["mean_ms"] == "258.47" and cpu["C"]["mean_ms"] == "272.89"
    enc = {r["device"]: r for r in _csv("smartkitchen_encoder_cpu_cuda.csv")}
    assert enc["CPU"]["subsequent_mean_ms"] == "69.33"
    assert enc["CUDA_RTX_4060_Laptop"]["subsequent_mean_ms"] == "5.65"
    assert enc["CUDA_RTX_4060_Laptop"]["min_cosine_similarity_vs_cpu"] == "0.999648"
    http = _csv("smartkitchen_04ra_http.csv")
    assert len(http) == 5 and http[0]["server_mean_ms"] == "276.4" and http[4]["server_mean_ms"] == "4.0"
    han = {r["run_id"]: r for r in _csv("hanlin_test_runs.csv")}
    assert len(han) == 3
    assert han["default_env_isolated_audit_copy"]["passed"] == "185"
    assert han["default_env_isolated_audit_copy"]["failed"] == "1"
    assert han["expected_model_dir_isolated_audit_copy"]["passed"] == "186"
    assert han["expected_model_dir_isolated_audit_copy"]["skipped"] == "1"
    assert han["patched_portability_isolated_copy"]["passed"] == "186"
    assert all(r["notes"] for r in han.values())


def test_selected_code_matches_subproject_copies() -> None:
    pairs = [
        ("code-samples/smartkitchen/backend/model_delivery.py", "projects/SmartKitchen/code-samples/backend/model_delivery.py"),
        ("code-samples/smartkitchen/inference/recognizer_contract.py", "projects/SmartKitchen/code-samples/inference/recognizer_contract.py"),
        ("code-samples/smartkitchen/client/request_guard.mjs", "projects/SmartKitchen/code-samples/client/request_guard.mjs"),
        ("code-samples/hanlin/approval_policy.py", "projects/Multi-Agent/code-samples/orchestration/approval_policy.py"),
        ("code-samples/hanlin/openai_sse.py", "projects/Multi-Agent/code-samples/orchestration/openai_sse.py"),
    ]
    for root_rel, sub_rel in pairs:
        assert (ROOT / root_rel).read_bytes() == (ROOT / sub_rel).read_bytes(), root_rel


def test_no_venv_or_cache_artifacts_tracked() -> None:
    for p in all_repo_files():
        assert not any(part in IGNORED for part in p.parts), f"cache artifact: {p.relative_to(ROOT)}"
        assert p.suffix not in {".pyc", ".pyo"}, f"bytecode artifact: {p.relative_to(ROOT)}"
