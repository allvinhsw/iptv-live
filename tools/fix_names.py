# -*- coding: utf-8 -*-
"""国外频道台名去中文翻译 + 把「国际频道」桶里混入的国内台归位到中国分组。
反复执行幂等：改过的名字不会重复改。
"""
import re, os

RENAME = {
    'CNN国际新闻台': 'CNN International',
    'CNN头条新闻台(HLN)': 'HLN',
    'Fox新闻': 'Fox News Channel',
    'NHK新闻资讯台': 'NHK WORLD JAPAN',
    '日本-NHK World-Japan': 'NHK WORLD JAPAN',
    '日本-NHK综合': 'NHK G',
    '日本-FNN': 'FNN',
    '日本-MBS新闻': 'MBS NEWS',
    '日本-Weathernews': 'Weathernews',
    '日本-日视NEWS': '日テレNEWS24',
    '日本-日本电视台': '日本テレビ',
    '日本-富士电视台': 'フジテレビ',
    '日本-朝日电视台': 'テレビ朝日',
    '日本-东京电视台': 'テレビ東京',
    '日本-购物频道': '日本テレショップ',
    '日本FNN': 'FNN',
    '日本FNNプライムオンライン': 'FNN',
    '日本MBS新闻': 'MBS NEWS',
    '日本日视NEWS': '日テレNEWS24',
    '日テレNEWS': '日テレNEWS24',
    '日本NHK WorldJapan': 'NHK WORLD JAPAN',
    '日本Weathernews': 'Weathernews',
    '新加坡-CNA': 'CNA',
    '新加坡国际': 'CNA',
    '新加坡CNA': 'CNA',
    '韩国-Arirang TV': 'Arirang TV',
    '韩国Arirang TV': 'Arirang TV',
    '韩国EBS少儿': 'EBS Kids',
    '泰国ASTVNews1': 'ASTV News 1',
    '半岛电视台': 'Al Jazeera العربية',
    '半岛新闻': 'Al Jazeera English',
    'VOA美国之音': 'VOA',
    'Asian Food Network亚洲美食频道': 'Asian Food Network',
    'CinemaWorld频道': 'CinemaWorld',
    'Discovery科学台(Science)': 'Discovery Science',
    'HGTV居家乐活频道': 'HGTV',
    'LiveABC互动英语频道': 'LiveABC',
    '朝鲜中央台': '조선중앙텔레비죤',
    '亞洲旅遊': '亞洲旅遊台',
    '亞洲旅遊HD': '亞洲旅遊台 HD',
    '亚洲旅游台': '亞洲旅遊台',
    '緯來日本HD': '緯來日本台 HD',
    '緯來日本': '緯來日本台',
    '纬来日本台': '緯來日本台',
}

DOM = re.compile(r'(卫视|衛視|央视|CCTV|咪咕|体育|影院|剧场|电影_|解说_|B站|斗鱼|虎牙|DJ|4K测试|新闻综合)')


def regroup(name):
    if '卫视' in name or '衛視' in name:
        return '中国·卫视'
    if re.search(r'CCTV|央视', name):
        return '中国·央视'
    if '咪咕' in name:
        return '中国·咪咕'
    if re.search(r'体育|运动|足球|篮球|网球|高尔夫|台球', name):
        return '中国·体育'
    if re.search(r'影院|电影|剧场|电视剧|影视', name):
        return '中国·影视'
    return '中国·综合'


def process(path):
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        print('skip', path)
        return
    lines = open(path, encoding='utf-8').read().split('\n')
    out = []
    seen = set()
    ren = moved = dup = 0
    for l in lines:
        if l.startswith('#EXTINF'):
            g = re.search(r'group-title="([^"]*)"', l)
            gname = g.group(1) if g else ''
            nm = l.rsplit(',', 1)[1].strip()
            if ('/' in gname or '·' in gname) and nm in RENAME:
                new = RENAME[nm]
                l = l.rsplit(',', 1)[0] + ',' + new
                l = re.sub(r'tvg-name="[^"]*"', 'tvg-name="%s"' % new, l, count=1)
                nm = new
                ren += 1
            if gname.startswith('国际频道') and DOM.search(nm):
                l = re.sub(r'group-title="[^"]*"', 'group-title="%s"' % regroup(nm), l, count=1)
                moved += 1
            out.append(l)
            continue
        if l.startswith('http') and out:
            name = out[-1].rsplit(',', 1)[1].strip()
            key = name + '||' + l.strip()
            if key in seen:
                dup += 1
                continue
            seen.add(key)
        out.append(l)
    open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print(path, 'renamed', ren, 'regrouped', moved, 'dedup', dup)


process('output/全量.m3u')
process('verified/all_logo.m3u')
