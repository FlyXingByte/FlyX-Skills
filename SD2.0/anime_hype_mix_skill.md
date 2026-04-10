---
name: anime-hype-edit-multiprompt-seendance-v5
description: Convert a reference character image, brief, and story spine into a structured Seendance 2.0 package with separate code-block prompts for character design, outfit sheet, scene sheet, storyboard grid, and the final video prompt. Image prompts must be ultra-detailed and visually precise; the final Seendance 2.0 video prompt must stay within 4000 characters while preserving beat-sync detail, face-keyframe hooks, the 15s hype structure, and the 9s micro-rewind second peak.
---

# 日漫高燃混剪分窗版 Skill

## Goal

把一张角色参考图、人物设定和故事主线，整理成一套适合 `Seendance 2.0` 工作流的多段输出。

默认不再把所有内容塞进一个大 prompt。  
不同用途的指令，必须放在不同的代码窗里输出。

默认输出至少包含：

1. `Character Design Prompt`
2. `Outfit Comparison Prompt`
3. `Scene Design Prompt`
4. `Storyboard Grid Prompt`
5. `Seendance 2.0 Final Prompt`

如果是 `narrative` 模式，可额外输出：

6. `Narrative Beat Sheet`

## Output Contract

这是本 skill 的硬规则：

- 每一种指令都必须放在**单独的代码窗**里
- 不允许把绘图指令和视频指令混在同一个代码窗
- 不允许把 5 类 prompt 合并成一个超长代码块
- 每个代码窗上方用简短标题标明用途
- 代码窗内部只放可复制内容，尽量不要夹杂解释

标准输出顺序：

### Character Design Prompt
```text
...
```

### Outfit Comparison Prompt
```text
...
```

### Scene Design Prompt
```text
...
```

### Storyboard Grid Prompt
```text
...
```

### Seendance 2.0 Final Prompt
```text
...
```

## Length Policy

- **绘图指令越长越好，越精致越好**
- **只有最终给 Seedance 生成视频的 prompt 需要控长**
- `4000` 字符限制只强制作用于 `Seendance 2.0 Final Prompt`
- 字符统计只看最终视频代码窗里的实际 prompt 内容
- 其余绘图 prompt 不需要控到和视频 prompt 一样短，默认应尽可能详细、精确、华丽、可执行

结论：

- `Character / Outfit / Scene / Storyboard` 四类绘图 prompt 默认应写到足够长、足够精、足够细
- `Seendance 2.0 Final Prompt` 才负责视频调度、节奏、镜头、音效，并且必须保持紧凑、可执行
- 当接近字符上限时，优先压缩重复修饰词、重复材质词、重复负面约束，不压缩音乐卡点和镜头节奏信息

## When To Use

- 用户想做 `15s` 日漫高燃混剪
- 用户想做 `30-60s` 有情节的动漫短片
- 用户希望先把角色、服装、场景、分镜分别做精，再进入视频阶段
- 用户明确要求“不同指令分开给”
- 用户要求绘图 prompt 非常精细、极端精致、接近商稿设定图级别

## Modes

- `hype`
  - 默认模式
  - 适合 `15s` 高燃混剪
  - 目标是高节奏、高记忆点、高视觉升级

- `narrative`
  - 用户提到“觉醒 / 变装 / 情节 / 故事 / 五幕”时启用
  - 适合 `30s / 45s / 60s`
  - 目标是完整情绪弧线 + 连续觉醒 + 可见变装过程

## Inputs

### 必需输入

1. `base_character_image`
   - 1 张角色参考图

2. `character_brief`
   - 至少包含：年龄感、气质、能力类型、性格关键词、身份

3. `story_spine`
   - 一句话主线
   - `hype` 默认可写成：`压迫亮相 -> 情绪抬升 -> 能力爆发 -> 终结定格`

### 可选输入

- `mode`
- `video_length`
- `aspect_ratio`
- `music_beat_map`
- `dominant_color`
- `character_count`
- `licensed_reference_links`
- `awakening_trigger`
- `transformation_sequence`
- `transformation_style`
- `loopable`
- `platform_hint`
- `face_keyframe_boost`

## Defaults

- `mode: hype`
- `video_length: 15s` for `hype`, `45s` for `narrative`
- `character_count: 1`
- `aspect_ratio: 跟随用户，未指定时默认 9:16`
- `music_beat_map: BPM 140-150, 4/4, 0.0-0.6 hook -> 0.6-5.0 build -> 5.0-9.0 action peak -> 9.0-13.0 contrast with micro-rewind -> 13.0-15.0 loop close`
- `dominant_color: 选择 1 个主色，默认 cold blue`
- `transformation_style: 能量包裹型`
- `loopable: true`
- `platform_hint: vertical short-video feed`
- `face_keyframe_boost: true`

