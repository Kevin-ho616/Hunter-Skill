# 猎人分镜提示词 · Hunter Storyboard

面向新一代长时长多镜头音画同步 AI 视频模型（`15s–60s`）的高密度逐秒分镜提示词技能。把一句模糊创意转化为精确到秒、四层结构化、可直接投入视频生成的高成功率分镜脚本，并内置零依赖 Python 校验脚本把关时间轴、镜头密度、台词语速与参考锚点一致性。

## 核心能力

- **双模式智能路由**：
  - **Mode A（多模态 `@` 资产锁定）**：针对真实商品包装、指定角色、连续空间与参考音频，自动输出素材筹备清单并在正文中精确绑定 `@标签`。
  - **Mode B（纯文生零参考防漂移）**：无需上传任何参考图或音频，利用强视觉轮廓、锁死色板与物理遮挡转场实现高稳定性出片，正文零 `@标签`。
- **四层结构化脚本架构**：`素材筹备（Mode A） → 【全局设定】 → 【逐秒分镜脚本】 → 成片质检盯屏点`，其中全局设定与逐秒脚本合并于同一代码块方便一键复制。
- **8 大商业与叙事题材剧本库**：覆盖微表情文戏、写实动作打戏、跨空间 FPV 一镜到底、高端品牌 TVC、魔性电梯广告与带货短剧、3D 精密产品拆解、2D/2.5D 商业 MG 动效、多语言出海本土化短剧。
- **4 套 45 秒标杆级完整范例**：可直接拆解复用的高质量长时长提示词模板。
- **内置自动化质检脚本**：零外部依赖 Python 3 CLI，校验 `0s → Ns` 无缝衔接、总镜数一致性、`@标签` 声明与使用闭环，以及中英文台词语速预算（`≤ 4.5 字/秒`、`≤ 3.0 词/秒`）。

## 安装

### 一键全局安装（推荐）

```bash
npx -y skills@latest add Kevin-ho616/Hunter-Skill --skill hunter-storyboard -g -y
```

### 手动安装

将本目录 `hunter-storyboard/` 复制到对应 Agent 的全局技能目录即可：

- **Antigravity**：`~/.gemini/config/skills/hunter-storyboard/`
- **Codex**：`~/.codex/skills/hunter-storyboard/`

## 目录结构

```text
hunter-storyboard/
├── SKILL.md                         # 核心工作流、四层架构与创作铁律
├── README.md                        # 安装与使用说明
├── LICENSE                          # MIT 开源协议
├── agents/
│   └── openai.yaml                  # Agent 展示名与默认提示词配置
├── references/
│   ├── genre-playbooks.md           # 8 大题材运镜配方与避坑清单
│   └── worked-examples.md           # 4 套 45 秒标杆级完整分镜示例
└── scripts/
    └── validate_storyboard.py       # 零依赖 Python 3 分镜结构与节奏校验器
```

## 快速上手示例

安装后直接对 Agent 说：

- **Mode A（商业电梯广告）**
  > 用 `hunter-storyboard` 帮我写一套 45 秒的魔性电梯广告逐秒分镜，主打一款气泡冷萃咖啡，带商品包装锁定和老板开门神反转，9:16 竖屏。

- **Mode B（纯文生一镜到底）**
  > 用 `hunter-storyboard` 写一个不需要任何参考图的 45 秒 FPV 一镜到底分镜提示词，主题是“深夜穿行百年老茶馆到江边码头”，16:9 横屏。

- **Mode B（商业 MG 动效）**
  > 用 `hunter-storyboard` 写一个 45 秒 2.5D 商业 MG 动画分镜，主题是“AI 工作流解放下班时间”，锁定瑞士极简色板，纯文生模式。

## 校验脚本用法

```bash
# 校验所有内置 45 秒标杆示例（严格模式）
python3 scripts/validate_storyboard.py references/worked-examples.md --all-blocks --duration 45 --strict

# 校验单个示例（例如第 2 个纯文生一镜到底案例）
python3 scripts/validate_storyboard.py references/worked-examples.md --example-index 2 --duration 45 --mode t2v

# 校验自定义脚本并输出 JSON 体检报告
python3 scripts/validate_storyboard.py my_storyboard.md --duration 45 --mode ref --json
```

## 开源协议

基于 [MIT License](LICENSE) 开源。

## 自动更新

安装时保留整个技能目录。支持运行脚本的客户端会按 `SKILL.md` 的要求，在每次调用前检查本技能的更新。需要 Python 3.9 或更高版本。公开仓库可以匿名检查，无需 GitHub 账号。

已有旧版且目录里没有 `scripts/sync_github.py` 时，先备份本地修改，再安装一次新版。也可在新版的技能目录中手动运行 `python3 -B scripts/sync_github.py`。首次核对后会记录本地版本，后续仅同步本技能发生的变化。被替换的文件备份到 `~/.codex/skill-backups/<技能名>/`。断网或修改冲突时保留原版，下次调用再检查。更新脚本不上传本地文件。
