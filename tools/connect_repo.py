#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
다른 저장소를 스킬 허브에 연결한다 (원본 저장소 체크아웃 폴더에서 실행할 것을 넣는 도구)

사용법
    python3 tools/connect_repo.py <대상 저장소 폴더> [--no-notify]

하는 일
  1. <대상>/.claude/settings.json 에 허브 마켓플레이스(kaa-tools)와 플러그인 켜기 · 끄기를 합친다.
     enabledPlugins 중 허브가 관리하는 항목(@kaa-tools · @synced)은 허브 분류값으로 덮어쓰고,
     그 밖의 설정은 지우지 않는다. 재분류 뒤 다시 실행하면 최신 분류가 반영된다.
     .claude/hooks/kaa_usage.py(사용 기록 훅)도 넣는다 → 답을 마칠 때마다 .kaa-usage/에 이름 · 시각만 기록.
     tools/plugin_auto.py와 SessionStart 훅(sweep)도 넣는다 → 쓸 때 켠 플러그인을 7일 미사용이면 다시 끈다.
  2. <대상>/.github/workflows/notify-plugin-hub.yml 을 넣는다(--no-notify 면 생략).
     → 그 저장소 main에서 스킬이 바뀌면 허브 동기화가 바로 돌도록 알린다.
커밋 · 푸시는 하지 않는다. 결과를 확인한 뒤 그 저장소 규칙대로 올린다.
"""
import json
import os
import shutil
import sys

HUB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(HUB, "templates", "source-repo")


def merge(dst: dict, src: dict) -> dict:
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            merge(dst[k], v)
        elif k not in dst:
            dst[k] = v
    return dst


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if not args or not os.path.isdir(args[0]):
        print(__doc__)
        return 2
    target = os.path.abspath(args[0])

    sp = os.path.join(target, ".claude", "settings.json")
    cur = {}
    if os.path.exists(sp):
        with open(sp, encoding="utf-8") as f:
            cur = json.load(f)
    with open(os.path.join(TPL, ".claude", "settings.json"), encoding="utf-8") as f:
        tpl = json.load(f)
    # 허브가 관리하는 켜기 · 끄기 값은 덮어쓴다(사용자가 직접 넣은 다른 항목은 유지)
    ep = cur.setdefault("enabledPlugins", {})
    for k, v in tpl.get("enabledPlugins", {}).items():
        ep[k] = v
    # 허브 사용 기록 훅은 교체(같은 훅이 두 번 들어가지 않게), 다른 훅은 유지
    hooks = cur.setdefault("hooks", {})
    for ev, groups in tpl.get("hooks", {}).items():
        keep = [g for g in hooks.get(ev, []) if "kaa_usage.py" not in json.dumps(g) and "plugin_auto.py" not in json.dumps(g)]
        hooks[ev] = keep + groups
    merged = merge(cur, tpl)
    hd = os.path.join(target, ".claude", "hooks")
    os.makedirs(hd, exist_ok=True)
    shutil.copy2(os.path.join(TPL, ".claude", "hooks", "kaa_usage.py"), hd)
    # 플러그인 자동 켜기 · 끄기 도구(2026.12.21): 쓸 때만 켜고 7일 미사용이면 다시 끔
    os.makedirs(os.path.join(target, "tools"), exist_ok=True)
    shutil.copy2(os.path.join(TPL, "tools", "plugin_auto.py"), os.path.join(target, "tools"))
    os.makedirs(os.path.dirname(sp), exist_ok=True)
    with open(sp, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
        f.write("\n")
    on = sum(1 for v in merged.get("enabledPlugins", {}).values() if v)
    print(f"설정 합침: {sp} (켜기 {on}개 · 끄기 {len(merged.get('enabledPlugins', {})) - on}개)")

    if "--no-notify" not in argv:
        wd = os.path.join(target, ".github", "workflows")
        os.makedirs(wd, exist_ok=True)
        shutil.copy2(os.path.join(TPL, ".github", "workflows", "notify-plugin-hub.yml"), wd)
        print(f"알림 워크플로 추가: {os.path.join(wd, 'notify-plugin-hub.yml')}")
    print("커밋 · 푸시는 하지 않았습니다. 확인 뒤 그 저장소 규칙대로 올리십시오.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
