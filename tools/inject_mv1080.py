#!/usr/bin/env python3
# 把 MV 组注入 cn-merged，固定放在央视频道之前
# 华语MV：阿七点歌台（1080p）
# 韩流MV：动态女团轮播房（data/mv_live_rooms.json，实测>=720p）+ NEW K-POP（1080p）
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

# 华语MV：KTV 点歌轮播（斗鱼镜像，永久入口）
block.append(('#EXTINF:-1 tvg-name="阿七点歌台" tvg-logo="" group-title="华语MV",阿七点歌台',
              'https://douyu.445569.xyz/live/3186217'))

# 韩流MV：动态拓到的女团轮播房排在前面（只在播的才挂）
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

# 韩流MV：常驻 K-Pop 频道
block.append(('#EXTINF:-1 tvg-name="NEW K-POP" tvg-logo="" group-title="韩流MV",NEW K-POP',
              'https://ads.its-newid.net/api/manifest.m3u8?ads.service_id=GB17000088V&channel_id=newid_086&tp=samsung_tvplus'))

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
