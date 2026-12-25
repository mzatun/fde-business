#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fde-business 构建脚本：读 manifest.json → 生成单页专题首页 index.html。

新增一篇文章只需：把 html 放进 thinking/ cases/ guides/ 之一，在 manifest 对应 items 里加一条，跑一次本脚本。
用法：
    python build.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(ROOT, "manifest.json")

CSS = """
:root{
  --bg:#f5f7fa; --card:#fff; --ink:#101827; --ink2:#3d4a5c; --ink3:#7a8899;
  --line:#e3e8ef; --blue:#1d4ed8; --blue-soft:#eef3ff; --blue-line:#c3d3f7;
  --shadow:0 1px 2px rgba(16,24,39,.05),0 10px 26px rgba(16,24,39,.07);
  --r:14px;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-size:15.5px;line-height:1.8;
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
  -webkit-font-smoothing:antialiased}
a{color:inherit}
.hero{background:linear-gradient(135deg,#0b1730 0%,#16305e 46%,#1d4ed8 100%);color:#fff;
  padding:56px 0 44px;margin-bottom:8px;position:relative;overflow:hidden}
.hero::after{content:"";position:absolute;right:-90px;top:-80px;width:420px;height:420px;border-radius:50%;
  background:radial-gradient(circle,rgba(255,255,255,.16),rgba(255,255,255,0) 66%)}
.wrap{max-width:1100px;margin:0 auto;padding:0 26px;position:relative}
.kicker{display:inline-block;font-size:12px;letter-spacing:1.2px;font-weight:600;background:rgba(255,255,255,.16);
  border:1px solid rgba(255,255,255,.3);padding:4px 12px;border-radius:99px;margin-bottom:16px}
.hero h1{font-size:32px;line-height:1.3;margin:0 0 12px;font-weight:800;letter-spacing:-.3px}
.hero p{margin:0;color:rgba(255,255,255,.93);font-size:14.6px;max-width:860px}
.hero-meta{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.hero-meta span{font-size:12.5px;background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.24);
  padding:5px 12px;border-radius:8px}
.hero-meta a{text-decoration:none;color:#fff;border-bottom:1px dashed rgba(255,255,255,.5)}
.toc{display:flex;flex-wrap:wrap;gap:10px;margin:22px 0 0}
.toc a{text-decoration:none;background:#fff;border:1px solid var(--line);border-radius:99px;
  padding:7px 16px;font-size:13.5px;color:var(--ink2);box-shadow:var(--shadow)}
.toc a:hover{border-color:var(--blue-line);color:var(--blue)}
section{margin-top:48px;scroll-margin-top:24px}
.sec-h{display:flex;align-items:flex-start;gap:14px;margin-bottom:16px}
.sec-num{flex:none;width:46px;height:46px;border-radius:12px;display:flex;align-items:center;justify-content:center;
  font-size:18px;background:#0b1730;color:#fff;font-weight:800}
.s2 .sec-num{background:var(--blue)} .s3 .sec-num{background:#0e7490}
.sec-h h2{margin:0;font-size:22px;font-weight:800;letter-spacing:-.2px;line-height:1.34}
.sec-h .sub{margin:4px 0 0;font-size:13.5px;color:var(--ink3);max-width:900px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.item{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:18px 20px;
  box-shadow:var(--shadow);display:flex;flex-direction:column;gap:8px}
.item h3{margin:0;font-size:16.4px;font-weight:800;line-height:1.45;letter-spacing:-.1px}
.item h3 a{text-decoration:none}
.item h3 a:hover{color:var(--blue)}
.item p{margin:0;font-size:13.6px;color:var(--ink2);line-height:1.76}
.item .meta{font-size:12px;color:var(--ink3);display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.item .meta .net{color:#b45309;border:1px solid #f0d9b8;background:#fdf6ec;padding:0 7px;border-radius:99px}
.item .foot{margin-top:auto;display:flex;align-items:center;justify-content:space-between;gap:10px;
  padding-top:10px;border-top:1px dashed var(--line);font-size:12.4px;color:var(--ink3)}
.open{display:inline-flex;align-items:center;gap:6px;text-decoration:none;font-weight:700;font-size:13px;
  color:#fff;background:var(--blue);padding:7px 14px;border-radius:8px;white-space:nowrap}
.open:hover{background:#1a43bb}
.discipline{background:#fff;border:1px solid var(--line);border-radius:var(--r);padding:20px 24px;
  box-shadow:var(--shadow);margin-top:44px}
.discipline h2{margin:0 0 10px;font-size:18px}
.discipline ul{margin:0;padding-left:20px;font-size:13.8px;color:var(--ink2)}
.discipline li{margin-bottom:6px}
footer{margin:40px 0 44px;font-size:13px;color:var(--ink3)}
footer .sister{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}
footer .sister a{font-size:12.8px;text-decoration:none;background:#fff;border:1px solid var(--line);
  padding:6px 12px;border-radius:99px;color:var(--ink2)}
@media(max-width:860px){.grid2,.grid3{grid-template-columns:1fr}.hero h1{font-size:26px}}
"""


