---
name: hunter-emo
description: Hunter Emo — 端到端全自动表情包制作与微信表情开放平台上架流水线。支持从零生成原创 IP 形象或基于已有角色图开工，串联「定 IP → 定文案与动作 → 2×2 高清分批出图与神经网络抠图 → 零错字纯白/透明整图与切图 → 真逐帧动态 GIF/APNG 生成（3×3/4×4 逐帧精灵图 / 图生视频抽帧，严禁静默回退单图拉扯）→ 微信全套上架素材包（横幅/封面/图标/赞赏引导与致谢图/上架文案）与合规自动校验」。适用于“做一套表情包”“设计 IP 并做成动态表情包”“生成 5×5 / 24 张表情包”“把单图做成动图”“制作微信表情上架封面和横幅”等全链路或单阶段需求。
---

# Hunter Emo — 表情包全流程自动化工坊

一套工业化、可分段接入也可一键跑通的表情包制作流水线：从原创 IP 概念定妆（或用户直给角色图）出发，经过文案确认、高一致分批出图、毛绒/发丝级神经网络透明抠图、统一花字整图与单图切分、三引擎动态表情生成，直至输出通过微信表情开放平台全部规格校验的完整投稿材料包。

> **脚本入口**：本技能自带零外部 API 依赖的本地加工与质检 CLI [scripts/hunter_emo.py](scripts/hunter_emo.py)（依赖 Python 3.9+、Pillow、NumPy、`ffmpeg`；macOS 上自动编译 [scripts/vision_matting.swift](scripts/vision_matting.swift) 调用 Apple Vision 神经网络抠图，非 macOS 自动降级为色度/亮度抠图）。

## 每次调用前先检查 GitHub 更新

令 `SKILL_DIR` 指向本入口 `SKILL.md` 所在的真实目录。每次调用前都先运行[随包更新脚本](scripts/sync_github.py)，同一会话再次调用也要检查。需要 Python 3.9 或更高版本，公开仓库无需登录。

```sh
python3 -B "${SKILL_DIR}/scripts/sync_github.py"
```

