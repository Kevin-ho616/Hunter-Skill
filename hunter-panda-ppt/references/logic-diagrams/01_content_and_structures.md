# Content Architecture & Visual Structure System (303-Diagram Empirical Taxonomy)

This reference synthesizes the information architecture and spatial geometry patterns extracted from 303 flagship Chinese enterprise, cloud, AI, and UX logic diagrams (Alibaba Cloud, Tencent, Baidu, Huawei Cloud, Moore Threads, NetEase CodeWave, Feishu/Lark, Amap, QCraft, DataV, OPPO, TDesign).

---

## 1. 样本口径与查图

[样本索引](sample_index.csv) 记录 303 个文件及逐图画法。内含同构异稿，数量不表示独立设计投票。下方原有色调与透视分类是早期归纳，不能用来推断用户偏好或要求按比例套用。尺寸按原图像素复核。需要指定构图或相近反例，查 [17 组取法](06_reference_construction.md)。

| Dimension | Breakdown |
| :--- | :--- |
| **Visual Tone** | Dark Tech / Obsidian / Midnight Navy / Abyssal Teal: **194 (64.0%)** · Light Clean / Alabaster / Porcelain / Ice-Mist: **88 (29.0%)** · Branded Saturated Canvas (Cobalt Blueprint / Royal Purple / Tangerine): **21 (6.9%)** |
| **Visual Perspective** | Flat 2D Structured Grids/Dials: **121 (39.9%)** · Light-Depth 2.5D Layered Cards/Glass/Oblique Slabs: **71 (23.4%)** · Perspective 3D Discs/Funnels/Cylinders: **44 (14.5%)** · True 30° Isometric Slabs/Dioramas: **40 (13.2%)** · Glowing Data Topology/Light Networks: **27 (8.9%)** |
| **Canvas Format** | 宽高比 ≥ 1.5 的有 275 份。严格 16:9 有 36 份，比例相对 16:9 误差不超过 1% 的有 171 份。转到目标画布时重排。 |

---

## 2. Six Meta-Logic Dimensions & 22-Archetype Decision Matrix

All enterprise architecture and logic slides map to **6 cognitive meta-logic dimensions**: (1) Dependency & Support, (2) Flow & Dispatch, (3) Evolution & Feedback, (4) Space & Security Boundaries, (5) Multi-Dimensionality & Trade-off Resolution, and (6) Causality & Value-Chain Positioning. Match the user's logical relationship to the optimal spatial structure before choosing colors or materials:

### 2.1 Foundational Architecture Archetypes (1–10)

| Content Archetype | Core Logical Message | Best Visual Structure | Reading Flow | Reference Archetype |
| :--- | :--- | :--- | :--- | :--- |
| **1. Full-Stack Tech / Cloud / AI Architecture** | Layered dependencies from hardware/infra up to models and apps | **Stacked 3D Perspective Discs** OR **Wafer-Thin 30° Isometric Slabs** OR **Oblique 45° Glass Cabinets** | Bottom-Up (Infra -> Value) | Alibaba Cloud, Baidu AI, Huawei AIOps, NetEase CodeWave |
| **2. Platform Panorama / Ecosystem Atlas** | Broad multi-domain capability coverage around a unified core | **Central Monolith + Peripheral Isometric Districts** OR **Concentric 180°/360° Radial Wheel** | Inside-Out or Bottom-Up | Alibaba Security/IDaaS, Tencent Panorama, RayData |
| **3. Data Pipeline / ETL / DevSecOps Flow** | Directional transformation from raw inputs through engines to outputs | **Left-Spine -> Oblique Glass Chambers -> Concave Brace -> Right Action Spine** OR **Cubic Bezier S-Spline Hub** | Left-to-Right (+ optional feedback loop) | Data Lake, DataGenie, Container Lifecycle, Douyin Live |
| **4. Strategic Value Funnel / Maturity Model** | Progressive filtering, abstraction elevation, or value refinement | **Translucent Inverted Glass Funnel / Conical Frustum** + Wrapped 3D Orbits + Side Callout Spines | Bottom-Up Ascension or Top-Down Distillation | Experience Consulting Funnel, Apsara Park, WBS Delivery |
| **5. Hub-Spoke / Core-Satellite Synergy** | Central engine empowering multiple equal scenarios or roles | **Luminous Center Core + Concentric Threading Ring / Arched Glass Bridges + Flanking Orbs** | Center-Outward (bilateral symmetry) | Feishu People, QCraft Dual-Engine, Amap Brand |
| **6. Closed-Loop Flywheel / Operating Lifecycle** | Continuous self-reinforcing cycle or bidirectional feedback | **Neumorphic Beveled Stadium Track** OR **Beveled Orbital Ring** + Alpha-Ramped Sweeping Arcs | Clockwise / Continuous Loop | IP Connection Loop, Peak-End Wheel, Growth Flywheel |
| **7. Multi-Pillar Executive Framework (3-5 Pillars)** | Parallel strategic pillars supported by a shared foundation | **Top-Lit Fading-Border Vertical Glass Monoliths** resting on a **Beveled Perspective Stage Ring** | Left-to-Right Pillars + Foundation Base | Tencent Summit 5-Pillar, HEART Model, MUSA Stack |
| **8. Dual-Track / Before-After / Overview-Zoom** | Contrast of two states, dual worlds, or macro-to-micro drill-down | **28%/72% Overview-to-Detail Split** (left mini isometric stack + dashed divider + right zoomed breakdown) OR **Bilateral Mirror Cockpit** | Left -> Right Contrast or Convergent Mirror | UX Consistency Layers, Bilateral Data Sharing, Cobalt Blueprint |
| **9. High-Density Engineering Matrix** | Large structured catalog (40-120 modules) requiring fast lookup | **Borderless Luminance-Stepped Horizontal Lanes** + Left/Right Structural Spines + Compact 2.5D Foundation Plinth | Top-Down or Bottom-Up Grid Scan | Huawei Cloud Plinth, Moore Threads MUSA |
| **10. Exploded System Anatomy** | Dissecting invisible Z-index strata (UI layers, GIS layers, DataV) | **Exploded 30° Isometric Strata** or **24° Sheared Frosted Glass Deck** registered by **vertical dotted plumb lines** | Bottom-Up or Left-to-Right Z-Slice | Digital Twin GIS, Exploded DataV, UI Z-Layer Deck |

