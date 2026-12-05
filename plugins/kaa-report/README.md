# kaa-report 플러그인 (v1.2.0)

코오롱오토옥션 전략기획팀 반복 보고 작업 명령 모음. KAA_ClaudeCode 저장소를 연 세션에서 쓴다. 로컬 PC와 클라우드(claude.ai/code) 세션 모두에서 쓸 수 있다.

| 명령 | 내용 |
|---|---|
| /kaa-report:start | 날짜 확인 · CLAUDE.md와 인계 기록 읽기 · 남은 작업 정리 |
| /kaa-report:cloud-setup [daily · round · weekly] | (v1.1 추가) 클라우드 세션 준비: 저장소 · 도구 · 한국 시각 · 원천 업로드 점검 |
| /kaa-report:daily [기준일] | 일간보고 생성 · 검증 |
| /kaa-report:round-update [경매일] | 회차 결과를 추이 · 회원사 분석 · 환경모니터 · 수요공급 분석 테이블에 반영 |
| /kaa-report:weekly [N월 N주차] | 주간보고 생성과 배포 직전 후처리 |
| /kaa-report:monthly [YYYY-MM] | (v1.1 추가) 월간보고 생성 · 검증 |
| /kaa-report:check [html …] | 배포 전 전체 점검 (문구 자동 점검 추가) |
| /kaa-report:handoff | (v1.1 추가) 인계 기록 .handoff/handoff.md 갱신 |
| /kaa-report:usage-sync | (v1.2 추가) 스킬 사용 기록을 허브에 반영 · 사용중 · 필요 · 불필요 자동 재분류 |
| /kaa-report:deploy | 게시 · 보관 · 커밋 · 푸시 |

스킬
- kaa-writing-rules: 보고서 문구 · 숫자를 쓸 때 문체 · 표기 규칙을 자동 적용.
- kaa-skill-guide (v1.1 추가): 엑셀 검증 · 차이 설명 · PPT · 시장 조사 등 다른 설치 스킬을 kaa 절차에 맞춰 쓰는 방법.

스크립트 (v1.1 추가, 표준 라이브러리만 사용)
- scripts/source_check.py: 원천 파일 종류 · 날짜 · 중복 · 빈 파일 점검. 셀 내용은 열지 않는다.
- scripts/text_lint.py: HTML 문구 점검(질문형 제목 · "우리 ~" · 금지어 · 과장어 · 느낌표 · 화살표 · 백만원 · 개인정보 의심 값). 오류가 있으면 종료 코드 1.

훅
- hooks/guard_commit.py (v1.1): `git add` · `git commit` · `git push` 때 원천 엑셀과 tools/pii_hash.json이 포함되면 차단.
- hooks/log_usage.py (v1.2): 스킬 · 명령 사용 시 이름 · 시각 · 저장소 폴더 이름만 ~/.claude/kaa-usage/usage.jsonl에 기록(프롬프트 내용 없음).

클라우드 세션 순서: cloud-setup → (daily · round-update · weekly · monthly) → check → usage-sync → handoff → deploy

설치: `/plugin marketplace add cj323600-maker/report-plugin-dashboard` → `/plugin install kaa-report@kaa-tools`
명령 내용과 CLAUDE.md가 다르면 CLAUDE.md가 우선이다. 절차가 바뀌면 이 폴더의 명령 파일도 함께 고친다.

## 변경 이력
- 2026.12.05 v1.2.0: 스킬 사용 기록 훅, usage-sync 명령 추가. 배포 위치를 스킬 허브(report-plugin-dashboard)로 이전.
- 2026.12.05 v1.1.0: cloud-setup · handoff · monthly 명령, kaa-skill-guide 스킬, 원천 · 문구 점검 스크립트, 커밋 보안 훅 추가. daily · round-update · check · deploy · start에 연결.
