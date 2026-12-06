# iptv-live

自动更新的 IPTV 直播源，按「大洲 → 国家 → 频道类型」三层目录输出，4K/8K 混排并排在各类型最前。

| 目录 | 内容 | 更新方式 |
|---|---|---|
| `output/` | 全量新鲜源，未探活 | 每天北京时间 03:00 自动重建 |
| `verified/` | 本机（合肥）两轮探活通过的源，按实测延迟排序；含 2026-12-06 实测新增的 17 条 4K/8K 线路 | 手动导入的快照 |

- 国家目录全部中文，小国单独成目录；国内单独放最前。
- 国内另设 `00_国内/00_中国/分省/`：按 34 个省级行政区 + 全国细分，每个省一个 `<省份>.m3u`，频道名全中文、不带国家后缀，4K 混排在最前。
- 所有源均为公开仓库，仓库只做聚合、去重与分组，不含成人频道。

## 订阅地址

全量（新鲜、未探活）：

```
https://raw.githubusercontent.com/allvinhsw/iptv-live/main/output/全量.m3u
```

已验证（本机探活通过）：

```
https://raw.githubusercontent.com/allvinhsw/iptv-live/main/verified/全量.m3u
```

分省清单与示例：

```
https://raw.githubusercontent.com/allvinhsw/iptv-live/main/verified/00_国内/00_中国/分省频道清单.md
https://raw.githubusercontent.com/allvinhsw/iptv-live/main/verified/00_国内/00_中国/分省/江苏/江苏.m3u
```

单个国家示例（把 `output` 换成 `verified` 即取验证版）：

```
https://raw.githubusercontent.com/allvinhsw/iptv-live/main/output/00_国内/00_中国/央视/央视.m3u
https://raw.githubusercontent.com/allvinhsw/iptv-live/main/output/02_亚洲/日本/综合/综合.m3u
```

## 目录结构

```
output/ 或 verified/
├── 全量.m3u / 全量.txt
├── 00_国内/00_中国/{央视,卫视,综合,新闻,影视,…}/
│   └── 分省/{全国,北京,天津,…,香港,澳门,台湾}/<省>.m3u
├── 01_港澳台/{香港,澳门,台湾}/{类型}/
├── 02_亚洲/<国家>/<类型>/
├── 03_欧洲/…
├── 04_非洲/…
├── 05_美洲/…
├── 06_大洋洲/…
└── 07_国际/
```

源站随时可能失效，自动更新只保证定期重建。仅供个人测试与技术研究。
