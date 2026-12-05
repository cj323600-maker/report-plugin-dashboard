# 조직 플러그인 권고안 (관리자용)

claude.ai 조직 설정의 플러그인 메뉴에서 아래대로 켜고 끈다. 사용 기록에 따라 자동으로 다시 만들어진다.

## 켜기 유지 (실제 사용 중) · 1개

| 플러그인 | 사용 횟수 | 근거 | 비고 |
|---|---:|---|---|
| model-builder | 1 | 최근 60일 안에 사용(누적 1회, 마지막 2026.12.05) | 사업계획 엑셀 모델(DCF · 3표) 검토 시 |

## 켜기 (업무에 필요) · 29개

| 플러그인 | 사용 횟수 | 근거 | 비고 |
|---|---:|---|---|
| anthropic-skills | 0 | 지정값(사용 기록 없음) | 엑셀 · 워드 · PPT · PDF 보고서 작성(기본 제공) |
| claude-md-management | 0 | 지정값(사용 기록 없음) | CLAUDE.md 규칙 관리 |
| claude-security | 0 | 지정값(사용 기록 없음) | 코드 보안 점검 |
| code-review | 0 | 지정값(사용 기록 없음) | 스크립트 변경 검토 |
| commit-commands | 0 | 지정값(사용 기록 없음) | 커밋 · 푸시 |
| context-handoff | 0 | 지정값(사용 기록 없음) | 세션 인계 |
| data | 0 | 지정값(사용 기록 없음) | 원천 데이터 분석 · 검증 · 차트 |
| design | 0 | 지정값(사용 기록 없음) | 화면 설계 검토 |
| design-skills | 0 | 지정값(사용 기록 없음) | 화면 비평 · 접근성(글자 대비) · 문구(UX writing) 점검 |
| engineering | 0 | 지정값(사용 기록 없음) | 대시보드 스크립트 개발 · 장애 대응 |
| finance | 0 | 지정값(사용 기록 없음) | 마감 · 대사 · 차이 분석 |
| frontend-design | 0 | 지정값(사용 기록 없음) | 대시보드 · 보고서 HTML 디자인 품질 |
| github | 0 | 지정값(사용 기록 없음) | 저장소 작업 |
| hookify | 0 | 지정값(사용 기록 없음) | 반복 실수 방지 훅 작성 |
| human-in-the-loop | 0 | 지정값(사용 기록 없음) | 확인 요청 관리 |
| market-researcher | 0 | 지정값(사용 기록 없음) | 수출시장 · 경쟁 경매장 조사 |
| modern-web-guidance | 0 | 지정값(사용 기록 없음) | HTML · CSS 최신 기법(반응형 · 노트북 한 화면 맞춤) |
| month-end-closer | 0 | 지정값(사용 기록 없음) | 월 마감 · 차이 설명 · 엑셀 수식 점검 |
| operations | 0 | 지정값(사용 기록 없음) | 절차서 · 운영 매뉴얼 · 현황 보고 |
| pdf-viewer | 0 | 지정값(사용 기록 없음) | PDF 보고서 확인 |
| playwright | 0 | 지정값(사용 기록 없음) | 대시보드 화면 점검 자동화 |
| plugin-dev | 0 | 지정값(사용 기록 없음) | 플러그인 개발 · 검증 |
| productivity | 0 | 지정값(사용 기록 없음) | 할 일 · 업무 기억 관리 |
| security-guidance | 0 | 지정값(사용 기록 없음) | 보안 점검 |
| skill-creator | 0 | 지정값(사용 기록 없음) | 새 스킬 개발 |
| superpowers | 0 | 지정값(사용 기록 없음) | 개발 절차(계획 · 디버깅 · 시험) |
| ui-design-review | 0 | 지정값(사용 기록 없음) | 대시보드 화면 품질 |
| ui-ux-behaves | 0 | 지정값(사용 기록 없음) | 표 · 탭 · 차트 · 날짜 화면 규칙(보고서 탭 · 표 구조와 직결) |
| vectorlab-ux-skills | 0 | 지정값(사용 기록 없음) | 대시보드 반응형 · 표 · 폼 규칙 |

## 평소 끄기 · 필요할 때 켜기 · 33개

