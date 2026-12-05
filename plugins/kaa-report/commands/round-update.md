---
description: 경매 회차 결과 반영(출품 및 낙찰 추이 · 회원사 분석 · 수출시장 환경모니터 · 수요공급 분석 테이블)
argument-hint: "[경매일 YYYY-MM-DD]"
---
경매일: $ARGUMENTS

1. 루트 CLAUDE.md의 "11/18 회차 갱신 절차"와 "12/2 회차 갱신" 항목, 매칭테이블/CLAUDE.md를 읽고 그 순서를 따른다.
2. 원천 = 경매 전체 데이터_(경매 당일 또는 다음 날 집계). 먼저 `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/source_check.py" <원천 폴더> --date <경매일> --round`로 확인한다. 일보 run18/new/에는 낙찰취소 반영본(지난 회차 재다운로드)을 넣지 않는다.
3. 각 스크립트를 고치기 전에 백업한다. 월이 바뀌면 회원사분석 tools/cfg.py의 월 assert를 고친다.
4. 순서: 추이 t3y_update.py → 회원사 분석(add_round → … → combine → node tools/chk_exp.js) → 환경모니터(일보 폴더에서 mkt/season_update.py → mkt/build.py) → 수요공급 분석 테이블(mk_round → mt_data → … → mt_top → mt_build2 → mt_m_build → mt_guide_build).
5. 교차 검증: 같은 회차 출품 · 낙찰 · 낙찰률, 연도 누적, 수출 낙찰이 네 화면에서 같은지 확인하고 숫자를 표로 보고한다.
6. 배포 뒤 `node tools/chk_local.js "<ISO 시각, 예 2026-12-09T21:30:00+09:00>"`로 불일치 0을 확인한다.
