#!/usr/bin/env python3
"""扫描 output/ 与 verified/ 下所有 m3u，生成影视仓可用的 live.json"""
import json, os, re
from urllib.parse import quote

RAW = "https://raw.githubusercontent.com/allvinhsw/iptv-live/main"


def build(root):
    if not os.path.isdir(root):
        return
    entries = []
    for dirpath, _, files in os.walk(root):
        for f in files:
            if not f.endswith(".m3u"):
                continue
            full = os.path.join(dirpath, f)
            rel = os.path.relpath(full, ".").replace(os.sep, "/")
            name = os.path.relpath(dirpath, root).replace(os.sep, "/")
            if name == ".":
                name = os.path.splitext(f)[0]
            name = re.sub(r"\d+_", "", name)
            entries.append({"name": name, "url": f"{RAW}/{quote(rel)}"})
    entries.sort(key=lambda x: (0 if x["name"].endswith("全量") else 1, x["name"]))
    with open(os.path.join(root, "live.json"), "w", encoding="utf-8") as fp:
        json.dump({"urls": entries}, fp, ensure_ascii=False, indent=2)
    print(f"{root}/live.json: {len(entries)} 个列表")


if __name__ == "__main__":
    build("output")
    build("verified")
