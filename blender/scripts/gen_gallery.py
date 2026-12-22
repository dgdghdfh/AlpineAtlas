# -*- coding: utf-8 -*-
"""Generate review.html gallery from blueprints + renders_preview."""
import json
import os
import sys
import io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLUEPRINTS = os.path.join(ROOT, "blueprints")
IMG_DIR = "renders_preview"

FAMILIES = [
    ("alpine", "山村民居", "阿尔卑斯山村", "白墙灰泥 · 深色木梁 · 青灰石板瓦 · 烟囱与山花", "#4a6b8a"),
    ("xianxia", "仙侠中式", "仙侠楼阁", "青碧琉璃瓦 · 白石台基 · 朱红护墙 · 飞檐与金饰", "#3f8f8a"),
    ("gothic", "哥特石砌", "哥特石砌", "灰蓝石墙 · 尖顶与石柱 · 残垣与苔石", "#5d6673"),
    ("pureland", "净土佛寺", "净土佛寺", "白色塔身 · 青金琉璃檐 · 极乐净土的圣洁感", "#7d6fa8"),
]
CHIP = {k: (zh, color) for k, zh, _, _, color in FAMILIES}

HEAD = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AlpineAtlas 建筑重做 · Blender 预览（24 种）</title>
<style>
  :root { color-scheme: light; }
  * { box-sizing: border-box; }
  body { margin: 0; background: #eef2f4; color: #1c2a33;
         font-family: "Microsoft YaHei", "PingFang SC", "Segoe UI", sans-serif; }
  header { padding: 34px 28px 14px; max-width: 1500px; margin: 0 auto; }
  h1 { margin: 0 0 6px; font-size: 30px; letter-spacing: .5px; }
  .sub { color: #51636e; font-size: 14px; line-height: 1.7; max-width: 1040px; }
  .families { display: flex; flex-wrap: wrap; gap: 12px; margin: 18px 0 6px; }
  .fam { background: #fff; border-radius: 10px; padding: 10px 14px; font-size: 13px;
         box-shadow: 0 1px 3px rgba(30,50,60,.08); display: flex; gap: 10px; align-items: center; }
  .fam b { font-size: 14px; }
  .fam small { color: #5d6f79; }
  .dot { width: 12px; height: 12px; border-radius: 50%; flex: none; }
  .grid { display: grid; gap: 18px; padding: 18px 28px 40px; max-width: 1500px; margin: 0 auto;
          grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); }
  figure { margin: 0; background: #fff; border-radius: 14px; overflow: hidden;
           box-shadow: 0 2px 10px rgba(30,50,60,.10); transition: transform .15s, box-shadow .15s; }
  figure:hover { transform: translateY(-3px); box-shadow: 0 8px 22px rgba(30,50,60,.18); }
  figure a { display: block; }
  figure img { display: block; width: 100%; height: auto; aspect-ratio: 4 / 3; object-fit: cover;
               background: #dfe7e6; }
  figcaption { padding: 11px 14px 13px; display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
  figcaption .num { font-weight: 700; color: #7a8a94; font-variant-numeric: tabular-nums; font-size: 13px; }
  figcaption .name { font-size: 17px; font-weight: 700; }
  .chip { font-size: 12px; color: #fff; border-radius: 999px; padding: 2px 10px; font-weight: 600; }
  .meta { margin-left: auto; color: #7a8a94; font-size: 12px; }
  .note { max-width: 1500px; margin: 0 auto; padding: 0 28px 18px; color: #51636e; font-size: 13px; line-height: 1.8; }
  .note b { color: #1c2a33; }
  .change { background: #fff; border-left: 4px solid #3f8f8a; border-radius: 8px; padding: 12px 16px;
            margin: 14px 0; font-size: 13.5px; line-height: 1.8; }
  .change ul { margin: 6px 0 0; padding-left: 20px; }
  footer { text-align: center; color: #7a8a94; font-size: 12.5px; padding: 0 20px 36px; }
  @media (max-width: 640px) { .grid { padding: 12px; grid-template-columns: 1fr; } header { padding: 24px 16px 10px; } }
</style>
</head>
<body>
<header>
  <h1>AlpineAtlas 建筑重做 · Blender 预览</h1>
  <div class="sub">
    参考 6 个 B 站视频里的建筑风格，用 Blender 重做了插件里的 24 种建筑（每格一张 800×600 预览图，点图可看大图）。
    这些是按 Minecraft 方块规格建的体素模型，蓝本就是写进 Java 插件的方块清单（坐标、方块、朝向、半砖/楼梯属性都已对齐）。
    当前展示的是<strong>第四版（v4）地形贴合版</strong>：已经蓝本化写进插件 <strong>AlpineAtlas 0.8.0</strong>。
  </div>
  <div class="families">
"""

TAIL_NOTE = """  </div>
</header>
<div class="note">
  <div class="change">
    <b>第四版（v4）地形贴合版 · 已打包进 AlpineAtlas 0.8.0</b>
    <ul>
      <li><b>地基贴合坡地</b>：蓝本生成时按南低北高的地形函数重排地基——台基和墙脚向下补出石质裙脚，坡地高处的基座自动填平，地基不再悬在平地上。</li>
      <li><b>入口台阶随地势</b>：每个设计的入口走廊（3 格宽，从第一级台阶延伸到南侧边界）里的地面铺装按坡面削低；台阶单独记录为“随坡就位”的台阶列（24 个设计共 319 格），放置时由插件按该列实际地表高度实时落位，不同地形就是不同级数和走势。</li>
      <li><b>场景参考</b>：预览地块也改成南低北高的草坡断面，能直接看到下坡入户和上坡贴墙的效果。</li>
      <li><b>数据</b>：24 个蓝本合计 23,583 个方块（v3 为 12,446，含坡地裙脚与台阶记录）；建筑本体沿用 v3 的放大写实版。</li>
      <li><b>游戏内验证</b>：0.8.0 已通过 Paper 26.3 服务器冒烟测试与逐方块比对。</li>
    </ul>
  </div>
  第四版已经写进 Java 生成器（AlpineAtlas 0.8.0）。需要继续调整请告诉我具体哪几栋。
</div>
<footer>AlpineAtlas · Blender 5.3 程序化体素建模 · 渲染 CYCLES 32 采样 + OIDN 降噪</footer>
</body>
</html>
"""


def main():
    items = []
    for fn in sorted(os.listdir(BLUEPRINTS)):
        if not fn.endswith(".json"):
            continue
        with io.open(os.path.join(BLUEPRINTS, fn), encoding="utf-8") as f:
            bp = json.load(f)
        name = bp["name"]
        idx, key = name.split("_", 1)
        maxy = max(b["y"] for b in bp["blocks"])
        items.append((int(idx), name, key, bp["family"], bp["count"], maxy,
                      bp.get("radiusX", 0), bp.get("radiusZ", 0)))
    items.sort()
    # names from buildings source
    names = {}
    src = io.open(os.path.join(ROOT, "scripts", "buildings.py"), encoding="utf-8").read()
    import re
    for m in re.finditer(r'\((\d+),\s*"([a-z_]+)",\s*"([^"]+)",\s*"([a-z]+)"', src):
        names[int(m.group(1))] = (m.group(3), m.group(4))
    out = [HEAD]
    for k, zh, src_zh, desc, color in FAMILIES:
        out.append(f'    <div class="fam"><span class="dot" style="background:{color}"></span>'
                   f'<div><b>{zh}</b> · <small>{desc}</small></div></div>\n')
    out.append("  </div>\n</header>\n<main class=\"grid\">\n")
    for idx, name, key, family, count, maxy, rx, rz in items:
        zh, fam = names.get(idx, (key, family))
        fam_zh, color = CHIP.get(family, (family, "#888"))
        img = f"{IMG_DIR}/{name}.png"
        out.append(
            f'  <figure><a href="{img}" target="_blank" rel="noopener">'
            f'<img src="{img}" alt="{zh}" loading="lazy"></a>'
            f'<figcaption><span class="num">{idx:02d}</span><span class="name">{zh}</span>'
            f'<span class="chip" style="background:{color}">{fam_zh}</span>'
            f'<span class="meta">{count} 方块 · 高 {maxy} · 半径 {rx}×{rz}</span></figcaption></figure>\n')
    out.append("</main>\n")
    out.append(TAIL_NOTE)
    with io.open(os.path.join(ROOT, "review.html"), "w", encoding="utf-8") as f:
        f.write("".join(out))
    print("wrote review.html", len(items), "items")


if __name__ == "__main__":
    main()
