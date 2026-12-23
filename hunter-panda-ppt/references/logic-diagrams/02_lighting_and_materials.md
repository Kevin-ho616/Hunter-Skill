# Lighting, Gradients, Material Texture & Exquisiteness Bible

> **Why naive native-PPT diagrams look "rough" while master-crafted ones look "expensive":**
> Structure gets you to 60%. The final 40% — **texture, luminosity, precision, and design authority** — comes entirely from **5 measurable physical lighting laws**: (1) Analogous hue-shifted surface gradients, (2) Directional specular rim strokes (front-bright / rear-fading), (3) Stratified hue-tinted shadows & decoupled atmospheric blooms, (4) Calibrated 3-face isometric luminance ratios + wafer-thin geometry, and (5) Ruthless 90/8/2 color restraint & architectural micro-details.

以下色值、明暗比例和透明度用于重建近似观感。参考图的扁平像素只显示合成结果，原始图层参数需要在新图中试配。

---

## 1. The 6 Curated Executive Theme Palettes (Zero Rainbow Chaos)

单核心演示页可用 85/10/5 或 90/8/2 起稿。大面积用中性底色，结构色组织层级，少量亮色指向主角。多状态对比先保证状态可区分、同类同色，必要时补文字或符号。

### Light-Mode Themes (Never stark flat `#FFFFFF` void — reserve pure white for specular highlights & elevated cards!)

#### Theme 1: `porcelain_azure` (Tech / AI / SaaS / Feishu / NetEase / RayData Style)
- **Canvas Radial Wash**: Center `#FFFFFF` -> Mid `#F4F8FE` -> Corners `#E3EEFC` (or cool alabaster `#EFF4FA` so `#FFFFFF` cards & specular rims visibly pop!)
- **Glass Surfaces**: `#FFFFFF` (88–95% alpha) -> `#E6F1FE` -> `#C9E0FC`
- **Primary Hue Ladder (Analogous Cyan -> Cobalt -> Indigo)**: `#67B2FF` -> `#3476E8` -> `#1C4BB8`
- **Subtle Warm Accent (<= 8% area, e.g., mid halo or secondary orb)**: `#FFFBF5` -> `#EFE0C9` -> `#C79F73` -> `#8C6842`
- **Hero Focal Core Engine (`focal_*` — Visual Center of Gravity)**: Electric Sapphire Gradient `#4DA3FF` (`focal_hi`) -> `#1D5BE0` (`focal_mid`) -> `#0C2D7A` (`focal_deep`), Specular Rim `#B8DCFF`, Ambient Floor Bounce `#3B82F6`, Hero Text `#FFFFFF` (`24–30pt Bold`) — locks focus instantaneously amid 85% ice-porcelain!
- **Typography (4-Step WCAG AA Luminance)**: H1/H2 `#0F2752`, H3 `#234E8C`, H4 Body `#435B7B`, Muted `#4E6787` (all `>= 4.8:1`), Micro EN `#647FA4`
- **Tinted Ambient Shadow**: `#8BAEDB` / `#BFD3EE` (NEVER black!)

#### Theme 2: `alabaster_amber` (Alibaba Cloud / Architectural Isometric / Neumorphic Style)
- **Canvas**: Architectural off-white / alabaster **`#F5F6FA`** or **`#EEEEEE`** (L=238, 17 luminance steps below pure white so `#FAFAFA` bevels catch light!)
- **Porcelain Slabs**: Top `#FFFFFF` / `#FFFDF9`, Lit Wall `#F3ECE6` / `#E9ECEF`, Shadow Wall `#DFD4CB` / `#D3D8E0`
- **Primary Accent Ladder (Surgical Orange -> Peach-Gold)**: `#F16709` -> `#FA8B38` -> `#FEB17D` -> `#FEEAD5` (bounce pool)
- **Hero Focal Core Engine (`focal_*` — Visual Center of Gravity)**: Molten Vermilion-Orange Gradient `#FF9233` (`focal_hi`) -> `#C94300` (`focal_mid`, WCAG `4.90:1` vs `#FFFFFF`) -> `#8A2500` (`focal_deep`), Specular Rim `#FFE2C4`, Floor Bounce `#FF7A1A`, Hero Text `#FFFFFF` (`24–30pt Bold`) — reserve exclusively for the 1 hero centerpiece while 85% stays cool porcelain!
- **Technical Ink & Hairlines**: Deep Espresso Charcoal `#2B2523` / `#38200F` (warmer and sharper than cold grey!)
- **Typography (4-Step WCAG AA Luminance)**: H1/H2 `#1C1715`, H3 `#463932`, H4 Body `#645852`, Muted `#756860` (all `>= 4.9:1`), Micro EN `#7F7168`
- **Tinted Ambient Shadow**: Warm Sand-Taupe `#D8C7B8` or Cool Slate `#CFD5DF`

