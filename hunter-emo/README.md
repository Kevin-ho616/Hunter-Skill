# Hunter Emo · 表情包全流程自动化工坊

**Hunter Emo** 是一套覆盖「原创 IP 设计 → 文案分镜 → 2×2 高清分批出图与神经网络抠图 → 零错字整图与单图切分 → 三引擎动图生成 → 微信表情开放平台全套上架包与自动质检」的端到端表情包制作技能。

## 一键安装

需安装 Node.js 22.20 或以上版本（含 `npx`）：

```bash
npx -y skills@latest add Kevin-ho616/Hunter-Skill --skill hunter-emo -g -y
```

也可完整复制本目录 `hunter-emo/` 到你的 Skill 加载目录。安装后在对话中直接调用 `$hunter-emo` 或自然语言说「用 Hunter Emo 做一套 XXX 表情包」。

## 核心能力与 5 阶段流水线

1. **定 IP（双入口）**：既可直接丢入已有角色图作为锚点，也可从零串行生成 3 套差异化 IP 概念并用 `board` 输出同屏对比板，按需迭代至锁定主形象。
2. **定文案与动作分镜**：严控 2–4 字微信高清标准，规划 8 / 16 / 24 / 25 格不重复喜剧动作，确认文字后再开画。
3. **高清分批出图 + 神经网络精抠 + 零错字花字**：按 2×2 四宫格纯白无字分批出图（确保单格 ≥ 512px 且彻底杜绝 AI 错别字），经 macOS Apple Vision 神经网络逐格精抠毛绒/发丝透明通道并保护浮动彩效，一次性导出**无分割线纯白底整图 PNG、真透明底整图 PNG**与全套 600px / 240px 独立透明单图。
4. **真逐帧优先动图制作（`animate --mode auto`）**：
   - **🥇 `sprite`（真逐帧精灵图，商业级默认必选）**：基于单图生成 3×3 / 4×4 连续动作序列帧，自动切帧、逐帧抠图、质心防抖对齐并叠花字，实现真眨眼、真张嘴、真挥手。
   - **🥈 `video`（图生视频抽帧）**：接入 I2V 短片自动抽帧、往返无缝闭环并逐帧抠图。
   - **⚠️ `fast`（2.5D 弹性形变草稿，仅限显式预览）**：`--mode auto` **严禁静默回退**到 `fast`（缺少真逐帧或视频素材时直接报错列出缺失编号）；仅当用户明确要求单图弹性草稿预览时可显式传入 `--mode fast --allow-warp-draft`，且正式 `check` 默认拦截 `fast` 草稿。
   - 全部通过 `ffmpeg` 双通道透明调色板编码为 **240×240 ≤500KB 微信合规无白边透明 GIF**（并可选输出 480px 高清 GIF / 真彩 APNG 与深浅色交互预览画廊）。
5. **微信上架全套材料包与硬校验**：自动精抠裁切 5 项上架配套视觉（`详情页横幅.png` 750×400、`封面图.png` 240×240 透明、`聊天面板图标.png` 50×50 大头透明、`赞赏引导图.png` 750×560、`赞赏致谢图.png` 750×750），生成 `submit/` 投稿目录、`上架文案.md`、`预览.html` 与打包 `.zip`，并通过 `hunter_emo.py check` 全项规格门禁（0 FAIL）。

## 环境依赖

- **Python 3.9+**，安装 `Pillow` 与 `numpy`
- **`ffmpeg`**（用于双通道透明调色板编码高质量无白边 GIF 及视频抽帧，macOS 可用 `brew install ffmpeg` 安装）
- **macOS Xcode Command Line Tools (`swiftc`)**（可选，存在时自动编译 `scripts/vision_matting.swift` 启用 Apple Vision 神经网络精抠；其他系统自动使用内置色度/亮度抠图回退）
- 图像/视频生成能力由宿主 Agent 环境提供，本地 CLI 零外部 API Key 硬依赖

## 本地 CLI 速查

```bash
# 1. 初始化工程
python3 scripts/hunter_emo.py init ./MyStickerPack --name "我的表情包" --count 24 --color "#DA2A26"

# 2. 多概念同屏对比板
python3 scripts/hunter_emo.py board --images a.jpg,b.jpg,c.jpg --labels "方案A,方案B,方案C" --out board.jpg

# 3. 切图与神经网络透明抠图
python3 scripts/hunter_emo.py slice-and-matte ./MyStickerPack

# 4. 合成纯白底/透明底整图 PNG 与独立单图
python3 scripts/hunter_emo.py build-sheet ./MyStickerPack

# 5. 真逐帧动图批量导出（auto 仅自动匹配 video / sprite，缺素材报错不回退 fast）
python3 scripts/hunter_emo.py animate ./MyStickerPack --mode auto --format gif
# 仅在明确需要单图弹性形变草稿预览时显式开启：
# python3 scripts/hunter_emo.py animate ./MyStickerPack --mode fast --allow-warp-draft --format gif

# 6. 生成微信上架 5 项配套素材、submit/、上架文案.md 与 ZIP
python3 scripts/hunter_emo.py build-launch-kit ./MyStickerPack

# 7. 微信表情开放平台全项规格硬校验
python3 scripts/hunter_emo.py check ./MyStickerPack
```

## 自动更新

支持运行脚本的客户端会在每次调用前执行 `python3 -B scripts/sync_github.py` 检查本目录上游更新（公开仓库匿名只读，无需登录）。有更新时自动校验并将旧文件备份至 `~/.codex/skill-backups/hunter-emo/`；离线或本地冲突时保留原版本。脚本绝不上传本地文件。

## 许可与免责

- 本技能源码与脚本文档遵循所属仓库开源约定。
- 表情包版权归创作者本人所有，严禁用于未授权二创或侵权肖像投稿；平台审核结果与收益以实际投稿平台为准。
