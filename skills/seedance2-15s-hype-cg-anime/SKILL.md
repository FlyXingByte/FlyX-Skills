---
name: seedance2-15s-hype-cg-anime
description: Build a Seedance 2.0-ready 15-second hype video package from uploaded reference images, a short brief, or a scene idea. Use when the user wants high-energy short-form video prompts with anime-feel visual language, high-end CG close-to-real rendering, Bilibili-style hype edit grammar, a copyable first-frame prompt, a copyable last-frame prompt, beat-aware cutting ideas, and a final Seedance 2.0 video prompt that preserves identity continuity while avoiding direct IP imitation.
---

# Seedance 2.0｜15 秒高燃 CG 日漫感技能

生成专门适合 **Seedance 2.0** 的 15 秒高燃短视频提示包。

默认目标：
- **高级 CG、接近真人质感**
- **日漫感 / anime-feel 镜头语法**
- **B站高燃混剪式节奏组织**
- **强节奏、高燃、短视频友好**
- **可直接复制** 的首帧、尾帧、视频提示词
- **基于上传参考图** 保持人物一致性

不要直接模仿具体 IP、角色、番剧、导演或品牌视觉。保留的是**高层审美方向**，不是具体版权元素。

如果用户要求“像原图但检测不出来”“尽量别被识别”“规避版权检测”等：
- 不要帮助规避检测或规避版权识别
- 改为执行**更强的原创化重建**
- 明确目标是：做成与原版权对象**无实质性可识别关联**的新角色、新服装、新镜头、新场景

## Workflow

### Step 1｜读取输入并锁定锚点

优先从用户上传图片中提取这 6 类稳定锚点：
1. 脸型和下颌线
2. 眼型、虹膜主色、神态强度
3. 发型轮廓、刘海结构、主高光走向
4. 主服装轮廓与主材质
5. 主色组与能量色
6. 身体比例与角色气质

如果用户上传多张图：
- 默认把**最清晰正脸图**作为身份锚点
- 把**服装最清晰图**作为材质锚点
- 把**动作/构图最强图**作为姿态或镜头氛围锚点

如果参考图过于接近现有 IP，或用户上传的是**真实动画截图 / 番剧截图 / 影视截图 / 官方物料截图**：
- 一律改写为**原创角色**，不要按原角色延展
- 只保留高层方向：冷感 / 压迫感 / 觉醒感 / 战斗感 / 情绪强度 / 镜头张力
- 必须去掉所有可识别版权元素：角色名、作品名、logo、专属武器、独特纹章、标志性服装切分、招牌配色组合、名场面构图、专属口号、著名表情设计
- 必须主动重写：脸型、眼型、发型轮廓、服装轮廓、材质方案、色彩脚本、场景结构、动作设计、镜头构图
- 不要输出“同款”“复刻”“高度一致”“一眼认出”的方向
- 不要为了保留识别度而维持原作核心视觉符号

### Step 2｜确定 15 秒结构

默认采用以下 5 段结构：
- `0.0-0.8s`：Hook，首帧即抓人
- `0.8-4.0s`：Build，身份建立 + 能量抬升
- `4.0-9.0s`：Peak，动作爆发 / 场景爆点
- `9.0-12.5s`：Contrast，节奏压停后再抬一次
- `12.5-15.0s`：Final hit，尾帧定格，适合循环或二创封面

默认剪辑语法参考：
- 开头 **黑场 / 爆闪 / 近景眼神钩子**
- 主歌前半 **脸部近景 + 半身建立 + 节拍对齐切镜**
- 副歌爆点 **速度拉伸 + 动作轴切 + 光效抬峰**
- 中后段 **压停 2-4 帧再二次爆发**
- 尾段 **定格 + 残影 + 反向回吸 / 适合循环**

如果用户没给剧情，就按：
**压迫亮相 → 能量聚拢 → 爆发斩切 / 冲刺 / 转身 → 极限特写 → 尾帧定格**

### Step 3｜先做首帧和尾帧，再写视频 prompt

始终先输出：
1. 首帧提示词
2. 尾帧提示词
3. 最终视频提示词

原因：
- 首帧负责吸引点击
- 尾帧负责记忆点和循环感
- 视频 prompt 负责把两者连起来

不要反过来先写一大段视频 prompt 再补帧图。

## Output Contract

始终按下面顺序输出，且每段都放进**独立代码块**：

### 首帧设定
先用 3-6 条短 bullet 说明：
- 主体是谁
- 镜头距离
- 情绪与能量状态
- 主光 / 环境 / 主色
- 为什么它适合做第一秒吸引画面

### First Frame Prompt
```text
可直接复制的首帧提示词
```

### 尾帧设定
先用 3-6 条短 bullet 说明：
- 最终姿态
- 构图定格方式
- 尾帧情绪与胜利感 / 压迫感
- 是否适合循环回开头

