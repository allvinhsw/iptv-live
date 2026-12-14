#!/usr/bin/env python3
# 扫描斗鱼镜像频道表，找正在直播的「女团 / Kpop MV」轮播房，实测分辨率后写 data/mv_live_rooms.json
import json, re, subprocess, os
from concurrent.futures import ThreadPoolExecutor

SRC = "https://douyu.445569.xyz/"
KEY = ("女团", "kpop", "韩舞", "mv点播", "mv 轮播", "音乐mv", "mv点歌")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36"
OUT = "data/mv_live_rooms.json"
MAX = 2  # 韩流MV 组里最多挂几间动态房


def fetch():
    return subprocess.run(["curl", "-s", "-A", UA, "--max-time", "40", SRC],
                          capture_output=True, text=True).stdout


def parse(txt):
    lines = txt.splitlines()
    out = []
    for i, l in enumerate(lines):
        if not l.startswith("#EXTINF"):
            continue
        m = re.search(r'tvg-id="douyu:(\d+)"\s*,\s*(.+)$', l)
        if not m:
            continue
        rid, title = m.group(1), m.group(2).strip()
        low = title.lower()
        if not any(k in low for k in KEY):
            continue
        url = None
        for j in range(i + 1, min(i + 4, len(lines))):
            if lines[j].startswith("http"):
                url = lines[j].strip()
                break
        if url:
            out.append({"id": rid, "title": title, "url": url})
    return out


def clean_name(t):
    # “主播-【节目名】…” → 取节目名
    parts = re.split(r"[-—－]", t, maxsplit=1)
    name = parts[-1] if len(parts) > 1 else t
    name = re.sub(r"[【\[]([^】\]]*)[】\]]", lambda m: m.group(1) if len(m.group(1)) <= 14 else "", name)
    name = re.sub(r"\s+", " ", name).strip(" -—，,。!！~～")
    return name[:20] or t[:20]


def probe(c):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=width,height", "-of", "csv=p=0", c["url"]],
                           capture_output=True, text=True, timeout=35).stdout.strip().splitlines()
        if not r:
            return None
        wh = r[0].split(",")
        if len(wh) < 2:
            return None
        c["w"], c["h"] = int(wh[0]), int(wh[1])
        c["name"] = clean_name(c["title"])
        return c
    except Exception:
        return None


def main():
    cand = parse(fetch())
    print("candidates:", [(c["id"], c["title"][:24]) for c in cand])
    if not cand:
        cand = []
    ok = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for r in ex.map(probe, cand):
            if r and r.get("h", 0) >= 720:
                ok.append(r)
    ok.sort(key=lambda x: -x["h"])
    keep = ok[:MAX]
    os.makedirs("data", exist_ok=True)
    prev = []
    if os.path.exists(OUT):
        try:
            prev = json.load(open(OUT))
        except Exception:
            prev = []
    if keep:
        json.dump(keep, open(OUT, "w"), ensure_ascii=False, indent=1)
        print("found:", [(k["name"], f"{k['w']}x{k['h']}") for k in keep])
    else:
        # 本轮没拓到，但上次的房可能仍在线：保留旧的，等下轮
        print("no live room this round; keep previous", len(prev))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
