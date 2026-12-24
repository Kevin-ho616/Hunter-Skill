# Hunter Panda PPT 原生逻辑与系统架构图增强指南

本模块将高阶商业演示的 **100% 原生可编辑 OOXML 逻辑与架构雕塑能力**（`scripts/ppt_diagram_kit.py`、`scripts/design_engine.py` 与 `references/logic-diagrams/` 六册构图方法库）深度整合进北京小熊美家科技有限公司（熊猫系统）VI 体系，用于显著提升业务闭环图、分层云架构图、OpenAPI 数据流转图、双飞轮耦合图、战略价值屋与转型桥页面的视觉质感。

---

## 一、核心原则：纯正 PPT 原生图形 + 去网页卡片化 + 矢量图标引领

1. **零 HTML / 零网页卡片堆砌 / 零栅格贴图**：严禁通过 HTML/CSS 渲染或用圆角矩形堆砌网页后台卡片（如大圆角框套小圆角卡 + 左侧彩条 + 满屏胶囊）。所有逻辑与架构关系优先使用**清爽直角建筑层带、无框细分割线、原生几何路径（`<a:custGeom>`）、原生矢量图标（`scripts/native_icons.py`）与精准有向连线**构建，支持在 PowerPoint 中逐个点击改字改色。
2. **克制浅色 `panda_bamboo` 品牌主题（拒绝大面积深绿横幅）**：
   - **干净纯白与极浅分区（85%–90% 面积）**：画布保持纯白 `#FFFFFF`，仅在架构分层底带或重点支柱处轻度使用淡云灰 `#F5F6F9` 或淡竹青 `#ECFBF3`（配墨黑 `#1A1A1A` 粗体字），严禁大面积深色底块、网页重阴影或满屏高饱和渐变横幅。
   - **唯一视觉聚核（≤ 10% 面积）**：仅在页面唯一的**核心中枢、关键连接路径或焦点层边线**上运用熊猫竹青绿（`#00C560` / `#00823E`），配合 `native_icons.py` 线性矢量图标瞬间建立视觉锚点与分块秩序。
   - **克制子线点缀（≤ 5% 面积）**：仅在区分 OpenAPI 数据流（科技蓝 `#1890FF`）或增长/风险节点（活力橙 `#FF801A`）时做克制线条与图标区分，始终保留充足纯白留白（≥ 30%）。
3. **默认纯中文 & 极简净空**：
   - 默认不添加装饰性全大写英文眉标（保留 `SaaS`、`OpenAPI`、`REST`、`AI`、`CRM`、`BI` 等真实技术缩写）。
   - 严格遵守 Hunter Panda PPT **净空硬规则**：使用「标准内容页-带标题」母版时，**主标题下方不加导语小字，正文区最下方（页脚上方）不加来源/口径底注小字**，逻辑图主体在 `top 2.68 cm – bottom 17.08 cm`（即 `1.06" – 6.72"`）黄金空间内舒展排布，正文精炼至 `12–14.5 pt` 可读字级。

---

## 二、快速调用方式（基于小熊美家标准内页母版）

在 `panda-starter.pptx` 副本的「标准内容页-带标题」上直接叠加高阶原生逻辑图元：

```python
import sys
from pathlib import Path
from pptx import Presentation

SKILL_DIR = Path("~/.gemini/config/skills/hunter-panda-ppt").expanduser()
sys.path.insert(0, str(SKILL_DIR / "scripts"))
import ppt_diagram_kit as kit
import design_engine as de

prs = Presentation(str(SKILL_DIR / "assets/panda-starter.pptx"))
content_layout = prs.slide_layouts.get_by_name("标准内容页-带标题")
slide = prs.slides.add_slide(content_layout)
slide.shapes.title.text = "云原生 SaaS 与 OpenAPI 架构连接企业全域数据"

# 使用内置 panda_bamboo 主题绘制 2.5D 核心底座、平滑端口流向带、发光中枢与反套娃细线列表
theme = kit.THEMES["panda_bamboo"]
grid = kit.make_12col_grid(slide, x=0.56, w=12.21, gutter=0.20)
```

