# -*- coding: utf-8 -*-
import re, zhconv
from pypinyin import lazy_pinyin

TYPE_CN = {'卫星电视':'ws','卫视':'ws','综合频道':'zh','综合':'zh','新闻频道':'xw','新闻':'xw','财经':'cj',
 '影视':'ys','电影':'dy','少儿':'se','儿童':'se','体育':'ty','纪录':'jl','纪实':'jl','国际':'gj','音乐':'yy',
 '戏曲':'xq','都市':'ds','文旅':'ly','旅游':'ly','法制':'fz','法治':'fz','教育':'jy','公共':'gg','生活':'sh',
 '农业':'ny','科技':'kj','购物':'gw','娱乐':'yl','戏剧':'xj','资讯':'zx','文化':'wh','经济':'jj'}
TYPE_EN = {'television':'ws','tv':'ws','news':'xw','finance':'cj','business':'cj','movies':'ys','movie':'ys',
 'film':'ys','cinema':'ys','kids':'se','children':'se','sports':'ty','sport':'ty','documentary':'jl',
 'international':'gj','music':'yy','opera':'xq','city':'ds','metro':'ds','travel':'ly','education':'jy',
 'life':'sh','entertainment':'yl','economy':'jj','culture':'wh'}
DROP_PAREN = re.compile(r'(?:\d{3,4}[pi]|[0-9]+fps|not\s*24/?7|geo[- ]?blocked|h265|h264|hevc|4k|8k|uhd|fhd|hd|sd|cc|sub|dub|multi[- ]?sub)', re.I)

def canon(n):
    n = zhconv.convert(n or '', 'zh-hans')
    n = n.replace('Ⓢ',' ').replace('Ⓖ',' ').replace('Ⓝ',' ')
    n = re.sub(r'\[[^\]]*\]',' ',n)
    def paren(m):
        inner = m.group(1)
        return ' ' if DROP_PAREN.fullmatch(inner.strip()) or DROP_PAREN.fullmatch(inner.strip().lower()) else ' ' + inner + ' '
    n = re.sub(r'[\(（]([^\)）]*)[\)）]', paren, n)
    n = re.sub(r'(?i)\b(hd|uhd|fhd|sd|h265|h264|hevc)\b',' ',n)
    n = re.sub(r'高清|超清|标清|超高清|直播|备用|测试','',n)
    n = re.sub(r'(?i)^cctv[\s\-_]*(\d{1,2})\s*(\+|p)?\s*(综合|新闻|财经|综艺|中文国际|体育|赛事|电影|国防军事|电视剧|纪录|科教|戏曲|社会与法|少儿|音乐|奥林匹克|农业农村|体育赛事)?\s*台?$',
               lambda m: 'cctv' + m.group(1) + ('p' if m.group(2) in ('+','p') else ''), n)
    low = n.lower()
    for k,v in TYPE_CN.items(): low = low.replace(k, v)
    for k,v in TYPE_EN.items(): low = re.sub(r'\b%s\b'%re.escape(k), v, low)
    low = re.sub(r'\b(satellite|sat)\b','',low)
    low = low.replace('电视台','')
    low = re.sub(r'[^\w\u4e00-\u9fff]+','', low)
    low = re.sub(r'ws+','ws',low)
    if low.endswith('台') and len(low)>3: low = low[:-1]
    if low == 'dragonws': low = 'dongfangws'
    if re.search(r'[\u4e00-\u9fff]', low):
        low = ''.join(''.join(lazy_pinyin(c)) if '\u4e00'<=c<='\u9fff' else c for c in low)
    return low
