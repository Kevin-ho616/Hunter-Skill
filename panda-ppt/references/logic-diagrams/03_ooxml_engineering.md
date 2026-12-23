# Native PowerPoint OOXML Engineering & Visual QA Protocol

This reference details the exact ECMA-376 DrawingML (`a:` namespace) rules required to produce **zero-image, 100% native editable `.pptx`** files that open cleanly in Microsoft PowerPoint, WPS, and Keynote with **zero repair warnings** and render crisp high-craft lighting.

---

## 1. Strict `<p:spPr>` Element Order (Prevents PowerPoint "Repair" Errors!)

PowerPoint strictly validates child ordering inside `<p:spPr>`. Never blindly append `<a:gradFill>` after `<a:ln>`! Always insert children in exact ECMA-376 sequence:

```text
1. a:xfrm          (position, size, rotation, flip)
2. a:custGeom | a:prstGeom
3. a:noFill | a:solidFill | a:gradFill | a:blipFill | a:pattFill | a:grpFill
4. a:ln            (stroke width, cap, fill/gradFill, dash, line ends)
5. a:effectLst     (outerShdw, innerShdw, softEdge — avoid ugly default glow)
6. a:scene3d / a:sp3d (AVOID for hero slabs; use 3-polygon custGeom instead)
```

`scripts/ppt_diagram_kit.py` enforces this exact schema order automatically on every shape mutation.

---

## 2. Essential High-Craft OOXML Recipes

### A. Gradient-Stroked Horizon-Fading Ellipse (`a:ln` + `a:gradFill`)
Most scripts only put gradients on shape fills — putting a **`90°` vertical `<a:gradFill>` inside `<a:ln>`** is the secret behind luxury 3D perspective discs:

```xml
<a:ln w="15875" cap="rnd"> <!-- 1.25pt = 15875 EMU (1pt = 12700 EMU) -->
  <a:gradFill rotWithShape="1">
    <a:gsLst>
      <a:gs pos="0">     <!-- Rear 12-o'clock arc: nearly invisible -->
        <a:srgbClr val="26DAC7"><a:alpha val="10000"/></a:srgbClr>
      </a:gs>
      <a:gs pos="58000"> <!-- Mid transition -->
        <a:srgbClr val="26DAC7"><a:alpha val="55000"/></a:srgbClr>
      </a:gs>
      <a:gs pos="100000"><!-- Front 6-o'clock lip: razor-bright specular -->
        <a:srgbClr val="D9F8FF"><a:alpha val="100000"/></a:srgbClr>
      </a:gs>
    </a:gsLst>
    <a:lin ang="5400000" scaled="1"/> <!-- 90 deg = 90 * 60000 -->
  </a:gradFill>
  <a:round/>
</a:ln>
```

### B. Off-Center Radial Gradient for 3D Spheres & Decoupled Atmospheric Blooms
```xml
<a:gradFill rotWithShape="1">
  <a:gsLst>
    <a:gs pos="0"><a:srgbClr val="D8F4FF"><a:alpha val="100000"/></a:srgbClr></a:gs>
    <a:gs pos="26000"><a:srgbClr val="65B2FC"><a:alpha val="100000"/></a:srgbClr></a:gs>
    <a:gs pos="62000"><a:srgbClr val="2968D8"><a:alpha val="100000"/></a:srgbClr></a:gs>
    <a:gs pos="88000"><a:srgbClr val="163E96"><a:alpha val="100000"/></a:srgbClr></a:gs>
    <a:gs pos="100000"><a:srgbClr val="3C7CE2"><a:alpha val="96000"/></a:srgbClr></a:gs>
  </a:gsLst>
  <a:path path="circle">
    <!-- Center hotspot at (32%, 26%) upper-left -->
    <a:fillToRect l="32000" t="26000" r="68000" b="74000"/>
  </a:path>
</a:gradFill>
```
- For **decoupled behind-layer dark-mode blooms**: use `l="50000" t="50000" r="50000" b="50000"` with `pos="0"` at `alpha="28000"` -> `pos="55000"` at `alpha="10000"` -> `pos="100000"` at `alpha="0"`. Never use bright `>45%` alpha bloom or it looks muddy.

