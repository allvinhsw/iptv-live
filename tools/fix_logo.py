#!/usr/bin/env python3
# 按台名重配台标：字典优先（官网/维基图），字典没有时可选择向官方台标库取；都没有就清空（不再用别台截图）
import sys, re, json, os, urllib.parse, urllib.request, ssl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from canon import canon

PATH = sys.argv[1] if len(sys.argv) > 1 else 'verified/all_logo.m3u'
DICT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/logo_dict.json'
dic = json.load(open(DICT, encoding='utf-8')) if os.path.exists(DICT) else {}
USE_SERVICE = os.environ.get('FIXLOGO_SERVICE', '0') == '1'
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
GOOD = ('upload.wikimedia', 'i.imgur.com', 'cdn.jsdelivr.net', 'fanmingming')
BASE = 'https://ghfast.top/https://raw.githubusercontent.com/fanmingming/live/main/tv/%s.png'

def variants(n):
    v = [n]
    a = re.sub(r'(高清|超清|标清|HD|FHD|4K|8K)', '', n, flags=re.I).strip()
    if a and a != n: v.append(a)
    for s in ('頻道', '频道', '綜合台', '综合台', '台'):
        if n.endswith(s) and len(n) > len(s): v.append(n[:-len(s)])
    return list(dict.fromkeys(v))

cache = {}
def from_service(n):
    if not USE_SERVICE: return None
    if n in cache: return cache[n]
    r = None
    for v in variants(n):
        u = BASE % urllib.parse.quote(v)
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'}), timeout=6, context=ctx) as f:
                if f.status == 200 and f.read(200)[:4] == b'\x89PNG': r = u; break
        except Exception:
            pass
    cache[n] = r
    return r

lines = open(PATH, encoding='utf-8').read().split('\n')
out, done, cleared = [], 0, 0
for l in lines:
    if l.startswith('#EXTINF'):
        nm = l.rsplit(',', 1)[-1].strip()
        m = re.search(r'tvg-logo="([^"]*)"', l)
        lg = m.group(1) if m else ''
        if lg and any(g in lg for g in GOOD):
            out.append(l); continue
        new = dic.get(canon(nm)) or from_service(nm)
        if new:
            l = re.sub(r'tvg-logo="[^"]*"', 'tvg-logo="%s"' % new, l); done += 1
        elif lg:
            l = re.sub(r'tvg-logo="[^"]*"', 'tvg-logo=""', l); cleared += 1
        out.append(l); continue
    out.append(l)
open(PATH, 'w', encoding='utf-8').write('\n'.join(out))
print('重配台标 %d 条，清空 %d 条' % (done, cleared))
