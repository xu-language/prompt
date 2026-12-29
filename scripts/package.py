#!/usr/bin/env python3
"""Package Prompt (prompt + xush), assets, macOS Prompt.app, and XUOS bundles cleanly."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]

TARGET_BINS = {
    "macos-arm64": ("prompt", "build/prompt-macos-arm64", "xush", "build/xush-macos-arm64"),
    "macos-x64": ("prompt", "build/prompt-macos-x64", "xush", "build/xush-macos-x64"),
    "linux-x64": ("prompt", "build/prompt-linux-x64", "xush", "build/xush-linux-x64"),
    "linux-arm64": ("prompt", "build/prompt-linux-arm64", "xush", "build/xush-linux-arm64"),
    "linux-riscv64": ("prompt", "build/prompt-linux-riscv64", "xush", "build/xush-linux-riscv64"),
    "linux-loongarch64": ("prompt", "build/prompt-linux-loongarch64", "xush", "build/xush-linux-loongarch64"),
    "windows-x64": ("prompt.exe", "build/prompt-windows-x64.exe", "xush.exe", "build/xush-windows-x64.exe"),
    "windows-arm64": ("prompt.exe", "build/prompt-windows-arm64.exe", "xush.exe", "build/xush-windows-arm64.exe"),
    "xuos-x64": ("prompt.xex", "build/prompt.xex", "", ""),
    "xuos-arm64": ("prompt-arm64.xex", "build/prompt-arm64.xex", "", ""),
}

TARGET_LABELS = {
    "macos-arm64": "macOS Apple Silicon (arm64)",
    "macos-x64": "macOS Intel (x86_64)",
    "linux-x64": "Linux x86_64",
    "linux-arm64": "Linux AArch64 (arm64)",
    "linux-riscv64": "Linux RISC-V 64 (riscv64)",
    "linux-loongarch64": "Linux LoongArch64 (loongarch64)",
    "windows-x64": "Windows x86_64",
    "windows-arm64": "Windows ARM64",
    "xuos-x64": "XUOS x86_64 (.xex)",
    "xuos-arm64": "XUOS AArch64 (.xex)",
}


def host_target() -> str:
    sys_map = {"Darwin": "macos", "Linux": "linux", "Windows": "windows"}
    arch_map = {"arm64": "arm64", "ARM64": "arm64", "aarch64": "arm64", "x86_64": "x64", "AMD64": "x64"}
    s = sys_map.get(platform.system())
    a = arch_map.get(platform.machine())
    if not s or not a:
        raise SystemExit(f"Unsupported host: {platform.system()} {platform.machine()}")
    return f"{s}-{a}"


def read_prompt_version() -> str:
    text = (ROOT / "xu.xun").read_text(encoding="utf-8")
    m = re.search(r"^version:\s*!ver\s+([^\s]+)$", text, re.MULTILINE)
    if not m:
        raise SystemExit("Unable to read `version: !ver ...` from xu.xun")
    return m.group(1)


def read_xu_version() -> str:
    text = (ROOT / "xu.xun").read_text(encoding="utf-8")
    m = re.search(r"^xu:\s*!ver\s+([^\s]+)$", text, re.MULTILINE)
    if not m:
        raise SystemExit("Unable to read `xu: !ver ...` from xu.xun")
    return m.group(1)


def find_xu_compiler() -> str:
    env_xu = os.environ.get("XU")
    if env_xu and Path(env_xu).is_file():
        return env_xu
    local_xu = ROOT.parent / "xu" / "bin" / ("xu.exe" if platform.system() == "Windows" else "xu")
    if local_xu.is_file():
        return str(local_xu)
    which_xu = shutil.which("xu")
    if which_xu:
        return which_xu
    raise SystemExit("Xu compiler not found; set XU or add xu to PATH")


def xu_build_env() -> dict[str, str]:
    env = os.environ.copy()
    local_xu_root = ROOT.parent / "xu"
    if local_xu_root.is_dir() and "XU_ROOT" not in env:
        env["XU_ROOT"] = str(local_xu_root)
        env["XU_STDLIB_ROOT"] = str(local_xu_root / "src")
        env["XUPATH"] = str(local_xu_root / "src")
    return env


def ensure_binary(target: str, explicit_bin: Path | None, is_xush: bool) -> Path | None:
    bin_name, rel_out, xush_name, xush_rel = TARGET_BINS[target]
    if is_xush and not xush_name:
        return None
    if explicit_bin is not None:
        if not explicit_bin.is_file():
            raise SystemExit(f"Specified binary does not exist: {explicit_bin}")
        return explicit_bin
    rel = xush_rel if is_xush else rel_out
    name = xush_name if is_xush else bin_name
    out_path = ROOT / rel
    if target == host_target():
        host_bin = ROOT / "build" / name
        if host_bin.is_file():
            return host_bin
    out_path.parent.mkdir(parents=True, exist_ok=True)
    xu_bin = find_xu_compiler()
    entry = "cmd/xush/main.xu" if is_xush else "."
    subprocess.run([xu_bin, "build", f"--target={target}", entry, "-o", str(out_path)], cwd=ROOT, env=xu_build_env(), check=True)
    return out_path


def copy_assets(dest_assets: Path) -> None:
    if dest_assets.exists():
        shutil.rmtree(dest_assets)
    dest_assets.mkdir(parents=True, exist_ok=True)
    src_assets = ROOT / "assets"
    for item in ("font.ttf", "mono.ttf", "cjk.ttf", "icons.ttf", "FONT_LICENSE.txt"):
        p = src_assets / item
        if p.is_file():
            shutil.copy2(p, dest_assets / item)


def archive_name_for_target(version: str, target: str) -> str:
    ext = "zip" if target.startswith("windows-") else "tar.gz"
    return f"prompt-{version}-{target}.{ext}"


def macos_app_archive_name(version: str, target: str) -> str:
    return f"prompt-{version}-{target}-app.tar.gz"


def file_sha256(artifact: Path) -> str:
    h = hashlib.sha256()
    with artifact.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def write_sha256_entry(sums_file: Path, artifact: Path) -> None:
    digest = file_sha256(artifact)
    entries: dict[str, str] = {}
    if sums_file.is_file():
        for line in sums_file.read_text(encoding="utf-8").splitlines():
            parts = line.strip().split(None, 1)
            if len(parts) == 2:
                entries[parts[1].lstrip("*")] = parts[0]
    entries[artifact.name] = digest
    lines = [f"{entries[k]}  {k}" for k in sorted(entries)]
    sums_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_macos_app(
    out_dir: Path,
    target: str,
    version: str,
    prompt_bin: Path,
    xush_bin: Path | None,
    make_archive: bool,
) -> Path:
    app_dir = out_dir / "Prompt.app"
    if app_dir.exists():
        shutil.rmtree(app_dir)
    contents = app_dir / "Contents"
    macos_dir = contents / "MacOS"
    res_dir = contents / "Resources"
    macos_dir.mkdir(parents=True, exist_ok=True)
    res_dir.mkdir(parents=True, exist_ok=True)

    dst_prompt = macos_dir / "prompt"
    shutil.copy2(prompt_bin, dst_prompt)
    dst_prompt.chmod(0o755)
    if xush_bin is not None:
        dst_xush = macos_dir / "xush"
        shutil.copy2(xush_bin, dst_xush)
        dst_xush.chmod(0o755)

    copy_assets(res_dir / "assets")
    cfg_src = ROOT / "config.xun"
    if cfg_src.is_file():
        shutil.copy2(cfg_src, res_dir / "config.xun")

    plist = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>en</string>
    <key>CFBundleDisplayName</key>
    <string>Prompt</string>
    <key>CFBundleExecutable</key>
    <string>prompt</string>
    <key>CFBundleIdentifier</key>
    <string>org.xulang.prompt</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>Prompt</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>{version}</string>
    <key>CFBundleVersion</key>
    <string>{version}</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
"""
    (contents / "Info.plist").write_text(plist, encoding="utf-8")
    if platform.system() == "Darwin" and shutil.which("codesign"):
        subprocess.run(["codesign", "--force", "--sign", "-", "--deep", str(app_dir)], check=True)
    print(f"PASS: Built macOS app bundle at {app_dir}")
    if make_archive:
        sums_file = out_dir / "SHA256SUMS.txt"
        arch = out_dir / macos_app_archive_name(version, target)
        with tarfile.open(arch, "w:gz") as tf:
            tf.add(app_dir, arcname=app_dir.name)
        write_sha256_entry(sums_file, arch)
        print(f"PASS: Created app bundle archive {arch} (checksum recorded in {sums_file})")
    return app_dir


