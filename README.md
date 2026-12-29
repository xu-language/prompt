# Prompt (令台)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Xu Ecosystem](https://img.shields.io/badge/Xu-Ecosystem-E11D48.svg)](https://prompt.xulang.org)

**Prompt** (`org.xulang.prompt`, Chinese brand **令台**) is a standalone, pure-Xu cross-platform GPU/framebuffer terminal emulator, DEC VT500 state-machine engine, multi-backend native PTY multiplexer, embeddable `TermView` widget, and POSIX-compatible interactive shell (`xush`). Website: [prompt.xulang.org](https://prompt.xulang.org).

## Architecture

Prompt enforces a strict 11-package acyclic dependency DAG (`< 800` lines per `.xu` source file, zero `../xuos` source or build coupling):

1. `core/`: Zero-GC primitives, 16-byte `u8x16` SIMD ASCII fast-path scanner, UTF-8 / UAX #11 East Asian Width / UAX #29 grapheme cluster width engine, 8 built-in color schemes (`obsidian-dark`, `paper-light`, `dracula`, `nord`, `solarized-dark`, `gruvbox-dark`, `tokyo-night`, `catppuccin-mocha`) with custom `#RRGGBB` overrides, named `[profile.<name>]` presets, and round-trip `config.xun` parser/serializer (`copy_on_select`, `cursor_blink`, `option_as_meta`, `auto_close_session`, `confirm_multiline_paste`, `show_timestamps`, `tab_bar_mode`, `chrome_style`).
2. `i18n/`: Built-in `en-US`, `zh-CN`, and `ja-JP` localization catalog.
3. `platform/`: Hosted desktop window (`#window`), Metal GPU swapchain presenter (`#gpu`) with software dirty-row fallback, PNG headless encoder (`#image/png`), and self-contained XUOS Ring-3 `XuRing` + `XuDisplayD` ChaCha20-Poly1305 AEAD input + VMO zero-copy framebuffer backend.
4. `vt/`: 14-state Paul Williams DEC VT500 parser with `u8x16` SIMD ground-state fast-path, compact `Cell` & `TermRow` representation, O(1) `ScrollbackRing`, Primary + Alternate Screen (`?1049h`/`?1049l`), `DECSTBM` scroll margins, DEC Special Graphics box-drawing, soft-wrap reflow on live resize, SGR 1006 mouse encoding, and OSC 0/1/2/7/8/9/10/11/12/52/110-112/133/777/1337 semantic & dynamic color integration.
5. `pty/`: Multi-backend session lease & byte multiplexer unifying deterministic in-process `xush`, POSIX `posix_openpt`/`grantpt`/`unlockpt`/`ptsname` + `TIOCSWINSZ`/`SIGWINCH` + `fork`/`setsid`/`TIOCSCTTY`/`execvp`, Windows 10+ native ConPTY (`CreatePseudoConsole`/`ResizePseudoConsole`/`ClosePseudoConsole` + `PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE`, with `PeekNamedPipe` pipe fallback), and XUOS Ring-3 `XuChannel` capability pairs.
6. `shell/`: Full `xush` language engine with lexer/AST, single/double quotes, parameter expansions (`${VAR:-def}`, `${VAR:=def}`, `${VAR:+alt}`, `${#VAR}`, `$?`, `$$`, `$#`, `$1..$9`, `$@`), command substitution `$(...)`, multi-stage pipelines `|`, logical `&&`/`||`/`;`/`!`, redirections (`<`, `>`, `>>`, `2>`, `2>>`, `2>&1`), wildcard globbing (`*`, `?`, `[a-z]`), aliases, user functions, `if/then/else/fi` & `for/in/do/done` control flow, `~/.xushrc` + `source`, 40+ builtins (incl. POSIX `ls -l` `uid`/`gid` columns), foreground interactive TUI PTY handoff (`vi`/`vim`/`htop`), and `$PATH` external command execution.
7. `comp/`: Context-aware completion engine covering builtins, aliases, functions, `$PATH` executables, `$VAR`/`${VAR}`, `ui` subcommands & theme/profile/chrome/tabbar values, `git` subcommands, `export`/`unset` variables, and directory-only (`cd`/`pushd`/`mkdir`) vs general file paths.
8. `zle/`: Zsh/Fish-inspired line editor with live TrueColor syntax highlighting, dimmed history ghost autosuggestions (`Right`/`End`/`Ctrl+E` full accept, `Alt+F` next-word accept), Readline/Emacs motions & kill-ring (`Ctrl+A/E/B/F/D/K/U/W/Y/T/L`, `Alt+B/F/Backspace`), prefix-filtered `Up`/`Down` history, `Ctrl+R` reverse incremental search, and persistent `xush_history`.
9. `render/`: `#ui/font` monospace + CJK + `mono.ttf` symbol fallback + UI + `XuIcons` glyph rasterizer, `#ui/widgets` XDF1 offscreen raster bridge (`widget_bridge.xu`), customizable font size / line-height / cell tracking / padding, inactive split-pane dimming, curly/colored underlines, box-drawing primitives, and OSC 133 gutter status/duration badges.
10. `engine/`: Embeddable `TermView` widget supporting both in-process `xush` and external OS PTY shells (`--shell system` or `--shell /bin/zsh`), mouse drag selection, double-click word & triple-click line selection, `copy_on_select`, `Cmd+Click` OSC 8 hyperlink extraction, SGR 1006 mouse passthrough (with `Alt` selection override), visual bell pulse, and JSON diagnostics.
11. `app/`: Multi-tab lifted connected tab strip and binary-tree horizontal/vertical split-pane workspace with draggable split dividers, Always-on-Top window pinning (`Cmd+Shift+A`) and magnetic / edge-docked / Top Visor window snapping (`Cmd+Shift+U`, `Ctrl+Alt+Arrows`), true macOS AppKit/Metal through-window translucency, Pane Zoom (`Cmd+Shift+Enter`), Broadcast Input (`Cmd+Shift+I`), Close Pane/Tab tree collapse (`Cmd+W`), geometric pane focus (`Cmd+Alt+Arrow`), tab cycling (`Cmd+Shift+[`/`]`), inline double-click tab rename, tab `×` close, right-click context menu, docked Toolbelt sidebar (`--toolbelt`), multi-line paste confirmation guard & history, Fuzzy Command Palette (`Cmd+Shift+P`), OSC 9/777 Toast notifications (topmost z-order), OSC 133 output copy (`Cmd+Shift+C`) & mark jumping (`Cmd+Up`/`Cmd+Down`), floating search bar with inline amber highlighting & `[▲]/[▼]/[×]` buttons (`Cmd+F`), anchored `#ui/widgets` Snap Popover (`264x240`), and retained `#ui/widgets` 5-tab centered Settings Modal (`Cmd+,`, `760x548`).

## UI Customization

Prompt supports 4 live customization channels:
- **5-Tab `#ui/widgets` Settings Modal (`Cmd+,`), Snap Popover & Command Palette (`Cmd+Shift+P`)**: Centered `760x548` modal built on `#ui/widgets` (`tabs`, `segmented`, `switch_control`, `slider`, `stepper`, `select_box`, `list_box`, `input`, `badge`) with 5 tabs (`General`, `Appearance`, `Profiles`, `Colors`, `Keys`) supporting default `shell` (`system` PTY `-l` / `xush`) & live pane respawn, `Option sends Esc+ | Normal`, timestamps, auto-close on exit, multi-line paste guard, Always-on-Top & magnetic/edge snap controls, draggable opacity (`10..100%`) & inactive-dim (`0..60%`) sliders, profile create/delete/edit, 8 themes, 5 core color slots & 16 ANSI swatches with live `#RRGGBB` hex editing, paginated 26-slot live keybinding chord recorder, and atomic save to `config.xun`.
- **Configuration File (`config.xun`)**: Declarative typography (`font_family` system/custom `.ttf`/`.otf`/`.ttc` paths), `background_opacity_pct`, `always_on_top`, `magnetic_snap`, `window_snap`, `window_width`/`window_height`, layout density, `copy_on_select`, `shell` / `shell_args` / `startup_cwd`, `xush_prompt` / `show_welcome` / ZLE options, custom `#RRGGBB` & `custom_ansi_0..15` palette overrides, full chord `keybind_*` bindings (lossless round-trip), top-level `profile = "<name>"` activation, and `[profile.<name>]` sections (with optional `tab_bar_mode`, `background_opacity_pct`, `shell`, `startup_cwd`, `custom_accent`).
- **Live Shell & Escape Sequences**: Run `ui theme|profile|chrome|tabbar|font|font-family|cellwidth|opacity|pin|snap|visor|magnetic_snap|locale|scrollbar|scrollback|osc52|paste-sanitize|blink|bell|copy-select|bold-bright|highlight|autosuggest|shell|title|bg|fg|cursor-color|selection|accent|ansi|save|reset` in `xush` (or inside `~/.xushrc` / `$XUSHRC`, whose OSC output is preserved on startup), customize prompts via `$PROMPT`/`$PS1` (`\u`, `\h`, `\w`, `\W`, `\g`, `\?`, `\$`) or `fn xush_prompt()`, or emit `OSC 1337;SetProfile=...`, `OSC 4/104`, and `OSC 10-12/110-112` from any CLI tool.
- **CLI Flags**: `--config <path.xun>`, `--shell <xush|system|/path>`, `--cwd <dir>`, `--theme <name>`, `--profile <name>`, `--chrome <full|compact|zen>`, `--font-family <name|/path.ttf>`, `--font-size <px>`, `--opacity <10..100>`, `--pin`, `--visor`, `--snap <mode>`, `--locale <tag>`, `--window-size <WxH>`, `--prefs`, `--palette`, `--toolbelt`.

## Build & Verification

```bash
make build              # Build host binaries: build/prompt and build/xush
make test               # Run VT500 + PTY + xush + ZLE + Workspace regression suites (225 assertions)
make smoke              # Run headless smoke self-test & xush pipeline check
make check              # Typecheck all 10 prompt targets + 8 xush targets
make verify-standalone  # Isolated /tmp zero-coupling 18-target verification
make xuos-x64 xuos-arm64
python3 scripts/check_layering.py
python3 scripts/check_version.py
```

## References & Acknowledgments

See [REFERENCES.md](REFERENCES.md) for the complete bibliography of terminal emulation, Unicode, POSIX, ConPTY, and RFC specifications implemented by Prompt and `xush` (with exact source module mappings).

## Contributing & Ecosystem

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). Prompt is part of the official [Xu Ecosystem](https://xulang.org/ecosystem/).

## License

[MIT License](LICENSE) — Copyright (c) 2026 xulang-org. Bundled fonts in `assets/` are licensed under SIL OFL 1.1 / Apache 2.0 (see [`assets/FONT_LICENSE.txt`](assets/FONT_LICENSE.txt)).
