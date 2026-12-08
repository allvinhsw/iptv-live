#!/usr/bin/env python3
# 把 m3u 里的同名频道作为“多线路”插回目标清单（独立 #EXTINF 块，兼容 myTV / 影视仓 的线路列表）
import sys, re

target = sys.argv[1] if len(sys.argv) > 1 else 'verified/all_logo.m3u'
extra = sys.argv[2]
def norm(s):
    s = re.sub(r'\s+', '', s.strip())
    return s.lower()

lines = open(target, encoding='utf-8', errors='ignore').read().split('\n')
ex = open(extra, encoding='utf-8', errors='ignore').read().split('\n')

blocks, cur = [], None
for i, l in enumerate(lines):
    if l.startswith('#EXTINF'):
        cur = {'head': i, 'name': l.rsplit(',', 1)[-1].strip(), 'lines': [l]}
        blocks.append(cur)
    elif cur is not None and l.strip() and not l.startswith('#'):
        cur['lines'].append(l)
idx = {}
for b in blocks:
    idx.setdefault(norm(b['name']), b)

pairs, curhead = [], None
for l in ex:
    if l.startswith('#EXTINF'):
        curhead = l.rsplit(',', 1)[-1].strip()
    elif l.strip() and not l.startswith('#') and curhead:
        pairs.append((curhead, l.strip()))

add, miss = [], 0
for name, url in pairs:
    b = idx.get(norm(name))
    if not b:
        miss += 1
        continue
    add.append((b, ['#EXTINF' + b['lines'][0][len('#EXTINF'):], url]))

if not add:
    print('无匹配，跳过')
    sys.exit(0)

out = list(lines)
inserts = {}
for b, extra_lines in add:
    pos = b['head'] + len(b['lines'])
    inserts.setdefault(pos, []).extend(extra_lines)
for pos in sorted(inserts, reverse=True):
    out[pos:pos] = inserts[pos]
open(target, 'w', encoding='utf-8').write('\n'.join(out))
print('补线 %d 台，未匹配 %d 台，总条目 %d' % (len(add), miss, sum(1 for x in out if x.startswith('#EXTINF'))))
