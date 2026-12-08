# -*- coding: utf-8 -*-
"""把 global/intl-extra.m3u（新增台登记表）并入主清单，并校准台标/分组/线路。
规则：同名台（严格区分大小写）已存在 -> 补缺失线路、修正空/坏台标、归到登记表分组；不存在 -> 插到目标分组末尾。幂等。"""
import re, os

EXTRA = 'global/intl-extra.m3u'
TARGETS = ['output/全量.m3u', 'verified/all_logo.m3u']
LOGO_OK = re.compile(r'^https?://[^\s"<>|]+$')


def load(path):
    ents = []
    for l in open(path, encoding='utf-8').read().split('\n'):
        if l.startswith('#EXTM3U'):
            continue
        if l.startswith('#EXTINF'):
            g = re.search(r'group-title="([^"]*)"', l)
            lo = re.search(r'tvg-logo="([^"]*)"', l)
            ents.append({'line': l, 'group': g.group(1) if g else '',
                         'logo': lo.group(1) if lo else '',
                         'name': l.rsplit(',', 1)[1].strip(), 'urls': []})
        elif l.startswith('http') and ents:
            ents[-1]['urls'].append(l.strip())
    return ents


def setattr_(line, key, val):
    pat = re.compile('%s="[^"]*"' % key)
    if pat.search(line):
        return pat.sub('%s="%s"' % (key, val), line, 1)
    m = re.search(r'tvg-name="[^"]*"', line)
    p = m.end() if m else len('#EXTINF:-1')
    return line[:p] + ' %s="%s"' % (key, val) + line[p:]


def main():
    if not os.path.exists(EXTRA):
        print('no extra')
        return
    want = load(EXTRA)
    for t in TARGETS:
        if not os.path.exists(t):
            continue
        ents = load(t)
        changed = 0
        for w in want:
            # 严格同名（大小写敏感），避免 Nasa TV(北马其顿) 被当成 NASA TV(美国)
            hits = [e for e in ents if e['name'] == w['name']]
            if not hits:
                pos = None
                for i, e in enumerate(ents):
                    if e['group'] == w['group']:
                        pos = i
                item = {'line': w['line'], 'group': w['group'], 'logo': w['logo'],
                        'name': w['name'], 'urls': list(w['urls'])}
                ents.insert(pos + 1 if pos is not None else len(ents), item)
                changed += 1
                continue
            for e in hits:
                if w['logo'] and not LOGO_OK.match(e['logo'] or ''):
                    e['line'] = setattr_(e['line'], 'tvg-logo', w['logo'])
                    e['logo'] = w['logo']
                    changed += 1
                if w['group'] and e['group'] != w['group']:
                    e['line'] = setattr_(e['line'], 'group-title', w['group'])
                    e['group'] = w['group']
                    changed += 1
            have = {u for e in hits for u in e['urls']}
            miss = [u for u in w['urls'] if u not in have]
            if miss:
                hits[0]['urls'].extend(miss)
                changed += 1
        if changed:
            out = ['#EXTM3U']
            for e in ents:
                out.append(e['line'])
                out.extend(e['urls'])
            open(t, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
        print(t, 'changed', changed)


main()
