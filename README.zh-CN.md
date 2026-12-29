# 令台 (Prompt)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Xu Ecosystem](https://img.shields.io/badge/Xu-生态-E11D48.svg)](https://prompt.xulang.org/zh/)

**令台 / Prompt**（Bundle ID：`org.xulang.prompt`）是从 XUOS 体系独立解耦的纯 Xu 跨平台 GPU/帧缓冲终端模拟器、DEC VT500 状态机内核、多后端原生 PTY 复用器、可嵌入 `TermView` 终端组件及交互式 Shell（`xush`）一体化仓库。官网：[prompt.xulang.org](https://prompt.xulang.org/zh/)。

## 核心架构

仓库采用严格的 11 包单向无环分层架构（单文件 `< 800` 行，对 `../xuos` 零源码与构建期耦合）：

1. `core/`：零 GC 基础原语、16 字节 `u8x16` SIMD ASCII 快速扫描器、UTF-8 与 Unicode UAX #11 东亚字符宽度 / UAX #29 字素簇度量、内置 8 套配色主题（Obsidian Dark、Paper Light、Dracula、Nord、Solarized Dark、Gruvbox Dark、Tokyo Night、Catppuccin Mocha）与自定义 Hex 覆盖、多场景 Profile（`default` / `coding` / `presentation` / `ops`）及 `config.xun` 双向解析与序列化器（支持 `copy_on_select`、`cursor_blink`、`option_as_meta`、`auto_close_session`、`confirm_multiline_paste`、`show_timestamps`、`tab_bar_mode`、`chrome_style`）。
2. `i18n/`：内置 `zh-CN`、`en-US`、`ja-JP` 三语本地化词典。
3. `platform/`：宿主桌面无边框窗口（`#window`）、Metal GPU 交换链呈现（`#gpu`）与软件脏行回退、无头 PNG 截图编码（`#image/png`），以及自包含的 XUOS Ring-3 `XuRing` + `XuDisplayD` ChaCha20-Poly1305 AEAD 输入通道 + VMO 零拷贝帧缓冲后端。
4. `vt/`：完整 14 状态 Paul Williams DEC VT500 状态机（含 `u8x16` SIMD Ground 快路径）、紧凑型 `Cell` 与 `TermRow`、O(1) 环形回滚缓冲区 `ScrollbackRing`、主备双屏切换（`?1049h`/`?1049l`）、`DECSTBM` 滚动区、DEC Special Graphics 制表符、窗口缩放软换行重排（Reflow）、SGR 1006 鼠标编码、Bracketed Paste 注入清洗，以及 OSC 0/1/2/7/8/9/10/11/12/52/110-112/133/777/1337 语义与动态外观协议。
5. `pty/`：多后端会话租约与非阻塞字节复用层，统一封装进程内确定性 `xush` 通道、POSIX 原生伪终端（`posix_openpt`/`grantpt`/`unlockpt`/`ptsname`、`TIOCSWINSZ`/`SIGWINCH`、`fork`/`setsid`/`TIOCSCTTY`/`execvp`）、Windows 10+ 原生 ConPTY 伪控制台（`CreatePseudoConsole`/`ResizePseudoConsole`/`ClosePseudoConsole` + `PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE` 及旧系统管道自动回退）及 XUOS Ring-3 `XuChannel` 能力句柄对。
6. `shell/`：完整 `xush` 脚本与交互语言引擎，支持词法/AST 解析、单双引号与转义、参数展开（`${VAR:-def}`、`${VAR:=def}`、`${VAR:+alt}`、`${#VAR}`、`$?`、`$$`、`$#`、`$1..$9`、`$@`）、命令替换 `$(...)`、多级管道 `|`、逻辑短路 `&&`/`||`/`;`/`!`、文件重定向（`<`、`>`、`>>`、`2>`、`2>>`、`2>&1`）、通配符展开（`*`、`?`、`[a-z]`）、别名、自定义函数、`if/then/else/fi` 与 `for/in/do/done` 控制流、`~/.xushrc` 自动加载、40+ 内置命令（含 POSIX `ls -l` 用户/用户组列）、前台交互 TUI PTY 接管（`vi`/`vim`/`htop`）及宿主 `$PATH` 外部程序执行。
7. `comp/`：上下文感知补全引擎，覆盖内置命令、别名、函数、`$PATH` 可执行程序、`$VAR`/`${VAR}` 环境变量、`ui` 子命令与主题/布局枚举值、`git` 子命令、`export`/`unset` 变量名，以及目录专属（`cd`/`pushd`/`mkdir`）与通用路径补全。
8. `zle/`：Zsh/Fish 风格交互行编辑器，具备实时 TrueColor 语法高亮（有效命令/未知命令波浪线/管道操作符/引号字符串/变量/参数选项）、历史幽灵自动建议（`Right`/`End`/`Ctrl+E` 整行采纳、`Alt+F` 逐词采纳）、Readline/Emacs 光标与剪切环（`Ctrl+A/E/B/F/D/K/U/W/Y/T/L`、`Alt+B/F/Backspace`）、前缀过滤上下历史、`Ctrl+R` 反向增量历史搜索及持久化 `xush_history`。
9. `render/`：基于 `#ui/font` 的等宽 + 中日韩 CJK + `mono.ttf` 符号回退 + UI + `XuIcons` 字体栈、`#ui/widgets` XDF1 离线光栅桥接（`widget_bridge.xu`）、可调字号/行高/字距/内边距、非活跃分屏变暗遮罩（Inactive Pane Dimming）、波浪彩色下划线与 OSC 133 侧边栏状态徽章渲染。
10. `engine/`：可嵌入 `TermView` 组件 API，支持内置 `xush` 与原生外部 PTY Shell（`--shell system` 或 `--shell /bin/zsh`）双模式、鼠标拖拽选词、双击选词/三击选行、选中即复制（`copy_on_select`）、`Cmd+Click` 提取 OSC 8 超链接、SGR 1006 鼠标事件透传（按住 `Alt` 强制选词）、视觉响铃闪烁及 JSON 诊断快照导出。
11. `app/`：连通式抬起标签栏（Lifted Tab Strip）与二叉树水平/垂直分屏工作区，支持鼠标拖拽分隔条实时调比、窗口置顶（`Cmd+Shift+A`）与磁吸/贴边/顶部下拉吸附（`Cmd+Shift+U`、`Ctrl+Alt+方向键`）、macOS AppKit/Metal 真透窗半透明背景、单窗格最大化缩放（`Cmd+Shift+Enter`）、多窗格广播输入（`Cmd+Shift+I`）、关闭窗格/标签页自动坍缩分屏树（`Cmd+W`）、方向键几何切屏（`Cmd+Alt+Arrow`）、标签切换（`Cmd+Shift+[`/`]`）、双击标签行内重命名、标签 `×` 关闭、右键上下文菜单、停靠式工具侧栏（`--toolbelt`）、多行粘贴确认弹窗与粘贴历史、模糊搜索命令面板（`Cmd+Shift+P`）、顶层 OSC 9/777 浮动通知横幅、一键复制上次命令输出（`Cmd+Shift+C`）、语义提示符跳转（`Cmd+Up`/`Cmd+Down`）、带琥珀色行内高亮与 `[▲]/[▼]/[×]` 按钮的浮动搜索栏（`Cmd+F`）、锚定式 `#ui/widgets` 吸附弹窗（`264x240`），以及基于 `#ui/widgets` 的 5 页签居中设置弹窗（`Cmd+,`，`760x548`）。

## 界面自定义体系

用户可通过以下四种方式实时定制并持久化界面外观：
- **5 页签 `#ui/widgets` 设置弹窗（`Cmd+,`）、吸附弹窗与命令面板（`Cmd+Shift+P`）**：居中 `760x548` 弹窗采用原生 `#ui/widgets` 控件（`tabs`、`segmented`、`switch_control`、`slider`、`stepper`、`select_box`、`list_box`、`input`、`badge`），包含「通用 / 外观 / 配置预设 / 配色 / 快捷键」5 个页签，支持默认 `shell`（`system` PTY `-l` / 内置 `xush`）切换与热重启、`Option 发送 Esc+ | 普通字符`、时间戳、退出自动关窗、多行粘贴确认、窗口置顶与边缘吸附、可拖拽不透明度（`10..100%`）与失焦变暗（`0..60%`）滑块、Profile 新建/删除/快捷编辑、8 套主题、5 核心色槽与 16 ANSI 色块及实时 `#RRGGBB` Hex 编辑、分页 26 项快捷键实时录制及原子保存。
- **配置文件（`config.xun`）**：支持 `font_family`（内置/系统字体名/自定义 `.ttf/.otf/.ttc` 路径）、`background_opacity_pct`、`always_on_top`、`magnetic_snap`、`window_snap`、`window_width`/`window_height`、`shell` / `shell_args` / `startup_cwd`、`xush_prompt` / `show_welcome` / ZLE 配置、自定义 `#RRGGBB` 与 `custom_ansi_0..15` 调色板覆盖、完整组合键 `keybind_*`（无损双向序列化）、顶层 `profile = "<name>"` 自动激活，以及支持可选 `tab_bar_mode`、`background_opacity_pct`、`shell`、`startup_cwd`、`custom_accent` 的 `[profile.<name>]` 预设。
- **Shell 与转义序列实时联动**：在 `xush` 或 `~/.xushrc`（启动时完整保留 `ui` 等命令产生的 OSC 输出）中执行 `ui theme|profile|chrome|tabbar|font|font-family|cellwidth|opacity|pin|snap|visor|magnetic_snap|locale|scrollbar|scrollback|osc52|paste-sanitize|blink|bell|copy-select|bold-bright|highlight|autosuggest|shell|title|bg|fg|cursor-color|selection|accent|ansi|save|reset`；通过 `$PROMPT`/`$PS1`（支持 `\u`/`\h`/`\w`/`\W`/`\g`/`\?`/`\$`）或 `fn xush_prompt()` 定制提示符；或由任意程序发送 `OSC 1337;SetProfile=...`、`OSC 4/104` 与 `OSC 10-12/110-112` 动态改色。
- **CLI 启动参数**：`--config <path.xun>`、`--shell <xush|system|/path>`、`--cwd <dir>`、`--theme <name>`、`--profile <name>`、`--chrome <full|compact|zen>`、`--font-family <name|/path.ttf>`、`--font-size <px>`、`--opacity <10..100>`、`--pin`、`--visor`、`--snap <mode>`、`--locale <tag>`、`--window-size <WxH>`、`--prefs`、`--palette`、`--toolbelt`。

## 构建与门禁验证

```bash
make build              # 构建宿主原生程序 build/prompt 与 build/xush
make test               # 运行 VT500 + PTY + xush + ZLE + 工作区全量回归测试（225 项断言）
make smoke              # 运行无头自检与 xush 管道验证
make check              # 执行 10 目标 prompt + 8 目标 xush 跨平台静态类型检查
make verify-standalone  # 在 /tmp 隔离目录验证零外部耦合 18 目标检查
make xuos-x64 xuos-arm64
python3 scripts/check_layering.py
python3 scripts/check_version.py
```

## 学术与技术标准致谢

Prompt 与 `xush` 遵循的终端模拟、Unicode、POSIX、ConPTY 与 RFC 标准文献及源码模块映射详见 [REFERENCES.md](REFERENCES.md)。

## 参与贡献与生态

欢迎提交 Issue 与 Pull Request，详见 [CONTRIBUTING.md](CONTRIBUTING.md)。Prompt 是 [Xu 官方生态](https://xulang.org/zh/ecosystem/) 成员。

## 开源许可

代码采用 [MIT 许可证](LICENSE) 发布（Copyright (c) 2026 xulang-org）；`assets/` 内置字体遵循 SIL OFL 1.1 / Apache 2.0 协议（详见 [`assets/FONT_LICENSE.txt`](assets/FONT_LICENSE.txt)）。
