# Precision Layout, Grid Rhythm & Logic-Diagram Design Principles

> **Why structure + lighting still needs precision typography & grid craft:**
> Even great 2.5D materials look "AI-assembled" when spacing is arbitrary (`0.137"` vs `0.219"`), cards nest boxes inside boxes, left-aligned and center-aligned text collide inside the same column, multi-line Chinese bullets crush together at `1.0×` leading, or numbers sit jaggedly unaligned. This reference translates the **12 modern layout rules** into exact PPT architecture parameters and deepens them with **8 logic-diagram-specific information-design laws**.

---

## 1. The 12 Modern Layout Rules — Translated & Calibrated for PPT Logic Diagrams

Do **NOT** blindly apply flat web-UI rules to executive 2.5D architecture diagrams. Use the exact engineering mapping below (distinguishing **Direct Adopt**, **Diagram Adaptation**, and **Architectural Boundary**):

| # | Modern UI Rule | Fit | PPT Logic-Diagram Engineering Spec (`ppt_diagram_kit.py` & `audit_slide_qa.py`) |
| :---: | :--- | :---: | :--- |
| **1** | **8-Point Grid** (`8/16/24/32/48px`) | Direct | Snap all margins, card paddings, row gaps, and gutters to **`SPACE_SCALE`** (unit `0.06"` ≈ `4.3pt`): `xs=0.06"`, `sm=0.12"`, `md=0.18"`, `lg=0.24"`, `xl=0.36"`, `xxl=0.48"`. Zero arbitrary decimals (`0.137"`). |
| **2** | **Proximity (亲密性)** | Direct | **Gestalt Proximity Ratio Law**: **`inter_group_gap >= 2.0× intra_group_gap`** (ideal `2.5–3.0×`). Example: internal bullet/item gap `sm (0.12")`, inter-card gutter `lg (0.24")`, inter-zone separation `xl (0.36")`. |
| **3** | **Single Alignment Axis** | Adapted | **Zone-Level Alignment Discipline**: Inside any card, list column, side editorial pane, or header block, lock **1 strict left alignment axis** (NEVER mix centered H3 with left-aligned body bullets!). Reserve a **single central symmetry spine** strictly for symmetric macro topologies (Hub-Spoke, Hourglass, Concentric Shield, Pyramid/Funnel, Trade-off Triangle, Strategy Roof). |
| **4** | **12-Column Grid** (`3/4/6` cols) | Direct | Use **`kit.make_12col_grid(slide)`** across all 7 aspect ratios. Snap cards/zones to clean 12-column spans: Landscape `3/4/6/8/12` cols (e.g. `3+6+3`, `4+4+4`, `3+3+3+3`, `4+8`), Square `4/6/12`, Portrait `6/12`. |
| **5** | **Modular Type Scale** (`1.25×`) | Enhanced | Treat **`1.25×`** as the **absolute minimum step floor**; for projection-grade CJK ideographs, maintain our **6-Tier Geometric Ladder (`1.35×–1.55×` steps)**: `H1 30–34` / `Focal 24–30` / `H2 20–24` / `H3 13–15` / `Body 8.5–10` / `Micro 5.8–6.8pt`. |
| **6** | **Two-Weight Discipline** | Direct | Strictly **2 weights per slide**: **`Bold`** ONLY for structural anchors (`H1`, `Focal`, `Hero KPI`, `H2`, `H3`); **`Regular`** (`bold=False`) for ALL `H4` body copy, bullet lines, tags, and captions. Never bold full paragraphs (`[WEIGHT]` QA check). |
| **7** | **Line Measure & Leading** | Adapted | Web uses `<=40` chars & `1.7×`; PPT cards tighten to **`12–22` CJK chars/line** (absolute full-width cap `<= 28–32` chars, `[MEASURE]` QA check) with explicit **`1.28×–1.42×` `<a:lnSpc>` leading** on multi-line body copy (`1.08×–1.15×` on headings). Never allow `1.0×` crushed Chinese paragraphs or 1–2 char orphan wraps. |
| **8** | **Tabular Figures + Right-Align** | Direct | Vertical metric/KPI/latency/SLA/ROI comparisons MUST use **tabular lining numerals** (`kit.TABULAR_FONT = "DIN Alternate"` or `"Arial"` / `"Menlo"`, with `<a:ea typeface="PingFang SC"/>` for Chinese units) and **right alignment** so digits & decimal points stack cleanly (`kit.draw_hairline_group_list` / `kit.draw_metric_rows`). |
| **9** | **Primary vs Secondary Actions** | Direct | Maps to the **3-Tier Container Weight Ladder**: **L1 Primary Focal (1 only, 10–25% area)** = saturated `focal` gradient + enlarged `24–30pt` + bloom; **L2 Supporting Modules (60–75%)** = quiet smoked glass / porcelain; **L3 Auxiliary Annotations** = borderless text or hairline chips (never boxed pills competing with L1/L2). |
| **10** | **60–30–10 Color Ratio** | Tightened | Tighten web `60–30–10` to executive **`85–10–5`** (light minimal up to `75–20–5`): `85%` calm neutral canvas & glass surfaces, `10%` structural hue / H2 anchor bars / leaders, `<= 5%` vivid focal emphasis. |
| **11** | **Hairline Grouping (Anti-Box)** | Layered | **Keep** subtle glass/porcelain materiality on macro zones & hero hubs (container nesting capped at **`<= 2` layers**: Zone -> Module). For **Level-3 internal sub-items / bullet specs / metrics**, **strip away nested rounded boxes & shadows** and use **whitespace + `0.5–0.75pt` hairline dividers (`alpha 14–24%`)** via `kit.draw_hairline_group_list(...)` or `[ 标签 ]` brackets. |
| **12** | **Contrast >= 4.5:1 (WCAG AA)** | Direct | Hard perceptual readability gate enforced by `audit_slide_qa.py` (`[CONTRAST]`): normal text (`< 18pt` regular / `< 14pt` bold) **`>= 4.5:1`** (warn `< 4.2:1` with gradient tolerance); large/bold headings & focal white-on-vivid **`>= 3.0:1`**. All 6 `THEMES` in `ppt_diagram_kit.py` are mathematically calibrated to pass. |

