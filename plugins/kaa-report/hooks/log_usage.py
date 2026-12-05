#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
스킬 사용 기록 훅 (UserPromptSubmit · PostToolUse[Skill])

목적
- 어떤 스킬 · 명령이 실제로 쓰이는지 모아, 허브가 '사용중 · 필요 · 불필요'를 자동으로 다시 나누게 한다.

기록하는 것 (개인정보 · 업무 내용 없음)
- 시각(한국), 스킬 이름(예: kaa-report:daily, anthropic-skills:xlsx), 저장소 폴더 이름
- 프롬프트 본문 · 파일 내용 · 사용자 이름은 기록하지 않는다.

기록 위치
- ~/.claude/kaa-usage/usage.jsonl (환경 변수 KAA_USAGE_LOG로 바꿀 수 있음)
- 허브 반영: /kaa-report:usage-sync 명령이 집계해 허브 usage/usage.json에 합친다.

이 훅은 어떤 경우에도 작업을 막지 않는다(항상 종료 코드 0).
"""
import datetime as dt
import json
import os
import re
import sys

KST = dt.timezone(dt.timedelta(hours=9))
LOG = os.environ.get("KAA_USAGE_LOG") or os.path.expanduser("~/.claude/kaa-usage/usage.jsonl")
SLASH = re.compile(r"^\s*/([A-Za-z0-9_.-]+:[A-Za-z0-9_.:-]+)")


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    skill = None
    event = data.get("hook_event_name", "")
    if event == "UserPromptSubmit":
        m = SLASH.match(data.get("prompt") or "")
        skill = m.group(1) if m else None          # 슬래시 명령 이름만 취한다
    elif data.get("tool_name") == "Skill":
        skill = (data.get("tool_input") or {}).get("skill")
    if not skill or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,120}", skill):
        return 0
    repo = os.path.basename(os.path.normpath(data.get("cwd") or os.getcwd()))
    rec = {"ts": dt.datetime.now(KST).strftime("%Y-%m-%dT%H:%M:%S+09:00"), "skill": skill, "repo": repo}
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
