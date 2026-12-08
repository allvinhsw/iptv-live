#!/usr/bin/env python3
# 台标质量闸门：官方库优先 → 台标文件名必须与台名对得上 → 对不上一律清空
import re, sys, json, os, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from canon import canon

FM = 'https://gh-proxy.com/https://raw.githubusercontent.com/fanmingming/live/main/tv/'
FMLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fm_tv.txt')

fmk = {}
if os.path.exists(FMLIST):
    for n in open(FMLIST, encoding='utf-8'):
        n = n.strip()
        if not n:
            continue
        fmk.setdefault(canon(re.sub(r'\.png$', '', n, flags=re.I)), n)

BAD_HOST = ('aka.doubaocdn.com', 'jrys.top', '4gtv.tv', 'litv.tv', 'media-chain.com.tw',
            'epg.pw/logo', 'xn--rgv465a.top', 'vip.ffzy', 'img.picui')
TW_GROUPS = ('台湾', '香港', '澳门', '中国台湾', '中國台灣', '中國香港', '中國澳門')


def variants(n):
    v = [n]
    a = re.sub(r'(高清|超清|标清|HD|FHD|4K|8K)', '', n, flags=re.I).strip()
    if a and a != n:
        v.append(a)
    for s in ('頻道', '频道', '綜合台', '综合台', '台'):
        if n.endswith(s) and len(n) > len(s):
            v.append(n[:-len(s)])
    return list(dict.fromkeys(v))


def norm(n):
    return canon(re.sub(r'(高清|超清|标清|HD|FHD|4K|8K)', '', n, flags=re.I).strip())


def official(n):
    for v in variants(n):
        c = norm(v)
        if c in fmk:
            return FM + urllib.parse.quote(fmk[c].replace('.png', '')) + '.png'
    return None


def to_proxy(u):
    """jsdelivr / raw 台标统一改走 gh-proxy（国内可访问）"""
    if not u or u.startswith('https://gh-proxy.com/'):
        return u
    m = re.match(r'https://cdn\.jsdelivr\.net/gh/([^/]+)/([^@/]+)@([^/]+)/(.*)', u)
    if m:
        user, repo, ref, path = m.groups()
        raw = 'https://raw.githubusercontent.com/%s/%s/%s/%s' % (user, repo, ref, urllib.parse.unquote(path))
        return 'https://gh-proxy.com/' + urllib.parse.quote(raw, safe=':/')
    if u.startswith('https://raw.githubusercontent.com/'):
        return 'https://gh-proxy.com/' + urllib.parse.quote(u, safe=':/')
    return u


def fname(u):
    if not u:
        return ''
    last = u.split('?')[0].rstrip('/').split('/')[-1]
    try:
        return urllib.parse.unquote(last)
    except Exception:
        return last


def name_ok(nm, u):
    stem = re.sub(r'\.(png|jpg|jpeg|svg|webp)$', '', fname(u), flags=re.I)
    c1 = norm(nm)
    c2 = norm(stem)
    if not c2 or not c1:
        return False
    return c1 in c2 or c2 in c1


def gate(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    out, off, kept, cleared = [], 0, 0, 0
    for l in lines:
        if not l.startswith('#EXTINF'):
            out.append(l)
            continue
        nm = l.rsplit(',', 1)[-1].strip()
        g = re.search(r'group-title="([^"]*)"', l)
        grp = g.group(1) if g else ''
        m = re.search(r'tvg-logo="([^"]*)"', l)
        lg = m.group(1) if m else ''
        tw = any(k in grp for k in TW_GROUPS)
        domestic = '/' not in grp or tw

        if lg and any(b in lg for b in BAD_HOST):
            lg = ''

        o = official(nm)
        if o:
            if lg != o:
                lg = o
                off += 1
        elif lg:
            if tw and not name_ok(nm, lg):
                lg = ''
            elif domestic and 'fanmingming' not in lg and not name_ok(nm, lg) and 'wikimedia' not in lg:
                lg = ''
        if lg:
            kept += 1
        else:
            cleared += 1
        if m:
            l = re.sub(r'tvg-logo="[^"]*"', 'tvg-logo="%s"' % to_proxy(lg), l)
        out.append(l)
    open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print('%s 官方替换 %d，保留 %d，清空 %d' % (path, off, kept, cleared))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        gate(p)