### C. Soft-Edged Ambient Floor Shadow & Specular Highlights (`a:softEdge`)
For buttery light-mode ambient floor shadows and smooth sphere specular highlights that NEVER show hard oval outlines:
```xml
<a:effectLst>
  <a:softEdge rad="177800"/> <!-- 14pt = 14 * 12700 EMU -->
</a:effectLst>
```
- **Tip**: Do NOT rely on `path="circle"` alone for white specular glints on colored spheres—pair a soft solid white oval (`alpha=38000-46000`) with `<a:softEdge rad="101600"/>` (8pt) for silky glass reflections!

### D. Native Freeform Curves & Open Arcs (`a:custGeom`)
- Always normalize path coordinates to integer `0..100000` (`w="100000" h="100000"`).
- **CRITICAL for open curves** (back/front 3D orbit arcs, Bezier S-splines, isometric front-edge highlight ridges):
  - Set `fill="none"` on `<a:path w="100000" h="100000" fill="none">` AND `<a:noFill/>` inside `<p:spPr>`, otherwise PowerPoint auto-closes and fills the chord!
- Use Catmull-Rom -> cubic Bezier (`<a:cubicBezTo>`) conversion for silky smooth curves with zero polygonal faceting.

### E. 30° Isometric Projection Coordinate Math
For any 3D world point `(u, v, z)` (where `+u` goes down-right, `+v` goes down-left, `+z` goes straight up) centered at `(ox, oy)` with unit scale `s`:
```python
COS30 = 0.8660254
SIN30 = 0.5000000
sx = ox + (u - v) * COS30 * s
sy = oy + (u + v) * SIN30 * s - z * s
```
A wafer-thin isometric slab of horizontal footprint `(du, dv)` and vertical wall thickness `dz` (`dz ≈ 0.045 * (du + dv)`) is constructed from **4 snapped native shapes** in exact Z-order:
1. Optional **2-layer floor shadow** (wide `<a:softEdge>` tinted duplicate shifted down + optional tight contact shadow).
2. **Left-front vertical wall polygon** (`Key-Lit` value): 4 corners `[(0,dv,0), (du,dv,0), (du,dv,-dz), (0,dv,-dz)]`.
3. **Right-front vertical wall polygon** (`Shaded` value): 4 corners `[(du,dv,0), (du,0,0), (du,0,-dz), (du,dv,-dz)]`.
4. **Top diamond face polygon** (`Brightest` value): 4 corners `[(0,0,0), (du,0,0), (du,dv,0), (0,dv,0)]`.
5. **Front-V specular bevel ridge** (open polyline `[(0,dv,0), (du,dv,0), (du,0,0)]` with `0.75-1.25pt` bright specular `<a:ln><a:gradFill>` peaking at the center front corner `(du,dv,0)`!).

