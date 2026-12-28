# 令台 (Prompt)

**令台 / Prompt**（Bundle ID：`org.xulang.prompt`）是从 XUOS 体系独立解耦的纯 Xu 跨平台终端模拟器、DEC VT500 状态机内核、可嵌入 `TermView` 终端组件及交互式 Shell（`xush`）一体化仓库。

## 核心架构

仓库采用严格的 11 包单向无环分层架构（单文件 `< 800` 行，对 `../xuos` 零源码与构建期耦合）：

1. `core/`：零 GC 基础原语、16 字节 `u8x16` SIMD ASCII 快速扫描器、UTF-8 与 Unicode UAX #11 东亚字符宽度 / UAX #29 字素簇度量、内置 6 套配色主题（Obsidian Dark、Paper Light、Dracula、Nord、Solarized Dark、Gruvbox Dark）与自定义 Hex 覆盖、多场景 Profile（`default` / `coding` / `presentation` / `ops`）及 `config.xun` 双向解析与序列化器。
2. `i18n/`：内置 `zh-CN`、`en-US`、`ja-JP` 三语本地化词典。
3. `platform/`：宿主桌面无边框窗口（`#window`）、Metal GPU 交换链呈现（`#gpu`）与软件脏行回退、无头 PNG 截图编码（`#image/png`），以及自包含的 XUOS Ring-3 `XuRing` + `XuDisplayD` ChaCha20-Poly1305 AEAD 输入通道 + VMO 零拷贝帧缓冲后端。
4. `vt/`：完整 14 状态 Paul Williams DEC VT500 状态机（含 `u8x16` SIMD Ground 快路径）、紧凑型 `Cell` 与 `TermRow`、O(1) 环形回滚缓冲区 `ScrollbackRing`、主备双屏切换（`?1049h`/`?1049l`）、`DECSTBM` 滚动区、DEC Special Graphics 制表符、窗口缩放软换行重排（Reflow）、Bracketed Paste 注入清洗，以及 OSC 0/1/2/7/8/9/10/11/12/52/110-112/133/777/1337 语义与动态外观协议。
5. `pty/`：会话租约与双向字节通道传输抽象及窗口尺寸同步。
6. `shell/`：`xush` 引导命令解释器，原生输出 OSC 7 工作目录、OSC 133（`A/B/C/D;exit`）语义提示符标记及 `ui` 实时界面定制内置命令。
7. `comp/`：命令与参数前缀补全引擎。
8. `zle/`：交互式行编辑器（ZLE）缓冲区、光标移动与历史记录状态机。
9. `render/`：基于 `#ui/font` 的等宽 + 中日韩 CJK + UI + `XuIcons` 字体栈、可调字号/行高/字距/内边距、非活跃分屏变暗遮罩（Inactive Pane Dimming）、波浪彩色下划线与 OSC 133 侧边栏状态徽章渲染。
10. `engine/`：可嵌入 `TermView` 组件 API、无头帧渲染与 JSON 诊断快照导出。
11. `app/`：多标签页 + 二叉树水平/垂直分屏（Split Pane）工作区、三种窗口形态（`Full` / `Compact` 紧凑一体栏 / `Zen` 沉浸无框模式）、交互式外观偏好设置抽屉（`Cmd+,`）、语义命令跳转（`Cmd+Up`/`Cmd+Down`）与浮动搜索栏（`Cmd+F`）。

## 界面自定义体系

用户可通过以下四种方式定制并持久化界面外观：
- **交互式外观抽屉（`Cmd+,` 或右上角 `*` 按钮）**：实时切换场景 Profile、6 套主题配色、`Full`/`Compact`/`Zen` 窗口布局、字号与行高（`100%`/`115%`/`130%`）、窗格内边距、非活跃分屏变暗比例、光标形状（`Block`/`Bar`/`Underline`）、OSC 133 语义边栏与状态栏显隐，并一键写回 `config.xun`。
- **配置文件（`config.xun`）**：支持全局排版/边距/快捷键绑定、自定义 `#RRGGBB` 色彩覆盖与多组 `[profile.<name>]` 预设。
- **Shell 与转义序列实时联动**：在 `xush` 中执行 `ui theme nord`、`ui profile coding`、`ui cursor bar`、`ui bg #10141C`，或由任意终端程序发送 `OSC 1337;SetProfile=...` 与 `OSC 10/11/12` 动态改色。
- **CLI 启动参数**：`--theme <name>`、`--profile <name>`、`--chrome <full|compact|zen>`、`--font-size <px>`、`--prefs`。

## 构建与门禁验证

```bash
make build              # 构建宿主原生程序 build/prompt 与 build/xush
make test               # 运行 VT500 单元测试、UI 定制测试与 SIMD 吞吐基准
make smoke              # 运行无头自检模式
make check              # 执行 10 目标跨平台静态类型与编译检查
make xuos-x64 xuos-arm64
python3 scripts/check_layering.py
python3 scripts/check_version.py
```

## 开源许可

代码采用 MIT 许可证发布；`assets/` 内置字体遵循 SIL OFL 1.1 / Apache 2.0 协议（详见 `assets/FONT_LICENSE.txt`）。
