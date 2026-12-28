#!/usr/bin/env bash
# kaa-report 스크립트 · 훅 자체 시험 (표준 라이브러리만 사용, 실제 원천 데이터 불필요)
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; P="$ROOT/plugins/kaa-report"
T="$(mktemp -d)"; trap 'cd /; rm -rf "$T"' EXIT
fail=0; ok(){ echo "통과  $1"; }; ng(){ echo "실패  $1"; fail=$((fail+1)); }

# 1) 문구 점검: 위반 페이지는 오류 11건 · 종료 코드 1, 정상 페이지는 0
cat > "$T/bad.html" <<'H'
<html><head><title>낙찰은 왜 줄었을까?</title></head><body><h2>우리 회차 요약</h2>
<p>결국 최저 수준이다!</p><p>출품 감소 → 낙찰 감소</p><p>12백만원</p><p>010-1234-5678</p><p>매칭 테이블</p><p>Auction영업사업부</p>
<script>alert('a'); kaaKD.confirm('b'); function confirm(x){}</script></body></html>
H
cat > "$T/good.html" <<'H'
<html><head><title>12월 1주차 경매 결과</title></head><body><table><tr><th>출품(대)</th></tr></table>
<p>출품 4,759 / 5,463대, 낙찰률 49.2% / 52.8%.</p></body></html>
H
n=$(python3 -I "$P/scripts/text_lint.py" "$T/bad.html" | grep -c '^\[오류\]'); [ "$n" = 11 ] && ok "문구 점검 위반 11건 검출" || ng "문구 점검 위반 검출($n건)"
python3 -I "$P/scripts/text_lint.py" "$T/good.html" >/dev/null && ok "문구 점검 정상 페이지 0건" || ng "문구 점검 정상 페이지"
python3 -I "$P/scripts/text_lint.py" "$T/bad.html" | grep -q '1234-5678' && ng "전화번호 가림" || ok "전화번호 가림"

# 2) 원천 점검: 공매 전체 데이터 빠짐 → 종료 코드 1, 날짜차 표시
mkdir "$T/new"; for f in 출품관리_20261205 매입관리_20261205 매출관리_20261204; do echo x > "$T/new/$f.xlsx"; done
out=$(python3 -I "$P/scripts/source_check.py" "$T/new" --date 2026-12-05); rc=$?
[ $rc = 1 ] && echo "$out" | grep -q '이전날짜' && ok "원천 점검 빠짐 · 이전날짜 검출" || ng "원천 점검"

# 2-1) ERP 파일 이름(YYMMDDHHMMSS)의 날짜: 전날 파일은 3, 당일은 0, 1월 파일(270120…)과 --round
mkdir "$T/erp"; for f in 출품관리 매입관리 매출관리 "공매 전체 데이터"; do echo x > "$T/erp/${f}_261228181500.xlsx"; done; echo x > "$T/erp/경매 전체 데이터_270120181500.xlsx"
SC="$P/scripts/source_check.py"
python3 -I "$SC" "$T/erp" --date 2026-12-28 >/dev/null; [ $? = 0 ] && ok "원천 점검 당일 파일 통과" || ng "원천 점검 당일 파일"
python3 -I "$SC" "$T/erp" --date 2026-12-29 >/dev/null; [ $? = 3 ] && ok "원천 점검 전날 파일 검출" || ng "원천 점검 전날 파일"
out=$(python3 -I "$SC" "$T/erp" --date 2027-01-20 --round); rc=$?
[ $rc = 0 ] && echo "$out" | grep -q '2027-01-20 18:15' && ! echo "$out" | grep -q '출품관리' && ok "원천 점검 --round는 경매 전체 데이터만" || ng "원천 점검 --round"

# 3) 커밋 가드
mkdir "$T/repo" && cd "$T/repo" && git init -q && mkdir -p 일보/run18/new tools && echo a > 일보/run18/new/a.xlsx && echo b > tools/pii_hash.json && echo c > ok.html
hook(){ printf '{"tool_name":"Bash","tool_input":{"command":"%s"},"cwd":"%s"}' "$1" "$T/repo" | python3 -I "$P/hooks/guard_commit.py" 2>/dev/null; echo $?; }
[ "$(hook 'git add 일보/run18/new/a.xlsx')" = 2 ] && ok "가드: 원천 엑셀 add 차단" || ng "가드: 원천 엑셀 add"
[ "$(hook "git add -A . :!일보/run18/new :!tools/pii_hash.json")" = 0 ] && ok "가드: 제외 지정 add 통과" || ng "가드: 제외 지정 add"
[ "$(hook 'git add -A . && git commit -qm x && git push')" = 2 ] && ok "가드: 한 줄 add · commit 차단" || ng "가드: 한 줄 add · commit"
[ "$(hook "cd /tmp; git -C $T/repo add -A")" = 2 ] && ok "가드: 다른 폴더 지정 차단" || ng "가드: 다른 폴더 지정"
[ "$(hook 'grep -rn \"git add\" 일보/run18/new/a.xlsx')" = 0 ] && ok "가드: 읽기 명령 통과" || ng "가드: 읽기 명령"
mkdir -p 일보/run18/_설정 && echo t > 일보/run18/_설정/목표.xlsx; [ "$(hook 'git add 일보/run18/_설정/목표.xlsx')" = 0 ] && ok "가드: 목표 설정 엑셀 통과" || ng "가드: 목표 설정 엑셀"
git add -f ok.html tools/pii_hash.json; [ "$(hook 'git commit -m x')" = 2 ] && ok "가드: pii_hash 커밋 차단" || ng "가드: pii_hash 커밋"
git rm -q --cached tools/pii_hash.json; [ "$(hook 'git commit -m x')" = 0 ] && ok "가드: 정상 커밋 통과" || ng "가드: 정상 커밋"

# 3-1) 대기 스킬 켜기 스크립트(가짜 claude 명령으로 시험)
FB="$T/fakebin"; mkdir -p "$FB"; printf '#!/bin/sh\necho "ok $*"\n' > "$FB/claude"; chmod +x "$FB/claude"
SW="$P/scripts/skill_switch.py"
python3 "$SW" on 'x;rm -rf /' >/dev/null 2>&1; [ $? = 2 ] && ok "skill_switch 잘못된 이름 거부" || ng "skill_switch 이름 검사"
out=$(PATH="$FB:$PATH" KAA_USAGE_LOG="$T/sw.jsonl" python3 "$SW" on frontend-design)
echo "$out" | grep -q "enable frontend-design@synced --scope local" && ok "skill_switch 로컬 범위로 켜기" || ng "skill_switch 켜기($out)"
grep -q '"skill": "frontend-design:skill-on"' "$T/sw.jsonl" && ok "skill_switch 사용 기록" || ng "skill_switch 기록"

# 4) 설정 파일 JSON 형식
for j in "$ROOT/.claude-plugin/marketplace.json" "$P/.claude-plugin/plugin.json" "$P/hooks/hooks.json"; do
  python3 -c "import json,sys;json.load(open(sys.argv[1]))" "$j" && ok "JSON $(basename "$j")" || ng "JSON $(basename "$j")"; done

echo "실패 $fail건"; exit $fail