### F. CJK Typography Hygiene, Tabular Numerals & 6-Tier Focal Scale Discipline
- Always set BOTH `run.font.name` AND `<a:ea typeface="PingFang SC"/>` (East Asian font slot inside `<a:rPr>`).
- **Tabular Lining Numerals for Metrics/KPIs**: For vertical KPI/latency/SLA/ROI tables or numeric columns, set `<a:latin typeface="DIN Alternate"/>` (or `"Arial"` / `"Menlo"`, all verified `0–9` uniform advance width) paired with `<a:ea typeface="PingFang SC"/>` so attached Chinese units (`亿` / `倍` / `万`) stay crisp while digits & decimals align vertically (`align=PP_ALIGN.RIGHT`).
- **Line Measure & Leading**: Set `tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0` and `tf.word_wrap = False` on single-line labels (`line_spacing=1.10`). On multi-line body paragraphs (`word_wrap=True` or `\n`), explicitly set `p.line_spacing = 1.28–1.42` so Chinese ideographs breathe cleanly, and cap card line widths to `12–22` CJK chars (hard ceiling `<= 28–32` chars).
- **Two-Weight Discipline**: Explicitly set `run.font.bold = False` on all subtitles, body copy, tags, and captions (`Bold` reserved solely for `H1 / Focal / KPI / H2 / H3`).
- Always pull font sizes from `kit.get_type_scale("standard" | "high_density")` and spacing/grid coordinates from `kit.SPACE_SCALE` & `kit.make_12col_grid(slide)`; group Level-3 items via `kit.draw_hairline_group_list(...)` / `kit.draw_metric_rows(...)` instead of nested rounded boxes.
- **Pure-Chinese Default / Below-CN Auxiliary English**: Leave `en_title=""`, `en_eyebrow=""`, `en_tag=""`, `en_badge=""`, and `badge=""` empty by default so slides render 100% pure Chinese with zero decorative English clutter. Only pass auxiliary English strings when the user explicitly requests bilingual output — all kit helpers place auxiliary English **strictly below** the Chinese text in `5.8–6.8pt` muted `text_en` (`68–75%` alpha) without shifting layout geometry.

### G. Visual Centerpiece OOXML Z-Order Stack (`draw_focal_core_hub` / `draw_focal_hero_slab`)
Build every hero centerpiece in strict back-to-front Z-order so foreground text and rims stay razor-sharp:
1. **Layer 1 — Decoupled Radial Spotlight Bloom / Bounce Pool**: Behind-layer `a:path path="circle"` radial gradient using `theme["focal_glow"]` (`peak_alpha 0.34–0.42` dark / `0.24–0.32` light + `<a:softEdge>`).
2. **Layer 2 — Optional Concentric Energy / Vernier Bezel Rings**: Outer dashed `0.75pt` precision ring (`1.28×` diameter) + inner gradient-stroked specular ring (`1.12×` diameter) framing the core without competing with interior text.
3. **Layer 3 — Saturated Focal Core Body**: Full-opacity (`0.96–1.00`) 3-stop analogous/bi-hue gradient (`focal_hi -> focal_mid -> focal_deep`) + crisp `1.5–2.0pt` `focal_rim` gradient stroke (top-left/front specular bright).
4. **Layer 4 — Soft Specular Sheen (Above Text Zone)**: Soft-edged `#FFFFFF` crescent (`alpha 0.24–0.34`, `<a:softEdge>`) parked strictly in the upper `22–30%` so centered white typography sits over deep rich saturation.
5. **Layer 5 — Enlarged Focal Typography**: Optional micro badge (`CORE` / `核心引擎`) on a translucent `focal_deep` (`42–44%` alpha) high-contrast scrim pill + oversized `24–30pt Bold` (`22–26pt` high-density) `focal_text` (`#FFFFFF`) title + clean subtitle.

