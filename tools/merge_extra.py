# -*- coding: utf-8 -*-
"""把 global/intl-extra.m3u（新增台登记表）静默并入主清单。
规则：已存在同名台则跳过；同台名+同地址不重复；插到目标分组末尾；幂等。"""
import re, os

EXTRA = 'global/intl-extra.m3u'
TARGETS = ['output/全量.m3u', 'verified/all_logo.m3u']


def parse(path):
    ents = []
    for l in open(path, encoding='utf-8').read().split('\n'):
        if l.startswith('#EXTM3U'):
            continue
        if l.startswith('#EXTINF'):
            g = re.search(r'group-title="([^"]*)"', l)
            ents.append({'line': l, 'group': g.group(1) if g else '', 'name': l.rsplit(',', 1)[1].strip(), 'urls': []})
        elif l.startswith('http') and ents:
            ents[-1]['urls'].append(l.strip())
    return ents


def main():
    if not os.path.exists(EXTRA):
        print('no extra')
        return
    want = parse(EXTRA)
    for t in TARGETS:
        if not os.path.exists(t):
            continue
        ents = parse(t)
        have = {(e['name'], u) for e in ents for u in e['urls']}
        names = {e['name'] for e in ents}
        added = 0
        for w in want:
            if w['name'] in names:
                continue
            urls = [u for u in w['urls'] if (w['name'], u) not in have]
            if not urls:
                continue
            if '/' in w['group'] and not any(e['group'] == w['group'] for e in ents):
                pass
            pos = None
            for i, e in enumerate(ents):
                if e['group'] == w['group']:
                    pos = i
            item = {'line': w['line'], 'group': w['group'], 'name': w['name'], 'urls': urls}
            if pos is None:
                ents.append(item)
            else:
                ents.insert(pos + 1, item)
            names.add(w['name'])
            added += 1
        if added:
            out = ['#EXTM3U']
            for e in ents:
                out.append(e['line'])
                out.extend(e['urls'])
            open(t, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
        print(t, 'added', added)


main()
