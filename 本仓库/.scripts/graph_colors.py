#!/usr/bin/env python3
"""Regenerate .obsidian/graph.json colour groups from the current top-level folders.

Rules encoded here match 2026-12-25's colour system:
  - one group per top-level folder, matching `path:"<folder>/"`;
  - hue = family (blue/violet foundations, red/pink programming,
    green/teal engineering, violet/magenta AI, amber/gold applied, grey private/meta);
  - a new folder gets a free fallback colour and a warning until added to PALETTE.

Usage:
    python 本仓库/.scripts/graph_colors.py
"""
from __future__ import annotations

import json
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GRAPH = ROOT / ".obsidian" / "graph.json"

# folder -> hex colour. Hues are grouped by broad area; exact shades distinguish siblings.
PALETTE = {
    # 计算机基础：冷蓝 → 紫
    "数字逻辑": "#5B8DEF",
    "计算机组成原理": "#6C7BDB",
    "计算机网络": "#35A7D8",
    "数据结构": "#2BA6A0",
    "经典算法": "#2A9C7E",
    "离散数学": "#7D78E6",
    "线性代数": "#9B72DA",
    "概率论与数理统计": "#B060C8",
    "硬件": "#628BA3",
    # 编程：红 / 粉
    "编程语言": "#E55F6A",
    "程序设计": "#DE6CA2",
    # 工程：绿 / 青
    "工程基础": "#4DAF6E",
    "Web 开发": "#3FB08C",
    "后端": "#329D9C",
    "Linux": "#86A83E",
    # AI：紫 / 品红
    "机器学习": "#9D6DE8",
    "AI 工程": "#C666DF",
    "AI 应用": "#DC5BB4",
    # 应用：琥珀 / 金
    "游戏开发": "#E0A242",
    "金融": "#CBB03D",
    # 私有 / 元数据：灰
    "仅本地": "#7F8CA3",
    "本仓库": "#A89A8A",
}

FALLBACK = [
    "#D98A6C", "#6CB8A8", "#B48BD6", "#8FBF6A", "#D6A15E",
    "#6E9BE0", "#C97C9B", "#7AB0C4", "#C2B45A", "#9888D0",
]

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def top_dirs() -> list[str]:
    return sorted(
        e.name for e in ROOT.iterdir()
        if e.is_dir() and not e.name.startswith(".")
    )


def main() -> int:
    if not GRAPH.exists():
        print("missing .obsidian/graph.json")
        return 1
    raw = GRAPH.read_text(encoding="utf-8")
    g = json.loads(raw)
    old_groups = g.get("colorGroups", [])
    old_color = {}
    for c in old_groups:
        q = c.get("query", "")
        if q.startswith('path:"') and q.endswith('/"'):
            old_color[q[6:-2]] = c.get("color", {}).get("rgb")

    present = set(top_dirs())
    # Keep the family-grouped palette order for the legend; unknown dirs go last.
    dirs = [d for d in PALETTE if d in present] + sorted(present - set(PALETTE))
    used = set()
    unknown = []
    groups = []
    for d in dirs:
        hx = PALETTE.get(d)
        if hx is None:
            unknown.append(d)
            # keep an existing colour for an unknown folder if it had one; else a free fallback
            prior = old_color.get(d)
            if prior is not None and prior not in used:
                rgb = prior
            else:
                rgb = None
                for fh in FALLBACK:
                    v = int(fh[1:], 16)
                    if v not in used:
                        rgb = v
                        break
                if rgb is None:
                    rgb = 0x888888
            hx = "#%06X" % rgb
        rgb = int(hx[1:], 16)
        used.add(rgb)
        groups.append({"query": f'path:"{d}/"', "color": {"a": 1, "rgb": rgb}})

    g["colorGroups"] = groups
    out = json.dumps(g, ensure_ascii=False, indent=2) + "\n"
    changed = out != raw
    if changed:
        GRAPH.write_text(out, encoding="utf-8")

    print(f"top-level folders: {len(dirs)} | color groups: {len(groups)} | "
          f"wrote: {'yes' if changed else 'no (already current)'}")
    if unknown:
        print("WARNING: no palette entry for:", ", ".join(unknown))
        print("  (a free fallback colour was used; add them to PALETTE and re-run)")
    print("If Obsidian's graph view is open: close and reopen it (or Ctrl+R) to pick up the new colours.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
