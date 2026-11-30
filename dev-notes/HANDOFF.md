# Handoff — linux-computer-use (2026-11-23)

## Current State

**Upstream synchronized:** `main` at `ae00503` (Merge PR #7 — keyring token, stable window IDs, real GNOME portal tests). All CI jobs on `main` are green.

**Local working tree:** clean after fast-forward; only generated caches remain.

**Quality baseline on `ae00503` (verified):**
| Gate | Result |
|---|---|
| `ruff check src/python tests` | ✅ 0 errors |
| `mypy src/python` | ✅ 0 errors |
| `pytest tests/unit` | ✅ 198 passed |
| `pnpm typecheck && pnpm build` | ✅ success |
| `python -m build && twine check dist/*` | ✅ pass |

---

## Open Work (GitHub Issues + Isolated Worktrees)

| Issue | Branch / Worktree | State | Summary |
|---|---|---|---|
| **#8** | `chore/8-release-automation` (`/tmp/lcu-issue-8`) | **implementation complete, unmerged** | Safe PyPI/GitHub release automation: workflow, contract tests, docs. No publish/tag/PR yet. |
| **#12** | `feature/12-wayland-toolkit-coverage` (`/tmp/lcu-issue-12`) | **goal spec written, implementation aborted** | Qt6 demo + static HTML fixture; per-toolkit Wayland live coverage; truthful support matrix. |
| **#9** | — | `status:blocked` | Wayland pointer clicks by position (needs GNOME/KDE session + portal probe output). |
| **#10** | — | `status:blocked` | KDE Plasma keyboard verification (needs Plasma 6 Wayland + `focus_check.py` evidence). |
| **#11** | — | `status:blocked` | Wayland window/element screenshots (depends on #9's offset). |
| **#13** | — | `status:blocked` | wlroots desktops (Sway/Hyprland) keyboard + screenshots. |
| **#14** | — | `status:blocked` | uinput keyboard real-device test and extra layouts (needs `/dev/uinput` VM/kiosk). |
| **#15** | — | `status:blocked` | **Ship v0.1.0** — blocked externally on PyPI trusted publisher + applicable live-desktop gates. |

---

## Issue #8 — Release Automation (Complete)

**Branch:** `chore/8-release-automation`  
**Worktree:** `/tmp/lcu-issue-8`  
**Commit:** `f86ffc4` (ahead 1 of `origin/main`)

### Delivered

| Artifact | Purpose |
|---|---|
| `.github/workflows/release.yml` | `validate → build → publish → release → verify` chain; tag `v*` + `workflow_dispatch version`; strict semver + pyproject match; manual only from `main`; OIDC publish (no password); artifact `dist-<version>`; concurrency per ref; post-publish PyPI/tag/release/fresh-venv verification |
| `tests/unit/test_release_workflow.py` | 15 contract tests (RED without workflow, GREEN with it) |
| `docs/releasing.md` | Release procedure + PyPI trusted-publisher registration as external blocker |
| `dev-notes/goals/08-release-automation.md` | Goal spec + DoD |

### Remaining to Merge

1. **Code review** — spec compliance + quality (separate reviewers).
2. **CI on PR** — must stay green (all existing gates + new contract tests).
3. **Merge via PR** — `gh pr create` on `chore/8-release-automation` → reviews → `gh pr merge --squash`.
4. **External blocker** — PyPI trusted publisher registration (Owner: Dream-Pixels-Forge, Repo: linux-computer-use, Workflow: release.yml, Environment: pypi) and optional `pypi` GitHub environment. Documented in `docs/releasing.md`.

### No Tagging or Publishing in This PR

The workflow is a **scaffold only**; it publishes when a real tag is pushed *after* merge.

---

## Issue #12 — Wayland Toolkit Coverage (Spec Written, Implementation Aborted)

**Branch:** `feature/12-wayland-toolkit-coverage`  
**Worktree:** `/tmp/lcu-issue-12`  
**Goal Spec:** `dev-notes/goals/12-toolkit-coverage.md`

### Required (per subgoal 05)

| Task | File / Location | Notes |
|---|---|---|
| Qt6 demo app | `tests/integration/apps/qt6_demo.py` | PySide6; same widgets as GTK demos |
| Static HTML fixture | `tests/integration/apps/demo.html` | Firefox / Chromium with `--force-renderer-accessibility` |
| Parameterized live tests | `tests/integration/test_wayland_live.py` | Skip-if-missing per toolkit; GTK unchanged |
| CI dependency | `.github/workflows/ci.yml` wayland job | Add `python3-pyside6` only (reasonable install time) |
| Support matrix | `docs/design/wayland.md` | Truthful marks: `yes` / `planned` / `no` + blocker notes |

### Scope Exclusions (Do Not Touch)

- Pointer input, uinput, window-stream/screen-position (subgoal 02)
- Driver behavior (AT-SPI click, EditableText, scroll-by-value, password guard already exist)
- GNOME/KDE portal flows, XWayland apps

### Documented Blockers (Do Not Add Broken Jobs)

| Toolkit | Blocker |
|---|---|
| Electron | No Electron runtime / CI package available → skip + note |
| Chromium | Not installed locally; `--force-renderer-accessibility` needed → skip + note |
| LibreOffice | `soffice` present but AT-SPI exposure under headless Weston unverified → test added, skip-if-missing, note |
| Firefox | Needs `MOZ_ENABLE_WAYLAND=1` + fresh profile → skip + note |

### Next Action

Dispatch a fresh implementer on `/tmp/lcu-issue-12` with the goal spec. Capture RED first (`pytest tests/unit -k wayland` without the fixtures), then implement minimal fixtures/tests/CI/matrix to GREEN. Commit on branch, no push, no main change.

---

## Blocked Issues (#9, #10, #11, #13, #14)

| Issue | Blocker | Next Trigger |
|---|---|---|
| **#9 clicks-by-position** | Pointer probe output from GNOME/KDE Wayland session needed (`tests/manual/pointer_probe.py`). Without this, offset model is unknown. | Run probe on GNOME (or KDE); paste output to issue. |
| **#10 kde-keyboard** | `focus_check.py` evidence on Plasma 6 Wayland required; KDE portal restore-token bugs (480235, 517454). | Plasma 6 Wayland session + raw output. |
| **#11 window-screenshots** | Depends on #9's offset + window ScreenCast stream grab. | After #9 completes. |
| **#13 wlroots** | Sway/Hyprland session; uinput or `wtype`-style keyboard; wlr Screenshot portal. | VM or kiosk with wlroots compositor. |
| **#14 uinput-hardening** | Real `/dev/uinput` device + extra layouts (`python-xkbcommon` or `ctypes` libxkbcommon). | VM/kiosk with `modprobe uinput`. |

---

## Issue #15 — Ship v0.1.0 (Blocked)

**Requirements before tagging:**

1. Release workflow (#8) merged and CI green on the exact release commit.
2. PyPI trusted publisher registered + `pypi` environment created.
3. All applicable live-desktop gates pass (GTK under Weston CI already green; hardware-dependent Wayland tests documented or run).
4. Clean-environment registry smoke test: `pip install linux-computer-use==0.2.1` imports successfully.

Do **not** tag or publish until the above are verified.

---

## Environment Notes (for Resuming)

| Tool / Access | Status |
|---|---|
| Docker / Podman | ✅ available |
| `/dev/uinput` | ✅ present (crw-rw-rw- root:root) |
| Weston | ❌ not installed locally (CI runs it) |
| GNOME Shell / KDE Plasma | ❌ Cinnamon Wayland session only |
| PyPI name | `linux-computer-use` — available (404) |
| GitHub secrets / environments | None configured for publishing |
| Action tags | Latest verified: `checkout@v5`, `setup-python@v6`, `upload-artifact@v4`, `pypi-publish@v1.14.2`, `gh-release@v3` |

---

## How to Resume

### Issue #8 (Release Automation)

```bash
# 1. Open PR from the worktree branch
cd /tmp/lcu-issue-8
gh pr create --title "chore(#8): add safe PyPI and GitHub release automation" \
  --body "## Changes\n- .github/workflows/release.yml (validate→build→publish→release→verify)\n- tests/unit/test_release_workflow.py (15 contract tests)\n- docs/releasing.md (procedure + trusted-publisher blocker)\n- dev-notes/goals/08-release-automation.md\n\nCloses #8" --label "needs-review"

# 2. Wait for CI + reviews, then merge
gh pr merge --squash

# 3. Set up PyPI trusted publisher (one-time, maintainer)
#    https://pypi.org/manage/project/linux-computer-use/settings/publishing/
#    Owner: Dream-Pixels-Forge, Repository: linux-computer-use, Workflow: release.yml, Environment: pypi
```

### Issue #12 (Toolkit Coverage)

```bash
cd /tmp/lcu-issue-12
# Follow dev-notes/goals/12-toolkit-coverage.md (TDD: RED → GREEN → commit)
# When complete: push branch, open PR, review, merge
```

### Blocked Issues

Do not spend cycles on #9, #10, #11, #13, #14 until their specific hardware/session blockers are satisfied. The design docs (`docs/design/wayland.md`, `docs/design/wayland-phase2.md`) and subgoal files under `dev-notes/subgoals/` capture the exact steps and acceptance criteria.

---

## Files to Inspect

| Path | Purpose |
|---|---|
| `/tmp/lcu-issue-8/.github/workflows/release.yml` | Release workflow |
| `/tmp/lcu-issue-8/tests/unit/test_release_workflow.py` | Contract tests |
| `/tmp/lcu-issue-8/docs/releasing.md` | Release docs + blocker |
| `/tmp/lcu-issue-8/dev-notes/goals/08-release-automation.md` | Goal spec |
| `/tmp/lcu-issue-12/dev-notes/goals/12-toolkit-coverage.md` | Goal spec (spec only) |
| `dev-notes/subgoals/HANDOFF.md` | Upstream Wayland handoff (PR #6/#7) |
| `docs/design/wayland.md` | Design doc (to be updated with matrix) |
| `docs/design/wayland-phase2.md` | Phase 2 implementation notes |

---

## Summary

- **Core repo:** healthy, synchronized, all unit/CI gates green.
- **Release automation (#8):** complete in isolated branch; needs review, merge, then external PyPI trusted-publisher setup.
- **Wayland toolkit coverage (#12):** spec ready; implementation was aborted — needs a fresh TDD run in its worktree.
- **Hardware-dependent Wayland items (#9, #10, #11, #13, #14):** explicitly blocked; do not attempt without required sessions/devices.
- **First release (#15):** remains blocked until #8 lands and trusted publisher is configured.

No tags pushed, no artifacts published, no `main` modifications outside the synchronized fast-forward.