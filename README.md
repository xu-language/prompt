# Prompt (令台)

**Prompt** (`org.xulang.prompt`, Chinese brand **令台**) is a standalone, pure-Xu cross-platform GPU/framebuffer terminal emulator, DEC VT500 state-machine engine, multi-backend native PTY multiplexer, embeddable `TermView` widget, and POSIX-compatible interactive shell (`xush`).

## Architecture

Prompt enforces a strict 11-package acyclic dependency DAG (`< 800` lines per `.xu` source file, zero `../xuos` source or build coupling):

1. `core/`: Zero-GC primitives, 16-byte `u8x16` SIMD ASCII fast-path scanner, UTF-8 / UAX #11 East Asian Width / UAX #29 grapheme cluster width engine, 6 built-in color schemes (`obsidian-dark`, `paper-light`, `dracula`, `nord`, `solarized-dark`, `gruvbox-dark`) with custom `#RRGGBB` overrides, named `[profile.<name>]` presets, and round-trip `config.xun` parser/serializer (`copy_on_select`, `cursor_blink`, `tab_bar_mode`, `chrome_style`).
2. `i18n/`: Built-in `en-US`, `zh-CN`, and `ja-JP` localization catalog.
3. `platform/`: Hosted desktop window (`#window`), Metal GPU swapchain presenter (`#gpu`) with software dirty-row fallback, PNG headless encoder (`#image/png`), and self-contained XUOS Ring-3 `XuRing` + `XuDisplayD` ChaCha20-Poly1305 AEAD input + VMO zero-copy framebuffer backend.
4. `vt/`: 14-state Paul Williams DEC VT500 parser with `u8x16` SIMD ground-state fast-path, compact `Cell` & `TermRow` representation, O(1) `ScrollbackRing`, Primary + Alternate Screen (`?1049h`/`?1049l`), `DECSTBM` scroll margins, DEC Special Graphics box-drawing, soft-wrap reflow on live resize, SGR 1006 mouse encoding, and OSC 0/1/2/7/8/9/10/11/12/52/110-112/133/777/1337 semantic & dynamic color integration.
5. `pty/`: Multi-backend session lease & byte multiplexer unifying deterministic in-process `xush`, POSIX `posix_openpt`/`grantpt`/`unlockpt`/`ptsname` + `TIOCSWINSZ`/`SIGWINCH` + `fork`/`setsid`/`TIOCSCTTY`/`execvp`, Windows 10+ native ConPTY (`CreatePseudoConsole`/`ResizePseudoConsole`/`ClosePseudoConsole` + `PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE`, with `PeekNamedPipe` pipe fallback), and XUOS Ring-3 `XuChannel` capability pairs.
6. `shell/`: Full `xush` language engine with lexer/AST, single/double quotes, parameter expansions (`${VAR:-def}`, `${VAR:=def}`, `${VAR:+alt}`, `${#VAR}`, `$?`, `$$`, `$#`, `$1..$9`, `$@`), command substitution `$(...)`, multi-stage pipelines `|`, logical `&&`/`||`/`;`/`!`, redirections (`<`, `>`, `>>`, `2>`, `2>>`, `2>&1`), wildcard globbing (`*`, `?`, `[a-z]`), aliases, user functions, `if/then/else/fi` & `for/in/do/done` control flow, `~/.xushrc` + `source`, 40+ builtins, and `$PATH` external command execution.
7. `comp/`: Context-aware completion engine covering builtins, aliases, functions, `$PATH` executables, `$VAR`/`${VAR}`, `ui` subcommands & theme/profile/chrome/tabbar values, `git` subcommands, `export`/`unset` variables, and directory-only (`cd`/`pushd`/`mkdir`) vs general file paths.
8. `zle/`: Zsh/Fish-inspired line editor with live TrueColor syntax highlighting, dimmed history ghost autosuggestions (`Right`/`End`/`Ctrl+E` full accept, `Alt+F` next-word accept), Readline/Emacs motions & kill-ring (`Ctrl+A/E/B/F/D/K/U/W/Y/T/L`, `Alt+B/F/Backspace`), prefix-filtered `Up`/`Down` history, `Ctrl+R` reverse incremental search, and persistent `xush_history`.
9. `render/`: `#ui/font` monospace + CJK + UI + `XuIcons` glyph rasterizer, customizable font size / line-height / cell tracking / padding, inactive split-pane dimming, curly/colored underlines, box-drawing primitives, and OSC 133 gutter status/duration badges.
10. `engine/`: Embeddable `TermView` widget supporting both in-process `xush` and external OS PTY shells (`--shell system` or `--shell /bin/zsh`), mouse drag selection, double-click word & triple-click line selection, `copy_on_select`, `Cmd+Click` OSC 8 hyperlink extraction, SGR 1006 mouse passthrough (with `Alt` selection override), visual bell pulse, and JSON diagnostics.
11. `app/`: Multi-tab and binary-tree horizontal/vertical split-pane workspace with draggable split dividers, Pane Zoom (`Cmd+Shift+Enter`), Broadcast Input (`Cmd+Shift+I`), Close Pane/Tab tree collapse (`Cmd+W`), Fuzzy Command Palette (`Cmd+Shift+P`), OSC 9/777 Toast notifications, OSC 133 output copy (`Cmd+Shift+C`) & mark jumping (`Cmd+Up`/`Cmd+Down`), floating search bar (`Cmd+F`), and Appearance & Preferences Drawer (`Cmd+,`).