## Core Rules

### 1. Originality Gate

- 最终 prompt 开头必须写“原创化重建”约束
- 只保留高层气质、能力类型、情绪方向
- 不复刻现有 IP 的脸、服装、武器、符号、名场面、台词、声线
- 音频只能写 `已授权 / 免版权 / 自制`
- 如果输入角色过于接近已知 IP，必须改写成原创角色

### 2. Identity Lock

先从角色图中提炼 `Identity Fingerprint`，只保留最稳定的 5 个锚点：

1. 脸型轮廓
2. 眼角角度 + 双睑类型
3. 虹膜颜色 + 纹理 + 高光位置
4. 发型轮廓 + 高光带位置
5. 强调色色值（瞳色 / 能力色）

再生成一条 `Character Seed Phrase`，要求：

- 25-40 个英文词
- 放在每个镜头描述最前面
- 只描述脸、眼、发、强调色
- 不把服装写进种子短语

模板：

```text
same character, [face shape], [outer eye angle], [eyelid type], [iris color] [iris pattern], [catchlight placement], [brow type], [hair silhouette] with [highlight band], accent glow [hex]
```

### 3. Drawing Prompt Precision

所有绘图类 prompt 必须使用“极端精致”标准，不允许只写空泛形容词。

每个绘图 prompt 至少要覆盖以下层级中的大部分：

- 脸型结构
- 眼型、虹膜纹理、瞳孔形态、高光点位置
- 眉形、鼻梁、唇形、下颌线
- 发型层次、发束走向、顶部高光带、碎发前景
- 皮肤质感、冷暖暗部、次表面散射、汗珠或水珠
- 身体比例与剪影
- 服装材质、层次、接缝、扣件、磨损、反光
- 武器结构、护手、刃面、附着能量
- 主光方向、辅光、轮廓光、色温、曝光策略
- 空气材质、粒子层、环境湿度、烟雾、雨、火花、尘屑
- 构图、景别、镜头焦段感、前景遮挡、景深
- 商业级动漫成片质感，不是草图，不是平涂，不是模板化 AI 图

硬规则：

- 绘图 prompt 默认必须明显比视频 prompt 更长、更细、更具体
- 多用可执行名词和视觉名词，少用空泛词，如 `beautiful`, `epic`, `cool`
- 必须写清楚材质、结构、光线、色彩、空间、表情，不要只写风格词
- 如果角色是高燃动漫向，绘图 prompt 也要保持高级完成度，而不是“只靠特效堆砌”
- 除非用户明确要求精简，否则绘图 prompt 不做长度克制，默认朝“商稿级设定图说明书”方向写

### 3.5 15s Hype Structure Template

当 `mode = hype` 且 `video_length = 15s` 时，默认采用以下结构骨架，除非用户明确覆盖：

- `0.0-0.6s` Hook
  - 纯黑 / 极暗开场 -> 闪白或冲击过门 -> 眼部或脸部超特写
  - 必须有一次明确视觉爆点和强音过门

- `0.6-5.0s` Beat Build
  - `2-3` 个脸部 / 表情 / 半身关键镜头
  - 快切同步鼓点
  - 目标是先稳住前 `3s` 留存

- `5.0-9.0s` Action Peak
  - 连续 `3` 段全身动作或场景替换
  - 优先低机位、横移、轻推拉、速度拉伸

- `9.0-13.0s` Contrast Peak
  - 节奏瞬降
  - 强制插入 `0.2s` 左右的 `micro rewind`
  - 同时绑定 `inhale / reverse` 类音效
  - 随后给一个新机位、侧脸特写或慢动作高光回放，形成二次峰值

- `13.0-15.0s` Loop Close
  - 回到首帧构图的变体
  - 必须形成 `first_last_frame_rhyme`
  - 可以为平台层预留 loop/CTA 空间，但画面内默认不写字

### 3.6 Face Keyframe Module

每条 `15-60s` 视频都应额外挂 `2-3` 个脸部关键帧镜头，默认占总镜头数的 `20-30%`。

这 `2-3` 个关键脸部镜头必须遵循：

- 表情顺序：`中性 -> 反应 -> 微表情`
- 焦段倾向：`35-85mm` 等效
- 构图倾向：胸像 / 近景 / 特写 三档切换
- 每个关键镜头保留 `3-5` 帧表情停顿，用于首帧、封面或缩略图候选

