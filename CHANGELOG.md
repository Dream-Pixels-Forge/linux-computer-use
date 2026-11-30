# Changelog

All notable changes to `linux-computer-use` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this
project adheres to [Semantic Versioning](https://semver.org/).

## [0.2.1] — 2026

### Fixed

- **MCP server compatibility with mcp 2.x SDK** (`mcp/server.py`, `agents/base.py`)
  - Import `MCPServer` from `mcp.server.mcpserver` (venv layout) with fallback to
    `mcp.server.fastmcp` (system layout), so the server starts under either SDK
    major-version layout.
  - Screenshot results use `ImageContent` with base64-encoded PNG data instead of
    the removed `mcp.server.mcpserver.Image`.
  - `ToolError` imported from `mcp.server.mcpserver.exceptions` with a local
    fallback class for layouts that don't export it.
- **Test suite**: `mcp.client.Client` import guarded with `ImportError` fallback
  and `pytest.skip()` so unit tests collect under either mcp layout.

### Added

- **`skills/linux-computer-use/SKILL.md`** — agent skill wrapping this package
  (quick start, MCP config, CLI commands, MCP tools, safety, troubleshooting).

## [0.2.0] — 2026

### Added

- **German QWERTZ uinput keyboard layout** (`LCU_WAYLAND_UINPUT=de`)
  - `drivers/uinput.py`: `_de_layout()` swaps the physical `y`/`z` key positions
    versus US QWERTY; remaining punctuation shares US codes pending full
    xkbcommon-driven tables.
  - `LAYOUTS` now registers both `"us"` and `"de"`; unknown layouts are refused
    with a clear message naming the supported set.
  - `key()` error messages now report the configured layout instead of
    hardcoding "US layout".
  - New `tests/unit/test_uinput.py` covering de layout codes, layout support,
    event emission, and failure modes (no `/dev/uinput` required).

- **Wayland toolkit coverage tests** (issue #12)
  - Qt6 (PySide6), Firefox, Chromium, LibreOffice static fixtures and
    parameterized live tests with skip-if-missing per toolkit.
  - CI installs `python3-pyside6` only; Electron, Chromium, LibreOffice, Firefox
    documented as skipped with blockers.
  - Truthful support matrix in `docs/design/wayland.md`.

- **Safe PyPI and GitHub release automation** (issue #8)
  - `.github/workflows/release.yml`: `validate → build → publish → release →
    verify` chain, tag `v*` push + `workflow_dispatch`, strict semver +
    `pyproject.toml` match, OIDC publish (no password), post-publish
    PyPI/tag/release/fresh-venv verification.
  - `tests/unit/test_release_workflow.py`: 15 contract tests.
  - `docs/releasing.md`: release procedure + PyPI trusted-publisher blocker.

### Fixed

- `drivers/uinput.py` module docstring said only `us` is supported; now documents
  `us` and `de`.
- `tests/unit/test_wayland_portal.py` match string updated for the new
  `de, us` layout list.
- Portal DBus mock XML extended with `NotifyPointerMotionAbsolute`,
  `NotifyPointerButton`, and `ScreenCast.SelectSources` methods.

## [0.1.1] — 2026

### Changed

- Version references across `package.json`, `pyproject.toml`,
  `src/python/linux_computer_use/__init__.py`, `SPEC.md`, `TESTING.md`,
  `SECURITY.md`, `WORKFLOW.md`, `docs/releasing.md`,
  `.github/workflows/release.yml`, and dev notes updated from `0.1.0` to `0.1.1`.

## [0.1.0] — 2026

### Added

- Initial release: unified Linux desktop control layer (MCP server).
- X11, Wayland, and AT-SPI drivers for desktop discovery, UI interaction
  (click/type/scroll/drag), and visual verification (screenshots).
- uinput virtual keyboard (US layout) for compositors without a portal.
- Portal token storage (keyring or file), sensitive-dialog blocking.

[0.2.1]: https://github.com/Dream-Pixels-Forge/linux-computer-use/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/Dream-Pixels-Forge/linux-computer-use/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/Dream-Pixels-Forge/linux-computer-use/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/Dream-Pixels-Forge/linux-computer-use/releases/tag/v0.1.0
