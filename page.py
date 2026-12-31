# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""python page.py ROUNDS_DIR OUT_DIR : one page with every archived round of every scene, notes included"""

import sys, os, json, html
from PIL import Image

src, out = sys.argv[1:3]
os.makedirs(os.path.join(out, "img"), exist_ok=True)
S = ""
for n in sorted(os.listdir(src)):
    j = os.path.join(src, n, "rounds.json")
    if not os.path.exists(j):
        continue
    c = ""
    for r in json.load(open(j, encoding="utf-8")):
        i = Image.open(os.path.join(src, n, r["file"])).convert("RGB")
        i.thumbnail((1400, 1400))
        f = f"img/{n}-{r['n']:02d}.jpg"
        i.save(os.path.join(out, f), quality=86)
        L = "".join(f"<li>{html.escape(' '.join(w))}</li>" for w in r["lint"])
        c += (
            f"<figure><a href='{f}'><img src='{f}' width={i.width} height={i.height} loading=lazy alt='{n} {r['n']}'></a><figcaption><b>{r['n']}. {r['stage']} / {r['cam']}</b><p>{html.escape(r['note'])}</p>"
            + (
                f"<details><summary>{len(r['lint'])} 条检查提示</summary><ul>{L}</ul></details>"
                if L
                else ""
            )
            + "</figcaption></figure>"
        )
    S += f"<section><h2>{html.escape(n)}</h2><div>{c}</div></section>"
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(
    f"""<!DOCTYPE html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>过程稿</title><style>:root{{color-scheme:light dark}}body{{font:16px/1.6 "Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;margin:0 auto;max-width:1240px;padding:20px}}div{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:24px}}figure{{margin:0}}img{{width:100%;height:auto;display:block}}p{{margin:2px 0}}</style>{S}"""
)
print("wrote", os.path.join(out, "index.html"))
