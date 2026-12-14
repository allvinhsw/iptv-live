#!/usr/bin/env python3
# 把 1080P 以上 MV 轮播组注入 cn-merged，固定放在央视频道之前
# 目标：华语MV / 韩流MV，全部实测 1920x1080
import re, sys

PATH = "cn-merged/cn-merged.m3u"
OWN = {"华语MV", "韩流MV"}

BLOCK = [
    ('#EXTINF:-1 tvg-name="阿七点歌台" tvg-logo="" group-title="华语MV",阿七点歌台',
     'https://douyu.445569.xyz/live/3186217'),
    ('#EXTINF:-1 tvg-name="Kpop女团点播" tvg-logo="" group-title="韩流MV",Kpop女团点播',
     'https://douyu.445569.xyz/live/329667'),
]


def g(t):
    m = re.search(r'group-title="([^"]*)"', t)
    return m.group(1) if m else ""


lines = open(PATH, encoding="utf-8", errors="ignore").read().splitlines()

# 1) 清掉本脚本负责的组（旧注入）
out = []
skip = False
for ln in lines:
    if ln.startswith("#EXTINF"):
        skip = g(ln) in OWN
    if skip:
        continue
    if ln.startswith("#") and not ln.startswith("#EXTINF"):
        # 保留其他指令，但如果属于被跳过的条目则一并丢
        if skip:
            continue
    out.append(ln)

# 2) 找到第一个央视频道条目
idx = None
for i, ln in enumerate(out):
    if ln.startswith("#EXTINF") and g(ln) == "央视频道":
        idx = i
        break
if idx is None:
    sys.exit("未找到央视频道条目，放弃注入")

block = []
for ext, url in BLOCK:
    block.append(ext)
    block.append(url)

out[idx:idx] = block

open(PATH, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print("injected", len(block) // 2, "channels at line", idx + 1)
print("EXTINF", sum(1 for l in out if l.startswith("#EXTINF")))
