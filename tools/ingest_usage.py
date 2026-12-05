#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
스킬 사용 기록 집계 → usage/usage.json

사용법
    python3 tools/ingest_usage.py <usage.jsonl> [...]

- 각 줄 {"ts","skill","repo"}를 스킬별 사용 횟수 · 처음 · 마지막 사용일 · 월별 횟수 · 저장소별 횟수로 합친다.
- 같은 기록(기록 번호 id, 없으면 시각 + 스킬 + 저장소)을 다시 넣어도 두 번 세지 않는다(seen 해시 목록).
- 시각은 한국 시각으로 바꿔 날짜 · 월을 센다.
- 사람을 식별하는 값은 저장하지 않는다.
"""
import datetime as dt
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "usage", "usage.json")
KST = dt.timezone(dt.timedelta(hours=9))


def to_kst(ts):
    """UTC(Z) · 다른 시간대 시각을 한국 시각으로. 형식이 다르면 그대로."""
    try:
        return dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(KST).strftime("%Y-%m-%dT%H:%M:%S%z")
    except Exception:
        return ts


def repo_names():
    """저장소 폴더 이름(소문자 클론 등)을 sync/sources.json의 공식 이름으로 맞춘다."""
    m = {}
    try:
        with open(os.path.join(ROOT, "sync", "sources.json"), encoding="utf-8") as f:
            for src in json.load(f).get("sources", []):
                n = src["repo"].split("/")[-1]
                m[n.lower()] = n
    except Exception:
        pass
    m.setdefault("report-plugin-dashboard", "report-plugin-dashboard")
    return m


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    data = {"skills": {}, "seen": []}
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            data.update(json.load(f))
    seen = set(data.get("seen", []))
    names = repo_names()
    added = 0
    for path in argv:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    ts, skill, repo = to_kst(r["ts"]), r["skill"], r.get("repo", "")
                    repo = names.get(repo.lower(), repo)
                except Exception:
                    continue
                key = f"id|{r['id']}|{skill}" if r.get("id") else f"{r['ts']}|{skill}|{repo}"
                h = hashlib.sha1(key.encode()).hexdigest()[:12]
                if h in seen:
                    continue
                seen.add(h)
                day, month = ts[:10].replace("-", "."), ts[:7]
                s = data["skills"].setdefault(skill, {"count": 0, "first_used": day, "last_used": day, "monthly": {}, "repos": {}})
                s["count"] += 1
                s["first_used"] = min(s["first_used"], day)
                s["last_used"] = max(s["last_used"], day)
                s["monthly"][month] = s["monthly"].get(month, 0) + 1
                s.setdefault("daily", {})[day] = s.get("daily", {}).get(day, 0) + 1
                if repo:
                    s["repos"][repo] = s["repos"].get(repo, 0) + 1
                added += 1
    data["seen"] = sorted(seen)
    if added:
        data["updated"] = dt.datetime.now(KST).strftime("%Y.%m.%d %H:%M")
    data["skills"] = dict(sorted(data["skills"].items()))
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"새 기록 {added}건 반영 · 스킬 {len(data['skills'])}개")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