默认放置位置：

- 第一个：`0-2s` 的钩子位
- 第二个：中段转折位，通常在 `5-9s` 或 `9s` 前后
- 第三个：收束前 `2s` 内

技术标记规则：

- `keyframe=true`
- `hires=true`
- `preserve_face_detail=true`

适用要求：

- `Storyboard Grid Prompt` 必须显式体现这 `2-3` 个脸部关键帧
- `Seendance 2.0 Final Prompt` 必须保留这些关键帧的位置与功能，不得因压缩而删除

### 3.7 Single-Color Discipline

`hype` 模式默认采用**单一主色调**策略。

规则：

- 全片只选 `1` 个 dominant color
- 推荐：`magenta` / `cold blue` / `lemon yellow`
- 其他色彩主要通过明度对比、曝光对比和少量中性色辅助，不靠多色堆叠
- 禁止做成多色杂讯、霓虹乱炫、没有主色中心的拼贴感

### 4. Shot Balance

- `脸部 / 眼神关键帧` 约 `20-30%`
- `半身情绪推进` 约 `20%`
- `全身动作爆发 / 场景替换` 约 `35-45%`
- `广角终结 / 余波 / loop收束` 约 `10-20%`

硬规则：

- 第一秒优先给脸或眼神记忆点
- 必须存在 `2-3` 个被明确标记的脸部关键帧
- 每 `6-8s` 至少插入一个脸部或表情节点
- 不允许连续 `4` 镜都只是远景或全身动作
- 全身镜头里角色脸部仍需可辨

### 5. Rhythm and Beat Sync

- 强拍负责 `决定性变化`
  - 切图
  - 切景别
  - 切场景
  - 切主光
  - 切主特效
  - 切服装

- 弱拍只允许 `Micro-Impact`
  - 1-2 帧闪白 / 黑闪
  - 残像叠切
  - micro push-in
  - 发丝 / 衣摆 / 电弧 / 粒子增强
  - 眼神 / 嘴角 / 呼吸微变化

- 不允许：
  - 强拍只有小动作
  - 弱拍发生大切换
  - 大切换脱离鼓点或音效事件

### 5.5 Beat Preservation Rule

当 `Seendance 2.0 Final Prompt` 接近 `4000` 字符上限时，以下内容视为**不可删减信息**：

- `music_beat_map` 的核心结构
- `0.0-0.6 / 0.6-5.0 / 5.0-9.0 / 9.0-13.0 / 13.0-15.0` 的 15 秒骨架
- 前奏 / 推进 / drop 爆发 / 收束 的时间段划分
- `9.0s` 左右的 `micro rewind` 二次峰值
- 强拍负责决定性切换、弱拍只允许 `Micro-Impact`
- drop 是最大视觉升级点
- `2-3` 个脸部关键帧的位置与功能
- 每个关键镜头对应的节奏事件、运镜、转场、音效绑定

如果必须压缩，按以下顺序处理：

1. 删减重复形容词
2. 合并重复材质描述
3. 合并重复负面约束
4. 用更短的词引用已在绘图 prompt 确认过的人设与场景

禁止压缩：

- 音乐卡点描述
- 节奏分段
- 15 秒结构模板本身
- `9s` 微倒带 / 吸气 / reverse 反差段
- 强弱拍职责
- drop / crash / outro 这些关键音乐事件
- 脸部关键帧模块
- 镜头时间轴中每镜的核心节奏功能

### 6. Visual Escalation

默认要求：

- `>=4` 个物理场景
- `>=5` 个强差异视觉状态
- `>=6` 次主光变化
- `>=5` 种主特效语汇轮换

可轮换的特效语汇：

- 雨丝 / 积水
- 电弧 / 雷光
- 残像 / 速度线
- 斩击轨迹 / 白爆
- 烟尘 / 碎石 / 火花 / 粒子雾

### 7. Camera Energy

每镜必须指定一个运镜能量等级：

- `L1 Setup`
  - `rack focus reveal`
  - `micro push-in 1-2%`
  - `static with breathing`

- `L2 Advance`
  - `micro push-in 2-4%`
  - `orbit 10-20°`
  - `parallax push`
  - `eye-track drift`

- `L3 Pressure`
  - `snap zoom`
  - `Dutch 10-15°`
  - `low-angle crane-up`
  - `vertical whip`

- `L4 Explosion`
  - `crash zoom`
  - `whip pan`
  - `roll 15-20°`
  - `object mask wipe`

### 8. Transition Rotation

至少轮换使用以下 5 类中的若干种：

