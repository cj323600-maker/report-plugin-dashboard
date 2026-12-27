# report-plugin-dashboard 작업 규칙

이 저장소는 코오롱오토옥션 스킬 허브다. 구조와 자동화는 README.md를 본다.

- 문구는 kaa-report 스킬 kaa-writing-rules를 따른다(평이한 문어체, 질문형 제목 · 과장어 금지, 날짜 YYYY.MM.DD).
- 스킬을 고치면 registry/skills.json 관리 항목을 함께 고친다. 버전은 계속 올린다(2026.12.05 사용자 지시): 내용이 바뀐 플러그인은 `python3 tools/auto_version.py`가 끝자리를 자동으로 올리고(plugin.json · marketplace.json · registry/versions.json), 대시보드 갱신 워크플로도 매번 같은 검사를 돌린다. 명령 · 스킬을 더하거나 뺀 큰 변경은 사람이 가운데 자리를 올린다.
- 사용 순위는 실시간으로 쌓는다(2026.12.05 사용자 지시): 업무 저장소 · 허브의 Stop 훅(.claude/hooks/kaa_usage.py)이 답을 마칠 때마다 스킬 · 명령 · 작업 도구 · 연결 도구 이름과 시각만 .kaa-usage/에 기록한다. 허브가 함께 열린 세션은 10분 안에 usage/usage.json에 합쳐 푸시하고, 그 밖에는 업무 저장소 푸시 → 동기화가 모은다. 훅 원본은 templates/source-repo/.claude/hooks/kaa_usage.py이고 업무 저장소에는 connect_repo.py로 넣는다.
- 커밋 전 `bash tests/run_tests.sh && bash tests/test_sync.sh && bash tests/test_catalog.sh` 실패 0건을 확인한다.
- dashboard/index.html · catalog.json · org-plugin-recommendations.md는 생성물이다. 손으로 고치지 말고 template.html과 tools/를 고친 뒤 `python3 tools/build_catalog.py`로 다시 만든다.
- 원천 엑셀 · CSV · pii_hash.json · 실적 숫자 · 회원사 정보 · 개인정보 · 토큰은 저장소에 넣지 않는다.
- 업무 절차의 원본은 KAA_ClaudeCode CLAUDE.md와 폴더별 CLAUDE.md다. 충돌하면 그쪽을 따른다.
- plugins/kaa-report는 KAA_ClaudeCode/plugins/kaa-report와 내용 · 버전이 같아야 한다. 어느 한쪽을 고치면 같은 대화에서 다른 쪽도 맞춘다(`diff -r`로 차이 0 확인). 백업 파일은 플러그인 폴더에 두지 않는다(설치되는 곳마다 함께 내려감).
- 플러그인은 실제로 쓰는 것만 켠다(2026.12.21 사용자 지시): 필요 = context-handoff · human-in-the-loop(+ 기본 제공 anthropic-skills)와 허브 kaa-report, 화면 검토용 ui-design-review(업무 등급, 30일 안 쓰면 대기). 나머지는 대기 · 불필요로 꺼 둔다. 쓰이면 사용중으로 켜지고, 최근 7일(policy.json used_window_days) 동안 안 쓰면 대기(past_use_class)로 돌아가 꺼진다. 업무 저장소에는 connect_repo.py가 tools/plugin_auto.py와 SessionStart 훅(sweep)을 넣어, 세션에서 쓸 때 켠 플러그인도 7일 미사용이면 다시 끈다.
