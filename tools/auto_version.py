#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
허브 플러그인 버전 자동 올림 (대시보드 갱신 워크플로 · 커밋 전에 실행)

사용법
    python3 tools/auto_version.py [--check]

규칙
  - plugins/<이름>/ 아래 파일 내용(plugin.json의 version 줄 제외)의 해시를 registry/versions.json에 기록해 둔다.
  - 해시가 바뀌었는데 버전은 그대로면 끝자리(patch)를 1 올리고 plugin.json · marketplace.json을 함께 고친다.
  - 사람이 이미 버전을 올렸으면(기록보다 높음) 그 버전을 그대로 기록만 한다.
  - 버전이 같으면 설치된 곳에 업데이트가 전달되지 않으므로, 내용이 바뀌면 반드시 버전이 바뀌게 하는 장치다.
  --check : 고치지 않고, 올려야 할 플러그인이 있으면 종료 코드 1.
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "registry", "versions.json")
MARKET = os.path.join(ROOT, ".claude-plugin", "marketplace.json")


def vt(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3]) + (0,) * (3 - len(re.findall(r"\d+", v)[:3]))


def content_hash(pdir):
    h = hashlib.sha256()
    for dp, dns, fns in os.walk(pdir):
        dns[:] = sorted(d for d in dns if d != "__pycache__")
        for fn in sorted(fns):
            if fn in (".sync-meta.json",) or fn.endswith(".pyc"):
                continue
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, pdir)
            data = open(full, "rb").read()
            if rel == os.path.join(".claude-plugin", "plugin.json"):
                data = re.sub(rb'"version"\s*:\s*"[^"]*"', b'"version": ""', data)
            h.update(rel.encode() + b"\0" + data + b"\0")
    return h.hexdigest()[:16]


def main(argv):
    check = "--check" in argv
    reg = json.load(open(REG, encoding="utf-8")) if os.path.exists(REG) else {"_설명": "플러그인 내용 해시와 버전(자동 기록)", "plugins": {}}
    market = json.load(open(MARKET, encoding="utf-8"))
    need, changed = [], False
    for e in market.get("plugins", []):
        src = e.get("source")
        if not isinstance(src, str) or not src.startswith("./"):
            continue
        pdir = os.path.join(ROOT, src[2:])
        pj = os.path.join(pdir, ".claude-plugin", "plugin.json")
        if not os.path.exists(pj):
            continue
        meta = json.load(open(pj, encoding="utf-8"))
        name, ver, hsh = meta["name"], meta.get("version", "0.0.0"), content_hash(pdir)
        rec = reg["plugins"].get(name)
        if rec is None or vt(ver) > vt(rec["version"]):
            reg["plugins"][name] = {"version": ver, "hash": hsh}
            changed = True
        elif rec["hash"] != hsh:
            a, b, c = vt(rec["version"])
            new = f"{a}.{b}.{c + 1}"
            need.append((name, ver, new))
            if not check:
                s = open(pj, encoding="utf-8").read()
                open(pj, "w", encoding="utf-8").write(re.sub(r'("version"\s*:\s*")[^"]*(")', rf"\g<1>{new}\2", s, count=1))
                e["version"] = new
                reg["plugins"][name] = {"version": new, "hash": hsh}
                changed = True
        if e.get("version") != reg["plugins"][name]["version"] and not check:
            e["version"] = reg["plugins"][name]["version"]
            changed = True
    for n, o, v in need:
        print(f"{n}: 내용 변경 → 버전 {o} → {v}" + (" (확인만)" if check else ""))
    if changed and not check:
        with open(MARKET, "w", encoding="utf-8") as f:
            json.dump(market, f, ensure_ascii=False, indent=2); f.write("\n")
        with open(REG, "w", encoding="utf-8") as f:
            json.dump(reg, f, ensure_ascii=False, indent=2); f.write("\n")
    if not need:
        print("버전 그대로(내용 변경 없음 또는 이미 올림)")
    return 1 if check and need else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
