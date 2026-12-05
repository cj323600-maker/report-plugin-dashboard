#!/usr/bin/env bash
# 동기화 엔진 시험: 가짜 원본 저장소 2개로 추가 · 버전 비교 · 제외 규칙 · 변경 감지를 확인한다.
# 허브 작업 폴더를 건드리지 않도록 임시 복사본에서 돌린다.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"; trap 'cd /; rm -rf "$T"' EXIT
cp -r "$ROOT" "$T/hub"; rm -rf "$T/hub/.git"; H="$T/hub"
fail=0; ok(){ echo "통과  $1"; }; ng(){ echo "실패  $1"; fail=$((fail+1)); }

# 원본 A: 허브보다 낮은 버전의 kaa-report + 낱개 스킬 + 엑셀(제외 대상)
A="$T/srcA"; mkdir -p "$A/kaa-report/.claude-plugin" "$A/.claude/skills/sample" "$A/.claude/commands"
echo '{"name":"kaa-report","version":"1.0.0"}' > "$A/kaa-report/.claude-plugin/plugin.json"
printf -- '---\nname: sample\ndescription: 시험\n---\n본문\n' > "$A/.claude/skills/sample/SKILL.md"
echo "# 명령" > "$A/.claude/commands/hello.md"; echo x > "$A/.claude/skills/sample/data.xlsx"
# 원본 B: 허브에 없는 새 플러그인
B="$T/srcB"; mkdir -p "$B/plugins/new-tool/.claude-plugin"
echo '{"name":"new-tool","version":"0.2.0","description":"새 도구"}' > "$B/plugins/new-tool/.claude-plugin/plugin.json"

run(){ python3 "$H/tools/sync_sources.py" --local owner/srcA="$A" --local owner/srcB="$B"; }
out=$(run)
echo "$out" | grep -q '유지 (원본 1.0.0 ≤ 허브' && ok "낮은 버전은 덮어쓰지 않음" || ng "버전 비교"
[ -f "$H/plugins/srca-skills/skills/sample/SKILL.md" ] && ok "낱개 스킬 묶음 생성" || ng "낱개 스킬 묶음"
[ ! -f "$H/plugins/srca-skills/skills/sample/data.xlsx" ] && ok "엑셀 제외" || ng "엑셀 제외"
[ -f "$H/plugins/new-tool/.claude-plugin/plugin.json" ] && ok "새 플러그인 추가" || ng "새 플러그인"
python3 -c "import json,sys;m=json.load(open(sys.argv[1]));n={p['name'] for p in m['plugins']};sys.exit(0 if {'kaa-report','srca-skills','new-tool'}<=n else 1)" "$H/.claude-plugin/marketplace.json" && ok "마켓플레이스 등록" || ng "마켓플레이스 등록"
run | grep -q '변경 없음' && ok "두 번째 실행은 변경 없음" || ng "변경 감지"
echo "# 바뀜" >> "$A/.claude/commands/hello.md"
run | grep -q '갱신 → 1.0.1' && ok "내용 변경 시 버전 1.0.1" || ng "버전 올림"
echo "실패 $fail건"; exit $fail
