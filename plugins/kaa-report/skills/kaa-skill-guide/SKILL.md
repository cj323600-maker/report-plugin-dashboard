---
name: kaa-skill-guide
description: 코오롱오토옥션 전략기획팀 보고 작업에서 다른 설치 스킬을 함께 쓸 때 사용. 엑셀 원천 정리 · 데이터 검증 · 예산 대비 차이 설명 · PPT 장표 · 경쟁사 · 수출시장 동향 조사 · 계약 검토처럼 kaa-report 명령에 없는 일을 할 때 어떤 스킬을 어떤 순서로 쓰는지 정한다.
version: '1.6.0'
---
# kaa-report와 함께 쓰는 스킬 안내

원칙: kaa-report 명령과 저장소 CLAUDE.md가 먼저다. 아래 스킬은 그 절차에 없는 일을 보탤 때만 쓰고, 결과 문구에는 항상 kaa-writing-rules를 적용한다. 설치되어 있지 않은 스킬은 건너뛰고 그 사실을 알린다.

## 켜 둔 플러그인 · 꺼 둔 플러그인 (2026.12.27 기준)
- 켜 둠: kaa-report · context-handoff · human-in-the-loop(상시)와 ui-design-review(업무, 30일 안 쓰면 꺼짐). 등급과 마지막 사용일은 저장소 플러그인관리.md를 본다.
- 나머지는 꺼 둔다. 아래 업무가 오면 묻지 않고 루트에서 `python3 tools/plugin_auto.py find <낱말>` → 나온 SKILL.md를 읽고 그대로 따름 → `python3 tools/plugin_auto.py use <이름>`으로 기록하고, 무엇을 썼는지 한 줄로 알린다. 세션을 다시 열 필요가 없다.
- 연결 도구 · 명령 · 훅이 있어야 하는 것(playwright 등)만 `python3 tools/plugin_auto.py on <이름>`으로 켠다(세션을 다시 열면 적용, 7일 안 쓰면 저절로 꺼짐). 불필요 등급은 이유를 알린 뒤에만 쓴다.

| 이런 업무가 오면 | 찾아 쓸 플러그인 |
|---|---|
| 새 대시보드 · 보고서 기획 구조 | `planning-skills`, `playground`(단일 HTML 시안) |
| 점검 도구 · 빌드 스크립트 새로 설계 · 대규모 정리 | `feature-dev`, `code-modernization`, `frontier-simplify` |
| 참고 영상 · 유튜브 자료 | `watch-video`, `youtube-transcriber` |
| 외부 시장 자료 조사 | `exa`, `firecrawl` (출처 원자료 대조 전제) |
| 사업계획 엑셀 모델 | `model-builder` |
| 계약 · 개인정보 · 규정 참고 | `legal`, `commercial-legal`, `privacy-legal` (참고 의견, 담당 부서 확인) |
| 회원사 문의 · 영업 · 홍보 · 인사 요청 | `customer-support`, `sales`, `marketing`, `human-resources` |
| 흐름도 · 기획 정리 · 홍보 이미지 | `lucid`, `mindmap`, `canva` |

## 없는 스킬이 필요할 때
켜 둔 것과 plugin_auto.py find로 안 되는 업무면 Claude가 조직 카탈로그(SearchPlugins)에서 찾아 쓰고, 자주 쓰게 되면 .claude/plugin_registry.json(등급표)과 허브 registry/org_plugins.json에 분류와 이유를 더한다. 카탈로그에도 없으면 skill-creator로 허브 plugins/kaa-report에 새로 만든다.

## 업무별 연결

| 업무 | 함께 쓸 스킬 | 쓰는 방법 · 주의 |
|---|---|---|
| 원천 엑셀 점검 · 정리 | `anthropic-skills:xlsx`, `data:validate-data` | 먼저 `scripts/source_check.py`로 파일 종류 · 날짜 확인. 내용 검증은 집계 열(대수 · 금액)만 읽고 개인정보 열은 열지 않는다. |
| 회차 추이 · 이상값 확인 | `data:analyze`, `data:statistical-analysis` | 직전 4회차 · 전년 동회차와 비교. 예측은 범위로만 쓰고 확률 · 적중 표현 금지. |
| 예산 대비 실적 차이 설명 | `month-end-closer:variance-commentary`, `finance:variance-analysis` | 금액은 억원, VAT 포함 · 별도 표기. 차이 원인은 물량(출품 · 낙찰) · 단가(평균 수수료) · 구성(차종 · 회원사)으로 나눠 계산식을 함께 남긴다. |
| 엑셀 수식 · 집계 검증 | `month-end-closer:audit-xls` | 대시보드 숫자와 엑셀 합계를 대조하고 불일치 행을 표로 보고. |
| 경영진 보고 장표 | `anthropic-skills:pptx` | 결론 → 근거 → 제안 순서. 한 장에 메시지 하나, 차트에 값 표시. |
| 수출시장 환경모니터 보강 | `firecrawl:firecrawl-search`, `firecrawl:firecrawl-scrape`, `market-researcher:sector-overview` | 출처 URL과 확인 날짜를 같이 적는다. 확인되지 않은 수치는 "확인 필요". 사내 자료를 외부 검색어에 넣지 않는다. |
| 경쟁 경매장 비교 | `market-researcher:competitive-analysis` | 공개 자료만 사용. 협회 표기는 오토허브옥션. |
| 회원사 · 협력사 계약 검토 | `commercial-legal:vendor-agreement-review`, `commercial-legal:nda-review` | 미국 법 기준 스킬이므로 참고 의견으로만 쓰고 법무 담당 확인이 필요하다고 적는다. |
| 대시보드 화면 품질 | `ui-design-review:review` | 저장소 layout_check · laptop_check 결과가 우선. 디자인 변경 뒤 skin_audit 0 확인. |
| 세션 이어받기 | `/kaa-report:handoff`, `context-handoff:handoff-save` | 클라우드 세션은 handoff.md를 저장소에 커밋해야 다음 세션이 읽는다. |

## 클라우드 세션 순서

1. `/kaa-report:cloud-setup [daily | round | weekly]`
2. 해당 작업 명령(`daily` · `round-update` · `weekly` · `monthly` · `market` · `bot`)
3. `/kaa-report:check` (문구 자동 점검 `scripts/text_lint.py` 포함)
4. `/kaa-report:handoff` → `/kaa-report:deploy`

## 보안
- 원천 엑셀과 tools/pii_hash.json은 커밋하지 않는다. 저장소 .gitignore와 플러그인 훅(hooks/guard_commit.py)이 함께 막는다. 훅은 git 명령으로 실제 올라갈 파일 이름을 보며, 한 줄에 add와 commit이 함께 있어도 걸린다.
- 외부 검색 · 수집 스킬에 회원사명 · 개인정보 · 미공개 실적을 넣지 않는다.