### Dark-Mode Themes (Never flat dead `#000000` with uniform neon cages!)

#### Theme 3: `midnight_cyan` (Cloud / AI / Big-Screen / Huawei AIOps / Tencent Security / Data Lake Style)
- **Canvas Radial Spotlight**: Center `#0A1D4D` -> Mid `#051133` -> Corners `#02081A` (subtle ~2:1 vignette)
- **Translucent Glass Slabs**: `#182F63` (top) -> `#0B1D48` (bottom) at `55–72%` alpha; Lit Tier `#077FB5` -> `#0E327C`
- **Specular Rim & Fresnel Highlight**: Electric Ice-Cyan **`#C8F4FF`** -> **`#26DAC7`** -> `#1F7CEB`
- **Hero Focal Core Engine (`focal_*` — Visual Center of Gravity)**: Incandescent Amber-Gold Contrast Core `#FFD45C` (`focal_hi`) -> `#C45100` (`focal_mid`, WCAG `4.64:1` vs `#FFFFFF`) -> `#7E2800` (`focal_deep`), Spotlight Bloom `#FF9E1B`, White-Gold Rim `#FFF0C2`, Hero Text `#FFFFFF` (`24–30pt Bold`) — locks viewer attention in <1s amid 90% cool sapphire!
- **Typography (4-Step WCAG AA Luminance)**: H1/H2 `#FFFFFF`, H3 `#B8E7FF`, H4 Body `#92B4DA`, Muted `#799AC8` (`>= 5.2:1`), Micro `#789AC9`

#### Theme 4: `obsidian_amber` (Executive Keynote / Alibaba Cloud Design / Moore Threads MUSA Style)
- **Canvas Studio Matte**: Radial warm obsidian `#222120` (upper-center) -> `#151516` -> `#101012` (corners)
- **Smoked Glass & Matte Slabs**: Directional `#4E3F33` -> `#1F1E1C` (smoked bronze discs) OR machined graphite `#343434` -> `#525254` (louver slabs)
- **Incandescent Accent Ladder (Ember -> Copper -> Molten Gold -> Peach Specular)**: `#2B1408` -> `#80300C` -> `#EA5F0C` -> `#FEA606` -> `#FFE0C0`
- **Hero Focal Core Engine (`focal_*` — Visual Center of Gravity)**: Forged Molten Copper-Gold `#FFC45E` (`focal_hi`) -> `#C64300` (`focal_mid`, WCAG `5.00:1` vs `#FFFFFF`) -> `#7A1F04` (`focal_deep`), Radiant Bloom `#FF8A1E`, Rim `#FFE8C8`, Hero Text `#FFFFFF` (`24–30pt Bold`) — blazes sharply against matte charcoal tiers!
- **Typography (4-Step WCAG AA Luminance)**: H1/H2 `#FFFFFF`, H3 `#F5DEC4`, H4 Body `#B4A89E`, Muted `#978D85` (`>= 4.7:1`), Micro `#A28C77`

