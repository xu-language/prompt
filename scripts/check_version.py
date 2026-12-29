#!/usr/bin/env python3
"""Verify Prompt version alignment across metadata, CLI entrypoints, and standalone boundary invariants."""
from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    errors: list[str] = []

    xu_xun = (ROOT / "xu.xun").read_text(encoding="utf-8")
    m_ver = re.search(r'^version:\s*!ver\s+([^\s]+)$', xu_xun, re.MULTILINE)
    m_xu = re.search(r'^xu:\s*!ver\s+([^\s]+)$', xu_xun, re.MULTILINE)
    if not m_ver:
        errors.append("xu.xun: missing `version: !ver X.Y.Z`")
        ver = ""
    else:
        ver = m_ver.group(1)
    if not m_xu:
        errors.append("xu.xun: missing `xu: !ver A.B.C`")
        xu_ver = ""
    else:
        xu_ver = m_xu.group(1)

    version_file = ROOT / "VERSION"
    if not version_file.is_file():
        errors.append("VERSION: missing file")
    else:
        fver = version_file.read_text(encoding="utf-8").strip()
        if ver and fver != ver:
            errors.append(f"VERSION: {fver!r} != xu.xun {ver!r}")

    for readme_name in ("README.md", "README.zh-CN.md"):
        rpath = ROOT / readme_name
        if not rpath.is_file():
            errors.append(f"{readme_name}: missing file")
        else:
            rtext = rpath.read_text(encoding="utf-8")
            if "REFERENCES.md" not in rtext:
                errors.append(f"{readme_name}: missing link to REFERENCES.md")
            if "LICENSE" not in rtext:
                errors.append(f"{readme_name}: missing reference to LICENSE")

    manifest = (ROOT / "manifest.xun").read_text(encoding="utf-8")
    m_man = re.search(r'^version\s*=\s*"([^"]+)"', manifest, re.MULTILINE)
    if not m_man:
        errors.append('manifest.xun: missing `version = "..."`')
    elif ver and m_man.group(1) != ver:
        errors.append(f"manifest.xun: version {m_man.group(1)!r} != xu.xun {ver!r}")

    core_prim = (ROOT / "core" / "primitives.xu").read_text(encoding="utf-8")
    m_cver = re.search(r'pub const PROMPT_VERSION\s*=\s*"([^"]+)"', core_prim)
    if not m_cver:
        errors.append('core/primitives.xu: missing `pub const PROMPT_VERSION = "..."`')
    elif ver and m_cver.group(1) != ver:
        errors.append(f"core/primitives.xu: PROMPT_VERSION {m_cver.group(1)!r} != xu.xun {ver!r}")

    # Enforce 100% standalone repository boundary (zero ../xuos coupling)
    scan_paths: list[Path] = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if rel.parts[0] in {".git", "build", "scripts"}:
            continue
        if p.suffix == ".xu" or rel.name in {"xu.xun", "manifest.xun", "Makefile"}:
            scan_paths.append(p)

    for p in sorted(scan_paths):
        text = p.read_text(encoding="utf-8", errors="ignore")
        if "../xuos" in text or "..\\xuos" in text:
            errors.append(f"{p.relative_to(ROOT)}: forbidden external ../xuos reference found")

    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    print(f"PASS: Prompt version {ver} (xu {xu_ver}) and standalone boundary verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
