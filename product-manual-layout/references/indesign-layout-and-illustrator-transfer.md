# InDesign 排版技巧与 Illustrator 复用

使用 InDesign 制作或精修手册时读取本参考；在 Illustrator 中需要整册一致性、可复用元素或自动更新时，读取“跨软件方法映射”。仅讨论或规划时说明方法，不启动软件、生成样稿或改动既有设计文件。

内容索引：结构与实施顺序 → 统一修改机制 → 父版细节 → 日常排版技巧 → 跨软件方法映射 → 实际验收。

## 结构与实施顺序

沿用入口已经核对的材料、标题层级、正文归属及框架；已有确认或授权不重复审批。正式排版前，按规格建立页序表、父版或复用结构、栏网与样式，再验证代表页，扩展整册，按入口规则询问可选精修，最后重新核对、预检与交付。用户指定软件和交付格式时优先遵从；不为使用某项便利功能擅自更换软件或文件类型。

## 统一修改机制

先明确每种内容由什么机制管理，避免每页复制后逐个修改。只为实际出现的角色建立样式，不预造一整套无用模板。

| 内容 | InDesign 机制 | 应落实的规则 |
|---|---|---|
| 页眉、页脚、重复 Logo、固定导航 | 父版 Parent Pages（旧称母版／主页） | 在父版放置共用元素；正文页面应用对应父版，统一修改回到父版执行 |
| 随章节改变的页眉 | 文本变量＋父版 | 按指定段落／字符样式读取标题，设置取页面首个或末个匹配项，避免逐页手输 |
| 页码 | 当前页码标记＋分节编号 | 自动递增；实际页序、显示编号和左右页侧分别核对，避免手工编号或由编号奇偶猜页侧 |
| 各级标题、正文、图注 | 段落样式 | 按已确认的内容角色命名，统一字体、字号、行距、对齐、段前段后及分页行为 |
| 段内重点、局部数字、单位、上标 | 字符样式 | 只定义需要变化的属性，保留段落基本格式与已确认的局部例外 |
| 图片框、提示框、浅色模块 | 对象样式 | 按需管理填色、描边、透明、文字框内边距、绕排等；框的几何位置仍按网格安排 |
| 参数表、比较表 | 表格样式＋单元格样式 | 分别管理表头、正文、底色、边框和内边距，关联相应段落样式 |
| 品牌色与辅助色 | 命名色板 | 同一颜色使用同一命名色板；不要为视觉相同的颜色反复建近似色 |