def build_portable_dist(
    out_dir: Path,
    target: str,
    version: str,
    prompt_bin: Path,
    xush_bin: Path | None,
    make_archive: bool,
) -> Path:
    bin_name, _, xush_name, _ = TARGET_BINS[target]
    stage = out_dir / f"prompt-{version}-{target}"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True, exist_ok=True)

    dst_prompt = stage / bin_name
    shutil.copy2(prompt_bin, dst_prompt)
    if not target.startswith("windows-"):
        dst_prompt.chmod(0o755)
    if xush_bin is not None and xush_name:
        dst_xush = stage / xush_name
        shutil.copy2(xush_bin, dst_xush)
        if not target.startswith("windows-"):
            dst_xush.chmod(0o755)

    copy_assets(stage / "assets")
    for doc in ("config.xun", "LICENSE", "README.md", "README.zh-CN.md", "REFERENCES.md"):
        p = ROOT / doc
        if p.is_file():
            shutil.copy2(p, stage / doc)
    if target.startswith("xuos-"):
        shutil.copy2(ROOT / "manifest.xun", stage / "manifest.xun")
    if target.startswith("linux-"):
        desktop = (
            "[Desktop Entry]\n"
            "Type=Application\n"
            "Name=Prompt\n"
            "GenericName=Terminal Emulator\n"
            "Comment=Pure-Xu GPU/Framebuffer Terminal Emulator & xush Shell\n"
            "Exec=prompt %U\n"
            "Terminal=false\n"
            "Categories=System;TerminalEmulator;\n"
        )
        (stage / "prompt.desktop").write_text(desktop, encoding="utf-8")

    print(f"PASS: Staged portable package at {stage}")
    if make_archive:
        sums_file = out_dir / "SHA256SUMS.txt"
        if target.startswith("windows-"):
            arch = out_dir / f"prompt-{version}-{target}.zip"
            with zipfile.ZipFile(arch, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for p in sorted(stage.rglob("*")):
                    if p.is_file():
                        zf.write(p, p.relative_to(out_dir))
        else:
            arch = out_dir / f"prompt-{version}-{target}.tar.gz"
            with tarfile.open(arch, "w:gz") as tf:
                tf.add(stage, arcname=stage.name)
        write_sha256_entry(sums_file, arch)
        print(f"PASS: Created archive {arch} (checksum recorded in {sums_file})")
    return stage


def assemble_release(
    staged_dir: Path,
    out_dir: Path,
    tag: str,
    commit: str,
    receipt_path: Path | None,
    custom_notes_path: Path | None,
    expected_targets: list[str],
) -> None:
    if not staged_dir.is_dir():
        raise SystemExit(f"Staged directory does not exist: {staged_dir}")
    version = read_prompt_version()
    xu_ver = read_xu_version()
    for t in expected_targets:
        if t not in TARGET_BINS:
            raise SystemExit(f"Unknown target in --expected-targets: {t!r}")

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    discovered: dict[str, Path] = {}
    for p in sorted(staged_dir.rglob("*")):
        if not p.is_file() or p.is_symlink():
            continue
        if p.name.endswith(".tar.gz") or p.suffix == ".zip":
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", p.name):
                raise SystemExit(f"Unsafe archive name: {p.name!r}")
            if p.stat().st_size <= 0:
                raise SystemExit(f"Empty archive file: {p}")
            if p.name in discovered:
                raise SystemExit(f"Duplicate staged archive: {p.name}")
            discovered[p.name] = p

    expected_archives: list[tuple[str, str]] = []
    for t in expected_targets:
        expected_archives.append((TARGET_LABELS[t], archive_name_for_target(version, t)))
        if t.startswith("macos-"):
            expected_archives.append((f"{TARGET_LABELS[t]} App Bundle", macos_app_archive_name(version, t)))

    missing = [name for _, name in expected_archives if name not in discovered]
    if missing:
        raise SystemExit(f"Missing expected release archive(s): {', '.join(missing)}")

    archive_paths: list[Path] = []
    for name in sorted(discovered):
        dst = out_dir / name
        shutil.copy2(discovered[name], dst)
        archive_paths.append(dst)

    sums_file = out_dir / "SHA256SUMS.txt"
    sum_lines = [f"{file_sha256(p)}  {p.name}" for p in archive_paths]
    sums_file.write_text("\n".join(sum_lines) + "\n", encoding="utf-8")

    notes_lines = [
        f"# Prompt {tag} (令台)",
        "",
        f"- **Prompt version**: `{version}`",
        f"- **Pinned Xu SDK**: `v{xu_ver}`",
        f"- **License**: MIT License",
        f"- **Website**: https://prompt.xulang.org",
        f"- **Source commit**: `{commit}`",
        "",
        "Each hosted platform archive includes both the **`prompt`** GUI/headless terminal emulator and the standalone **`xush`** POSIX-compatible shell alongside bundled typography/icon assets (`assets/`), default `config.xun`, `LICENSE`, `README.md`, `README.zh-CN.md`, and `REFERENCES.md`.",
        "",
    ]
    if custom_notes_path is not None and custom_notes_path.is_file():
        custom = custom_notes_path.read_text(encoding="utf-8").strip()
        if custom:
            notes_lines += ["## Highlights", "", custom, ""]

    notes_lines += [
        "## Platform & Architecture Artifacts",
        "",
        "| Platform / Architecture | Archive | SHA-256 |",
        "| --- | --- | --- |",
    ]
    for label, name in expected_archives:
        digest = file_sha256(out_dir / name)
        notes_lines.append(f"| {label} | `{name}` | `{digest}` |")

    notes_lines += [
        "",
        "## Install via Homebrew (macOS / Linux)",
        "",
        "```sh",
        "brew install xulang-org/tap/prompt",
        "```",
        "",
        "## Checksum Verification",
        "",
        "```sh",
        "shasum -a 256 -c SHA256SUMS.txt   # macOS",
        "sha256sum -c SHA256SUMS.txt       # Linux",
        "```",
        "",
    ]
    notes_file = out_dir / "RELEASE_NOTES.md"
    notes_file.write_text("\n".join(notes_lines), encoding="utf-8")

    assets_meta: dict[str, dict[str, object]] = {}
    for p in sorted(out_dir.iterdir()):
        if p.name == "RELEASE_NOTES.md" or not p.is_file():
            continue
        assets_meta[p.name] = {"size": p.stat().st_size, "sha256": file_sha256(p)}

    if receipt_path is not None:
        receipt_path.parent.mkdir(parents=True, exist_ok=True)
        receipt = {
            "tag": tag,
            "version": version,
            "source_commit": commit,
            "assets": assets_meta,
        }
        receipt_path.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(f"PASS: Assembled {len(archive_paths)} archive(s) and SHA256SUMS.txt in {out_dir}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default="host", help="Target name or 'host'")
    parser.add_argument("--bin", type=Path, default=None, help="Path to prebuilt prompt binary (or .xex)")
    parser.add_argument("--xush-bin", type=Path, default=None, help="Path to prebuilt xush binary (hosted targets)")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "build" / "dist", help="Output distribution directory")
    parser.add_argument("--macos-app", action="store_true", help="Build Prompt.app macOS bundle")
    parser.add_argument("--archive", action="store_true", help="Create .tar.gz/.zip archive and SHA256SUMS.txt")
    parser.add_argument("--assemble", action="store_true", help="Assemble staged release archives, SHA256SUMS.txt, notes, and receipt")
    parser.add_argument("--staged-dir", type=Path, default=None, help="Input directory containing staged release archives")
    parser.add_argument("--tag", default=None, help="Release tag (e.g. v0.1.0)")
    parser.add_argument("--commit", default="", help="Source commit SHA for release receipt")
    parser.add_argument("--receipt", type=Path, default=None, help="Output path for JSON validation receipt")
    parser.add_argument("--custom-notes", type=Path, default=None, help="Optional Markdown file with custom release highlights")
    parser.add_argument("--expected-targets", nargs="+", default=None, help="Target list to verify during --assemble")
    args = parser.parse_args()

    if args.assemble:
        if args.staged_dir is None:
            raise SystemExit("--assemble requires --staged-dir")
        version = read_prompt_version()
        tag = args.tag or f"v{version}"
        expected: list[str] = []
        if args.expected_targets:
            for item in args.expected_targets:
                for tok in item.split(","):
                    tok = tok.strip()
                    if tok:
                        expected.append(tok)
        else:
            expected = list(TARGET_BINS.keys())
        assemble_release(
            staged_dir=args.staged_dir.resolve(),
            out_dir=args.out_dir.resolve(),
            tag=tag,
            commit=args.commit.strip(),
            receipt_path=args.receipt.resolve() if args.receipt else None,
            custom_notes_path=args.custom_notes.resolve() if args.custom_notes else None,
            expected_targets=expected,
        )
        return 0

    target = host_target() if args.target == "host" else args.target
    if target not in TARGET_BINS:
        raise SystemExit(f"Unknown target {target!r}; choose from {', '.join(sorted(TARGET_BINS))}")

    version = read_prompt_version()
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    prompt_bin = ensure_binary(target, args.bin.resolve() if args.bin else None, False)
    assert prompt_bin is not None
    xush_bin = ensure_binary(target, args.xush_bin.resolve() if args.xush_bin else None, True)

    build_portable_dist(out_dir, target, version, prompt_bin, xush_bin, args.archive)
    if args.macos_app:
        if not target.startswith("macos-"):
            raise SystemExit("--macos-app requires a macos-* target")
        build_macos_app(out_dir, target, version, prompt_bin, xush_bin, args.archive)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
