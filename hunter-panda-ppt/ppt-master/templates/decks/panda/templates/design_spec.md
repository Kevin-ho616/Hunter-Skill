---
deck_id: panda
kind: deck
category: brand
summary: 北京小熊美家科技有限公司（熊猫系统）标准浅色演示母版工作区，覆盖封面、目录、章节过渡、标准内容页与收尾页，适用于泛家政 SaaS 产品宣讲、经营复盘、技术评审与实施交付汇报。
keywords: [小熊美家, 熊猫系统, Hunter Panda PPT, 家政SaaS, 到家服务, 企业汇报, 解决方案]
primary_color: "#00C560"
canvas_format: ppt169
canvas_width: 1280
canvas_height: 720
canvas_viewbox: "0 0 1280 720"
source_canvas_width: 1280
source_canvas_height: 720
source_viewbox: "0 0 1280 720"
replication_mode: fidelity
native_structure_mode: structured
page_count: 5
---

# 北京小熊美家（熊猫系统） — Design Specification

## I. Template Overview

| Application context | Definition |
| --- | --- |
| Recurring presentation family | 北京小熊美家公司经营汇报、熊猫系统七大产品线与行业解决方案宣讲、OpenAPI 与产研技术评审、客户成功与门店上线交付汇报 |
| Intended audiences and outcomes | 面向公司管理层、连锁家政与到家服务商户决策人、行业协会与院校伙伴、产研及实施团队；帮助听众快速把握核心判断、核查业务指标与系统闭环证据、对齐推进排期与决策 |
| Delivery and reading assumptions | 兼顾现场大屏演示与会后文档流转查阅；保持清爽留白与清晰字级阶梯，结论与统计口径同页可见 |
| Representative narrative/page roles | 覆盖品牌封面、三栏任务目录、问题驱动章节过渡、标准内容页与收尾页；正文区按材料选用 24 种职场版式与 RPDC 52 条原则验收 |

- 视觉基调源自北京小熊美家科技有限公司（`www.jiazhengye.cn`）官方 VI 视觉体系：封面采用左文右熊猫数字化 IP 的清爽浅色构图，内页以纯白画布、左上熊猫竹青绿（`#00C560`）竖线、右上「熊猫系统 · 科技让家政更美好」官方双行标识与标准三段页脚构成亲和可信、现代专业的 SaaS 视觉语言。
- 结构上分为两个可复用 Master 家族：`Panda Cover`（封面与收尾）与 `Panda Content`（目录、章节与标准正文）。

## II. Color Scheme

| Role | Color | Application |
| --- | --- | --- |
| Panda bamboo green | #00C560 | 标题左侧竖线、核心焦点框、关键数据系列与图形强调 |
| Deep bamboo text | #00823E | 白底或浅绿底上的高对比强调文字与线性焦点图标 |
| Tech blue | #1890FF | OpenAPI 数据同步、多端互联或次级对比系列 |
| Vibrant orange | #FF801A | 营销裂变、获客转化或关注级提示 |
| Deep slate | #24292E | 浅色分区上的小标题和表头粗体文字 |
| Soft mint tint | #ECFBF3 | 章节承载区、信息屋顶梁与核心共享层底色 |
| Cloud gray tint | #F5F6F9 | 中立说明模块、表格斑马纹与辅助分区 |
| Primary ink | #1A1A1A | 页标题、分组小标题与核心结论字 |
| Body & muted text | #5E5E66 / #71737D | 常规正文（`#5E5E66`）、图注表注与口径说明（`#71737D`） |
| Footer gray | #8D8E99 | 页脚官网地址、自动页码与保密字样 |
| White | #FFFFFF | 标准内容页主画布 |

全套禁止大面积深色色块。表头使用浅云灰 `#ECEEF2` 配深石板灰 `#24292E` 粗体，架构、顶梁和章节区使用淡竹青 `#ECFBF3` 配深色字，图表柱形使用浅色与主色克制搭配。不在母版画布上方保留配色色样。

## III. Typography

| Role | Font stack | Application |
| --- | --- | --- |
| Chinese title and body | `"Microsoft YaHei", "PingFang SC", Arial, sans-serif` | 封面大标题、内页标题、分组标题、正文与表格 |
| Latin label and folio | `Arial, "Microsoft YaHei", sans-serif` | 版本号、指标数值、坐标轴、网址与页码 |

- 内页标题 28 pt 粗体单行不越界，**主标题下方不排导语/副标题小字，正文区最下方不排来源/口径底注小字**（出处统一写入讲者备注）；分组标题与正文优先按 20–21 pt、15–16 pt 试排。

## IV. Signature Design Elements

- **封面与收尾（Panda Cover Master）**：全出血清爽浅色渐变与右侧熊猫数字化 IP 主视觉背景（`cover_bg.png`），左侧留足高对比浅色净空区排布主标题、副标题、署名与日期；右上角保留官方「熊猫系统 · 科技让家政更美好」双行标识（`logo_cover.png`）。
- **标准内页（Panda Content Master）**：纯白画布，左上 `x=54 y=33` 竹青绿竖线（`5×48 px`，`#00C560`），紧邻墨黑粗体标题占位符；右上 `logo_cover.png` 按原图 429∶120 等比显示（宽 3.40 厘米 × 高 0.95 厘米），右对齐正文右边界并与标题竖线垂直居中；页脚固定左下 `www.jiazhengye.cn`、居中自动页码、右下 `Panda System Confidential`。
- **去框化与克制用色**：内容区优先用留白差与细分隔线（`#E3E3E6`）组织层级，不为普通正文套厚重装饰边框或投影。

## V. Page Roster

| File | Master | Layout key | PowerPoint picker name | Visual character | Reusable slots |
| --- | --- | --- | --- | --- | --- |
| `01_cover.svg` | Panda Cover | cover | 熊猫系统 · 封面 | 熊猫数字化主视觉居右、左侧标题簇、右上官方双行标识 | 主标题、副标题、署名、日期 |
| `02_toc.svg` | Panda Content | agenda | 目录导览页 | 标准绿线页眉 + 三栏汇报任务目录 | 页面标题、三栏分组与条目、页码 |
| `03_chapter.svg` | Panda Content | section | 章节过渡页 | 标准绿线页眉 + 淡竹青底深字章节区 | 章节主题、过渡问题、章节路线、页码 |
| `04_content.svg` | Panda Content | content | 标准内容页-带标题 | 竹青绿竖线标题 + 宽幅留白开放正文区（无标题下导语与底部底注小字） | 页面标题、开放正文对象区、页码 |
| `05_ending.svg` | Panda Cover | closing | 熊猫系统 · 结束页 | 熊猫主视觉居右、左侧致谢与联络信息 | 结束标题、副标题、联系方式 |

## VI. Assets

| File | Intended usage |
| --- | --- |
| cover_bg.png | 封面与结束页全出血浅色品牌主视觉背景（1673 × 940 px） |
| logo_cover.png | 全套页面右上角「熊猫系统 · 科技让家政更美好」官方双行透明标识（429 × 120 px） |
