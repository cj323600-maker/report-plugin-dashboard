# report-plugin-dashboard

코오롱오토옥션 전략기획팀 **스킬 허브**. 사내에서 쓰는 Claude Code 스킬을 이 저장소 하나에서 설치 · 개발 · 관리한다.

- 설치: 이 저장소가 플러그인 마켓플레이스(kaa-tools)다.
- 동기화: 업무 저장소들의 main(master)에서 스킬이 바뀌면 이 허브로 자동으로 모인다.
- 분류: 스킬을 사용중 · 필요 · 대기 · 불필요로 나누고 실제 사용 기록으로 자동 재분류한다.
- 켜기 · 끄기: 업무 저장소를 열면 필요한 플러그인은 자동 설치 · 켜짐, 대기 · 불필요는 꺼짐(대기는 업무 저장소의 `python3 tools/plugin_auto.py find 낱말` → SKILL.md 읽기 → `use 이름`으로 쓰고, 연결 도구가 필요할 때만 `on 이름`으로 켬).
- 관리: `dashboard/index.html` 스킬 관리 대시보드(관리대장 · 분류 보드 · 사용 순위 · 변경 이력).

## 구조
| 경로 | 내용 |
|---|---|
| .claude-plugin/marketplace.json | 마켓플레이스 정의(kaa-tools) |
| plugins/kaa-report/ | 보고 작업 플러그인 v1.5.0 (명령 15개 · 스킬 4개 · 훅 2개 · 스크립트 3개, KAA_ClaudeCode의 같은 폴더와 같은 판) |
| plugins/*-skills/ | 업무 저장소의 낱개 스킬을 자동으로 묶은 플러그인(동기화가 만듦) |
| registry/skills.json | 허브 스킬 관리대장(담당 · 상태 · 사용처 · 점검일) |
| registry/org_plugins.json | 조직 플러그인 카탈로그 분류 지정값 |
| registry/policy.json | 분류 기준 숫자(사용 판단 기간 등) |
| usage/usage.json | 스킬 사용 집계(이름 · 횟수 · 날짜만) |
| sync/sources.json | 스킬을 가져올 업무 저장소 목록 |
| dashboard/ | 대시보드 템플릿과 생성 결과, 관리자 권고안 |
| tools/ | 동기화 · 사용 집계 · 분류 · 대시보드 생성 · 저장소 연결 도구 |
| templates/source-repo/ | 업무 저장소에 넣을 자동 설치 설정 · 변경 알림 워크플로 |
| tests/ | 자체 시험 3종(스크립트 · 훅, 동기화, 분류 · 대시보드) |
| .github/workflows/ | 점검(CI) · 동기화 · 대시보드 갱신 자동화 |

## 처음 설정 (한 번만)
1. **설치**: Claude Code에서
   ```
   /plugin marketplace add cj323600-maker/report-plugin-dashboard
   /plugin install kaa-report@kaa-tools
   ```
2. **동기화 토큰**: 업무 저장소가 비공개이므로 읽기 권한 토큰이 필요하다.
   GitHub → Settings → Developer settings → Fine-grained token 생성(대상: sync/sources.json의 저장소, 권한: Contents 읽기) →
   이 저장소 Settings → Secrets and variables → Actions → `SYNC_TOKEN`으로 등록.
3. **업무 저장소 연결**(저장소마다): 허브 루트에서 `python3 tools/connect_repo.py <업무 저장소 폴더>` 실행 후 그 저장소에서 커밋 · 푸시.
   - `.claude/settings.json`: 그 저장소를 여는 세션이 필요한 허브 플러그인을 자동 설치
   - `.github/workflows/notify-plugin-hub.yml`: 그 저장소 main에서 스킬이 바뀌면 허브에 즉시 동기화 요청
     (그 저장소 비밀값 `HUB_DISPATCH_TOKEN`: 이 허브에 대한 Contents 쓰기 권한 토큰. 없으면 매일 06:13 정기 동기화로만 반영)

## 자동으로 돌아가는 것
| 시점 | 작업 |
|---|---|
| main에 변경이 들어올 때 | 시험 3종 → 실패하면 표시 (스킬 점검) |
| 매일 06:13 · 업무 저장소 알림 · 수동 | 업무 저장소 main(master)에서 스킬 수집 → 시험 → main 반영 (스킬 동기화) |
| main 변경 · 동기화 완료 · 매일 06:43 | 분류 재계산 → 대시보드 · 자동 설치 설정 · 관리자 권고안 갱신 → 커밋 (대시보드 갱신) |

## 사용 순위 (실시간)
- 기록: 업무 저장소와 허브의 Stop 훅(.claude/hooks/kaa_usage.py)이 Claude가 답을 마칠 때마다 이번 세션 기록에서 이름만 뽑아 `.kaa-usage/<세션>.jsonl`에 더한다. 대상은 스킬 · 슬래시 명령 · 작업 도구(`python3`/`node tools/이름` → 작업도구:이름) · 연결 도구(mcp) · 에이전트. 프롬프트 · 명령 인자 · 파일 내용 · 사용자 정보는 남기지 않는다.
- 반영: 허브가 같은 세션에 열려 있으면 10분 안에 usage/usage.json에 합쳐 푸시 → 대시보드 갱신 워크플로가 바로 다시 만든다. 그 밖의 세션은 업무 저장소를 푸시하면 동기화(알림 · 매일 06:13)가 모은다.
- 대시보드 사용 순위 탭: 스킬 · 명령 / 작업 도구 / 연결 도구 / 에이전트로 나눠 누적 · 최근 7일 · 마지막 사용일 · 쓰인 저장소를 보여 준다.

## 버전 자동 올림
- `tools/auto_version.py`: 플러그인 내용 해시를 registry/versions.json에 기록하고, 내용이 바뀌었는데 버전이 그대로면 끝자리를 올린다(plugin.json · marketplace.json 함께). 대시보드 갱신 워크플로가 매번 실행한다. `--check`는 확인만.

## 사용중 · 필요 · 대기 · 불필요 분류
| 분류 | 업무 저장소에서 | 예 |
|---|---|---|
| 사용중 · 필요 | 켜짐 | 데이터 검증 · 엑셀 · 화면 디자인(frontend-design · design-skills · ui-ux-behaves · modern-web-guidance) |
| 대기 | 꺼짐, 필요한 업무가 오면 Claude가 plugin_auto.py find → use로 스킬 글을 읽어 씀(연결 도구가 필요하면 on) | 기획 구조 · 영상 참고 · 외부 조사 · 계약 참고 |
| 불필요 | 꺼짐 | 사내 미사용 도구 · 미국 법 기준 · 다른 업종 전용 |

켜고 끄는 방법: 업무 저장소 `.claude/settings.json`의 `"이름@synced": true/false`(2026.12.05 프로젝트 설정으로 꺼지는 것 확인). 조직 전체 설정은 관리자만 바꿀 수 있어 권고안도 함께 만든다.

1. 각 세션에서 저장소 훅이 **이름 · 시각 · 저장소 폴더 이름만** 기록한다(프롬프트 내용 · 사용자 정보 없음).
2. 위 "사용 순위"대로 자동 반영된다. 플러그인으로만 쓴 PC 기록은 `/kaa-report:usage-sync`로 합친다.
3. 규칙(registry/policy.json): 최근 60일 사용 → 사용중, 과거 사용 → 필요, 사용 기록 없음 → 지정값, 필요 지정 뒤 180일 미사용 → 재검토 표시, 카탈로그에 없던 플러그인이 쓰이면 자동 편입.
4. 결과 반영: 허브 플러그인은 자동 설치 설정의 켜기 · 끄기, 조직 카탈로그 플러그인은 `dashboard/org-plugin-recommendations.md` 권고안(관리자가 조직 설정에서 켜고 끔).

## 스킬 개발 절차
1. `plugins/<플러그인>/`에서 명령 · 스킬 · 스크립트를 고치거나 `skill-creator` · `plugin-dev` 스킬로 새로 만든다.
2. registry/skills.json에 관리 항목을 추가한다(담당 · 상태 · 사용처).
3. `bash tests/run_tests.sh && bash tests/test_sync.sh && bash tests/test_catalog.sh` 실패 0건.
4. plugin.json과 marketplace.json 버전을 함께 올린다. 버전이 같으면 설치된 곳에 업데이트가 전달되지 않는다.
5. 원본 규칙은 KAA_ClaudeCode CLAUDE.md이며 충돌하면 그쪽을 따른다.

## 보안
- 원천 엑셀 · CSV · pii_hash.json · .env는 .gitignore, 동기화 제외 규칙, 커밋 차단 훅으로 삼중 차단한다.
- 이 저장소에는 실적 숫자 · 회원사 정보 · 개인정보를 넣지 않는다. 토큰은 GitHub 비밀값으로만 관리한다.
