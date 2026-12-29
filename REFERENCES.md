# Technical Standards & Architectural References

Prompt (`org.xulang.prompt`) and `xush` implement published terminal, Unicode, and POSIX shell specifications cleanly from specification documents without copying GPL/LGPL source code:

1. **ECMA-48 (5th Edition, June 1991) / ISO/IEC 6429:1992**:
   - *Control Functions for Coded Character Sets*: C0/C1 control codes, CSI parameter and subparameter sequences (`:` and `;` separators), SGR graphic rendition attributes, cursor positioning, and erase/scroll operations.
2. **DEC VT100 / VT220 / VT500 Programmer Reference Manuals & State Machine**:
   - Digital Equipment Corporation, *VT510/VT520/VT525 Video Terminal Programmer Information* (EK-VT520-RM): `DECSTBM` top/bottom scroll margins, `DECAWM` right-margin pending wrap, `DECSC`/`DECRC` cursor save/restore, `DECCKM` cursor key mode, and DEC Special Graphics character set (`ESC ( 0`).
   - Paul Flo Williams, *A parser for DEC's ANSI-compatible video terminals*: 14-state byte-level state machine (`GROUND`, `ESCAPE`, `ESCAPE_INTERMEDIATE`, `CSI_ENTRY`, `CSI_PARAM`, `CSI_INTERMEDIATE`, `CSI_IGNORE`, `DCS_ENTRY`, `DCS_PARAM`, `DCS_INTERMEDIATE`, `DCS_PASSTHROUGH`, `DCS_IGNORE`, `OSC_STRING`, `SOS_PM_APC_STRING`).
3. **XTerm Control Sequences & Modern Terminal Extensions**:
   - Thomas E. Dickey & Edward Moy, *XTerm Control Sequences*: Alternate Screen Buffer (`?47h`, `?1047h`, `?1049h`/`?1049l`), SGR 1006 extended mouse reporting (`?1006h`), focus reporting (`?1004h`), Bracketed Paste (`?2004h`), OSC 4/104 dynamic indexed color palette query/set/reset, OSC 10–12/110–112 dynamic foreground/background/cursor colors, and OSC 52 clipboard protocol.
   - Synchronized Output (`DECSET ?2026h` / `?2026l`): Atomic frame batching during multi-chunk TUI redraws.
   - OSC 8 Hyperlinks Specification (Egmont Koblinger et al.): Inline URI linking (`OSC 8 ; params ; uri ST`).
   - FinalTerm / iTerm2 Shell Integration (`OSC 133` & `OSC 7` & `OSC 1337`): Prompt start (`A`), command input start (`B`), command execution start (`C`), and command completion with exit status (`D;exit`), enabling semantic prompt navigation, output extraction, and duration/status gutter badges.
4. **Unicode Standard (UAX #11 & UAX #29)**:
   - *Unicode Standard Annex #11: East Asian Width* and Markus Kuhn's `wcwidth` model: 0-column combining marks/joiners, 1-column narrow glyphs, and 2-column CJK Ideographs, Hangul Syllables, Fullwidth Forms, and Emoji blocks.
   - *Unicode Standard Annex #29: Unicode Text Segmentation*: Extended grapheme cluster continuation (`ZWJ` `U+200D`, Variation Selectors `U+FE00..U+FE0F`, combining diacritical marks) attached to a base terminal `Cell`.
5. **IEEE Std 1003.1-2024 (POSIX.1-2024)**:
   - *Shell & Utilities Volume, Section 2 (Shell Command Language)* and *General Terminal Interface (`termios` / pseudo-terminal window size)*: Foundation for `pty/` lease lifecycle and `xush` command execution semantics.
