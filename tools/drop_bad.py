#!/usr/bin/env python3
# 清脏线路，但**不删频道**：即使某台所有线路都是脏线，也保留台名（线路清空）
import sys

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
out, i, dropped, emptied = [], 0, 0, 0
while i < len(lines):
    l = lines[i]
    if l.startswith('#EXTINF'):
        j = i + 1
        urls = []
        while j < len(lines) and lines[j].strip() and not lines[j].startswith('#'):
            urls.append(lines[j]); j += 1
        keep = [u for u in urls if not any(b in u for b in BAD)]
        dropped += len(urls) - len(keep)
        if urls and not keep:
            emptied += 1
        out.append(l); out.extend(keep)
        i = j
        continue
    out.append(l); i += 1
open(PATH, 'w', encoding='utf-8').write('\n'.join(out))
print('清脏线路 %d 条，频道保留（线路清空 %d 个），共 %d 条' % (dropped, emptied, sum(1 for x in out if x.startswith('#EXTINF'))))
