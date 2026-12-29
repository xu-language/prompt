# 令台 (Prompt)

**令台 / Prompt**（Bundle ID：`org.xulang.prompt`）是从 XUOS 体系独立解耦的纯 Xu 跨平台 GPU/帧缓冲终端模拟器、DEC VT500 状态机内核、多后端原生 PTY 复用器、可嵌入 `TermView` 终端组件及交互式 Shell（`xush`）一体化仓库。

## 核心架构

仓库采用严格的 11 包单向无环分层架构（单文件 `< 800` 行，对 `../xuos` 零源码与构建期耦合）：

1. `core/`：零 GC 基础原语、16 字节 `u8x16` SIMD ASCII 快速扫描器、UTF-8 与 Unicode UAX #11 东亚字符宽度 / UAX #29 字素簇度量、内置 6 套配色主题（Obsidian Dark、Paper Light、Dracula、Nord、Solarized Dark、Gruvbox Dark）与自定义 Hex 覆盖、多场景 Profile（`default` / `coding` / `presentation` / `ops`）及 `config.xun` 双向解析与序列化器（支持 `copy_on_select`、`cursor_blink`、`tab_bar_mode`、`chrome_style`）。
2. `i18n/`：内置 `zh-CN`、`en-US`、`ja-JP` 三语本地化词典。
3. `platform/`：宿主桌面无边框窗口（`#window`）、Metal GPU 交换链呈现（`#gpu`）与软件脏行回退、无头 PNG 截图编码（`#image/png`），以及自包含的 XUOS Ring-3 `XuRing` + `XuDisplayD` ChaCha20-Poly1305 AEAD 输入通道 + VMO 零拷贝帧缓冲后端。
4. `vt/`：完整 14 状态 Paul Williams DEC VT500 状态机（含 `u8x16` SIMD Ground 快路径）、紧凑型 `Cell` 与 `TermRow`、O(1) 环形回滚缓冲区 `ScrollbackRing`、主备双屏切换（`?1049h`/`?1049l`）、`DECSTBM` 滚动区、DEC Special Graphics 制表符、窗口缩放软换行重排（Reflow）、SGR 1006 鼠标编码、Bracketed Paste 注入清洗，以及 OSC 0/1/2/7/8/9/10/11/12/52/110-112/133/777/1337 语义与动态外观协议。
5. `pty/`：多后端会话租约与非阻塞字节复用层，统一封装进程内确定性 `xush` 通道、POSIX 原生伪终端（`posix_openpt`/`grantpt`/`unlockpt`/`ptsname`、`TIOCSWINSZ`/`SIGWINCH`、`fork`/`setsid`/`TIOCSCTTY`/`execvp`）、Windows 10+ 原生 ConPTY 伪控制台（`CreatePseudoConsole`/`ResizePseudoConsole`/`ClosePseudoConsole` + `PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE` 及旧系统管道自动回退）及 XUOS Ring-3 `XuChannel` 能力句柄对。
6. `shell/`：完整 `xush` 脚本与交互语言引擎，支持词法/AST 解析、单双引号与转义、参数展开（`${VAR:-def}`、`${VAR:=def}`、`${VAR:+alt}`、`${#VAR}`、`$?`、`$$`、`$#`、`$1..$9`、`$@`）、命令替换 `$(...)`、多级管道 `|`、逻辑短路 `&&`/`||`/`;`/`!`、文件重定向（`<`、`>`、`>>`、`2>`、`2>>`、`2>&1`）、通配符展开（`*`、`?`、`[a-z]`）、别名、自定义函数、`if/then/else/fi` 与 `for/in/do/done` 控制流、`~/.xushrc` 自动加载、40+ 内置命令及宿主 `$PATH` 外部程序执行。
7. `comp/`：上下文感知补全引擎，覆盖内置命令、别名、函数、`$PATH` 可执行程序、`$VAR`/`${VAR}` 环境变量、`ui` 子命令与主题/布局枚举值、`git` 子命令、`export`/`unset` 变量名，以及目录专属（`cd`/`pushd`/`mkdir`）与通用路径补全。
8. `zle/`：Zsh/Fish 风格交互行编辑器，具备实时 TrueColor 语法高亮（有效命令/未知命令波浪线/管道操作符/引号字符串/变量/参数选项）、历史幽灵自动建议（`Right`/`End`/`Ctrl+E` 整行采纳、`Alt+F` 逐词采纳）、Readline/Emacs 光标与剪切环（`Ctrl+A/E/B/F/D/K/U/W/Y/T/L`、`Alt+B/F/Backspace`）、前缀过滤上下历史、`Ctrl+R` 反向增量历史搜索及持久化 `xush_history`。
9. `render/`：基于 `#ui/font` 的等宽 + 中日韩 CJK + UI + `XuIcons` 字体栈、可调字号/行高/字距/内边距、非活跃分屏变暗遮罩（Inactive Pane Dimming）、波浪彩色下划线与 OSC 133 侧边栏状态徽章渲染。
10. `engine/`：可嵌入 `TermView` 组件 API，支持内置 `xush` 与原生外部 PTY Shell（`--shell system` 或 `--shell /bin/zsh`）双模式、鼠标拖拽选词、双击选词/三击选行、选中即复制（`copy_on_select`）、`Cmd+Click` 提取 OSC 8 超链接、SGR 1006 鼠标事件透传（按住 `Alt` 强制选词）、视觉响铃闪烁及 JSON 诊断快照导出。
11. `app/`：多标签页 + 二叉树水平/垂直分屏工作区，支持鼠标拖拽分隔条实时调比、单窗格最大化缩放（`Cmd+Shift+Enter`）、多窗格广播输入（`Cmd+Shift+I`）、关闭窗格/标签页自动坍缩分屏树（`Cmd+W`）、模糊搜索命令面板（`Cmd+Shift+P`）、OSC 9/777 浮动通知横幅、一键复制上次命令输出（`Cmd+Shift+C`）、语义提示符跳转（`Cmd+Up`/`Cmd+Down`）、浮动搜索栏（`Cmd+F`）及外观偏好设置抽屉（`Cmd+,`）。

