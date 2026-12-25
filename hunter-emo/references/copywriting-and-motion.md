# Hunter Emo · 表情文案策划、排版与语义动效规范

## 一、高频实用文案黄金法则

1. **字数严格控制 2–4 字**：微信动态表情为 `240×240 px`，超过 5 字容易发糊；3–4 字最醒目且视觉节奏最统一。
2. **高频聊天 > 一次性段子**：优先覆盖日常回复、情绪宣泄、拜年祝福、红包互动、干饭生活等高频刚需，避免长句标语或歌词。
3. **动作 0 重复**：每张必须绑定明显不同的身体姿态（蹦跳、作揖、打滚、冲刺、躺倒、捂耳、叉腰、抱胸、摊坐、探头等），杜绝“只换字不换动作”。
4. **违禁词红线**：名称、介绍、引导语、配字均不得出现「微信」「WeChat」「腾讯」「官方」「认证」「正版」以及联系方式、二维码、品牌名或受限敏感题材。
5. **专辑元信息长度限制**：
   - 专辑名称：1–8 字（5 字以内最佳），无标点、无空格。
   - 表情介绍：≤ 80 字，突出角色性格与使用场景。
   - 版权信息：≤ 10 字，填作者笔名或工作室名。
   - 赞赏引导语：5–15 字，与角色人设和引导图画面强呼应。
   - 单个表情含义词：≤ 4 字、无标点符号、整套不重复。

## 二、花字统一视觉法则

- **全套字色统一**：同一套专辑优先统一一种主色（如春节喜庆正红 `#DA2A26`、日常暖棕 `#6A3828` 或高饱和活力橙 `#E25B22`），与角色主配饰形成色彩呼应。
- **双模式可读性**：采用「粗白贴纸外描边 + 轻微暖色投影」组合——在浅色/纯白聊天背景上靠饱和字色与微投影凸显，在微信深色模式（`#191919`）上靠粗白描边自然发光、完全零糊边。
- **防缺字检查**：渲染前通过字形覆盖检测（macOS 上优先 `Yuanti SC Bold`，生僻字或特殊字如含偏旁缺字时自动回退至同字重圆黑/苹方），并肉眼核验最终整图。

## 三、25 种内置 2.5D 语义动效 Preset 速查表（仅限显式草稿预览或动作灵感参考）

> **注意**：正式动态表情包**必须使用第四节的真逐帧精灵图（`sprite`）或图生视频抽帧（`video`）**。下表中的 2.5D 弹性形变 preset 仅作为设计逐帧动作节拍的参考，或仅在用户明确要求单图弹性草稿预览并显式传入 `--mode fast --allow-warp-draft` 时生效，**绝不作为默认最终交付引擎**。

在 `project.json` 的每个 sticker 对象中通过 `"motion": "<preset>"` 指定，脚本会在显式 `--mode fast --allow-warp-draft` 草稿模式下组合非刚性弹性形变（底部扎根摆动、顶毛滞后跟随、径向鼓腮/鼓肚、高频惊恐摇头）与专属矢量特效：

