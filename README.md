# Prompt (令台)

**Prompt** (`org.xulang.prompt`, Chinese brand **令台**) is a standalone, pure-Xu cross-platform GPU/framebuffer terminal emulator, DEC VT500 state-machine engine, embeddable `TermView` widget, and POSIX-compatible interactive shell (`xush`).

## Architecture

Prompt enforces a strict 11-package acyclic dependency DAG (`< 800` lines per `.xu` source file, zero `../xuos` source or build coupling):

1. `core/`: Zero-GC primitives, 16-byte `u8x16` SIMD ASCII fast-path scanner, UTF-8 / UAX #11 East Asian Width / UAX #29 grapheme cluster width engine, 6 built-in color schemes (`obsidian-dark`, `paper-light`, `dracula`, `nord`, `solarized-dark`, `gruvbox-dark`) with custom `#RRGGBB` overrides, named `[profile.<name>]` presets, and round-trip `config.xun` parser/serializer.
2. `i18n/`: Built-in `en-US`, `zh-CN`, and `ja-JP` localization catalog.
3. `platform/`: Hosted desktop window (`#window`), Metal GPU swapchain presenter (`#gpu`) with software dirty-row fallback, PNG headless encoder (`#image/png`), and self-contained XUOS Ring-3 `XuRing` + `XuDisplayD` ChaCha20-Poly1305 AEAD input + VMO zero-copy framebuffer backend.
4. `vt/`: 14-state Paul Williams DEC VT500 parser with `u8x16` SIMD ground-state fast-path, compact `Cell` & `TermRow` representation, O(1) `ScrollbackRing`, Primary + Alternate Screen (`?1049h`/`?1049l`), `DECSTBM` scroll margins, DEC Special Graphics box-drawing, soft-wrap reflow on live resize, and OSC 0/1/2/7/8/9/10/11/12/52/110-112/133/777/1337 semantic & dynamic color integration.
5. `pty/`: Session lease and bidirectional byte channel transport with window size (`TIOCSWINSZ`) signaling.
6. `shell/`: Bootstrap `xush` command interpreter emitting live OSC 7 + OSC 133 (`A/B/C/D;exit`) semantic prompt markers and live `ui` customization commands.
7. `comp/`: Deterministic prefix and command completion engine.
8. `zle/`: Interactive line editor (`ZLE`) buffer, cursor movement, and history navigation state.
9. `render/`: `#ui/font` monospace + CJK + UI + `XuIcons` glyph rasterizer, customizable font size / line-height / cell tracking / padding, inactive split-pane dimming, curly/colored underlines, box-drawing primitives, and OSC 133 gutter status/duration badges.
10. `engine/`: Embeddable `TermView` terminal widget, headless frame rasterizer, and JSON diagnostics exporter.
11. `app/`: Multi-tab and binary-tree horizontal/vertical split-pane workspace, `Full` / `Compact` / `Zen` window chrome modes, interactive Appearance & Preferences Drawer (`Cmd+,`), OSC 133 mark jumping, and floating search bar.

## UI Customization

Prompt supports 4 live customization channels:
- **Interactive Preferences Drawer (`Cmd+,` or toolbar `*` button)**: Switch scene profiles (`default`, `coding`, `presentation`, `ops`), 6 color schemes, window chrome modes (`Full`, `Compact`, `Zen`), font size (`Cmd+=`/`Cmd+-`/`Cmd+0`) & line height (`100%`..`130%`), pane padding, inactive split-pane dimming, cursor shapes (`Block`, `Bar`, `Underline`), OSC 133 semantic gutter & statusbar visibility, and persist directly to `config.xun`.
- **Configuration File (`config.xun`)**: Declarative typography, layout density, custom `#RRGGBB` overrides, keybindings, and `[profile.<name>]` sections.
- **Live Shell & Escape Sequences**: Run `ui theme dracula`, `ui profile coding`, `ui cursor bar`, or `ui bg #10141C` inside `xush`, or emit `OSC 1337;SetProfile=...` and XTerm `OSC 10/11/12` dynamic color sequences from any CLI tool.
- **CLI Flags**: `--theme`, `--profile`, `--chrome`, `--font-size`, `--prefs`.

## Build & Verification

```bash
make build              # Build host binaries: build/prompt and build/xush
make test               # Run VT500 unit tests, UI customization checks, and SIMD benchmark
make smoke              # Run headless smoke self-test
make check              # Typecheck all 10 targets (macOS, Linux, Windows, XUOS)
make xuos-x64 xuos-arm64
python3 scripts/check_layering.py
python3 scripts/check_version.py
```

## License

MIT License. Bundled fonts in `assets/` are licensed under SIL OFL 1.1 / Apache 2.0 (see `assets/FONT_LICENSE.txt`).
