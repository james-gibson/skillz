#!/bin/bash
# Isolated lifecycle smoke test. Runs in a temporary copy, so the canon is untouched.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

cp -R "$ROOT/bin" "$ROOT/server" "$ROOT/skills" "$ROOT/archive" "$ROOT/external" "$ROOT/cache" "$ROOT/state" "$TMP/"
cp "$ROOT/external.lock.json" "$ROOT/sources.lock.json" "$TMP/"

mkdir -p "$TMP/fixture-skill"
cat > "$TMP/fixture-skill/SKILL.md" <<'EOF'
---
name: fixture-skill
description: A disposable skill created by tests/smoke.sh.
---

# Fixture skill

This file exists only for the lifecycle test.
EOF

cd "$TMP"

echo "== source ledger =="
./bin/skillz sync --check

echo "== adopt =="
./bin/skillz adopt "$TMP/fixture-skill" --name fixture-skill
./bin/skillz verify

echo "== archive =="
./bin/skillz archive fixture-skill --reason "smoke test"
./bin/skillz verify

echo "== restore =="
./bin/skillz restore fixture-skill
./bin/skillz verify

echo "== secrets (explicit file fallback) =="
export SKILLZ_SECRET_BACKEND=file
export SKILLZ_SECRET_HOME="$TMP/secret-home"
printf 'smoke-value' | ./bin/skillz secret set SMOKE_KEY >/dev/null
test "$(./bin/skillz secret get SMOKE_KEY)" = "smoke-value"
./bin/skillz secret list | grep -qx SMOKE_KEY
./bin/skillz secret rm SMOKE_KEY >/dev/null
if ./bin/skillz secret get SMOKE_KEY >/dev/null 2>&1; then
  echo "secret: removed key is still readable" >&2
  exit 1
fi

echo "== cleanup =="
./bin/skillz archive fixture-skill --reason "smoke cleanup"
./bin/skillz verify

echo "smoke: ok"
