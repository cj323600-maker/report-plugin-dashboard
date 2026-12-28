# kaa-report 플러그인 (v1.6.0)

코오롱오토옥션 전략기획팀 반복 보고 작업 명령 모음. KAA_ClaudeCode 저장소를 연 세션에서 쓴다(로컬 PC · 클라우드 모두).
개발 원본은 스킬 허브 cj323600-maker/report-plugin-dashboard. KAA_ClaudeCode의 같은 폴더는 같은 판의 사본이다.

| 명령 | 하는 일 |
|---|---|
| /kaa-report:start | 날짜 · 규칙 · 인계 기록 · 남은 작업 확인 |
| /kaa-report:cloud-setup [daily · round · weekly] | 클라우드 세션 준비(저장소 · 도구 · 한국 시각 · 원천 업로드) |
| /kaa-report:daily [기준일] | 일간보고 생성 · 검증 |
| /kaa-report:round-update [경매일] | 경매 회차 갱신(일간보고 뒤 추이 · MATCH-UP 오더 · 회원사 분석 · 환경모니터 · 출품 구조 분석 · KAI · 카봇) |
| /kaa-report:weekly [N월 N주차] | 주간보고 생성과 배포 직전 후처리 |
| /kaa-report:monthly [N월 마감] | 월간보고 생성과 배포 직전 후처리 |
| /kaa-report:live [경매일] | KAI 라이브 옥션 재고 선별 화면 갱신 |
| /kaa-report:market [협회 엑셀] | 협회 속보 · 월간 자료로 국내 경매장 시장과 타 경매장 탭 갱신 |
| /kaa-report:bot [점검 · 질문] | 카봇 정기점검 · 답 수정 · 새 판 게시 |
| /kaa-report:predict [before · after] | 화요일 일보 예측 점검 · 경매 뒤 오차 보고 |
| /kaa-report:check [이름=html …] | 배포 전 전체 점검(tools/kaa_check.py 한 번에) |
| /kaa-report:fix [오류 내용] | 오류 수정 · 같은 종류 자동 검사 추가 네 단계 |
| /kaa-report:deploy | 배포 |
| /kaa-report:handoff | 인계 기록 갱신 |
| /kaa-report:usage-sync | 스킬 사용 기록을 허브에 반영 · 자동 재분류 |
| /kaa-report:skill-on · skill-off <이름> | 연결 도구가 필요한 대기 플러그인을 이 PC · 저장소에서만 켜기 · 끄기(평소에는 tools/plugin_auto.py find → use) |

스킬
- kaa-writing-rules: 보고서 문구 · 숫자 표기 규칙.
- kaa-nav-patterns: 메뉴 · 화면 배치 형태(확장 레일 · 2단 사이드바 · 아코디언 · 하단 탭 등) 고르는 기준과 참고 구현.
- kaa-ui-terms: 화면 부품 이름 100개와 ERP에서 쓰는 곳 · 후보 자리.
- kaa-skill-guide: 켜 둔 플러그인 · 꺼 둔 플러그인 안내와 다른 스킬을 kaa 절차에 맞춰 쓰는 방법.

스크립트(표준 라이브러리만): source_check.py(원천 파일 이름의 날짜 점검, 셀 내용 안 읽음) · text_lint.py(HTML 문구 점검) · skill_switch.py(대기 스킬 켜기 · 끄기).
훅: guard_commit.py(원천 엑셀 · pii_hash.json이 git add · commit · push로 올라가는 것을 막음, 저장소 .gitignore와 함께 씀) · log_usage.py(스킬 이름 · 시각 · 저장소 폴더 이름만 기록).

명령과 저장소 문서(CLAUDE.md · 폴더별 CLAUDE.md)가 다르면 저장소 문서를 따른다. 이 폴더를 고치면 두 저장소를 같은 내용 · 같은 버전으로 맞추고 plugin.json · 각 저장소 .claude-plugin/marketplace.json의 버전을 함께 올린다. 세션에 설치된 판은 허브에서 새 버전을 받은 뒤에 바뀐다.

설치: `/plugin marketplace add cj323600-maker/report-plugin-dashboard` → `/plugin install kaa-report@kaa-tools`. 업무 저장소에 허브 설정이 들어 있으면 저장소를 열 때 자동 설치된다.
