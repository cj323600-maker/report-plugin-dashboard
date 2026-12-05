#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
스킬 관리 대시보드 생성기

허브의 plugins/ 전체를 훑어 스킬 · 명령 · 훅 · 스크립트 목록을 만들고,
관리대장(registry/skills.json)의 담당 · 상태 · 사용처 · 점검일을 합쳐
dashboard/catalog.json 과 dashboard/index.html(데이터 내장, 파일만 열어도 보임)을 만든다.

사용법
    python3 tools/build_catalog.py [--tests 결과.txt ...] [--check]
      --tests  : run_tests.sh · test_sync.sh 출력 파일. '통과/실패' 줄 수를 대시보드에 표시
      --check  : 생성 결과가 저장된 파일과 다르면 종료 코드 1 (CI에서 갱신 누락 확인용)

외부 라이브러리 없이 표준 라이브러리만 사용한다.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classify  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = dt.timezone(dt.timedelta(hours=9))


def load(p, default=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def frontmatter(path):
    """마크다운 머리말(--- ... ---)에서 name · description · version을 읽는다."""
    with open(path, encoding="utf-8", errors="replace") as f:
        txt = f.read()
    m = re.match(r"^---\s*\n(.*?)\n---", txt, re.S)
    meta = {}
    if m:
        for line in m.group(1).splitlines():
            k, sep, v = line.partition(":")
            if sep:
                meta[k.strip()] = v.strip().strip("'\"")
    return meta


def git_last(path):
    """그 경로의 마지막 커밋 날짜(YYYY.MM.DD)와 요약. 커밋 전이면 빈 값."""
    r = subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%cs|%s", "--", path],
                       capture_output=True, text=True)
    out = r.stdout.strip()
    if not out:
        return "", ""
    d, _, s = out.partition("|")
    return d.replace("-", "."), s


def git_history(n=15):
    r = subprocess.run(["git", "-C", ROOT, "log", f"-{n}", "--format=%cs|%h|%an|%s"],
                       capture_output=True, text=True)
    rows = []
    for line in r.stdout.splitlines():
        d, h, a, s = (line.split("|", 3) + ["", "", "", ""])[:4]
        rows.append({"date": d.replace("-", "."), "hash": h, "author": a, "subject": s})
    return rows


def first_line(md_path):
    """머리말 description이 없을 때 본문 첫 문장을 설명으로 쓴다."""
    with open(md_path, encoding="utf-8", errors="replace") as f:
        body = re.sub(r"^---.*?---\s*", "", f.read(), flags=re.S)
    for line in body.splitlines():
        line = line.strip("#-*> ").strip()
        if line:
            return line[:120]
    return ""


def scan():
    market = load(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), {"plugins": []})
    reg = load(os.path.join(ROOT, "registry", "skills.json"), {"items": {}})
    cycle = int(reg.get("review_cycle_days", 90))
    today = dt.datetime.now(KST).date()
    items, plugins = [], []

    for entry in market.get("plugins", []):
        name = entry["name"]
        pdir = os.path.normpath(os.path.join(ROOT, entry["source"]))
        pj = load(os.path.join(pdir, ".claude-plugin", "plugin.json"), {})
        sync = load(os.path.join(pdir, ".sync-meta.json"), {}) or {}
        rel_p = os.path.relpath(pdir, ROOT)
        plugins.append({
            "name": name, "version": pj.get("version", entry.get("version", "")),
            "description": pj.get("description", entry.get("description", "")),
            "source": sync.get("source", "허브 직접 관리"), "source_commit": sync.get("commit", ""),
            "updated": git_last(rel_p)[0],
        })

        found = []
        cdir = os.path.join(pdir, "commands")
        if os.path.isdir(cdir):
            for fn in sorted(os.listdir(cdir)):
                if fn.endswith(".md"):
                    p = os.path.join(cdir, fn)
                    fm = frontmatter(p)
                    found.append(("command", fn[:-3], fm.get("description") or first_line(p), p, f"/{name}:{fn[:-3]}"))
        sdir = os.path.join(pdir, "skills")
        if os.path.isdir(sdir):
            for d in sorted(os.listdir(sdir)):
                p = os.path.join(sdir, d, "SKILL.md")
                if os.path.isfile(p):
                    fm = frontmatter(p)
                    found.append(("skill", fm.get("name", d), fm.get("description", ""), p, f"{name}:{fm.get('name', d)}"))
        hj = load(os.path.join(pdir, "hooks", "hooks.json"), None)
        if hj:
            for fn in sorted(os.listdir(os.path.join(pdir, "hooks"))):
                if fn.endswith(".py"):
                    p = os.path.join(pdir, "hooks", fn)
                    found.append(("hook", fn[:-3], hj.get("description", ""), p, "자동 실행"))
        scdir = os.path.join(pdir, "scripts")
        if os.path.isdir(scdir):
            for fn in sorted(os.listdir(scdir)):
                if fn.endswith(".py"):
                    p = os.path.join(scdir, fn)
                    with open(p, encoding="utf-8", errors="replace") as f:
                        doc = re.search(r'"""\s*\n?(.*?)\n', f.read(), re.S)
                    found.append(("script", fn[:-3], doc.group(1).strip() if doc else "", p, f"scripts/{fn}"))

        for kind, iname, desc, path, invoke in found:
            key = f"{name}/{kind}/{iname}"
            r = reg.get("items", {}).get(key, {})
            last_review = r.get("last_review", "")
            due, overdue = "", False
            if last_review:
                lr = dt.date(*map(int, last_review.split(".")))
                due_d = lr + dt.timedelta(days=cycle)
                due, overdue = due_d.strftime("%Y.%m.%d"), due_d < today
            updated, subject = git_last(os.path.relpath(path, ROOT))
            items.append({
                "key": key, "plugin": name, "kind": kind, "name": iname, "invoke": invoke,
                "description": desc, "version": pj.get("version", ""),
                "owner": r.get("owner", "미지정"), "status": r.get("status", "미등록"),
                "used_by": r.get("used_by", []), "last_review": last_review, "next_review": due,
                "overdue": overdue, "memo": r.get("memo", ""),
                "updated": updated, "last_change": subject,
                "path": os.path.relpath(path, ROOT),
            })
    unregistered = [k for k in reg.get("items", {}) if k not in {i["key"] for i in items}]
    return items, plugins, unregistered


