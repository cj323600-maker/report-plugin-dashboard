---
description: KAI 라이브 옥션 재고 선별 화면 갱신(매주 수요일 경매 뒤)
argument-hint: "[경매일 YYYY-MM-DD]"
---
경매일: $ARGUMENTS

1. 라이브옥션/CLAUDE.md를 읽고 그 순서를 따른다.
1-1. 코인중 재고 엑셀은 BPS · 김포점을 빼고 모두 올린다(엔카 광고가 있어도 포함). 차량번호는 변경차량번호가 있으면 그 번호로, 기존 번호는 "이전"으로 함께 보인다. 다른 재고 목록과 겹치는 차는 live_data.py가 정리한다. 고객명 · 담당자 열은 읽지 않는다.
2. 필요한 자료: 그 회차 경매 전체 데이터_, 새 재고 엑셀, 업체별 선호 조건 엑셀(바뀌었을 때만). 없으면 무엇이 필요한지 알리고 멈춘다. 업체 조건 엑셀이 이미 반영된 판과 같으면(행 수 · 업체 수 · 규칙 대조) 숫자는 그대로라고 알린다.
3. 실행(라이브옥션 폴더, 여섯 단계를 이 순서로): live_data → live_after(고른 차량의 경매 결과) → live_buyer(업체 조건) → live_pick(통합 선별 순위) → live_staff(매입 담당자) → live_build → out/index.html. 예 `for s in data after buyer pick staff build; do python3 tools/live_$s.py || break; done`. live_after를 빼면 이번에 팔린 차가 유찰 보관 재고에 남는다. 스타팅 프라이스 = 유찰 차량은 희망가, 코인중 · 코오롱오토셀카 재고는 판매 기준가의 96% + 220달러(12/23 회차부터, 그 전은 94%). 업체 조건이 바뀌면 tools/buyer_rules.py를 먼저 고친다(수정 전 백업, 엑셀 행 번호와 대조).
4. 확인: 고른 차량의 경매 결과(data/after.json)가 이번 경매일 것인지, 비교 차량 기간 문구가 실제 자료 기간과 같은지, 개인 이름 가림 · 팀 표기 FC · 회사 단위 개소가 적용됐는지(원천 없이 다시 만들면 가림이 빠진다), 차량번호는 유지.
5. 점검: `python3 tools/kaa_check.py KAI=라이브옥션/out/index.html` 이상 0. 폰 320 · 390px 표 칸 밖 글자 0. `node 라이브옥션/tools/live_chk.js 라이브옥션/out/index.html`로 걸러 남은 차만 해제 · 내려받기 되는지 확인한다.
6. 게시: out/index.html을 KAI-Live-auction-dashboard. 저장소 index.html로 복사해 main에 올리고, 바뀐 숫자(대상 차량 수 · 업체 수)를 이전 판과 함께 보고한다.