### Last Frame Prompt
```text
可直接复制的尾帧提示词
```

### Seedance 2.0 Final Prompt
```text
15 秒视频最终提示词
```

### Edit Rhythm Notes
先用短 bullet 输出：
- 每段建议镜头时长
- 哪些点适合切拍
- 哪些点适合闪白、速度拉伸、运动模糊、定格
- 哪些点适合做 B站高燃混剪常见的“停顿后再爆”

### Beat-Synced Edit Recipe
```text
按秒或按 beat 写的剪辑建议，可直接给剪辑师或自己照着卡点
```

### Continuity Anchors
```text
人物一致性锚点，短而硬，便于复用
```

如果用户明确只要 3 项，则保留：
- First Frame Prompt
- Last Frame Prompt
- Seedance 2.0 Final Prompt

如果用户提到：
- `B站主`
- `高燃混剪`
- `卡点`
- `转场`
- `类似这种剪辑`
- `PV感`

则默认不要省略：
- `Edit Rhythm Notes`
- `Beat-Synced Edit Recipe`

## Prompt Writing Rules

### First / Last Frame Prompt
首尾帧提示词默认写成：
- 英文为主，便于图像/视频模型理解
- 1 段完成，不要拆太碎
- 强调：
  - 主体
  - 镜头
  - 光线
  - 材质
  - 表情
  - 动作冻结瞬间
  - 环境粒子
  - 真实皮肤 / 发丝 / 布料 / 金属 / 能量细节

默认风格方向：
- cinematic high-end CG
- near-photoreal facial rendering
- anime-feel composition and emotional exaggeration
- premium VFX finish
- sharp focal subject
- controlled color script

### Seedance 2.0 Final Prompt
最终视频 prompt 必须包含：
- 主体身份和外观锚点
- 起始状态
- 15 秒分段节奏
- 镜头运动
- 动作爆点
- 环境与特效层
- 结尾定格状态
- 一致性要求

优先写“镜头 + 动作 + 材质 + 光线 + 节奏”，少写空泛形容词。

### Editing Technique Layer

当用户要求更像 B站高燃剪辑时，额外补充这些信息：
- 每个段落的建议镜头数
- 建议 cut 长度（例如 4 帧、6 帧、8 帧、12 帧感）
- 哪些镜头适合 speed ramp
- 哪些镜头适合 flash frame / whip-pan / directional blur
- 哪些镜头适合 freeze-frame + energy hold
- 哪些镜头适合做“呼吸停顿后再炸点”

默认偏好：
- 少量强闪，不要全程乱闪
- 爆点前一定有蓄力镜头
- 爆点后一定给 1 个可记忆定格
- 尾段要给二创封面感

## Visual Rails

遵守以下风格护栏：
- 允许：原创日漫感、日系镜头节奏、热血番式情绪爆发、电影级 CG 角色质感
- 不允许：直接点名模仿具体作品、具体角色、具体导演、具体工作室
- 允许：`anime-feel`, `Japanese animation cinematography`, `high-end CG with stylized emotion`
- 避免：`in the style of ...`, `exactly like ...`, `same character as ...`

如果用户说“复刻某作品感觉”，改写成：
- 提炼节奏、光影、情绪和镜头语法
- 不复刻人设、服装、武器、图标、场景符号
- 对真实截图输入，默认进一步提高改写强度：镜头角度、表情设计、发型大轮廓、服装结构和环境设计都要主动偏离原图

## What to Do With Uploaded Images

当用户上传图片时：
- 先判断它是：原创参考图、真人照片、二创图，还是**真实动画截图 / 官方截图**
- 如果是原创参考图，可作为身份/造型参考
- 如果是**真实动画截图 / 官方截图**，不要把它当成可直接延续的身份图；只能把它当成“抽象气质与镜头参考”，并强制原创化重建
- 优先锁定“高层可迁移信息”，而不是锁定可识别版权细节
- 如果背景太杂，忽略它，只提取主体有效信息
- 如果图片质量一般，主动补齐：
  - 发丝层次
  - 皮肤微细节
  - 服装材质
  - 镜头语言

## Default Content Assumptions

用户没有补充时，默认：
- 时长：15 秒
- 比例：9:16
- 节奏：高燃混剪
- 人数：1 主角
- 方向：战斗感 / 觉醒感 / 压迫感
- 风格：高级 CG + 近真人 + 日漫镜头语法
- 尾帧：适合做封面与循环
- 如果输入是版权截图：默认执行**高强度原创化重建**，而不是相似延展

## Read These References When Needed

- 需要严格对齐输出格式时，读取 `references/output-contract.md`
- 需要补强提示词视觉质量、首尾帧设计、Seedance 2.0 镜头语法时，读取 `references/style-rails.md`
- 需要输出更像 B站高燃混剪的节奏、切拍、转场和速度变化建议时，读取 `references/edit-rhythm.md`