### 常用高阶逻辑架构图元速查

| 业务表达任务 | 推荐原生组件（`ppt_diagram_kit` / `design_engine`） | 适用小熊美家典型场景 |
| --- | --- | --- |
| **分层平台与跨层治理脊** | `kit.draw_isometric_slab` / `kit.draw_fading_border_glass_card` + `kit.draw_crosscutting_pillar` | 多端触达层 + AI 业务引擎层 + OpenAPI 层 + 右侧企业级数据安全跨层脊 |
| **多源汇入与核心中枢分发** | `kit.draw_focal_core_hub` + `kit.draw_port_band`（平滑贝塞尔流向带） | 美团/微站/小程序多渠道线索 → 熊猫智能匹配中枢 → 面试/签约/保单 |
| **双闭环耦合飞轮** | `kit.draw_dual_coupled_loops` / `kit.draw_return_turn` | “雇主私域获客裂变环” × “阿姨培训考证上户环”双飞轮耦合增长 |
| **战略价值屋（顶梁+支柱+基座）** | `kit.draw_strategy_house_roof` + 三支柱玻璃卡 + `kit.draw_3face_plinth` | 熊猫系统数字化升级价值屋（顶层主张 + 三大抓手 + 信用与数据底座） |
| **阶段演进阶梯** | `kit.draw_evolution_step_ladder` / `kit.draw_value_chain_chevron` | 2016 单点工具 → 2020 培训生态 → 2026 七大产品线全业态数智平台 |
| **反套娃三级明细列表** | `kit.draw_hairline_group_list` / `kit.draw_metric_rows` | 卡片内用留白 + `0.5 pt` 细分割线排布功能点与等宽右对齐指标（`≤ 2` 层套框） |
| **自由 2.5D 定制几何雕塑** | `de.extrude_polygon_25d` / `de.draw_parametric_ribbon` / `de.draw_editorial_callout` | 峰会发布或重点架构页“一题一构”原创主视觉 |

---

## 三、深度方法论参考（按需读取 `references/logic-diagrams/`）

- [01 内容逻辑原型与 22 种语法结构](logic-diagrams/01_content_and_structures.md)：区分因果、循环、分层、沙漏汇聚、双流耦合、权衡三角等 22 种认知语法与六级字号尺度。
- [02 光影、渐变与浅色瓷感材质规范](logic-diagrams/02_lighting_and_materials.md)：渐变边框、30° 三面明度比、浅色模式色偏投影与 14 类粗糙反模式修正。
- [03 原生 OOXML 工程规范](logic-diagrams/03_ooxml_engineering.md)：`<p:spPr>` 严格子节点顺序、自定义贝塞尔路径与中英文 `<a:ea>` 字体绑定。
- [04 12 列网格、亲密性 ≥ 2× 与架构排版定律](logic-diagrams/04_layout_and_typography_rules.md)：模块化间距刻度、分区单一左对齐轴、两档字重纪律与 22%–38% 负空间留白守恒。
- [05 一题一构原创空间构图](logic-diagrams/05_bespoke_visual_invention.md)：四行创作蓝图与 10 种非模板化空间构图。
- [06 303 份实图构图拆解与检索](logic-diagrams/06_reference_construction.md)：配合 `scripts/find_samples.py` 与 [样本索引](logic-diagrams/sample_index.csv) 检索构图参考。

---

## 四、双重终检门禁（初稿 → 质检调优 → 终稿）

使用逻辑架构图引擎生成初稿后，在交付终稿前必须同时通过：
1. **微软雅黑真机度量与净空质检**：`python3 scripts/layout_audit.py "<初稿.pptx>"`（确保 `0` 导语/底注小字、`0` 文字溢框、`0` 紧挨碰撞、行距舒适且无孤字掉行）；
2. **OOXML 包结构与对齐审计**：`python3 ppt-master/scripts/pptx_delivery_check.py "<终稿.pptx>"`（纯逻辑图独立页亦可叠加运行 `python3 scripts/audit_slide_qa.py --pptx "<终稿.pptx>"` 校验对齐漂移与对比度）。
