HOST_XU_ROOT ?= $(abspath ../xu)
HOST_XU_BIN := $(HOST_XU_ROOT)/bin/xu
ifeq ($(origin XU), undefined)
ifneq ($(wildcard $(HOST_XU_BIN)),)
XU := $(HOST_XU_BIN)
export XU_ROOT := $(HOST_XU_ROOT)
export XU_STDLIB_ROOT := $(HOST_XU_ROOT)/src
export XUPATH := $(HOST_XU_ROOT)/src
else
XU := xu
endif
endif

ifeq ($(OS),Windows_NT)
PROMPT_BIN := build/prompt.exe
XUSH_BIN := build/xush.exe
else
PROMPT_BIN := build/prompt
XUSH_BIN := build/xush
endif

APP_SRCS := $(shell find . -maxdepth 3 -name '*.xu' ! -path './tests/*' ! -name '*_test.xu') xu.xun
OUT ?= build/screenshot.png

.PHONY: all build prompt xush run smoke bench screenshot test verify-layering verify-version verify-standalone check macos-arm64 macos-x64 linux-x64 linux-arm64 linux-riscv64 linux-loongarch64 windows-x64 windows-arm64 xuos-x64 xuos-arm64 all-targets clean

all: build

build: $(PROMPT_BIN) $(XUSH_BIN)

prompt: $(PROMPT_BIN)

xush: $(XUSH_BIN)

$(PROMPT_BIN): $(APP_SRCS)
	@mkdir -p build
	$(XU) build . -o $(PROMPT_BIN)

$(XUSH_BIN): $(APP_SRCS)
	@mkdir -p build
	$(XU) build cmd/xush/main.xu -o $(XUSH_BIN)

run: $(PROMPT_BIN)
	./$(PROMPT_BIN)

smoke: $(PROMPT_BIN) $(XUSH_BIN)
	./$(PROMPT_BIN) --smoke
	./$(XUSH_BIN) --version
	./$(XUSH_BIN) -c "status"
	./$(XUSH_BIN) -c "printf 'a\nb\na\n' | grep a | wc -l"

screenshot: $(PROMPT_BIN)
	./$(PROMPT_BIN) --headless --screenshot $(OUT)

test:
	$(XU) run tests/vt_test.xu
	$(XU) run tests/shell_pty_test.xu

bench:
	$(XU) run tests/vt_test.xu -- --bench

verify-layering:
	python3 scripts/check_layering.py

verify-version:
	python3 scripts/check_version.py

verify-standalone:
	@rm -rf /tmp/prompt_standalone_verify && mkdir -p /tmp/prompt_standalone_verify
	@rsync -a --exclude='.git' --exclude='build' . /tmp/prompt_standalone_verify/
	@cd /tmp/prompt_standalone_verify && \
	for t in macos-arm64 macos-x64 linux-x64 linux-arm64 linux-riscv64 linux-loongarch64 windows-x64 windows-arm64 xuos-x64 xuos-arm64; do \
		echo "=== standalone $$t ==="; \
		$(XU) check --target=$$t . || { rm -rf /tmp/prompt_standalone_verify; exit 1; }; \
	done && \
	for t in macos-arm64 macos-x64 linux-x64 linux-arm64 linux-riscv64 linux-loongarch64 windows-x64 windows-arm64; do \
		echo "=== standalone xush $$t ==="; \
		$(XU) check --target=$$t cmd/xush/main.xu || { rm -rf /tmp/prompt_standalone_verify; exit 1; }; \
	done
	@rm -rf /tmp/prompt_standalone_verify
	@echo "PASS: standalone 10-target prompt + 8-target xush check clean"

check:
	$(XU) check --target=macos-arm64 .
	$(XU) check --target=macos-x64 .
	$(XU) check --target=linux-x64 .
	$(XU) check --target=linux-arm64 .
	$(XU) check --target=linux-riscv64 .
	$(XU) check --target=linux-loongarch64 .
	$(XU) check --target=windows-x64 .
	$(XU) check --target=windows-arm64 .
	$(XU) check --target=xuos-x64 .
	$(XU) check --target=xuos-arm64 .
	$(XU) check --target=macos-arm64 cmd/xush/main.xu
	$(XU) check --target=macos-x64 cmd/xush/main.xu
	$(XU) check --target=linux-x64 cmd/xush/main.xu
	$(XU) check --target=linux-arm64 cmd/xush/main.xu
	$(XU) check --target=linux-riscv64 cmd/xush/main.xu
	$(XU) check --target=linux-loongarch64 cmd/xush/main.xu
	$(XU) check --target=windows-x64 cmd/xush/main.xu
	$(XU) check --target=windows-arm64 cmd/xush/main.xu

macos-arm64: build/prompt-macos-arm64
build/prompt-macos-arm64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=macos-arm64 . -o $@

macos-x64: build/prompt-macos-x64
build/prompt-macos-x64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=macos-x64 . -o $@

linux-x64: build/prompt-linux-x64
build/prompt-linux-x64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-x64 . -o $@

linux-arm64: build/prompt-linux-arm64
build/prompt-linux-arm64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-arm64 . -o $@

linux-riscv64: build/prompt-linux-riscv64
build/prompt-linux-riscv64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-riscv64 . -o $@

linux-loongarch64: build/prompt-linux-loongarch64
build/prompt-linux-loongarch64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-loongarch64 . -o $@

windows-x64: build/prompt-windows-x64.exe
build/prompt-windows-x64.exe: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=windows-x64 . -o $@

windows-arm64: build/prompt-windows-arm64.exe
build/prompt-windows-arm64.exe: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=windows-arm64 . -o $@

xuos-x64: build/prompt.xex
build/prompt.xex: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=xuos-x64 . -o $@

xuos-arm64: build/prompt-arm64.xex
build/prompt-arm64.xex: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=xuos-arm64 . -o $@

all-targets: macos-arm64 macos-x64 linux-x64 linux-arm64 linux-riscv64 linux-loongarch64 windows-x64 windows-arm64 xuos-x64 xuos-arm64

clean:
	rm -rf build
