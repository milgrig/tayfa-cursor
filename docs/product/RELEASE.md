# Tayfa Release Process

This document describes the release process for Tayfa versions.

## Version Numbers

Tayfa follows [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes (e.g., v3 → v4)
- **MINOR**: New features, backward compatible (e.g., v4.0 → v4.1)
- **PATCH**: Bug fixes, backward compatible (e.g., v4.0.0 → v4.0.1)

Two version systems are maintained:
1. **Product Version** (`kok/settings.json`) — Overall Tayfa version (currently v4.0.0)
2. **Template Version** (`kok/template_tayfa/sync_manifest.json`) — `.tayfa/` template version (currently v4)

## Release Checklist

### Pre-Release (Before Creating Tag)

- [ ] All sprint tasks completed and tested
- [ ] Version updated in `kok/settings.json`
  ```json
  "version": {
    "major": 4,
    "minor": 0,
    "patch": 0,
    "autoIncrement": "minor"
  }
  ```
- [ ] Default version updated in `kok/settings_manager.py` (`DEFAULT_SETTINGS`)
- [ ] Template version updated in `kok/template_tayfa/sync_manifest.json`
- [ ] Changelog updated in `docs/product/changelog.md`
- [ ] Template changelog updated in `kok/template_tayfa/sync_manifest.json`
- [ ] All tests passing (`pytest tests/ -v`)
- [ ] E2E tests passing (if applicable)
- [ ] No outstanding security issues

### Creating the Release

1. **Create and push the tag:**
   ```bash
   git tag -a v4.0.0 -m "Tayfa v4.0.0: Cursor CLI Transition"
   git push origin v4.0.0
   ```

2. **GitHub Actions will automatically:**
   - Run the test suite
   - Generate release notes from changelog
   - Create a GitHub Release with artifacts

3. **Verify the release:**
   - Check GitHub Releases page
   - Verify release notes are accurate
   - Download and test release artifacts

### Post-Release

- [ ] Update `docs/product/changelog.md` `[Unreleased]` section cleared
- [ ] Announce release (if applicable)
- [ ] Update any dependent documentation
- [ ] Close the sprint

## Version Update Script

For convenience, you can use this script to update versions:

```bash
#!/bin/bash
# update_version.sh — Update Tayfa version numbers

VERSION_MAJOR=4
VERSION_MINOR=0
VERSION_PATCH=0
TEMPLATE_VERSION=4

# Update settings.json
python3 -c "
import json
with open('kok/settings.json', 'r') as f:
    data = json.load(f)
data['version'] = {
    'major': $VERSION_MAJOR,
    'minor': $VERSION_MINOR,
    'patch': $VERSION_PATCH,
    'autoIncrement': 'minor'
}
with open('kok/settings.json', 'w') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
print(f'Updated kok/settings.json to v{VERSION_MAJOR}.{VERSION_MINOR}.{VERSION_PATCH}')
"

# Update settings_manager.py defaults
python3 -c "
import re
with open('kok/settings_manager.py', 'r') as f:
    content = f.read()

# Update version in DEFAULT_SETTINGS
content = re.sub(
    r'\"version\":\s*\{[^}]+\}',
    f'''\"version\": {{
        \"major\": {VERSION_MAJOR},
        \"minor\": {VERSION_MINOR},
        \"patch\": {VERSION_PATCH},
        \"autoIncrement\": \"minor\",
    }}''',
    content
)

with open('kok/settings_manager.py', 'w') as f:
    f.write(content)
print(f'Updated kok/settings_manager.py defaults to v{VERSION_MAJOR}.{VERSION_MINOR}.{VERSION_PATCH}')
"

# Update template manifest
python3 -c "
import json
with open('kok/template_tayfa/sync_manifest.json', 'r') as f:
    data = json.load(f)
data['template_version'] = $TEMPLATE_VERSION
with open('kok/template_tayfa/sync_manifest.json', 'w') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
print(f'Updated sync_manifest.json template_version to {TEMPLATE_VERSION}')
"

echo "Version update complete!"
```

## Release History

| Version | Date | Template | Key Changes |
|---------|------|----------|-------------|
| v4.0.0 | 2026-03-11 | v4 | Cursor CLI Integration, Model Catalog refresh |
| v0.1.0 | 2025-03-01 | v3 | Initial release with Playwright E2E, memory system |

## Emergency Releases

For critical bug fixes:

1. Create a hotfix branch from the release tag
2. Fix the issue
3. Increment patch version (v4.0.0 → v4.0.1)
4. Create new tag and release
5. Merge back to main
