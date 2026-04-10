# 示例输入输出

## 示例 1

**输入**

```bash
python3 scripts/main.py "AAPL" --period "最近1个月" --forecast
```

**典型输出**

- 终端打印中文 markdown 摘要
- 生成 `reports/AAPL_时间戳/report.html`
- 生成 `reports/AAPL_时间戳/price_history.csv`
- 生成 `reports/AAPL_时间戳/report_data.json`

## 示例 2

**输入**

```bash
python3 scripts/main.py "Tesla" --period "本周" --forecast
```

**预期行为**

- 自动解析 `Tesla -> TSLA`
- 拉取本周价格与成交量数据
- 生成“事件驱动 + 情景预测”区块

## 示例 3

**输入**

```bash
python3 scripts/main.py "Microsoft" --start 2026-02-01 --end 2026-04-01 --no-forecast
```

**预期行为**

- 自动识别为自定义区间
- 仅生成分析报告，不生成 3 到 5 日预测块

## 终端摘要示例样式

```markdown
# 美股分析摘要：NVIDIA (NVDA)
- 分析区间：最近3个月
- 当前价格：112.35 USD
- 区间涨跌幅：+8.42%
- 一句话结论：短期震荡偏强，但高位波动仍需留意
- 关键观察：价格仍站上20日均线，成交量较20日均值略有放大
- 预测倾向：基准情景为震荡偏强
- 报告文件：.../report.html
```