---

## 2. Modular Spatial Rhythm & Deterministic 12-Column Grid

### 2.1 `SPACE_SCALE` — PPT Modular Spacing Tokens (Default `16:9` Reference)
Every gap, padding, and margin should pull from `kit.SPACE_SCALE` (or `kit.get_space_scale(slide)`), never improvised floats:

| Token | Inches (`16:9`) | Approx pt | Semantic Role |
| :---: | :---: | :---: | :--- |
| **`xs`** | `0.06"` | `4.3 pt` | Tight label-to-sublabel pair, hairline divider clearance, icon-to-text gap |
| **`sm`** | `0.12"` | `8.6 pt` | **Intra-group gap**: sibling bullet rows, tightly coupled sub-chips, compact card padding |
| **`md`** | `0.18"` | `13.0 pt` | Standard card inner horizontal/vertical padding (`0.18"`), header-to-body breathing gap |
| **`lg`** | `0.24"` | `17.3 pt` | **Inter-card gutter** (`2.0× sm`): column gutter between peer cards, Focal Halo minimum clearance |
| **`xl`** | `0.36"` | `25.9 pt` | **Inter-zone separation** (`3.0× sm`): gap between distinct functional zones, major tier spacing |
| **`xxl`** | `0.48"` | `34.6 pt` | Outer horizontal canvas margin (`landscape`), hero breathing buffer around standalone focal monoliths |

### 2.2 Deterministic 12-Column Grid (`kit.make_12col_grid`)
Use `grid = kit.make_12col_grid(slide, gutter=None)` so every multi-column diagram locks cleanly onto a shared vertical spine:
- `grid.span(start_col, span_cols)` -> `(x, w)` (0-indexed `start_col ∈ 0..11`, e.g., `grid.span(0, 4)`, `grid.span(4, 4)`, `grid.span(8, 4)`).
- `grid.split(spans)` -> list of `(x, w)` tuples (e.g., `grid.split((3, 6, 3))` for Hourglass / Hub-Spoke, `grid.split((4, 8))` for Overview-Zoom, `grid.split((3, 3, 3, 3))` for 4-Pillar, `grid.split((6, 6))` for Portrait 2-column).
- **Snap Rule**: Prefer column spans that sum cleanly to `12` (`3+3+3+3`, `4+4+4`, `3+6+3`, `4+8`, `6+6`, `2+8+2`, `3+3+6`, `5+7`). Never manually guess asymmetric column widths like `2.83"` + `5.19"` + `3.91"`.

---

## 3. Eight Advanced Logic-Diagram Layout Principles (进阶逻辑图排版八大心法)

