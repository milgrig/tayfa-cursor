"""
Test script to identify working Cursor CLI models.
Usage: python test_cursor_models.py [--quick] [--model MODEL_ID]

This script tests which Cursor CLI models are currently available and working.
It queries the official model list and tests specific models.

Options:
  --quick       Test only a subset of popular models
  --model ID    Test a specific model ID
"""
import argparse
import asyncio
import json
import subprocess
import sys
from pathlib import Path

TAYFA_ROOT_WIN = Path(__file__).resolve().parent.parent.parent

def _to_wsl_path(path) -> str:
    """Converts a path to WSL format."""
    p = str(path).replace("\\", "/")
    if "/mnt//nt/" in p:
        p = p.replace("/mnt//nt/", "/mnt/")
    if p.startswith("/mnt/"):
        return p
    if len(p) >= 2 and p[1] == ":":
        return "/mnt/" + p[0].lower() + p[2:]
    return p

TAYFA_ROOT_WSL = _to_wsl_path(TAYFA_ROOT_WIN)

# Canonical model list (matches app_state.py and MODELS.md)
CLAUDE_API_MODELS = ["opus", "sonnet", "haiku"]

CANONICAL_CURSOR_MODELS = [
    # Recommended
    "auto", "composer-1.5", "composer-1",
    # Claude via Cursor
    "claude-4-sonnet", "claude-4-sonnet-1m",
    "claude-4.6-opus", "claude-4.6-opus-fast", "claude-4.6-sonnet",
    "claude-4.5-opus", "claude-4.5-sonnet", "claude-4.5-haiku",
    # OpenAI via Cursor
    "gpt-5.3-codex", "gpt-5.3-codex-high",
    "gpt-5.4", "gpt-5.4-high", "gpt-5.4-fast",
    "gpt-5.2", "gpt-5.2-codex",
    "gpt-5.1-codex", "gpt-5.1-codex-max", "gpt-5.1-codex-mini",
    "gpt-5", "gpt-5-fast", "gpt-5-mini", "gpt-5-codex",
    # Google via Cursor
    "gemini-3.1-pro", "gemini-3-flash", "gemini-3-pro", "gemini-2.5-flash",
    # Other
    "grok", "kimi-k2.5",
]

QUICK_TEST_MODELS = [
    "auto",
    "composer-1.5",
    "claude-4.6-opus",
    "claude-4.6-sonnet",
    "gpt-5.3-codex",
    "gpt-5.4",
    "gemini-3.1-pro",
    "grok",
]


def is_wsl_available() -> bool:
    """Check if WSL is available."""
    try:
        result = subprocess.run(
            ["which", "wsl"],
            capture_output=True,
            timeout=5,
        )
        return result.returncode == 0
    except Exception:
        return False


async def list_cursor_models():
    """Get list of available models from Cursor CLI via WSL."""
    wsl_script = (
        'export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin" && '
        f'cd "{TAYFA_ROOT_WSL}" && '
        "agent models --output-format json"
    )
    try:
        proc = await asyncio.create_subprocess_exec(
            "wsl", "bash",
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(TAYFA_ROOT_WIN),
        )
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(input=wsl_script.encode("utf-8")),
            timeout=30.0,
        )
        out_text = (stdout or b"").decode("utf-8", errors="replace").strip()
        err_text = (stderr or b"").decode("utf-8", errors="replace").strip()

        if proc.returncode == 0 and out_text:
            try:
                data = json.loads(out_text)
                if isinstance(data, dict) and "models" in data:
                    return data["models"], err_text
                elif isinstance(data, list):
                    return data, err_text
            except json.JSONDecodeError:
                # Try parsing line by line
                models = []
                for line in out_text.split("\n"):
                    line = line.strip()
                    if line and not line.startswith("{"):
                        models.append({"id": line, "name": line})
                return models, err_text
        return [], err_text or out_text or "No output"
    except Exception as e:
        return [], str(e)


def test_model(model_id: str, timeout: float = 60.0) -> dict:
    """Test if a specific model works with a simple prompt."""
    wsl_script = (
        'export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin" && '
        f'cd "{TAYFA_ROOT_WSL}" && '
        f'agent -p --model "{model_id}" --output-format json "Say hi"'
    )
    try:
        result = subprocess.run(
            ["wsl", "bash"],
            input=wsl_script.encode("utf-8"),
            capture_output=True,
            timeout=timeout,
        )
        out_text = result.stdout.decode("utf-8", errors="replace").strip()
        err_text = result.stderr.decode("utf-8", errors="replace").strip()

        success = result.returncode == 0 and len(out_text) > 0
        error = err_text if not success else ""

        # Check for specific error patterns
        err_lower = err_text.lower()
        if any(x in err_lower for x in ["not found", "invalid", "unknown", "not available"]):
            success = False
            error = err_text[:200]

        return {
            "model": model_id,
            "success": success,
            "error": error,
            "output_preview": out_text[:200] if out_text else ""
        }
    except subprocess.TimeoutExpired:
        return {"model": model_id, "success": False, "error": "Timeout", "output_preview": ""}
    except Exception as e:
        return {"model": model_id, "success": False, "error": str(e), "output_preview": ""}


