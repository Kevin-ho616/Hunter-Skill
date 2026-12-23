# PPT Master 引擎与资源库集成手册（Hunter Panda PPT）

本技能在 `ppt-master/` 目录下完整内置了 **PPT Master v6.6.0**（MIT License, Copyright (c) 2025-2026 Hugo He, [official repo](https://github.com/hugohe3/ppt-master)）的脚本引擎、路由工作流、质量门禁、图标/图表/表格/风格模板库，并在其中预置并注册了**北京小熊美家科技有限公司（熊猫系统）**原生品牌与母版工作区：

- 小熊美家（熊猫系统）品牌工作区：`ppt-master/templates/brands/panda`（已在 `brands_index.json` 注册，主色 `#00C560`）
- 小熊美家（熊猫系统）结构化母版工作区：`ppt-master/templates/decks/panda`（已在 `decks_index.json` 注册，含封面/目录/章节/标准内容/结束 5 页原型）

> [!IMPORTANT]
> **Python 运行时与完整性门禁（硬规则）**：`ppt-master` 脚本需要 Python 3.10+。本技能根目录已预装完整 Python 3.11 虚拟环境（`${SKILL_DIR}/.venv/bin/python`，含 `PyYAML`、`python-pptx`、`XlsxWriter`、`Pillow`、`openpyxl`、`flask`、`skia-pathops`、`uharfbuzz`、`PyMuPDF`、`mammoth`、`markdownify`、`ebooklib`、`edge-tts` 等全部依赖）。调用内置 `ppt-master` 任何脚本前，令 `PY="${SKILL_DIR}/.venv/bin/python"`、`ENGINE_DIR="${SKILL_DIR}/ppt-master"`，每次调用显式展开路径（不依赖 CWD），并先执行一次 `"${PY}" "${ENGINE_DIR}/scripts/attribution_guard.py"`。请保持 `ppt-master/LICENSE`、`SPONSORS.md`、`SPONSORS_CN.md` 与 `ppt-master/SKILL.md` 完整不动。

---

**品牌与资源**　标准内页右上角嵌入「熊猫系统 · 科技让家政更美好」官方双行透明标识（宽 `3.40 厘米` × 高 `0.95 厘米`，锁定 `429∶120`），标题、浅色分区与图表执行[公司版式](layouts.md)和[浅色视觉规范](visual-system.md)。新建逻辑图先读[原生主图方法](native-diagrams.md)，按结构绘制。需要找现有样页时查[实页索引](layout-index.md)。引擎的 33 种图表和 6 种表格是 SVG 参考，只有受支持且正确标记的对象才可导出为原生图表和表格，导出后须检查数据与对象类型。

## 一、五条执行路径如何路由选择

按任务形态选择最合适的一条执行路径，所有路径均遵守北京小熊美家（熊猫系统）视觉规范、职场布局方法（`references/workplace-layouts.md`）与 RPDC 52 条验收标准：

| 任务形态 | 推荐路径 | 核心工具与入口 |
| --- | --- | --- |
| **1. 基于小熊美家 `.pptx` 母版快速成稿**（强保真公司母版、原生表格、内嵌 Excel 折线/柱图/瀑布图） | **原生母版直出路线** | 逻辑架构与图文主图优先使用独立的[原生生成器](../scripts/native_diagrams.py)。其他新稿复制 `assets/panda-starter.pptx`，用 `python-pptx` 直接填充原生占位符、表格、图表与矢量图标（遵循 `references/workplace-layouts.md` §六 OOXML 规范）。 |
| **2. 复杂多页矢量精排 / 高自由度图形与原生公式** | **PPT Master 矢量转原生 PPTX 流** | 入口：`${ENGINE_DIR}/workflows/profiles/quick-generate.md`（直出）或 `${ENGINE_DIR}/workflows/generate-pptx.md`。默认指定 `${ENGINE_DIR}/templates/decks/panda` 为熊猫系统模板根路径，最后用 `svg_to_pptx.py --native-charts-and-tables` 直接导出原生可编辑 `.pptx`（不输出 HTML 演示）。 |
| **3. 同事既有 PPTX 保真美化 / 1:1 重排** | **Beautify 1:1 美化流 + 双向核对** | 入口：`${ENGINE_DIR}/workflows/profiles/beautify-pptx.md`（用 `beautify_inventory.py` 冻结逐页文案与数据，重排后同时用 `beautify_inventory.py --verify` 与本技能 `scripts/compare_copy.py` 核对保真）。 |
| **4. 既有 PPTX 局部改字、删重排页、加备注/动效/旁白（原视觉不动）** | **Edit Native Round-trip 无损流** | 入口：`${ENGINE_DIR}/workflows/edit-native-pptx.md`：`pptx_to_svg.py --roundtrip` → 仅修改计划页与 `page_plan.json` → `svg_to_pptx.py --roundtrip`（未改页字节级无损还原）。 |
| **5. 截图/图片还原为可编辑分层 PPTX** | **Image to PPTX 还原流** | 入口：`${ENGINE_DIR}/workflows/profiles/image-to-pptx.md`（Quick 专用）。 |

---

## 二、内置可复用资源总览（`ppt-master/templates/` & `references/`）

无论采用 `python-pptx` 原生直出还是 `ppt-master` SVG 流水线，均可直接按需取用以下资产：

| 资源类别 | 路径（相对于 `ppt-master/`） | 用法说明（结合小熊美家 VI 规范） |
| --- | --- | --- |
| **小熊美家原生模板** | `templates/decks/panda`<br>`templates/brands/panda` | 引擎定义 `Panda Cover` 与 `Panda Content` 两个页面家族。原生起稿为一个母版下的「熊猫系统 · 封面」、「标准内容页-带标题」两种版式，含像素坐标（`1280×720` 对应 `33.87×19.05 cm`）、右侧熊猫数字化 IP 封面背景与官方双行透明标识。 |
| **5 套矢量 SVG 图标库** | `templates/icons/`<br>(`tabler-outline`、`tabler-filled`、`phosphor-duotone`、`chunk-filled`、`simple-icons`) | **Hunter Panda PPT 首选 `tabler-outline`**（线性，常规配 `#5E5E66` 深灰、焦点配 `#00823E` 深竹绿），同一套稿件只选一种主图标库；生态平台标识（微信、美团等）用 `simple-icons`。同步工具：`scripts/icon_sync.py`。 |
| **图表模板与词汇表** | `templates/charts/`<br>`templates/charts/chart-vocabulary.md` | 涵盖折线、柱图、堆积柱、瀑布桥图、面积、雷达、散点、桑基、热力图、漏斗、仪表盘等；先读 `chart-vocabulary.md`，用 `scripts/visualization_recall.py` 检索。 |
| **表格模板与词汇表** | `templates/tables/`<br>`templates/tables/table-vocabulary.md` | 涵盖版本规格对比表、能力矩阵、分级表、经营指标表、评分矩阵（Harvey Balls）、实施记录表；先读 `table-vocabulary.md`。 |
| **14 套高阶风格参考** | `templates/styles/`<br>`references/visual-styles/_index.md` | 小熊美家场景最契合：`solution-proposal`、`product-launch`、`operating-review`、`mbb-consulting`、`consulting-decision`、`technical-deepdive`。注意：风格仅指导构图与信息组织，配色与页眉页脚服从小熊美家品牌真值。 |
| **187 种 Office 预设形状** | `references/preset-shape-vocabulary.md`<br>`references/native-shape-authoring.md` | 需要复杂几何轮廓与布尔合并时，通过 `scripts/preset_shape_svg.py` 精确生成可编译为原生 DrawingML 的形状。 |
| **数学公式与超链接** | `references/native-formula.md`<br>`references/native-hyperlinks.md` | LaTeX 自动编译为 PowerPoint 原生可编辑 OMML 公式；支持同稿跳页与外链。 |
| **动效、旁白与音效** | `references/animations.md`<br>`references/video-design.md`<br>`templates/sounds/` | 需要页面切换、对象逐步呈现（`customize-animations`）或语音旁白/视频导出（`generate-audio` + `notes_to_audio.py`）时按需启用。 |

---

## 三、高频工具脚本速查（`ppt-master/scripts/`）

以下脚本均可在任意路线中独立调用（先设置 `SKILL_DIR="$HOME/.gemini/config/skills/hunter-panda-ppt"`、`PY="${SKILL_DIR}/.venv/bin/python"`、`ENGINE_DIR="${SKILL_DIR}/ppt-master"`）：

```bash
# 0. 完整性自检（每次启用引擎前运行）
"${PY}" "${ENGINE_DIR}/scripts/attribution_guard.py"

# 1. 多格式源文档转 Markdown（PDF / DOCX / XLSX / PPTX / EPUB / HTML / Web URL）
"${PY}" "${ENGINE_DIR}/scripts/source_to_md.py" "<input_file_or_url>"

# 2. 初始化项目与导入资料（支持 --quick-generate）
"${PY}" "${ENGINE_DIR}/scripts/project_manager.py" init "<project_name>" --format ppt169
"${PY}" "${ENGINE_DIR}/scripts/project_manager.py" import-sources "<project_path>" "<sources...>"

# 3. 既有 PPTX 身份探测与 1:1 美化冻结清单
"${PY}" "${ENGINE_DIR}/scripts/beautify_identity.py" "<source.pptx>"
"${PY}" "${ENGINE_DIR}/scripts/beautify_inventory.py" "<slide_library.json>" -o "<beautify_inventory.json>"
"${PY}" "${ENGINE_DIR}/scripts/beautify_inventory.py" "<beautify_inventory.json>" --verify "<output.pptx>"

# 4. 既有 PPTX 无损编辑工作区（未改页字节级保留）
"${PY}" "${ENGINE_DIR}/scripts/pptx_to_svg.py" "<source.pptx>" -o "<workspace>" --inheritance-mode both --roundtrip
"${PY}" "${ENGINE_DIR}/scripts/svg_to_pptx.py" "<workspace>" --roundtrip

# 5. 文字宽度标定、矢量图标同步、图片分析与裁剪预处理
"${PY}" "${ENGINE_DIR}/scripts/text_measure.py" calibrate "<project_path>" --role "title:Microsoft YaHei:28" --role "body:Microsoft YaHei:16"
"${PY}" "${ENGINE_DIR}/scripts/icon_sync.py" "<project_path>" tabler-outline/users tabler-outline/shield-check
"${PY}" "${ENGINE_DIR}/scripts/analyze_images.py" "<project_path>/images"

# 6. SVG 质量门禁检查与原生 PPTX 导出
"${PY}" "${ENGINE_DIR}/scripts/svg_quality_checker.py" "<project_path>" --canonical-authoring --stage final --json
"${PY}" "${ENGINE_DIR}/scripts/svg_to_pptx.py" "<project_path>" --native-charts-and-tables

# 7. 交付包体结构健康检查（适用于任意生成的 .pptx）
"${PY}" "${ENGINE_DIR}/scripts/pptx_delivery_check.py" "<output.pptx>"
```

---

## 四、内置依赖说明

`${SKILL_DIR}/.venv`（Python 3.11）已预装全部核心与常用扩展依赖（清单见 `ppt-master/requirements.txt`）：
- 核心排版与原生导出：`PyYAML`、`python-pptx`、`XlsxWriter`、`openpyxl`、`Pillow`、`numpy`、`skia-pathops`、`uharfbuzz`
- 多格式解析：`PyMuPDF`、`mammoth`、`markdownify`、`ebooklib`、`requests`、`beautifulsoup4`
- 交互预览与旁白配音：`flask`、`edge-tts`
- 迁移至新机器时若无 `.venv`，可执行 `uv venv --python 3.11 "${SKILL_DIR}/.venv" && uv pip install --python "${SKILL_DIR}/.venv/bin/python" -r "${SKILL_DIR}/ppt-master/requirements.txt"` 重建。

---

## 五、与 Hunter Panda PPT 核心规范的优先级约定

当 `ppt-master` 通用规则与小熊美家（熊猫系统）专属规范同时生效时，遵循以下分工：

1. **品牌、配色、字标、页脚与事实边界**：以小熊美家母版（`assets/panda-starter.pptx`、`references/layouts.md`、`references/layout-color.md`、`ppt-master/templates/decks/panda`）为最高准绳；通用风格模板仅借用布局结构与信息节奏，不覆盖熊猫竹青绿（`#00C560` / 文字 `#00823E`）、官方双行标识与 `www.jiazhengye.cn` 页脚。
2. **文案保真与验收**：采用引擎美化流程时同时使用 `beautify_inventory.py --verify` 与技能根目录的 `scripts/compare_copy.py` 校验。直接重排原生稿时使用后者并逐页查看渲染。定稿前统一按 `references/rpdc-52.md`（01–52 条）复核。
3. **工程与质量门禁**：采用 SVG 流水线时严格遵守 `ppt-master` 的串行门禁（`svg_quality_checker.py --json` → `svg_to_pptx.py` → `pptx_delivery_check.py`）；采用 `python-pptx` 原生直出时用 `pptx_delivery_check.py` 加渲染逐页目视复核。
