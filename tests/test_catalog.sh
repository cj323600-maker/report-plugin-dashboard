#!/usr/bin/env bash
# 분류 · 대시보드 생성 시험: 사용 기록이 분류를 바꾸는지, 중복 집계가 없는지, 자동 설치 설정이 맞는지 확인한다.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"; trap 'cd /; rm -rf "$T"' EXIT
cp -r "$ROOT" "$T/hub"; H="$T/hub"
fail=0; ok(){ echo "통과  $1"; }; ng(){ echo "실패  $1"; fail=$((fail+1)); }
today=$(TZ=Asia/Seoul date +%Y-%m-%d)
cat > "$T/u.jsonl" <<J
{"ts":"${today}T09:00:00+09:00","skill":"kaa-report:daily","repo":"KAA_ClaudeCode"}
{"ts":"${today}T09:05:00+09:00","skill":"bio-research:start","repo":"KAA_ClaudeCode"}
{"ts":"${today}T09:06:00+09:00","skill":"brand-new-plugin:x","repo":"KAA_ClaudeCode"}
{"ts":"2025-01-02T09:00:00+09:00","skill":"data:analyze","repo":"KAA_ClaudeCode"}
J
python3 "$H/tools/ingest_usage.py" "$T/u.jsonl" >/dev/null
python3 "$H/tools/ingest_usage.py" "$T/u.jsonl" >/dev/null   # 같은 기록 두 번
c=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['skills']['kaa-report:daily']['count'])" "$H/usage/usage.json")
[ "$c" = 1 ] && ok "같은 기록 중복 집계 안 함" || ng "중복 집계($c)"
out=$(python3 "$H/tools/build_catalog.py"); echo "$out" | grep -q "분류" && ok "대시보드 생성" || ng "대시보드 생성"
cls(){ python3 - "$H/dashboard/catalog.json" "$1" <<'Q'
import json,sys
rows=[r for r in json.load(open(sys.argv[1]))['classes'] if r['plugin']==sys.argv[2]]
rows.sort(key=lambda r: r['scope']=='조직 카탈로그')  # 허브 · 미등록 행 우선
print(rows[0]['class'])
Q
}
[ "$(cls kaa-report)" = "사용중" ] && ok "허브 플러그인 사용 → 사용중" || ng "허브 사용중($(cls kaa-report))"
[ "$(cls bio-research)" = "사용중" ] && ok "불필요 지정이어도 사용하면 사용중" || ng "불필요→사용중"
[ "$(cls brand-new-plugin)" = "사용중" ] && ok "미등록 플러그인 자동 편입" || ng "미등록 편입"
[ "$(cls data)" = "필요" ] && ok "오래전 사용 → 필요" || ng "과거 사용→필요($(cls data))"
[ "$(cls roblox-dev)" = "불필요" ] && ok "미사용 불필요 유지" || ng "불필요 유지"
python3 -c "import json,sys;d=json.load(open(sys.argv[1]));sys.exit(0 if d['enabledPlugins'].get('kaa-report@kaa-tools') is True else 1)" "$H/templates/source-repo/.claude/settings.json" && ok "자동 설치 설정 생성" || ng "자동 설치 설정"
grep -q "필요할 때 켜기" "$H/dashboard/org-plugin-recommendations.md" && ok "관리자 권고안 생성" || ng "권고안"
en(){ python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['enabledPlugins'].get(sys.argv[2]))" "$H/templates/source-repo/.claude/settings.json" "$1"; }
[ "$(en frontend-design@synced)" = "True" ] && ok "조직 필요 플러그인 켜기" || ng "필요 켜기($(en frontend-design@synced))"
[ "$(en watch-video@synced)" = "False" ] && ok "대기 플러그인 끄기" || ng "대기 끄기"
[ "$(en Notion@synced)" = "False" ] && ok "불필요 플러그인 끄기" || ng "불필요 끄기"
[ "$(en bio-research@synced)" = "True" ] && ok "불필요라도 사용하면 켜기" || ng "사용 시 켜기"
[ "$(en kaa-report@synced)" = "False" ] && ok "고정 지정(이전판) 사용 기록과 무관하게 끄기" || ng "고정 지정($(en kaa-report@synced))"
[ "$(en anthropic-skills@synced)" = "None" ] && ok "기본 제공은 건드리지 않음" || ng "기본 제공"
grep -q '/\*__CATALOG__\*/null' "$H/dashboard/index.html" && ng "데이터 내장" || ok "데이터 내장"
echo "실패 $fail건"; exit $fail
