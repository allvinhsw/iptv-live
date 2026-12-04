#!/usr/bin/env python3
"""自动合并公开 IPTV 源，按 大洲/国家/类型 三层输出。无需第三方库。"""
import json, os, re, ssl, urllib.request
from collections import OrderedDict, defaultdict

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122 Safari/537.36"
MIRRORS = ["", "https://ghfast.top/", "https://ghproxy.net/"]
OUT = "output"
ADULT = re.compile(r"(18\+|adult|xxx|porn|erotic|playboy|brazzers|onlyfans|成人|情色|色情|裸)", re.I)

SOURCES = [
    ("fanmingming", "https://raw.githubusercontent.com/fanmingming/live/main/tv/m3u/index.m3u"),
    ("ccsh", "https://raw.githubusercontent.com/CCSH/IPTV/main/live.m3u"),
    ("guovin", "https://raw.githubusercontent.com/4yt1k/m3u-autoupdate/master/output/result.m3u"),
    ("zwc", "https://raw.githubusercontent.com/zwc456baby/iptv_alive/master/live.m3u"),
    ("u4k", "https://raw.githubusercontent.com/admin11044/iptv-1080p-4k/main/output/4k.m3u"),
    ("jams", "https://raw.githubusercontent.com/jamsluuuuu/iptv/main/china-hk-mo-tw-live.m3u"),
    ("freetv", "https://raw.githubusercontent.com/Free-TV/IPTV/master/playlist.m3u8"),
    ("iptvorg", "https://cdn.jsdelivr.net/gh/iptv-org/iptv@gh-pages/index.m3u"),
]

CONT = OrderedDict([
 ("00_国内", ["CN"]),
 ("01_港澳台", ["HK","MO","TW"]),
 ("02_亚洲", ["AF","AM","AZ","BH","BD","BT","BN","KH","CY","GE","IN","ID","IR","IQ","IL","JP","JO","KZ","KW","KG","LA","LB","MY","MV","MN","MM","NP","KP","OM","PK","PS","PH","QA","SA","SG","KR","LK","SY","TJ","TH","TL","TR","TM","AE","UZ","VN","YE","IO","CX","CC"]),
 ("03_欧洲", ["AL","AD","AT","BY","BE","BA","BG","HR","CZ","DK","EE","FI","FR","DE","GR","HU","IS","IE","IT","LV","LI","LT","LU","MT","MD","MC","ME","NL","MK","NO","PL","PT","RO","RU","SM","RS","SK","SI","ES","SE","CH","UA","GB","VA","AX","FO","GG","IM","JE","GI","XK"]),
 ("04_非洲", ["DZ","AO","BJ","BW","BF","BI","CM","CV","CF","TD","KM","CG","CD","CI","DJ","EG","GQ","ER","SZ","ET","GA","GM","GH","GN","GW","KE","LS","LR","LY","MG","MW","ML","MR","MU","MA","MZ","NA","NE","NG","RW","ST","SN","SC","SL","SO","ZA","SS","SD","TZ","TG","TN","UG","ZM","ZW","RE","SH","YT","EH"]),
 ("05_美洲", ["US","CA","MX","BR","AR","CL","CO","PE","VE","EC","UY","BO","PY","CR","CU","DO","GT","HN","SV","NI","PA","PR","JM","TT","BS","BB","AG","AI","AW","BL","BM","BQ","BZ","CW","DM","GD","GF","GP","GY","HT","KN","KY","LC","MF","MQ","MS","PM","SR","SX","TC","VC","VG","VI","FK"]),
 ("06_大洋洲", ["AU","NZ","FJ","PG","GU","AS","CK","FM","KI","MH","MP","NR","NC","NU","NF","PF","PW","PN","SB","TO","TV","VU","WF","WS","TK"]),
 ("07_国际", ["ZZ","AQ","BV","HM","TF","GS","UM"]),
])

TYPES = [("央视","央视"),("卫视","卫视"),("地方","地方"),("新闻","新闻"),("影视","影视"),
         ("体育","体育"),("少儿","少儿"),("纪录","纪录"),("音乐","音乐"),("财经","财经"),
         ("生活","生活"),("教育","教育"),("购物","购物")]
TYPE_EN = {"news":"新闻","sport":"体育","sports":"体育","movie":"影视","movies":"影视",
           "kids":"少儿","children":"少儿","documentary":"纪录","music":"音乐",
           "business":"财经","education":"教育","shopping":"购物","entertainment":"娱乐",
           "culture":"纪录","travel":"生活","lifestyle":"生活","religious":"宗教",
           "family":"综合","general":"综合","animation":"少儿"}


def fetch(url):
    for pre in MIRRORS:
        try:
            req = urllib.request.Request(pre + url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40, context=ssl._create_unverified_context()) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception:
            continue
    return ""


def parse_m3u(text):
    out = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("#EXTINF"):
            name = line.split(",", 1)[1].strip() if "," in line else ""
            attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', line))
            opts = []
            j = i + 1
            while j < len(lines) and lines[j].strip().startswith("#"):
                if lines[j].strip().startswith("#EXTVLCOPT"):
                    opts.append(lines[j].strip())
                j += 1
            if j < len(lines):
                url = lines[j].strip()
                if url.lower().startswith(("http", "rtmp")):
                    out.append((name, url, attrs.get("group-title", ""), attrs.get("tvg-id", ""), attrs.get("tvg-logo", ""), opts))
                i = j
        i += 1
    return out