#### Theme 5: `abyssal_teal` (C-Suite Summit / Cyber / Modern Minimalist Dark Style)
- **Canvas**: Abyssal forest-teal black `#030A0C` (top) -> `#01222B` (bottom)
- **Top-Lit Fading Glass Cards**: Translucent `#092228` (`45%` alpha), top rim `#D8FFFF` (100%) -> `#4CA7B2` (40%) -> `0%` bottom fade
- **Metallic Beveled Ring**: `#09272D` -> `#27555B` -> `#50B5C1` -> `#D8FFFF` specular front lip
- **Hero Focal Core Engine (`focal_*` — Visual Center of Gravity)**: Bioluminescent Aurora Emerald-Teal `#24D6C0` (`focal_hi`) -> `#077872` (`focal_mid`, WCAG `5.33:1` vs `#FFFFFF`) -> `#043E44` (`focal_deep`), Bloom `#3BF5D0`, Rim `#DCFFF8`, Hero Text `#FFFFFF` (`24–30pt Bold`)
- **Typography (4-Step WCAG AA Luminance)**: H1/H2 `#FFFFFF`, H3 `#B5EEF4`, H4 Body `#86B8C0`, Muted `#6E9DA5` (`>= 5.4:1`), Micro `#6B9EA6`

#### Theme 6: `obsidian_violet` (UX / Experience Design / Modern Product SaaS Dark Style)
- **Canvas**: Neutral matte obsidian **`#161618`** (zero blue muddiness so violet glows purely!)
- **Smoked Indigo Cones & Glass**: `#272844` -> `#524D83` (`18–38%` alpha)
- **Bi-Hue Active Glass Sweep (45°)**: Orchid Pink `#EE8EF9` -> Electric Periwinkle `#525BE2` (paired with recessed slate `#6A7693` -> `#373C49` on secondary cards!)
- **Specular Lavender Rim**: `#D5B4FF` -> `#A275FF` -> `#353B91`
- **Hero Focal Core Engine (`focal_*` — Visual Center of Gravity)**: Electric Bi-Hue Orchid-to-Indigo `#F48BF8` (`focal_hi`) -> `#7B35EA` (`focal_mid`, WCAG `5.93:1` vs `#FFFFFF`) -> `#3622A8` (`focal_deep`), Radiant Bloom `#C66BFF`, Rim `#F7D4FF`, Hero Text `#FFFFFF` (`24–30pt Bold`) — unleashes vivid energy while recessed slate cards stay quiet!
- **Typography (4-Step WCAG AA Luminance)**: H1/H2 `#FFFFFF`, H3 `#DDD2FF`, H4 Body `#A6A0C2`, Muted `#908AAD` (`>= 4.6:1`), Micro `#9886C9`

---

## 2. The 5 Universal Lighting & Material Craft Laws

### Law 1: Analogous Hue-Shifted & Alpha-Fading Surface Gradients
- **Never darken a fill by mixing pure black/grey** — shift hue `15°–35°` as luminance changes:
  - Warm glow: `#FFE0C0` (peach-white) -> `#FEA606` (gold) -> `#EA5F0C` (orange) -> `#80300C` (copper) -> `#28170E` (ember).
  - Cool glass: `#D8F4FF` (ice) -> `#4EB8FF` (sky) -> `#2563EB` (cobalt) -> `#122B78` (indigo).
- **Cross-Surface Directional Sweep**: Even seemingly flat matte discs/cards need a subtle **12%–20% luminance sweep** aligned to a single global key light (usually **Top-Left 135°** or **Front-Center Top 90°**). Example: `#096` smoked glass discs sweep `#4E3F33` (left) -> `#1F1E1C` (right); `#183` graphite slabs sweep `#343434` (top) -> `#535353` (bottom louver relief).
- **Alpha-Ramp Directional Energy**: Volumetric cones, light fans, swimlane caps, and arrow tails MUST fade smoothly to **`alpha = 0%`** at their origin so shapes dissolve organically into the canvas instead of ending with harsh vector cuts.

