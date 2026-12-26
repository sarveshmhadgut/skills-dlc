---
name: macos-app-uninstallation
description: >-
  Uninstalls macOS apps and removes leftover binaries, caches, plists, and
  containers. Use when deleting or purging macOS apps.
---

# Complete macOS application uninstallation standard

This skill defines the operational protocol for identifying, stopping, and thoroughly removing macOS applications and their associated filesystem artifacts.

## When to use

- Uninstalling, deleting, or purging a macOS application completely
- Locating leftover `~/Library` caches, preferences, plists, or containers for an app
- Verifying no residual application binaries or system configs remain after removal

---

## 1. Process discovery and termination

Before removing files, ensure the application is not actively running to avoid locked file errors or cached state rewrite on exit.

```bash
pgrep -i "<app_name>"
```

If the application is running, terminate it cleanly before proceeding with uninstallation.

---

## 2. Artifact location discovery

macOS applications store artifacts across several standard directories. Always scan these standard paths using exact or glob pattern matches for both the application name and its bundle identifier (e.g., `com.vendor.app`).

### Primary application directories

- `/Applications/<App_Name>.app`
- `~/Applications/<App_Name>.app`
- `~/.<app_name>`

### User library artifact paths

- **Application Support**: `~/Library/Application Support/<App_Name_or_BundleID>`
- **Caches**: `~/Library/Caches/<BundleID>`, `~/Library/Caches/<BundleID>.ShipIt`
- **Preferences**: `~/Library/Preferences/<BundleID>.plist`
- **HTTP & Cookie Storage**: `~/Library/HTTPStorages/<BundleID>`
- **Saved Application State**: `~/Library/Saved Application State/<BundleID>.savedState`
- **Logs**: `~/Library/Logs/<App_Name>`, `~/Library/Logs/<BundleID>`
- **Containers & Sandboxes**: `~/Library/Containers/<BundleID>`, `~/Library/Group Containers/<Group_ID>`
- **Launch Agents & Daemons**: `~/Library/LaunchAgents/<BundleID>.plist`, `/Library/LaunchAgents/<BundleID>.plist`, `/Library/LaunchDaemons/<BundleID>.plist`
- **System-Wide Library Paths** (if installed for all users): `/Library/Application Support/<App_Name_or_BundleID>`, `/Library/Preferences/<BundleID>.plist`

---

## 3. Discovery protocol

Execute targeted discovery commands to locate all existing artifacts across `/Applications`, `~/Library`, and `/Library` before attempting deletion:

```bash
find "$HOME/Library" /Library /Applications "$HOME" -maxdepth 3 -iname "*<app_name_or_bundle_id>*" 2>/dev/null
```

---

## 4. Permissions, login items and background services

Before or alongside removing files, clean up macOS system registrations so no orphaned permissions or startup entries remain:

1. **Unload LaunchAgents / LaunchDaemons**:

   ```bash
   launchctl bootout gui/$(id -u) ~/Library/LaunchAgents/<BundleID>.plist 2>/dev/null
   ```

   (For system-wide daemons, use `sudo launchctl bootout system /Library/LaunchDaemons/<BundleID>.plist`.)

2. **Remove Login Items**:

   ```bash
   osascript -e 'tell application "System Events" to delete login item "<App_Name>"' 2>/dev/null
   ```

   Also check **System Settings > General > Login Items & Extensions** for any remaining app background items.

3. **Reset Privacy & Security (TCC) Permissions**:

   ```bash
   tccutil reset All <BundleID>
   ```

   This revokes Accessibility, Full Disk Access, Screen Recording, Camera, Microphone, and other granted permissions for the bundle ID.

---

## 5. Safe removal and data preservation rules

1. **Purge Application Artifacts**: Remove the application binary, caches, configuration folders, plist files, launch agents, and container states.
2. **Preserve User Documents**: Do not delete user-created documents, downloads, or media files (e.g., `~/Documents/...` or `~/Downloads/...`) unless explicitly requested by the user. Inform the user if such files remain.
3. **Verification**: Re-run discovery commands to verify that all application binaries and system configurations have been successfully purged.

---

## 6. Verification

- [ ] Target app processes stopped (`pgrep -i "<app_name>"` returns no matches)
- [ ] LaunchAgents/Daemons unloaded and Login Items removed
- [ ] TCC/Privacy permissions reset (`tccutil reset All <BundleID>`)
- [ ] App bundle, `~/Library` caches, preferences, plists, and containers removed
- [ ] User documents/downloads preserved unless explicitly requested
- [ ] Re-running `find` across `/Applications`, `~/Library`, and `/Library` returns zero leftover artifacts

## Related skills

- [`accidental-data-loss-prevention`](../accidental-data-loss-prevention/SKILL.md): verify destructive delete targets before running removal commands.