def parse_tests(paths):
    passed = failed = 0
    for p in paths:
        with open(p, encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.startswith("통과"):
                    passed += 1
                elif line.startswith("실패  "):
                    failed += 1
    return {"passed": passed, "failed": failed} if paths else None


def main(argv):
    tests = []
    if "--tests" in argv:
        i = argv.index("--tests") + 1
        while i < len(argv) and not argv[i].startswith("--"):
            tests.append(argv[i]); i += 1
    items, plugins, orphan = scan()
    sources = load(os.path.join(ROOT, "sync", "sources.json"), {"sources": []})["sources"]
    classes, top_skills = classify.classify([p["name"] for p in plugins])
    # 허브 항목별 사용 횟수
    usage = load(os.path.join(ROOT, "usage", "usage.json"), {"skills": {}})["skills"]
    for it in items:
        key = it["invoke"].lstrip("/") if it["kind"] in ("command", "skill") else ""
        u = usage.get(key, {})
        it["uses"], it["last_used"] = u.get("count", 0), u.get("last_used", "")
    data = {
        "classes": classes, "top_skills": top_skills,
        "usage_updated": classify.load("usage/usage.json", {}).get("updated", ""),
        "generated": dt.datetime.now(KST).strftime("%Y.%m.%d %H:%M"),
        "repo": "cj323600-maker/report-plugin-dashboard",
        "items": items, "plugins": plugins, "sources": sources,
        "history": git_history(), "tests": parse_tests(tests),
        "registry_orphans": orphan,
    }
    out_dir = os.path.join(ROOT, "dashboard")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "template.html"), encoding="utf-8") as f:
        tpl = f.read()
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = tpl.replace("/*__CATALOG__*/null", payload)

    targets = {os.path.join(out_dir, "catalog.json"): json.dumps(data, ensure_ascii=False, indent=2) + "\n",
               os.path.join(out_dir, "index.html"): html}
    if "--check" in argv:
        # 생성 시각 · 이력은 매번 달라지므로 항목 목록만 비교한다
        old = load(os.path.join(out_dir, "catalog.json"), {}) or {}
        same = old.get("items") == data["items"] and old.get("plugins") == data["plugins"]
        print("대시보드 최신" if same else "대시보드 갱신 필요: python3 tools/build_catalog.py")
        return 0 if same else 1
    classify.write_outputs(classes)
    for p, txt in targets.items():
        with open(p, "w", encoding="utf-8") as f:
            f.write(txt)
    st = {}
    for i in items:
        st[i["status"]] = st.get(i["status"], 0) + 1
    cc = {c: sum(r["class"] == c for r in classes) for c in classify.CLASSES}
    print(f"분류 {cc}")
    print(f"항목 {len(items)}개 · 플러그인 {len(plugins)}개 · 상태 {st} · 점검 지연 {sum(i['overdue'] for i in items)}개")
    if orphan:
        print(f"관리대장에만 있고 실제로 없는 항목 {len(orphan)}개: {', '.join(orphan)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