def parse_txt(text):
    out, group = [], ""
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if "#genre#" in line:
            group = line.split(",")[0].strip()
            continue
        if "," not in line:
            continue
        name, url = line.split(",", 1)
        url = url.strip()
        if url.lower().startswith(("http", "rtmp")):
            out.append((name.strip(), url, group, "", "", []))
    return out


def quality(name):
    t = name.lower()
    if re.search(r"8k|4320", t): return 6
    if re.search(r"4k|uhd|2160", t): return 5
    if "超清" in name: return 4
    if re.search(r"1080|fhd|(?<![a-z0-9])hd(?![a-z0-9])|高清", t): return 3
    if "720" in t: return 2
    return 1


def nat(s):
    return [(0, int(x), "") if x.isdigit() else (1, 0, x) for x in re.split(r"(\d+)", s) if x]


def main():
    zh, en2code = {}, {}
    try:
        zh = json.loads(fetch("https://cdn.jsdelivr.net/gh/umpirsky/country-list@master/data/zh_CN/country.json"))
    except Exception as e:
        print("中文国名获取失败", e)
    try:
        for code, name in json.loads(fetch("https://cdn.jsdelivr.net/gh/umpirsky/country-list@master/data/en/country.json")).items():
            en2code[name.lower()] = code.upper()
    except Exception as e:
        print("国家表获取失败", e)
    zh.update({"HK": "中国香港", "MO": "中国澳门", "TW": "中国台湾", "ZZ": "国际频道", "UK": "英国"})

    rows = []
    for sid, url in SOURCES:
        text = fetch(url)
        if not text:
            print(f"[源] {sid} 失败")
            continue
        items = parse_txt(text) if "#genre#" in text and "#EXTINF" not in text else parse_m3u(text)
        print(f"[源] {sid} {len(items)} 条")
        rows.extend(items)

    cmap = defaultdict(list)
    for name, url, group, tvg_id, logo, opts in rows:
        if not name or ADULT.search(name) or ADULT.search(group):
            continue
        code = ""
        if tvg_id:
            m = re.search(r"\.([A-Za-z]{2})(?:@|$)", tvg_id)
            if m: code = m.group(1).upper()
        if not code:
            g = re.sub(r"\s*\(.*?\)", "", group or "").strip().lower()
            code = en2code.get(g, "")
        if not code:
            if any(k in name for k in ("CCTV", "卫视", "凤凰")): code = "CN"
            elif "香港" in name or "翡翠" in name: code = "HK"
            elif "澳门" in name: code = "MO"
            elif "台湾" in name: code = "TW"
            else:
                for k, v in en2code.items():
                    if k and k in (group or "").lower():
                        code = v; break
        code = code if code in zh else "ZZ"
        typ = "综合"
        g = (group or "").lower()
        for t, _ in TYPES:
            if t in (group or "") or t in name:
                typ = t; break
        else:
            for k, v in TYPE_EN.items():
                if k in g: typ = v; break
        cmap[(code, typ, name)].append((quality(name), url, logo, opts))

    files = defaultdict(lambda: defaultdict(list))
    for (code, typ, name), urls in cmap.items():
        uniq = {}
        for q, u, logo, opts in sorted(urls, key=lambda x: -x[0]):
            uniq.setdefault(u, (q, u, logo, opts))
        files[code][typ].append((name, list(uniq.values())))

    def slug(s): return s.replace("/", "-")

    total = 0
    for dname, codes in CONT.items():
        for code in codes:
            if code not in files: continue
            cname = zh.get(code, code)
            cdir = ("00_" if code == "CN" else "") + slug(cname)
            # 小类型（<5）并入综合，避免目录过碎
            if code != "CN":
                small = [t for t, cs in files[code].items() if len(cs) < 5 and t != "综合"]
                for t in small:
                    files[code]["综合"].extend(files[code].pop(t))
            for typ, chans in sorted(files[code].items()):
                chans.sort(key=lambda c: (-max(q for q, *_ in c[1]), nat(c[0])))
                m = ["#EXTM3U"]
                t = [f"{cname}·{typ},#genre#"]
                for name, urls in chans:
                    for q, u, logo, opts in urls:
                        lg = f' tvg-logo="{logo}"' if logo else ""
                        m.append(f'#EXTINF:-1 tvg-name="{name}"{lg} group-title="{cname}·{typ}",{name}')
                        m.extend(opts)
                        m.append(u)
                        t.append(f"{name},{u}")
                        total += 1
                path = f"{OUT}/{dname}/{cdir}/{typ}/{typ}"
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path + ".m3u", "w", encoding="utf-8") as f:
                    f.write("\n".join(m) + "\n")
                with open(path + ".txt", "w", encoding="utf-8") as f:
                    f.write("\n".join(t) + "\n")

    allm, allt = ["#EXTM3U"], []
    for code in [c for cs in CONT.values() for c in cs if c in files]:
        cname = zh.get(code, code)
        for typ, chans in sorted(files[code].items()):
            allt.append(f"{cname}·{typ},#genre#")
            for name, urls in chans:
                for q, u, logo, opts in urls:
                    lg = f' tvg-logo="{logo}"' if logo else ""
                    allm.append(f'#EXTINF:-1 tvg-name="{name}"{lg} group-title="{cname}·{typ}",{name}')
                    allm.extend(opts)
                    allm.append(u)
                    allt.append(f"{name},{u}")
    with open(f"{OUT}/全量.m3u", "w", encoding="utf-8") as f:
        f.write("\n".join(allm) + "\n")
    with open(f"{OUT}/全量.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(allt) + "\n")
    print(f"完成：{len(files)} 个国家，{total} 条线路")


if __name__ == "__main__":
    main()
