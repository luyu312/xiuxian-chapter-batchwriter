#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
玄幻逐章批量续写器 · 硬卡线量化校验脚本
用法:
  python qc_check.py <文件1> [文件2 ...]                      # 校验单个或多个章节
  python qc_check.py --dir <目录> --pattern "06_正文_*.md"     # 校验目录下匹配的文件
  python qc_check.py --dir <目录> --range 62 70               # 校验第62-70章(需配合--dir)
  python qc_check.py --ban "一缕 一丝 如同 仿佛 带着 透着" <file>  # 自定义禁词(空格分隔)

输出每章: 汉字数/弯引号开闭/直引号/破折号/英文/多句段/禁词/对白比/命名残留
退出码: 全部OK=0, 有问题=1
"""
import re
import sys
import glob
import os
import argparse

DEFAULT_BAN = ["一缕", "一丝", "如同", "仿佛", "带着", "透着"]
# 命名残留检查项(可按项目改): 命牌旧称。门派腰牌等非命牌术语由 protect 列表保护。
DEFAULT_RESIDUAL = ["灰色玉牌", "灰玉牌"]
DEFAULT_PROTECT = ["玄字玉牌", "宗门铜牌", "玄天宗的铜牌"]  # 这些不计入残留


def protect_terms(text, protect):
    """把受保护术语替换为占位符，避免被误判为残留。"""
    mapping = {}
    for i, t in enumerate(protect):
        ph = f"\x01PROT{i}\x01"
        mapping[ph] = t
        text = text.replace(t, ph)
    return text, mapping


def restore_terms(text, mapping):
    for ph, t in mapping.items():
        text = text.replace(ph, t)
    return text


def check_file(path, ban_words, residual_words, protect_words):
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    lines = raw.splitlines()

    body = straight = qo = qc = dash = eng = multi = dlg = 0
    ban_hits = []
    mlines = []
    residual_hits = []

    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        if not s or s.startswith("#") or "【衔接" in s or "固定标签" in s or s.startswith("卷"):
            continue
        straight += ln.count('"') + ln.count("'")
        qo += ln.count("\u201c")
        qc += ln.count("\u201d")
        dlg += sum(len(m) for m in re.findall("\u201c(.*?)\u201d", ln))
        body += len(re.findall(r"[一-鿿]", ln))
        dash += ln.count("—")
        eng += len(re.findall(r"[A-Za-z]", ln))

        depth = 0
        po = 0
        for c in ln:
            if c == "\u201c":
                depth += 1
            elif c == "\u201d":
                depth = max(0, depth - 1)
            elif c == "\u3002" and depth == 0:
                po += 1
        if po > 1:
            multi += 1
            mlines.append((i, ln[:40]))

        for b in ban_words:
            if b in ln:
                ban_hits.append((b, i, ln[:24]))

        # 命名残留(受保护术语排除)
        prot, mapping = protect_terms(ln, protect_words)
        for r in residual_words:
            if r in prot:
                residual_hits.append((r, i, ln[:24]))

    ratio = dlg / body * 100 if body else 0
    name = os.path.basename(path)
    ok = (
        body >= 2000
        and qo == qc
        and straight == 0
        and dash == 0
        and eng == 0
        and multi == 0
        and not ban_hits
        and not residual_hits
    )
    print(f"{name}: 汉字={body} 弯开{qo}/闭{qc}{'' if qo==qc else '!!'} 直={straight} 破={dash} 英={eng} 多句={multi} 禁词={ban_hits if ban_hits else 'OK'} 残留={residual_hits if residual_hits else 'OK'} 对白={ratio:.1f}% => {'OK' if ok else '★问题'}")
    for m in mlines:
        print(f"    多句L{m[0]}: {m[1]}")
    return ok


def main():
    ap = argparse.ArgumentParser(description="玄幻章节硬卡线校验")
    ap.add_argument("files", nargs="*", help="待校验的 .md 文件")
    ap.add_argument("--dir", help="目录(配合 --pattern 或 --range)")
    ap.add_argument("--pattern", default="06_正文_*.md", help="文件 glob 模式")
    ap.add_argument("--range", nargs=2, type=int, metavar=("FROM", "TO"), help="章号范围(配合 --dir)")
    ap.add_argument("--ban", help="自定义禁词(空格分隔)")
    ap.add_argument("--residual", help="自定义命名残留检查项(空格分隔)")
    ap.add_argument("--protect", help="受保护术语(空格分隔,不计入残留)")
    args = ap.parse_args()

    ban_words = args.ban.split() if args.ban else DEFAULT_BAN
    residual_words = args.residual.split() if args.residual else DEFAULT_RESIDUAL
    protect_words = args.protect.split() if args.protect else DEFAULT_PROTECT

    files = list(args.files)
    if args.dir:
        if args.range:
            files = [os.path.join(args.dir, f"06_正文_第{n}章.md") for n in range(args.range[0], args.range[1] + 1)]
            files = [f for f in files if os.path.exists(f)]
        else:
            files = sorted(glob.glob(os.path.join(args.dir, args.pattern)))

    if not files:
        print("未找到待校验文件", file=sys.stderr)
        sys.exit(2)

    allok = True
    for f in files:
        if not check_file(f, ban_words, residual_words, protect_words):
            allok = False
    print("\n全量结果:", "全部通过" if allok else "存在问题需修")
    sys.exit(0 if allok else 1)


if __name__ == "__main__":
    main()
