#!/usr/bin/env bash
# 분류 · 대시보드 생성 시험: 사용 기록이 분류를 바꾸는지, 중복 집계가 없는지, 자동 설치 설정이 맞는지 확인한다.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"; trap 'cd /; rm -rf "$T"' EXIT
cp -r "$ROOT" "$T/hub"; H="$T/hub"
echo '{"skills": {}, "seen": []}' > "$H/usage/usage.json"   # 실제 기록과 무관하게 빈 상태에서 시험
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
[ "$(cls data)" = "대기" ] && ok "오래전 사용(7일 넘음) → 대기(꺼짐)" || ng "과거 사용→대기($(cls data))"
[ "$(cls roblox-dev)" = "불필요" ] && ok "미사용 불필요 유지" || ng "불필요 유지"
python3 -c "import json,sys;d=json.load(open(sys.argv[1]));sys.exit(0 if d['enabledPlugins'].get('kaa-report@kaa-tools') is True else 1)" "$H/templates/source-repo/.claude/settings.json" && ok "자동 설치 설정 생성" || ng "자동 설치 설정"
grep -q "필요할 때 켜기" "$H/dashboard/org-plugin-recommendations.md" && ok "관리자 권고안 생성" || ng "권고안"
en(){ python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['enabledPlugins'].get(sys.argv[2]))" "$H/templates/source-repo/.claude/settings.json" "$1"; }
[ "$(en context-handoff@synced)" = "True" ] && ok "조직 필요 플러그인 켜기" || ng "필요 켜기($(en context-handoff@synced))"
[ "$(en frontend-design@synced)" = "False" ] && ok "쓰지 않는 플러그인 끄기" || ng "미사용 끄기($(en frontend-design@synced))"
[ "$(en watch-video@synced)" = "False" ] && ok "대기 플러그인 끄기" || ng "대기 끄기"
[ "$(en Notion@synced)" = "False" ] && ok "불필요 플러그인 끄기" || ng "불필요 끄기"
[ "$(en bio-research@synced)" = "True" ] && ok "불필요라도 사용하면 켜기" || ng "사용 시 켜기"
[ "$(en kaa-report@synced)" = "False" ] && ok "고정 지정(이전판) 사용 기록과 무관하게 끄기" || ng "고정 지정($(en kaa-report@synced))"
[ "$(en anthropic-skills@synced)" = "None" ] && ok "기본 제공은 건드리지 않음" || ng "기본 제공"
grep -q '/\*__CATALOG__\*/null' "$H/dashboard/index.html" && ng "데이터 내장" || ok "데이터 내장"

# 사용 기록 훅: transcript에서 이름만 뽑는지
cat > "$T/tr.jsonl" <<'J'
{"type":"assistant","uuid":"a1","timestamp":"2026-12-05T01:00:00Z","message":{"content":[{"type":"tool_use","name":"Skill","input":{"skill":"data:validate-data"}},{"type":"tool_use","name":"Bash","input":{"command":"cd 일보 && python3 tools/chk_daily.py x.html && node tools/layout_check.js a=b && python3 /tmp/x/scratchpad/s.py"}},{"type":"tool_use","name":"mcp__Google_Sheets__get_values","input":{}}]}}
{"type":"user","uuid":"u1","timestamp":"2026-12-05T01:01:00Z","message":{"content":"<command-name>/kaa-report:daily</command-name> 비밀 내용"}}
{"type":"user","uuid":"u2","timestamp":"2026-12-05T01:02:00Z","message":{"content":"<command-name>/compact</command-name>"}}
J
mkdir -p "$T/repo"
echo "{\"transcript_path\":\"$T/tr.jsonl\",\"session_id\":\"abcdef1234\",\"cwd\":\"$T/repo\"}" | KAA_HUB=/nonexistent CLAUDE_PROJECT_DIR="$T/repo" HOME="$T" python3 "$H/templates/source-repo/.claude/hooks/kaa_usage.py"
U="$T/repo/.kaa-usage/abcdef12.jsonl"
n=$(wc -l < "$U"); [ "$n" = 5 ] && ok "훅 이름 추출 5건(스킬 · 작업 도구 2 · 연결 도구 · 명령)" || ng "훅 추출($n)"
grep -q "비밀\|x.html\|scratchpad\|compact" "$U" && ng "훅이 내용 · 인자 · 임시 스크립트를 남김" || ok "훅은 이름만 기록"
echo "{\"transcript_path\":\"$T/tr.jsonl\",\"session_id\":\"abcdef1234\",\"cwd\":\"$T/repo\"}" | KAA_HUB=/nonexistent CLAUDE_PROJECT_DIR="$T/repo" HOME="$T" python3 "$H/templates/source-repo/.claude/hooks/kaa_usage.py"
[ "$(wc -l < "$U")" = 5 ] && ok "훅 다시 돌려도 중복 없음" || ng "훅 중복"
python3 "$H/tools/ingest_usage.py" "$U" >/dev/null; python3 "$H/tools/ingest_usage.py" "$U" >/dev/null
c=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['skills']['작업도구:chk_daily']['last_used'])" "$H/usage/usage.json")
[ "$c" = "2026.12.05" ] && ok "UTC 시각을 한국 날짜로" || ng "한국 날짜($c)"
python3 "$H/tools/build_catalog.py" >/dev/null
[ "$(python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print([s['category'] for s in d['top_skills'] if s['skill']=='작업도구:chk_daily'][0])" "$H/dashboard/catalog.json")" = "작업 도구(스크립트)" ] && ok "사용 순위 종류 구분" || ng "종류 구분"
python3 -c "import json,sys;d=json.load(open(sys.argv[1]));sys.exit(1 if any(r['plugin'] in ('작업도구','mcp','agent') for r in d['classes']) else 0)" "$H/dashboard/catalog.json" && ok "작업 도구는 플러그인 분류에 넣지 않음" || ng "분류 오염"