def categorize_model(model_id: str) -> str:
    """Categorize a model by type."""
    if model_id in CLAUDE_API_MODELS:
        return "Claude API"
    if model_id in CANONICAL_CURSOR_MODELS:
        if model_id in ["auto", "composer-1.5", "composer-1"]:
            return "Cursor (Recommended)"
        if model_id.startswith("claude-"):
            return "Cursor (Claude)"
        if model_id.startswith("gpt-"):
            return "Cursor (OpenAI)"
        if model_id.startswith("gemini-"):
            return "Cursor (Google)"
        return "Cursor (Other)"
    return "Unknown / Legacy"


def main():
    parser = argparse.ArgumentParser(description="Test Cursor CLI models")
    parser.add_argument("--quick", action="store_true", help="Test only popular models")
    parser.add_argument("--model", type=str, help="Test a specific model ID")
    args = parser.parse_args()

    print("=" * 70)
    print("Cursor CLI Model Catalog Test")
    print("=" * 70)

    # Check WSL availability
    if not is_wsl_available():
        print("\n⚠️  WSL not available - cannot test Cursor CLI models")
        print("This script must be run on Windows with WSL and Cursor CLI installed.")
        return 1

    # Determine which models to test
    if args.model:
        test_models = [args.model]
    elif args.quick:
        test_models = QUICK_TEST_MODELS
    else:
        test_models = CANONICAL_CURSOR_MODELS

    # First, try to get official model list from Cursor CLI
    print("\n[1] Fetching official model list from 'agent models'...")
    official_models, error = asyncio.run(list_cursor_models())

    if official_models:
        print(f"✓ Found {len(official_models)} models from Cursor CLI")
        # Extract model IDs
        official_ids = set()
        for m in official_models:
            if isinstance(m, dict):
                official_ids.add(m.get("id", m.get("model", "")))
            elif isinstance(m, str):
                official_ids.add(m)

        # Check which canonical models are in official list
        missing_from_canonical = official_ids - set(CANONICAL_CURSOR_MODELS) - set(CLAUDE_API_MODELS)
        if missing_from_canonical:
            print(f"\n⚠️  Models in Cursor CLI but not in canonical list:")
            for m in sorted(missing_from_canonical):
                print(f"   - {m}")
    else:
        print(f"⚠️  Could not fetch model list: {error}")
        official_ids = set()

    # Test specific models
    print(f"\n[2] Testing {len(test_models)} models...")
    results = []
    for model_id in test_models:
        category = categorize_model(model_id)
        print(f"  Testing {model_id} ({category})...", end=" ")
        result = test_model(model_id)
        results.append(result)
        status = "✓" if result["success"] else "✗"
        print(f"{status}")
        if not result["success"] and result["error"]:
            print(f"    Error: {result['error'][:100]}")

    # Summary
    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)

    working = [r for r in results if r["success"]]
    broken = [r for r in results if not r["success"]]

    # Group by category
    by_category = {}
    for r in results:
        cat = categorize_model(r["model"])
        if cat not in by_category:
            by_category[cat] = {"working": [], "broken": []}
        if r["success"]:
            by_category[cat]["working"].append(r)
        else:
            by_category[cat]["broken"].append(r)

    for cat in ["Claude API", "Cursor (Recommended)", "Cursor (Claude)", "Cursor (OpenAI)",
                "Cursor (Google)", "Cursor (Other)", "Unknown / Legacy"]:
        if cat in by_category:
            data = by_category[cat]
            print(f"\n{cat}:")
            if data["working"]:
                print(f"  Working ({len(data['working'])}):")
                for r in data["working"]:
                    print(f"    ✓ {r['model']}")
            if data["broken"]:
                print(f"  Not working ({len(data['broken'])}):")
                for r in data["broken"]:
                    print(f"    ✗ {r['model']}: {r['error'][:60]}")

    # Overall stats
    print(f"\n{'=' * 70}")
    print(f"Total: {len(working)} working, {len(broken)} not working out of {len(results)} tested")

    # Write results to file
    output_file = Path(__file__).parent / "cursor_models_test_results.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "test_timestamp": str(Path().stat()),
            "official_models": official_models,
            "test_results": results,
            "working_models": [r["model"] for r in working],
            "broken_models": [{"model": r["model"], "error": r["error"]} for r in broken],
            "by_category": {k: {"working": [r["model"] for r in v["working"]],
                               "broken": [r["model"] for r in v["broken"]]}
                          for k, v in by_category.items()},
        }, f, indent=2, ensure_ascii=False, default=str)

    print(f"\nResults saved to: {output_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