### 2.2 High-Order Dynamic, Spatial & Strategic Archetypes (11–22)

| Content Archetype | Core Logical Message | Best Visual Structure (`ppt_diagram_kit`) | Reading Flow | High-Impact Scenarios |
| :--- | :--- | :--- | :--- | :--- |
| **11. Hourglass / Thin-Waist Multiplexing** | Many-to-many decoupling: N heterogeneous inputs converge to 1 unified protocol/router waist, fanning out to M scenarios | **Symmetric Fresnel Collector Wings + Glowing Central Protocol Waist (`draw_hourglass_waist`)** + S-Splines | Left-to-Right Converge -> Expand | AI Model Router / MCP Gateway, Heterogeneous GPU/NPU Scheduling, Cross-End Runtime |
| **12. Dual-Loop / Coupled Figure-8 Flywheel** | Two interlocking feedback loops running at different cadences (fast online execution × slow offline training/growth) fueling each other | **Interlocking 2.5D Dual Orbital Loops (`draw_dual_coupled_loops`)** with high-saturation crossover valve core | Continuous Coupled Figure-8 | AI Agent Execution × RLHF Loop, Vision Inspection × Cloud Retraining, SaaS Acquisition × Retention |
| **13. Conditional Routing / Multi-Agent DAG** | Non-linear orchestration: intent routing, parallel fan-out, conditional branching, circuit-breaker fallback & verification | **Central Orchestrator + Diamond Decision Nodes (`draw_decision_node`)** + Solid Luminous Main Path vs Dashed Bypass (`draw_routed_branch`) | Dynamic Branching DAG | Multi-Agent Orchestration (Planner→Tools→Verifier), Risk/Audit Routing, Industrial Defect Sorting |
| **14. Stage-Gate Evolution / S-Curve Inflection** | Generational paradigm leaps (L1→L5), legacy ceiling vs breakthrough inflection point | **Ascending 30° Isometric Floating Steps (`draw_evolution_step_ladder`)** + Focal Breakthrough Stage + Leap Arc | Bottom-Left -> Top-Right Ascension | L1–L5 Autonomous Driving / Smart Factory, Enterprise AI-Native Roadmap, Keynote Paradigm Shift |
| **15. Edge-Cloud / Cyber-Physical Twin** | Spatial & latency-constrained continuum (us field ↔ ms edge ↔ s/day cloud) with asymmetric uplink telemetry vs downlink intelligence | **3-Tier Spatial Continuum (`draw_edge_cloud_stack`)** + Dual-Color Asymmetric Up/Down Light Beams | Vertical Bidirectional Continuum | Industrial Vision (Camera→Edge→Cloud), Embodied AI / Robotics, V2X, Digital Twin Factory |
| **16. Concentric Onion / Zero-Trust Defense** | Layered trust boundaries, defense-in-depth attack attenuation, or DDD clean-core isolation | **Nested Perspective/Orthographic Shield Rings (`draw_concentric_shield_rings`)** protecting a blazing focal core | Outside-In Attenuation / Inside-Out Protection | Zero-Trust Security, Privacy/Confidential Compute, LLM Safety Guardrails, DDD Onion Architecture |
| **17. Backplane Optical Bus / Microkernel Plug-in** | Minimal immutable core + unified high-speed standard bus + hot-swappable upper/lower ecosystem modules | **Full-Span Glowing Optical Backplane Bus (`draw_backplane_bus`)** + Pin Sockets docking upper apps & lower drivers | Center Spine -> Vertical Plug-in Slots | AI Agent Skill/MCP Ecosystem, Industrial Algorithm Platform, Automotive EEA Bus, OpenAPI Platform |
| **18. 3D Orthogonal Matrix + Cross-Cutting Spine** | 3 simultaneous axes: horizontal lifecycle (X) × vertical tech layers (Y) × cross-cutting governance/security/AI (Z) | **Luminance-Stepped 2D Grid + Full-Span Cross-Cutting Spine (`draw_crosscutting_pillar`)** + Highlighted Intersection | Matrix Scan + Vertical/Horizontal貫穿 | Enterprise Data/IT Governance, DevSecOps Security-Left-Shift, Omnichannel Journey × Capability Map |
| **19. Trade-off Triangle / Tension-Resolution Hub** | Breaking an industry "impossible triangle" (Accuracy vs Speed vs Cost / PPA) via a central breakthrough technology | **Equilateral 2.5D Glass Tension Triangle (`draw_tradeoff_triangle`)** + 3 Calm Constraint Orbs + Blazing Center Core | Vertices Pulling Inward -> Core Resolution | Hard-Tech Keynote (Computational Imaging / Chip PPA), Fundraising BP Moat, Architecture Trade-off Defense |
| **20. Strategic Cascade / Value Driver Tree** | Strict MECE causal amplification from bottom-level tech metrics to top-level business ROI (or OKR top-down decode) | **2.5D Refractive Value Pyramid / Expanding Causal Light-Fan (`draw_value_cascade_cone`)** -> Oversized Hero KPI Anchor | Top-Down Decode or Bottom-Up ROI Proof | ToB Business Value / ROI Proof, Annual Strategy & OKR Cascade, Executive P&L Driver Breakdown |
| **21. Industry Value Chain & Dual-Flow Map** | Multi-party upstream/midstream/downstream ecosystem distinguishing physical/product flow (solid) vs data/capital feedback (dashed) & strategic moat position | **Beveled Value-Chain Chevrons (`draw_value_chain_chevron`)** with Elevated Focal Moat Stage + Dual-Flow Arrows | Left-to-Right Value Flow + Reverse Feedback | Industry Research (AI / Semiconductor / Vision / Robotics Chain), Business Model Canvas, M&A Positioning |
| **22. Executive Strategy House** | Four-part load-bearing thesis: 1 Unified Roof Claim ← Core Methodology/Portfolio Beam ← 3–5 Capability Pillars ← Technical Moat Plinth | **Sleek 2.5D Glowing Architectural Crown (`draw_strategy_house_roof`)** + Translucent Columns + `draw_3face_plinth` Base | Bottom-Up Support -> Unified Roof Claim | ToB Brand Marketing Master Plan, Annual Corporate Strategy 1-Pager, Product Portfolio Launch Overview |

