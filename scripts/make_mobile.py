#!/usr/bin/env python3
"""make_mobile.py — 从桌面版生成手机适配版（幂等）。

用法:
    python3 make_mobile.py 桌面版.html 手机版.html

规则:
  - 在 </head> 前注入移动端样式块（MOBILE-CSS 标记包裹；重复运行先移除旧块，不产生重复）
  - <title> 追加（手机版）后缀（幂等）
手机版与桌面版内容永远一致：禁止手工维护两份，桌面版改完必须重新运行本脚本。
"""
import re
import sys

CSS = """
<style>
/* ============================================================
   手机适配版 · 全局生效（专为竖屏单手操作优化）
   ============================================================ */
body{font-size:16px;line-height:1.8;overflow-x:hidden}
.wrap{max-width:100%;padding:0 14px 110px}
header.hero{padding:36px 0 20px}
.hero h1{font-size:25px;line-height:1.35}
.hero .sub{font-size:13.5px}
.metrics{grid-template-columns:1fr;gap:10px}
.metric .v{font-size:26px}
section{margin-top:34px}
.sec-head h2{font-size:20px}
.sec-head .en{font-size:10.5px}
.card{padding:16px 16px}

/* 折叠条：一句话摘要隐藏，箭头加大易点 */
summary{padding:15px 16px}
summary .one{display:none}
summary .name{font-size:15.5px}
summary .arrow{font-size:14px}
.body{padding:0 16px 16px 34px;font-size:14.5px}

/* 行动卡：更大点击区 */
.action{padding:15px 14px;gap:12px}
.action input{width:24px;height:24px;margin-top:3px}
.action .t{font-size:15px}
.action .d{font-size:13.5px}

/* 检查清单表格 → 卡片式堆叠，避免横向挤压 */
.labs,.labs tbody,.labs tr,.labs td{display:block;width:100%}
.labs thead{display:none}
.labs tr{background:#FDFCF9;border:1px solid var(--line);border-radius:12px;
  padding:10px 12px;margin-bottom:10px}
.labs td{border-bottom:none;padding:5px 0;font-size:13.5px}
.labs td:first-child{padding-bottom:0}
.labs input{width:22px;height:22px}
.labs .item{font-size:14.5px}
.labs tr.done{background:#F5F1E8}

/* 网格统一单列 */
.supp,.life,.strengths,.moves,.plate-wrap,.pc-grid,.meals{grid-template-columns:1fr}
.strengths{gap:8px}
.weektpl{grid-template-columns:repeat(2,1fr);gap:6px}
.wd .wd2{font-size:11px}
.mealcarb{grid-template-columns:1fr 1fr 1fr;gap:6px}
.mc{font-size:11.5px;padding:7px 6px}
.mc b{font-size:16px}

/* 餐盘：图占满宽，按钮加大 */
.plate-wrap{gap:16px}
.plate-left svg{max-width:280px;margin:0 auto;display:block}
.ptabs button{padding:10px 18px;font-size:14.5px}
.pitem{padding:11px 0}
.pbadge{font-size:12.5px;padding:3px 11px}

/* 动作库 GIF 放大，一眼看清 */
.mgif{width:min(240px,80%)}
.move summary{padding:14px 14px}

/* 营养工具 */
.bar-row{grid-template-columns:64px 1fr 84px;font-size:13px}
.toolbtn,.printbtn{width:100%;padding:13px;font-size:15.5px;border-radius:12px}
.pc-grid input,.pc-grid select{padding:10px;font-size:15px}
.pf-row label{font-size:14.5px;padding:4px 0}

/* 时间轴 */
.timeline{padding-left:18px;margin-left:6px}
.timeline .ev::before{left:-24px}
.timeline .e{font-size:13.5px}

/* 页脚 */
footer{font-size:11.5px}

/* 目录钮：拇指热区 */
#tocFab{right:14px;bottom:16px;padding:13px 20px;font-size:15px}
#tocFab span{font-size:14.5px}
#tocPanel{right:12px;left:12px;width:auto;bottom:76px;max-height:66vh}
#tocPanel a{padding:10px 12px;font-size:15px}

/* 二级页面（如有） */
.labbody{padding:14px}
</style>
"""

BEGIN = "<!--MOBILE-CSS-BEGIN-->"
END = "<!--MOBILE-CSS-END-->"


def main():
    src_path, dst_path = sys.argv[1], sys.argv[2]
    html = open(src_path, encoding="utf-8").read()
    # 幂等：先移除旧注入块
    html = re.sub(re.escape(BEGIN) + ".*?" + re.escape(END) + r"\n?", "", html, flags=re.S)
    # 注入
    assert "</head>" in html, "缺少 </head>"
    html = html.replace("</head>", f"{BEGIN}{CSS}{END}\n</head>", 1)
    # 标题后缀（幂等）
    def retitle(m):
        t = m.group(1)
        return "<title>" + (t if t.endswith("（手机版）") else t + "（手机版）") + "</title>"
    html = re.sub(r"<title>(.*?)</title>", retitle, html, count=1)
    open(dst_path, "w", encoding="utf-8").write(html)
    print(f"OK: {dst_path} ({len(html)} bytes)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    main()