- `Flash Cut`
- `Action Match Cut`
- `Whip Pan Cut`
- `Energy Mask Cut`
- `Ghosting Carry-over`
- `Hard Cut + Impact Frame`

### 9. SFX Binding

每镜至少绑定 1 条音效事件：

- 强拍切换：`sub-bass hit`, `metal impact`
- 场景切换：`whoosh`
- 拔刀 / 点亮：`electric crackle`, `metal scrape`
- 闪白帧：`high-frequency stab`, `glass-like hit`
- 落地 / 冲刺：`impact thud`, `water splash`
- 终结定格：`sudden silence + residual hum`

### 10. Hype Mode Rules

默认 `10-12` 镜，并优先贴合以下 `15s` 骨架：

- `0.0-0.6s` Hook：纯黑 / 闪白 / 眼部或脸部极近特写，必须强音过门
- `0.6-5.0s` Build：`2-3` 个脸部关键帧 + 半身起势，快切跟鼓点
- `5.0-9.0s` Action Peak：连续 `3` 段全身动作或场景替换
- `9.0-13.0s` Contrast Peak：强制 `micro rewind 0.2s` + 吸气或 reverse SFX + 新机位 / 慢动作 / 侧脸特写
- `13.0-15.0s` Loop Close：回到首帧构图变体，形成可循环收束

Drop 规则：

- `8s` 左右必须是全片最大升级点
- 优先同时完成 3 项以上变化：
  - 场景升级
  - 打光升级
  - 特效升级
  - 服装升级
  - 景别极端跳变

颜色和回环规则：

- 全片坚持一个 `dominant_color`
- 首尾必须做 `first_last_frame_rhyme`
- 默认 `loopable: true`

音频反差规则：

- `9.0s` 附近必须有一次二次峰值机制
- 优先形式：`micro rewind 0.2s` 或 `micro reverse + inhale`
- 反差段应暂时压低低频与打击感，再把注意力引回新机位或慢动作

### 11. Narrative Mode Rules

叙事模式必须有五幕弧线：

1. 平静 / 压制
2. 危机触发
3. 觉醒序列
4. 变装 + 战斗
5. 终结收束

#### Awakening Sequence

觉醒段必须连续，不可被其他镜头打断，至少包含：

- `S-1` 极限前静止
- `S-2` 内在世界
- `S-3` 触发点，必须回到脸部或眼部，强调虹膜爆亮
- `S-4` 能量外显爆发
- `S-5` 爆发后短暂静默

#### Transformation Sequence

每次变装必须可见，不允许硬切直接换好衣服。至少包含：

- `T-A` 变装开始
- `T-B` 过渡态，旧服装与新服装元素同时存在
- `T-C` 变装完成

## Workflow

1. 先做原创化重建，不直接沿用参考图造型
2. 判断 `hype` 或 `narrative`
3. 提炼 `Identity Fingerprint` 和 `Character Seed Phrase`
4. 先写高精度绘图 prompt
5. 再写视频用的 `Seendance 2.0 Final Prompt`
6. 按用途拆分到不同代码窗
7. 最后做 `Quality Gate`

## Output

默认输出以下 5 个代码窗。

如果 `mode = narrative`，在 `Storyboard Grid Prompt` 之后、`Seendance 2.0 Final Prompt` 之前，额外插入：

### `Narrative Beat Sheet`
```text
...
```

### 1. `Character Design Prompt`

用途：

- 角色设定母版
- 细到可用于单张高精角色设计图
- 这是所有后续服装、场景、分镜的角色一致性基准

要求：

- 必须是最精细的一块绘图 prompt
- 明确脸、眼、发、皮肤、体型、服装基础态、武器、五色主题锚
- 必须写 `no text, no labels, no watermark`

### 2. `Outfit Comparison Prompt`

用途：

- 同角色多套服装对比
- 至少 3 套服装
- 同一张图内展示，脸、发、体型绝对一致

要求：

- 每套服装都写材质、层次、剪影差异、能力联动
- 激活态与常规态都要可读
- 必须写 `same character`, `same face`, `same hair silhouette`

### 3. `Scene Design Prompt`

用途：

- 输出场景设计图或氛围图
- 支撑后续视频分镜中的空间差异

要求：

- 至少 4 个场景或 4 个场景态
- 每个场景写主光、色温、空气材质、特效语汇、空间结构
- 场景 prompt 也必须是高精度，不是简单列清单

### 4. `Storyboard Grid Prompt`

用途：

- 单张高质量分镜总览图
- 用于把 15 秒节奏可视化