### 2.3 Scenario-to-Architecture Playbook (实战场景速查组合)

| Presentation Scenario | Recommended High-Impact Archetype Combo | Primary Visual Center of Gravity (Focal Core) |
| :--- | :--- | :--- |
| **Hard-Tech / Product Keynote** | **Trade-off Triangle (#19)** + **Edge-Cloud Twin (#15)** + **Stage-Gate Leap (#14)** | Breakthrough self-developed core engine or `36–42pt` benchmark KPI |
| **AI / Agent System Architecture** | **Hourglass Protocol Waist (#11)** + **Dual-Loop Flywheel (#12)** + **Conditional DAG (#13)** | Central reasoning orchestrator / MCP thin-waist / feedback conversion valve |
| **Industrial Vision / Smart Factory** | **Edge-Cloud Continuum (#15)** + **Optical Backplane Bus (#17)** + **Value Driver Tree (#20)** | Edge real-time defect foundation model / single-line yield & ROI metric |
| **Tech / Security Architecture Review** | **Concentric Defense (#16)** + **Orthogonal Cross-Cutting (#18)** + **Engineering Matrix (#9)** | Zero-trust core data asset / single breakthrough layer (80% calm ground) |
| **CEO Strategy / BP / Brand Pitch** | **Strategy House (#22)** + **Industry Value Chain (#21)** + **Value Driver Tree (#20)** | Unified roof strategic claim / elevated value-chain chokepoint positioning |

### 2.4 Multi-Aspect-Ratio Canvas Presets & Orientation Adaptation Rules (全画幅比例适配规范)

Default canvas is **`16:9` (`13.333" × 7.500"`)**. Whenever the user targets reports, social cards, mobile screens, or vertical posters, initialize with `kit.new_presentation(aspect=...)` and inspect safe coordinates via `kit.get_canvas_layout(slide)` — **NEVER stretch, shrink, or cram a horizontal 16:9 layout onto square or portrait ratios!**

| Preset (Aliases) | Inches (`W × H`) | 150 DPI Pixels | Orientation | Max Horizontal Columns | Ideal Publishing Channels |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`16:9`** (`16-9`, **Default**) | `13.333" × 7.500"` | `2000 × 1125` | Landscape | `4 – 5` | Keynote / 发布会大屏 / 标准宽屏 PPT |
| **`3:2`** (`3-2`) | `12.000" × 8.000"` | `1800 × 1200` | Landscape | `3 – 4` | 深度图文配图 / 杂志报告 / 高清宽屏 |
| **`4:3`** (`4-3`) | `10.667" × 8.000"` | `1600 × 1200` | Landscape | `3 – 4` | 传统投影 / iPad / 咨询打印报告 |
| **`1:1`** (`1-1`) | `9.500" × 9.500"` | `1425 × 1425` | Square | `2 – 3` | 公众号次条 / X (Twitter) / 微信方图卡片 |
| **`3:4`** (`3-4`) | `8.250" × 11.000"` | `1238 × 1650` | Portrait | **`2`** | 小红书 / 知识海报 / 移动端阅读图 |
| **`2:3`** (`2-3`) | `8.000" × 12.000"` | `1200 × 1800` | Portrait | **`2`** | 展架海报 / 公众号竖版插图 / Pinterest |
| **`9:16`** (`9-16`) | `7.500" × 13.333"` | `1125 × 2000` | Tall Portrait | **`1 – 2`** | 手机全屏 / 短视频图文 / 竖屏长架构海报 |

**3 Mandatory Layout Transformation Rules by Orientation**:
1. **Landscape (`16:9` / `3:2` / `4:3`)**: Keep classic horizontal reading flow (Left → Right pipelines, horizontal `draw_hourglass_waist(orientation="horizontal")`, flanking Hub-Spoke wings, 3–5 side-by-side pillars or value-chain chevrons). On `4:3` / `3:2`, reduce horizontal column count by 1 (`3–4` cols) and enjoy extra vertical breathing room (`8.0"` height) for richer tier spacing.
2. **Square (`1:1`)**: Favor **center-anchored radial/concentric compositions** (`Hub-Spoke` with `2×2` flanking quadrants, `Concentric Shield Rings`, `Trade-off Triangle`, `Dual-Loop`, or balanced `3-tier` stacks with `2–3` columns max).
3. **Portrait (`3:4` / `2:3` / `9:16`)**: **Refactor horizontal flow into Top-to-Bottom vertical storytelling**:
   - Rotate `Hourglass`, `Pipeline`, `Value Chain`, and `Value Cascade` vertically (`draw_hourglass_waist(..., orientation="vertical")`, `draw_value_cascade_cone(..., direction="down")`, stacked vertical chevron/tier cards).
   - Limit side-by-side cards strictly to **`<= 2` columns** (never cram 3–4 columns onto `7.5–8.25"` width!); stack `3–5` generous vertical tiers with oversized central `Focal` centerpiece (`23–24pt Bold`) and optional bottom Hero KPI anchor (`30–34pt Bold`).
   - Use `kit.get_type_scale(density, aspect=...)` and `kit.draw_corner_brand_header(..., align="center"|"left")` so headers sit cleanly inside narrow portrait margins without wrapping or clipping.

---

## 3. Content Presentation Grammar (内容呈现形式)

### 3.1 Dual-Speed Reading Hierarchy (1-Second Focal Magnet -> 3-Second Silhouette -> 30-Second Spec)
Great architecture slides never force the viewer to read 60 equally loud boxes to grasp the point:
- **L00 单体主角场景下的视觉重心**: **ONE** undisputed centerpiece inside the diagram body (Central Engine Hub, Core Breakthrough Layer, Hero Transformation Chamber, or Dominant Center Pillar) occupying `10–25%` of diagram area — amplified simultaneously on **3 axes**: (1) high-saturation `focal_hi -> focal_mid -> focal_deep` solid/bi-hue gradient (`alpha 94–100%`) contrasting starkly against 80%+ quiet peripheral glass/porcelain, (2) oversized **`Focal` typography (`24–30pt Bold` standard / `22–26pt Bold` high-density; `Hero KPI 30–42pt Bold`)** standing `+4–8pt` above ordinary H2 headers, and (3) behind-layer spotlight bloom, concentric bezel/orbital ring, or elevated pedestal with converging sightlines.
- **L0 Macro Anchor (3-second scan)**: Hero slide title (`H1: 30–34pt Bold`) + 1 dominant geometric silhouette + 3–6 **eye-catching, unmistakable** tier/zone headers (`H2: 20–24pt Bold`, high-density `19–22pt Bold` with luminous accent bar/badge anchoring).
- **L1 Functional Zones & Modules**: Encoded through **material & luminance separation** (quiet translucent slab/card receding behind the solid focal core) + crisp module headings (`H3: 13.5–15.0pt Bold`, high-density `12.8–13.8pt Bold`, dedicated softer `text_h3` tint) that clearly step down from H2 (`>= 5.5–8.0pt` / `~1.5×` smaller) and clearly command Body text (`>= 4.5pt` / `~1.5×` larger).
- **L2 Sub-Modules & Chips**: Keep atomic labels crisp (`2–8` Chinese chars or short English acronym) in `H4 Body: 9.0–10.0pt Regular` (high-density `8.2–9.0pt Regular`, `bold=False`) with genuinely receded luminance (`text_body`, WCAG `>= 5:1`) so they never compete with H3 titles. Never stuff prose paragraphs inside 3D slabs.
- **L3 Narrative / Spec Separation**: When detailed descriptions or KPIs are required, park them in **clean editorial side columns** (`16% left spine / 46% 2.5D hero / 38% right spec` — NetEase CodeWave pattern) connected via `0.75pt` dotted leader lines with pin dots.

### 3.1.5 Visual Center of Gravity Blueprint by Archetype (22 大原型吸睛核映射)
下表是内容确有主角时的处理建议。等权关系使用共同基座、结果或可追踪的主轴，保留平行行列和同级节点的等值关系。

| Content Archetype | Nominated Visual Centerpiece (10–25% Area) | Color & Lighting Amplification | Focal Font Escalation | Quiet Peripheral Push-Back (75–90%) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Full-Stack Layers** | The **1 Core Value / AI Model / Platform Breakthrough Layer** (usually middle-upper tier) | `style="focal"` disc or `variant="focal"` iso slab + under-lip spotlight bloom + `1.8pt` blazing front lip | **`24–28pt Bold`** focal layer title (`#FFFFFF`) | Upper/lower tiers stay smoked glass or cool porcelain (`H2 20pt` on left spine) |
| **2. Panorama Atlas** | **Central Monolith / Core OS Engine** anchored at geometric center | `draw_focal_core_hub` or `draw_focal_hero_slab("monolith")` + radial converging glow | **`26–30pt Bold`** core title + micro badge | Peripheral districts use borderless luminance stepping (`H3 13.5pt`, `Body 8.5pt`) |
| **3. Data Pipeline / ETL** | **Central Processing / AI Reasoning Engine Chamber** (stage #2 or #3) | Saturated `focal` chamber + volumetric spotlight cone + alpha-ramped converging arrows | **`24–26pt Bold`** engine name + KPI badge | Input/output rails use calm translucent orbs/glass (`H2 20pt`, `H3 13.5pt`) |
| **4. Strategic Value Funnel** | **Value Synthesis Core / Apex Peak** inside the translucent Fresnel funnel | Glowing `draw_focal_core_hub("orb")` nested inside clear center + warm/cyan volumetric beam | **`24–28pt Bold`** core thesis + `32–40pt` Hero KPI | Outer funnel glass & orbiting satellites stay translucent (`H3 13.5pt`) |
| **5. Hub-Spoke Synergy** | **Luminous Center Core Hub** with concentric bezel & vernier ring | `draw_focal_core_hub("orb"|"hex", rings=2)` + `0.38` behind-layer bloom | **`26–30pt Bold`** hub title (`focal_text`) | Flanking spoke cards use `top_lit` / `light_elevated` quiet glass |
| **6. Closed-Loop Flywheel** | **Central North-Star Value Hub** inside the beveled stadium track / orbit | Elevated `focal` hub + sweeping `0%->100%` alpha-ramped directional loop arcs | **`24–28pt Bold`** north-star goal | Perimeter lifecycle stages use subtle glass pills (`H2 20pt` / `H3 13.5pt`) |
| **7. Multi-Pillar Framework** | **1 Highlighted Hero Pillar** (usually center pillar) OR **Illuminated Foundation Stage Core** | `style="focal_hero"` elevated `0.15"` taller + glowing top rim + spotlight beam | **`24–26pt Bold`** hero pillar title | Flanking pillars remain translucent `top_lit` monochrome glass (`H2 20pt`) |
| **8. Dual-Track / Overview-Zoom** | **Target Future-State Core** or **Zoomed Key Module** on right focus pane | High-saturation `focal` card/slab + converging S-spline bridge from left overview | **`24–28pt Bold`** key delta + `32–38pt` KPI | Left overview / legacy state stays desaturated low-contrast slate |
| **9. High-Density Matrix** | **1 Core Engine Band / Platform Heart Row** spanning center spine | `draw_focal_hero_slab("banner")` with saturated `focal` gradient cutting horizontally across calm neutral grid | **`22–26pt Bold`** focal band header (`#FFFFFF`) | 85%+ matrix cells use borderless porcelain/obsidian luminance stepping + `[ 标签 ]` |
| **10. Exploded Z-Strata** | **1 Highlighted Active Z-Layer** (the key innovation stratum) | `variant="focal"` isometric slab + bright vertical plumb-line callouts + front-V specular ridge | **`24–26pt Bold`** stratum title + bull's-eye pin | Other strata remain frosted semi-transparent glass (`alpha 45–65%`) |
| **11. Hourglass / Thin-Waist** | **Central Unified Protocol / Router Waist** bridging left & right fan-out | `draw_hourglass_waist` with glowing `focal` center monolith + translucent Fresnel collector wings | **`24–28pt Bold`** protocol/gateway title | Left input sources & right consumer scenarios stay quiet neutral cards |
| **12. Dual-Loop Coupled Flywheel** | **Crossover Value-Conversion Valve** uniting the fast & slow loops | `draw_dual_coupled_loops` with blazing `focal` center valve + vivid fast loop vs soft slow loop | **`24–26pt Bold`** crossover engine core | Perimeter stage annotations use calm `H3` + `Body` text without heavy boxes |
| **13. Conditional Routing DAG** | **Central Orchestrator / Planner Brain** dispatching dynamic branches | `draw_decision_node(style="focal")` + bright solid main path (`draw_routed_branch`) | **`24–26pt Bold`** orchestrator core | Fallback/retry/audit branches stay thin dashed low-contrast hairlines |
| **14. Stage-Gate Evolution** | **Current Breakthrough / Target Inflection Generation** (e.g. L4 / AI-Native) | `draw_evolution_step_ladder(focal_index=...)` with `variant="focal"` isometric step + luminous leap arc | **`24–28pt Bold`** breakthrough generation | Legacy/early stages recede into frosted semi-transparent steps (`alpha 50–70%`) |
| **15. Edge-Cloud Continuum** | **Differentiated Core Execution Tier** (usually Edge Real-Time Engine or Cloud Brain) | `draw_edge_cloud_stack(focal_tier=...)` + dual-color asymmetric uplink/downlink light beams | **`24–26pt Bold`** focal tier title + latency KPI | Adjacent physical/cloud layers remain cool monochrome glass/porcelain |
| **16. Concentric Shield Defense** | **Innermost Trusted Core Asset / Alignment Kernel** | `draw_concentric_shield_rings` stepping from whisper-thin outer perimeters to blazing `focal` core | **`24–28pt Bold`** core asset title | Outer defense perimeters stay low-opacity translucent shield shells |
| **17. Optical Backplane Bus** | **Central High-Speed Standard Backplane Bus** docking all modules | `draw_backplane_bus` full-span saturated spine + bright specular edges + glowing socket pins | **`24–26pt Bold`** bus/microkernel title | Upper app plugins & lower hardware drivers stay uniform quiet glass cards |
| **18. 3D Orthogonal + Cross-Cutting** | **Cross-Cutting Governance / AI Spine** OR **Core Intersection Hotspot** | `draw_crosscutting_pillar(style="focal")` cutting cleanly across calm horizontal grid | **`22–26pt Bold`** cross-cutting spine title | Main X×Y capability matrix stays quiet borderless luminance-stepped grid |
| **19. Trade-off Triangle** | **Central Breakthrough Technology Hub** resolving all 3 vertex tensions | `draw_tradeoff_triangle` with blazing center hub + converging tension light strings | **`24–28pt Bold`** breakthrough core + KPI | 3 outer constraint vertices stay calm muted glass orbs/cards |
| **20. Strategic Value Cascade** | **Top North-Star ROI Metric / Business Impact Apex** | `draw_value_cascade_cone` converging upward/rightward into oversized `draw_focal_kpi_anchor` | **`32–42pt Bold`** Hero ROI KPI + **`24pt`** apex | Supporting technical levers step down cleanly via `H3`/`Body` muted luminance |
| **21. Industry Value Chain** | **Our Strategic Chokepoint / Moat Stage** along the chain | `draw_value_chain_chevron(style="focal")` elevated `+0.12"` higher with saturated fill & bloom | **`24–26pt Bold`** moat positioning title | Upstream & downstream industry stages remain desaturated silver/slate chevrons |
| **22. Executive Strategy House** | **Unified Architectural Crown Roof** (or Central Core Platform Cross-Beam) | `draw_strategy_house_roof(style="focal")` glowing bevel pediment crowning quiet glass columns | **`24–30pt Bold`** strategic roof claim | Supporting pillars & 3-face foundation plinth stay calm architectural neutral |

### 3.2 Structural Spines & Framing Devices (Replacing Boxy Grids)
Instead of wrapping every section in thick closed rectangles, use architectural framing:
1. **Left Vertical Tier Spine**: Vertical `0.75-1pt` hairline track with circular anchor nodes (`●`) or diagonal slash marks (`/`) aligning tier labels cleanly to 3D discs or slabs.
2. **Input-Engine-Output Bilateral Spines**: Left vertical `Data / Input` orb rail (`10-14%` width) -> Central 2.5D Engine (`70-76%`) -> Concave collector light-brace -> Right `Action / Value` orb rail (`10-14%`).
3. **Right-Edge Vertical Accent Bar**: A crisp `3-4pt` solid vertical accent bar on the right edge of each tier to anchor right-side executive takeaways.
4. **Open-Ended Fading Brackets**: Top and bottom `0.75pt` hairline brackets whose vertical arms fade to `0%` opacity toward mid-height—framing without caging.
5. **Dual-Axis L-Bracket Arrows**: Two fading-tail directional arrows along the left (vertical) and bottom (horizontal) edges encoding overarching transformation axes (e.g., `全栈智能` + `全面云化`).
6. **Architectural Square-Bracket Tags `[ 数据模型 ]`**: Inside translucent glass chambers, replace box-inside-box pills with crisp open square brackets at `55-65%` opacity—cutting visual noise by ~60%.
7. **Weightless Smile-Arc Underlines**: Inside 3D perspective discs, drop rectangular boxes completely and ground floating text labels with subtle curved accent arcs (solid or dotted).

### 3.3 Typography Scale, Pure-Chinese Discipline & Luminance Hierarchy
- **Language Policy (Pure Chinese Default · Optional Below-CN Auxiliary EN)**:
  - **Default = 100% Pure Chinese**: Omit ALL decorative English eyebrows, English translations of headings, and English badge pills (`AI ARCHITECTURE`, `DATA INGESTION`, `CORE ENGINE`, `THIN WAIST`, `VERIFIER`, `PLAN & DESIGN`, etc.). Keep authentic technical acronyms/proper nouns naturally inside Chinese text (`AI`, `MCP`, `RAG`, `API`, `GPU`, `SLA`, `ROI`, `DevSecOps`, `PLC`).
  - **Optional Bilingual Mode (ONLY upon explicit user request)**: Append auxiliary English **STRICTLY BELOW** the Chinese headline/label (never above!), styled in whisper-small **`5.8–6.8pt Regular`** muted `text_en` (`68–75%` opacity, zero extra box padding) so it acts purely as subtle secondary reference without distorting layout geometry.
- **Font Family**: Clean geometric sans-serif (`PingFang SC` on macOS, `Microsoft YaHei` / `HarmonyOS Sans` / `Source Han Sans` cross-platform). Always set both Latin and East Asian (`<a:ea typeface="..."/>`) font declarations explicitly. **Avoid ambiguous multi-weight families where Regular accidentally resolves to Heavy.**
- **Mandatory 6-Tier Geometric Typographic Scale Ladder with Dedicated Focal Core (16:9 `13.333" × 7.5"` Canvas)**:
  Never drop 12pt from H1 to H2 and then crush H2 (`15pt`), H3 (`11.8pt`), and Body (`8.5pt`) into a cramped `6.5pt` band — AND never leave the central diagram centerpiece stuck at the exact same font size as secondary labels! Chinese square ideographs require a dedicated oversized **`Focal` tier (`24–30pt Bold`)** for the single visual centerpiece, followed by a true **`~1.45×–1.57×` geometric progression** across H2/H3/Body PLUS **4-step luminance/color separation**:

  | Level | Role | Standard (`15–50` nodes) | High-Density (`50–110` nodes) | Weight & Color Token | Step vs Next Level |
  | :--- | :--- | :---: | :---: | :---: | :--- |
  | **Hero KPI · 核心数字** | Floating Impact Metric (`99.99%`, `10×`, `4亿+`) | **`32 – 42 pt`** (Default `36pt`) | **`28 – 36 pt`** (Default `32pt`) | **Bold** · `focal_mid` / `focal_hi` | Instant quantitative visual magnet |
  | **H1 · 一级主标题** | Slide Hero Title / 全景主标题 | **`30 – 34 pt`** (Default `32pt`) | **`28 – 32 pt`** (Default `30pt`) | **Bold** · `text_title` (100%) | Top-left slide thesis anchor |
  | **Focal · 核心视觉焦点** | **Single Diagram Centerpiece / Core Hub / Breakthrough Layer** | **`24 – 30 pt`** (Default `26pt`) | **`22 – 26 pt`** (Default `24pt`) | **Bold** · `focal_text` (`#FFFFFF`) on saturated `focal` core | **`+4–8pt` (`1.20–1.40×`) above H2** — locks eye in 1s! |
  | **H2 · 二级标题（吸睛）** | Zone / Tier Spine / Supporting Pillar Header | **`20 – 24 pt`** (Default `22pt`) | **`19 – 22 pt`** (Default `20pt`) | **Bold** · `text_title` / brand accent + accent bar/badge | **`+6.5–8.0pt` (`1.50–1.57×`)** above H3 |
  | **H3 · 三级标题（模块）** | Module / Card / Sub-Group Title | **`13.5 – 15.0 pt`** (Default `14.0pt`) | **`12.8 – 13.8 pt`** (Default `13.2pt`) | **Bold** · dedicated softer **`text_h3`** tint | **`+4.5–5.0pt` (`1.47–1.55×`)** above H4 |
  | **H4 · 四级正文（退让）** | Capabilities / Atomic Chips / `[ 标签 ]` / Bullets | **`9.0 – 10.0 pt`** (Default `9.5pt`) | **`8.2 – 9.0 pt`** (Default `8.5pt`) | **Regular** (`bold=False`) · receded **`text_body`** | `+2.0–2.5pt` above Micro; WCAG `>= 5:1` |
  | **Micro · 五级微标** | Footnotes / Step Indices / Optional Below-CN Auxiliary EN | **`5.8 – 6.8 pt`** (Default `6.2pt`) | **`5.8 – 6.4 pt`** (Default `6.0pt`) | **Regular** · muted `text_en` (`68–75%`) | Pure CN by default; EN only below CN on request |

  - **Anti-Compression & Focal Floors**: Always maintain **`Focal >= 22pt` (`>= H2 + 3pt` when co-occurring with H2)**, **`H2 >= 18pt`**, **`(H2 - H3) >= 4.5pt` & `H2 / H3 >= 1.35×`**, **`(H3 - Body) >= 3.5pt` & `H3 / Body >= 1.38×`**, **`(H2 - Body) >= 9.0pt` (`>= 2.0×`)**, and `H1 / Body >= 2.8×`. Never shrink Focal, H2, or H3 to fit cramped containers — tighten copy or widen the container instead!
- **4-Step Luminance & Color Ladder (Dark Mode)**:
  - **H1 & H2 Primary Headlines / Focal Core (`text_title`)**: `#FFFFFF` (100% opacity, Bold) or focal `#FFE29E` / `#FFB84D` / `#64F0C8` with luminous vertical accent bar or badge — `15–16:1` contrast.
  - **H3 Module / Card Headers (`text_h3`)**: Distinct cool/warm tinted secondary heading (`#B8E7FF` midnight, `#F5DEC4` obsidian-amber, `#B5EEF4` abyssal-teal, `#DDD2FF` obsidian-violet; Bold) — `11–12.6:1` contrast, clearly 1 notch softer than pure white H2!
  - **H4 Body Capabilities & Atomic Tags (`text_body`)**: Calm receded slate-tint (`#8AAAD0`, `#ACA096`, `#7FB0B8`, `#9D98B8`; **Regular**) — `5.7–6.8:1` contrast (effortlessly legible WCAG AA+, yet visually steps cleanly behind H3!).
  - **Micro Eyebrows & Ghost Watermarks (`text_en`)**: Muted `#6389BD` / `#9C856F` / `#558B94` (`3.5–4.5:1`); Ghost watermarks (`01`, `AI ARCHITECTURE`) at `6–10%` opacity only in open breathing zones.
- **4-Step Luminance & Color Ladder (Light Mode)**:
  - **H1 & H2 Primary Headlines (`text_title`)**: Deepest Navy/Espresso `#0F2752` or `#1C1715` (100% Bold) or focal `#2B67D9` / `#F16709` — `14–16:1` contrast.
  - **H3 Module / Card Headers (`text_h3`)**: Refined Mid-Deep Cobalt/Espresso `#234E8C` or `#463932` (Bold) — `8–10:1` contrast, distinctly lighter than jet-ink H2.
  - **H4 Body Capabilities & Atomic Tags (`text_body`)**: Architectural Cool/Warm Slate `#566E8E` or `#73665F` (**Regular**) — `5.0–5.2:1` contrast, cleanly receding behind H3.
  - **Micro Eyebrows & Footnotes (`text_en`)**: Muted Slate `#829BBF` or `#9B8D84` (Regular, uppercase EN `spc="100-180"`).
- **Floating Tabular KPI Anchors**: Pull quantitative numbers (`90%+`, `46.52 Gbps`, `4亿+`) out of cramped boxes into clean open space or dedicated luminous KPI capsules (`24-36pt Bold` numeral + `9pt` muted descriptor).

### 3.4 Density & Negative Space Budgets
- **Executive Keynote / Conceptual Slide**: `15-35` atomic labels, `35-45%` clean breathing canvas, `8-12%` outer margins.
- **Standard Enterprise Architecture Slide**: `25-50` atomic labels across `3-5` vertical tiers and `3-5` horizontal columns, `20-30%` clean breathing canvas.
- **Reference Capability Atlas**: `50-110` labels ONLY viable if `>= 88%` of the slide stays neutral monochromatic (light silver or dark obsidian) and strict orthogonal/radial alignment is maintained; minimum body font `8.5pt` for print/screen, `10pt` for keynote projection.

---

## 4. Spatial Geometry Ratios (Empirically Calibrated)

1. **Perspective Ellipse Foreshortening (`H / W`)**:
   - Sleek executive floating saucers / discs: **`0.22 - 0.30`** (~15°-18° elevation).
   - Funnel mouths / Venn discs requiring interior text: **`0.30 - 0.36`**.
   - **Hard Ceiling**: Never exceed `0.42` for 3D perspective plates (above `0.42` ovals look flat and squashed).
   - **Stacked Vertical Overlap**: Overlap consecutive perspective discs by **`25% - 40%`** of disc height so translucency creates authentic atmospheric depth while leaving front lips unobstructed.
   - **Camera-Elevation Progressive Flattening (Advanced)**: For 4-5 stacked planes viewed near eye level, progressively flatten `H / W` from bottom to top, respecting the ceiling above and leaving room for horizontal labels.
2. **True 30° Isometric Projection**:
   - Axes strictly locked to `±30°` (`cos 30° = 0.8660`, `sin 30° = 0.5000`, diamond `W : H ≈ 1.732 : 1` or crisp `2 : 1` pixel-grid isometric) and `90°` verticals.
   - **Wafer-Thin Architectural Slab Rule**: Extruded side wall thickness MUST be **`3% - 7%` of diagonal width** (max `10%` on tiny cubes). Chunky walls (`> 15%`) look like toy blocks.
   - **Exploded Strata Plumb Registration**: Vertically exploded slabs share identical center X and vertex X coordinates, anchored by `0.5-0.75pt` vertical dotted plumb lines dropping straight from front corners.
3. **Oblique 45° Extrusion (Zero-Skew Text Rule)**:
   - Keep front face strictly `0°` horizontal/vertical so Chinese text stays 100% crisp and unskewed; extrude thin `45°` upper-right top & side glass facets with offset `<= 6-8%` of box width.
4. **Connector Geometry Rules**:
   - **Never use chunky default block arrows.**
   - **Directional Energy**: Use **alpha-ramped fading-tail arrows/ribbons** (`0%` alpha at tail -> `100%` at tip) or **thin motion-blur light bars** (`6pt` tall, `0% -> 100%` alpha).
   - **Technical Callouts**: Use `0.75pt` orthogonal L-leaders or `45°` dogleg hairlines terminating in **`3.5-4.5pt` solid beads (`●`)** or **concentric bull's-eye ring sockets (`⊙`)**.
   - **Isometric Data Buses**: Route strictly along `±30°` axes with small rounded bends (`6-10px`) or parabolic dotted arcs vaulting over physical security walls.
   - **Hub-to-Wing Flows**: Use `0°`-tangent cubic Bezier S-curves or expanding translucent light-cone trapezoids (`alpha 32% -> 0%`).
