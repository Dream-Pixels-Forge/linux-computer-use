---
name: linux-computer-use
description: Control Linux desktop via MCP — interact with windows, click elements, type text, take screenshots, and drag-and-drop. Works with X11, Wayland (read-only), and AT-SPI accessibility. Use when automating desktop tasks, testing AI agents against real GUI apps, or integrating desktop control into workflows.
version: 0.2.0
author: Dream Pixels Forge
license: MIT
platforms: [linux]
---

# Linux Computer Use — Desktop Automation via MCP

This skill wraps the `linux-computer-use` Python package (this repo), a unified interface for desktop interaction across X11, Wayland, and AT-SPI accessibility layers. All files referenced below are relative to this repo root.

## Quick start

```bash
# 1. Install the package (editable, from this repo)
pip install -e .

# 2. Verify the CLI works
linux-computer-use status
# Expected: MCP: available, Version: 0.2.0

# 3. List open windows
linux-computer-use list-windows

# 4. Capture a desktop screenshot
linux-computer-use screenshot
# Prints a /tmp/.../desktop_1.png path
```

## Prerequisites

- **Linux desktop** with X11 (`DISPLAY=:0`) or Wayland
- **Python 3.12+**
- **System tools** (X11 route): `xdotool` for input
- **Python deps** (installed by `pip install -e .`): `mcp>=2,<3`, `Pillow>=10`, `PyGObject>=3.48`, `python-xlib>=0.3`, `fastapi`, `uvicorn`

## MCP server config

Add to your agent's MCP servers (stdio transport):

```json
{
  "mcpServers": {
    "linux-computer-use": {
      "command": "python3",
      "args": ["-m", "linux_computer_use.mcp"]
    }
  }
}
```

Or use the repo's venv Python (recommended — system python has an old `mcp`):

```json
{
  "command": ".venv/bin/python",
  "args": ["-m", "linux_computer_use.mcp"],
  "cwd": "/home/dimona/Dream-Pixels-Forge/Dev/cli/linux-computer-use"
}
```

## CLI commands

| Command | Description |
|---------|-------------|
| `status` | Show version + MCP availability |
| `list-windows` | Print all open windows (ID + title) |
| `screenshot [--window ID] [--output PATH]` | Capture desktop or a window to PNG |

## MCP tools

| Tool | Purpose | Key params |
|------|---------|------------|
| `list_windows` | Discover open windows | — |
| `get_window_state` | Window details + element tree | `window_id` |
| `click` | Click element or coordinate | `element`, `x`/`y`, `window_id` |
| `type_text` | Type into a field | `text`, `element`, `window_id` |
| `press_key` | Keyboard shortcut | `keys`, `window_id` |
| `drag` | Drag element-to-element | `from_element`, `to_element`, `window_id` |
| `scroll` | Scroll in an element | `direction`, `amount`, `element`, `window_id` |
| `screenshot_window` / `screenshot_desktop` / `screenshot_element` | Capture PNG | `window_id`, `element`, `region` |

## Example workflow (agent-driven)

```python
# 1. Discover windows
windows = await list_windows()
target = next(w for w in windows if "cli" in w.title.lower())

# 2. Inspect window state
state = await get_window_state(window_id=target.window_id)

# 3. Click an element
await click(element=3, window_id=target.window_id)

# 4. Verify with a screenshot
await screenshot_window(window_id=target.window_id)
```

## Safety

- X11 input uses `xdotool`/XTEST directly; no portal consent needed on X11.
- Wayland input goes through the desktop portal (user consent prompt).
- Password fields are guarded; typing into them is refused.
- `/dev/uinput` (virtual keyboard) requires explicit `LCU_WAYLAND_UINPUT=us\|de` opt-in.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `MCP: not available` | Use `.venv/bin/python`, not system python (old `mcp` package) |
| "No windows found" | Check `$DISPLAY` is set (X11) or `WAYLAND_DISPLAY` (Wayland) |
| Click/type does nothing | Install `xdotool`; verify the target window has focus |
| `ModuleNotFoundError: mcp.server.mcpserver` | System `mcp` too old — use the repo venv |

## Repo reference docs

- `README.md` — package overview
- `SPEC.md` — full specification
- `TESTING.md` — test strategy
- `SECURITY.md` — security specification
- `WORKFLOW.md` — development workflow
- `docs/releasing.md` — release procedure
- `dev-notes/HANDOFF.md` — handoff notes for resuming work
- `CHANGELOG.md` — version history

## Related skills

- `computer-use-linux` — agent-sh's equivalent (different package, same idea)
- `browsy-bot` — browser automation via CDP
- `dpf-ui-polish` — web UI polish (not desktop)