| 플러그인 | 사용 횟수 | 근거 | 비고 |
|---|---:|---|---|
| box | 0 | 지정값(사용 기록 없음) | 연결된 파일 저장소 아님(연결 시 켬) |
| browser-use | 0 | 지정값(사용 기록 없음) | 로그인이 필요한 웹 화면 확인(기본 점검은 playwright로 충분) |
| canva | 0 | 지정값(사용 기록 없음) | 홍보용 이미지 · 카드 제작 시 |
| claude-code-setup | 0 | 지정값(사용 기록 없음) | 저장소 자동화(훅 · 설정) 추천이 필요할 때 |
| claude-jira-skill | 0 | 지정값(사용 기록 없음) | Jira 미사용(도입 시 켬) |
| claude-memory | 0 | 지정값(사용 기록 없음) | 기억 관리 중복(CLAUDE.md 인계 방식 사용) |
| code-modernization | 0 | 지정값(사용 기록 없음) | 오래된 보고서 스크립트를 크게 정리할 때(과거 22회 사용) |
| cognee-memory | 0 | 지정값(사용 기록 없음) | 매 프롬프트 내용을 외부 기억 저장소에 저장 · 주입 → 업무 기록은 CLAUDE.md 인계 방식 사용, 보안 확인 전 대기 |
| commercial-legal | 0 | 지정값(사용 기록 없음) | 미국 법 기준 계약 검토(참고 필요 시) |
| customer-support | 0 | 지정값(사용 기록 없음) | 회원사 문의 응대 초안이 필요할 때 |
| desktop-commander | 0 | 지정값(사용 기록 없음) | PC 작업 폴더를 직접 다룰 때(클라우드 세션에서는 불필요) |
| dropbox | 0 | 지정값(사용 기록 없음) | 연결된 파일 저장소 아님(연결 시 켬) |
| enterprise-search | 0 | 지정값(사용 기록 없음) | 사내 자료 연결 후 사용 |
| exa | 0 | 지정값(사용 기록 없음) | 수출시장 환경모니터 외부 자료 조사(출처 원자료 대조 전제) |
| feature-dev | 0 | 지정값(사용 기록 없음) | 점검 도구 · 빌드 스크립트를 새로 설계할 때 |
| firecrawl | 0 | 지정값(사용 기록 없음) | 공개 웹 자료 수집이 필요할 때(키 필요) |
| frontier-simplify | 0 | 지정값(사용 기록 없음) | 스크립트 단순화 검토가 필요할 때 |
| gitkraken | 0 | 지정값(사용 기록 없음) | git 그래프 · 충돌 해결이 복잡할 때(git 명령으로 충분) |
| human-resources | 0 | 지정값(사용 기록 없음) | 경영지원 인사 업무 요청 시 |
| legal | 0 | 지정값(사용 기록 없음) | 계약 · 규정 참고 검토(최종 판단은 담당 부서) |
| lucid | 0 | 지정값(사용 기록 없음) | 업무 흐름도 작성 요청 시 |
| marketing | 0 | 지정값(사용 기록 없음) | 홍보 자료 요청 시 |
| mindmap | 0 | 지정값(사용 기록 없음) | 기획 정리 요청 시 |
| planning-skills | 0 | 지정값(사용 기록 없음) | 새 대시보드 · 보고서 기획 구조를 잡을 때 |
| playground | 0 | 지정값(사용 기록 없음) | 단일 HTML 시안을 빠르게 만들 때 |
| privacy-legal | 0 | 지정값(사용 기록 없음) | 미국 법 기준 개인정보 검토(참고 필요 시) |
| product-management | 0 | 지정값(사용 기록 없음) | 기획서 · 로드맵 요청 시 |
| project-artifact | 0 | 지정값(사용 기록 없음) | 보고서 · 시안을 공유 페이지로 낼 때 |
| ralph-loop | 0 | 지정값(사용 기록 없음) | 같은 작업 반복 실행이 필요할 때(과거 6회 사용) |
| sales | 0 | 지정값(사용 기록 없음) | 경매영업 거래처 분석 요청 시 |
| skills-updater | 0 | 지정값(사용 기록 없음) | 외부 스킬 갱신 확인(허브 동기화가 기본) |
| watch-video | 0 | 지정값(사용 기록 없음) | 참고 영상(화면 디자인 참고 등)을 볼 때 |
| youtube-transcriber | 0 | 지정값(사용 기록 없음) | 유튜브 자료 내용 정리가 필요할 때 |

## 판단 필요 · 0개

| 플러그인 | 사용 횟수 | 근거 | 비고 |
|---|---:|---|---|

## 끄기 (업무 관련성 낮음) · 124개

