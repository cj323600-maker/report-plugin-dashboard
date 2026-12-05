#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
대기 스킬 켜기 · 끄기 (이 PC · 이 저장소에서만)

사용법
    python3 skill_switch.py on  <플러그인 이름>   # 예: on frontend-design
    python3 skill_switch.py off <플러그인 이름>
    python3 skill_switch.py status <플러그인 이름>

하는 일
  - `claude plugin enable|disable <이름>@synced --scope local` 을 실행한다.
    → .claude/settings.local.json 에만 기록되므로 저장소(팀 전체) 설정은 바뀌지 않는다.
  - 켤 때는 사용 기록(~/.claude/kaa-usage/usage.jsonl)에 '<이름>:skill-on' 한 줄을 남긴다.
    허브 집계(/kaa-report:usage-sync)에서 이 기록이 쌓이면 그 플러그인이 사용중으로 올라가
    모든 업무 저장소에서 자동으로 켜진다.
  - 기록에는 시각 · 플러그인 이름 · 저장소 폴더 이름만 남긴다(프롬프트 · 사용자 정보 없음).
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

KST = dt.timezone(dt.timedelta(hours=9))
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,80}$")


def log(name):
    p = os.environ.get("KAA_USAGE_LOG", os.path.expanduser("~/.claude/kaa-usage/usage.jsonl"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    rec = {"ts": dt.datetime.now(KST).strftime("%Y-%m-%dT%H:%M:%S%z"),
           "skill": f"{name}:skill-on", "repo": os.path.basename(os.getcwd())}
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def main(argv):
    if len(argv) != 2 or argv[0] not in ("on", "off", "status") or not NAME.match(argv[1]):
        print(__doc__)
        return 2
    act, name = argv
    pid = name if "@" in name else f"{name}@synced"
    if act == "status":
        out = subprocess.run(["claude", "plugin", "list", "--json"], capture_output=True, text=True)
        data = json.loads(out.stdout or "[]")
        data = data if isinstance(data, list) else data.get("plugins", [])
        hit = [p for p in data if p.get("id") == pid]
        print(f"{pid}: {'켜짐' if hit and hit[0].get('enabled') else ('꺼짐' if hit else '설치 안 됨')}")
        return 0
    cmd = ["claude", "plugin", "enable" if act == "on" else "disable", pid, "--scope", "local"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print((r.stdout or r.stderr).strip())
    if r.returncode != 0:
        return r.returncode
    if act == "on":
        log(pid.split("@")[0])
    print("적용: 세션을 다시 열면 그 플러그인의 스킬 · 명령이 목록에 나타납니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
