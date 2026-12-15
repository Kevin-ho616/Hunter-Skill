# Hunter-Skill

尽情创造。

## 一键安装猎人字体设计

需先安装 Node.js 22.20 或以上版本（包含 `npx`），在终端执行：

```bash
npx -y skills@latest add Kevin-ho616/Hunter-Skill --skill hunter-font-design -g -y
```

该命令全局安装猎人字体设计 Skill，并跳过交互确认。安装后，在助手中调用 `$hunter-font-design`。使用示例与依赖见 [字体 Skill README](hunter-font-design/README.md)，安装环境与参数见 [Skills CLI 官方说明](https://github.com/vercel-labs/skills#install-a-skill)。

## 已收录

- [猎人字体设计 · Hunter Font Design](hunter-font-design/README.md)：确认需求与风格后，先出 A/B/C 参考图选样，再做设计规则、网格控制字、全字符光学审校、工程验收、字体封装、离线试排与技术字样册；宣传海报按需制作。
- [猎人分镜提示词 · Hunter Storyboard](hunter-storyboard/README.md)：面向长时长多镜头音画同步 AI 视频（15s–60s）的高密度逐秒分镜提示词技能，支持多模态 `@` 参考锁定与纯文生零参考双模式，覆盖 8 大题材剧本库、4 套 45 秒标杆示例，并内置零依赖 Python 时间轴与语速校验脚本。
- [喵掌勺 · miao-zhang-shao](miao-zhang-shao/SKILL.md)：黑白英短猫美食喜剧，从菜品策划、LibTV 视频制作到品牌封面。
- [产品手册分层排版 · product-manual-layout](product-manual-layout/SKILL.md)：产品手册、操作手册、宣传册和产品目录的分层排版，支持按需交付 INDD／IDML、AI 与 PDF。
- [品牌 VI 手册 · brand-vi-manual](brand-vi-manual/SKILL.md)：将定稿 Logo 与品牌简报扩展为 16:9 PPTX 商业 VI 手册，涵盖基础规范、应用设计与场景 Mockup。
- [歌词写作 · lyric-writing](lyric-writing/SKILL.md) 支持中文原创歌词创作、修改、评析和教学，覆盖段落结构、押韵与可唱性。
- [关键词学习 · keyword-learning](keyword-learning/README.md) 用关键词图谱建立领域认知，通过练习和迁移测试检验理解。附带生成 Markdown 学习工作区的 Python 脚本。

## 使用

将仓库根目录下所需 Skill 的整个文件夹放入你的 Skill 加载目录，保留其中的附带文件和目录。

### 喵掌勺

- 视频制作依赖可用的 LibTV 连接及相应模型权限；封面制作依赖图像生成工具。
- 完整封面流程还依赖单独安装的 `video-cover-design` Skill。本仓库原样保存本地源文件，其中指向该依赖的链接是作者本机绝对路径；在其他环境中使用时，需按实际安装位置解析。
- 裁切检查脚本需要 Python 3 和 Pillow。可在 `miao-zhang-shao/` 目录运行 `python3 scripts/test_crop_cover.py` 检查裁切几何、像素保留和防覆盖行为。

### 产品手册分层排版

每次调用前先检查本目录在 GitHub 上的更新。有新版本时，先备份、合并并校验，再使用新版。离线时沿用本地版本，遇到合并冲突会保留原有修改并说明原因。

按交付格式准备 InDesign、Illustrator 或相应 PDF／矢量排版工具；需要生成视觉素材时，还需可用的 GPT Image 工具。具体制作和验收要求见 Skill 原文。

代表页试排与终稿验收可查阅 [12 条排版规则与 8 条专业校样方法](product-manual-layout/references/typography-and-layout-rules.md)。使用原生编辑软件时，可对照 [InDesign 排版技巧与 Illustrator 复用](product-manual-layout/references/indesign-layout-and-illustrator-transfer.md)检查父版、样式和表格。

### 品牌 VI 手册

需要已定稿 Logo、品牌简报及可用的 Presentations Skill；需要生成场景或 Mockup 时，还需 imagegen Skill 和图像工具。默认交付本地 16:9 PPTX，具体要求见 Skill 原文。

### 猎人字体设计

完整复制 `hunter-font-design/` 后调用 `$hunter-font-design`。新设计默认先确认需求与风格，再用可用的图像生成能力提供 A/B/C 三张概念参考图，待用户直观比较并选定后继续。参考图用于选方向，尚非可安装字体。已验证流程以拉丁字体为主；离线试排页面可直接打开，测量、工程验收与技术字样册工具按用途准备依赖。使用示例、依赖与 MIT 许可范围见该目录的 [README](hunter-font-design/README.md)。

### 猎人分镜提示词

可通过 `npx -y skills@latest add Kevin-ho616/Hunter-Skill --skill hunter-storyboard -g -y` 一键全局安装，或完整复制 `hunter-storyboard/` 目录后调用 `$hunter-storyboard`。内置 `scripts/validate_storyboard.py` 仅依赖 Python 3 标准库，可直接对逐秒分镜的时间轴连续性、镜数、`@` 参考标签一致性与台词语速执行自动化校验。详细用法与 MIT 许可范围见该目录的 [README](hunter-storyboard/README.md)。
