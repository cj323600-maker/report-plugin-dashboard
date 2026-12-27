---
description: 주간보고 만들기와 배포 직전 후처리 순서
argument-hint: "[N월 N주차]"
---
대상: $ARGUMENTS

1. 주보/CLAUDE.md 끝의 "주간보고 만드는 순서"를 읽고 그대로 따른다. 이 명령과 다르면 주보/CLAUDE.md가 우선이다.
2. 설정 파일: 12월 5주차부터 회차 · 날짜 · 재무 · 회원 값은 주보/tools/cfg_dec_w5.py 한 파일에 있다. 다음 주차는 이 파일을 새 이름으로 복사해 경매일 · 다음 경매일 · 회차 번호 · 작성일 · 꼬리(TAG · PTAG)만 바꾼다. 회차 묶음 · 월 누적 · 목표 · 주차 이름은 wkcfg.py가 만든다. 머리 줄의 주차 · 회차 번호 · 작성일이 함께 바뀌었는지 본다.
3. 매출이익 · 영업이익 확정과 회원사 부분은 경매 다음 날 16시쯤 구글 시트 ★주간 보고★ 시트에만 들어온다. 그 전이면 해당 항목을 "입력 대기"로 둔 판을 만든다고 알린다.
4. 만들기: `WKCFG=cfg_dec_w5 bash 주보/tools/build_dw5.sh` → /dev/shm/wk5/index.html. 재무 · 회원 값만 바뀌면 앞에 FAST=1을 붙인다. 원천 집계 → 회원 → 화면 → 재고 → 대조 → dash_patch → tab_patch → skin_patch → wk_slim → day_tabs → after_talk → pcfit → 일보 회차확정.csv까지 이어서 돌고, 한 단계라도 실패하면 단계 이름을 알리고 멈춘다. 회차확정.csv가 바뀌면 일보 월 누적의 팀 매출이익이 달라지므로 바뀐 값을 함께 알린다.
5. 일보를 다시 올린 날은 게시된 주보에 day_tabs(그날 일보 게시본) → after_talk(주보에 실린 경매일) → pcfit만 다시 돌린다. day_tabs가 후상담 탭을 지우므로 after_talk는 항상 그 뒤에 둔다. 점검 프로그램은 옮긴 탭(타 경매장 · 공매 · 국제 동향)이 일보와 다르면 "갱신 필요"로 잡는다.
6. 점검: 루트에서 `python3 tools/kaa_check.py 주보=<week-dashboard/index.html>` 이상 0(디자인을 바꿨으면 skin_audit도), 후상담 탭이 있는지 확인. 주보 제목 줄은 "출품 a / b대(%) · 낙찰 c / d대(%)" 형식을 유지한다(점검 엔진이 읽음). 배포는 /kaa-report:deploy.
