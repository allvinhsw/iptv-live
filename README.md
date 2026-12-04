# iptv-live

自动更新的 IPTV 直播源，按「大洲 → 国家 → 频道类型」三层目录输出，4K/8K 混排并排在各类型最前。

- 每天北京时间 03:00（UTC 19:00）由 GitHub Actions 自动重建。
- 国家目录全部中文，小国单独成目录；国内单独放最前。
- 所有源均为公开仓库，仓库只做聚合、去重与分组，不含成人频道。

## 订阅地址

全量：

```
https://raw.githubusercontent.com/allvinhsw/iptv-live/main/output/全量.m3u
https://cdn.jsdelivr.net/gh/allvinhsw/iptv-live@main/output/全量.m3u
```

单个国家示例（路径按目录结构替换）：

```
https://raw.githubusercontent.com/allvinhsw/iptv-live/main/output/00_国内/00_中国/央视/央视.m3u
https://raw.githubusercontent.com/allvinhsw/iptv-live/main/output/02_亚洲/日本/综合/综合.m3u
```

目录结构：

```
output/
├── 全量.m3u / 全量.txt
├── 00_国内/00_中国/{央视,卫视,地方,新闻,影视,…}/
├── 01_港澳台/{香港,澳门,台湾}/{类型}/
├── 02_亚洲/<国家>/<类型>/
├── 03_欧洲/…
├── 04_非洲/…
├── 05_美洲/…
├── 06_大洋洲/…
└── 07_国际/
```

## 本地运行

```bash
python3 build_auto.py
```

源站随时可能失效，自动更新只保证定期重建。仅供个人测试与技术研究。
