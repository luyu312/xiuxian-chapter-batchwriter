#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
玄幻逐章批量续写器 · 直引号→弯引号修复脚本
规则: 按出现顺序,奇数次直引号(")→左弯引号“ , 偶数次→右弯引号”。
      同时处理单引号(')→‘ ’。
      已存在的弯引号原样保留(不参与配对计数)。
用法:
  python fix_quotes.py <文件1> [文件2 ...]
  python fix_quotes.py --dir <目录> --range 62 70
"""
import sys
import os
import argparse


def fix_quotes_line(ln):
    out = []
    dq = 0  # 双引号深度
    sq = 0  # 单引号深度
    for c in ln:
        if c == '"':
            out.append("\u201c" if dq % 2 == 0 else "\u201d")
            dq += 1
        elif c == "'":
            out.append("\u2018" if sq % 2 == 0 else "\u2019")
            sq += 1
        else:
            out.append(c)
    return "".join(out), dq // 2 + sq // 2


def fix_file(path):
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    total = 0
    new_lines = []
    for ln in lines:
        nl, n = fix_quotes_line(ln)
        new_lines.append(nl)
        total += n
    if total:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(new_lines) + "\n")
    print(f"{os.path.basename(path)}: 转换 {total} 对直引号")
    return total


def main():
    ap = argparse.ArgumentParser(description="直引号→弯引号配对转换")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--dir")
    ap.add_argument("--range", nargs=2, type=int, metavar=("FROM", "TO"))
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
        grand += fix_file(f)
    print(f"\n总计转换 {grand} 对")
    sys.exit(0)


if __name__ == "__main__":
    main()
