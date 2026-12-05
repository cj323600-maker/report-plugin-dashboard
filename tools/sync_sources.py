#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
원본 저장소 → 스킬 허브 동기화

각 원본 저장소의 기본 브랜치(main · master) 최신본을 받아, 그 안의 스킬을 이 허브로 모은다.

가져오는 대상
  1. 플러그인: `.claude-plugin/plugin.json`이 있는 폴더 → plugins/<플러그인 이름>/
     - 허브에 같은 플러그인이 있으면 원본 버전이 더 높을 때만 교체한다.
       (허브에서 먼저 개선한 판을 원본의 옛 판이 덮어쓰지 않게 하기 위함)
  2. 낱개 스킬 · 명령: `.claude/skills/<이름>/` · `.claude/commands/*.md`
     → plugins/<저장소 이름>-skills/ 플러그인으로 묶는다. 내용이 바뀌면 패치 버전을 올린다.

보안
  - 엑셀 · CSV · pii_hash.json · .env 같은 파일은 복사하지 않는다(sources.json exclude_globs).
  - 큰 파일(max_file_kb 초과)은 복사하지 않는다.
  - 접근 토큰은 환경 변수 SYNC_TOKEN으로만 받고 출력하지 않는다.

사용법
  python3 tools/sync_sources.py                      # sources.json 전체, GitHub에서 받기
  python3 tools/sync_sources.py --local owner/repo=/경로 ...   # 시험용: 로컬 폴더를 원본으로 사용
  python3 tools/sync_sources.py --dry-run            # 바꿀 내용만 보고

