---
description: KAI 라이브 옥션 재고 선별 화면 갱신(매주 수요일 경매 뒤)
argument-hint: "[경매일 YYYY-MM-DD]"
---
경매일: $ARGUMENTS

1. 라이브옥션/CLAUDE.md를 읽고 그 순서를 따른다.
2. 필요한 자료: 그 회차 경매 전체 데이터_, 새 재고 엑셀, 업체별 선호 조건 엑셀(바뀌었을 때만). 없으면 무엇이 필요한지 알리고 멈춘다. 업체 조건 엑셀이 이미 반영된 판과 같으면(행 수 · 업체 수 · 규칙 대조) 숫자는 그대로라고 알린다.
3. 실행: `cd 라이브옥션 && python3 tools/live_data.py && python3 tools/live_buyer.py && python3 tools/live_build.py` → out/index.html. 업체 조건이 바뀌면 tools/buyer_rules.py를 먼저 고친다(수정 전 백업, 엑셀 행 번호와 대조).
4. 확인: 비교 차량 기간 문구가 실제 자료 기간과 같은지, 개인 이름 가림 · 팀 표기 FC가 적용됐는지(원천 없이 다시 만들면 가림이 빠진다), 차량번호는 유지.
5. 점검: `python3 tools/kaa_check.py KAI=라이브옥션/out/index.html` 이상 0. 폰 320 · 390px 표 칸 밖 글자 0.
6. 게시: out/index.html을 KAI-Live-auction-dashboard. 저장소 index.html로 복사해 main에 올리고, 바뀐 숫자(대상 차량 수 · 업체 수)를 이전 판과 함께 보고한다.
