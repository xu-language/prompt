# Contributing to `prompt`

Thank you for your interest in contributing to **Prompt (令台)**!

This repository is licensed under the [MIT License](LICENSE), is open to community Pull Requests, and follows the [XU GitHub Repository Rules](https://github.com/xulang-org/xulang-org/blob/main/.github/REPOSITORY_RULES.md) and [XU Coding Standards](https://github.com/xulang-org/xu/blob/main/.github/XU_CODING_STANDARDS.md).

## Workflow

1. Fork this repository and create a task branch from `dev`.
2. Make focused changes and open a Pull Request targeting `dev` (`main` is reserved for verified releases and hotfixes).
3. Keep version metadata synchronized across `VERSION`, `xu.xun`, `manifest.xun`, and `core/primitives.xu` (`PROMPT_VERSION`) when releasing.
4. Keep your genuine Git author identity; do not add unconfirmed `Co-authored-by:` trailers.
5. Update [REFERENCES.md](REFERENCES.md) whenever adding or modifying algorithms, protocols, RFCs, papers, or technical standards.
6. Respect the strict 11-package acyclic dependency DAG and `< 800` lines per `.xu` source file limit enforced by `scripts/check_layering.py`.

## Verification

Ensure you have the Xu compiler toolchain matching `xu.xun` installed on your `PATH` (or a sibling `../xu/bin/xu` checkout), then run from the repository root:

```sh
python3 scripts/check_layering.py
python3 scripts/check_version.py
make check
make build
make test
make smoke
```

When changing desktop UI or cross-platform code, verify the applicable targets (including `make xuos-x64 xuos-arm64`) and include the test summary in your Pull Request.

Do not commit build outputs (`build/`, `dist/`, `site/dist/`, `Prompt.app/`), archives (`*.tar.gz`, `*.zip`), logs, debug screenshots, or local-only files. Stage explicit file paths and run `python3 scripts/check_git_hygiene.py --staged` before committing.
