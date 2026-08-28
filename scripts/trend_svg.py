#!/usr/bin/env python3
"""trend_svg.py — 从指标矩阵 JSON 生成趋势图 SVG（禁止手算坐标）。

用法:
    python3 trend_svg.py spec.json > chart.svg

spec.json 格式:
{
  "aria": "HbA1c趋势图",
  "y_min": 5.0, "y_max": 7.0,           // 纵轴范围（y_min 在底部）
  "y_ticks": [5.0, 6.0, 7.0],           // 纵轴刻度标签
  "thresholds": [                        // 阈值虚线，可多条
    {"v": 5.7, "label": "5.7 前期线", "color": "#B7791F"},
    {"v": 6.5, "label": "6.5 诊断线", "color": "#B23A32"}
  ],
  "points": [                            // 全部实测点，按日期升序
    {"date": "2015-08", "value": 5.6, "label": "5.6"},
    {"date": "2016-03", "value": 5.9},
    {"date": "2026-07", "value": 6.4, "label": "6.4", "color": "#B23A32", "r": 6}
  ],
  "x_tick_step_years": 2,                // 横轴年份刻度间隔，默认 2
  "note": "注：……"                     // 图内底部注释，可选
}

点字段: date=YYYY-MM(采样日期) value=数值 label=数值标注(可选)
        color=该点颜色(可选) r=半径(可选，默认4，首点4.5，末点6)
坐标映射: x 按真实日期线性 100..700；y 按 y_min..y_max 线性 250..50（viewBox 760x300）
"""
import json, sys

W, H = 760, 300
X0, X1 = 100, 700
Y_BOT, Y_TOP = 250, 50
GREEN = "#2E5E4E"
INK2 = "#5A665E"
INK = "#232B26"


def ym(s):
    y, m = s.split("-")
    return int(y) + (int(m) - 1) / 12


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    pts = spec["points"]
    assert len(pts) >= 2, "至少需要 2 个实测点"
    y_min, y_max = spec["y_min"], spec["y_max"]
    t0, t1 = ym(pts[0]["date"]), ym(pts[-1]["date"])

    def X(d):
        return round(X0 + (ym(d) - t0) / (t1 - t0) * (X1 - X0), 1)

    def Y(v):
        return round(Y_BOT - (v - y_min) / (y_max - y_min) * (Y_BOT - Y_TOP), 1)

    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{spec["aria"]}">']
    out.append(f'  <line x1="70" y1="{Y_BOT}" x2="730" y2="{Y_BOT}" stroke="#E4DED3"/>')
    out.append(f'  <line x1="70" y1="{Y_TOP}" x2="730" y2="{Y_TOP}" stroke="#E4DED3" stroke-dasharray="3 4"/>')
    for t in spec["y_ticks"]:
        out.append(f'  <text x="34" y="{Y(t)+4}" font-size="12" fill="{INK2}">{t}</text>')
    for th in spec.get("thresholds", []):
        y = Y(th["v"])
        out.append(f'  <line x1="70" y1="{y}" x2="730" y2="{y}" stroke="{th["color"]}" stroke-dasharray="6 5" stroke-width="1.5"/>')
        lx = 730 - len(th["label"]) * 11 - 8
        out.append(f'  <text x="{lx}" y="{y-8}" font-size="11" fill="{th["color"]}">{th["label"]}</text>')
    # polyline
    coords = " ".join(f"{X(p['date'])},{Y(p['value'])}" for p in pts)
    out.append(f'  <!-- {len(pts)} 个实测点: ' + " ".join(f"({p['date']},{p['value']})" for p in pts) + " -->")
    out.append(f'  <polyline points="{coords}" fill="none" stroke="{GREEN}" stroke-width="3" stroke-linejoin="round"/>')
    # circles
    for i, p in enumerate(pts):
        color = p.get("color", GREEN)
        r = p.get("r", 6 if i == len(pts) - 1 else (4.5 if i == 0 else 4))
        out.append(f'  <circle cx="{X(p["date"])}" cy="{Y(p["value"])}" r="{r}" fill="{color}"/>')
    # x year ticks
    step = spec.get("x_tick_step_years", 2)
    start_year = int(pts[0]["date"][:4])
    end_year = int(pts[-1]["date"][:4])
    out.append(f'  <g font-size="11.5" fill="{INK2}">')
    for yr in range(start_year, end_year + 1, step):
        out.append(f'    <text x="{X(str(yr)+"-01")-13}" y="272">{yr}</text>')
    out.append("  </g>")
    # value labels
    labelled = [p for p in pts if p.get("label")]
    if labelled:
        out.append(f'  <g font-size="12" font-weight="bold">')
        for p in labelled:
            color = p.get("color", INK)
            lx = min(max(X(p["date"]) - 14, 70), 700)
            ly = Y(p["value"]) - 12 if Y(p["value"]) > 80 else Y(p["value"]) + 22
            out.append(f'    <text x="{lx}" y="{ly}" fill="{color}">{p["label"]}</text>')
        out.append("  </g>")
    if spec.get("note"):
        out.append(f'  <text x="120" y="285" font-size="11.5" fill="{INK2}">{spec["note"]}</text>')
    out.append("</svg>")
    print("\n".join(out))


if __name__ == "__main__":
    main()
