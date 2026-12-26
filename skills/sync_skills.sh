#!/usr/bin/env bash
set -euo pipefail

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
            printf '%bUnknown option: %s%b\n' "${RED}" "${arg}" "${NC}"
            print_usage
            exit 1
            ;;
    esac
done

echo -e "\n${BOLD}${BLUE}====================================================${NC}"
echo -e "${BOLD}${BLUE}       CENTRALIZED SKILLS SYNCHRONIZER              ${NC}"
echo -e "${BOLD}${BLUE}====================================================${NC}"
echo -e "Source: ${BOLD}$SCRIPT_DIR${NC}"
echo -e "Targets: ${BOLD}${TARGET_DIRS[*]}${NC}\n"

SYNCED_COUNT=0
EXISTING_COUNT=0
SKIPPED_COUNT=0

for TARGET_DIR in "${TARGET_DIRS[@]}"; do
    echo -e "${BOLD}Target: $TARGET_DIR${NC}"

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
            printf '  %b!%b %s -> Skipped symlinked skill directory\n' "${YELLOW}" "${NC}" "$(basename "$item")"
            SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
            continue
        fi
        if [ ! -d "$item" ]; then
            continue
        fi

        skill_name="$(basename "$item")"
        skill_file="$item/SKILL.md"

        # Only process directories that contain a valid non-symlink SKILL.md
        if [ ! -f "$skill_file" ] || [ -L "$skill_file" ]; then
            continue
        fi

        target_path="$TARGET_DIR/$skill_name"
        COLLISION=false

        if [ -L "$target_path" ]; then
            current_target="$(readlink "$target_path")"
            if [ "$current_target" = "$item" ]; then
                printf '  %b✔%b %b%s%b -> Already synced\n' "${GREEN}" "${NC}" "${BOLD}" "$skill_name" "${NC}"
                EXISTING_COUNT=$((EXISTING_COUNT + 1))
                continue
            else
                printf '  %b!%b %b%s%b -> Points to different target (%s)\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}" "$current_target"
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
        elif [ -e "$target_path" ]; then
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
        fi

        if [ "$STATUS_ONLY" = true ]; then
            echo -e "  ${RED}✗${NC} ${BOLD}$skill_name${NC} -> Not linked"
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
                        echo -e "  ${RED}✗${NC} Refusing to remove $target_path in non-interactive mode without --yes."
                        SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                        continue
                    fi
                    read -r -p "  Replace existing target $target_path? [y/N] " confirm
                    if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
                        printf '  %b!%b Skipped replacing %s\n' "${YELLOW}" "${NC}" "$target_path"
                        SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                        continue
                    fi
                fi
                if [ ! -L "$target_path" ] && [ -e "$target_path" ]; then
                    backup_root="${HOME}/.cache/skills-dlc-backups"
                    mkdir -p "$backup_root"
                    backup_dir="$(mktemp -d "${backup_root}/${skill_name}.bak.XXXXXX")"
                    if ! mv -- "$target_path" "$backup_dir/"; then
                        rmdir "$backup_dir" 2>/dev/null || true
                        printf '  %b✗%b Failed to back up %s\n' "${RED}" "${NC}" "$target_path"
                        SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
                        continue
                    fi
                    printf '  %bi%b Backed up existing target to %s\n' "${BLUE}" "${NC}" "$backup_dir"
                elif [ -L "$target_path" ]; then
                    rm -f -- "$target_path"
                fi
                ln -sfn "$item" "$target_path"
                printf '  %b✔%b Replaced target and linked: %b%s%b -> %s\n' "${GREEN}" "${NC}" "${BOLD}" "$skill_name" "${NC}" "$target_path"
                SYNCED_COUNT=$((SYNCED_COUNT + 1))
            fi
            continue
        fi

        if [ "$DRY_RUN" = true ]; then
            printf '  %b[DRY-RUN]%b Would link: %b%s%b -> %s\n' "${YELLOW}" "${NC}" "${BOLD}" "$skill_name" "${NC}" "$item"
            SYNCED_COUNT=$((SYNCED_COUNT + 1))
        else
            ln -sfn "$item" "$target_path"
            printf '  %b✔%b Linked: %b%s%b -> %s\n' "${GREEN}" "${NC}" "${BOLD}" "$skill_name" "${NC}" "$target_path"
            SYNCED_COUNT=$((SYNCED_COUNT + 1))
        fi
    done
done

echo -e "\n${BOLD}${BLUE}----------------------------------------------------${NC}"
if [ "$STATUS_ONLY" = true ]; then
    echo -e "Status summary: ${GREEN}$EXISTING_COUNT synced${NC}, ${RED}$SKIPPED_COUNT unlinked${NC}"
elif [ "$DRY_RUN" = true ]; then
    echo -e "Dry run summary: ${YELLOW}$SYNCED_COUNT to link${NC}, ${GREEN}$EXISTING_COUNT already synced${NC}, ${YELLOW}$SKIPPED_COUNT skipped${NC}"
else
    echo -e "Sync complete: ${GREEN}$SYNCED_COUNT linked/updated${NC}, ${GREEN}$EXISTING_COUNT already synced${NC}, ${YELLOW}$SKIPPED_COUNT skipped${NC}"
fi
echo -e "${BOLD}${BLUE}====================================================${NC}\n"
