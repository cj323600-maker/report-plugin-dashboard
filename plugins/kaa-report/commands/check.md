---
description: 배포 전 전체 점검(숫자 대조 · 화면 규격 · 금지 표현 · 회차 빠짐)
argument-hint: "[html 파일 …]"
---
대상: $ARGUMENTS (비어 있으면 이번 대화에서 만든 화면 전부)

아래를 모두 돌리고 결과를 표 하나로 보고한다(항목 · 결과 · 건수). 하나라도 0이 아니면 원인을 찾아 고친 뒤 다시 돌린다.
1. 숫자: 일보 chk_daily · chk_dash, 회원사 분석 chk_exp.js, 월보 verify_mon.py, 수요공급 분석 테이블 chk_mt_full.js 중 해당하는 것.
2. 회차 빠짐: `python3 tools/chk_rounds.py <html …>`
3. 화면 규격: `node tools/layout_check.js 이름=파일 …`(6개 폭 · 탭 · 접이식 · 금지 표현), `node tools/cell_audit.js <html …>`, 디자인을 바꿨으면 `node tools/skin_audit.js 이름=파일 …`
4. 노트북 크기 5개(1,526 × 678 · 1,536 × 730 · 1,440 × 700 · 1,366 × 650 · 1,280 × 620): `node tools/laptop_check.js 이름=파일 …`로 탭 · 메뉴별 넘침 · 잘림을 재고, 첫 화면 결론 · 큰 숫자가 보이고 글자 잘림이 없는지 화면을 찍어 확인한다.
5. 문구 자동 점검: `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/text_lint.py" <html …>` 오류 0건(질문형 제목 · "우리 ~" · 금지어 · 과장어 · 느낌표 · 화살표 문장 · 백만원 · 개인정보 의심 값). "확인" 항목(단위 없는 머리글)은 눈으로 보고 판단한다. 스크립트가 못 잡는 줄인 표기(단위 · 낱말 없는 숫자)는 제목 · 소제목 · 칸 이름을 뽑아 직접 확인한다.
6. 같은 숫자가 나오는 모든 자리(카드 · 표 · 총평 · 시사점 · 포털 홈)가 같은 값인지 맞춰 본다.
