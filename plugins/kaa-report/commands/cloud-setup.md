---
description: 클라우드 세션 준비(저장소 · 도구 · 한국 시각 · 원천 파일 업로드 · 보안 가드 확인)
argument-hint: "[daily | round | weekly]"
---
작업 종류: $ARGUMENTS (비어 있으면 daily)

클라우드(claude.ai/code) 세션은 매번 새 컨테이너에서 시작하므로, 로컬 PC와 달리 아래를 먼저 확인한다. 결과는 표 하나(항목 · 결과 · 조치)로 보고한다.

1. 저장소: 작업 디렉터리 또는 하위에 KAA_ClaudeCode(루트 CLAUDE.md 존재)가 있는지 찾는다. 없으면 "환경 설정에서 저장소 cj323600-maker/KAA_ClaudeCode를 세션에 추가해야 한다"고 알리고 멈춘다.
2. 도구: `python3 --version`, `node --version`, `python3 -c "import openpyxl, pandas"`를 확인한다. 빠진 패키지는 저장소의 requirements 파일이 있으면 그것으로만 설치하고, 무엇을 설치했는지 보고한다.
3. 시각: 컨테이너는 UTC이므로 날짜 계산은 항상 `TZ=Asia/Seoul date`로 한다. 스크립트에 날짜 인자를 넘길 때도 한국 날짜를 쓴다.
4. 원천 파일: 원천 엑셀은 저장소에 없다(커밋 금지 대상). 사용자에게 대화창에 첨부를 요청하고, 받은 파일을 일보/run18/new/로 옮긴 뒤 점검한다.
   `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/source_check.py" 일보/run18/new --date <한국 기준일>` (경매 전체 데이터는 직전 3개 회차까지 한 파일로 받는다. 회차 결과만 보려면 `--round`, 일보 원천과 함께 보려면 `--all`)
   종료 코드 1(빠짐 · 빈 파일)이면 무엇이 필요한지 알리고 멈춘다. 3(기준일보다 이른 파일)이면 며칠 자료인지 알리고 새로 받을지 정한다. 원천의 개인정보 열은 열거나 출력하지 않는다.
5. 개인정보 해시: tools/pii_hash.json이 필요한 작업인데 파일이 없으면 첨부를 요청한다. 이 파일도 커밋하지 않는다.
6. 보안 가드: 저장소 .gitignore와 이 플러그인의 훅이 원천 엑셀 · pii_hash.json 커밋을 함께 막는다는 것을 한 줄로 알린다.
7. 다음 명령 안내: daily → /kaa-report:daily, round → /kaa-report:round-update, weekly → /kaa-report:weekly.

주의: 클라우드 컨테이너는 일정 시간이 지나면 지워진다. 작업 결과는 끝날 때 /kaa-report:handoff 로 인계 기록을 남기고 /kaa-report:deploy 로 커밋 · 푸시해야 보존된다. 업로드한 원천 엑셀은 세션이 끝나면 함께 사라지며, 다른 곳에 따로 저장하지 않는다.