相关官方说明：[父版](https://helpx.adobe.com/indesign/desktop/create-and-organize-pages/create-and-manage-parent-pages/about-parent-pages.html)、[动态页眉](https://helpx.adobe.com/indesign/desktop/create-and-organize-pages/page-numbers-chapters-and-sections/create-running-headers-footers.html)、[文字样式](https://helpx.adobe.com/indesign/desktop/format-and-style-text/text-styles/create-and-edit-text-styles.html)、[对象样式](https://helpx.adobe.com/indesign/desktop/add-graphics-and-media/manage-object-styles/define-and-apply-object-styles.html)、[表格与单元格样式](https://helpx.adobe.com/in/indesign/desktop/add-tables-and-data/table-and-cell-styles/table-and-cell-styles.html)、[色板](https://helpx.adobe.com/indesign/desktop/apply-color/define-and-manage-color-assets/modify-and-delete-swatches.html)。

## 父版细节

- 建立独立封面、常规左右内页及必要的章节起始页等少量父版。共用元素可通过 Based On Parent 继承；变体只修改确有差异的导航或构图，不给每页建立一套父版。用户未要求的页眉、Logo、横线等不因父版机制而自动加回。
- **覆盖与解除关联不同。** 页面上覆盖父版项目后，只有被覆盖的属性停止同步，其他属性仍关联；解除关联则失去该项目与父版的联动。统一修改前检查覆盖记录，不能为了同步整册清掉用户认可的局部调整；需要恢复同步时只恢复目标覆盖。[父版项目管理](https://helpx.adobe.com/indesign/desktop/create-and-organize-pages/create-and-manage-parent-pages/manage-parent-items.html)
- 父版项目与页面对象也受图层顺序影响。背景、产品图、正文和导航分层，检查共用 Logo、页码及底块有没有被页面图片盖住，不仅检查它们是否存在。
- 按入口的页序与装订规则设置当前页码标记、分节起点和编号格式。默认封面无页码，文件第 2 页显示 01，之后连续；分节或页数变化后检查自动重排、实际页侧及封面独立状态。显示 01 的页仍可能位于左页；不要为编号改变用户指定的实体页序。[绝对页序与分节编号](https://helpx.adobe.com/indesign/desktop/create-and-organize-pages/page-numbers-chapters-and-sections/switch-absolute-section-numbering.html)
- 动态页眉依赖正确的标题样式；没有匹配项的页面可能沿用之前的标题。检查章节交界、长标题与不显示页眉的封面，不能只验证第一页的变量结果。[动态页眉规则](https://helpx.adobe.com/indesign/desktop/create-and-organize-pages/page-numbers-chapters-and-sections/create-running-headers-footers.html)

## 日常排版技巧

1. **导入 Word 时映射样式。** 通过置入的导入选项，将已经核对的标题和正文映射到正式样式；源文件仅靠加粗或字号区分时，先按入口梳理结构，不让错误样式直接决定层级。保留正式措辞和必要局部格式，避免引入大量无用样式。[Word 样式映射](https://helpx.adobe.com/indesign/desktop/format-and-style-text/text-styles/map-word-styles.html)
2. **连续正文串接，独立宣传模块分别管理。** 正文用串接文字框承接增删后的自然重排；主文字框与智能文本重排用于确实需要自动延伸的长文。已指定页数／分页时控制自动增删页面，不能让重排越过确认的页面边界；红色溢出标记必须处理，不能隐藏尾文。[文字串接](https://helpx.adobe.com/indesign/desktop/add-and-manage-text/add-and-import-text/thread-text-frames.html)、[智能文本重排](https://helpx.adobe.com/ca/indesign/desktop/add-and-manage-text/add-and-import-text/set-up-smart-text-reflow.html)
3. **用 Keep Options 控制标题和正文关系。** 标题样式设置与后续若干行保持同页；章标题按确认结构设为新页开始，正文控制段首段尾孤行。不要对所有长段落一律设置整段不拆，否则可能形成大空白或溢出。具体行数按内容试排，不设通用固定值。[Adobe 段落排版参考中的 Keep Options](https://helpx.adobe.com/content/dam/help/en/pdf/indesign_reference.pdf)
4. **基线网格与行距协调。** 多栏或跨页连续正文可对齐基线网格；网格步长与正文行距匹配，标题、图注和特殊模块按需要例外。修改行距未生效时检查网格对齐和垂直分布，不盲目反复改字号。[基线网格](https://helpx.adobe.com/indesign/desktop/layout-and-grid-tools/grids/use-a-baseline-grid.html)、[行距](https://helpx.adobe.com/indesign/desktop/format-and-style-text/character-formatting/adjust-line-spacing-with-leading.html)
5. **用间距属性保持容器舒适度。** 文字框设置内边距，段落样式设置段前段后，列表设置标记栏与缩进；不用空白段落、连续空格和逐行硬回车凑位置。打开隐藏字符检查逻辑段落，不能把原稿展示换行当作段落。[文字框设置](https://helpx.adobe.com/indesign/desktop/add-and-manage-text/add-and-manage-text-frames/change-text-frame-properties.html)
6. **小标题竖线和随文底块写进样式。** 简单竖线可用段落左边框统一颜色、粗细和偏移；随正文增长的浅底区域可用段落底纹，检查跨框／跨栏时的边界与合并行为。复杂跨栏容器再使用独立矢量和对象样式。竖线按字形做视觉居中，底纹内留足边距。[段落边框与底纹](https://helpx.adobe.com/indesign/desktop/format-and-style-text/composition-and-text-wrapping/apply-paragraph-borders-and-backgrounds.html)
7. **随文字移动的对象使用锚定。** 图标、相关图片和说明框按需要使用行内、行上或自定位置锚定，前文增删后仍贴近所属内容。图标以首行字形做光学对齐；图片与图注一并维护关系，固定主视觉不强行锚定。[锚定对象](https://helpx.adobe.com/in/indesign/desktop/add-graphics-and-media/transform-and-arrange-objects/about-anchored-objects.html)
8. **区分图框与框内图片。** 先确定图框，再调整内容缩放与位置：场景图可按比例填满，完整设备图可按比例适合。自动适合后仍检查主体、接口与技术标注；图片几何中心不一定是主体的视觉中心，禁止拉伸变形。[图片适合图框](https://helpx.adobe.com/ro/indesign/desktop/add-graphics-and-media/manage-frames-and-objects/fit-object-to-frame.html)
9. **长表重复表头，行高服从内容。** 将真实表头设为表头行，跨页重复；文字较长时优先允许行高随内容增长，检查最小单元格、合并区与双向居中。表格按完整行流入后续文字框，必要时让相关行保持在一起；不能用固定低行高压住溢出文字。[表头设置](https://helpx.adobe.com/indesign/desktop/add-tables-and-data/create-tables/add-content-to-a-table.html)、[表格跨框](https://helpx.adobe.com/sg/indesign/desktop/add-tables-and-data/format-tables/break-tables-across-frames.html)
10. **目录从标题样式生成并在定稿后更新。** 只纳入确认的层级，目录入口样式与正文标题样式分开；修改回到原文，更新目录后核对标题、页码及必要书签。目录保持独立文本流，避免更新时替换与它串接的正文；短册没有目录需求时不额外插页。[目录生成与更新](https://helpx.adobe.com/gr_en/indesign/desktop/indexes-and-references/add-a-table-of-contents/generate-maintain-tocs.html)
11. **重复字符格式按需使用 GREP 样式。** 为明确的型号、百分比等模式自动应用字符样式，先用真实样本与不应匹配的内容核验，再扩展应用。GREP 样式改变格式，不等于获准改写文字；批量查找替换另行遵守文案权限。[GREP 样式](https://helpx.adobe.com/indesign/desktop/format-and-style-text/text-styles/create-grep-styles.html)
12. **工作中预检，交付时打包。** 按实际输出需求配置缺字／缺字体、缺失或修改链接、文字溢出、图片有效分辨率等检查；默认绿灯只代表当前预检配置通过。交付时用 Package 汇总本册需要的源文件、链接素材、许可允许打包的字体和报告；按需另存 IDML／PDF，再从交付位置重开检查。[预检](https://helpx.adobe.com/indesign/desktop/print/preflight/configure-and-use-the-preflight-panel.html)、[打包](https://helpx.adobe.com/indesign/desktop/print/preflight/package-files-for-output.html)

## 跨软件方法映射

迁移的是样式化、复用和对齐方法，不假定两款软件原生功能完全一致；菜单、脚本和导入能力以实际安装版本的小样为准。Illustrator 未实现的联动应明确为手工维护或已验证的脚本更新，不能只因外观一致就称为自动联动。

| 需求 | Illustrator 中的做法 | 能力边界 |
|---|---|---|
| 重复 Logo、图标与固定组件 | 使用符号实例管理共用图形；按画板和实际页侧放置 | 修改符号定义可同步关联实例；实例位置、页面角色和导航逻辑仍需维护，符号不等于整页父版，解除关联后不再同步 |
| 同级标题、正文与段内强调 | 使用原生段落样式和字符样式 | 检查覆盖并保留获准例外；复制活文字或看起来相同不代表仍与样式关联 |
| 内容块、细线、提示框的外观 | 使用图形样式统一填色、描边与效果；几何和间距另设基准 | 图形样式不是 InDesign 对象样式的全部替代，不承诺同步容器内边距、图文定位和图片适合行为 |
| 整册统一改色 | 建立并实际应用全局色板 | 普通非全局过程色不保证修改色板后联动；先验证品牌色与浅色变体确实引用目标色板 |
| 连续正文 | 需要时使用区域文字串接，检查溢出及跨框重排 | Illustrator 也支持文字串接；不要据此承诺自动增删画板、完整书籍分页或 InDesign 智能文本重排 |
| 标题竖线、浅底块、图标和说明关系 | 使用独立矢量、命名分组和明确的文字／图片边界；改文后同步检查几何 | 分组不会随文字重排自动扩高或获得锚定关系；不宣称具备同等段落底纹、边框或锚定对象机制 |
| 参数表与比较表 | 用户要求 AI 时，以活文字、矢量路径及清楚的行列分组保持可编辑 | 不把画出来的格子称为原生表格；行高、合并关系与跨页表头须显式维护并核对 |
| 分节页码、动态页眉、目录和模式格式 | 按页序表及内容角色维护；需要批量更新时用本册范围内经验证的脚本 | 不声称存在与 InDesign 完全相同的父版、文本变量、自动目录或 GREP 样式机制；不能重新生成整册覆盖最新人工精修 |
| 图像裁切、对页网格、精修及交付 | 使用剪切蒙版、图层、相对画板坐标、命名样式与源文件检查 | 保留比例、文字和图片独立编辑；按入口执行单页／对页检查及保存重开，不把普通 PDF 当成可编辑 AI 的证据 |

Illustrator 官方说明：[文字样式及覆盖](https://helpx.adobe.com/illustrator/using/character-paragraph-styles.html)、[全局色板](https://helpx.adobe.com/illustrator/desktop/manage-colors/use-swatches/about-swatches.html)、[图形样式](https://helpx.adobe.com/illustrator/desktop/special-effects-styles/apply-graphic-styles/graphic-styles-panel-overview.html)、[符号编辑](https://helpx.adobe.com/illustrator/desktop/manage-objects/traces-mockups-symbols/edit-symbols.html)、[区域文字串接](https://helpx.adobe.com/illustrator/desktop/design-with-text/add-manage-text/create-text-threads-between-objects.html)。

## 实际验收

只测试本册实际采用的机制；使用副本验证，不破坏用户编辑母版。至少选择两个关联页面或对象，改变一个共用属性，检查应同步项与已确认的局部例外，再保存、重开确切交付文件核对。

- InDesign：检查父版项目、标题样式、自动页码、变量及本册用到的对象／表格样式是否保持关联；正文改动后检查串接、锚定、目录和重复表头，排除隐蔽溢出及错误页侧。
- Illustrator：检查本册用到的文字样式、全局色板、图形样式或符号实例的实际联动；有文字串接则验证重排。手工或脚本维护的页码、组件几何和表格必须逐项回读，不能宣称为原生自动功能。
- 两者都应对照定稿内容与已确认的例外，核对单页阅读效果和完整对页，确认图标光学对齐、文字与色块边距、裁切和遮挡。印刷输出与阅读输出仍按入口第 6、7 节执行；原生编辑验证不代表已完成印厂预检或实物打样。
