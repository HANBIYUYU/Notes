#!/usr/bin/env python3
"""Mechanical link fixes only for the Obsidian vault.

What it does (and nothing else):
  1. add the missing reverse of every one-way link;
  2. add a missing `## 相关` section when the node already has links;
  3. turn path-style bullets in `## 相关` into bare `[[文件名]]` bullets;
  4. remove duplicate bullets in `## 相关`.

It never chooses a semantic anchor, never deletes a link to a missing note,
never changes body text, tags, status, folders, or file names.

Usage:
    python 本仓库/.scripts/fix.py --dry-run   # show what would change
    python 本仓库/.scripts/fix.py             # back up, then write
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

from check import (ROOT, Note, build_vault, extract_links, related_info,
                   resolve_target)


def make_backup() -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = Path(tempfile.gettempdir()) / f"vault-backup-{stamp}-fix.zip"
    # full vault (including .obsidian), skip .git only
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for p in ROOT.rglob("*"):
            if p.is_dir():
                continue
            r = p.relative_to(ROOT).as_posix()
            if r == ".git" or r.startswith(".git/"):
                continue
            z.write(p, r)
    return dest


def add_bullets(body: str, stems: list[str], eol: str) -> str:
    """Append `- [[stem]]` bullets to the end of ## 相关 (create the section if absent)."""
    if not stems:
        return body
    lines = body.splitlines()
    hi = None
    for i, line in enumerate(lines):
        if line.strip() == "## 相关":
            hi = i
    if hi is None:
        text = body.rstrip()
        return text + eol + eol + "## 相关" + eol + eol + eol.join(f"- [[{s}]]" for s in stems) + eol
    end = len(lines)
    for i in range(hi + 1, len(lines)):
        if re.match(r"^#{1,2}\s+", lines[i]):
            end = i
            break
    last = end - 1
    while last > hi and lines[last].strip() == "":
        last -= 1
    new_lines = [f"- [[{s}]]" for s in stems]
    lines[last + 1:last + 1] = new_lines
    return eol.join(lines) + (eol if body.endswith("\n") else "")


def clean_related_bullets(body: str, note_rel: str, by_path, by_stem, by_alias, eol: str):
    """Normalise path-style bullets and drop duplicate bullets inside ## 相关."""
    lines = body.splitlines()
    hi = None
    for i, line in enumerate(lines):
        if line.strip() == "## 相关":
            hi = i
    if hi is None:
        return body, 0, 0
    end = len(lines)
    for i in range(hi + 1, len(lines)):
        if re.match(r"^#{1,2}\s+", lines[i]):
            end = i
            break
    changed_paths = 0
    removed_dups = 0
    seen = set()
    out = lines[: hi + 1]
    for line in lines[hi + 1:end]:
        m = re.match(r"^(\s*-\s+)\[\[([^\[\]]+)\]\]\s*$", line)
        if not m:
            out.append(line)
            continue
        inner = m.group(2)
        head = re.split(r"(?<!\\)\|", inner, maxsplit=1)[0].split("#", 1)[0].strip()
        resolved, _ = resolve_target(head, by_path, by_stem, by_alias)
        new_inner = Path(resolved).stem if resolved else inner
        if new_inner != inner:
            changed_paths += 1
            line = m.group(1) + f"[[{new_inner}]]"
        key = resolved or new_inner
        if key in seen:
            removed_dups += 1
            continue
        seen.add(key)
        out.append(line)
    out.extend(lines[end:])
    return eol.join(out) + (eol if body.endswith("\n") else ""), changed_paths, removed_dups


def main(argv=None):
    ap = argparse.ArgumentParser(description="机械修复链接（不选语义锚点、不改正文）")
    ap.add_argument("--dry-run", action="store_true", help="只显示将做的修改，不写文件")
    ap.add_argument("--no-backup", action="store_true", help="不创建 zip 备份（不推荐）")
    args = ap.parse_args(argv)

    notes, by_path, by_stem, by_alias = build_vault()
    by_rel = {n.rel: n for n in notes}

    # current resolved link graph (all links, not just 相关)
    links_by_rel = {}
    out_other = {n.rel: set() for n in notes}
    for n in notes:
        links = extract_links(n, by_path, by_stem, by_alias)
        links_by_rel[n.rel] = links
        for l in links:
            if l.resolved and l.resolved != n.rel:
                out_other[n.rel].add(l.resolved)

    # read raw text to preserve line endings
    texts = {rel: by_rel[rel].path.read_bytes().decode("utf-8") for rel in by_rel}
    eols = {rel: ("\r\n" if "\r\n" in texts[rel] else "\n") for rel in by_rel}

    # --- 1. add missing reverse links -------------------------------------
    additions = {rel: [] for rel in by_rel}  # target rel -> source stems to append
    for src, dsts in out_other.items():
        for dst in dsts:
            if src not in out_other[dst] and src not in additions[dst]:
                additions[dst].append(src)

    n_add = sum(len(v) for v in additions.values())
    will_change = sorted(rel for rel, v in additions.items() if v)
    print(f"NODES {len(notes)}  one-way edges to fix: {n_add}  in {len(will_change)} notes")
    for rel in will_change[:20]:
        print("  +", rel, "<-", ", ".join(Path(x).stem for x in additions[rel][:6]),
              ("..." if len(additions[rel]) > 6 else ""))

    # --- 2. normalize related bullets / duplicate bullets ------------------
    normalized = {}
    path_fixes = 0
    dup_fixes = 0
    for rel, text in texts.items():
        note = by_rel[rel]
        newtext, cp, dr = clean_related_bullets(text, rel, by_path, by_stem, by_alias, eols[rel])
        if cp or dr:
            normalized[rel] = newtext
            path_fixes += cp
            dup_fixes += dr
    print(f"normalize related bullets: path-style {path_fixes}, duplicates removed {dup_fixes}")

    # --- apply in memory ------------------------------------------------
    for rel, v in additions.items():
        text = texts[rel]
        if rel in normalized:
            text = normalized[rel]
        if not v:
            continue
        # get current out-neighbour set in the possibly-normalized text is same order;
        # base the dedupe on parsed current bullets + all resolved links
        stems = [Path(x).stem for x in v]
        lines = text.splitlines()
        # skip a stem if [[stem]] already appears anywhere in the body (any link)
        forbidden = {l.resolved for l in extract_links(by_rel[rel], by_path, by_stem, by_alias) if l.resolved}
        stems = [s for s in stems if s not in {Path(x).stem for x in forbidden}]
        if stems:
            text = add_bullets(text, stems, eols[rel])
        texts[rel] = text
    for rel, text in normalized.items():
        if rel not in additions or not any(additions[rel]):
            texts[rel] = text

    # --- write ----------------------------------------------------------
    actual_changed = [rel for rel in by_rel if texts[rel] != by_rel[rel].path.read_bytes().decode("utf-8")]
    print(f"files to change: {len(actual_changed)}")

    if args.dry_run:
        print("DRY RUN: no file written.")
        return 0

    if actual_changed and not args.no_backup:
        bp = make_backup()
        print("backup:", bp)

    for rel in actual_changed:
        by_rel[rel].path.write_bytes(texts[rel].encode("utf-8"))
    print(f"written {len(actual_changed)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
