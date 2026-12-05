---
description: 꺼 둔 대기 스킬을 이 PC · 이 저장소에서만 켠다(예 /kaa-report:skill-on frontend-design)
argument-hint: <플러그인 이름>
---
1. 켤 플러그인: `$ARGUMENTS`. 비어 있으면 허브 dashboard/org-plugin-recommendations.md의 "평소 끄기 · 필요할 때 켜기" 표를 보여 주고 멈춘다.
2. 실행: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/skill_switch.py" on $ARGUMENTS`
   - .claude/settings.local.json에만 기록되므로 저장소 공용 설정 · 다른 팀원에게는 영향이 없다.
   - 켠 기록이 사용 기록에 남아, 허브 집계 뒤 자주 쓰이면 사용중으로 올라가 모든 업무 저장소에서 자동으로 켜진다.
3. 불필요로 분류된 플러그인을 켜려 하면 분류 이유를 먼저 알리고 진행한다(외부 전송 · 개인정보가 걸린 플러그인은 보안 유의사항을 함께 안내).
4. 결과(켜짐 여부, 세션을 다시 열어야 적용됨)를 한 줄로 알린다.
