---
description: 월간보고(월 마감본) 만들기와 배포 직전 후처리 순서
argument-hint: "[N월 마감]"
---
대상: $ARGUMENTS

1. 월보/CLAUDE.md와 루트 CLAUDE.md의 월보 항목("월보를 주보 양식으로", "월보 다시 만들 때", lapfix · pcfit)을 읽고 그 순서를 따른다. 다르면 CLAUDE.md가 우선이다.
2. 전제 확인: 월 마감 뒤에 만든다. 매출액 · 매출이익 · 영업이익은 재무 기준(재무/부문별손익)이라 그 달 재무 확정이 없으면 받아야 할 자료를 알리고 멈춘다. 낙찰은 낙찰취소 반영값(출품 및 낙찰 추이와 같은 값)을 쓴다.
3. 원칙: 전월 대비는 회차당 평균 기준(월 합계 비교 금지), 월별 비교는 월마다 칸을 나눔, 번호 붙인 제목 · 회색 보조 글씨 금지, 시사점은 판단과 조치 3개 이내.
4. 순서(스크립트 수정 전 백업): 월보 폴더에서 빌더(tools/mon_build.py와 그 달 patch) → `python3 tools/verify_mon.py` 불일치 0 → 일보 폴더에서 `python3 tools/inv_patch.py month <html>`(월말 일보 파일이 있으면 재고 기간별 표가 들어감) → month-dashboard/index.html로 복사 → `dash_patch`(한 번만, 두 번 돌리면 탭이 깨짐) → `tab_patch` → `skin_patch toss` → `link_patch` → `pcfit`. wk_slim은 월보에 쓰지 않는다.
5. 교차 대조: 월 출품 · 낙찰 · 회차당 평균 · 낙찰률이 주보 월 누적 · 출품 및 낙찰 추이와 같은지, 수출 비중은 기준(회원사 매칭 / 내수수출구분)을 화면에 적었는지 확인한다.
6. 점검은 /kaa-report:check, 배포는 /kaa-report:deploy(직전 마감본을 the-other-dashboard/monthly/에 보관).
