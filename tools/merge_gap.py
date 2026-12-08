import sys, re, json, urllib.request, urllib.parse

TARGET = "verified/all_logo.m3u"
LOGO = "https://www.xn--rgv465a.top/tvlogo/{}.png"


def parse(text):
    head, blocks, cur = [], [], None
    for line in text.split("\n"):
        if line.startswith("#EXTM3U"):
            head.append(line.strip())
        elif line.startswith("#EXTINF"):
            cur = {"ext": line, "urls": []}
            blocks.append(cur)
        elif line.startswith("http"):
            if cur is None:
                cur = {"ext": None, "urls": []}
                blocks.append(cur)
            cur["urls"].append(line.strip())
    return head, blocks


def info(ext):
    name = ext.rsplit(",", 1)[-1].strip()
    g = re.search(r'group-title="([^"]*)"', ext)
    logo = re.search(r'tvg-logo="([^"]*)"', ext)
    return name, (g.group(1) if g else ""), (logo.group(1) if logo else "")


def main(path):
    _, new_blocks = parse(open(path, encoding="utf-8").read())
    head, blocks = parse(open(TARGET, encoding="utf-8").read())

    by_name = {}
    for b in blocks:
        if b["ext"]:
            by_name.setdefault(info(b["ext"])[0], []).append(b)

    pending = {}
    added_ch = added_url = 0
    for nb in new_blocks:
        if not nb["ext"]:
            continue
        name, group, logo = info(nb["ext"])
        ex = by_name.get(name)
        if ex:
            tgt = ex[0]
            have = [x for b in ex for x in b["urls"]]
            for u in nb["urls"]:
                if u not in have:
                    tgt["urls"].append(u)
                    have.append(u)
                    added_url += 1
            if logo and not info(tgt["ext"])[2] and 'tvg-logo' in tgt["ext"]:
                tgt["ext"] = re.sub(r'tvg-logo="[^"]*"', 'tvg-logo="%s"' % logo, tgt["ext"], count=1)
            continue
        urls = nb["urls"][:4]
        if not urls:
            continue
        ext = '#EXTINF:-1 tvg-name="%s" tvg-logo="%s" group-title="%s",%s' % (
            name, logo or LOGO.format(urllib.parse.quote(name)), group, name)
        obj = {"ext": ext, "urls": urls}
        pending.setdefault(group, []).append(obj)
        by_name[name] = [obj]
        added_ch += 1

    last_of_group = {}
    for i, b in enumerate(blocks):
        if b["ext"]:
            last_of_group[info(b["ext"])[1]] = i

    out = list(head)
    for i, b in enumerate(blocks):
        if b["ext"]:
            out.append(b["ext"])
        if b["urls"]:
            out.extend(b["urls"])
        g = info(b["ext"])[1] if b["ext"] else None
        if g is not None and last_of_group.get(g) == i and g in pending:
            for p in pending.pop(g):
                out.append(p["ext"])
                out.extend(p["urls"])
    for g, items in pending.items():
        if items:
            print("new group:", g, len(items))
        for p in items:
            out.append(p["ext"])
            out.extend(p["urls"])

    open(TARGET, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("新增台 %d / 补线 %d，总条目 %d" % (
        added_ch, added_url, sum(1 for x in out if x.startswith("#EXTINF"))))


if __name__ == "__main__":
    main(sys.argv[1])
