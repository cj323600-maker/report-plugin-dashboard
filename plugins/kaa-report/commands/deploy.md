---
description: 게시 · 보관 · 커밋 · 푸시 규칙대로 배포
---
1. /kaa-report:check 결과가 모두 0인지 먼저 확인한다. 아니면 배포하지 않는다.
2. 게시 저장소: 일보 Daily-dashboard index.html, 주보 week-dashboard, 월보 month-dashboard, 추이 auction-dashboard, 회원사 분석 country-dashboard, KAI 라이브 옥션 KAI-Live-auction-dashboard., 포털과 보관본은 the-other-dashboard. 새 판을 올릴 때 직전 최신본을 the-other-dashboard 보관 폴더(daily · weekly · monthly)에 같은 파일명 규칙으로 넣는다.
3. the-other-dashboard: 커밋 → `git fetch origin main && git merge --no-edit origin/main` → main과 작업 브랜치에 푸시(자동 점검 봇이 main에 기록을 커밋하므로 매번 병합).
4. KAA_ClaudeCode(master): `git add -A . ':!일보/run18/new'`로 올린다. 원천 엑셀(new/*.xlsx)과 tools/pii_hash.json은 절대 올리지 않는다(플러그인 훅이 커밋 · 푸시를 자동 차단). 바뀐 규칙은 해당 폴더 CLAUDE.md에 날짜와 함께 적는다.
5. 푸시 3~5분 뒤 the-other-dashboard check/layout.json의 latest 이상 0과 `node tools/chk_local.js "<ISO 시각>"` 불일치 0을 확인하고 끝낸다.
6. 재무 수치가 들어간 자료(종합 진단 등)는 공개 게시 저장소에 올리지 않는다. 게시 여부는 사용자가 정한다.
7. 결과는 미리보기 링크와 핵심 숫자(비교 대상 포함)로 짧게 보고한다.
