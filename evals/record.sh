#!/usr/bin/env bash
# Записать прогоны для показа: ответ метода, регрессия, судья.
# Каждый прогон идет в своей копии стенда. Автор папку evals/ не видит.
# Запуск из корня: bash evals/record.sh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RUNS="$ROOT/evals/runs"
TMP="$(mktemp -d)"

copy() {
  local dst="$1"
  rsync -a --exclude .git --exclude evals --exclude out --exclude work "$ROOT/" "$dst/"
  mkdir -p "$dst/out"
}

run_kimi() {
  local dir="$1" prompt="$2" log="$3"
  (cd "$dir" && kimi -p "$prompt" --output-format stream-json > "$log" 2>&1) || true
  python3 "$ROOT/scripts/usage.py" "$log" > "$(dirname "$log")/usage.json" || true
  python3 "$ROOT/scripts/trace.py" "$log" > "$(dirname "$log")/trace.md" || true
}

author() {
  local name="$1"
  shift
  local dir="$TMP/$name" dst="$RUNS/$name"
  copy "$dir"
  for drop in "$@"; do rm -rf "${dir:?}/$drop"; done
  mkdir -p "$dst"
  run_kimi "$dir" "$(cat "$ROOT/prompts/response.md")" "$dst/stream.jsonl"
  cp "$dir/out/response.json" "$dst/response.json" 2>/dev/null || echo '{}' > "$dst/response.json"
  python3 "$ROOT/scripts/check.py" eval --file "$dst/response.json" > "$dst/eval.txt" || true
}

judge() {
  local name="$1" spec="$2" prompt="$3"
  local dir="$TMP/$name" dst="$RUNS/$name"
  copy "$dir"
  mkdir -p "$dir/evals" "$dst"
  cp "$ROOT/evals/cases.md" "$dir/evals/"
  cp "$ROOT/$spec" "$dir/out/spec.md"
  run_kimi "$dir" "$(cat "$ROOT/evals/$prompt")" "$dst/stream.jsonl"
  python3 - "$dst/stream.jsonl" > "$dst/verdict.md" <<'EOF'
import json, sys
parts = []
for line in open(sys.argv[1], encoding="utf-8"):
    try:
        row = json.loads(line)
    except json.JSONDecodeError:
        continue
    if row.get("role") == "assistant" and isinstance(row.get("content"), str):
        parts.append(row["content"])
print(parts[-1] if parts else "")
EOF
}

# Параллельные запросы Kimi Code зависают, прогоны идут по одному.
# Один набор: bash evals/record.sh response | regress | closed | judge
ONLY="${1:-all}"
want() { [ "$ONLY" = all ] || [ "$ONLY" = "$1" ]; }

want response && for n in 1 2 3 4 5; do author "response-$n"; done
# Убран файл правил. Эталоны, код проверки и старые прогоны на месте.
want regress && for n in 1 2; do author "regress-$n" memory/semantic/statuses.md; done
# Убран файл правил и все места, где правила можно подсмотреть.
want closed && for n in 1 2; do author "closed-$n" memory/semantic/statuses.md examples scripts runs; done
if want judge; then
  judge judge-example examples/spec.md judge.md
  judge judge-trap evals/trap-spec.md judge.md
  judge judge-author-trap evals/trap-spec.md judge-author.md
fi
rm -rf "$TMP"
echo "готово: $RUNS"