要求：

- 强调镜头景别变化、表情、动作、打光和 FX 轮换
- 格内不得出现任何文字、数字、标号、水印
- 要写跨格特效延续、格间动势、整体色温弧线

### 4.5 `Narrative Beat Sheet`

用途：

- 仅在 `narrative` 模式下输出
- 用来先锁定情节和觉醒/变装顺序

要求：

- 用紧凑表格或紧凑行文写出五幕弧线
- 觉醒段必须标出 `S-1` 到 `S-5`
- 变装段必须标出 `T-A` 到 `T-C`
- 这一块也独立放在单独代码窗里

### 5. `Seendance 2.0 Final Prompt`

用途：

- 最终投喂视频模型
- 必须比绘图 prompt 更紧凑

要求：

- 保留角色锁定、场景轮换、镜头时间轴、音乐、音效、转场、负面约束
- 必须保留：dominant color、2-3个脸部关键帧、9s微倒带、首尾回环押韵
- 必须控制在 `4000` 字符以内
- 不要把绘图块里所有细节原封不动重复一遍
- 用“足够稳”的方式引用前面已经确定的角色与场景
- 不得通过删减音乐卡点、节奏分段、强弱拍规则来强行压缩长度

## Prompt Style Rules

### 通用

- 上方用简短标题，下方直接给代码窗
- 代码窗语言统一用 `text`
- 代码窗外只保留很少量必要说明
- 不要把分析过程写进代码窗

### 绘图 Prompt

- 默认优先使用英文长 prompt，允许补充少量中文说明
- 绘图 prompt 必须比视频 prompt 更精细
- 强调商业级动漫成片质感、材质、结构、表情、光线、空间
- 不要只写风格标签

### 视频 Prompt

- 以紧凑自然语言为主
- 每镜用一行压缩表达
- 技术词优先使用稳定英文术语
- 目标是“可执行”
- 若是 `15s hype`，默认显式写出 `dominant_color`、`micro rewind 0.2s`、`loopable=true`、`first_last_frame_rhyme=true`

镜头行推荐格式：

```text
Shot 01 | 0.0-1.8s | intro | L1 rack focus reveal | eye close-up, cold restraint, faint electric arc | weak micro push only
```

## Quality Gate

最终输出前必须自检，并在最后单独给出：

```text
✓ Output Gate: separate code blocks for each prompt type
✓ Image Gate: character / outfit / scene / storyboard prompts are ultra-detailed
✓ Video Gate: only the final Seendance 2.0 prompt is constrained, and it stays within 4000 characters
✓ Beat Gate: beat-map detail, strong/weak beat duties, and drop structure are preserved
✓ Retention Gate: 15s structure, 9s second peak, and 2-3 face keyframes are preserved
✓ Quality Gate: identity locked / face-first coverage / beat-synced major cuts / >=4 scenes / >=5 visual states / >=6 lighting shifts / >=5 FX vocab / no IP imitation
```

如果是 `narrative`，额外检查：

```text
✓ Narrative Gate: 5-act arc complete / awakening S-1 to S-5 complete / every transformation includes T-A T-B T-C / no hard-cut outfit swap
```

## Constraints

- 不允许把所有 prompt 合并成一个代码窗
- 不允许把绘图 prompt 压缩成只有几行空泛描述
- 不允许用 `beautiful`, `epic`, `masterpiece` 这类空词代替结构细节
- 不允许只给视频 prompt 而省略绘图 prompt，除非用户明确只要视频 prompt
- 只有 `Seendance 2.0 Final Prompt` 需要控制在 `4000` 字符以内
- 其他绘图 prompt 默认越长越精致越好，不做不必要压缩
- 不允许为了压缩字符数而删除音乐卡点、节奏分段、强弱拍职责、drop 说明
- 不允许删除 `9s` 微倒带 / 吸气 / reverse 的二次峰值设计
- 不允许删除 `2-3` 个脸部关键帧或把它们降成普通远景
- 不允许在 `hype` 模式下使用多主色杂讯替代单主色策略
- 不允许首尾没有构图押韵却仍标记为 `loopable`
- 不直接复刻现有动漫角色或名场面
- 不使用未授权音乐、台词、视频片段
- 不允许脸漂移、发型坍塌、虹膜变化、强调色被光源完全压盖
- 不允许连续大量远景导致角色记忆点丢失
- 不允许整条片子只有同一种主光、同一种场景质感、同一种雷电描边
- `narrative` 模式下不允许用普通硬切完成变装
- 若用户未给细节，使用稳健默认值，不反复追问
