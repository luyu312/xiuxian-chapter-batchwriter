#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
玄幻逐章批量续写器 · 多句段修复脚本
规则: 一行内引号外句号(。)超过1个时,保留最后一个,其余改为逗号(,)。
      标题/衔接段/固定标签/卷标行跳过。
用法:
  python fix_multi.py <文件1> [文件2 ...]            # 原地修复
  python fix_multi.py --dir <目录> --range 62 70     # 修复第62-70章
  python fix_multi.py --dry-run <文件>              # 仅预览不写
"""
import sys
import os
import argparse


def is_skip(s):
    return (
        not s
        or s.startswith("#")
        or "【衔接" in s
        or "固定标签" in s
        or s.startswith("卷")
    )


def fix_line(ln):
    if is_skip(ln.strip()):
        return ln, 0
    depth = 0
    positions = []
    for i, c in enumerate(ln):
        if c == "\u201c":
            depth += 1
        elif c == "\u201d":
            depth = max(0, depth - 1)
        elif c == "\u3002" and depth == 0:
            positions.append(i)
    if len(positions) <= 1:
        return ln, 0
    out = list(ln)
    # 保留最后一个句号,其余改逗号
    for pos in positions[:-1]:
        out[pos] = "\uff0c"
    return "".join(out), len(positions) - 1


def fix_file(path, dry_run=False):
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    total = 0
    new_lines = []
    for ln in lines:
        nl, n = fix_line(ln)
        new_lines.append(nl)
        total += n
    if total and not dry_run:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(new_lines) + "\n")
    print(f"{os.path.basename(path)}: 修复 {total} 处多句段{'(dry-run)' if dry_run else ''}")
    return total


def main():
    ap = argparse.ArgumentParser(description="多句段修复(引号外句号>1→末位保留余改逗号)")
    ap.add_argument("files", nargs="*", help=".md 文件")
    ap.add_argument("--dir", help="目录(配合 --range)")
    ap.add_argument("--range", nargs=2, type=int, metavar=("FROM", "TO"))
    ap.add_argument("--dry-run", action="store_true", help="仅预览不写入")
    args = ap.parse_args()

    files = list(args.files)
    if args.dir and args.range:
        files = [os.path.join(args.dir, f"06_正文_第{n}章.md") for n in range(args.range[0], args.range[1] + 1)]
        files = [f for f in files if os.path.exists(f)]

    if not files:
        print("未找到文件", file=sys.stderr)
        sys.exit(2)

    grand = 0
    for f in files:
        grand += fix_file(f, args.dry_run)
    print(f"\n总计修复 {grand} 处")
    sys.exit(0)


if __name__ == "__main__":
    main()
