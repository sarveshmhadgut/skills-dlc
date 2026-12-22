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

print_usage() {
    cat << EOF
Usage: ./sync_skills.sh [OPTIONS]

Synchronizes centralized skills from this repository to Antigravity
(~/.gemini/config/skills/) and T3 Code / cross-provider agents (~/.agents/skills/)
using symbolic links.

Options:
  -n, --dry-run   Preview symlink operations without modifying the filesystem
  -s, --status    Show current synchronization status of all skills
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
        -h|--help)
            print_usage
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $arg${NC}"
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
        if [ "$DRY_RUN" = true ]; then
            echo -e "${YELLOW}[DRY-RUN] Target directory $TARGET_DIR would be created.${NC}"
        else
            mkdir -p "$TARGET_DIR"
            echo -e "${GREEN}Created target directory: $TARGET_DIR${NC}"
        fi
    fi

    for item in "$SCRIPT_DIR"/*; do
    if [ ! -d "$item" ]; then
        continue
    fi

    skill_name="$(basename "$item")"
    skill_file="$item/SKILL.md"

    # Only process directories that contain a valid SKILL.md
    if [ ! -f "$skill_file" ]; then
        continue
    fi

    target_path="$TARGET_DIR/$skill_name"

    if [ -L "$target_path" ]; then
        current_target="$(readlink "$target_path")"
        if [ "$current_target" = "$item" ]; then
            echo -e "  ${GREEN}✔${NC} ${BOLD}$skill_name${NC} -> Already synced"
            EXISTING_COUNT=$((EXISTING_COUNT + 1))
            continue
        else
            echo -e "  ${YELLOW}!${NC} ${BOLD}$skill_name${NC} -> Points to different target ($current_target)"
        fi
    elif [ -d "$target_path" ]; then
        echo -e "  ${YELLOW}!${NC} ${BOLD}$skill_name${NC} -> Exists as physical directory in target (will be preserved/overridden if requested)"
    fi

    if [ "$STATUS_ONLY" = true ]; then
        echo -e "  ${RED}✗${NC} ${BOLD}$skill_name${NC} -> Not linked"
        SKIPPED_COUNT=$((SKIPPED_COUNT + 1))
        continue
    fi

    if [ "$DRY_RUN" = true ]; then
        echo -e "  ${YELLOW}[DRY-RUN]${NC} Would link: ${BOLD}$skill_name${NC} -> $item"
        SYNCED_COUNT=$((SYNCED_COUNT + 1))
    else
        ln -sfn "$item" "$target_path"
        echo -e "  ${GREEN}✔${NC} Linked: ${BOLD}$skill_name${NC} -> $target_path"
        SYNCED_COUNT=$((SYNCED_COUNT + 1))
    fi
    done
done

echo -e "\n${BOLD}${BLUE}----------------------------------------------------${NC}"
if [ "$STATUS_ONLY" = true ]; then
    echo -e "Status summary: ${GREEN}$EXISTING_COUNT synced${NC}, ${RED}$SKIPPED_COUNT unlinked${NC}"
elif [ "$DRY_RUN" = true ]; then
    echo -e "Dry run summary: ${YELLOW}$SYNCED_COUNT to link${NC}, ${GREEN}$EXISTING_COUNT already synced${NC}"
else
    echo -e "Sync complete: ${GREEN}$SYNCED_COUNT linked/updated${NC}, ${GREEN}$EXISTING_COUNT already synced${NC}"
fi
echo -e "${BOLD}${BLUE}====================================================${NC}\n"
