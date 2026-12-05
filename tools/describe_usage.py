#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
사용 순위 '쓰임' 설명 자동 채우기 → registry/usage_desc.json

사용법
    python3 tools/describe_usage.py [저장소 폴더 …]   (생략하면 허브 옆 체크아웃: kaa_claudecode · the-other-dashboard 등)

- usage/usage.json에 있는데 설명이 없는 이름만 채운다. 사람이 쓴 설명(자동 표시 없음)은 덮어쓰지 않는다.
- 작업도구:이름 → 저장소에서 이름.py/.js를 찾아 첫 설명 줄(독스트링 · 맨 위 주석)에서 괄호 · 날짜 지시문을 뺀 한 줄.
- 스킬 · 명령(플러그인:이름) → 허브 plugins/ 아래 commands/이름.md · skills/이름/SKILL.md의 description.
- 그래도 못 찾으면 비워 두고 목록으로 알린다(사람이 채운다).
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "registry", "usage_desc.json")


def git_files(repo):
    try:
        out = subprocess.run(["git", "-C", repo, "-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", "HEAD"],
                             capture_output=True, text=True, timeout=30).stdout
        return [p for p in out.split("\n") if p]
    except Exception:
        return []


def read(repo, rel):
    full = os.path.join(repo, rel)
    if os.path.isfile(full):
        return open(full, encoding="utf-8", errors="replace").read(4000)
    r = subprocess.run(["git", "-C", repo, "show", f"HEAD:{rel}"], capture_output=True, text=True, timeout=30)
    return r.stdout[:4000]


def first_line(src):
    m = re.search(r'^[ \t]*(?:"""|\'\'\')\s*(.+)', src, re.M)
    line = m.group(1) if m else ""
    if not line:
        for l in src.split("\n")[:15]:
            l = l.strip()
            if l.startswith(("//", "/*", "#")) and not l.startswith("#!") and "coding" not in l:
                line = l.lstrip("/*# ").strip()
                if line:
                    break
    line = re.sub(r"\(\d{4}-\d{2}-\d{2}[^)]*\)", "", line)       # (2026-12-05 사용자 지시 …) 제거
    line = re.split(r"(?<=[다음함])\.\s|\.\s", line)[0]
    line = line.replace('"""', "").strip(" .:")
    return (line[:60] + "…") if len(line) > 61 else line


def main(argv):
    repos = argv or [os.path.join(os.path.dirname(ROOT), n) for n in
                     ("kaa_claudecode", "KAA_ClaudeCode", "the-other-dashboard", "daily-dashboard")] + [ROOT]
    repos = [r for r in repos if os.path.isdir(os.path.join(r, ".git"))]
    reg = json.load(open(REG, encoding="utf-8"))
    items = reg.setdefault("items", {})
    usage = json.load(open(os.path.join(ROOT, "usage", "usage.json"), encoding="utf-8")).get("skills", {})
    idx = {}
    for repo in repos:
        for rel in git_files(repo):
            m = re.match(r"(?:.*/)?([^/]+)\.(py|js)$", rel)
            if m and "백업" not in rel:
                idx.setdefault(m.group(1), (repo, rel))
    added, missing = [], []
    for name in usage:
        if name in items and items[name].get("desc"):
            continue
        desc = ""
        if name.startswith("작업도구:") and name.split(":", 1)[1] in idx:
            desc = first_line(read(*idx[name.split(":", 1)[1]]))
        elif ":" in name and not name.startswith(("mcp:", "agent:")):
            plug, sk = name.split(":", 1)
            for rel in (f"plugins/{plug}/commands/{sk}.md", f"plugins/{plug}/skills/{sk}/SKILL.md"):
                p = os.path.join(ROOT, rel)
                if os.path.exists(p):
                    m = re.search(r"^description:\s*(.+)$", open(p, encoding="utf-8").read(), re.M)
                    desc = m.group(1).strip().strip("'\"")[:60] if m else ""
                    break
        if desc:
            items[name] = {"desc": desc, "자동": True}
            added.append(name)
        else:
            missing.append(name)
    reg["items"] = dict(sorted(items.items()))
    with open(REG, "w", encoding="utf-8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"설명 자동 추가 {len(added)}개" + (f" · 설명 없음 {len(missing)}개: {', '.join(missing)}" if missing else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
