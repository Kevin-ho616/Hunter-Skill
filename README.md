# Hunter-Skill

尽情创造。

## 一键安装猎人字体设计

需先安装 Node.js 22.20 或以上版本（包含 `npx`），在终端执行：

```bash
npx -y skills@latest add Kevin-ho616/Hunter-Skill --skill hunter-font-design -g -y
```

该命令全局安装猎人字体设计 Skill，并跳过交互确认。安装后，在助手中调用 `$hunter-font-design`。使用示例与依赖见 [字体 Skill README](hunter-font-design/README.md)，安装环境与参数见 [Skills CLI 官方说明](https://github.com/vercel-labs/skills#install-a-skill)。

## 已收录

- [Hunter Emo · 表情包全流程自动化工坊](hunter-emo/README.md)：端到端表情包与微信表情开放平台上架技能，支持直给 IP 或从零生成 IP、文案分镜、2×2 高清分批出图与神经网络透明抠图、零错字整图/切图、三引擎动图生成（真逐帧精灵图 / 图生视频抽帧 / 2.5D 弹性形变）及微信全套上架素材包与合规自动校验。
- [Hunter Panda PPT · 小熊美家演示文稿](hunter-panda-ppt/README.md)：面向北京小熊美家科技有限公司（熊猫系统）的原生可编辑 PowerPoint 技能，内置竹青绿浅色 VI 母版、63 页可视化版式索引、十类 120 种原生主图、2.5D/3D 逻辑架构图引擎及微软雅黑真机度量终检门禁。
- [猎人字体设计 · Hunter Font Design](hunter-font-design/README.md)：确认需求与风格后，先出 A/B/C 参考图选样，再做设计规则、网格控制字、全字符光学审校、工程验收、字体封装、离线试排与技术字样册；宣传海报按需制作。
- [猎人分镜提示词 · Hunter Storyboard](hunter-storyboard/README.md)：面向长时长多镜头音画同步 AI 视频（15s–60s）的高密度逐秒分镜提示词技能，支持多模态 `@` 参考锁定与纯文生零参考双模式，覆盖 8 大题材剧本库、4 套 45 秒标杆示例，并内置零依赖 Python 时间轴与语速校验脚本。
- [喵掌勺 · Hunter Miao Zhang Shao](hunter-miao-zhang-shao/SKILL.md)：黑白英短猫美食喜剧，从菜品策划、LibTV 视频制作到品牌封面。
- [歌词写作 · Hunter Lyric Writing](hunter-lyric-writing/SKILL.md)：支持中文原创歌词创作、修改、评析和教学，覆盖段落结构、押韵与可唱性。
- [关键词学习 · Hunter Keyword Learning](hunter-keyword-learning/README.md)：用关键词图谱建立领域认知，通过练习和迁移测试检验理解。附带生成 Markdown 学习工作区的 Python 脚本。

## 自动更新

安装时保留整个技能目录。支持运行脚本的客户端会按 `SKILL.md` 的要求，在每次调用前检查本技能的更新。需要 Python 3.9 或更高版本。公开仓库可以匿名检查，无需 GitHub 账号。

已有旧版且目录里没有 `scripts/sync_github.py` 时，先备份本地修改，再安装一次新版。也可在新版的技能目录中手动运行 `python3 -B scripts/sync_github.py`。首次核对后会记录本地版本，后续仅同步本技能发生的变化。被替换的文件备份到 `~/.codex/skill-backups/<技能名>/`。断网或修改冲突时保留原版，下次调用再检查。更新脚本不上传本地文件。

## 使用

将仓库根目录下所需 Skill 的整个文件夹放入你的 Skill 加载目录，保留其中的附带文件和目录。

### 喵掌勺

- 视频制作依赖可用的 LibTV 连接及相应模型权限；封面制作依赖图像生成工具。
- 完整封面流程还依赖单独安装的 `video-cover-design` Skill。本仓库原样保存本地源文件，其中指向该依赖的链接是作者本机绝对路径；在其他环境中使用时，需按实际安装位置解析。
- 裁切检查脚本需要 Python 3 和 Pillow。可在 `hunter-miao-zhang-shao/` 目录运行 `python3 scripts/test_crop_cover.py` 检查裁切几何、像素保留和防覆盖行为。

### 产品手册分层排版

`product-manual-layout` 已更名为 [hunter-product-manual-layout](https://github.com/Kevin-ho616/LUSTER-Skills/tree/main/hunter-product-manual-layout)。请从新目录安装一次，之后每次调用会检查更新。

### 猎人字体设计

完整复制 `hunter-font-design/` 后调用 `$hunter-font-design`。新设计默认先确认需求与风格，再用可用的图像生成能力提供 A/B/C 三张概念参考图，待用户直观比较并选定后继续。参考图用于选方向，尚非可安装字体。已验证流程以拉丁字体为主；离线试排页面可直接打开，测量、工程验收与技术字样册工具按用途准备依赖。使用示例、依赖与 MIT 许可范围见该目录的 [README](hunter-font-design/README.md)。

### 猎人分镜提示词

可通过 `npx -y skills@latest add Kevin-ho616/Hunter-Skill --skill hunter-storyboard -g -y` 一键全局安装，或完整复制 `hunter-storyboard/` 目录后调用 `$hunter-storyboard`。内置 `scripts/validate_storyboard.py` 仅依赖 Python 3 标准库，可直接对逐秒分镜的时间轴连续性、镜数、`@` 参考标签一致性与台词语速执行自动化校验。详细用法与 MIT 许可范围见该目录的 [README](hunter-storyboard/README.md)。

### Hunter Panda PPT · 小熊美家演示文稿

可通过 `npx -y skills@latest add Kevin-ho616/Hunter-Skill --skill hunter-panda-ppt -g -y` 一键全局安装，或完整复制 `hunter-panda-ppt/` 目录后调用 `$hunter-panda-ppt`。内置 `scripts/layout_audit.py` 微软雅黑真机度量质检门禁与 `ppt-master` 原生编辑及逻辑架构图引擎，新建或美化演示稿均执行“初稿 → 质检主动调优 → 终稿”闭环。依赖配置与样册说明见 [Hunter Panda PPT README](hunter-panda-ppt/README.md)。

### Hunter Emo · 表情包全流程自动化工坊

可通过 `npx -y skills@latest add Kevin-ho616/Hunter-Skill --skill hunter-emo -g -y` 一键全局安装，或完整复制 `hunter-emo/` 目录后调用 `$hunter-emo`。内置 `scripts/hunter_emo.py` 自动化流水线（覆盖对比板、神经网络抠图、统一花字整图、三引擎微信合规透明 GIF 生成、5 项上架配套素材与 `check` 规格硬校验）。环境依赖与详细用法见 [Hunter Emo README](hunter-emo/README.md)。
