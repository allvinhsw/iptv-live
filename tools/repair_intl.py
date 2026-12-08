# -*- coding: utf-8 -*-
"""清理与校准两份主清单（幂等，可反复运行）。
1) 「阿联酎/新闻」→「阿联酋/新闻」；
2) 北马其顿 Nasa TV 误匹配恢复；
3) RTHK TV 32 旁路 host 回滚为官方；
4) 删掉 NASA TV（官方 2024-08 停播，只剩空壳）；
5) 删掉 Sky News Arabia 竖屏/OTT 线路。"""
import re, os

TARGETS = ['output/全量.m3u', 'verified/all_logo.m3u']
DROP_URL = re.compile(r'skynewsarabia\.com/(vertical|ott)/', re.I)
DROP_NAME = re.compile(r'^NASA TV$')

for t in TARGETS:
    if not os.path.exists(t):
        continue
    raw = open(t, encoding='utf-8').read().split('\n')
    out = []
    ch = 0
    i = 0
    while i < len(raw):
        l = raw[i]
        if l.startswith('#EXTINF'):
            nm = l.rsplit(',', 1)[-1].strip()
            urls = []
            j = i + 1
            while j < len(raw) and raw[j].startswith('http'):
                urls.append(raw[j]); j += 1
            if DROP_NAME.match(nm):
                ch += 1
                i = j
                continue
            keep = [u for u in urls if not DROP_URL.search(u)]
            if len(keep) != len(urls):
                ch += 1
            if urls and not keep:
                i = j
                continue
            l2 = l.replace('\u963f\u8054\u914e', '\u963f\u8054\u914b')
            l2 = l2.replace('https://rthktv31-live.akamaized.net/hls/live/2036819/RTHKTV32/master.m3u8',
                            'https://rthktv32-live.akamaized.net/hls/live/2036819/RTHKTV32/master.m3u8')
            if re.search(r'tvg-name="Nasa TV"', l2) and any('nasatv.com.mk' in u for u in urls):
                l2 = re.sub(r'\s+tvg-logo="[^"]*"', '', l2)
                l2 = re.sub(r'group-title="[^"]*"', 'group-title="\u5317\u9a6c\u5176\u987f/\u7efc\u5408"', l2)
            if l2 != l:
                ch += 1
            out.append(l2)
            out.extend(keep)
            i = j
            continue
        out.append(l)
        i += 1
    if ch:
        open(t, 'w', encoding='utf-8').write('\n'.join(out))
    print(t, 'changed', ch)