### H. High-Order Archetype OOXML Engineering Patterns (Archetypes 11–22)
- **Symmetric Collector Wings & Causal Light-Fans (`draw_hourglass_waist`, `draw_value_cascade_cone`)**: Build converging curved trapezoids via `<a:cubicBezTo>` polygons with horizontal `0°` or vertical `90°` alpha-fading gradients (`alpha 0%` at wide mouth -> `35–55%` at focal waist) so wings dissolve cleanly without harsh vertical cuts.
- **Asymmetric Flow Differentiation (`draw_routed_branch`, `draw_edge_cloud_stack`, `draw_value_chain_chevron`)**: Encode primary/downlink flows with solid `1.6–2.2pt` gradient strokes (`0%->100%` alpha) and fallback/uplink/feedback flows with `0.85–1.0pt` `sysDash`/`sysDot` hairlines at `50–65%` opacity.
- **Multi-Aspect-Ratio Canvas Scaling (`new_presentation(aspect=...)` & `get_canvas_layout(slide)`)**: Never hardcode `13.333 × 7.5` when building `4:3`, `3:2`, `1:1`, `3:4`, `2:3`, or `9:16` decks. Read live dimensions via `kit.get_slide_size(slide)` / `kit.get_canvas_layout(slide)`; `apply_theme_canvas`, `draw_corner_brand_header`, `draw_corner_reg_marks`, `audit_slide_qa.py`, and `render_preview.py` (adaptive landscape/square/portrait grid stitching) all honor real slide dimensions automatically.
- **Architectural Crown & Chevrons (`draw_strategy_house_roof`, `draw_value_chain_chevron`, `draw_backplane_bus`)**: Use normalized `<a:custGeom>` polygons with chamfered corners and explicit `1.4–1.8pt` top specular `<a:polyline>` catchlights (never PowerPoint's chunky default `ISOSCELES_TRIANGLE` or block chevrons!).

---

## 3. Mandatory Final QA Gate (终检环节: Automated Lint + Visual Inspection)

NEVER deliver a generated `.pptx` blindly without passing BOTH automated geometry QA and real PowerPoint visual inspection!

1. **Run the automated design & alignment linter (`audit_slide_qa.py`)**:
   ```bash
   python3 "$PPT_LOGIC_DIAGRAM_CODEX_DIR/scripts/audit_slide_qa.py" \
     --pptx /path/to/output.pptx --strict
   ```
   `--strict` fails on errors. Inspect warnings separately. The checks include duplicate object IDs within a slide, embedded media, estimated text collisions, margins, explicit CJK fonts, type hierarchy, focal contrast, line measure, weight and sampled whitespace. Nested groups are traversed in drawing order with their translation and scaling. Check rotated/flipped groups, nonrectangular fills, font substitution, crossing lines and contrast at actual text positions in the render. Count top-level objects separately from shapes inside groups.

   开启 `turbo_add_enabled` 时，使用同一张 slide 实例和 `kit.diagram_group`。创建组合会分配新编号，工具会同步编号缓存。出现 `SHAPE-ID` 时从源代码重新生成，保留连接器和动画引用的对应关系。
2. **Run the real PowerPoint renderer (`render_preview.py`)**:
   ```bash
   python3 "$PPT_LOGIC_DIAGRAM_CODEX_DIR/scripts/render_preview.py" \
     --pptx /path/to/output.pptx \
     --outdir /path/to/scratch/preview
   ```
   Check the reported exporter. Microsoft PowerPoint works on a named temporary copy. LibreOffice is the fallback. Export success alone does not establish how another client opens or edits the file.
3. **Final Visual Sign-Off Checklist (Inspect rendered PNGs with an image viewer)**:
   - [ ] **Alignment & Rhythm**: Check spine alignment, equal column/row gaps, symmetrical wings, and plumb-line registration.
   - [ ] **Lighting & Atmosphere**: Smooth radial canvas, front-bright/rear-fading specular rims, calibrated 3-face shading, soft proportional orb highlights.
   - [ ] **Shadow Hygiene**: Hue-tinted ambient shadows on light slides; decoupled behind-layer blooms on dark slides (zero fuzzy text).
   - [ ] **Zero Visual Collisions**: No text touching ring lines, borders, connectors, isometric edges, or neighboring chips.
   - [ ] **Reading order**. Trace one branch, row, layer or return. Confirm the common takeaway, preserve equal status of peers and verify that labels stay editable inside named groups.
   - [ ] **Typography Scale & Hierarchy**: Unmistakable geometric step-down `H1 (30–34pt) -> Focal Core (24–30pt Bold) >> Eye-Catching H2 (20–24pt Bold + anchor) >> H3 (13–15pt Bold in softer text_h3) >> H4 Body (8.5–10pt Regular in receded text_body) > Micro (6.5–7.5pt)`, generous cell padding, effortless 3-second silhouette scan even at high density.
4. **Fix-and-Reverify**: Any single visual defect triggers a fix pass + re-run of `audit_slide_qa.py` and `render_preview.py` until clean.
