#!/usr/bin/env bash
set -euo pipefail

[[ -n "${HOME:-}" && "${HOME}" == /* && "${HOME}" != "/" ]] || { echo "ERROR: HOME must be a non-root absolute path." >&2; exit 1; }

# ANSI Color Codes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[0;33m'
RED='\033[0;31m'
BOLD='\033[1m'
NC='\033[0m' # No Color

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIRS=(
    "${HOME}/.gemini/config/skills"
    "${HOME}/.agents/skills"
)

DRY_RUN=false
STATUS_ONLY=false
FORCE=false
YES=false

print_usage() {
    cat << EOF
Usage: ./sync_skills.sh [OPTIONS]

Synchronizes centralized skills from this repository to Antigravity
(~/.gemini/config/skills/) and T3 Code / cross-provider agents (~/.agents/skills/)
using symbolic links.

Options:
  -n, --dry-run   Preview symlink operations without modifying the filesystem
  -s, --status    Show current synchronization status of all skills
  -f, --force     Replace existing physical directories or files with symlinks
  -y, --yes       Skip interactive confirmation when --force removes targets
  -h, --help      Show this help message

Source Directory: $SCRIPT_DIR
Target Directories: ${TARGET_DIRS[*]}
EOF
}

for arg in "$@"; do
    case "$arg" in
        -n|--dry-run)
            DRY_RUN=true
            ;;
        -s|--status)
            STATUS_ONLY=true
            ;;
        -f|--force)
            FORCE=true
            ;;
        -y|--yes)
            YES=true
            ;;
        -h|--help)
            print_usage
            exit 0
            ;;
        *)
            printf '%bUnknown option: %s%b\n' "${RED}" "${arg}" "${NC}" >&2
            print_usage >&2
            exit 1
            ;;
    esac
done

printf '\n%b%b====================================================%b\n' "${BOLD}" "${BLUE}" "${NC}"
printf '%b%b       CENTRALIZED SKILLS SYNCHRONIZER              %b\n' "${BOLD}" "${BLUE}" "${NC}"
printf '%b%b====================================================%b\n' "${BOLD}" "${BLUE}" "${NC}"
printf 'Source: %b%s%b\n' "${BOLD}" "$SCRIPT_DIR" "${NC}"
printf 'Targets: %b%s%b\n\n' "${BOLD}" "${TARGET_DIRS[*]}" "${NC}"

SYNCED_COUNT=0
EXISTING_COUNT=0
SKIPPED_COUNT=0

for TARGET_DIR in "${TARGET_DIRS[@]}"; do
    printf '%bTarget: %s%b\n' "${BOLD}" "$TARGET_DIR" "${NC}"

    if [ ! -d "$TARGET_DIR" ]; then
        if [ "$STATUS_ONLY" = true ]; then
            missing_skills=0
            for item in "$SCRIPT_DIR"/*; do
                if [ ! -L "$item" ] && [ -d "$item" ] && [ ! -L "$item/SKILL.md" ] && [ -f "$item/SKILL.md" ]; then
                    missing_skills=$((missing_skills + 1))
                fi
            done
            SKIPPED_COUNT=$((SKIPPED_COUNT + missing_skills))
            printf '%b!%b Target directory %s does not exist (%d skills unlinked).\n' "${YELLOW}" "${NC}" "$TARGET_DIR" "$missing_skills"
            continue
        elif [ "$DRY_RUN" = true ]; then
            printf '%b[DRY-RUN] Target directory %s would be created.%b\n' "${YELLOW}" "$TARGET_DIR" "${NC}"
        else
            mkdir -p "$TARGET_DIR"
            printf '%bCreated target directory: %s%b\n' "${GREEN}" "$TARGET_DIR" "${NC}"
        fi
    fi

    for item in "$SCRIPT_DIR"/*; do
        if [ -L "$item" ]; then
            printf '  %b!%b %s -> Skipped symlinked skill directory\n' "${YELLOW}" "${NC}" "$(basename -- "$item")"
            SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
            continue
        fi
        if [ ! -d "$item" ]; then
            continue
        fi

        skill_name="$(basename -- "$item")"
        skill_file="$item/SKILL.md"

        # Only process directories that contain a valid non-symlink SKILL.md
        if [ ! -f "$skill_file" ] || [ -L "$skill_file" ]; then
            continue
        fi

        target_path="$TARGET_DIR/$skill_name"
        COLLISION=false
        prev_symlink_target=""

        if [ -L "$target_path" ]; then
            current_target="$(readlink -- "$target_path")" || current_target=""
            if [ -z "$current_target" ]; then
                printf '  %b!%b %b%s%b -> Symlink disappeared or unreadable\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}"
                COLLISION=true
                if [ "$STATUS_ONLY" = true ]; then
                    SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                    continue
                fi
            elif [ "$current_target" = "$item" ]; then
                printf '  %b✔%b %b%s%b -> Already synced\n' "${GREEN}" "${NC}" "${BOLD}" "$skill_name" "${NC}"
                EXISTING_COUNT=$((EXISTING_COUNT + 1))
                continue
            else
                printf '  %b!%b %b%s%b -> Points to different target (%s)\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}" "$current_target"
                prev_symlink_target="$current_target"
                COLLISION=true
                if [ "$STATUS_ONLY" = true ]; then
                    SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                    continue
                fi
            fi
        elif [ -d "$target_path" ]; then
            COLLISION=true
            if [ "$FORCE" = true ]; then
                printf '  %b!%b %b%s%b -> Exists as physical directory in target (will be replaced with --force)\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}"
            else
                printf '  %b!%b %b%s%b -> Exists as physical directory in target (skipped; use --force to replace)\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}"
            fi
            if [ "$STATUS_ONLY" = true ]; then
                SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                continue
            fi
        elif [ -f "$target_path" ]; then
            COLLISION=true
            if [ "$FORCE" = true ]; then
                printf '  %b!%b %b%s%b -> Exists as regular file in target (will be replaced with --force)\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}"
            else
                printf '  %b!%b %b%s%b -> Exists as regular file in target (skipped; use --force to replace)\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}"
            fi
            if [ "$STATUS_ONLY" = true ]; then
                SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                continue
            fi
        elif [ -e "$target_path" ]; then
            COLLISION=true
            if [ "$FORCE" = true ]; then
                printf '  %b!%b %b%s%b -> Exists as special file in target (will be replaced with --force)\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}"
            else
                printf '  %b!%b %b%s%b -> Exists as special file in target (skipped; use --force to replace)\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}"
            fi
            if [ "$STATUS_ONLY" = true ]; then
                SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                continue
            fi
        fi

        if [ "$STATUS_ONLY" = true ]; then
            printf '  %b✗%b %b%s%b -> Not linked\n' "${RED}" "${NC}" "${BOLD}" "$skill_name" "${NC}"
            SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
            continue
        fi

        if [ "$COLLISION" = true ]; then
            if [ "$FORCE" != true ]; then
                SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                continue
            fi

            if [ "$DRY_RUN" = true ]; then
                printf '  %b[DRY-RUN]%b Would replace existing target and link: %b%s%b -> %s\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}" "$item"
                SYNCED_COUNT=$((SYNCED_COUNT + 1))
            else
                if [ "$YES" != true ]; then
                    if [ ! -t 0 ]; then
                        printf '  %b✗%b Refusing to replace %s in non-interactive mode without --yes.\n' "${RED}" "${NC}" "$target_path"
                        SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                        continue
                    fi
                    confirm=""
                    read -r -p "  Replace existing target $target_path? [y/N] " confirm || confirm=""
                    if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
                        printf '  %b!%b Skipped replacing %s\n' "${YELLOW}" "${NC}" "$target_path"
                        SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                        continue
                    fi
                fi
                backup_moved=false
                backup_dir=""
                backup_item=""
                if [ ! -L "$target_path" ] && [ -e "$target_path" ]; then
                    backup_root="${HOME}/.cache/skills-dlc-backups"
                    if [ -L "$backup_root" ] || { [ -e "$backup_root" ] && [ ! -d "$backup_root" ]; }; then
                        printf '  %b✗%b Refusing to use unsafe backup root: %s\n' "${RED}" "${NC}" "$backup_root" >&2
                        SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                        continue
                    fi
                    # Only restrict mode on skills-dlc-backups itself, not parent ~/.cache.
                    # shellcheck disable=SC2174
                    mkdir -p -m 700 "$backup_root"
                    backup_dir="$(mktemp -d "${backup_root}/${skill_name}.bak.XXXXXX")"
                    if ! mv -- "$target_path" "$backup_dir/"; then
                        rmdir -- "$backup_dir" 2>/dev/null || true
                        printf '  %b✗%b Failed to back up %s\n' "${RED}" "${NC}" "$target_path" >&2
                        SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                        continue
                    fi
                    backup_moved=true
                    backup_item="$backup_dir/$skill_name"
                    printf '  %bi%b Backed up existing target to %s\n' "${BLUE}" "${NC}" "$backup_dir"
                elif [ -L "$target_path" ]; then
                    rm -f -- "$target_path"
                fi
                if ! ln -sfn -- "$item" "$target_path"; then
                    printf '  %b✗%b Failed to link %s -> %s; attempting rollback\n' "${RED}" "${NC}" "$target_path" "$item" >&2
                    if [ "$backup_moved" = true ] && [ -e "$backup_item" ]; then
                        if mv -- "$backup_item" "$target_path"; then
                            rmdir -- "$backup_dir" 2>/dev/null || true
                        else
                            printf '  %b✗%b Rollback failed; original target remains in %s\n' "${RED}" "${NC}" "$backup_item" >&2
                        fi
                    elif [ -n "$prev_symlink_target" ]; then
                        ln -sfn -- "$prev_symlink_target" "$target_path" || printf '  %b✗%b Rollback failed; previous symlink target was %s\n' "${RED}" "${NC}" "$prev_symlink_target" >&2
                    fi
                    SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                    continue
                fi
                printf '  %b✔%b Replaced target and linked: %b%s%b -> %s\n' "${GREEN}" "${NC}" "${BOLD}" "$skill_name" "${NC}" "$target_path"
                SYNCED_COUNT=$((SYNCED_COUNT + 1))
            fi
            continue
        fi

        if [ "$DRY_RUN" = true ]; then
            printf '  %b[DRY-RUN]%b Would link: %b%s%b -> %s\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}" "$item"
            SYNCED_COUNT=$((SYNCED_COUNT + 1))
        else
            ln -sfn -- "$item" "$target_path"
            printf '  %b✔%b Linked: %b%s%b -> %s\n' "${GREEN}" "${NC}" "${BOLD}" "$skill_name" "${NC}" "$target_path"
            SYNCED_COUNT=$((SYNCED_COUNT + 1))
        fi
    done
done

printf '\n%b%b----------------------------------------------------%b\n' "${BOLD}" "${BLUE}" "${NC}"
if [ "$STATUS_ONLY" = true ]; then
    printf 'Status summary: %b%d synced%b, %b%d unlinked%b\n' "${GREEN}" "$EXISTING_COUNT" "${NC}" "${RED}" "$SKIPPED_COUNT" "${NC}"
elif [ "$DRY_RUN" = true ]; then
    printf 'Dry run summary: %b%d to link%b, %b%d already synced%b, %b%d skipped%b\n' "${YELLOW}" "$SYNCED_COUNT" "${NC}" "${GREEN}" "$EXISTING_COUNT" "${NC}" "${YELLOW}" "$SKIPPED_COUNT" "${NC}"
else
    printf 'Sync complete: %b%d linked/updated%b, %b%d already synced%b, %b%d skipped%b\n' "${GREEN}" "$SYNCED_COUNT" "${NC}" "${GREEN}" "$EXISTING_COUNT" "${NC}" "${YELLOW}" "$SKIPPED_COUNT" "${NC}"
fi
printf '%b%b====================================================%b\n\n' "${BOLD}" "${BLUE}" "${NC}"
