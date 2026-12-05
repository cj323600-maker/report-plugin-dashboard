---
description: 일간보고 만들기(원천 파일 확인 → 백업 → 실행 → 검증 → 배포 준비)
argument-hint: "[기준일 YYYY-MM-DD]"
---
기준일: $ARGUMENTS (비어 있으면 오늘, 한국 시각)

1. 일보/CLAUDE.md를 읽고 그 순서를 따른다. 이 명령의 내용과 다르면 CLAUDE.md가 우선이다.
2. 일보/run18/new/에 원천 4종(출품관리_ · 매입관리_ · 매출관리_ · 공매 전체 데이터_)이 기준일 최신본인지 `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/source_check.py" 일보/run18/new --date <기준일>`로 확인한다(셀 내용은 열지 않음). 없으면 대화에 첨부해 달라고 요청하고 멈춘다. 원천의 개인정보 열은 읽거나 출력하지 않는다.
3. 스크립트를 고칠 일이 있으면 먼저 `_백업_YYYYMMDD_사유` 백업을 만든다.
4. 일보 폴더에서 실행: `python3 run18/_설정/daily_report.py --work run18 --date <기준일>`
5. 검증(모두 0이어야 한다): `python3 tools/chk_daily.py "<정식 html>"`, `python3 tools/chk_dash.py "<정식 html>"`, 루트에서 `node tools/layout_check.js 일보=<html>`, `node tools/cell_audit.js <html>`, 문구 `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/text_lint.py" <html>`. 화요일 일보는 낙찰 · 매출이익 예상을 한 번 더 점검한다.
6. 노트북 크기(1,526 × 678 · 1,536 × 730 · 1,440 × 700 · 1,366 × 650 · 1,280 × 620)와 폰(320 · 390px)에서 넘침 · 잘림이 없는지 확인한다. 그래프 · 숫자는 숨기지 않는다.
7. 결과를 숫자와 비교 대상 함께 보고하고, 배포는 /kaa-report:deploy 로 진행한다.
