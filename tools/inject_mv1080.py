#!/usr/bin/env python3
# 把 1080P/720P 以上的 MV 轮播组注入 cn-merged，固定放在央视频道之前
# 华语MV / 韩流MV，均已实测分辨率（见注释）
import re, sys

PATH = "cn-merged/cn-merged.m3u"
OWN = {"华语MV", "韩流MV"}

BLOCK = [
    # 华语 KTV 点歌（斗鱼镜像，永久入口，1920x1080/30fps）
    ('#EXTINF:-1 tvg-name="阿七点歌台" tvg-logo="" group-title="华语MV",阿七点歌台',
     'https://douyu.445569.xyz/live/3186217'),
    # 韩流 MV 频道（FAST 源，1920x1080/30fps，无主播叠加）
    ('#EXTINF:-1 tvg-name="NEW K-POP" tvg-logo="" group-title="韩流MV",NEW K-POP',
     'https://ads.its-newid.net/api/manifest.m3u8?ads.service_id=GB17000088V&channel_id=newid_086&tp=samsung_tvplus'),
    ('#EXTINF:-1 tvg-name="Stingray Today\'s K-Pop" tvg-logo="" group-title="韩流MV",Stingray Today\'s K-Pop',
     'https://lotus.stingray.com/manifest/ose-317ads-montreal/samsungtvplus/7f580049-e104-34da-bf75-65c1708e6c1f/1790800/manifest.m3u8'),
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
