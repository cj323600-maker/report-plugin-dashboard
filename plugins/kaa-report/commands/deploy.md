---
description: 게시 · 보관 · 커밋 · 푸시 규칙대로 배포
---
1. /kaa-report:check 결과가 모두 0인지 먼저 확인한다. 아니면 배포하지 않는다.
2. 게시 저장소: 일보 Daily-dashboard index.html, 주보 week-dashboard, 월보 month-dashboard, 추이 auction-dashboard, 회원사 분석 country-dashboard, KAI 라이브 옥션 KAI-Live-auction-dashboard., 포털 · 환경모니터 · 출품 구조 분석과 보관본은 the-other-dashboard, 국내 경매장 시장은 the-other-dashboard/kmarket(/kaa-report:market), 카봇은 the-other-dashboard/bot(/kaa-report:bot), MATCH-UP은 매칭테이블/tools/mt_deploy.py(Matching-dashboard → kaa-work-matching-table). 새 판을 올릴 때 직전 최신본을 the-other-dashboard 보관 폴더(daily · weekly · monthly)에 같은 파일명 규칙으로 넣는다. 같은 저장소의 사본이 두 폴더(Daily-dashboard · daily-dashboard 등)에 있으면 올린 뒤 다른 쪽도 pull 한다.
3. 일보를 올린 뒤 주보에 같은 탭을 다시 옮긴다: day_tabs → after_talk(주보에 실린 경매일) → pcfit(/kaa-report:daily 8번).
4. 워크스페이스: 일보 · 주보 · 월보를 kaa-dashboard/kaa-dash-daliy · kaa-dash-weekly · kaa-dash-monthly에도 `python3 tools/kaa_sync.py <새 게시본 index.html> <워크스페이스 index.html>`로 맞춘다. 최신 origin/main에서 브랜치를 만들고 개발자가 넣은 부분은 유지한다. 1,526 · 390px에서 개발자 추가분을 뺀 글자 일치 · 가로 넘침 0 · JS 오류 0을 확인한 뒤 묻지 않고 PR을 병합한다(병합하면 바로 운영 반영).
5. the-other-dashboard: 커밋 → `git fetch origin main && git merge --no-edit origin/main` → main과 작업 브랜치에 푸시(자동 점검 봇이 main에 기록을 커밋하므로 매번 병합). 다른 대화도 같은 저장소에 올리므로 파일을 덮기 전에 게시본이 내가 고치기 시작한 판과 같은지 보고, 다르면 세 판을 합친다(git merge-file). 강제 푸시는 하지 않는다.
6. KAA_ClaudeCode(master): `git add -A . ':!일보/run18/new'`로 올리고, PR은 묻지 않고 병합한 뒤 한 줄로 알린다. 원천 엑셀(new/*.xlsx)과 tools/pii_hash.json은 절대 올리지 않는다(.gitignore와 플러그인 훅이 함께 막는다). 새 기록은 규칙기록/의 해당 파일 끝에 날짜와 함께 적고, 바뀐 규칙은 CLAUDE.md의 그 줄을 고쳐 쓴다.
7. 푸시 3~5분 뒤 the-other-dashboard check/layout.json의 latest 이상 0과 `node tools/chk_local.js "<ISO 시각>"` 불일치 0을 확인하고 끝낸다.
8. 재무 수치가 들어간 자료(종합 진단 등)는 공개 게시 저장소에 올리지 않는다. 게시 여부는 사용자가 정한다.
9. 결과는 미리보기 링크와 핵심 숫자(비교 대상 포함)로 짧게 보고한다.
