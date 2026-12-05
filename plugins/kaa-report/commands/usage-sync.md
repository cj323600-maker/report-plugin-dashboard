---
description: 스킬 사용 기록을 집계해 스킬 허브(report-plugin-dashboard)에 반영 · 사용중 · 필요 · 불필요 자동 재분류
---
1. 사용 기록 파일 `~/.claude/kaa-usage/usage.jsonl`이 있는지 확인한다. 없으면 "기록 없음"만 알리고 멈춘다. 기록에는 시각 · 스킬 이름 · 저장소 폴더 이름만 있다.
2. 허브 저장소(cj323600-maker/report-plugin-dashboard) 체크아웃을 찾는다. 없으면 세션에 추가를 요청하고 멈춘다.
3. 허브 루트에서 실행: `python3 tools/ingest_usage.py ~/.claude/kaa-usage/usage.jsonl` → usage/usage.json에 스킬별 사용 횟수 · 마지막 사용일 · 사용 저장소가 합쳐진다(같은 기록을 두 번 넣어도 중복 집계되지 않음).
4. `python3 tools/describe_usage.py`로 새 이름의 쓰임 설명을 채우고(못 찾은 이름은 registry/usage_desc.json에 직접 적음), `python3 tools/build_catalog.py`로 분류와 대시보드를 다시 만들고, 바뀐 분류(사용중 · 필요 · 불필요 이동)를 표로 보고한다.
5. 분류가 바뀌었으면 세션에 연결된 업무 저장소마다 `python3 tools/connect_repo.py <저장소 폴더> --no-notify`로 켜기 · 끄기 설정을 다시 넣는다.
6. 사용자에게 확인을 받은 뒤 usage/ · dashboard/ · templates/ 변경을 커밋 · 푸시한다. 허브 CI가 시험을 다시 돌린다.
7. 반영이 끝난 로컬 기록은 `usage.jsonl.done-YYYYMMDD`로 이름을 바꿔 다음 집계에서 빠지게 한다.
클라우드 세션은 끝나면 기록이 지워지므로 /kaa-report:handoff 전에 이 명령을 먼저 실행한다.
