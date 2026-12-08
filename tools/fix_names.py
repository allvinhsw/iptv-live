# -*- coding: utf-8 -*-
"""国外频道台名去中文翻译 + 把「国际频道」桶里混入的国内台归位。
幂等：改过的名字不会重复改；不删减任何线路。
"""
import re, os

RENAME = {
    'CNN国际新闻台': 'CNN International', 'CNN头条新闻台(HLN)': 'HLN', 'Fox新闻': 'Fox News Channel',
    'NHK新闻资讯台': 'NHK WORLD JAPAN', '日本-NHK World-Japan': 'NHK WORLD JAPAN', '日本-NHK综合': 'NHK G',
    '日本-FNN': 'FNN', '日本FNN': 'FNN', '日本FNNプライムオンライン': 'FNN',
    '日本-MBS新闻': 'MBS NEWS', '日本MBS新闻': 'MBS NEWS',
    '日本-Weathernews': 'Weathernews', '日本Weathernews': 'Weathernews',
    '日本-日视NEWS': '日テレNEWS24', '日本日视NEWS': '日テレNEWS24', '日テレNEWS': '日テレNEWS24',
    '日本-日本电视台': '日本テレビ', '日本-富士电视台': 'フジテレビ', '日本-朝日电视台': 'テレビ朝日',
    '日本-东京电视台': 'テレビ東京', '日本-购物频道': '日本テレショップ',
    '日本NHK WorldJapan': 'NHK WORLD JAPAN',
    '新加坡-CNA': 'CNA', '新加坡国际': 'CNA', '新加坡CNA': 'CNA', '新加坡': 'CNA',
    '韩国-Arirang TV': 'Arirang TV', '韩国Arirang TV': 'Arirang TV', '韩国EBS少儿': 'EBS Kids',
    '泰国ASTVNews1': 'ASTV News 1',
    '半岛电视台': 'Al Jazeera العربية', '半岛新闻': 'Al Jazeera English',
    'VOA美国之音': 'VOA', 'Asian Food Network亚洲美食频道': 'Asian Food Network',
    'CinemaWorld频道': 'CinemaWorld', 'Discovery科学台(Science)': 'Discovery Science',
    'HGTV居家乐活频道': 'HGTV', 'LiveABC互动英语频道': 'LiveABC',
    '朝鲜中央台': '조선중앙텔레비죤',
    '亞洲旅遊': '亞洲旅遊台', '亞洲旅遊HD': '亞洲旅遊台 HD', '亚洲旅游台': '亞洲旅遊台',
    '緯來日本HD': '緯來日本台 HD', '緯來日本': '緯來日本台', '纬来日本台': '緯來日本台',
}

CN_GROUPS = ('中国·', '央视频道', '卫视频道', '台湾', '香港', '澳门', '安徽', '北京', '天津', '上海', '重庆',
             '河北', '山西', '内蒙古', '辽宁', '吉林', '黑龙江', '江苏', '浙江', '福建', '江西', '山东', '河南',
             '湖北', '湖南', '广东', '广西', '海南', '四川', '贵州', '云南', '西藏', '陕西', '甘肃', '青海',
             '宁夏', '新疆', '其它频道', '移动专网')
PROV = ['安徽', '北京', '天津', '上海', '重庆', '河北', '山西', '内蒙古', '辽宁', '吉林', '黑龙江', '江苏',
        '浙江', '福建', '江西', '山东', '河南', '湖北', '湖南', '广东', '广西', '海南', '四川', '贵州',
        '云南', '西藏', '陕西', '甘肃', '青海', '宁夏', '新疆', '台湾', '香港', '澳门']
KEY = {'风云足球': '央视频道', '风云音乐': '央视频道', '风云剧场': '央视频道', '风云篮球': '央视频道',
       '第一财经': '上海', '哈哈炫动': '上海', '优漫卡通': '江苏',
       'CHC动作电影': '中国·影视', 'CHC家庭影院': '中国·影视', 'CHC影迷电影': '中国·影视',
       '美亚电影': '中国·影视', '影迷数位电影': '中国·影视', '影迷数位纪实': '中国·纪实'}

DOM = re.compile(r'(卫视|衛視|央视|CCTV|咪咕|体育|影院|剧场|电影_|解说_|B站|斗鱼|虎牙|DJ|新闻综合|都市|公共|科教|影视)')


def is_cn_group(g):
    return any(g == p or g.startswith(p) for p in CN_GROUPS)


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
    name2g = {}
    for l in lines:
        if not l.startswith('#EXTINF'):
            continue
        g = re.search(r'group-title="([^"]*)"', l)
        if not g or not is_cn_group(g.group(1)):
            continue
        name2g.setdefault(l.rsplit(',', 1)[1].strip(), g.group(1))
    out = []
    ren = moved = 0
    for l in lines:
        if l.startswith('#EXTINF'):
            g = re.search(r'group-title="([^"]*)"', l)
            gn = g.group(1) if g else ''
            nm = l.rsplit(',', 1)[1].strip()
            if (('/' in gn) or ('·' in gn)) and not is_cn_group(gn) and nm in RENAME:
                new = RENAME[nm]
                l = l.rsplit(',', 1)[0] + ',' + new
                l = re.sub(r'tvg-name="[^"]*"', 'tvg-name="%s"' % new, l, count=1)
                nm = new
                ren += 1
            if gn.startswith('国际'):
                tgt = ''
                if nm in name2g:
                    tgt = name2g[nm]
                elif re.search(r'[\u4e00-\u9fff]', nm):
                    for pv in PROV:
                        if nm.startswith(pv):
                            tgt = '中国·卫视' if '卫视' in nm else pv
                            break
                    if not tgt:
                        for kw, gp in KEY.items():
                            if nm.startswith(kw):
                                tgt = gp
                                break
                    if not tgt and DOM.search(nm):
                        tgt = regroup(nm)
                if tgt:
                    l = re.sub(r'group-title="[^"]*"', 'group-title="%s"' % tgt, l, count=1)
                    moved += 1
            out.append(l)
            continue
        out.append(l)
    open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print(path, 'renamed', ren, 'regrouped', moved)


process('output/全量.m3u')
process('verified/all_logo.m3u')
