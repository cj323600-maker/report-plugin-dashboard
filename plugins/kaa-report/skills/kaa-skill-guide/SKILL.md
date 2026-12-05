---
name: kaa-skill-guide
description: 코오롱오토옥션 전략기획팀 보고 작업에서 다른 설치 스킬을 함께 쓸 때 사용. 엑셀 원천 정리 · 데이터 검증 · 예산 대비 차이 설명 · PPT 장표 · 경쟁사 · 수출시장 동향 조사 · 계약 검토처럼 kaa-report 명령에 없는 일을 할 때 어떤 스킬을 어떤 순서로 쓰는지 정한다.
version: '1.3.0'
---
# kaa-report와 함께 쓰는 스킬 안내

원칙: kaa-report 명령과 저장소 CLAUDE.md가 먼저다. 아래 스킬은 그 절차에 없는 일을 보탤 때만 쓰고, 결과 문구에는 항상 kaa-writing-rules를 적용한다. 설치되어 있지 않은 스킬은 건너뛰고 그 사실을 알린다.

## 켜 둔 스킬 · 대기 스킬 (2026.12.05 분류)
업무 저장소 설정(.claude/settings.json)이 조직 플러그인을 켜고 끈다. 분류 원본은 허브 registry/org_plugins.json.
- 켜 둠(필요): 보고 · 대시보드 작업에 매번 쓰는 것. 화면 디자인은 `frontend-design`(디자인 품질) · `design-skills`(비평 · 접근성 · 문구) · `ui-ux-behaves`(표 · 탭 · 차트 규칙) · `modern-web-guidance`(HTML · CSS) · `ui-design-review` · `vectorlab-ux-skills`.
- 대기: 평소 꺼 두고, 아래 업무가 오면 Claude가 묻지 않고 `/kaa-report:skill-on <이름>`으로 켠 뒤 결과를 알린다(그 PC · 저장소에서만, 세션을 다시 열면 적용). 켠 기록이 쌓이면 허브 집계 뒤 자동으로 상시 켜짐.
- 불필요: 사내에서 쓰지 않는 도구 · 미국 법 기준 · 다른 업종 전용. 켜지 않는다.

| 이런 업무가 오면 | 켤 대기 스킬 |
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
켜 둔 스킬 · 대기 스킬로 안 되는 업무면 Claude가 조직 카탈로그(SearchPlugins)에서 찾아 맞는 것을 대기로 켜서 쓰고, 허브 registry/org_plugins.json에 분류와 이유를 더한다. 카탈로그에도 없으면 skill-creator로 허브 plugins/kaa-report에 새로 만든다.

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
| 대시보드 화면 품질 | `ui-design-review:review`, `vectorlab-ux-skills:viewports` | 저장소 layout_check · laptop_check 결과가 우선. 디자인 변경 뒤 skin_audit 0 확인. |
| 세션 이어받기 | `/kaa-report:handoff`, `context-handoff:handoff-save` | 클라우드 세션은 handoff.md를 저장소에 커밋해야 다음 세션이 읽는다. |

## 클라우드 세션 순서

1. `/kaa-report:cloud-setup [daily | round | weekly]`
2. 해당 작업 명령(`daily` · `round-update` · `weekly` · `monthly`)
3. `/kaa-report:check` (문구 자동 점검 `scripts/text_lint.py` 포함)
4. `/kaa-report:handoff` → `/kaa-report:deploy`

## 보안
- 원천 엑셀과 tools/pii_hash.json은 커밋하지 않는다. 플러그인 훅(hooks/guard_commit.py)이 커밋 · 푸시를 자동 차단한다.
- 외부 검색 · 수집 스킬에 회원사명 · 개인정보 · 미공개 실적을 넣지 않는다.
