#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""随机抽一个「笔记里提到、但还没有自己文件」的概念。

自动从笔记正文里抽：用 jieba 分词 + 词性标注，只留名词；
用 jieba 通用词频表筛掉大众词；
再剔除已有同名文件 / title / aliases 的词。

依赖：pip install jieba

用法：
    python 本仓库/随机概念.py              # 随机抽一个
    python 本仓库/随机概念.py --seed 42    # 固定种子
    python 本仓库/随机概念.py --list       # 看候选池
    python 本仓库/随机概念.py --context    # 附带出现它的句子
    python 本仓库/随机概念.py --skip 内网  # 已懂/不写，以后不再抽到
"""

from __future__ import annotations

import argparse
import collections
import random
import re
import unicodedata
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import jieba  # noqa: E402
import jieba.posseg as pseg  # noqa: E402

jieba.setLogLevel(30)
jieba.initialize()

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {"仅本地", ".git", ".obsidian"}
SKIP_SUB = {"本仓库"}          # 元笔记不算知识内容
MIN_COUNT = 1                  # 出现 1 次也算
MIN_DOCS = 1                   # 1 篇也算
MAX_GENERAL_FREQ = 300         # jieba 词频 >300 视为大众词，排除

SKIP_FILE = ROOT / "本仓库" / "概念跳过.txt"

# 分词碎片的黑名单（jieba 切出来的、不是概念的词）
STOPWORDS = {
    "记作", "所需", "小块", "内置", "拷贝", "改动", "层级", "创建对象",
    "程序运行", "原始数据", "数据类型", "内向", "原生", "静态", "有序",
    "指向", "对应", "标签", "组件", "字段", "实例", "元素", "代码",
    # 阈值放宽后出现的主观的碎片 / 虚词
    "按段", "同域", "库变", "建库", "将类", "方将", "压暗", "余率",
    "商类", "比则", "塞进", "发出信号", "发生冲突", "干嘛", "充分利用",
    "发送给", "短期内", "主流产品", "符合要求", "间通信", "非金融",
    "解释性", "对质", "读法", "指代", "润色", "同理", "亏本", "检查和",
    "插队", "都行", "措辞", "领军", "章节", "中用", "同名", "手动",
    "矫正", "骑车", "外衣", "新字", "标的", "切块", "文件夹", "文件夹",
    "星形", "硬核", "代工", "电子化", "准", "跑步",
}


def norm(s: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", s)).lower()


def load_skip() -> set:
    """「已懂/不写」的词（一行一个，可写注释）。"""
    if not SKIP_FILE.exists():
        return set()
    out = set()
    for line in SKIP_FILE.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            out.add(s)
    return out


def load_notes():
    """返回 [(stem, body), ...]。去掉 frontmatter / 代码块 / 行内代码 / 链接。"""
    notes = []
    for p in ROOT.rglob("*.md"):
        parts = set(p.parts)
        if parts & SKIP_DIRS or parts & SKIP_SUB:
            continue
        text = p.read_text(encoding="utf-8")
        m = re.match(r"---\r?\n.*?\r?\n---\r?\n?", text, re.S)
        body = text[m.end():] if m else text
        body = re.sub(r"```.*?```", "", body, flags=re.S)
        body = re.sub(r"`[^`]*`", "", body)
        body = re.sub(r"\[\[[^\]]+\]\]", "", body)
        notes.append((p.stem, body))
    return notes


def known_names():
    """已有文件的名字：文件名 + title + aliases。"""
    names = set()
    for p in ROOT.rglob("*.md"):
        if set(p.parts) & SKIP_DIRS:
            continue
        names.add(norm(p.stem))
        text = p.read_text(encoding="utf-8")
        m = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
        if not m:
            continue
        fm = m.group(1)
        tm = re.search(r"^title:\s*(.+?)\s*$", fm, re.M)
        if tm:
            names.add(norm(tm.group(1)))
        if "aliases:" in fm:
            seg = fm.split("aliases:", 1)[1]
            for line in seg.splitlines():
                if line and not line.startswith((" ", "-")):
                    break
                mm = re.match(r"^\s*-\s*(.+?)\s*$", line)
                if mm:
                    names.add(norm(mm.group(1)))
    return names


def extract_candidates(notes, known, skip=None):
    """返回 [(term, count, docs, gf, score)]，按领域特有度排序。"""
    skip = skip or set()
    cnt = collections.Counter()
    df = collections.Counter()
    total = 0
    for stem, body in notes:
        seen = set()
        for w, flag in pseg.cut(body):
            w = w.strip()
            if len(w) < 2 or not re.search(r"[\u4e00-\u9fff]", w):
                continue
            total += 1
            if not (flag.startswith("n") or flag in ("vn", "nz")):
                continue
            cnt[w] += 1
            if w not in seen:
                df[w] += 1
                seen.add(w)

    freq_total = jieba.dt.total
    out = []
    for w, c in cnt.items():
        if c < MIN_COUNT or df[w] < MIN_DOCS:
            continue
        if w in STOPWORDS or w in skip or norm(w) in known:
            continue
        if any(w in k for k in known):
            continue
        gf = jieba.dt.FREQ.get(w, 0)
        if gf > MAX_GENERAL_FREQ:
            continue
        score = (c / total) / ((gf + 1) / freq_total)
        out.append((w, c, df[w], gf, score))
    out.sort(key=lambda x: -x[4])
    return out


def context(files, term):
    """找一个包含 term 的句子，用来给提示。"""
    pat = re.compile(re.escape(term))
    for stem, body in files:
        for line in body.splitlines():
            if pat.search(line):
                return stem, line.strip()[:160]
    return None, None


def add_skip(term: str):
    existing = load_skip()
    if term in existing:
        print(f"「{term}」已经在跳过名单里了。")
        return
    SKIP_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(SKIP_FILE, "a", encoding="utf-8") as f:
        f.write(term + "\n")
    print(f"已跳过：{term} → {SKIP_FILE.name}")


def main():
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="随机抽一个还没有文件的笔记概念（jieba 自动抽取）")
    ap.add_argument("--seed", type=int, default=None, help="随机种子")
    ap.add_argument("--list", action="store_true", help="列出候选池")
    ap.add_argument("--context", action="store_true", help="显示出现它的句子")
    ap.add_argument("--skip", metavar="词", help="已懂/不写的词：记入 概念跳过.txt，以后不再抽到")
    args = ap.parse_args()

    if args.skip:
        add_skip(args.skip.strip())
        return

    notes = load_notes()
    known = known_names()
    skip = load_skip()
    cands = extract_candidates(notes, known, skip)

    if args.list:
        print(f"候选 {len(cands)} 个（已排除跳过名单 {len(skip)} 个）：")
        for w, c, d, gf, _ in cands:
            print(f"  {w:12s} c={c:<2} 出现于 {d} 篇   gf={gf}")
        return

    if not cands:
        print("没抽到候选（阈值太严了？）")
        return

    rng = random.Random(args.seed)
    w, c, d, gf, _ = rng.choice(cands)
    print(f"抽到：{w}")
    print(f"出现 {c} 次，分布在 {d} 篇笔记")
    if args.context:
        stem, line = context(notes, w)
        if line:
            print(f"  [{stem}] {line}")


if __name__ == "__main__":
    main()
