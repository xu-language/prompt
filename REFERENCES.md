# Technical Standards & Architectural References

Prompt (`org.xulang.prompt`) and `xush` implement published terminal, Unicode, POSIX shell, ConPTY, and cryptographic framing specifications cleanly from primary standards documentation without copying GPL/LGPL source code.

## Specifications & Standards

| # | Author(s) / Organization | Year | Title / Identifier | Standard / Spec URL | Source Module Mapping |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | ECMA International | 1991 | *Standard ECMA-48: Control Functions for Coded Character Sets* (5th ed., ISO/IEC 6429:1992) | https://ecma-international.org/publications-and-standards/standards/ecma-48/ | `vt/parser.xu`, `vt/csi.xu`, `vt/sgr.xu`, `vt/grid.xu` |
| 2 | Paul Flo Williams | 2006 | *A Parser for DEC's ANSI-Compatible Video Terminals* (VT500-series 14-state machine) | https://vt100.net/emu/dec_ansi_parser | `vt/parser.xu`, `core/simd.xu` |
| 3 | Digital Equipment Corporation | 1994 | *VT510/VT520/VT525 Video Terminal Programmer Information* (`EK-VT520-RM`: `DECSTBM`, `DECAWM`, `DECSC`/`DECRC`, `DECCKM`, `DECSCUSR`, DEC Special Graphics) | https://vt100.net/docs/vt510-rm/ | `vt/parser.xu`, `vt/csi.xu`, `vt/grid.xu` |
| 4 | Thomas E. Dickey & Edward Moy | 1996–2026 | *XTerm Control Sequences (`ctlseqs`)* (`?1049h`/`?1049l` alt screen, SGR 1006 mouse, `?1004h` focus, `?2004h` bracketed paste, `?2026h/l` synchronized output, TrueColor `38;2`/`48;2`, curly underline `4:3`, `58:2`, OSC 0/1/2/4/10–12/52/104/110–112) | https://invisible-island.net/xterm/ctlseqs/ctlseqs.html | `vt/osc.xu`, `vt/sgr.xu`, `vt/grid.xu`, `engine/termview.xu` |
| 5 | Egmont Koblinger, George Nachman & FinalTerm contributors | 2017–2026 | *OSC 8 Hyperlinks Specification* & *iTerm2 Proprietary Escape Codes* (OSC 7, OSC 8, OSC 9, OSC 133 semantic prompts A/B/C/D, OSC 777, OSC 1337) | https://iterm2.com/documentation-escape-codes.html | `vt/osc.xu`, `render/pane_render.xu`, `app/workspace.xu`, `app/workspace_custom.xu` |
| 6 | The Unicode Consortium | 2024 | *Unicode Standard Annex #11: East Asian Width* | https://www.unicode.org/reports/tr11/ | `core/utf8_width.xu`, `vt/grid.xu` |
| 7 | The Unicode Consortium | 2024 | *Unicode Standard Annex #29: Unicode Text Segmentation* (extended grapheme clusters, ZWJ, variation selectors, combining marks) | https://www.unicode.org/reports/tr29/ | `core/utf8_width.xu`, `vt/grid.xu` |
| 8 | IEEE & The Open Group | 2024 | *POSIX.1-2024 / IEEE Std 1003.1-2024* (Shell Command Language & General Terminal Interface: `posix_openpt`, `grantpt`, `unlockpt`, `ptsname`, `termios`, `TIOCSWINSZ`) | https://pubs.opengroup.org/onlinepubs/9799919799/ | `pty/posix_pty.xu`, `pty/pty.xu`, `shell/lexer_ast.xu`, `shell/shell.xu`, `shell/builtins.xu`, `shell/builtins_fs.xu`, `shell/host_exec.xu` |
| 9 | Microsoft Corporation | 2018–2025 | *Windows Pseudo Console (ConPTY) API* (`CreatePseudoConsole`, `ResizePseudoConsole`, `ClosePseudoConsole`, `PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE`) | https://learn.microsoft.com/en-us/windows/console/creating-a-pseudoconsole-session | `pty/win_conpty.xu`, `platform/windows.xu` |
| 10 | Yoav Nir & Adam Langley (after Daniel J. Bernstein) | 2018 | *RFC 8439: ChaCha20 and Poly1305 for IETF Protocols* (`XuDisplayD` AEAD input ring framing on XUOS) | https://www.rfc-editor.org/rfc/rfc8439 | `platform/xuos_abi.xu` |

## Bundled Fonts

Fonts under `assets/` (`font.ttf`, `mono.ttf`, `cjk.ttf`, `icons.ttf`) are redistributed under SIL OFL 1.1 / Apache 2.0 terms; see [`assets/FONT_LICENSE.txt`](assets/FONT_LICENSE.txt).
