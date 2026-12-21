#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
플러그인 자동 켜기 · 끄기 (2026-12-21 사용자 지시: "안 쓰는 플러그인은 끄고, 쓰면 켜고, 안 쓰면 다시 끄기")

기본 상태: .claude/settings.json 에서 실제로 쓰는 플러그인만 켜 둔다(kaa-report · context-handoff · human-in-the-loop).
나머지는 꺼 두고, 일이 생기면 아래 두 방법 중 하나로 쓴다.

  1) 바로 쓰기(권장, 세션을 다시 열 필요 없음): 스킬 파일만 읽어 따른다.
       python3 tools/plugin_auto.py find <낱말>      # 꺼진 플러그인까지 스킬 설명 검색 → SKILL.md 경로
       python3 tools/plugin_auto.py use <플러그인>   # 사용 기록(.kaa-usage)과 마지막 사용일 남김
  2) 켜기(연결 도구 · 명령 · 훅이 필요한 플러그인, 예: playwright · pdf-viewer): 세션을 다시 열면 적용.
       python3 tools/plugin_auto.py on <플러그인>    # .claude/settings.local.json 에만 켬(공용 설정 불변)
       python3 tools/plugin_auto.py off <플러그인>

자동 끄기:
       python3 tools/plugin_auto.py sweep [--days 7]
  on 으로 켠 플러그인 가운데 마지막 사용(use · on 기록, .kaa-usage 기록)이 N일보다 오래된 것을 다시 끈다.
  .claude/settings.json 의 SessionStart 훅이 세션을 열 때마다 조용히 실행한다.
  status : 켠 플러그인과 마지막 사용일 표시.

기록: .claude/plugin_auto.json(켠 날 · 마지막 사용일, 이름과 날짜만). 프롬프트 · 파일 내용은 남기지 않는다.
"""
import datetime as dt
import glob
import json
import os
import re
import subprocess
import signal
import sys
signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # head 등으로 잘라 볼 때 오류 없이 끝냄

KST = dt.timezone(dt.timedelta(hours=9))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, ".claude", "plugin_auto.json")
USAGE = os.path.join(ROOT, ".kaa-usage")
SYNCED = os.path.expanduser("~/.claude/plugins/synced")
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,80}$")


def now():
    return dt.datetime.now(KST)


def load():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {}


def save(s):
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


def log_usage(name, kind):
    # 허브 사용 순위에 들어가도록 kaa_usage.py 와 같은 형식으로 남긴다(이름 · 시각만)
    os.makedirs(USAGE, exist_ok=True)
    t = now()
    rec = {"ts": t.strftime("%Y-%m-%dT%H:%M:%S%z"), "skill": f"{name}:{kind}",
           "id": f"auto:{name}:{t.strftime('%Y%m%d%H%M%S')}", "repo": os.path.basename(ROOT)}
    with open(os.path.join(USAGE, "plugin_auto.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def plugin_dirs():
    """synced 폴더의 플러그인 → {이름: 폴더}."""
    out = {}
    for pj in glob.glob(os.path.join(SYNCED, "*", "*", ".claude-plugin", "plugin.json")):
        try:
            nm = json.load(open(pj, encoding="utf-8")).get("name")
        except Exception:
            continue
        if nm and nm not in out:
            out[nm] = os.path.dirname(os.path.dirname(pj))
    return out


def desc(md):
    try:
        head = open(md, encoding="utf-8").read(3000)
    except Exception:
        return ""
    m = re.search(r"^description:\s*(.+)$", head, re.M)
    return (m.group(1).strip().strip('"') if m else "")[:160]


def enabled_map():
    p = os.path.join(ROOT, ".claude", "settings.json")
    e = json.load(open(p, encoding="utf-8")).get("enabledPlugins", {})
    lp = os.path.join(ROOT, ".claude", "settings.local.json")
    if os.path.exists(lp):
        e.update(json.load(open(lp, encoding="utf-8")).get("enabledPlugins", {}))
    return e


def last_used(name, st):
    """기록에서 그 플러그인의 마지막 사용 시각."""
    cands = [st.get(name, {}).get(k) for k in ("on", "used")]
    pat = (f"{name}:", f"mcp:plugin_{name}_")
    for f in glob.glob(os.path.join(USAGE, "*.jsonl")):
        for line in open(f, encoding="utf-8"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if str(r.get("skill", "")).startswith(pat) and not str(r.get("skill")).endswith(":skill-off"):
                cands.append(r.get("ts"))
    ds = []
    for c in cands:
        try:
            ds.append(dt.datetime.strptime(c, "%Y-%m-%dT%H:%M:%S%z"))
        except Exception:
            pass
    return max(ds) if ds else None


def switch(act, name):
    pid = name if "@" in name else f"{name}@synced"
    r = subprocess.run(["claude", "plugin", "enable" if act == "on" else "disable", pid, "--scope", "local"],
                       capture_output=True, text=True, cwd=ROOT)
    return r.returncode, (r.stdout or r.stderr).strip()


def cmd_find(words):
    words = [w.lower() for w in words]
    en = enabled_map()
    hits = 0
    for nm, d in sorted(plugin_dirs().items()):
        for md in sorted(glob.glob(os.path.join(d, "skills", "*", "SKILL.md"))):
            s = desc(md)
            txt = (nm + " " + os.path.basename(os.path.dirname(md)) + " " + s).lower()
            if all(w in txt for w in words):
                on = "켜짐" if en.get(f"{nm}@synced") else "꺼짐"
                print(f"[{on}] {nm} / {os.path.basename(os.path.dirname(md))}\n    {s}\n    {md}")
                hits += 1
    if not hits:
        print("맞는 스킬 없음")
    return 0


def main(a):
    if not a:
        print(__doc__)
        return 2
    act, rest = a[0], a[1:]
    st = load()
    if act == "find" and rest:
        return cmd_find(rest)
    if act in ("use", "on", "off") and len(rest) == 1 and NAME.match(rest[0]):
        name = rest[0].split("@")[0]
        t = now().strftime("%Y-%m-%dT%H:%M:%S%z")
        if act == "use":
            st.setdefault(name, {})["used"] = t
            log_usage(name, "직접사용")
            save(st)
            print(f"{name}: 사용 기록 남김")
            return 0
        rc, msg = switch(act, name)
        print(msg)
        if rc:
            return rc
        if act == "on":
            st.setdefault(name, {}).update(on=t)
            log_usage(name, "skill-on")
            print("적용: 세션을 다시 열면 켜집니다. 쓰지 않으면 7일 뒤 자동으로 꺼집니다.")
        else:
            st.pop(name, None)
        save(st)
        return 0
    if act == "sweep":
        days = int(rest[rest.index("--days") + 1]) if "--days" in rest else 7
        cut = now() - dt.timedelta(days=days)
        off = []
        for name in list(st):
            if "on" not in st[name]:
                continue
            lu = last_used(name, st)
            if lu is None or lu < cut:
                rc, _ = switch("off", name)
                if rc == 0:
                    off.append(name)
                    st.pop(name)
        if off:
            save(st)
            print("쓰지 않아 다시 끈 플러그인: " + ", ".join(off))
        return 0
    if act == "status":
        if not st:
            print("자동으로 켠 플러그인 없음")
        for name in sorted(st):
            lu = last_used(name, st)
            print(f"{name}: {'켜 둠' if 'on' in st[name] else '바로 쓰기만'} · 마지막 사용 {lu:%Y.%m.%d}" if lu else name)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
