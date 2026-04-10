# Output Contract

始终尽量输出成可直接复制给 Seedance 2.0 / 图像模型的格式。

## Standard Output Order

### 1. 首帧设定
用短 bullet，不要长篇解释。
建议字段：
- 主体
- 镜头
- 表情 / 情绪
- 光线与主色
- 吸睛点

### 2. First Frame Prompt
```text
<copyable prompt>
```

### 3. 尾帧设定
建议字段：
- 最终姿态
- 构图定格点
- 尾帧情绪
- 是否可循环

### 4. Last Frame Prompt
```text
<copyable prompt>
```

### 5. Seedance 2.0 Final Prompt
```text
<copyable prompt>
```

### 6. Continuity Anchors
```text
same character, [face anchor], [eye anchor], [hair anchor], [main accent color], [signature silhouette]
```

## Prompt Length Guidance

- First Frame Prompt：中长，强调画面完成度
- Last Frame Prompt：中长，强调定格冲击力
- Seedance 2.0 Final Prompt：中长，强调时间结构、镜头运动、动作与特效
- 不要在代码块里混入解释文本

## Minimal Mode

如果用户只要最核心结果，压缩为三段：
1. `First Frame Prompt`
2. `Last Frame Prompt`
3. `Seedance 2.0 Final Prompt`

## Input Checklist

生成前确认或自动补齐：
- 主角数量
- 主角性别/年龄感
- 主角气质关键词
- 服装方向
- 主能力类型
- 场景方向
- 比例（默认 9:16）
- 是否已有参考图
