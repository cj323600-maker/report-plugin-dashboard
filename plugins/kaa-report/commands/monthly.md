---
description: 월간보고 만들기(월보 CLAUDE.md 절차 · verify_mon 검증 · 배포 준비)
argument-hint: "[YYYY-MM]"
---
대상 월: $ARGUMENTS (비어 있으면 한국 시각 기준 직전 월)

1. 월보/CLAUDE.md를 읽고 그 순서를 따른다. 이 명령과 다르면 CLAUDE.md가 우선이다. 월보 폴더나 CLAUDE.md가 없으면 그 사실만 알리고 멈춘다.
2. 해당 월의 경매 회차(매주 수요일)를 모두 나열하고, 회차가 빠진 원천이 없는지 확인한다. 월 경계 회차는 CLAUDE.md 기준을 따른다.
3. 스크립트를 고칠 일이 있으면 먼저 `_백업_YYYYMMDD_사유` 백업을 만든다. 월이 바뀌었으면 회원사분석 tools/cfg.py의 월 assert도 확인한다.
4. 빌드 뒤 검증(모두 0): `python3 verify_mon.py`(월보 폴더, 인자는 CLAUDE.md 기준), `python3 tools/chk_rounds.py <html>`, 루트에서 `node tools/layout_check.js 월보=<html>`, `node tools/cell_audit.js <html>`, 문구 점검 `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/text_lint.py" <html>`.
5. 월 합계가 주보 · 일보의 같은 기간 합계와 같은지 대조해 표로 보고한다(출품 · 낙찰 · 낙찰률 · 매출이익, 전월 · 전년 동월 비교 포함).
6. 예산 대비 실적 차이 설명이 필요하면 kaa-skill-guide의 "차이 설명" 항목을 따른다. 배포는 /kaa-report:deploy.
