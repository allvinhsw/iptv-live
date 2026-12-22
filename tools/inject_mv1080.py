#!/usr/bin/env python3
# 把 MV 组注入 cn-merged，固定放在央视频道之前
# 华语MV / 韩流MV：仅挂动态实测房 data/mv_live_rooms.json（>=720p）；
# 常驻黑名单/广告域源（445569.xyz、its-newid.net）已剔除，待补录可靠 MV 房
import json, os, re, sys

PATH = "cn-merged/cn-merged.m3u"
OWN = {"华语MV", "韩流MV"}
DYN = "data/mv_live_rooms.json"


def g(t):
    m = re.search(r'group-title="([^"]*)"', t)
    return m.group(1) if m else ""


def esc(s):
    return s.replace('"', "'")


block = []

# 动态拓到的女团轮播房排在前面（只在播的才挂）
dyn = []
if os.path.exists(DYN):
    try:
        dyn = json.load(open(DYN))
    except Exception:
        dyn = []
for d in dyn:
    u = d.get("url", "")
    if not u or "3186217" in u:
        continue
    name = esc(d.get("name") or d.get("title", "")[:20] or "女团轮播")
    block.append((f'#EXTINF:-1 tvg-name="{name}" tvg-logo="" group-title="韩流MV",{name}', u))

# ---- 以下为写入逻辑 ----
lines = open(PATH, encoding="utf-8", errors="ignore").read().splitlines()

out = []
skip = False
for ln in lines:
    if ln.startswith("#EXTINF"):
        skip = g(ln) in OWN
    if skip:
        continue
    out.append(ln)

idx = None
for i, ln in enumerate(out):
    if ln.startswith("#EXTINF") and g(ln) == "央视频道":
        idx = i
        break
if idx is None:
    sys.exit("未找到央视频道条目，放弃注入")

ins = []
for ext, url in block:
    ins.append(ext)
    ins.append(url)

out[idx:idx] = ins
open(PATH, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print("injected", len(ins) // 2, "channels at line", idx + 1)
print("EXTINF", sum(1 for l in out if l.startswith("#EXTINF")))