## UI Customization

Prompt supports 4 live customization channels:
- **Interactive Preferences Drawer (`Cmd+,` or toolbar `*` button)** & **Fuzzy Command Palette (`Cmd+Shift+P` or toolbar `>` button)**: Switch scene profiles (`default`, `coding`, `presentation`, `ops`), 6 color schemes, 6 brand accent swatches, window chrome modes (`Full`, `Compact`, `Zen`), tab bar placement (`Top`, `Bottom`, `Auto`, `Hidden`), font size (`Cmd+=`/`Cmd+-`/`Cmd+0`) & line height (`100%`..`130%`), pane padding, inactive split-pane dimming, cursor shapes (`Block`, `Bar`, `Underline`), OSC 133 semantic gutter & statusbar visibility, and persist directly to `config.xun`.
- **Configuration File (`config.xun`)**: Declarative typography, layout density, `copy_on_select`, `shell` (`xush` / `system` / `/path/to/shell`), custom `#RRGGBB` overrides, keybindings, and `[profile.<name>]` sections.
- **Live Shell & Escape Sequences**: Run `ui theme dracula`, `ui profile coding`, `ui chrome zen`, `ui tabbar bottom`, `ui cursor bar`, `ui accent #38BDF8`, or `ui bg #10141C` inside `xush`, or emit `OSC 1337;SetProfile=...` and XTerm `OSC 10/11/12` dynamic color sequences from any CLI tool.
- **CLI Flags**: `--shell <xush|system|/path>`, `--theme <name>`, `--profile <name>`, `--chrome <full|compact|zen>`, `--font-size <px>`, `--prefs`, `--palette`.

## Build & Verification

```bash
make build              # Build host binaries: build/prompt and build/xush
make test               # Run VT500 + PTY + xush + ZLE + Workspace regression suites (94 assertions)
make smoke              # Run headless smoke self-test & xush pipeline check
make check              # Typecheck all 10 prompt targets + 8 xush targets
make verify-standalone  # Isolated /tmp zero-coupling 18-target verification
make xuos-x64 xuos-arm64
python3 scripts/check_layering.py
python3 scripts/check_version.py
```

## License

MIT License. Bundled fonts in `assets/` are licensed under SIL OFL 1.1 / Apache 2.0 (see `assets/FONT_LICENSE.txt`).
