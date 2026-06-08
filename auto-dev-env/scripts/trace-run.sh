#!/usr/bin/env bash
# 헤드리스 claude 실행을 '완전 추적'한다: 모델의 텍스트/thinking/tool_use(도구+입력)/tool_result를
# stream-json(JSONL) 원본으로 저장하고, 사람이 읽을 수 있는 트레이스(.trace.txt)로 렌더링한다.
# 사용: scripts/trace-run.sh <label> "<프롬프트>" [추가 claude 인자...]
#   예: scripts/trace-run.sh specify "/speckit-specify 노쇼앱" --model sonnet --dangerously-skip-permissions --max-turns 40
set -uo pipefail
LABEL="${1:?label 필요}"; PROMPT="${2:?prompt 필요}"; shift 2
DIR="${TRACE_DIR:-test-evidence/traces}"; mkdir -p "$DIR"
RAW="$DIR/$LABEL.jsonl"; ERR="$DIR/$LABEL.err"; TXT="$DIR/$LABEL.trace.txt"
echo "[trace-run] $LABEL 실행 → 원본 $RAW" >&2
# stream-json: 메시지 1개당 JSON 1줄. --verbose는 print 모드 stream-json의 필수 옵션.
claude -p "$PROMPT" --output-format stream-json --verbose "$@" > "$RAW" 2>"$ERR" || true
# 렌더: 비-JSON 줄은 건너뛰고(fromjson? // empty) 각 메시지를 읽기 쉬운 한 줄(들)로 변환.
jq -rR 'fromjson? // empty |
  if .type=="system" then "── SYSTEM/\(.subtype // "?") model=\(.model // "?") tools=\((.tools|length)? // "?") ──"
  elif .type=="assistant" then ((.message.content // [])[] |
      if .type=="text"     then "🗣️  TEXT: "          + ((.text     // "")|gsub("\n";"\n      ")|.[0:1500])
      elif .type=="thinking" then "🧠 THINK: "         + ((.thinking // "")|gsub("\n";"\n      ")|.[0:1500])
      elif .type=="tool_use" then "🔧 TOOL_USE[\(.name)] in: " + ((.input|tostring)|.[0:1200])
      else "•assistant:\(.type)" end)
  elif .type=="user" then ((.message.content // [])[]? |
      if .type=="tool_result" then "📥 TOOL_RESULT" + (if .is_error then "(ERROR)" else "" end) + ": "
            + (((.content | if type=="array" then (map(.text // (.|tostring))|join(" ")) else tostring end))|gsub("\n";"\n      ")|.[0:1200])
      else "•user:\(.type)" end)
  elif .type=="result" then "── RESULT/\(.subtype) turns=\(.num_turns // "?") cost=$\(.total_cost_usd // 0) is_error=\(.is_error // false) ──\nFINAL: " + ((.result // "")|.[0:1000])
  else empty end' "$RAW" > "$TXT" 2>/dev/null
echo "[trace-run] 렌더 완료 → $TXT ($(wc -l <"$TXT" 2>/dev/null || echo 0)줄), stderr: $ERR ($(wc -l <"$ERR" 2>/dev/null || echo 0)줄)" >&2
