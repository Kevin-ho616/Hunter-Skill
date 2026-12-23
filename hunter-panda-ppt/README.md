# Hunter Panda PPT · 小熊美家演示文稿

为**北京小熊美家科技有限公司**（核心品牌「**熊猫系统**」，官网 `www.jiazhengye.cn`）的产品宣讲、门店数字化解决方案、OpenAPI 技术评审、行业白皮书和经营项目汇报制作原生可编辑 PowerPoint。支持按图挑选样页、保留原文保真美化现有稿件，或从业务文档与经营数据开始策划新稿。

**[按图选版](references/layout-index.md) · [可编辑 PPTX 索引](references/layout-index.pptx) · [带书签的 PDF 索引](references/layout-index.pdf) · [查看 SKILL.md](SKILL.md)**

## 一键安装与自动更新

可通过 Skills CLI 全局安装，或完整复制仓库根目录下的 `hunter-panda-ppt/` 文件夹至技能加载目录（如 `~/.agents/skills/hunter-panda-ppt`）：

```bash
npx -y skills@latest add Kevin-ho616/Hunter-Skill --skill hunter-panda-ppt -g -y
```

每次调用前会按 `SKILL.md` 运行 `python3 -B scripts/sync_github.py` 检查 `Kevin-ho616/Hunter-Skill` 主分支的 `hunter-panda-ppt/` 更新；首次核对后记录本地版本，后续有更新时自动备份至 `~/.codex/skill-backups/hunter-panda-ppt/` 并同步变更（保留本地 `.venv`），断网或冲突时保护本地稿不强覆盖。

## 品牌调性与 VI 概览

- **企业主体**：北京小熊美家科技有限公司（国家级高新技术企业、省级专精特新中小企业）
- **核心使命与愿景**：使命「科技让家政更美好」；愿景「领先的家政 SaaS 赋能平台」
- **七大产品矩阵**：熊猫系统（家政中介标准版/旗舰版）、熊猫到家云、熊猫职培云、熊猫AI课、熊猫云课堂、熊猫物保云、熊猫养老云，以及熊猫系统开放平台（OpenAPI）
- **品牌 IP 形象**：身着剪裁合体的黑色单扣商务西装与纯白领带、挥手致意的 3D 熊猫主视觉（[panda-ip-mascot.png](assets/panda-ip-mascot.png)），用于封面右侧及合作收束场景，传递专业可信又亲和温暖的数智管家形象。
- **视觉基调**：纯白主画布（`#FFFFFF`）+ 云雾浅灰（`#F5F6F9`）/ 淡竹青（`#ECFBF3`）分区 + **熊猫竹青绿**主色（`#00C560`，文字强调深竹绿 `#00823E`）+ **熊猫墨黑**（`#1A1A1A`），禁止大面积深色填充，**内页禁止添加主标题下方导语小字与页面最下方底注小字**（数据口径统一入讲者备注），兼具现代互联网 SaaS 的清爽秩序感与到家服务行业的亲和信赖感。

## 原生图形与高阶逻辑架构图生成

可直接用自然语言描述要表达的业务逻辑：
- **十类 120 种标准原生主图**：按[十类主图方法](references/native-diagrams.md)选择构图，内置[原生图形生成器](scripts/native_diagrams.py)支持[十类 120 种构图](references/native-atlas.md)（每类 12 种），默认采用纯白底、分层中性灰和熊猫竹青绿 `#00C560`。
- **2.5D/3D 高阶原生逻辑与系统架构图引擎**：内置[逻辑图基础套件](scripts/ppt_diagram_kit.py)（含专属 `panda_bamboo` 浅色品牌主题）、[自由几何雕塑引擎](scripts/design_engine.py)、[增强指南](references/logic-architecture-guide.md)及 `references/logic-diagrams/` 六册构图方法库与 [303 份实图样本索引](references/logic-diagrams/sample_index.csv)，可生成 100% 原生可编辑的分层云底座、唯一聚核中枢、平滑贝塞尔流向带、双飞轮闭环、价值屋与反套娃细线分组。

## 强制三阶段成稿质检闭环（初稿 → 质检调优 → 终稿）

每次生成演示稿均强制先输出 `_draft.pptx` 初稿，运行基于本机微软雅黑真实字宽与行高度量的版式质检门禁，主动修复紧挨、溢框、行距挤压与孤字掉行至 `0` 告警后，再输出正式终稿：

```bash
.venv/bin/python scripts/layout_audit.py "初稿_draft.pptx"
.venv/bin/python ppt-master/scripts/pptx_delivery_check.py "终稿.pptx"
```

## 可视化版式索引

**9 份样册 · 63 张可编辑样页 · 11 类汇报任务**。点击下表中的分类，查看每张样页的缩略图、标题、源文件和页码。

[![Hunter Panda PPT 版式索引总览，点击查看全部分类和原样册页码](references/layout-index/00.jpg)](references/layout-index.md)

