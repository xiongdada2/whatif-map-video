# 第三方数据、程序库和许可

本仓库自己写的部分（代码、提示词、文档、示例剧本、示例音乐、音效）用 MIT 许可，见 [LICENSE](LICENSE)。**MIT 不覆盖下面这些第三方的东西**，它们各按自己的许可。许可是 2026 年 12 月逐个打开原包和原网页核对的。

## 仓库里直接带的

| 数据 | 文件 | 来源和许可 |
|---|---|---|
| 地形浮雕 | `engine/data/relief.jpg` | 用 AWS Terrain Tiles（Mapzen / Tilezen）的高程数据算出来的灰度图。要求署名，见下面“地形数据署名” |
| 文档里的配图 | `docs/images/` | 用本仓库的程序画的。里面用到的地图、字体、国旗、城市位置来自本页列出的来源 |
| 克什米尔范围、地名位置 | `engine/data/own.json` | 自己对照标准地图描的点，误差约 5 公里，只用来“不着色”，不能当界线用 |

## 运行 `python kit.py setup` 时才下载的

下面三样不放进仓库。`setup` 从 npm 官方仓库下载原包，核对校验码，只取里面的 JSON 数据，在你自己的电脑上生成 `engine/data/world.json`。

| 数据 | 原包 | 包上写的许可 | 要知道的 |
|---|---|---|---|
| 中国轮廓 | [echarts](https://www.npmjs.com/package/echarts) 4.9.0 | Apache-2.0，全文见 [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt) | Apache ECharts，Copyright 2017-2020 The Apache Software Foundation |
| 南海断续线、钓鱼岛、中文国名 | [@surbowl/world-geo-json-zh](https://www.npmjs.com/package/@surbowl/world-geo-json-zh) 2.1.5 | Unlicense | 说明里写明参照阿里云 DataV 的高德地图和标准地图做的。DataV 的页面写着它的数据“仅供学习和交流使用” |
| 南海岛礁的位置 | [cn-atlas](https://www.npmjs.com/package/cn-atlas) 0.1.2 | ISC（只写在 package.json 里，没有许可证全文） | 说明里写明数据来自 ruiduobao/shengshixian.com，那边的许可没有查到 |

后两样的上游来源不够清楚，所以没有直接放进仓库。要拿去做商业用途，请自己再核实一遍。

## `npm install` 和 `pip install` 装的

| 名称 | 许可 |
|---|---|
| world-atlas 2.0.2（各国轮廓） | ISC，Copyright 2013-2019 Michael Bostock；数据来自 Natural Earth，公有领域 |
| topojson-client 3.1.0 | ISC |
| polygon-clipping 0.15.7 | MIT |
| @napi-rs/canvas 1.2.1 | MIT |
| flag-icons 7.10.0（国旗） | MIT |
| all-the-cities 3.1.0（城市灯光、核对坐标） | MIT；数据来自 [GeoNames](https://www.geonames.org/)，CC BY 4.0，要求署名 |
| 字体：思源宋体、思源黑体（Noto Serif SC、Noto Sans SC）、JetBrains Mono、Saira Condensed | SIL Open Font License 1.1，通过 @expo-google-fonts 的包安装（包本身是 MIT） |
| numpy、scipy | BSD-3-Clause |
| pillow | MIT-CMU |
| ffmpeg（自己安装） | LGPL 或 GPL，带 libx264 的版本是 GPL |

## 发布片子时怎么署名

片子里用到了城市灯光和地形，可以在文案里加一句：

> 地名和城市数据：GeoNames（CC BY 4.0）。地形数据：Mapzen Terrain Tiles。

### 地形数据署名

按 [Tilezen Joerd 的署名要求](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)：

- Mapzen
- ArcticDEM terrain data DEM(s) were created from DigitalGlobe, Inc., imagery and funded under National Science Foundation awards 1043681, 1559691, and 1542736
- Australia terrain data © Commonwealth of Australia (Geoscience Australia) 2017
- Austria terrain data © offene Daten Österreichs – Digitales Geländemodell (DGM) Österreich
- Canada terrain data contains information licensed under the Open Government Licence – Canada
- Europe terrain data produced using Copernicus data and information funded by the European Union - EU-DEM layers
- Global ETOPO1 terrain data U.S. National Oceanic and Atmospheric Administration
- Mexico terrain data source: INEGI, Continental relief, 2016
- New Zealand terrain data Copyright 2011 Crown copyright (c) Land Information New Zealand and the New Zealand Government (All rights reserved)
- Norway terrain data © Kartverket
- United Kingdom terrain data © Environment Agency copyright and/or database right 2015. All rights reserved
- United States 3DEP (formerly NED) and global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey

## 中国地图的核对依据

- 对照的标准地图：外交部网站“[中国地图](https://www.mfa.gov.cn/web/ziliao_674904/zgdt/202607/t20260722_11989560.shtml)”页面，自然资源部监制，审图号 GS(2021)5447 号。那张图只用来核对，没有放进仓库。
- 画法依据：《公开地图内容表示规范》（自然资规〔2023〕2 号）和《[地图管理条例](https://www.gov.cn/zhengce/content/2015-12/14/content_10403.htm)》。
- 本仓库和用它做出来的地图**没有审图号**，不等于经过审核的地图。
