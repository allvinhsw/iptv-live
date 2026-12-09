import json, os, subprocess, urllib.request

API = "https://iptv-org.github.io/api/"

BRANDS = ["KBS","MBC","SBS","TV Asahi","Fuji TV","TV Tokyo","NTV","NHK","MediaCorp","Channel 5","Channel 8","Channel U","Suria","Vasantham","Astro","ABS-CBN","GMA","TV5","ONE","ViuTV","TVB","now TV","Cable TV","Phoenix","Eastern","CTV","TTV","FTV","PTS","SET","Sanlih","EBC","TVBS","Zee","Star Plus","Colors","Sony","Doordarshan","PTV","Geo","ARY","TRT","Rotana","CNN","BBC","HBO","Discovery","National Geographic","FOX","Bloomberg","Sky News","ESPN","MTV","Cartoon Network","Animal Planet","France 24","Al Jazeera","CNBC","Euronews","Rai","ProSieben","RTL","ZDF","ARD","Globo","Telemundo","Univision","CBS","NBC","ABC","PBS","Comedy Central","Nickelodeon","Disney","History","Travel","Food Network","HGTV","TLC","AMC","Starz","Showtime","Paramount","AXN","NRK","SVT","DR","YLE","TV4","TV2","Nova","HRT","RTS","Pink","BNT","Pro TV","TVR","BTV"]


def get(name):
    with urllib.request.urlopen(API + name, timeout=240) as r:
        return json.load(r)


def main():
    chans = get("channels.json")
    logos = get("logos.json")
    have = {}
    for l in logos:
        if l.get("in_use") and l.get("format") in ("PNG", "JPG", "JPEG"):
            have.setdefault(l["channel"], l["url"])

    rows = []
    for c in chans:
        nm = c["name"]
        pri = None
        for k, b in enumerate(BRANDS):
            if b.lower() in nm.lower():
                pri = k
                break
        if pri is None:
            continue
        if c["id"] in have:
            rows.append((pri, c["id"], nm.replace("\t", " "), have[c["id"]]))
    rows.sort()

    seen = {}
    for p, i, n, u in rows:
        if i not in seen:
            seen[i] = (i, n, u)
    out = list(seen.values())[:560]

    os.makedirs("logos", exist_ok=True)
    keep = []
    for i, n, u in out:
        p = "logos/%s.png" % i
        if os.path.exists(p) and os.path.getsize(p) > 500:
            keep.append((i, n))
            continue
        try:
            subprocess.run(["curl", "-fsSL", "-A", "Mozilla/5.0", "--retry", "3",
                            "--retry-delay", "2", "--max-time", "25", u, "-o", p],
                           check=True, timeout=40)
        except Exception:
            if os.path.exists(p):
                os.remove(p)
            continue
        if os.path.getsize(p) > 500:
            keep.append((i, n))
        else:
            os.remove(p)

    idx = {i: {"name": n, "file": "logos/%s.png" % i} for i, n in keep}
    with open("logos/index.json", "w") as f:
        json.dump(idx, f, ensure_ascii=False, indent=0)
    print("logos", len(idx))

    streams = get("streams.json")
    ids = set(idx.keys())
    lines = []
    for s in streams:
        cid = s.get("channel")
        if cid in ids and s.get("url"):
            lines.append((cid, idx[cid]["name"], s.get("quality") or "", s["url"]))
    with open("logos/streams.tsv", "w") as f:
        for cid, n, q, u in lines:
            f.write("%s\t%s\t%s\t%s\n" % (cid, n, q, u))
    print("streams", len(lines), "channels", len({x[0] for x in lines}))


if __name__ == "__main__":
    main()
