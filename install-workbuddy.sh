#!/usr/bin/env sh
set -eu
SRC="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)/workbuddy-skill"
DST="${HOME}/.workbuddy/skills/companion-anchor"
if [ ! -f "${SRC}/SKILL.md" ]; then
  echo "[ERROR] workbuddy-skill/SKILL.md not found next to this script." >&2
  exit 1
fi
mkdir -p "${HOME}/.workbuddy/skills"
cp -R "${SRC}/." "${DST}/"
echo "[OK] Installed WorkBuddy skill to: ${DST}"
echo "Restart WorkBuddy, then name a version (e.g. 上暗恋版 / 换凯尔希版 / 状态卡)."
