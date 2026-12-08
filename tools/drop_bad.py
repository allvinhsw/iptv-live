#!/usr/bin/env python3
# 清除“不是这台、根本不是电视节目”的脏线路（只删线路，不删台名以外的内容）
import sys, re

PATH = sys.argv[1] if len(sys.argv) > 1 else 'verified/all_logo.m3u'
BAD = [
    'cinerama.uz',
    'epg.pw/stream',
    'bhzz.today',
    'kds666.top',
    'cdn.163189.xyz/163189/now',
    'ls.qingting.fm',
    '91.226.96.110',
]
lines = open(PATH, encoding='utf-8').read().split('\n')
out, i, dropped, lost = [], 0, 0, 0
while i < len(lines):
    l = lines[i]
    if l.startswith('#EXTINF'):
        j = i + 1
        urls = []
        while j < len(lines) and lines[j].strip() and not lines[j].startswith('#'):
            urls.append(lines[j]); j += 1
        keep = [u for u in urls if not any(b in u for b in BAD)]
        if urls and not keep:
            lost += 1; i = j; continue
        dropped += len(urls) - len(keep)
        out.append(l); out.extend(keep)
        i = j
        continue
    out.append(l); i += 1
open(PATH, 'w', encoding='utf-8').write('\n'.join(out))
print('清脏线路 %d 条，整条丢弃 %d 条，剩 %d 条' % (dropped, lost, sum(1 for x in out if x.startswith('#EXTINF'))))