## 界面自定义体系

用户可通过以下四种方式实时定制并持久化界面外观：
- **交互式外观抽屉（`Cmd+,` 或右上角 `*` 按钮）与模糊命令面板（`Cmd+Shift+P` 或右上角 `>` 按钮）**：实时切换场景 Profile、6 套主题配色、6 色品牌强调色色板、`Full`/`Compact`/`Zen` 窗口布局、标签栏位置（`Top`/`Bottom`/`Auto`/`Hidden`）、字号与行高（`100%`/`115%`/`130%`）、窗格内边距、非活跃分屏变暗比例、光标形状（`Block`/`Bar`/`Underline`）、OSC 133 语义边栏与状态栏显隐，并一键写回 `config.xun`。
- **配置文件（`config.xun`）**：支持全局排版/边距/快捷键绑定、`copy_on_select`、默认 `shell`（`xush` / `system` / 自定义路径）、自定义 `#RRGGBB` 色彩覆盖与多组 `[profile.<name>]` 预设。
- **Shell 与转义序列实时联动**：在 `xush` 中执行 `ui theme nord`、`ui profile coding`、`ui chrome zen`、`ui tabbar bottom`、`ui cursor bar`、`ui accent #38BDF8`、`ui bg #10141C`，或由任意终端程序发送 `OSC 1337;SetProfile=...` 与 `OSC 10/11/12` 动态改色。
- **CLI 启动参数**：`--shell <xush|system|/path>`、`--theme <name>`、`--profile <name>`、`--chrome <full|compact|zen>`、`--font-size <px>`、`--prefs`、`--palette`。

## 构建与门禁验证

```bash
make build              # 构建宿主原生程序 build/prompt 与 build/xush
make test               # 运行 VT500 + PTY + xush + ZLE + 工作区全量回归测试（94 项断言）
make smoke              # 运行无头自检与 xush 管道验证
make check              # 执行 10 目标 prompt + 8 目标 xush 跨平台静态类型检查
make verify-standalone  # 在 /tmp 隔离目录验证零外部耦合 18 目标检查
make xuos-x64 xuos-arm64
python3 scripts/check_layering.py
python3 scripts/check_version.py
```

## 开源许可

代码采用 MIT 许可证发布；`assets/` 内置字体遵循 SIL OFL 1.1 / Apache 2.0 协议（详见 `assets/FONT_LICENSE.txt`）。
