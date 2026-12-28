---
description: 경매 회차 결과 반영(일간보고 뒤 추이 · MATCH-UP 오더 · 회원사 분석 · 환경모니터 · 출품 구조 분석 · KAI · 카봇)
argument-hint: "[경매일 YYYY-MM-DD] [저녁 | 다음날 | 주중]"
---
경매일: $ARGUMENTS

1. 먼저 읽는다: 매칭테이블/회차갱신_오더고정_순서.md(추이 · 공매 · kaa-data · 새 오더의 순서), 회원사분석/CLAUDE.md, 규칙기록/02_회차갱신_데이터.md의 "회차 갱신 · 월이 바뀔 때 손볼 곳"(낱말로 찾아 그 항목만). 이 명령과 다르면 그 문서가 우선이다.
2. 원천 = 경매 전체 데이터_(경매 당일 또는 다음 날 집계). `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/source_check.py" <원천 폴더> --date <경매일> --round`로 확인한다(다음 날 집계는 "뒷날짜"가 정상). 경매 전체 데이터는 이번 경매 하루가 아니라 직전 3개 회차까지 한 파일로 받는다(늦은 낙찰취소가 빠지면 유찰 재고와 오더에서 차가 빠진다. 해가 바뀌어도 한 파일). 줄 수가 30,000이면 잘린 것이므로 기간을 나눠 다시 받는다. 일보 run18/new/에는 낙찰취소 반영본(지난 회차 재다운로드)을 넣지 않는다.
3. 각 스크립트를 고치기 전에 백업한다. 월이나 해가 바뀌면 회원사분석/CLAUDE.md의 월 · 기간 설정을 먼저 맞춘다. 2027년 회차도 auction_2026 · public_2026에 이어 붙이고 auction_2027을 만들지 않는다.
3-1. 오래 걸리는 명령(mt_round.py run · redo · pub, mt_check_ops.py, mt_freeze.py reach, bot_kb.sh)은 run_in_background로 돌리고 timeout을 7200000으로 적는다. 명령 끝에 &를 붙이지 않는다. 끊기면 같은 명령을 다시 보내면 멈춘 단계부터 이어진다. 명령마다 순서 문서 0번의 DAY 네 줄을 앞에 붙인다. 카봇 대량 점검과 함께 돌리면 두 배 넘게 느려지므로 겹치지 않게 한다.
3-2. 다음 경매일이 7일 뒤가 아니거나 공휴일에 걸리면 도구가 멈춘다. 경매운영팀에 확인한 날짜를 매칭테이블/data/경매일_예외.json에 적는다(처음 걸리는 회차 2027-02-03).
4. 경매일 저녁 순서
   ① 일간보고(/kaa-report:daily). 매입 · 공매 누적이 먼저 최신이 되어야 한다.
   ② MATCH-UP: 매칭테이블/회차갱신_오더고정_순서.md 1번을 그대로 따른다(mt_round.py check → run → order → mt_deploy → 점검 → 게시 → 지난 오더 요청 마감 mt_reqclose --late → 결과 분석 mt_day_report). mt_round.py run이 추이(t3y_update) · 경매 차량 단위 자료 · 공매 · data_sync까지 하므로 따로 한 번 더 돌리지 않는다. 추이 화면은 auction-dashboard에 올린다. 새 오더의 요청은 각 팀이 직접 보내므로 대신 올리지 않고 [보기]의 대수만 확인한다.
   ③ 회원사 분석: add_round부터 combine까지 회원사분석/CLAUDE.md 순서 → `node tools/chk_exp.js` 불일치 0 → country-dashboard. 합치기 전에 tools/chk_members.py가 회원사 수 · 국가를 원천과 견주어 다르면 멈춘다.
   ④ 수출시장 환경모니터: 일보 폴더에서 `python3 mkt/season_update.py` → `python3 mkt/build.py` → the-other-dashboard/market. 국가별 월 표가 회원사 분석과 다르면 멈추므로 ③을 먼저 끝낸다.
   ⑤ 출품 구조 분석: 매입관리 · 매출관리를 새로 받았으면 예측데이터/tools/build_buy26.py → data_sync를 먼저 하고, 출품구조분석 폴더에서 `python3 build.py` → `python3 build_erp.py`(3~4분) → the-other-dashboard/supply.
   ⑥ KAI 라이브 옥션: /kaa-report:live.
   ⑦ 카봇 자료는 맨 끝에 `bash tools/bot_kb.sh`를 끝까지 돌리고 "kb 게시 완료"를 확인한다. 카봇 점검(ai_test.js)과 겹쳐 돌리지 않는다. 이어서 /kaa-report:bot 2 ~ 3번으로 낡은 기대값을 고친다.
5. 다음 날 집계(낙찰취소 · 후상담 낙찰 반영)가 오면 ②의 2번(최종 확정 mt_freeze.py lock)과 ③ ~ ⑦을 다시 하고, 주보는 /kaa-report:weekly 로 만든다.
5-1. 주중에 출품관리만 새로 온 날은 순서 문서 3번(오더 그대로, 희망가 내림 · 출품취소 · 반출만 다시 셈)을 따른다.
6. 교차 검증: 같은 회차 출품 · 낙찰 · 낙찰률, 연도 누적, 수출 낙찰이 네 화면(일보 · 추이 · 회원사 분석 · 환경모니터)과 MATCH-UP에서 같은지 확인하고 숫자를 표로 보고한다.
7. 배포 뒤 `node tools/chk_local.js "<ISO 시각, 예 2026-12-30T21:30:00+09:00>"`로 불일치 0을 확인한다.