| 플러그인 | 사용 횟수 | 근거 | 비고 |
|---|---:|---|---|
| Notion | 0 | 지정값(사용 기록 없음) | 사내 미사용 도구 |
| adobe-for-creativity | 0 | 지정값(사용 기록 없음) | 엑셀 · PPT · PDF는 기본 스킬(xlsx · pptx · pdf)로 처리 |
| adspirer-ads-agent | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| adspirer-analytics | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| agentic-council | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| ai-video-editor | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| airtable | 0 | 지정값(사용 기록 없음) | 사내 미사용 도구 |
| apollo | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| apptweak-api | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| aws-startup-advisor | 0 | 지정값(사용 기록 없음) | AWS 창업 지원(사내 미사용) |
| base44 | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| bigdata-com | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| bio-research | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| brand-voice | 0 | 지정값(사용 기록 없음) | 문체는 kaa-writing-rules로 관리 |
| brightdata-plugin | 0 | 지정값(사용 기록 없음) | 외부 조사 중복 |
| carta-crm | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| carta-investors | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| caveman | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| chrome-extension-builder | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| claude-for-financial-advisors | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| claude-for-manufacturing | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| claude-for-msft-365-install | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| claude-opus-4-5-migration | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| codesign | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| common-room | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| corporate-legal | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| cowork-plugin-management | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| creative-claw | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| creparser-deals | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| daloopa | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| databricks | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| datadog | 0 | 지정값(사용 기록 없음) | 서버 운영 감시 대상 없음 |
| datarobot-agent-skills | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| design-council | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| design-dev-bridge | 0 | 지정값(사용 기록 없음) | 피그마 연동 전용 |
| design-drift | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| design-is-code | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| design-steward | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| design-superpowers | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| design-system-by-blue | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| design-with-blocks | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| earnings-reviewer | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| employment-legal | 0 | 지정값(사용 기록 없음) | 미국 노동법 기준 |
| equibles | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| equity-research | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| fastly-agent-toolkit | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| figma | 0 | 지정값(사용 기록 없음) | 디자인 원본을 피그마로 관리하지 않음 |
| findaffiliates | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| frontdeskchat | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| ghost-writer | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| hostinger | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| humanize-kit | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| humanize-writing | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| humanizer | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| hzblj-skills | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| image-generation | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| investment-banking | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| ip-legal | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| it-reelsmaker | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| kaa-report | 0 | 고정 지정 | 조직에 올라간 이전판(1.0.0). 허브 kaa-report@kaa-tools(1.3.0)로 대체, 명령 중복 방지 |
| kling-ai | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| koalafix | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| law-student | 0 | 지정값(사용 기록 없음) | 학습용 |
| learn-with-coursera | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| learning-framework | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| learning-planner | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| legal-builder-hub | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| legal-clinic | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| linkedin-sales-navigator | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| litigation-legal | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| lseg | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| matematic-humanizer | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| math-olympiad | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| mattpocock-skills | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| mcp-server-dev | 0 | 지정값(사용 기록 없음) | MCP 서버 개발 업무 없음 |
| meshy-3d-agent | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| miro | 0 | 지정값(사용 기록 없음) | 사내 미사용 도구 |
| mongodb | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| motion-reel | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| motley | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| nimble | 0 | 지정값(사용 기록 없음) | 외부 조사 중복(exa 대기로 충분) |
| nvidia-skills | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| obsidian-notes | 0 | 지정값(사용 기록 없음) | 사내 미사용 도구 |
| paperswithcode | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| pinecone | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| pitch-agent | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| postiz | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| prisma | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| private-equity | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| product-legal | 0 | 지정값(사용 기록 없음) | 미국 제품 법무 기준 |
| product-tracking-skills | 0 | 지정값(사용 기록 없음) | 접속 기록은 자체 track.js로 운영 |
| regulatory-legal | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| remotion | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| roblox-dev | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| sanity | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| searchfit-seo | 0 | 지정값(사용 기록 없음) | 사내 화면이라 검색 노출 불필요 |
| sentry | 0 | 지정값(사용 기록 없음) | 서버 운영 감시 대상 없음 |
| seo-audit | 0 | 지정값(사용 기록 없음) | 사내 화면이라 검색 노출 불필요 |
| server4agent | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| slack-by-salesforce | 0 | 지정값(사용 기록 없음) | 사내 미사용 도구 |
| slidely | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| slideworks | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| small-business | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| smartbear | 0 | 지정값(사용 기록 없음) | API 시험 대상 없음 |
| social-media-skills | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| sp-global | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| study-desk | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| study-planner | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| superdesign | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| taskaid | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| togetherai-skills | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| twilio-developer-kit | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| unity | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| unreal-engine-skills-for-claude-code | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| vercel | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| veriacta | 0 | 지정값(사용 기록 없음) | 유럽 법령 전용 |
| vpai | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| website-design | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| wix | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| workos | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| zapier | 0 | 지정값(사용 기록 없음) | 사내 미사용 도구 |
| zizi-skills | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| zoom-plugin | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
| zoominfo | 0 | 지정값(사용 기록 없음) | 업무 관련성 낮음 |
