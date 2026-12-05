---
description: 주간보고 만들기와 배포 직전 후처리 순서
argument-hint: "[N월 N주차]"
---
대상: $ARGUMENTS

1. 주보/CLAUDE.md 마지막 주차 항목을 읽고, 직전 주차 스크립트를 새 주차 이름으로 복사해 회차 범위만 바꾼다.
2. 매출이익 · 영업이익 확정과 회원사 부분은 경매 다음 날 16시쯤 구글 시트 ★주간 보고★ 시트에만 들어온다. 그 전이면 해당 항목을 뺀 판을 만든다고 알린다.
3. 빌더 묶음 실행 → 일보 폴더에서 `python3 tools/inv_patch.py week <html> <이번 경매일> <직전 경매일>` → 주차 대조 스크립트(chk_*) 불일치 0.
4. week-dashboard/index.html로 복사한 뒤 순서대로: dash_patch → tab_patch → skin_patch toss → (pub_path_week · pub_vis_week) → wk_slim → day_tabs(그날 일보 게시본) → pcfit.
5. 점검: 루트에서 `python3 tools/kaa_check.py 주보=<week-dashboard/index.html>` 이상 0(디자인을 바꿨으면 skin_audit도). 주보 제목 줄은 "출품 a / b대(%) · 낙찰 c / d대(%)" 형식을 유지한다(점검 엔진이 읽음). 배포는 /kaa-report:deploy.
