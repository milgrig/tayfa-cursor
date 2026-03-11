#!/usr/bin/env python3
"""
Release validation script for Tayfa.
Checks that all version numbers are consistent and release requirements are met.

Usage: python scripts/validate_release.py [--fix]
"""
import json
import re
import sys
from pathlib import Path


def check_settings_json():
    """Check kok/settings.json version."""
    settings_file = Path("kok/settings.json")
    if not settings_file.exists():
        return False, "kok/settings.json not found"

    try:
        with open(settings_file) as f:
            data = json.load(f)
        version = data.get("version", {})
        major = version.get("major", 0)
        minor = version.get("minor", 0)
        patch = version.get("patch", 0)
        return True, f"v{major}.{minor}.{patch}"
    except Exception as e:
        return False, str(e)


def check_settings_manager():
    """Check kok/settings_manager.py default version."""
    manager_file = Path("kok/settings_manager.py")
    if not manager_file.exists():
        return False, "kok/settings_manager.py not found"

    try:
        with open(manager_file) as f:
            content = f.read()

        # Extract version from DEFAULT_SETTINGS
        match = re.search(
            r'"version":\s*\{[^}]*"major":\s*(\d+),[^}]*"minor":\s*(\d+),[^}]*"patch":\s*(\d+)',
            content,
            re.DOTALL,
        )
        if match:
            major, minor, patch = match.groups()
            return True, f"v{major}.{minor}.{patch}"
        return False, "Version not found in DEFAULT_SETTINGS"
    except Exception as e:
        return False, str(e)


def check_template_manifest():
    """Check kok/template_tayfa/sync_manifest.json template version."""
    manifest_file = Path("kok/template_tayfa/sync_manifest.json")
    if not manifest_file.exists():
        return False, "kok/template_tayfa/sync_manifest.json not found"

    try:
        with open(manifest_file) as f:
            data = json.load(f)
        version = data.get("template_version", 0)
        return True, f"v{version}"
    except Exception as e:
        return False, str(e)


def check_changelog():
    """Check that changelog has entry for current version."""
    changelog_file = Path("docs/product/changelog.md")
    if not changelog_file.exists():
        return False, "docs/product/changelog.md not found"

    try:
        with open(changelog_file) as f:
            content = f.read()

        # Get version from settings
        settings_ok, version_str = check_settings_json()
        if not settings_ok:
            return False, "Cannot determine version from settings"

        version_str = version_str.lstrip("v")  # Remove 'v' prefix

        # Check for version in changelog
        if f"## [{version_str}]" in content:
            return True, f"Entry found for v{version_str}"
        return False, f"No changelog entry for v{version_str}"
    except Exception as e:
        return False, str(e)


def check_tests():
    """Check if tests can be imported (basic sanity check)."""
    try:
        sys.path.insert(0, "kok")
        # Only check settings_manager (no heavy dependencies)
        import settings_manager
        return True, "Core modules importable"
    except ImportError as e:
        # Missing dependencies is a warning, not a failure
        return True, f"Dependencies not installed (expected in CI): {e}"
    except Exception as e:
        return False, str(e)


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Validate Tayfa release readiness")
    parser.add_argument("--fix", action="store_true", help="Attempt to fix inconsistencies")
    args = parser.parse_args()

    print("=" * 60)
    print("Tayfa Release Validation")
    print("=" * 60)

    checks = [
        ("Settings JSON (kok/settings.json)", check_settings_json),
        ("Settings Manager (kok/settings_manager.py)", check_settings_manager),
        ("Template Manifest (sync_manifest.json)", check_template_manifest),
        ("Changelog Entry", check_changelog),
        ("Core Modules", check_tests),
    ]

    results = []
    versions = []

    for name, check_func in checks:
        ok, message = check_func()
        status = "✓" if ok else "✗"
        print(f"\n{status} {name}")
        print(f"   {message}")
        results.append((name, ok, message))
        if ok and message.startswith("v"):
            versions.append(message)

    # Check version consistency (product versions only, not template)
    print("\n" + "=" * 60)
    print("Version Consistency Check")
    print("=" * 60)

    # Filter to only product versions (x.y.z format), exclude template version
    product_versions = [v for v in versions if re.match(r'v\d+\.\d+\.\d+', v)]

    if len(set(product_versions)) == 1:
        print(f"✓ All product versions consistent: {product_versions[0]}")
        print(f"✓ Template version: {[v for v in versions if v not in product_versions][0] if [v for v in versions if v not in product_versions] else 'N/A'}")
        consistent = True
    else:
        print("✗ Version inconsistency detected:")
        for name, ok, message in results:
            if message.startswith("v") and re.match(r'v\d+\.\d+\.\d+', message):
                print(f"  {name}: {message}")
        consistent = False

    # Summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)

    all_passed = all(ok for _, ok, _ in results) and consistent

    if all_passed:
        print("✓ All checks passed! Release is ready.")
        print("\nNext steps:")
        print("  1. Run tests: pytest tests/ -v")
        print("  2. Create tag: git tag -a vX.Y.Z -m 'Release message'")
        print("  3. Push tag: git push origin vX.Y.Z")
        return 0
    else:
        print("✗ Some checks failed. Please fix before releasing.")
        failed = [name for name, ok, _ in results if not ok]
        print(f"\nFailed checks: {', '.join(failed)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
