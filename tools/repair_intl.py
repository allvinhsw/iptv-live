# -*- coding: utf-8 -*-
"""修掉新增台并入时产生的错字与误匹配，并校准线路。幂等，可反复运行。
1) 「阿联酎/新闻」→「阿联酋/新闻」；
2) 北马其顿 Nasa TV 误匹配恢复；
3) RTHK TV 32 的旁路 host（内容不对）回滚为官方地址。"""
import re, os

TARGETS = ['output/全量.m3u', 'verified/all_logo.m3u']
SWAP = [
    ('https://rthktv31-live.akamaized.net/hls/live/2036819/RTHKTV32/master.m3u8',
     'https://rthktv32-live.akamaized.net/hls/live/2036819/RTHKTV32/master.m3u8'),
]

for t in TARGETS:
    if not os.path.exists(t):
        continue
    lines = open(t, encoding='utf-8').read().split('\n')
    ch = 0
    for i, l in enumerate(lines):
        if '\u963f\u8054\u914e' in l:
            lines[i] = l.replace('\u963f\u8054\u914e', '\u963f\u8054\u914b')
            ch += 1
        for a, b in SWAP:
            if a in lines[i]:
                lines[i] = lines[i].replace(a, b)
                ch += 1
        if lines[i].startswith('#EXTINF') and re.search(r'tvg-name="Nasa TV"', lines[i]):
            nxt = lines[i + 1] if i + 1 < len(lines) else ''
            if 'nasatv.com.mk' in nxt:
                fixed = re.sub(r'\s+tvg-logo="[^"]*"', '', lines[i])
                fixed = re.sub(r'group-title="[^"]*"', 'group-title="\u5317\u9a6c\u5176\u987f/\u7efc\u5408"', fixed)
                if fixed != lines[i]:
                    lines[i] = fixed
                    ch += 1
    if ch:
        open(t, 'w', encoding='utf-8').write('\n'.join(lines))
    print(t, 'fixed', ch)