종료 코드: 0(성공, 변경 유무와 무관), 1(설정 오류)
GitHub Actions에서는 GITHUB_OUTPUT에 changed=true/false, GITHUB_STEP_SUMMARY에 결과 표를 쓴다.
"""
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKET = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
CONFIG = os.path.join(ROOT, "sync", "sources.json")
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}


# ---------- 공통 도구 ----------
USAGE = os.path.join(ROOT, "usage", "usage.json")


def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save_json(p, data):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def ver_tuple(v: str):
    nums = [int(x) for x in re.findall(r"\d+", v or "0")[:3]]
    return tuple(nums + [0] * (3 - len(nums)))


def bump_patch(v: str) -> str:
    a, b, c = ver_tuple(v)
    return f"{a}.{b}.{c + 1}"


def slug(repo: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", repo.split("/")[-1].lower()).strip("-")


def excluded(rel: str, cfg) -> bool:
    name = os.path.basename(rel)
    return any(fnmatch.fnmatch(rel, g) or fnmatch.fnmatch(name, g) for g in cfg.get("exclude_globs", []))


def copy_tree(src, dst, cfg, report):
    """제외 규칙을 지키며 폴더를 통째로 복사한다(대상은 먼저 비운다)."""
    if os.path.exists(dst):
        shutil.rmtree(dst)
    limit = cfg.get("max_file_kb", 1024) * 1024
    for base, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            sp = os.path.join(base, fn)
            rel = os.path.relpath(sp, src)
            if excluded(rel, cfg):
                report["skipped"].append(f"{rel} (제외 규칙)")
                continue
            if os.path.getsize(sp) > limit:
                report["skipped"].append(f"{rel} (크기 초과)")
                continue
            dp = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(dp), exist_ok=True)
            shutil.copy2(sp, dp)


def tree_hash(path) -> str:
    h = hashlib.sha256()
    for base, dirs, files in sorted(os.walk(path)):
        dirs.sort()
        for fn in sorted(files):
            if fn == ".sync-meta.json":
                continue
            p = os.path.join(base, fn)
            h.update(os.path.relpath(p, path).encode())
            with open(p, "rb") as f:
                h.update(f.read())
    return h.hexdigest()[:16]


# ---------- 원본 받기 ----------
def fetch(repo, ref, workdir):
    token = os.environ.get("SYNC_TOKEN", "")
    url = (f"https://x-access-token:{token}@github.com/{repo}.git" if token
           else f"https://github.com/{repo}.git")
    dest = os.path.join(workdir, slug(repo))
    r = subprocess.run(["git", "clone", "--quiet", "--depth", "1", "--branch", ref, url, dest],
                       capture_output=True, text=True, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if r.returncode != 0:
        msg = r.stderr.replace(token, "***") if token else r.stderr
        return None, None, msg.strip().splitlines()[-1] if msg.strip() else "clone 실패"
    sha = subprocess.run(["git", "-C", dest, "rev-parse", "--short", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    return dest, sha, None


# ---------- 동기화 ----------
def find_plugins(src):
    out = []
    for base, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        if os.path.basename(base) == ".claude-plugin" and "plugin.json" in files:
            out.append(os.path.dirname(base))
    return out


def upsert_market_entry(market, name, source, desc, version):
    for p in market["plugins"]:
        if p["name"] == name:
            p["version"] = version
            if desc:
                p["description"] = desc
            return
    market["plugins"].append({"name": name, "source": source, "description": desc, "version": version})


def sync_one(repo, ref, src, sha, market, cfg, dry, report):
    # 1) 플러그인 단위
    for pdir in find_plugins(src):
        meta = load_json(os.path.join(pdir, ".claude-plugin", "plugin.json"))
        name, sver = meta.get("name"), meta.get("version", "0.0.0")
        if not name:
            continue
        dst = os.path.join(ROOT, "plugins", name)
        hub_pj = os.path.join(dst, ".claude-plugin", "plugin.json")
        hver = load_json(hub_pj).get("version", "0.0.0") if os.path.exists(hub_pj) else None
        if hver is not None and ver_tuple(sver) <= ver_tuple(hver):
            report["rows"].append((repo, f"plugin {name}", f"유지 (원본 {sver} ≤ 허브 {hver})"))
            continue
        action = "추가" if hver is None else f"갱신 {hver} → {sver}"
        report["rows"].append((repo, f"plugin {name}", action))
        if not dry:
            copy_tree(pdir, dst, cfg, report)
            save_json(os.path.join(dst, ".sync-meta.json"), {"source": repo, "ref": ref, "commit": sha})
            upsert_market_entry(market, name, f"./plugins/{name}", meta.get("description", ""), sver)
        report["changed"] = True

    # 2) 낱개 스킬 · 명령 묶음
    sk = os.path.join(src, ".claude", "skills")
    cm = os.path.join(src, ".claude", "commands")
    has_sk = os.path.isdir(sk) and any(os.path.isfile(os.path.join(sk, d, "SKILL.md")) for d in os.listdir(sk))
    has_cm = os.path.isdir(cm) and any(f.endswith(".md") for f in os.listdir(cm))
    if not (has_sk or has_cm):
        return
    name = f"{slug(repo)}-skills"
    dst = os.path.join(ROOT, "plugins", name)
    with tempfile.TemporaryDirectory() as t:
        stage = os.path.join(t, name)
        if has_sk:
            copy_tree(sk, os.path.join(stage, "skills"), cfg, report)
        if has_cm:
            copy_tree(cm, os.path.join(stage, "commands"), cfg, report)
        new_hash = tree_hash(stage)
        old_meta = os.path.join(dst, ".sync-meta.json")
        old = load_json(old_meta) if os.path.exists(old_meta) else {}
        if old.get("hash") == new_hash:
            report["rows"].append((repo, f"skills {name}", "변경 없음"))
            return
        pj = os.path.join(dst, ".claude-plugin", "plugin.json")
        ver = bump_patch(load_json(pj)["version"]) if os.path.exists(pj) else "1.0.0"
        report["rows"].append((repo, f"skills {name}", f"{'갱신' if old else '추가'} → {ver}"))
        report["changed"] = True
        if dry:
            return
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(stage, dst)
        desc = f"{repo} 저장소의 .claude 스킬 · 명령 모음 (자동 동기화)"
        os.makedirs(os.path.join(dst, ".claude-plugin"), exist_ok=True)
        save_json(pj, {"name": name, "version": ver, "description": desc,
                       "author": {"name": "코오롱오토옥션 전략기획팀"}})
        save_json(old_meta, {"source": repo, "ref": ref, "commit": sha, "hash": new_hash})
        upsert_market_entry(market, name, f"./plugins/{name}", desc, ver)


def main(argv):
    dry = "--dry-run" in argv
    local = {}
    for i, a in enumerate(argv):
        if a == "--local" and i + 1 < len(argv):
            k, _, v = argv[i + 1].partition("=")
            local[k] = v
    cfg = load_json(CONFIG)
    market = load_json(MARKET)
    report = {"rows": [], "skipped": [], "changed": False}

    sources = cfg["sources"]
    if local:  # 시험 모드: --local 로 준 저장소만
        sources = [{"repo": k, "ref": "local"} for k in local]

    usage_files = []
    with tempfile.TemporaryDirectory() as work:
        for s in sources:
            repo, ref = s["repo"], s.get("ref", "main")
            if repo in local:
                src, sha, err = local[repo], "local", None
            else:
                src, sha, err = fetch(repo, ref, work)
            if err:
                report["rows"].append((repo, "-", f"받기 실패: {err}"))
                continue
            sync_one(repo, ref, src, sha, market, cfg, dry, report)
            # 업무 저장소 훅이 남긴 사용 기록(.kaa-usage/*.jsonl, 이름 · 시각만)을 모은다
            ud = os.path.join(src, ".kaa-usage")
            if os.path.isdir(ud):
                fs = sorted(os.path.join(ud, f) for f in os.listdir(ud) if f.endswith(".jsonl"))
                usage_files += fs
                report["rows"].append((repo, "사용 기록", f"파일 {len(fs)}개"))
        if usage_files and not dry:
            before = open(USAGE, "rb").read() if os.path.exists(USAGE) else b""
            sys.path.insert(0, os.path.join(ROOT, "tools"))
            import ingest_usage
            ingest_usage.main(usage_files)
            if (open(USAGE, "rb").read() if os.path.exists(USAGE) else b"") != before:
                report["changed"] = True
                report["rows"].append(("전체", "사용 순위", "usage/usage.json 갱신"))

    if report["changed"] and not dry:
        save_json(MARKET, market)

    lines = ["| 원본 저장소 | 대상 | 결과 |", "|---|---|---|"]
    lines += [f"| {r} | {t} | {a} |" for r, t, a in report["rows"]]
    if report["skipped"]:
        lines += ["", f"복사하지 않은 파일 {len(report['skipped'])}건(제외 규칙 · 크기 초과)"]
    text = "\n".join(lines)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("## 스킬 동기화 결과\n\n" + text + "\n")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"changed={'true' if report['changed'] and not dry else 'false'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
