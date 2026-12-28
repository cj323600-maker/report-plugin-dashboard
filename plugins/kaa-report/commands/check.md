---
description: 배포 전 전체 점검(숫자 대조 · 문구 · 화면 규격 · 노트북 · 회차 빠짐)을 한 번에 돌리고 표로 보고
argument-hint: "[이름=html 파일 …]"
---
대상: $ARGUMENTS (비어 있으면 이번 대화에서 만들거나 고친 화면 전부)

1. 루트에서 한 번에 돌린다: `python3 tools/kaa_check.py 이름=파일 …` (예: `일보=../daily-dashboard/index.html 주보=../week-dashboard/index.html`). 화면 종류를 제목으로 판별해 문구(text_lint) · 숫자 대조(일보 chk_daily · chk_dash) · 회차 빠짐(chk_rounds) · 폰 표 칸(cell_audit) · 화면 규격 6개 폭(layout_check) · 노트북 5개 크기(laptop_check) · MATCH-UP 화면은 가시성(vis_audit, 글자 12.5px 미만 · 대비 4.5 미만), 추이는 그래프 값 겹침(trend_label), 국내 경매장 시장은 원천 대조(chk_kmarket), 밝은 화면 변환을 쓰는 화면은 열릴 때 바탕색(first_paint)을 돌리고 표 하나로 보여 준다. 급하면 `--quick`(노트북 점검 제외).
2. 이 도구가 돌리지 않는 것은 해당할 때 따로 돌린다: 회원사분석 폴더에서 `node tools/chk_exp.js`, 월보 폴더에서 그 달 verify(11월 `python3 tools/verify_nov.py`), MATCH-UP `python3 tools/mt_check_ops.py --dry`(11 ~ 25분, 뒤에서 timeout 7200000. 다른 점검과 겹치면 40분을 넘긴다), 카봇 /kaa-report:bot, 디자인을 바꿨으면 `node tools/skin_audit.js 이름=파일 …`.
3. 결과 읽기
   - "이상"이 하나라도 있으면 원인을 찾아 고친 뒤 다시 돌린다. 고칠 때 숫자 · 그래프는 숨기지 않는다.
   - 클라우드는 대체 글꼴이라 1~6px 차이나 이전부터 기록된 값(규칙기록/04 · 05 · 06에서 "남은 것"으로 찾는다)은 GitHub 자동 점검(the-other-dashboard/check/layout.json, 실제 글꼴)이 0이면 기존 값으로 보고, 새로 생긴 것만 고친다. 어느 쪽인지 구분해 보고한다. 올리기 전에 GitHub와 같은 글꼴 조건으로 보려면 tools/erp_lab의 ghscan.js를 쓴다(README.md).
   - 문구의 "확인" 건수는 오류가 아니다. 뉴스 제목 인용 · 차량 등급 이름(최고급형) · 경로 이름(경매 → 공매 → 경매)이 아닌 것만 고친다.
4. 같은 숫자가 나오는 모든 자리(카드 · 표 · 총평 · 시사점 · 포털 홈)가 같은 값인지 맞춰 본다. 보고서 사이 대조는 `node tools/chk_cross.js <숫자 …>`.
5. 노트북 크기 화면을 한 장 이상 찍어 첫 화면에 결론과 큰 숫자가 보이는지 눈으로 확인한다.
6. 저장소 밖 HTML(시안 · 새 화면)은 `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/text_lint.py" <html …>`로 문구를 따로 본다.
7. 결과는 표(화면 · 점검 · 결과 · 건수)로 보고하고, 고친 것과 남긴 것을 나눠 적는다.
8. 단추를 눌러 저장하는 시험은 실제 중계 서버로 기록이 가지 않게 한다. 창을 닫을 때 보내는 기록은 가로채기를 지나지 않으므로 브라우저를 막힌 프록시로 띄운다(tools/erp_lab/README.md "꼭 지킬 것").
