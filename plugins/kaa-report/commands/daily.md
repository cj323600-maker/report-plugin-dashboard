---
description: 일간보고 만들기(원천 파일 확인 → 백업 → 실행 → 검증 → 배포 준비)
argument-hint: "[기준일 YYYY-MM-DD]"
---
기준일: $ARGUMENTS (비어 있으면 오늘, 한국 시각)

1. 일보/CLAUDE.md를 읽고 그 순서를 따른다. 이 명령의 내용과 다르면 CLAUDE.md가 우선이다.
2. 일보/run18/new/에 원천 4종(출품관리_ · 매입관리_ · 매출관리_ · 공매 전체 데이터_)이 기준일 최신본인지 `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/source_check.py" 일보/run18/new --date <기준일>`로 확인한다(셀 내용은 열지 않음). 없으면 대화에 첨부해 달라고 요청하고 멈춘다. 원천의 개인정보 열은 읽거나 출력하지 않는다.
3. 스크립트를 고칠 일이 있으면 먼저 `_백업_YYYYMMDD_사유` 백업을 만든다.
4. 일보 폴더에서 실행: `python3 run18/_설정/daily_report.py --work run18 --date <기준일>`
5. 검증(이상 0이어야 한다): 루트에서 `python3 tools/kaa_check.py 일보=<정식 html>` 한 번으로 숫자 대조(chk_daily · chk_dash) · 회차 빠짐 · 문구 · 폰 표 칸 · 화면 규격 · 노트북 5개 크기를 모두 돌린다. 경매일 판과 경매 전(D-n) 판은 양식이 다르므로 팀 칸을 눌러 패널이 뜨는지도 본다.
6. 화요일(D-1) 일보는 /kaa-report:predict before 로 낙찰 · 매출이익 예상을 한 번 더 점검한다. 경매 뒤에는 /kaa-report:predict after 로 오차를 보고한다.
7. 결과를 숫자와 비교 대상 함께 보고하고, 배포는 /kaa-report:deploy 로 진행한다.
