#!/usr/bin/env python3
"""Read-only health check for the Obsidian vault.

Usage:
    python 本仓库/.scripts/check.py            # hard errors fail (exit 1); warnings don't
    python 本仓库/.scripts/check.py --strict   # warnings fail too
    python 本仓库/.scripts/check.py --all      # print every warning instead of first few

Edit rules here only when the rule docs (基本单位.md / 线索系统.md / 整理系统.md) change.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # .scripts/ -> 本仓库/ -> vault root
SKIP_DIRS = {".git", ".obsidian"}

KINDS = ("概念", "想法", "实践")
STATUSES = ("空", "中断", "可扩充", "完成")
SCHOOL_TAG = "校内"
ASPECT_ROOTS = ("编程语言/", "程序设计/")
REQUIRED_FIELDS = ("title", "tags", "status", "created", "updated")
SHORT_BODY_THRESHOLD = 100

LINK_RE = re.compile(r"(!?)\[\[([^\[\]]+)\]\]")
H2_RE = re.compile(r"^##\s+")
LIST_ITEM_RE = re.compile(r"^\s*-\s*(.*)$")
LIST_LINE_RE = re.compile(r"^\s*-\s")

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


@dataclass
class Note:
    path: Path
    rel: str
    stem: str
    text: str
    fm: str | None
    fields: dict
    tags: list
    aliases: list
    body: str


@dataclass
class Link:
    raw: str
    inner: str
    target: str
    resolved: str | None
    reason: str | None  # None=resolved, 'missing', 'ambiguous', 'empty'
    embed: bool


def iter_md(root: Path = ROOT):
    out = []
    for p in root.rglob("*.md"):
        r = p.relative_to(root).as_posix()
        parts = r.split("/")
        if any(part in SKIP_DIRS for part in parts):
            continue
        out.append(p)
    return sorted(out)


def split_frontmatter(text: str):
    m = re.match(r"^---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text, re.S)
    if not m:
        return None, text
    return m.group(1), text[m.end():]


def yaml_list(fm: str | None, key: str):
    if fm is None:
        return []
    lines = fm.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^" + re.escape(key) + r"\s*:\s*(.*)$", line)
        if not m:
            continue
        rest = m.group(1).strip()
        if rest.startswith("[") and rest.endswith("]"):
            return [x.strip().strip("\"'") for x in rest[1:-1].split(",") if x.strip()]
        if rest:
            return [rest.strip("\"'")]
        vals = []
        j = i + 1
        while j < len(lines):
            mm = re.match(r"^\s+-\s*(.*)$", lines[j])
            if not mm:
                break
            vals.append(mm.group(1).strip().strip("\"'"))
            j += 1
        return vals
    return []


def parse_note(p: Path) -> Note:
    text = p.read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)
    fields = {}
    if fm is not None:
        for line in fm.splitlines():
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$", line)
            if m:
                fields.setdefault(m.group(1), m.group(2).strip().strip("\"'"))
    return Note(
        path=p,
        rel=p.relative_to(ROOT).as_posix(),
        stem=p.stem,
        text=text,
        fm=fm,
        fields=fields,
        tags=yaml_list(fm, "tags"),
        aliases=yaml_list(fm, "aliases"),
        body=body,
    )


def strip_code(text: str) -> str:
    """Blank out fenced code blocks and inline code so they don't count as links."""
    out = []
    fence = None
    for line in text.splitlines(keepends=True):
        blank = "\n" if line.endswith("\n") else ""
        if fence is None:
            m = re.match(r"^\s*(`{3,}|~{3,})", line)
            if m:
                fence = m.group(1)
                out.append(blank)
                continue
        else:
            # a closing fence is a line that contains only the fence (optional trailing spaces)
            m = re.match(r"^\s*(`{3,}|~{3,})\s*$", line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            out.append(blank)
            continue
        # inline code spans -> spaces (keeps positions irrelevant here)
        out.append(re.sub(r"`+[^`\n]*`+", lambda mm: " " * len(mm.group(0)), line))
    return "".join(out)


def build_vault():
    notes = [parse_note(p) for p in iter_md()]
    by_path = {}
    by_stem = defaultdict(list)
    by_alias = defaultdict(list)
    for n in notes:
        by_path[n.rel[:-3]] = n.rel
        by_path[n.rel] = n.rel
        by_stem[n.stem].append(n.rel)
        for a in n.aliases:
            by_alias[a].append(n.rel)
    return notes, by_path, by_stem, by_alias


def resolve_target(target: str, by_path, by_stem, by_alias):
    t = (target or "").strip()
    if t.endswith(".md"):
        t = t[:-3]
    if t.startswith("./"):
        t = t[2:]
    if not t:
        return None, "empty"
    if "/" in t:
        if t in by_path:
            return by_path[t], None
        return None, "missing"
    c = by_stem.get(t, [])
    if len(c) == 1:
        return c[0], None
    if len(c) > 1:
        return None, "ambiguous"
    c = by_alias.get(t, [])
    if len(c) == 1:
        return c[0], None
    if len(c) > 1:
        return None, "ambiguous"
    return None, "missing"


def extract_links(note: Note, by_path, by_stem, by_alias):
    links = []
    for m in LINK_RE.finditer(strip_code(note.body)):
        embed = m.group(1) == "!"
        inner = m.group(2)
        # alias is after an unescaped |; heading after #
        head = re.split(r"(?<!\\)\|", inner, maxsplit=1)[0]
        target = head.split("#", 1)[0].strip()
        resolved, reason = resolve_target(target, by_path, by_stem, by_alias)
        links.append(Link(m.group(0), inner, target, resolved, reason, embed))
    return links


def without_related(body: str) -> str:
    return re.sub(r"(?ms)^##\s*相关\s*$.*\Z", "", body)


def plain_len(body: str) -> int:
    """Rough '字' count: body minus Related section, links and markdown/whitespace."""
    b = without_related(body)
    b = re.sub(r"\[\[[^\]]+\]\]", "", b)
    b = re.sub(r"[#>*`\-|\[\]\(\)\s]", "", b)
    return len(b)


def related_info(note: Note):
    """Return (has_section, is_last_h2, bullets, bad_lines)."""
    lines = note.body.splitlines()
    h2 = [(i, l.strip()) for i, l in enumerate(lines) if H2_RE.match(l)]
    idx = [i for i, l in h2 if l == "## 相关"]
    if not idx:
        return False, False, [], []
    hi = idx[-1]
    is_last = bool(h2) and h2[-1][1] == "## 相关"
    end = len(lines)
    for j in range(hi + 1, len(lines)):
        if re.match(r"^#{1,2}\s+", lines[j]):
            end = j
            break
    bullets, bad = [], []
    for line in lines[hi + 1:end]:
        s = line.strip()
        if not s:
            continue
        m = re.match(r"^-\s+\[\[([^\[\]]+)\]\]$", s)
        if m:
            bullets.append(m.group(1))
        else:
            bad.append(s)
    return True, is_last, bullets, bad


def report(title, items, limit, total_expected=None):
    n = total_expected if total_expected is not None else len(items)
    print(f"  {title}: {n}")
    for x in items[:limit]:
        print(f"    - {x}")
    if n > limit:
        print(f"    ... ({n - limit} more)")


def main(argv=None):
    ap = argparse.ArgumentParser(description="知识库只读体检（frontmatter/标签/状态/链接）")
    ap.add_argument("--strict", action="store_true", help="警告也按失败处理")
    ap.add_argument("--all", action="store_true", help="打印所有明细，不只前几条")
    args = ap.parse_args(argv)
    limit = 10**9 if args.all else 6

    notes, by_path, by_stem, by_alias = build_vault()
    errors = defaultdict(list)
    warnings = defaultdict(list)

    # stem uniqueness (needed for short [[name]] links)
    dup = {k: v for k, v in by_stem.items() if len(v) > 1}
    for k, v in dup.items():
        errors["duplicate-name"].append(f"{k}: {', '.join(v)}")

    total_links = 0
    resolved_links = 0
    in_other = defaultdict(set)
    out_other = defaultdict(set)
    edges = set()

    for n in notes:
        if n.fm is None:
            errors["no-frontmatter"].append(n.rel)
        else:
            for f in REQUIRED_FIELDS:
                if f == "tags":
                    if not n.tags:
                        errors["missing-field"].append(f"{n.rel}: tags")
                elif not n.fields.get(f):
                    errors["missing-field"].append(f"{n.rel}: {f}")
        if n.fields.get("title") != n.stem:
            errors["title-mismatch"].append(f"{n.rel}: {n.fields.get('title')!r}")

        # date fields (only if present)
        for f in ("created", "updated"):
            v = n.fields.get(f)
            if v:
                try:
                    date.fromisoformat(v)
                except Exception:
                    errors["bad-date"].append(f"{n.rel}: {f}={v!r}")

        # tags: exactly one kind; optional 校内; aspect/... only in allowed roots
        kinds = [t for t in n.tags if t in KINDS]
        if len(kinds) != 1:
            errors["tag-kind"].append(f"{n.rel}: {kinds}")
        for t in n.tags:
            if t in KINDS or t == SCHOOL_TAG:
                continue
            if t.startswith("aspect/"):
                if not n.rel.startswith(ASPECT_ROOTS):
                    warnings["aspect-outside-scope"].append(n.rel)
                continue
            errors["unknown-tag"].append(f"{n.rel}: {t}")

        # status
        st = n.fields.get("status")
        if st not in STATUSES:
            errors["bad-status"].append(f"{n.rel}: {st!r}")
        else:
            # "空" must have no real content; non-empty must have content
            meaningful = re.sub(r"(?ms)^>\s*\[!todo\][^\n]*\n(?:>[^\n]*\n?)*", "", without_related(n.body))
            meaningful = re.sub(r"[\s#>*`\-\[\]\(\)|]", "", meaningful)
            if st == "空":
                if meaningful:
                    warnings["empty-status-has-body"].append(n.rel)
            else:
                if not meaningful:
                    errors["nonempty-status-no-body"].append(n.rel)
            if st in ("可扩充", "完成") and plain_len(n.body) < SHORT_BODY_THRESHOLD:
                warnings["short-body"].append(f"{n.rel} ({plain_len(n.body)})")

        # related section
        has, is_last, bullets, bad = related_info(n)
        if not has:
            errors["no-related-section"].append(n.rel)
        else:
            if not is_last:
                errors["related-not-last"].append(n.rel)
            if len(bullets) < 1:
                errors["empty-related"].append(n.rel)
            if len(bullets) > 100:
                errors["related-over-100"].append(f"{n.rel}: {len(bullets)}")
            for b in bullets:
                if "/" in b or "|" in b or "#" in b or b.endswith(".md"):
                    errors["related-not-bare-name"].append(f"{n.rel}: [[{b}]]")
            for b, c in Counter(bullets).items():
                if c > 1:
                    errors["duplicate-related-bullet"].append(f"{n.rel}: [[{b}]] x{c}")
            for b in bad:
                errors["related-non-bullet-line"].append(f"{n.rel}: {b[:80]}")

        links = extract_links(n, by_path, by_stem, by_alias)
        total_links += len(links)
        for l in links:
            if l.reason is None and l.resolved:
                resolved_links += 1
                src = n.rel
                dst = l.resolved
                if dst != src:
                    out_other[src].add(dst)
                    in_other[dst].add(src)
                    edges.add((src, dst))
            elif l.reason == "missing":
                errors["unresolved-link"].append(f"{n.rel} -> [[{l.target}]]")
            elif l.reason == "ambiguous":
                errors["ambiguous-link"].append(f"{n.rel} -> [[{l.target}]]")

    # one-way edges
    for src, dst in sorted(edges):
        if src not in out_other.get(dst, set()):
            errors["one-way-link"].append(f"{src} -> {dst} (no backlink)")

    no_in = sorted(set(n.rel for n in notes) - set(in_other))
    no_out = sorted(set(n.rel for n in notes) - set(out_other))
    if no_in:
        errors["no-inbound"].extend(no_in)
    if no_out:
        errors["no-outbound"].extend(no_out)

    # root-level md (not a hard fail)
    root_md = [n.rel for n in notes if "/" not in n.rel]
    for r in root_md:
        warnings["root-md"].append(r)

    print("=" * 68)
    print(f"VAULT  {ROOT}")
    print(f"nodes  {len(notes)}  |  wikilinks  {total_links}  |  resolved  {resolved_links}  |  edges  {len(edges)}")
    st_count = Counter(n.fields.get("status", "(none)") for n in notes)
    print("status  " + "  ".join(f"{k}={v}" for k, v in st_count.items()))
    kind_count = Counter(k for n in notes for k in n.tags if k in KINDS)
    print("kind    " + "  ".join(f"{k}={v}" for k, v in kind_count.items()))

    print(f"ERRORS  {sum(len(v) for v in errors.values())}")
    for code, items in sorted(errors.items()):
        report(code, items, limit)
    print(f"WARNINGS  {sum(len(v) for v in warnings.values())}")
    for code, items in sorted(warnings.items()):
        report(code, items, limit)
    print("=" * 68)

    ok = not errors and (not args.strict or not warnings)
    print("OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