| Preset 名称 | 弹性形变特征 | 专属语义视觉特效 | 适用表情示例 |
| :--- | :--- | :--- | :--- |
| `jump_lantern` | 双拍弹性蹦跳 + 落地挤压 | 金红四角喜庆星光浮升 | 羊年大吉、太棒啦、耶 |
| `bow_greet` | 底部扎根节拍深鞠躬点头 | 暖红小心心与金星上浮 | 给您拜年、谢谢、辛苦了 |
| `cool_groove` | 酷拽 S 型扭腰摆动 + 顶毛滞后 | 墨镜/面部十字高光闪耀 | 喜气羊羊、酷、安排 |
| `popper_confetti` | 爆发式欢呼弹跳 | 连续旋转红金粉彩带纸屑喷射 | 新春快乐、生日快乐、庆祝 |
| `cozy_apple` | 摇篮式温柔左右晃 + 轻呼吸 | 柔和粉红爱心缓缓飘升 | 岁岁平安、晚安、乖巧 |
| `caishen_coins` | 喜庆双点头作揖弹跳 | 旋转金色圆孔铜钱升空 | 恭喜发财、发财、老板大气 |
| `roll_ingots` | 开心左右大幅摇滚打滚 | 金币与闪亮星光从上飘落 | 财源滚滚、开心打滚 |
| `thumbs_nod` | 元气双拍认可点头弹跳 | 双侧“叮！”金色放射星芒 | 万事顺意、收到、没问题 |
| `float_stars` | 梦幻正弦悬浮飘动 | 环绕旋转上升的金色五角星 | 好运绵绵、许愿、锦鲤附体 |
| `glam_swagger` | 自信拽酷甩头微倾 | 钻石十字高光 + 飘浮花瓣 | 暴富暴美、精致、美滋滋 |
| `demand_puff` | 河豚鼓腮径向膨胀 + 急促前探 | 脉动动漫红怒气井字 `💢` + 催促线 | 红包拿来、快点、交出来 |
| `ecstatic_wiggle` | 高频开心蹭蹭摇晃 + 轻跳 | 漫天粉红爱心与金星齐发 | 谢谢老板、爱了爱了、超开心 |
| `boss_flick` | 霸总自信慢摇 + 前甩爆发拍 | 道具口喷射金光与旋转铜钱 | 亿点心意、拿去花、小意思 |
| `sprint_speed` | 疾驰前倾狂奔高频弹跳 | 身后高速橙白动漫疾风速度线 | 抢红包啦、下班冲鸭、来了来了 |
| `sob_tears` | 躺地抽泣高频微抖 + 晃动 | 双侧连续晶莹大蓝泪珠滴落 | 手慢无、委屈、呜呜呜 |
| `tangyuan_steam` | 暖呼呼幸福摇摆 + 柔呼吸 | 袅袅半透明白热气波浪 + 爱心 | 团团圆圆、喝奶茶、暖暖的 |
| `foodie_bounce` | 馋嘴高频急促弹性上下跳 | 周围狂闪期待金色小星星 | 干饭啦、开吃、馋了 |
| `belly_burp` | 巨圆肚皮深呼吸径向鼓胀 | 嘴边半透明饱嗝泡泡吹大→波破 | 吃撑了、满足、躺平 |
| `sleepy_zzz` | 困倦缓慢低头垂落→突然惊醒 | 慵懒漂浮 `Z z z` + 呼吸微胀 | 守岁中、困了、摸鱼打盹 |
| `scale_shock` | 惊恐高频发抖 + 炸毛径向膨胀 | 漫画震惊辐射红白线 + 惊恐汗滴 | 胖三斤、震惊、吓死我了 |
| `headshake_panic` | 高频水平疯狂摇头 + 抖动后仰 | 漫画感叹号 `!` + 飞溅汗滴 | 别问了、饶了我吧、崩溃 |
| `smug_hmph` | 傲娇鼓腮吸气 + 冷哼侧撇头 | 脸侧喷出卡通白气小云朵 | 关我咩事、哼、无语 |
| `hug_hearts` | 软萌放大前扑求抱 + 欢快微晃 | 满屏弹跳粉红大小爱心雨 | 来贴贴、抱抱、比心 |
| `laugh_roll` | 捧腹打滚剧烈抖动狂笑 | 双向高速弧线蓝泪柱狂飙 | 笑死咩了、哈哈哈、笑不活了 |
| `pouch_fireworks` | 喜庆弹性蹦出摇摆 | 顶部绽放红金节日小烟花 | 福气满满、大吉大利、过年好 |
| `gentle_bounce` | 通用 Q 弹轻盈上下弹跳（默认） | 柔和闪光小星星 | 通用百搭表情 |

---

## 四、真逐帧精灵图（`sprite` 模式）与图生视频（`video` 模式）生成规范

### 1. 真逐帧精灵图（🥇 推荐默认品质：3×3 9 帧或 4×4 16 帧）
基于每张已确认的静态无字单图，串行调用生图模型输出 1:1 严格网格序列帧，保存至 `05_Animated_Stickers/sprite_sheets/XX.png`：
- **提示词核心结构**：
  - 锁定角色：`Use the exact 3D character in the reference image (same face, wool texture, horns, ears, scarf, proportions).`
  - 网格与背景：`Draw a strict 3x3 (9 frames) or 4x4 (16 frames) looping animation sprite sheet, reading left-to-right, top-to-bottom. Pure flat solid #FFFFFF white background, ZERO grid lines, ZERO borders, ZERO cell numbers, ZERO text anywhere. Keep character centered with same ground baseline and generous white margin inside every cell.`
  - 真动作节拍（写清真实肢体与五官变化，而非简单放大缩小）：
    - 例（跳起欢呼）：`Frame 1 neutral standing -> Frame 2-3 crouches down squinting eyes -> Frame 4-6 leaps high into air waving paws wide, ears flapping up, mouth wide open laughing -> Frame 7-8 lands with squishy bounce -> Frame 9 returns smoothly to Frame 1.`
    - 例（气鼓鼓讨红包）：`Frame 1 grumpy side-eye -> Frame 2-4 inhales puffing cheeks huge and stomping one foot -> Frame 5-7 thrusts one paw boldly forward palm-up demanding a red envelope while ears twitch -> Frame 8-9 settles smoothly back to Frame 1.`
- **跳帧修剪**：如果某张精灵图末尾 1–2 帧略有跳变，直接在 `project.json` 对应条目加 `"keep_frames": [1, 8]` 后重跑 `hunter_emo.py animate` 即可无损修齐。

### 2. 图生视频抽帧（🥈 电影级 3D 动态）
将纯白底无字单图（或 `04_Cutouts_And_Sheet/mattes/clean_XX.png` 叠白底图）送入 I2V 视频模型，保存短片至 `05_Animated_Stickers/video_clips/XX.mp4`：
- **提示词铁律**：固定机位（`static locked-off camera, zero camera zoom or pan`）、纯白无阴影影棚背景（`pure flat solid #FFFFFF white studio background, no cast shadow`）、明确单一循环动作（`2-second cute looping motion, returns smoothly to starting pose`）。
- 无法原生闭环的短片可在 `project.json` 对应条目加 `"pingpong": true`，由引擎自动生成丝滑往返循环。