### Law 2: Directional Specular Rim Strokes (The #1 "Exquisiteness Multiplier")
Uniform solid `1.5pt` borders scream "default PowerPoint". Replace ALL uniform borders with one of these 5 master rim techniques:
1. **Horizon-Fading Perspective Disc Rim (`90°` Gradient Stroke)**:
   - On EVERY tilted 3D ellipse (`H:W = 0.22–0.34`), apply a `90°` vertical `<a:gradFill>` to BOTH the fill AND the `<a:ln>` stroke:
   - Stroke Stop `0%` (rear 12-o'clock arc): accent or dark rim at **`alpha = 8%–15%`** (fades cleanly into atmospheric horizon!).
   - Stroke Stop `65%`: mid accent at `alpha = 65%`.
   - Stroke Stop `100%` (front 6-o'clock lip closest to viewer): razor-bright specular `#FFFFFF` / `#C8F4FF` / `#FEA606` at **`alpha = 95%–100%`**, width `1.0–1.5pt`.
2. **Top-Lit Fading-Border Glass Monolith (`#243` Technique)**:
   - On vertical dark glass cards, stroke width `1.0–1.25pt` vertical `<a:gradFill>`: Top `0%` pure `#D8FFFF` (`alpha 100%`) -> Mid `45%` brand tint (`alpha 35%`) -> Bottom `100%` **`alpha 0%`**!
3. **Recessed Bottom LED Hairline Strip (`#183` Moore Threads Technique)**:
   - On matte dark horizontal tiers, omit outer borders completely; place a `1pt` horizontal line along the bottom edge with a 3-stop `0°` horizontal gradient: `0%` accent at `alpha 0%` -> `50%` accent (`#FF671D` / `#38BDF8`) at `alpha 70%` -> `100%` accent at `alpha 0%`.
4. **Cut-Crystal 135° Bevel Rim (`#196` Light-Mode Glass)**:
   - On light-mode frosted glass rings/cards, stroke width `1.25–1.5pt` diagonal `135°` gradient: Top-Left `0%` pure `#FFFFFF` (`95%` alpha, catching key light) -> Bottom-Right `100%` cool accent tint `#6B99EA` (`75%` alpha, shadow bevel).
5. **Corner-Only Specular Brackets (`#122`)**:
   - Translucent glass plate with whisper `0.75pt` `30%`-white border overlaid with short `1.75pt` `100%` `#FFFFFF` corner accent ticks at vertices.

### Law 3: 3-Tier Physical Shadow & Bloom Stratification
Never slap PowerPoint's default harsh black drop shadow (`#000000`, 40% alpha, `dist=3pt, blur=4pt`) onto every shape! Separate shadows by physical role:

| Mode | Layer 1: Contact Shadow | Layer 2: Ambient Elevation Shadow | Layer 3: Emissive Bloom / Bounce Pool |
| :--- | :--- | :--- | :--- |
| **Light Mode** | Tight, crisp under 3D feet/icons: `blur=3-5pt`, `dy=2-3pt`, **hue-tinted dark slate/brown** (`#2D3F5E` or `#5C4332`) at **`12–18%` alpha** | Wide, airy floor float: separate duplicate shape underneath shifted `+12–20pt` down, filled with **brand-tinted pastel** (`#BACFE8` / `#DFCFC0`) at **`22–32%` alpha** + `<a:softEdge rad="14-20pt"/>` | Reflected color bleed under glowing focal elements (e.g., `#FEEAD5` amber or `#E8D1D5` coral radial gradient oval `32% -> 0%` alpha directly on the white slab below!) |
| **Dark Mode** | Tight dark footprint `#02050B` (`blur=4-6pt`, `65%` alpha) ONLY under solid isometric machines seated on a lit deck (`#091`) — NEVER dark shadows floating in dark void! | Sculpted bas-relief ONLY (`#048`): soft `#000000` (`55%` alpha, `blur=18pt`) carving grooves between matte charcoal rings | **Decoupled Behind-Layer Radial Bloom** (NEVER ugly default `<a:glow>`): separate behind-layer ellipse with `path="circle"` radial gradient (`accent` at **`24–35%` alpha -> `0%`**) placed **behind** the orb OR **under** the front lip of floating slabs (`#154/#155`) so foreground edges stay razor-sharp! |

### Law 4: Calibrated 3-Face Isometric Luminance Ratios & Wafer-Thin Geometry
**NEVER use PowerPoint's built-in `<a:sp3d>` 3D extrusion/bevels** (they render aliased plastic edges and muddy lighting). Construct every isometric slab from **3 snapped native `<a:custGeom>` polygons** (Top + Left-front wall + Right-front wall, zero dark face outlines) + **1 overlaid front-edge specular highlight hairline**:

| Material Class | Top Face | Left Face (Key-Lit) | Right Face (Shaded) | Wall Thickness Ratio | Front Edge Highlight |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Light Porcelain / Ceramic (`#050, #204, #297`)** | **100%** (`#FFFFFF` / `#F0F1F3`) | **88–93%** (`#EAEFF5` / `#F2EAE4`) | **78–84%** (`#D5DFEC` / `#E0D3C8`) | **`3%–6%`** of diag width | `0.75pt` pure `#FFFFFF` (`90%` alpha) along front-top V ridge |
| **Light Saturated Prism (`#152, #228, #280`)** | **100%** (`#73B4FA` / `#FCC475`) | **72–85%** (`#376CEB` / `#FDA510`) | **45–60%** (`#2046B3` / `#E27200`) | **`5%–9%`** of diag width | `0.75pt` pale tint (`#D6ECFF` / `#FFE8C2`) along top front V |
| **Dark Matte Architectural (`#088, #145`)** | **100%** (`#C4C4C4` or `#2E3140`) | **50–60%** (`#5D5D5D` or `#4A4950`) | **28–35%** (`#3D3D3D` or `#131722`) | **`6%–10%`** of diag width | `0.75pt` crisp silver/cyan ridge (`#525666` / `#8EBACA`) |
| **Dark Holographic Glass (`#154, #155, #270`)** | **100%** (`#182C51` `65%` alpha) | **78%** (`#0D244C` `75%` alpha) | **55%** (`#071838` `85%` alpha) | **`3%–6%`** wafer (or infinite alpha-fading floor plinth!) | **`1.25pt` neon Fresnel gradient** (`#D9F6FF` center corner -> `#26DAC7` -> `#184688`) |

### Law 5: Fresnel Glass Cones, Ceramic Orbs & Atmospheric Micro-Details
1. **Horizontal Fresnel Glass Funnel / Cylinder (`#018, #079, #188, #226`)**:
   - Real curved glass is **MORE transparent in the middle** (facing the viewer head-on) and **brighter/more opaque at the left & right grazing edges**!
   - Build cones/funnels with a **`0°` horizontal 5-stop gradient**:
     - `0%` edge: bright rim tint (`alpha 58–68%`)
     - `20%`: mid glass (`alpha 32–40%`)
     - `50%` center: clear center (`alpha 12–22%` on dark / bright luminous core on light!)
     - `80%`: mid glass (`alpha 32–40%`)
     - `100%` edge: bright rim tint (`alpha 58–68%`)
   - Add a crisp **front-lit rim ellipse** on top + optional **echo-ghost inner strata** (`12–18%` alpha) so internal structures glow through!
2. **3D Ceramic / Optical Spheres (`#022, #120, #140, #168, #174`)**:
   - Base sphere: off-center radial gradient (`cx=0.32, cy=0.26`) with **4 analogous hue-shifted stops** (bright pastel highlight -> vivid midtone -> deep shadow -> subtle brighter rim bounce at `100%`!).
   - Separate soft-edged upper-left specular highlight oval (`<a:softEdge rad="8-10pt"/>`, pure `#FFFFFF` at `40–48%` alpha) positioned **ABOVE** centered text so white labels stay 100% crisp.
   - Optional **machined recessed double-bezel collar** (`1.15×` diameter dark-slate/frosted ring behind orb) on dark slides (`#022`) or **inverted Fresnel glow** (darker core -> bright lavender/cyan outer rim, `#041`).
3. **Z-Depth Orbit Attenuation (`#113, #140`)**:
   - Split every orbit wrapping a central 3D cone into **Back-Arc (`180°–360°`, low alpha, Z-behind)** and **Front-Arc (`0°–180°`, bright specular, Z-front)**.
   - Shrink rear orbit nodes to **`0.80×`** diameter and lower luminance/alpha by **`45%`** so the brain reads instantaneous 3D depth.
4. **Whisper Architectural Micro-Details (<= 8% contrast)**:
   - Faint `+` crosshair drafting grid (`#260, #117`), faint `30°` isometric blueprint grid (`#086, #228`), or subtle `2×2` corner registration micro-dots `::::` (`#103`).
   - Delicate `0.5pt` radial vernier tick-mark scales along outer orbital arcs (`#196, #074`).
   - Concentric bull's-eye target pins `⊙` at leader endpoints (`#091, #154`).
   - Echo-ghost stacked translucent cards (`35%` and `15%` alpha offset behind primary card, `#152`).

### Law 6: Single Visual Center of Gravity — Tri-Axis Focal Amplification (视觉重心法则：静默周遭 × 颜色/字号/光影强聚核)
以下三项服务于有明确主角的构图。等权、矩阵或路径型构图，将视觉重点放在共同承台、结果行或轨迹上，参看 [实图构图指南](06_reference_construction.md)。
1. **Chromatic Dominance Differential (颜色冲击力差值)**:
   - **Peripheral 80–85%**: Keep supporting slabs, cards, and lanes at **low saturation (`S <= 0.30`)** or translucent smoked/porcelain alpha (`0.45–0.85`).
   - **Focal Centerpiece (10–25% area)**: Apply the theme's **high-saturation solid/bi-hue `focal_hi -> focal_mid -> focal_deep` gradient (`S >= 0.70`, `alpha 0.94–1.00`)** — NEVER dilute the focal centerpiece to transparent grey, and NEVER splatter the focal color onto >30% of peripheral boxes!
2. **Focal Typography Escalation (核心字号加大强化)**:
   - Elevate the centerpiece title to **`focal` (`24–30pt Bold` standard / `22–26pt Bold` high-density)** in razor-crisp `focal_text` (`#FFFFFF`, contrast `>= 7:1`), visibly **`+4–8pt` (`1.20×–1.40×`) larger than ordinary H2 zone headers** and **`~2.6–3.0×` larger than H4 body labels**.
   - Pull flagship numbers out of prose into oversized **`kpi` (`30–42pt Bold`)** focal anchors (`draw_focal_kpi_anchor`).
3. **Luminous & Geometric Magnetism (光影聚核 + 体量托举)**:
   - Surround the focal centerpiece with a **boosted behind-layer radial bloom** (`peak_alpha = 0.34–0.42` dark) or **vivid hue-tinted floor bounce pool** (`alpha = 0.24–0.32` light), **heavier specular rim stroke** (`1.5–2.0pt` `focal_rim` vs `0.75–1.0pt` peripheral borders), and optional **concentric vernier/bezel rings** (`draw_focal_core_hub`) or **elevated hero banner/monolith** (`draw_focal_hero_slab`).
   - Follow real direction and ports. Use light or edge contrast for emphasis when there is no transfer to draw.
4. **High-Order Archetype Material Grammar (Archetypes 11–22)**:
   - **Hourglass & Value Cascade**: Translucent Fresnel collector wings (`alpha 12–48%` tapering to `0%` at outer mouths) framing a solid full-opacity `focal` waist/apex.
   - **Dual Coupled Loops & Concentric Shields**: Differentiate loop cadence or defense depth strictly by stroke weight & opacity (fast/inner ring `1.6–2.0pt` bright `focal_rim`; slow/outer ring `0.85–1.1pt` `30–55%` alpha).
   - **Backplane Bus, Value Chain & Strategy House**: Treat the bus/moat/crown as machined architectural hardware — horizontal metallic/saturated gradient + crisp top/bottom `1.4–1.8pt` specular bevel hairlines + soft floor bounce pool (light) or decoupled under-bloom (dark).

---

## 3. Fourteen Ironclad Anti-Patterns (Rough vs. Refined Audit Checklist)

Before finalizing ANY native PPT logic diagram, audit against all 14 failure modes:

| # | ❌ Rough / Amateur Sign | ✅ Refined Executive Standard |
| :---: | :--- | :--- |
| 1 | Flat dead `#FFFFFF` or `#000000` canvas | Subtle radial studio vignette (`#FFFFFF->#E5EFFC` or `#EFF4F7` alabaster; `#222120->#111112` or `#0A1D4D->#02081A`) |
| 2 | Uniform `1.5–2pt` solid borders boxing every card & ellipse | Horizon-fading gradient strokes (`90°`), top-lit fading-border cards (`100%->0%`), recessed LED strips, or borderless `10%` luminance stepping |
| 3 | PowerPoint built-in `<a:sp3d>` chunky 3D extrusions | Hand-built 3-polygon `custGeom` wafer-thin slabs (`3–7%` wall) with calibrated Top/Left/Right luminance ratios + front hairline ridge |
| 4 | Heavy black `<a:outerShdw>` on light slides or fuzzy `<a:glow>` on text | Light: 2-layer hue-tinted ambient `<a:softEdge>` floor shadow + tight contact shadow. Dark: decoupled behind-layer radial bloom (`25–35%->0%`) |
| 5 | Rainbow 5–7 color palette ("confetti salad") | Strict `85/10/5` palette: 1 neutral ladder + 1 primary analogous hue ramp + max 1 focal accent (`<= 10%` area) |
| 6 | Flat uniform ellipses (`H:W > 0.42`) looking like stickers | Foreshortened `H:W = 0.22–0.34`, cross-surface directional fill, bright front lip fading to `10%` alpha rear arc |
| 7 | Opaque stacked slabs hiding everything beneath | Translucent glass (`12–65%` alpha), Fresnel center-clear funnels, echo-ghost acrylic cards, infinite alpha-fading floor plinths |
| 8 | Box-inside-box nested pill clutter & text crammed to edges | Architectural `[ 标签 ]` brackets, smile-arc labels, generous `>=25%` cell padding, detailed specs moved to side editorial columns |
| 9 | Chunky default block arrows & crooked spaghetti lines | `0%->100%` alpha-ramped directional arrows/ribbons, `0.75pt` L-leaders with `●`/`⊙` pins, `±30°` routed isometric buses, `0°`-tangent S-splines |
| 10 | Compressed 2/3/4 hierarchy (`H2 15pt / H3 11.8pt / Body 8.5pt` with identical white/black H2 & H3 blurring together) or broken CJK weights | Explicit `PingFang SC` (`<a:latin>` + `<a:ea>`), true geometric 6-tier ladder (`H1 30–34pt -> Focal Core 24–30pt Bold >> Eye-Catching H2 20–24pt Bold + anchor >> H3 13–15pt Bold in softer text_h3 >> H4 Body 8.5–10pt Regular in receded text_body > Micro 6.5–7.5pt`), `0°` unskewed readable text |
| 11 | Flat democratic brightness / zero visual center of gravity (all modules share identical muted color, alpha, and `14–18pt` font size — eye wanders with no anchor) | **Single Visual Center of Gravity**: 1 centerpiece (`10–25%` area) upgraded via `focal` saturated gradient (`alpha 95–100%`) + enlarged **`24–30pt Bold`** core title (`+4–8pt` over H2) + boosted behind-layer bloom & `1.6–2.0pt` bright rim, while 80% peripheral zones stay calm low-saturation glass/porcelain |
| 12 | Unrequested decorative English eyebrows, translations & badge pills (`AI ARCHITECTURE`, `THIN WAIST`, `VERIFIER`, `PLAN & DESIGN`) cluttering Chinese slides or sitting above Chinese titles | **Pure Chinese by Default**: Zero auxiliary English eyebrows/badges (keep authentic acronyms like `AI`/`MCP`/`RAG` naturally inside CN copy). Only add bilingual English when explicitly requested — placed strictly **below** Chinese in whisper-small `5.8–6.8pt` muted `text_en` without altering layout |
| 13 | Russian-doll box nesting (`>= 3` nested rounded cards with shadows), equal intra/inter-group gaps, or mixing centered headers with left-aligned body inside one card | **Anti-Nesting `<= 2` Layers + Modular Grid**: Snap spacing to `SPACE_SCALE` (`inter_group >= 2× intra_group`), lock 1 alignment axis per card/column, snap widths to `make_12col_grid()`, and render L3 items via whitespace + `0.5pt` hairline dividers (`draw_hairline_group_list`) or `[ 标签 ]` |
| 14 | Low-contrast washed-out captions (`< 4.5:1`), bolded body paragraphs, cramped `1.0×` multi-line leading, wide `>32`-char prose bars, or jagged unaligned numeric lists | **WCAG AA + Micro-Typography Craft**: All normal text `>= 4.5:1` (`>= 3.0:1` large/focal), strictly 2 weights (`Bold` anchors / `Regular` body), `12–22` CJK chars/line with `1.28–1.42×` leading, CJK-Latin space (`盘古之白`), and right-aligned tabular numerals (`DIN Alternate`) on metric columns |
