---
name: macos-app-uninstallation
description: >-
  Completely uninstall macOS apps and remove leftover binaries, data dirs, caches,
  plists, containers, and saved states. Use when deleting or purging macOS apps.
---

# Complete macOS Application Uninstallation Standard

This skill defines the operational protocol for identifying, stopping, and thoroughly removing macOS applications and their associated filesystem artifacts.

## When to Use

- Uninstalling, deleting, or purging a macOS application completely
- Locating leftover `~/Library` caches, preferences, plists, or containers for an app
- Verifying no residual application binaries or system configs remain after removal

---

## 1. Process Discovery & Termination

Before removing files, ensure the application is not actively running to avoid locked file errors or cached state rewrite on exit.

```bash
pgrep -i "<app_name>"
```

If the application is running, terminate it cleanly before proceeding with uninstallation.

---

## 2. Comprehensive Artifact Location Discovery

macOS applications store artifacts across several standard directories. Always scan these standard paths using exact or glob pattern matches for both the application name and its bundle identifier (e.g., `com.vendor.app`).

### Primary Application Directories

- `/Applications/<App_Name>.app`
- `~/Applications/<App_Name>.app`
- `~/.<app_name>`

### User Library Artifact Paths

- **Application Support**: `~/Library/Application Support/<App_Name_or_BundleID>`
- **Caches**: `~/Library/Caches/<BundleID>`, `~/Library/Caches/<BundleID>.ShipIt`
- **Preferences**: `~/Library/Preferences/<BundleID>.plist`
- **HTTP & Cookie Storage**: `~/Library/HTTPStorages/<BundleID>`
- **Saved Application State**: `~/Library/Saved Application State/<BundleID>.savedState`
- **Logs**: `~/Library/Logs/<App_Name>`, `~/Library/Logs/<BundleID>`
- **Containers & Sandboxes**: `~/Library/Containers/<BundleID>`, `~/Library/Group Containers/<Group_ID>`
- **Launch Agents**: `~/Library/LaunchAgents/<BundleID>.plist`

---

## 3. Discovery Protocol

Execute targeted discovery commands to locate all existing artifacts across `/Applications` and `~/Library` before attempting deletion:

```bash
find "$HOME/Library" /Applications "$HOME" -maxdepth 3 -iname "*<app_name_or_bundle_id>*" 2>/dev/null
```

---

## 4. Safe Removal & Data Preservation Rules

1. **Purge Application Artifacts**: Remove the application binary, caches, configuration folders, plist files, and container states.
2. **Preserve User Documents**: Do not delete user-created documents, downloads, or media files (e.g., `~/Documents/...` or `~/Downloads/...`) unless explicitly requested by the user. Inform the user if such files remain.
3. **Verification**: Re-run discovery commands to verify that all application binaries and system configurations have been successfully purged.

---

## 5. Verification

- [ ] Target app processes stopped (`pgrep -i "<app_name>"` returns no matches)
- [ ] App bundle, `~/Library` caches, preferences, plists, and containers removed
- [ ] User documents/downloads preserved unless explicitly requested
- [ ] Re-running `find` across `/Applications` and `~/Library` returns zero leftover artifacts