# 쓰임 설명: 사람이 쓴 설명 유지 · 새 작업 도구는 스크립트 첫 줄로 자동
mkdir -p "$T/wr" && git -C "$T/wr" init -q && mkdir -p "$T/wr/tools" && printf '#!/usr/bin/env python3\n"""새 점검 도구(2026-12-05 사용자 지시): 표 합계 대조. 자세한 설명"""\n' > "$T/wr/tools/new_chk.py" && git -C "$T/wr" add -A && git -C "$T/wr" -c user.name=t -c user.email=t@t commit -qm t
echo '{"ts":"2026-12-05T10:00:00+0900","skill":"작업도구:new_chk","repo":"KAA_ClaudeCode","id":"n:1"}' > "$T/n.jsonl"
python3 "$H/tools/ingest_usage.py" "$T/n.jsonl" >/dev/null; python3 "$H/tools/describe_usage.py" "$T/wr" >/dev/null
d=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['items']['작업도구:new_chk']['desc'])" "$H/registry/usage_desc.json")
[ "$d" = "새 점검 도구: 표 합계 대조" ] && ok "새 작업 도구 쓰임 자동 설명($d)" || ng "자동 설명($d)"
python3 -c "import json,sys;d=json.load(open(sys.argv[1]))['items'];sys.exit(0 if d['작업도구:kaa_check'].get('자동') is None else 1)" "$H/registry/usage_desc.json" && ok "사람이 쓴 설명 유지" || ng "사람 설명 덮어씀"
python3 "$H/tools/build_catalog.py" >/dev/null
python3 -c "import json,sys;d=json.load(open(sys.argv[1]));sys.exit(0 if [s for s in d['top_skills'] if s['skill']=='작업도구:new_chk'][0]['desc'] else 1)" "$H/dashboard/catalog.json" && ok "사용 순위에 쓰임 표시" || ng "쓰임 표시"

# 버전 자동 올림
python3 "$H/tools/auto_version.py" >/dev/null
v0=$(python3 -c "import json;print(json.load(open('$H/plugins/kaa-report/.claude-plugin/plugin.json'))['version'])")
python3 "$H/tools/auto_version.py" --check >/dev/null && ok "내용 그대로면 버전 그대로" || ng "불필요한 버전 올림"
echo "<!-- t -->" >> "$H/plugins/kaa-report/README.md"
python3 "$H/tools/auto_version.py" --check >/dev/null; [ $? = 1 ] && ok "내용 변경 감지" || ng "변경 감지"
python3 "$H/tools/auto_version.py" >/dev/null
v1=$(python3 -c "import json;print(json.load(open('$H/plugins/kaa-report/.claude-plugin/plugin.json'))['version'])")
m1=$(python3 -c "import json;print([p['version'] for p in json.load(open('$H/.claude-plugin/marketplace.json'))['plugins'] if p['name']=='kaa-report'][0])")
[ "$v1" != "$v0" ] && [ "$v1" = "$m1" ] && ok "버전 자동 올림 $v0 → $v1 (marketplace 함께)" || ng "자동 올림($v0 $v1 $m1)"
echo "실패 $fail건"; exit $fail