- 只跟踪 [Hunter-Skill 主分支的本技能目录](https://github.com/Kevin-ho616/Hunter-Skill/tree/main/hunter-emo)。首次使用时脚本核对安装文件并记录版本；后续无更新时直接继续，有更新时自动拉取、校验、备份到 `~/.codex/skill-backups/hunter-emo/` 并写回。
- 更新成功后立即从磁盘重读新版 `SKILL.md` 和所需资源，再执行当前任务；本次重读不重复检查。
- 网络或权限受限、版本不明、与本地修改冲突或校验失败时，保留原文件和原有同步基准，明确告知原因；仅在本地包完整可用时继续，下次调用再查。拉取更新不上传本地文件，也不触发维护者发布流程。

---

## 前置边界：版权与内容红线（不可跳过）

动工前必须确认角色素材来源合法，不满足则说明原因并中止：
- **允许**：从零原创设计的 IP 形象、用户自有原创角色/自家宠物、用户本人或已获本人明确同意的成年人卡通化形象、客户已确认版权归属的委托素材。
- **禁止**：未经授权的明星、影视动漫/游戏角色、他人画作或声明禁商用的二创同人；未成年人真实肖像不用于平台公开投稿（仅限家长私用）。
- **平台声明**：不承诺过审结果与收益；注册账号与最终上传投稿必须由用户本人实名操作。

---

## 全流程 5 阶段 SOP（含 3 个关键确认门禁）

如果用户已经完成前面某几步（例如已自带 IP 图、或已做好单图只需做动图/上架素材），直接从对应阶段切入，不要重复返工。

### Stage 1 · 定 IP（双入口：直给 IP 或从零生成）

- **入口 A · 用户直接给出 IP 角色图**：
  - 将原图归档为项目目录 `02_Master_Character/master.png`（或 `.jpg`）作为全链路一致性唯一锚点；若给的是真实照片，先转为鲜明卡通/3D Q 版角色图给用户确认后再往下走。
- **入口 B · 从零设计原创 IP**：
  1. 若用户未明确方向，先快速确认 3 个核心维度（画风质感如 3D 软陶/毛绒/手绘、角色原型与配色、性格与节庆/日常元素配比）。
  2. 为避免触发图像生成接口并发 503 拥堵，**串行逐张**生成 3 套差异化概念方案（纯浅色干净背景、无文字、居中全身）。
  3. 调用 `hunter_emo.py board` 生成三方案同屏对比板，交用户挑选。
  4. 如用户反馈“还不够搞笑/可爱”，打破常规公仔比例再迭代一轮（如极端头身比、喜剧五官建筑、反差体态）。
- **【确认门禁 1】**：锁定最终主 IP 锚点图并归档至 `02_Master_Character/`。

### Stage 2 · 定文字内容与动作分镜

1. 先读 [references/copywriting-and-motion.md](references/copywriting-and-motion.md)，按场景规划整套文案：
   - 微信官方专辑支持 **8 / 16 / 24 张**；若用户需要 5×5 展示大图，可规划 **25 格**（投稿时精选 24 张满编 + 1 张放 `备用表情/`）。
   - 配字严格控制在 **2–4 个字**（小图清晰、不糊），每张绑定**完全不同的动作姿势**与专属语义动效 preset（避免“只换字不换动作”被判差异不足）。
2. 初始化项目并写入 `project.json`（参考 [references/project.example.json](references/project.example.json)）。
3. **【确认门禁 2】**：以宫格总览 + 动作清单直接呈给用户确认所有文字，文字未拍板前**不要开始批量画图**。

### Stage 3 · 角色分批作图 → 切图精抠 → 整图与单图合成

为保证单格分辨率 ≥ 512px、角色 100% 一致且**彻底消灭 AI 生成汉字错别字**：
1. **分批生成无字纯白底角色图**：
   - 将确认后的清单按 **每批 4 格（1:1 的严格 2×2 四宫格）** 拆批，每批均传入主 IP 锚点图，**串行逐批**生成并归档至 `03_Raw_Batches/`（最后落单的 1 格单张居中生成）。
   - 生图硬约束：**纯白 `#FFFFFF` 无渐变背景、无地面阴影、无分割线、无边框、绝对无任何文字/数字/字母**，每格四周留足空白不越过中线。
   - 每批出图后抽检角色一致性与纯白底干净度。
2. **神经网络切图精抠**：
   ```bash
   python3 "${SKILL_DIR}/scripts/hunter_emo.py" slice-and-matte <project_dir>
   ```
   自动切分全部单格 → 逐格调用 Apple Vision 神经网络精准提取毛绒/发丝透明通道 → 自动叠加高饱和浮动特效（金星、礼花、泪珠、气泡）保护层。
3. **零错字统一花字合成与整图导出**：
   ```bash
   python3 "${SKILL_DIR}/scripts/hunter_emo.py" build-sheet <project_dir>
   ```
   自动在所有单图下方合成统一色系、粗白描边、带柔和立体投影的卡通配字（支持随时在 `project.json` 中改 `caption_color` 或单格文字并 3 秒重拼），一次性输出：
   - 无分割线 **纯白底整图 PNG**（如 5×5 为 `3000×3000`）
   - 无分割线 **真透明底整图 PNG**（RGBA，`alpha = 0`）
   - `singles_600px/` 与 `singles_240px/` 全部独立透明单图
   - 深色棋盘格质检图 `qa_sheet_transparent.jpg`
4. **【确认门禁 3】**：肉眼检查整图（纯白底 + 深色棋盘格）确认零错字、零缺字、零白边后交用户确认静态图文效果。

### Stage 4 · 单图转动态表情（真逐帧优先，严禁静默回退到单图拉扯）

**硬性铁律**：正式动态表情包交付 **只能使用真逐帧引擎（`sprite` 精灵图或 `video` 图生视频抽帧）**，**绝不允许把单图 2.5D 弹性拉扯（`fast`）当作默认交付或静默回退方案**！单张静态纯角色无字图 `04_Cutouts_And_Sheet/mattes/clean_XX.png` 为统一锚点输入：

1. **🥇 真逐帧精灵图引擎（`sprite`，商业级默认必选）**：
   - 基于每张已确认的静态单图，**串行**调用图像生成模型产出 **3×3（9 帧）或 4×4（16 帧）连续动作精灵图**（纯白 `#FFFFFF` 无字无分割线背景，明确写出起势 → 动作峰值 → 回到首帧的真动作变化：眨眼、张嘴大笑、挥手、迈腿、耳朵真实甩动），保存至 `05_Animated_Stickers/sprite_sheets/XX.png`（或 `.jpg`）。
   - 运行引擎自动切帧 → 逐帧 Apple Vision 精抠透明底 → **质心防抖对齐（Auto-Stabilize，消除 AI 精灵图格间微漂移）** → 叠加统一零错字花字 → `ffmpeg` 压出微信合规 240×240 透明 GIF（支持 `project.json` 中配 `keep_frames` 修剪跳帧）。
2. **🥈 图生视频抽帧引擎（`video`，3D 电影级最高品质）**：
   - 将纯白底无字单图送入 I2V 图生视频模型（如 Veo / Kling / Gemini Video 等，固定镜头、纯白背景、1.5–2 秒循环动作），输出短片放入 `05_Animated_Stickers/video_clips/XX.mp4`。
   - 运行引擎自动按帧数均匀抽帧 → 可选 `--pingpong` 往返闭环或自动寻优首尾闭环帧 → 逐帧 Apple Vision 精抠透明底 → 叠加统一零错字花字 → 压出 240×240 微信透明 GIF。
3. **⚠️ 弹性形变草稿引擎（`fast`，仅限显式草稿预览，禁作正式交付）**：
   - 原理是对单张静态图做 2.5D 网格拉伸挤压与矢量粒子叠加，**不是真逐帧角色动作**。
   - **触发条件严格受限**：仅当用户**主动、明确点名**只要单图弹性草稿预览时才可启用，且 CLI 必须同时传入 `--mode fast --allow-warp-draft`；`check` 校验默认会把 `fast` 产物判为 `FAIL`。
   - **生图 503 / 限流红线**：遇到生图接口临时 503 或限流时，必须冷却重试或引导用户切换备用生图 / 图生视频通道完成真逐帧制作；**严禁擅自先跑 `fast` 再把它放进弹窗的默认 / `(Recommended)` 选项诱导用户妥协成拉扯照片版！**

执行命令：
```bash
# 推荐：仅在真逐帧引擎间自动匹配（有 video 用 video，有 sprite_sheet 用真逐帧；缺素材直接报错，绝不静默回退 fast）
python3 "${SKILL_DIR}/scripts/hunter_emo.py" animate <project_dir> --mode auto --format gif
# 也可显式指定：--mode sprite 或 --mode video；需真彩动态 PNG 时加 --format both
# 仅限用户主动要求单图弹性草稿预览时：
# python3 "${SKILL_DIR}/scripts/hunter_emo.py" animate <project_dir> --mode fast --allow-warp-draft --format gif
```

- **必须亲眼质检**：查看自动解码生成的 `qa_gif_wechat_dark.jpg`（微信深色模式 `#191919`）与 `qa_gif_wechat_light.jpg`，以及浏览器打开 `动图预览画廊.html` 逐张核查动作连贯性、循环有无跳帧、深色底有无白边。

### Stage 5 · 微信上架全套材料包准备与自动校验

详细平台规范与驳回红线见 [references/wechat-platform-spec.md](references/wechat-platform-spec.md)。

1. **串行生成 5 项上架配套视觉原画**（均绑定主 IP 锚点图，存入 `06_WeChat_Submit_Pack/assets_raw/`）：
   - `banner`（16:9 宽幅）：高饱和喜庆故事场景，**严禁白底、严禁任何文字/字母/Logo**。
   - `cover`（1:1 正面迎宾照）：纯白 `#FFFFFF` 无阴影无白描边无文字（脚本将自动精抠透明）。
   - `icon`（1:1 **纯大头正面特写**，不要身体与围巾）：纯白 `#FFFFFF` 无文字无描边，确保缩至 50×50 px 仍高辨识度。
   - `reward_guide`（4:3 讨赞赏萌态场景）：高饱和彩色底，**严禁文字/二维码/Logo**。
   - `reward_thanks`（1:1 致谢比心场景）：高饱和彩色底，**严禁文字/二维码/Logo**。
2. **自动精抠裁切、组装 `submit/` 与生成上架文案**：
   ```bash
   python3 "${SKILL_DIR}/scripts/hunter_emo.py" build-launch-kit <project_dir>
   ```
   产出完整 `submit/` 目录（24 张以内合规 GIF + `封面图.png` + `聊天面板图标.png` + `详情页横幅.png` + `赞赏引导图.png` + `赞赏致谢图.png`）、`上架文案.md`、深浅色交互 `预览.html`、`预览.png`、`qa_launch_assets_board.jpg` 以及一键打包 `.zip`。
3. **运行官方规格硬校验（必须 0 FAIL）**：
   ```bash
   python3 "${SKILL_DIR}/scripts/hunter_emo.py" check <project_dir>
   ```
   同时人工查看 `qa_launch_assets_board.jpg` 确认横幅零文字、封面与 50px 图标在深色底零白边、赞赏图色彩平滑后正式交付，并提醒用户本人登录微信表情开放平台完成实名投稿。