| 汇报任务 | 适合呈现的内容 | 合订索引中的样页 |
| --- | --- | ---: |
| [01 开场与导览](references/layout-index.md#01-开场与导览) | 熊猫品牌封面、分组目录、章节过渡 | 13–18 |
| [02 正文与配色](references/layout-index.md#02-正文与配色) | 正文留白、分组要点、品牌色对比度与颜色语义 | 19–24 |
| [03 产品与终端](references/layout-index.md#03-产品与终端) | PC 后台与移动微站双端视图、产品矩阵与门店工作台 | 25–30 |
| [04 核验与案例](references/layout-index.md#04-核验与案例) | 电子简历全景、信用背调局部、保单回执与标杆客户案例 | 31–36 |
| [05 规格与选型](references/layout-index.md#05-规格与选型) | 标准版/旗舰版/集团版、到家云与物保云版本配置对照表 | 37–42 |
| [06 指标与趋势](references/layout-index.md#06-指标与趋势) | 工单折线趋势、并发柱形对比、门店增效瀑布桥图 | 43–48 |
| [07 流程与部署](references/layout-index.md#07-流程与部署) | 获客—匹配—签约流程、上线四阶段、多门店节点部署与数据流 | 49–54 |
| [08 系统架构](references/layout-index.md#08-系统架构) | 方案边界、数据风控中台、五层 AI 数字化架构与产品映射 | 55–60 |
| [09 功能与价值](references/layout-index.md#09-功能与价值) | 中台功能树、双线作业架构、泛家政产业链定位、战略价值屋 | 61–65 |
| [10 方案与决策](references/layout-index.md#10-方案与决策) | 试点与推广对照、门店数字化转型桥、优先级四象限与行动收束 | 66–70 |
| [11 项目管理](references/layout-index.md#11-项目管理) | 管理层一页摘要、跨团队上线泳道图、四周排期与 RAG 风险追踪 | 71–75 |

合订索引第 1 页是总览，第 2–12 页是分类导航。在 PowerPoint 放映模式或 PDF 阅读器中点击分类和缩略图即可前往对应样页，点样页右上角标识返回分类，点「返回总览」回到首页。

## 使用示例

- **找样页**　用 `/hunter-panda-ppt` 找一张适合对比熊猫系统标准版、旗舰版与到家云配置的表格，给出原样册和页码。
- **美化原稿**　用 `/hunter-panda-ppt` 整理这份连锁家政门店数字化方案稿。保留全部文案、价格、指标和备注，把获客、匹配、签约与中台画成可编辑架构图。
- **局部修改**　用 `/hunter-panda-ppt` 只更新第 6 页图表和内嵌工作簿中的季度签约数据，保留其他页的内容与样式。
- **策划新稿**　用 `/hunter-panda-ppt` 根据月度运营周报拟一份面向管理层的经营复盘汇报。先确认内容，再给分页稿，最后用小熊美家母版生成 PPTX。

## 样册和品牌规范

| 原生 PPTX | 页数 | 可以复用的内容 |
| --- | ---: | --- |
| [标准起稿](assets/panda-starter.pptx) | 2 | 熊猫系统封面、标准内容页母版与上线基线示例 |
| [基础正文](assets/content-examples.pptx) | 2 | 双端工作台主图、建议正文边界与留白 |
| [典型场景](assets/scenario-examples.pptx) | 15 | 产品矩阵、核验图证、趋势图表、三层架构与上线排期 |
| [版式配色](assets/layout-color-examples.pptx) | 7 | 业务环节小标题、正文、图注与小熊美家五色对比度实测 |
| [高密度内容](assets/dense-content-examples.pptx) | 6 | 版本规格表、四阶段落地、并发对比与长文分组 |
| [信息密度](assets/density-progression-examples.pptx) | 9 | 从单界面主图到五种行业云配置参数对照表 |
| [系统架构](assets/architecture-examples.pptx) | 9 | 方案边界、风控中台、泛家政产业链与五层 AI 架构 |
| [复杂内容](assets/complex-content-examples.pptx) | 6 | 复杂中台架构、宽选型表与多视图档案核验各两页 |
| [职场扩展](assets/workplace-extension-examples.pptx) | 7 | 一页摘要、价值屋、跨角色泳道、增效瀑布图、转型桥与风险追踪 |

新稿以[公司母版](references/layouts.md)和[配色规范](references/layout-color.md)为准。全套使用白底或浅色分区，禁止大面积深色填充。品牌主色熊猫竹青绿 `#00C560`（文字强调 `#00823E`）用于局部焦点强调，内页右上角沿用宽 `3.40 厘米`、含「熊猫系统 · 科技让家政更美好」的官方双行透明标识。

[场景选型](references/scenario-index.md) · [24 种职场版式](references/workplace-layouts.md) · [跨页视觉规范](references/visual-system.md) · [52 条设计原则](references/rpdc-52.md) · [交付检查](references/quality.md)

## 引擎配置

内置 [PPT Master 6.6.0](references/ppt-master-engine.md)，支持多格式资料解析、原生 PPTX 无损编辑、图表与矢量图形导出，并已预置 `panda` 品牌与五页母版工作区。

若迁移至新环境缺少 `.venv`，可在技能目录中用 [uv](https://docs.astral.sh/uv/) 一键初始化：

```bash
cd "${SKILL_DIR:-$HOME/.agents/skills/hunter-panda-ppt}"
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r ppt-master/requirements.txt
.venv/bin/python ppt-master/scripts/attribution_guard.py
```

只需核对两份 PPTX 的原文、表格、工作簿、图片和备注时，可直接用 Python 3 标准库运行[核对脚本](scripts/compare_copy.py)：

```bash
python3 scripts/compare_copy.py "原稿.pptx" "排版稿.pptx"
```

[PPT Master](https://github.com/hugohe3/ppt-master) 由 Hugo He 开发，保留其 [MIT 许可](ppt-master/LICENSE)及[署名信息](ppt-master/SKILL.md)。素材来源与使用说明见[图标声明](ppt-master/templates/icons/THIRD_PARTY_NOTICES.md)和[音效声明](ppt-master/templates/sounds/THIRD_PARTY_NOTICES.md)。