Beyond general web UI rules, executive architecture and logic diagrams demand **spatial storytelling, topology discipline, and cognitive load control**:

### Law A: Unidirectional Macro Eye-Path (单向主眼动路径锁定)
- Every slide must obey **ONE unmistakable primary reading vector**:
  - **Left -> Right** (Pipelines, Hourglass, Value Chains, Before->After)
  - **Bottom -> Up** (Full-Stack Infra->App, Strategy House Plinth->Roof, Evolution Ladder)
  - **Top -> Down** (OKR Cascade, Portrait Mobile Architecture, Funnel Distillation)
  - **Center -> Out / Outside -> In** (Hub-Spoke, Concentric Zero-Trust, Trade-off Triangle)
- **连续性**。避免无提示换行折返。真实循环可按 008、033 顺着同一条轨道换向。矩阵按同一列纵读、同一行横读。反馈和主流程分别标清对象、方向和条件。

### Law B: Operationalized Gestalt Architecture (格式塔四律工程化)
1. **Proximity (亲密律)**: Quantified as `inter_group_gap >= 2.0 × intra_group_gap`. If gap between cards equals gap between columns, viewers cannot parse groupings without reading text.
2. **Similarity (相似律)**: Peer modules sharing a semantic role MUST share identical height, corner radius, fill opacity, and heading tier. Never give 1 of 4 peer modules a random border or font size unless it is the intentional **Focal Hero**.
3. **Common Region & Anti-Nesting (共同区域与反套娃 ≤ 2 层)**: Cap enclosed box nesting at **2 levels maximum** (`Macro Zone -> Module Card`). Level-3 atomic items, metrics, or sub-capabilities inside a card MUST drop boxes/shadows and use `0.5pt` hairline dividers (`draw_hairline_group_list`), whitespace indentation, or `[ 标签 ]` architectural brackets.
4. **Continuity & Orthogonal Connector Hygiene (连续性与连线减噪)**:
   - Route connectors from exact mid-edge ports (`90°` orthogonal elbows, `±30°` isometric buses, or `0°`-tangent cubic S-splines).
   - **Zero Line-Through-Text**: Connectors must never slice behind or across text labels.
   - **Max 2 Line Crossings**: If a network topology requires `> 2` connector crossings, when the relationship permits, **refactor the archetype** into an **Optical Backplane Bus (#17)**, **Hourglass Thin-Waist (#11)**, or **Orthogonal Matrix (#18)** instead of drawing spaghetti wires.

### Law C: Optical Weight Equilibrium & Golden Asymmetry (视觉重量平衡)
- Visual mass is NOT geometric area alone: `Optical Weight ≈ Area × Saturation × Luminance Contrast`.
- A small saturated `focal` hub (`15%` area) carries the visual weight of `3–4` quiet neutral glass cards (`45%` area).
- **Balance Audit**: Mentally split the canvas vertically (Left vs Right) and horizontally (Top vs Bottom). Avoid unintentional "heavy left / hollow right" collapse; counterbalance an off-center focal anchor with structured editorial spec columns, a Hero KPI anchor, or crisp bilateral wings (`1/3 + 2/3` golden asymmetry is intentional; lopsided dead voids are defects).

### Law D: Negative Space Conservation & Focal Halo (负空间留白率 `22%–38%`)
- **Canvas Breathing Budget**: Keep **`22%–38%`** of the slide body as true unobstructed negative space (layout target, not measured pixel coverage. The linter estimates bounding boxes and flags under 12%).
- **Focal Breathing Halo**: Surround the single Visual Centerpiece with at least `lg (0.24")`–`xl (0.36")` of clean air so its spotlight bloom and specular rim radiate cleanly instead of colliding with neighboring cards.
- **Outer Margin Discipline**: Never bleed cards closer than `0.42"–0.48"` to left/right slide edges or `0.36"` to bottom edges.

### Law E: Data-Ink Ratio & 3s / 15s / 60s Progressive Scan (信息信噪比与三速解码)
Adapted from Edward Tufte's information-design rigor to executive PPT architecture:
- **3-Second Scan (Back-of-Room Test)**: Viewer reads ONLY **H1 + primary object, shared axis or outcome + macro silhouette** and immediately understands the strategic thesis & key breakthrough.
- **15-Second Scan**: Viewer sweeps **H2 Zone Headers + Hero KPIs + Solid Directional Arrows** and grasps the full causal/architectural mechanism.
- **60-Second Scan**: Viewer inspects **H3 Module Titles + Crisp `12–22` char Bullets + Right-Aligned Tabular Figures** for engineering rigor.
- **Subtraction Rule (做减法检验)**: Before final export, test every border, shadow, background box, bullet dot, and divider — **if removing it does not weaken grouping or readability, delete it**.

### Law F: Miller's Law, Chunking & Dual-Line Semantics (认知容量上限与双线语义)
- Respect human working-memory chunking (**`3–5` primary items per axis**, hard ceiling `<= 7` without sub-grouping):
  - Max `3–5` horizontal columns on landscape (`1–2` on portrait).
  - Max `3–5` vertical tiers per stack.
  - Max `3–5` rows/bullets inside a single card (if `> 5`, split into 2 hairline-separated sub-groups or 2 columns).
- **Max 2 Connector Line Styles**: Encode meaning cleanly — **Solid luminous line (`1.4–2.2pt`)** = Primary data/product/execution path; **Thin dashed line (`0.85–1.0pt`, `sysDash`)** = Feedback, control plane, async sync, or fallback path. Never invent 5 decorative dash patterns.

### Law G: Architectural Gravity & Progressive Density (上轻下稳与同构节律)
- Mimic real architectural load-bearing rhythm: keep upper conceptual/value tiers airier and lighter (`H2` + concise claims), anchor the middle with the shared logic or an actual core, and allow denser engineering/foundation detail toward the lower plinth (`3–5` uniform horizontal columns or `[ 标签 ]` matrix).
- Flat rows share top, bottom and divider axes. On an explicit projected stage (243), align feet to the same projected curve and use consistent height and padding.
- **Physical Corner Radius Consistency (等物理圆角法则)**: PowerPoint's `ROUNDED_RECTANGLE` `adjustments[0]` scales proportionally to `min(w, h)`, causing tall cards to bloat into capsules while short cards stay sharp. Always normalize card corners to a uniform physical radius (`<= 0.15"`, enforced automatically via `kit.cap_corner_radius()` inside `draw_fading_border_glass_card`, `draw_focal_hero_slab`, and `draw_focal_kpi_anchor`), reserving `radius >= 0.45` strictly for full-stadium pills.

### Law H: CJK-Latin Micro-Typography Craft (中文架构图微观排字工艺)
1. **盘古之白 (CJK-Latin/Digit Spacing)**: Insert one clean space between Chinese characters and Latin acronyms or numerals (`AI 平台`、`15 ms`、`L0–L4`、`3 大支柱`、`99.99% 可用性`), never jammed (`AI平台` / `延迟15ms`).
2. **禁孤字折行 (Anti-Widow / Anti-Orphan Wrapping)**: Never let 1–2 trailing characters spill onto a lonely second line in a title or bullet; tighten copy by 2 characters or widen the text box.
3. **语义断行 (Semantic Line Breaks)**: When a multi-line card description wraps, break deliberately at phrase boundaries (`·` / `，` / logical clauses), never chopping a technical noun (`智能 / 体` or `大模 / 型`) in half.
4. **纯中文洁净度 (Pure-CN Default)**: Keep slides 100% pure Chinese by default; only append `5.8–6.8pt` muted auxiliary English **strictly below** Chinese text when bilingual output is explicitly requested.

---

## 4. Quick Pre-Code Layout Checklist (5-Second Gate)

Before generating shapes in Python, confirm all 6 numbers:
- [ ] **Grid**: Called `kit.make_12col_grid(slide)` and assigned clean column spans summing to `12`?
- [ ] **Spacing**: Pulled gaps from `kit.SPACE_SCALE` with `inter_group >= 2.0 × intra_group`?
- [ ] **Alignment**: Every card/column locked to 1 alignment axis (no mixed left + center inside the same card)?
- [ ] **Nesting**: `<= 2` box levels, with Level-3 items rendered via `draw_hairline_group_list` / `draw_metric_rows` / `[ 标签 ]`?
- [ ] **Typography**: Strictly 2 weights (`Bold` headings / `Regular` body), `12–22` CJK chars per line, `1.28–1.42×` multi-line leading, right-aligned `DIN Alternate` tabular figures on metric rows?
- [ ] **Contrast & Air**: All text passes WCAG `>= 4.5:1` (`>= 3.0:1` large/focal) and canvas retains `22–38%` unobstructed negative space?
