# Changelog

History of significant changes to the Tayfa product.

---

## [Unreleased]

### Added

### Changed

### Fixed

---

## [4.0.0] - 2026-03-11 - Cursor CLI Transition

### Added
- **Cursor CLI Integration** — agents can now use Cursor Agent CLI as an alternative runtime
  - WSL-based execution for Cursor CLI commands
  - Chat-based sessions with `--resume` support
  - Model selection via `--model` flag with 40+ supported models
  - Separate runtime path: Claude API (opus/sonnet/haiku) vs Cursor CLI (everything else)
- **Refreshed Model Catalog** — complete update of supported models
  - Claude via Cursor: claude-4-sonnet, claude-4.6-opus, claude-4.5-opus, etc.
  - OpenAI via Cursor: gpt-5.3-codex, gpt-5.4, gpt-5, etc.
  - Google via Cursor: gemini-3.1-pro, gemini-3-flash, etc.
  - Other: grok, kimi-k2.5, composer-1.5, auto
  - Legacy model aliases for backward compatibility
  - Complete documentation in `kok/MODELS.md`
- **Styled Model Badges** — visual identification in employee sidebar
  - Color-coded by family (Blue=Composer, Purple=Claude, Teal=OpenAI, Coral=Gemini, Gray=Other)
  - Readable display names ("Claude 4.6 Opus" instead of "claude-4.6-opus")
  - Special variant indicators (1M context, Fast mode, High reasoning)

### Changed
- Updated `agent-base.md` with Cursor CLI and model selection guidelines
- Expanded `_CLAUDE_API_MODELS` vs `_CURSOR_MODELS` distinction in code
- Model badges now use `_getModelBadgeClass()` for CSS-safe class names

---

## [0.1.0] - 2025-03-01 - Initial Version

### Added
- Task and sprint system with three roles
- Orchestrator (Web UI) on FastAPI
- Integration with Claude Code CLI
- Automatic git operations
- Agent management through employees.json
- Base agents: boss, hr, analyst, developer, tester, process_architect
- Team work rules (teamwork.md, employees.md, git-workflow.md)
- Skills for boss and process_architect

---

## Entry Format

Each entry follows the format:

```
## [Version] - Date

### Added
- New features

### Changed
- Changes to existing functionality

### Fixed
- Bugs

### Removed
- Removed functionality

### Security
- Security fixes
```
