#!/usr/bin/env python3
# 生成「华语MV / 韩语MV / 日语MV」点播清单（B站 720P 合流直链，带 Referer）
# 由 .github/workflows/mv-refresh.yml 每 2 小时调用一次
import json, subprocess, time, sys, re, hashlib
import urllib.parse as up

MIXIN = [46,47,18,2,53,8,23,32,15,50,10,31,58,3,45,35,27,43,5,49,33,9,42,19,29,28,14,39,12,38,41,13,37,48,7,16,24,55,40,61,26,17,0,1,60,51,30,4,22,25,54,21,56,59,6,63,57,62,11,36,20,34,44,52]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36"
REF = "https://www.bilibili.com/"

ARTISTS = {
 "华语MV": ["蔡依林 MV","王心凌 MV","萧亚轩 MV","S.H.E MV","张惠妹 MV","邓紫棋 MV","杨丞琳 MV",
           "BY2 MV","SING女团 MV","孟美岐 MV","鞠婧祎 MV","宋茜 MV","张靓颖 MV","周笔畅 MV",
           "李宇春 MV","SNH48 MV","火箭少女101 MV","徐怀钰 MV","容祖儿 MV","Twins MV"],
 "韩语MV": ["BLACKPINK MV","TWICE MV","IVE MV","aespa MV","LE SSERAFIM MV","ITZY MV","(G)I-DLE MV",
           "NewJeans MV","Red Velvet MV","少女时代 MV","2NE1 MV","T-ara MV","Apink MV","MAMAMOO MV",
           "宣美 MV","泫雅 MV","请夏 MV","NMIXX MV","STAYC MV","Kep1er MV","GFRIEND MV","AOA MV",
           "EXID MV","Sistar MV","Miss A MV","Girls Day MV","Oh My Girl MV","Dreamcatcher MV"],
 "日语MV": ["乃木坂46 MV","櫻坂46 MV","日向坂46 MV","AKB48 MV","Perfume MV","安室奈美惠 MV",
           "滨崎步 MV","ももいろクローバーZ","BABYMETAL MV","XG MV","MISAMO MV","HKT48","NMB48","日系MV"],
}
BAD = re.compile(r'(翻跳|翻唱|教程|教学|reaction|解说|合集|串烧|混剪|剪辑|盘点|排行|预告|花絮|vlog|cos|宅舞|分解|慢速)')
CAP = 65

def raw(url, ref=REF):
    try:
        return subprocess.run(["curl","-s","-A",UA,"-e",ref,"--max-time","20",url], capture_output=True, text=True).stdout
    except Exception:
        return ""

def jget(url, ref=REF):
    try:
        return json.loads(raw(url, ref))
    except Exception:
        return {}

def wbi():
    nav = jget("https://api.bilibili.com/x/web-interface/nav")
    w = (nav.get("data") or {}).get("wbi_img") or {}
    if not w:
        return None, None
    k = w["img_url"].rsplit("/",1)[1].split(".")[0] + w["sub_url"].rsplit("/",1)[1].split(".")[0]
    mk = "".join(k[i] for i in MIXIN)[:32]
    spi = (jget("https://api.bilibili.com/x/frontend/finger/spi").get("data") or {})
    ck = "buvid3=%s; buvid4=%s" % (spi.get("b_3",""), spi.get("b_4","").replace("/","%2F"))
    return mk, ck

def sign(p, mk):
    p = dict(p); p["wts"] = str(int(time.time()))
    q = "&".join("%s=%s" % (k, up.quote(str(p[k]), safe="")) for k in sorted(p))
    return q + "&w_rid=" + hashlib.md5((q + mk).encode()).hexdigest()

def dur2s(t):
    try:
        p = [int(x) for x in str(t).split(":")]
        while len(p) < 3:
            p.insert(0, 0)
        return p[0]*3600 + p[1]*60 + p[2]
    except Exception:
        return 0

def search(kw, mk, ck):
    q = sign({"search_type":"video","keyword":kw,"page":1,"page_size":30}, mk)
    d = jget("https://api.bilibili.com/x/web-interface/wbi/search/type?" + q, "https://search.bilibili.com/")
    return (d.get("data") or {}).get("result") or []

def resolve(c):
    pl = jget("https://api.bilibili.com/x/player/pagelist?bvid=%s" % c["bvid"])
    d = pl.get("data") or []
    if not d:
        return None
    pu = jget("https://api.bilibili.com/x/player/playurl?bvid=%s&cid=%s&qn=64&fnval=1" % (c["bvid"], d[0]["cid"]))
    du = (pu.get("data") or {}).get("durl") or []
    if not du:
        return None
    c["url"] = du[0]["url"]
    return c

def clean(t):
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'[【\[][^】\]]{0,20}[】\]]', '', t).strip()
    return re.sub(r'\s+', ' ', t)[:44]

def main():
    mk, ck = wbi()
    if not mk:
        print("wbi failed")
        return 1
    # 关键字交错排列，避免限流时后面的分组全空
    queues = {g: list(v) for g, v in ARTISTS.items()}
    order = []
    while any(queues.values()):
        for g in queues:
            if queues[g]:
                order.append((g, queues[g].pop(0)))
    cands = {g: [] for g in ARTISTS}
    seen = set()
    fail_streak = 0
    for grp, kw in order:
        items = search(kw, mk, ck)
        if not items:
            fail_streak += 1
            time.sleep(4 if fail_streak < 4 else 15)
            if fail_streak >= 6:
                mk, ck = wbi() or (mk, ck)
                fail_streak = 0
            items = search(kw, mk, ck)
        else:
            fail_streak = 0
        for it in items:
            bv = it.get("bvid"); t = re.sub(r'<[^>]+>', '', it.get("title",""))
            s = dur2s(it.get("duration",""))
            if not bv or bv in seen or not (100 <= s <= 420) or BAD.search(t):
                continue
            seen.add(bv)
            cands[grp].append({"bvid": bv, "title": t, "play": it.get("play") or 0})
        time.sleep(0.9)
    lines = ["#EXTM3U"]
    total = 0
    for grp in ARTISTS:
        arr = sorted(cands[grp], key=lambda x: -x["play"])[:CAP]
        ok = 0
        for c in arr:
            r = resolve(c)
            if not r:
                continue
            lines += ['#EXTINF:-1 group-title="%s",%s' % (grp, clean(r["title"])),
                      '#EXTVLCOPT:http-referrer=https://www.bilibili.com/',
                      r["url"]]
            ok += 1
            total += 1
            time.sleep(0.08)
        print(grp, len(cands[grp]), "->", ok, flush=True)
    if total < 30:
        print("too few:", total)
        return 1
    open("mv/mv_library.m3u", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("total", total)
    return 0

if __name__ == "__main__":
    sys.exit(main())
