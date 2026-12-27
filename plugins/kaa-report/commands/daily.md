---
description: 일간보고 만들기(원천 파일 확인 → 백업 → 실행 → 검증 → 배포 준비)
argument-hint: "[기준일 YYYY-MM-DD]"
---
기준일: $ARGUMENTS (비어 있으면 오늘, 한국 시각)

1. 일보/CLAUDE.md를 읽고 그 순서를 따른다. 이 명령의 내용과 다르면 CLAUDE.md가 우선이다.
2. 원천: 일보/run18/new/에 원천 4종(출품관리_ · 매입관리_ · 매출관리_ · 공매 전체 데이터_)이 기준일 자료인지 `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/source_check.py" 일보/run18/new --date <기준일>`로 확인한다(파일 이름의 시각만 봄, 셀 내용은 열지 않음).
   - 종료 코드 1(빠짐 · 빈 파일): 대화에 첨부해 달라고 요청하고 멈춘다.
   - 종료 코드 3(기준일보다 이른 파일): 어느 원천이 며칠 자료인지 알리고, 새로 받을지 그대로 쓸지 정한 뒤 진행한다.
   - 원천의 개인정보 열은 읽거나 출력하지 않는다.
3. 스크립트를 고칠 일이 있으면 먼저 `_백업_YYYYMMDD_사유` 백업을 만든다.
4. 일보 폴더에서 실행: `python3 run18/_설정/daily_report.py --work run18 --date <기준일>`
5. 검증(이상 0이어야 한다): 루트에서 `python3 tools/kaa_check.py 일보=<정식 html>` 한 번으로 숫자 대조(chk_daily · chk_dash) · 회차 빠짐 · 문구 · 폰 표 칸 · 화면 규격 · 노트북 5개 크기를 모두 돌린다. 경매일 판과 경매 전(D-n) 판은 양식이 다르므로 팀 칸을 눌러 패널이 뜨는지도 본다.
6. 화요일(D-1) 일보는 /kaa-report:predict before 로 낙찰 · 매출이익 예상을 한 번 더 점검한다. 경매 뒤에는 /kaa-report:predict after 로 오차를 보고한다.
7. 국제 동향: 카드 날짜가 그날 받은 최신 지표인지 chk_dash가 자동 검사한다(일보/tools/chk_intl.py).
8. 배포는 /kaa-report:deploy 로 진행한다. 일보를 올린 뒤 아래 세 가지를 이어서 한다.
   - 주보의 공매 · 타 경매장 · 국제 동향 탭을 새 일보로 다시 옮긴다. 루트에서 `python3 주보/tools/day_tabs.py <주보 index.html> <일보 index.html>` → `python3 주보/tools/after_talk.py <주보 index.html> <주보에 실린 경매일>` → `python3 tools/pcfit.py <주보 index.html>`. 경매일은 일보 날짜가 아니라 그 주보의 회차다(2026-12-29 일보를 올릴 때는 2026-12-23). day_tabs가 후상담 탭을 지우므로 after_talk를 빼지 않고, 끝나면 주보에 후상담 탭이 있는지 본다.
   - 공매 전체 데이터가 새로 온 날은 MATCH-UP 공매 회원 연락도 갱신한다. 매칭테이블/회차갱신_오더고정_순서.md 3번(mt_round.py pub → 화면 만들기 → 1-5 게시)을 따르고, 오더는 다시 만들지 않는다. 새 회차가 있으면 연락할 회원사 수를 사용자에게 알린다.
   - 카봇 자료: 게시본 저장소(daily · week · month-dashboard)에 푸시하면 .claude/hooks/bot_kb_hook.py가 tools/bot_kb.sh를 뒤에서 실행해 the-other-dashboard bot/kb.json · kb_arc.json을 갱신한다(결과 /tmp/kaa_bot_kb.log, 약 5분). 로그 끝에 "kb 게시 완료"가 없으면 직접 `bash tools/bot_kb.sh`를 끝까지 돌린다.
9. 결과를 숫자와 비교 대상 함께 보고한다.

통계 제1규칙(2026-12-09): 일보를 만들 때마다 2024년부터 직전 회차까지의 전체 자료로 낙찰대수 · 매출이익을 분석해 표로 함께 보고한다. 순서와 도구는 일보/CLAUDE.md "일간보고 통계 제1규칙"과 "일보를 만들 때마다 하는 통계 분석"을 따른다.
