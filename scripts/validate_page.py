#!/usr/bin/env python3
"""validate_page.py — 健康管理主页质检门③④的机器校验部分。

用法:
    python3 validate_page.py page.html \
        --forbid 某医院名 新发 恶化 \
        --expect "30–45g" "不构成诊断" \
        --circles HbA1c=15 LDL=16

检查项（全部通过才退出码 0）:
  1. HTML 标签闭合平衡（void 元素豁免）
  2. 每个 <script> 块通过 node --check
  3. id 属性无重复
  4. --forbid 词全部不存在（医院名、禁用定性词、旧称谓等）
  5. --expect 词全部存在（关键数值、声明文字等）
  6. --circles 名称=N：aria-label 含该名称的 <svg> 内 <circle> 数量等于 N
"""
import re
import subprocess
import sys
import tempfile
import os
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr"}


class Balance(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errs = [], []

    def handle_starttag(self, t, a):
        if t not in VOID:
            self.stack.append((t, self.getpos()))

    def handle_endtag(self, t):
        if t in VOID:
            return
        if self.stack and self.stack[-1][0] == t:
            self.stack.pop()
        else:
            self.errs.append(f"</{t}> 闭合不匹配 at {self.getpos()}")


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(2)
    path = args[0]
    forbid, expect, circles = [], [], {}
    i = 1
    while i < len(args):
        if args[i] == "--forbid":
            i += 1
            while i < len(args) and not args[i].startswith("--"):
                forbid.append(args[i]); i += 1
        elif args[i] == "--expect":
            i += 1
            while i < len(args) and not args[i].startswith("--"):
                expect.append(args[i]); i += 1
        elif args[i] == "--circles":
            i += 1
            while i < len(args) and not args[i].startswith("--"):
                k, v = args[i].rsplit("=", 1)
                circles[k] = int(v); i += 1
        else:
            i += 1

    html = open(path, encoding="utf-8").read()
    fails = []

    # 1. 标签平衡
    p = Balance()
    p.feed(html)
    if p.errs:
        fails.append("HTML 闭合: " + "; ".join(p.errs[:5]))
    if p.stack:
        fails.append(f"HTML 未闭合标签: {[t for t, _ in p.stack[:5]]}")

    # 2. JS 语法
    for n, s in enumerate(re.findall(r"<script>(.*?)</script>", html, re.S)):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
            f.write(s); tmp = f.name
        r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
        os.unlink(tmp)
        if r.returncode != 0:
            fails.append(f"script#{n} 语法错误: {r.stderr[:200]}")

    # 3. id 唯一
    ids = re.findall(r'id="([^"]+)"', html)
    dup = {x for x in ids if ids.count(x) > 1}
    if dup:
        fails.append(f"id 重复: {sorted(dup)}")

    # 4/5. 禁用词 / 必含词
    for w in forbid:
        if w in html:
            fails.append(f"禁用词仍存在: {w!r} (出现 {html.count(w)} 次)")
    for w in expect:
        if w not in html:
            fails.append(f"必含内容缺失: {w!r}")

    # 6. 图表点数
    for name, n in circles.items():
        m = re.search(
            r'<svg[^>]*aria-label="[^"]*' + re.escape(name) + r'[^"]*"[^>]*>(.*?)</svg>',
            html, re.S)
        if not m:
            fails.append(f"找不到 aria-label 含 {name!r} 的 svg")
        else:
            c = m.group(1).count("<circle")
            if c != n:
                fails.append(f"图表 {name!r} 数据点 {c} 个，应为 {n} 个")

    if fails:
        print("FAIL")
        for f in fails:
            print(" -", f)
        sys.exit(1)
    print(f"PASS: {path}（标签平衡/JS/id/禁用词 {len(forbid)}/必含 {len(expect)}/图表 {len(circles)}）")


if __name__ == "__main__":
    main()