def human(n):
    if n >= 1024 * 1024:
        return "%.1f MB" % (n / 1024.0 / 1024.0)
    return "%d KB" % max(1, round(n / 1024.0))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main():
    if not os.path.exists(MANIFEST):
        sys.exit("找不到 manifest.json")
    man = json.load(open(MANIFEST, encoding="utf-8"))
    cats = man["cats"]

    missing = []
    for c in cats:
        for it in c["items"]:
            if not os.path.exists(os.path.join(ROOT, c["id"], it["file"])):
                missing.append("%s/%s" % (c["id"], it["file"]))
    if missing:
        print("缺失文件，未生成：")
        for m in missing:
            print("  " + m)
        sys.exit(1)

    total_all = 0
    n_all = 0
    body = []
    for idx, c in enumerate(cats, 1):
        size = sum(os.path.getsize(os.path.join(ROOT, c["id"], it["file"])) for it in c["items"])
        total_all += size
        n_all += len(c["items"])
        cards = []
        for it in c["items"]:
            p = os.path.join(ROOT, c["id"], it["file"])
            net = '<span class="net">需联网</span>' if it.get("net") else ""
            cards.append("""
      <div class="item">
        <h3><a href="{cid}/{f}" target="_blank" rel="noopener">{t}</a></h3>
        <p>{u}</p>
        <div class="meta"><span>{meta}</span>{net}</div>
        <div class="foot"><span>{sz}</span><a class="open" href="{cid}/{f}" target="_blank" rel="noopener">打开 →</a></div>
      </div>""".format(cid=c["id"], f=it["file"], t=esc(it["title"]), u=esc(it["use"]),
                       meta=esc(it["meta"]), net=net, sz=human(os.path.getsize(p))))
        grid = "grid3" if c["id"] == "cases" else "grid2"
        body.append("""
<section class="s{n}" id="{cid}">
  <div class="sec-h">
    <div class="sec-num">{n}</div>
    <div><h2>{name} · {cnt} 篇 / {size}</h2>
    <p class="sub">{intro}</p></div>
  </div>
  <div class="{grid}">{cards}
  </div>
</section>""".format(n=idx, cid=c["id"], name=esc(c["name"]), cnt=len(c["items"]), size=human(size),
                    intro=esc(c["intro"]), grid=grid, cards="".join(cards)))

    toc = "".join('<a href="#{c}">{n} · {name} {cnt} 篇</a>'.format(c=c["id"], n=i, name=esc(c["name"]),
                                                                  cnt=len(c["items"]))
                  for i, c in enumerate(cats, 1))

    html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="FDE 业务专题库：企业数智化服务 × 本体论 × 现场诊断。{na} 篇自包含单文件，分思考文章、2.5D 诊断案例、实战指导书三个栏目，按现场用法归档。">
<title>{title} · {owner}</title>
<style>{css}</style>
</head>
<body>
<div class="hero">
  <div class="wrap">
    <div class="kicker">FDE · 企业数智化服务 × 本体论</div>
    <h1>{title}</h1>
    <p>{sub}</p>
    <div class="hero-meta">
      <span>{na} 篇自包含页面</span>
      <span>{nc} 个栏目</span>
      <span>合计 {total}</span>
      <span>纯静态 · 无需后端</span>
      <span><a href="{repo}">源码仓库</a></span>
    </div>
    <div class="toc">{toc}</div>
  </div>
</div>
<div class="wrap">
{body}

<div class="discipline">
  <h2>入库纪律：这个库怎么长</h2>
  <ul>
    <li><b>只收 html。</b>一个页面能独立打开才算入库；需要数据库、需要后端才能跑的，先做静态演示版再进。</li>
    <li><b>同一篇只留最新版。</b>语义的所有权只留一线实践版 v4.0，2027 规划只留 v2.0 最终版，年终复盘只留同行分享版，双师闭环只留国风版；旧版留在 git 历史。</li>
    <li><b>案例只收脱敏件。</b>企业名、人数、金额做替换；未脱敏的现场材料不进公开仓库。</li>
    <li><b>指导书按线取最新。</b>交付作业指导书 v3.0 + v3.1 增补配套；v1.0、v1.1 增补、业务实践 v2 等旧版不入库，避免同一句话在站上出现两个版本。</li>
    <li><b>依赖如实标注。</b>三个 2.5D 案例走 Tailwind 与 three.js 的 CDN，需联网；其余页面离线即开。</li>
  </ul>
</div>

<footer>
  <div>内容：{owner} · 更新 {updated}。{na} 篇合计 {total}，体积由构建脚本实测。文章是判断，案例是证据，指导书是照着做的那本——三者不互相替代。</div>
  <div class="sister">
    <a href="https://mzatun.github.io/">个人主页</a>
    <a href="https://github.com/mzatun/fde-business">GitHub 仓库</a>
    <a href="https://mzatun.github.io/kv-studio/">知识可视化专题库</a>
    <a href="https://mzatun.github.io/workbench-studio/">工作台专题库</a>
    <a href="https://mzatun.github.io/gee-tutorial/">GEE 遥感智能计算</a>
    <a href="https://mzatun.github.io/oge-tutorial/">OGE 开放地球引擎</a>
    <a href="https://mzatun.github.io/jyedu-gis-tutorial/">GIS 基础软件教程</a>
  </div>
</footer>
</div>
</body>
</html>
""".format(title=esc(man["site"]["title"]), sub=esc(man["site"]["subtitle"]),
           owner=esc(man["site"]["owner"]), updated=esc(man["site"]["updated"]),
           repo=esc(man["site"]["repo"]), css=CSS, body="".join(body), toc=toc,
           na=n_all, nc=len(cats), total=human(total_all))

    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
    print("门户：%d 个栏目 / %d 篇 / %s" % (len(cats), n_all, human(total_all)))


if __name__ == "__main__":
    main()
