# report-plugin-dashboard 작업 규칙

이 저장소는 코오롱오토옥션 스킬 허브다. 구조와 자동화는 README.md를 본다.

- 문구는 kaa-report 스킬 kaa-writing-rules를 따른다(평이한 문어체, 질문형 제목 · 과장어 금지, 날짜 YYYY.MM.DD).
- 스킬을 고치면 registry/skills.json 관리 항목과 plugin.json · marketplace.json 버전을 함께 고친다.
- 커밋 전 `bash tests/run_tests.sh && bash tests/test_sync.sh && bash tests/test_catalog.sh` 실패 0건을 확인한다.
- dashboard/index.html · catalog.json · org-plugin-recommendations.md는 생성물이다. 손으로 고치지 말고 template.html과 tools/를 고친 뒤 `python3 tools/build_catalog.py`로 다시 만든다.
- 원천 엑셀 · CSV · pii_hash.json · 실적 숫자 · 회원사 정보 · 개인정보 · 토큰은 저장소에 넣지 않는다.
- 업무 절차의 원본은 KAA_ClaudeCode CLAUDE.md다. 충돌하면 그쪽을 따른다.
