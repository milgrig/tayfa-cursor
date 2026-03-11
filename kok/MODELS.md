# Cursor CLI Model Catalog

This document defines the canonical supported model list for the Tayfa Orchestrator's Cursor CLI integration.

## Overview

Models are categorized into two groups:
1. **Claude API Models** - Run directly via Claude Code API (not Cursor CLI)
2. **Cursor CLI Models** - Run via the Cursor Agent CLI through WSL

## Claude API Models (Direct)

These models use the Claude Code API directly and bypass Cursor CLI:

| Model ID | Description | Notes |
|----------|-------------|-------|
| `opus` | Claude Opus | Most capable, highest cost |
| `sonnet` | Claude Sonnet | Balanced capability and cost (default) |
| `haiku` | Claude Haiku | Fastest, lowest cost |

## Cursor CLI Models

### Recommended

| Model ID | Description | Provider |
|----------|-------------|----------|
| `auto` | Auto model selection | Cursor |
| `composer-1.5` | Composer 1.5 (Flagship) | Cursor |
| `composer-1` | Composer 1 | Cursor |

### Claude via Cursor

| Model ID | Description | Notes |
|----------|-------------|-------|
| `claude-4-sonnet` | Claude 4 Sonnet | Standard context |
| `claude-4-sonnet-1m` | Claude 4 Sonnet 1M | 1M context window |
| `claude-4.6-opus` | Claude 4.6 Opus | Latest Opus |
| `claude-4.6-opus-fast` | Claude 4.6 Opus Fast | Fast mode (2x cost) |
| `claude-4.6-sonnet` | Claude 4.6 Sonnet | Latest Sonnet |
| `claude-4.5-opus` | Claude 4.5 Opus | Previous Opus |
| `claude-4.5-sonnet` | Claude 4.5 Sonnet | Previous Sonnet |
| `claude-4.5-haiku` | Claude 4.5 Haiku | Lightweight |

### OpenAI via Cursor

| Model ID | Description |
|----------|-------------|
| `gpt-5.3-codex` | GPT-5.3 Codex (Recommended) |
| `gpt-5.3-codex-high` | GPT-5.3 Codex High reasoning |
| `gpt-5.4` | GPT-5.4 |
| `gpt-5.4-high` | GPT-5.4 High reasoning |
| `gpt-5.4-fast` | GPT-5.4 Fast mode (2x cost) |
| `gpt-5.2` | GPT-5.2 |
| `gpt-5.2-codex` | GPT-5.2 Codex |
| `gpt-5.1-codex` | GPT-5.1 Codex |
| `gpt-5.1-codex-max` | GPT-5.1 Codex Max |
| `gpt-5.1-codex-mini` | GPT-5.1 Codex Mini (4x rate limits) |
| `gpt-5` | GPT-5 |
| `gpt-5-fast` | GPT-5 Fast mode |
| `gpt-5-mini` | GPT-5 Mini (lowest cost) |
| `gpt-5-codex` | GPT-5-Codex |

### Google via Cursor

| Model ID | Description |
|----------|-------------|
| `gemini-3.1-pro` | Gemini 3.1 Pro |
| `gemini-3-flash` | Gemini 3 Flash |
| `gemini-3-pro` | Gemini 3 Pro |
| `gemini-2.5-flash` | Gemini 2.5 Flash |

### Other

| Model ID | Description | Provider |
|----------|-------------|----------|
| `grok` | Grok Code | xAI |
| `kimi-k2.5` | Kimi K2.5 | Moonshot |

## Legacy / Deprecated Models

These model IDs are mapped to current equivalents for backward compatibility:

| Old ID | Maps To |
|--------|---------|
| `composer` | `composer-1.5` |
| `grok-code` | `grok` |
| `opus-4.6` | `claude-4.6-opus` |
| `sonnet-4.6` | `claude-4.6-sonnet` |
| `opus-4.5` | `claude-4.5-opus` |
| `sonnet-4.5` | `claude-4.5-sonnet` |

## Model Selection Guidelines

### For Complex Tasks
- `opus` (Claude API) - Best reasoning, highest cost
- `claude-4.6-opus` - Best via Cursor
- `composer-1.5` - Cursor's flagship model

### For Everyday Coding
- `sonnet` (Claude API) - Default, balanced
- `claude-4.6-sonnet` - Latest Sonnet via Cursor
- `gpt-5.3-codex` - Good OpenAI option

### For Quick Tasks
- `haiku` (Claude API) - Fast, low cost
- `gpt-5-mini` - Lowest cost option
- `gemini-3-flash` - Fast Gemini option

### For Long Context
- `claude-4-sonnet-1m` - 1M token context
- `gpt-5.4` - Supports up to 1M tokens in Max Mode

## Fallback Behavior

When a model is unavailable or fails:
1. Claude API models: No fallback, returns error
2. Cursor CLI models: Cursor may automatically select an alternative

## Usage Pools

Cursor models draw from two usage pools:

1. **Auto + Composer Pool** - Lower cost for `auto` and `composer-1.5`
2. **API Pool** - Pay-per-use at model's API rate for specific models

See [Cursor Pricing](https://cursor.com/pricing) for details.

## References

- [Cursor Models Documentation](https://cursor.com/docs/models)
- [Cursor CLI Documentation](https://cursor.com/docs/cli)
- [Anthropic Claude Models](https://www.anthropic.com/claude)
