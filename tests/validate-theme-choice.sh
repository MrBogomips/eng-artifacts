#!/usr/bin/env bash
# The theme choice is one shared text: the reference and the script exist, and every skills/*/SKILL.md that
# runs artifact_page.py names both shared/references/theme-choice.md and shared/scripts/project_theme.py.
# A problem names the SKILL.md.
# Usage: validate-theme-choice.sh [plugin-root]
set -u
. "$(dirname "$0")/lib.sh"

BASE="${1:-$ROOT}"

for shared in shared/references/theme-choice.md shared/scripts/project_theme.py; do
    [ -f "$BASE/$shared" ] || fail "$shared" "missing"
done

for skill in "$BASE"/skills/*/SKILL.md; do
    [ -f "$skill" ] || continue
    grep -q 'artifact_page\.py' "$skill" || continue
    rel="${skill#"$BASE"/}"
    grep -q 'shared/references/theme-choice\.md' "$skill" || fail "$rel" "does not name shared/references/theme-choice.md"
    grep -q 'shared/scripts/project_theme\.py' "$skill" || fail "$rel" "does not name shared/scripts/project_theme.py"
done

finish validate-theme-choice
