#!/usr/bin/env python3
"""发布前密钥 / 私有配置扫描（0.4.19 审计补强，只读）。

目的
----
`release_format_gate.py` 的 E 项只校验**发布 zip**；本脚本补的是 push 前缺口：
在提交/推送之前扫描 **staged（index 内容）** 与 **tracked（HEAD blob 内容）**，
发现疑似 API key、Authorization 头、私钥块、GitHub token 或私有配置路径时以 exit 1 阻断。

扫描规则（全部大小写规则见下；**绝不打印命中值**，只输出路径/行号/规则/匹配长度/匹配 sha256）
--------------------------------------------------------------------------------------------
- SK_TOKEN             `sk-[A-Za-z0-9]{12,}`（DeepSeek/OpenAI 等 `sk-` 长值形态；允许 13 个已知误报）
- API_KEY_ASSIGN       `api_key[:=] "<12+ 长值>"`（引号形态；JSON / env / 代码赋值）
- API_KEY_LINE         行首 `api_key[:=] <12+ 长值>`（.env / YAML 形态）
- AUTHORIZATION        `Authorization: Bearer|Basic|token <16+ 值>`
- PRIVATE_KEY_BLOCK    `-----BEGIN ... PRIVATE KEY-----`（含 RSA/EC/OPENSSH/BLOCK 形态）
- GITHUB_TOKEN         `ghp_/gho_/ghu_/ghs_/ghr_` 或 `github_pat_` 长值
- 路径规则（PRIVATE_CONFIG_PATH / DOTENV_PATH / PRIVATE_KEY_PATH）：
  `config/*.json`、`config/*.local.*`、`config/secrets*`、`.env`、`.env.*`、`*.key`、`*.pem`、`*.p12`、`*.pfx`；
  `README*`、`*.example`、`config/example.json`、`config/sample.json` 视为示例，不命中。

白名单（精确 allowlist）
------------------------
仅 13 个 tracked 文本文件、18 个 (path, rule, token_sha256) 精确组合：
- benchmarks/beir_scifact/** 语料里的 `sk-` 词片段（英文单词连字符片段，如 risk 前缀）；
- docs/design/** 里的 `sk-` 词片段（kebab-case 单词片段，如 task 前缀）；
- release_preflight.py / tests/test_release_format.py 的 `sk-FAKE...` 测试夹具（含 api_key 赋值）。
**不允许**按目录/通配符/仅规则放过；同文件出现新 token 或新规则命中仍会 FAIL。

语义
----
- `--mode tracked`：扫描 HEAD 中全部 tracked blob（= 已提交、将被推送的内容）。
- `--mode staged`：扫描 index 中已暂存、尚未提交的修改/新增（= 本次提交将带入的内容）。
- `--mode all`（默认）：两者都扫；任一新命中 ⇒ exit 1。
- 工作区未暂存的 dirty 改动不会被推送，因此不参与扫描。
- 只扫描文本：跳过常见二进制扩展名与含 NUL 字节的内容。

退出码
------
    0 = 扫描执行且无未放行发现（PASS）
    1 = 有未放行发现（FAIL）
    2 = NOT_RUN（git/仓库/HEAD 不可用等前置条件缺失；不等于 PASS）
    3 = 用法错误

用法
----
    python scripts/verify/check_release_secrets.py
    python scripts/verify/check_release_secrets.py --mode staged
    python scripts/verify/check_release_secrets.py --json artifacts/agent/verify/release-0.4.19/secrets-audit/scan-all.json
    python scripts/verify/check_release_secrets.py --dump-allowlist allowlist.json
    python scripts/verify/check_release_secrets.py --repo <other-git-repo>   # 合成仓库红/绿自测
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Iterator

# ---------------------------------------------------------------------------
# 规则
# ---------------------------------------------------------------------------

CONTENT_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("SK_TOKEN", re.compile(r"sk-[A-Za-z0-9]{12,}")),
    (
        "API_KEY_ASSIGN",
        re.compile(
            r"(?i)(?<![A-Za-z0-9_])[\"']?api[_-]?key[\"']?\s*[:=]\s*[\"'][A-Za-z0-9_\-]{12,}[\"']"
        ),
    ),
    (
        "API_KEY_LINE",
        re.compile(
            r"(?im)^\s*(?:export\s+)?[\"']?api[_-]?key[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{12,}[\"']?\s*$"
        ),
    ),
    (
        "AUTHORIZATION",
        re.compile(
            r"(?i)\bAuthorization\s*:\s*(?:Bearer|Basic|token)\s+[A-Za-z0-9._\-+/=]{16,}"
        ),
    ),
    (
        "PRIVATE_KEY_BLOCK",
        re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY(?: BLOCK)?-----"),
    ),
    (
        "GITHUB_TOKEN",
        re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|github_pat_[A-Za-z0-9_]{30,}"),
    ),
)

# 跳过明显二进制的扩展名（不含密钥；仅为避免误判/省时）
BINARY_EXTS: frozenset[str] = frozenset(
    {
        ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".svgz",
        ".zip", ".gz", ".tgz", ".7z", ".rar", ".xz", ".bz2",
        ".exe", ".dll", ".pyd", ".so", ".dylib", ".bin", ".dat",
        ".woff", ".woff2", ".ttf", ".otf", ".eot",
        ".pdf", ".mp3", ".mp4", ".wav", ".ogg", ".pyc", ".pyo",
        ".db", ".sqlite", ".sqlite3", ".xlsx", ".xls", ".docx", ".pptx",
    }
)

# ---------------------------------------------------------------------------
# 精确 allowlist：13 个 tracked 文件 / 18 个 (path, rule, token_sha256)
# 仅这些精确组合被放行；任何新路径、新规则或新 token 都会 FAIL。
# token_sha256 = sha256(该规则命中的完整 token 文本) 的十六进制摘要。
# 说明：token 本身不写入仓库（防误抄真实密钥）；2026-12-16 审计基线的文件 sha 见报告。
# ---------------------------------------------------------------------------
ALLOWLIST: tuple[tuple[str, str, str], ...] = (
    # --- BEIR 语料中的 sk- 词片段（英文单词连字符片段） ---
    ("benchmarks/beir_scifact/kb_gold/.memoria/cache/lexical/index.json", "SK_TOKEN", "1da55e8894fe01513e78394bb247d539513b61a02c2e1bc8b296aea7a4a239ad"),
    ("benchmarks/beir_scifact/kb_gold/.memoria/cache/lexical/index.json", "SK_TOKEN", "dc283e436627aea12800efccd702249e2fbb26dc18b8e366525c4890c11f95f5"),
    ("benchmarks/beir_scifact/kb_gold/.memoria/cache/search_aux/kp/4810810.json", "SK_TOKEN", "dc283e436627aea12800efccd702249e2fbb26dc18b8e366525c4890c11f95f5"),
    ("benchmarks/beir_scifact/kb_gold/.memoria/cache/search_aux/kp/7419612.json", "SK_TOKEN", "1da55e8894fe01513e78394bb247d539513b61a02c2e1bc8b296aea7a4a239ad"),
    ("benchmarks/beir_scifact/kb_gold/corpus/7419612.md", "SK_TOKEN", "1da55e8894fe01513e78394bb247d539513b61a02c2e1bc8b296aea7a4a239ad"),
    ("benchmarks/beir_scifact/kb_minimal/corpus/7419612.md", "SK_TOKEN", "1da55e8894fe01513e78394bb247d539513b61a02c2e1bc8b296aea7a4a239ad"),
    ("benchmarks/beir_scifact/kb_skeleton/corpus/7419612.md", "SK_TOKEN", "1da55e8894fe01513e78394bb247d539513b61a02c2e1bc8b296aea7a4a239ad"),
    ("benchmarks/beir_scifact/raw/scifact/corpus.jsonl", "SK_TOKEN", "1da55e8894fe01513e78394bb247d539513b61a02c2e1bc8b296aea7a4a239ad"),
    # --- docs/design 中的 sk- 词片段（kebab-case 单词片段） ---
    ("docs/design/component-registry.v2.json", "SK_TOKEN", "0cc40a1ee15d27a0e610efafdb5c3992770fd5ad0cfa31013e3f6aff43b7fdef"),
    ("docs/design/components-v0.1.md", "SK_TOKEN", "0cc40a1ee15d27a0e610efafdb5c3992770fd5ad0cfa31013e3f6aff43b7fdef"),
    ("docs/design/components-v0.2.md", "SK_TOKEN", "0cc40a1ee15d27a0e610efafdb5c3992770fd5ad0cfa31013e3f6aff43b7fdef"),
    ("docs/design/meta-protocol-v0.2.md", "SK_TOKEN", "0cc40a1ee15d27a0e610efafdb5c3992770fd5ad0cfa31013e3f6aff43b7fdef"),
    # --- 测试夹具（sk-FAKE...） ---
    ("scripts/agent/release_preflight.py", "API_KEY_ASSIGN", "02fafc472402cfe355d41c93f07e8d817d19950270236ab4198601367f65af10"),
    ("scripts/agent/release_preflight.py", "SK_TOKEN", "57cad921bf54de14c039e67d4f29e40bf017caca6c5ef86cb26d1bae525141cd"),
    ("tests/test_release_format.py", "API_KEY_ASSIGN", "02fafc472402cfe355d41c93f07e8d817d19950270236ab4198601367f65af10"),
    ("tests/test_release_format.py", "API_KEY_ASSIGN", "7d5e156ad59daa001b8435e0109b3092d3fc178d9d30d0d35f10ae0b1a04d3ea"),
    ("tests/test_release_format.py", "API_KEY_ASSIGN", "8537ee5f91a4b163665f55b554730ab9bed244880ce636bdb954c223242e3fdc"),
    ("tests/test_release_format.py", "SK_TOKEN", "57cad921bf54de14c039e67d4f29e40bf017caca6c5ef86cb26d1bae525141cd"),
)

ALLOWLIST_KEYS: frozenset[tuple[str, str, str]] = frozenset(ALLOWLIST)

# 示例/说明文件：不按私有配置路径命中（保留 README 与 *.example 模板）
_EXAMPLE_NAMES = {"example.json", "sample.json"}
_PRIVATE_KEY_EXTS = (".key", ".pem", ".p12", ".pfx")


def _path_finding(path: str) -> str | None:
    """返回路径级规则 ID，或 None。path 为仓库相对 POSIX 路径。"""
    name = path.rsplit("/", 1)[-1]
    low = name.lower()
    if low.startswith("readme") or low.endswith(".example") or low in _EXAMPLE_NAMES:
        return None

    # .env / .env.*（任意层级；根级 /.env 与 /.env.* 由 .gitignore 兜底）
    if low == ".env" or low.startswith(".env."):
        return "DOTENV_PATH"

    # config/ 顶层私有配置：*.json、*.local.*、secrets*
    if path.startswith("config/"):
        rest = path[len("config/"):]
        if rest.endswith(".json") and not rest.endswith(".example.json"):
            return "PRIVATE_CONFIG_PATH"
        if ".local." in rest:
            return "PRIVATE_CONFIG_PATH"
        if rest.lower().startswith("secrets"):
            return "PRIVATE_CONFIG_PATH"

    if low.endswith(_PRIVATE_KEY_EXTS):
        return "PRIVATE_KEY_PATH"
    return None


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="surrogatepass")).hexdigest()


def _decode_text(data: bytes) -> str | None:
    if b"\x00" in data[:8192]:
        return None
    try:
        return data.decode("utf-8", errors="replace")
    except Exception:
        return None


# ---------------------------------------------------------------------------
# git 读取（只读；不修改 index/worktree）
# ---------------------------------------------------------------------------


class GitError(RuntimeError):
    pass


def _git(repo: Path, args: list[str], *, input_bytes: bytes | None = None) -> bytes:
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), *args],
            input=input_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
    except FileNotFoundError as exc:  # git 不在 PATH
        raise GitError("git executable not found") from exc
    if proc.returncode != 0:
        msg = proc.stderr.decode("utf-8", errors="replace").strip().splitlines()
        raise GitError(f"git {' '.join(args)} failed (rc={proc.returncode}): {msg[-1] if msg else ''}")
    return proc.stdout


def _repo_root(repo_arg: str | None) -> Path:
    base = Path(repo_arg) if repo_arg else Path.cwd()
    try:
        out = _git(base if base.is_dir() else base.parent, ["rev-parse", "--show-toplevel"])
    except GitError as exc:
        raise GitError(f"not a git repository: {base} ({exc})") from exc
    return Path(out.decode("utf-8", errors="replace").strip())


def _head_commit(repo: Path) -> str | None:
    try:
        out = _git(repo, ["rev-parse", "--verify", "HEAD"])
    except GitError:
        return None
    return out.decode("ascii", errors="replace").strip()


def _head_entries(repo: Path) -> list[tuple[str, str, int]]:
    """[(path, blob_oid, size)] for every blob in HEAD."""
    raw = _git(repo, ["ls-tree", "-r", "-l", "-z", "--full-tree", "HEAD"])
    entries: list[tuple[str, str, int]] = []
    for rec in raw.split(b"\x00"):
        if not rec:
            continue
        try:
            meta, path_b = rec.split(b"\t", 1)
        except ValueError:
            continue
        parts = meta.split()
        if len(parts) < 4 or parts[1] != b"blob":
            continue
        path = path_b.decode("utf-8", errors="surrogateescape")
        if _should_skip_path(path):
            continue
        try:
            size = int(parts[3])
        except ValueError:
            size = 0
        entries.append((path, parts[2].decode("ascii"), size))
    return entries


def _staged_entries(repo: Path) -> list[tuple[str, str]]:
    """[(path, blob_oid)] for staged additions/modifications (index content)."""
    try:
        changed_raw = _git(
            repo, ["diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"]
        )
    except GitError:
        return []
    changed = {
        p.decode("utf-8", errors="surrogateescape")
        for p in changed_raw.split(b"\x00")
        if p
    }
    if not changed:
        return []
    raw = _git(repo, ["ls-files", "--stage", "-z"])
    entries: list[tuple[str, str]] = []
    seen: set[str] = set()
    for rec in raw.split(b"\x00"):
        if not rec:
            continue
        try:
            meta, path_b = rec.split(b"\t", 1)
        except ValueError:
            continue
        parts = meta.split()
        if len(parts) < 3 or parts[2] != b"0":  # stage 0 only
            continue
        path = path_b.decode("utf-8", errors="surrogateescape")
        if path not in changed or path in seen:
            continue
        seen.add(path)
        if _should_skip_path(path):
            continue
        entries.append((path, parts[1].decode("ascii")))
    return entries


def _should_skip_path(path: str) -> bool:
    low = path.lower()
    return any(low.endswith(ext) for ext in BINARY_EXTS)


def _iter_blobs(repo: Path, entries: Iterable[tuple]) -> Iterator[tuple[str, bytes]]:
    """Stream blobs via chunked `git cat-file --batch` (no writes；批量往返以避免 4 万次管道 roundtrip)。

    entries: (path, oid) 或 (path, oid, size)。按 32 MiB / 2000 文件切块，
    每块用 communicate 一次取回，避免大仓库扫描退化为逐文件 IPC。
    """
    items: list[tuple[str, str, int]] = []
    for e in entries:
        if len(e) == 2:
            items.append((e[0], e[1], 0))
        else:
            items.append((e[0], e[1], int(e[2])))
    if not items:
        return
    chunks: list[list[tuple[str, str, int]]] = []
    cur: list[tuple[str, str, int]] = []
    cur_size = 0
    for item in items:
        size = item[2]
        if cur and (len(cur) >= 2000 or (cur_size + size) > 32 * 1024 * 1024):
            chunks.append(cur)
            cur = []
            cur_size = 0
        cur.append(item)
        cur_size += size
    if cur:
        chunks.append(cur)

    for chunk in chunks:
        inp = b"".join(oid.encode("ascii") + b"\n" for _, oid, _ in chunk)
        proc = subprocess.run(
            ["git", "-C", str(repo), "cat-file", "--batch"],
            input=inp,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if proc.returncode != 0:
            msg = proc.stderr.decode("utf-8", errors="replace").strip().splitlines()
            raise GitError(f"git cat-file --batch failed (rc={proc.returncode}): {msg[-1] if msg else ''}")
        out = proc.stdout
        pos = 0
        n = len(out)
        for path, oid, _ in chunk:
            nl = out.find(b"\n", pos)
            if nl < 0:
                raise GitError(f"cat-file --batch truncated at {path}")
            header = out[pos:nl].split()
            pos = nl + 1
            if len(header) < 3 or header[1] != b"blob":
                raise GitError(f"cat-file --batch failed for {path}: {header!r}")
            size = int(header[2])
            if pos + size > n:
                raise GitError(f"cat-file --batch truncated blob for {path}")
            data = out[pos : pos + size]
            pos += size + 1  # trailing LF
            yield path, data


# ---------------------------------------------------------------------------
# 扫描
# ---------------------------------------------------------------------------


_HINT_API = re.compile(r"api[_-]?key", re.IGNORECASE)
_HINT_AUTH = re.compile(r"authorization", re.IGNORECASE)
_HINT_PRIVKEY = re.compile(r"PRIVATE KEY")
_GH_PREFIXES = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_")


def _text_hints(text: str) -> dict[str, bool]:
    """快速预筛（C 级子串/单遍 regex），避免对 500MB+ 语料每条规则都全量正则。"""
    has_key = _HINT_API.search(text) is not None
    return {
        "SK_TOKEN": "sk-" in text,
        "API_KEY_ASSIGN": has_key,
        "API_KEY_LINE": has_key,
        "AUTHORIZATION": _HINT_AUTH.search(text) is not None,
        "PRIVATE_KEY_BLOCK": _HINT_PRIVKEY.search(text) is not None,
        "GITHUB_TOKEN": any(p in text for p in _GH_PREFIXES),
    }


def _scan_text(scope: str, path: str, text: str) -> tuple[list[dict], int, set[tuple[str, str, str]]]:
    """扫描单个文件文本；返回 (findings, allowlisted_match_count, allowlist_keys_used)。"""
    findings: list[dict] = []
    allowed_hits = 0
    used: set[tuple[str, str, str]] = set()
    hints = _text_hints(text)
    lines: list[str] | None = None
    for rule, pat in CONTENT_RULES:
        if not hints.get(rule, True):
            continue
        for m in pat.finditer(text):
            token = m.group(0)
            token_sha = _sha256_text(token)
            key = (path, rule, token_sha)
            if key in ALLOWLIST_KEYS:
                allowed_hits += 1
                used.add(key)
                continue
            # 行号/行摘要只在真正需要报告（未放行）时计算；避免大文件 O(n*m)
            line_no = text.count("\n", 0, m.start()) + 1
            if lines is None:
                lines = text.splitlines()
            findings.append(
                {
                    "scope": scope,
                    "path": path,
                    "line": line_no,
                    "rule": rule,
                    "token_sha256": token_sha,
                    "token_len": len(token),
                    "line_excerpt_sha256": _sha256_text(
                        lines[line_no - 1] if 0 < line_no <= len(lines) else ""
                    ),
                }
            )
    return findings, allowed_hits, used


def scan(repo: Path, mode: str) -> dict:
    head = _head_commit(repo)
    if mode in ("tracked", "all") and head is None:
        raise GitError("HEAD not found (repository has no commit yet)")

    findings: list[dict] = []
    allowlisted_matches = 0
    used: set[tuple[str, str, str]] = set()
    tracked_scanned = 0
    staged_scanned = 0
    path_scanned: set[tuple[str, str]] = set()

    def scan_one(scope: str, path: str, data: bytes) -> None:
        nonlocal allowlisted_matches
        prule = _path_finding(path)
        if prule is not None:
            key = (path, prule, "")
            dedup = (scope, path, prule)
            if dedup not in path_scanned:
                path_scanned.add(dedup)
                findings.append(
                    {
                        "scope": scope,
                        "path": path,
                        "line": None,
                        "rule": prule,
                        "token_sha256": None,
                        "token_len": None,
                        "line_excerpt_sha256": None,
                        "note": "private-config/key path must not be committed/pushed",
                    }
                )
        text = _decode_text(data)
        if text is None:
            return
        f, a, u = _scan_text(scope, path, text)
        findings.extend(f)
        allowlisted_matches += a
        used.update(u)

    if mode in ("tracked", "all"):
        entries = _head_entries(repo)
        for path, data in _iter_blobs(repo, entries):
            tracked_scanned += 1
            scan_one("tracked", path, data)

    if mode in ("staged", "all"):
        entries = _staged_entries(repo)
        for path, data in _iter_blobs(repo, entries):
            staged_scanned += 1
            scan_one("staged", path, data)

    # 去重（同文件同规则同行同 token 只报一次）
    uniq: dict[tuple, dict] = {}
    for f in findings:
        key = (f["scope"], f["path"], f["line"], f["rule"], f["token_sha256"])
        uniq.setdefault(key, f)
    findings = sorted(
        uniq.values(),
        key=lambda x: (x["path"], x["line"] if x["line"] is not None else 0, x["rule"], x["scope"]),
    )
    used_entries = sorted(used)
    return {
        "schema": "release-secrets-scan/v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repo": str(repo),
        "mode": mode,
        "head": head,
        "tracked_files_scanned": tracked_scanned,
        "staged_files_scanned": staged_scanned,
        "findings": findings,
        "passed": not findings,
        "exit_code": 0 if not findings else 1,
        "allowlist": {
            "entries_total": len(ALLOWLIST),
            "entries_used": len(used_entries),
            "matches_suppressed": allowlisted_matches,
            "entries": [
                {"path": p, "rule": r, "token_sha256": s} for (p, r, s) in used_entries
            ],
        },
    }


def _dump_allowlist(path: Path) -> None:
    payload = {
        "schema": "release-secrets-allowlist/v1",
        "note": "Exact (path, rule, token_sha256) allowlist for known false positives only.",
        "entries": [
            {"path": p, "rule": r, "token_sha256": s} for (p, r, s) in ALLOWLIST
        ],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _print_human(result: dict) -> None:
    print(f"发布前密钥/私有配置扫描（mode={result['mode']}；只报路径/行号/规则/长度/sha256，不打印内容）")
    print(
        f"HEAD={result['head'] or '(none)'}  tracked_scanned={result['tracked_files_scanned']}  "
        f"staged_scanned={result['staged_files_scanned']}"
    )
    al = result["allowlist"]
    print(
        f"allowlist: entries_total={al['entries_total']} entries_used={al['entries_used']} "
        f"matches_suppressed={al['matches_suppressed']}"
    )
    if result["passed"]:
        print("结论：PASS（无未放行的密钥/私有配置发现）")
        return
    print(f"结论：FAIL（{len(result['findings'])} 项未放行发现）")
    for f in result["findings"]:
        loc = f"{f['path']}:{f['line']}" if f["line"] is not None else f["path"]
        extra = ""
        if f["token_sha256"]:
            extra = f" token_len={f['token_len']} token_sha256={f['token_sha256']}"
        print(f"  [FAIL] [{f['scope']}] {loc} rule={f['rule']}{extra}")


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    parser = argparse.ArgumentParser(
        description="push 前密钥/私有配置扫描（staged + tracked；只读；不打印命中内容）"
    )
    parser.add_argument(
        "--mode",
        choices=("all", "staged", "tracked"),
        default="all",
        help="扫描范围：all=staged+tracked（默认）；staged=仅 index 暂存内容；tracked=仅 HEAD 内容",
    )
    parser.add_argument("--json", dest="json_path", help="把 JSON 结果写到该路径")
    parser.add_argument("--repo", help="目标仓库路径（默认当前目录）")
    parser.add_argument(
        "--dump-allowlist",
        dest="dump_allowlist",
        help="导出内置精确 allowlist 到 JSON 文件（不执行扫描）",
    )
    args = parser.parse_args(argv)

    try:
        if args.dump_allowlist:
            _dump_allowlist(Path(args.dump_allowlist))
            print(f"allowlist written: {args.dump_allowlist} ({len(ALLOWLIST)} entries)")
            return 0
        repo = _repo_root(args.repo)
        result = scan(repo, args.mode)
    except GitError as exc:
        print(f"NOT_RUN：{exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"NOT_RUN：{exc}", file=sys.stderr)
        return 2

    _print_human(result)
    if args.json_path:
        out = Path(args.json_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"JSON 结果：{out}")
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
