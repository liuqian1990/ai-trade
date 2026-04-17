# 缠论加密货币自动化交易系统 — 设计文档

> 版本: v0.5 | 日期: 2026-04-17
>
> v0.2 修订: 基于 expert review，AI 从决策者降级为评分器，规则策略做主决策，
> V1 简化多周期为 1H+15m，增强风控和执行层可靠性。
>
> v0.3 修订: 专业量化review — 风控集成到回测阶段，新增Walk-Forward验证，
> Monte Carlo风险分析，BTC/ETH相关性风控，数据质量校验，策略参数YAML外部化，
> 结构化日志设计，trades表补充止损/止盈字段，盈利统计与策略优化闭环，
> 多页面Streamlit Dashboard设计。
>
> v0.4 修订: 市场微观结构修正 — 动态滑点模型(波动率+深度)，永续合约Funding Rate建模，
> 信号执行延迟模型，未来函数验证机制，流动性过滤，决策管线重排(Market Regime→Risk→AI)，
> AI异常检测升级，回测-实盘偏差模拟器。
>
> v0.5 修订: "防自嗨"层 — 信号真实性验证(随机对照组+forward return分布)，
> 严格实时模式(禁止使用未确认结构)，AI从评分器升级为否决器(veto-first)，
> 交易频率控制增强(周/月/连亏降频)，信号稀缺化(top 5%过滤)。

## 1. 项目概述

**缠论 + AI辅助** 加密货币自动化交易系统。

**核心原则**: 规则策略做主决策，AI做辅助评分。先证明不用AI也能赚钱，再用AI增强。

- 缠论引擎: 提供结构化市场分析（笔/线段/中枢/买卖点）
- 规则策略: 趋势四维判断(方向/阶段/能量/级别) + 缠论买卖点 → **主决策**
- AI大模型: 对信号打分(0-1)，增强信心 → **辅助评分器**（不参与核心决策）

### 目标市场与品种

| 项目   | 说明                                      |
| ---- | --------------------------------------- |
| 交易所  | **Binance** (主力) + **OKX** (备用)         |
| 交易对  | **BTC/USDT**, **ETH/USDT** (永续合约)       |
| V1周期 | **1H (趋势) + 15m (入场)** (先只做这两个，稳定后再加4H) |
| 交易模式 | 现货 + 合约 (可选杠杆)                          |

### 系统目标

- 实时行情采集 → 缠论结构分析 → 规则策略决策 → AI辅助评分 → 风控过滤 → 自动下单
- **决策链**: 缠论做眼睛(结构识别)，规则做大脑(交易决策)，AI做顾问(辅助评分)
- 先回测证明**纯规则策略可盈利**，再引入AI增强
- 可视化图表验证缠论元素正确性
- 生产级风控体系

***

## 2. 核心技术栈

| 组件        | 技术                          | 说明                      |
| --------- | --------------------------- | ----------------------- |
| 语言        | Python 3.11+                | 异步支持好，生态丰富              |
| 交易所API    | ccxt (async)                | 统一接口，同时支持 Binance + OKX |
| 数据库       | **PostgreSQL**              | 存储K线、交易记录、分析结果          |
| 数据库驱动     | asyncpg                     | 异步PostgreSQL驱动，高性能      |
| 数据处理      | pandas, numpy               | K线计算、指标计算               |
| MACD/指标   | 自研                          | 背驰检测用的MACD从零实现          |
| **大模型**   | **GLM / OpenAI / Qwen API** | 缠论结构分析 → AI辅助评分(非决策)    |
| **LLM接入** | **openai SDK**              | 统一接口，支持多家模型切换           |
| 图表        | plotly                      | 交互式K线图 + 缠论元素叠加         |
| 仪表板       | Streamlit                   | 实时监控面板                  |
| 配置管理      | pydantic-settings           | 环境变量 + YAML配置           |
| 测试        | pytest, pytest-asyncio      | 单元测试 + 集成测试             |

***

## 3. 系统架构

```
┌─────────────────────────────────────────────────────┐
│                   CLI / Dashboard                     │
├──────────┬──────────┬──────────┬────────────────────┤
│ fetch_data│ backtest │ analysis │ live_trade         │
├──────────┴──────────┴──────────┴────────────────────┤
│     Decision Pipeline (逐层过滤，最后才用AI)            │
│  ① Market Regime → ② Liquidity → ③ Cooldown         │
│  → ④ Risk Pre-check → ⑤ AI Scorer(最慢，最后调)      │
├─────────────────────────────────────────────────────┤
│              Risk Manager (生产级风控)                  │
│  回撤熔断 / 连亏保护 / 波动率仓位 / 组合级风控          │
├─────────────────────────────────────────────────────┤
│            Execution (可靠执行层)                       │
│  重试机制 / 幂等下单 / 持仓对账 / 状态校验              │
├─────────────────────────────────────────────────────┤
│         AI Scorer (辅助 — 异常检测 + 评分)              │
│  GLM/OpenAI/Qwen → 异常检测 + 信号评分(0-1)            │
├─────────────────────────────────────────────────────┤
│          Strategy (规则策略 — 主决策)                    │
│  趋势四维判断 + 缠论买卖点 + 区间套(1H+15m)             │
├─────────────────────────────────────────────────────┤
│               Chan Theory Engine (核心)                │
│                                                       │
│  K线包含 → 分型 → 笔 → 线段 → 中枢 → 走势 → 背驰 → 买卖点  │
│                                                       │
├─────────────────────────────────────────────────────┤
│                    Data Layer                          │
│  CCXT (Binance/OKX)  │  WebSocket  │  PostgreSQL     │
└─────────────────────────────────────────────────────┘
```

***

## 4. 缠论核心引擎 (chan\_engine/)

### 4.1 处理流水线

严格的自底向上流水线，每个阶段的输出是下一个阶段的输入：

```
原始K线 → K线包含合并 → 分型识别(顶/底) → 笔 → 线段 → 中枢 → 走势类型 → 背驰 → 买卖点
```

### 4.2 各层算法详述

#### 4.2.1 K线包含处理

**问题**: 相邻K线存在包含关系（一根的高低范围完全包含另一根），需要合并。

**规则**:

- 上升趋势中: 取 `max(high1, high2)` 和 `max(low1, low2)` — 向上合并
- 下降趋势中: 取 `min(high1, high2)` 和 `min(low1, low2)` — 向下合并
- 方向判断: 当前K线 high > 前K线 high 且 low > 前K线 low = 上升；反之为下降
- 方向不确定时（首次出现或平移）: 默认按上升处理

**增量处理**: 每收到一根新K线，只与最后一根合并K线比较。包含则合并，否则追加。

#### 4.2.2 分型识别

三根连续的**合并后K线**构成窗口：

- **顶分型**: `mid.high > left.high` 且 `mid.high > right.high` 且 `mid.low > left.low` 且 `mid.low > right.low`
- **底分型**: `mid.high < left.high` 且 `mid.high < right.high` 且 `mid.low < left.low` 且 `mid.low < right.low`

**增量检测**: 新增K线时只检查以倒数第2根为中间K线的窗口。

#### 4.2.3 笔检测

连接相邻的顶分型和底分型：

- **向上笔**: 底分型 → 顶分型
- **向下笔**: 顶分型 → 底分型
- **约束条件**:
  1. 顶底分型必须交替出现（不能顶→顶或底→底）
  2. 严格笔: 顶底分型间至少有1根独立的合并K线（不被分型共享）
  3. 新笔模式: 顶底分型间至少间隔5根原始K线
  4. 向上笔的顶分型价格必须高于底分型价格
- **同类型替换**: 如果连续出现同类型分型（如两个顶分型），保留更高的那个

#### 4.2.4 线段划分

由至少3笔组成，使用**特征序列法**：

1. 将笔序列转化为特征序列（每笔的端点作为一个元素）
2. 对特征序列执行包含处理（同K线包含逻辑）
3. 在处理后的特征序列中检测分型
4. 向上起始的线段: 被特征序列中的顶分型破坏
5. 向下起始的线段: 被特征序列中的底分型破坏

#### 4.2.5 中枢构建

中枢 = 至少3笔重叠的价格区间：

```
ZG (上边界) = min(前3笔的high)  — 三笔高点的最小值
ZD (下边界) = max(前3笔的low)   — 三笔低点的最大值
GG (最高点) = max(所有组成笔的high)
DD (最低点) = min(所有组成笔的low)
```

- 有效中枢: `ZD < ZG`（存在实际重叠区间）
- 延伸: 后续笔仍与 `[ZD, ZG]` 重叠则中枢延伸
- 脱离: 笔完全离开区间，中枢确认结束

#### 4.2.6 走势类型

- **盘整**: 只包含1个中枢的已完成走势
- **上涨趋势**: 2+个中枢，后续中枢的ZD/ZG高于前一个
- **下跌趋势**: 2+个中枢，后续中枢的ZD/ZG低于前一个

#### 4.2.7 背驰检测

使用MACD面积比较判断趋势动能衰竭：

1. 计算每笔对应区间的MACD柱状图面积（值的绝对值之和）
2. 对于同方向的两笔: 若第2笔价格创新高/低，但MACD面积缩小
3. 判定条件: `area2 / area1 < 阈值(默认0.9)` = 背驰
4. 顶背驰: 价格创新高 + MACD面积缩小 → 看跌
5. 底背驰: 价格创新低 + MACD面积缩小 → 看涨

#### 4.2.8 买卖点定义

| 买点     | 定义     | 触发条件                |
| ------ | ------ | ------------------- |
| **一买** | 底背驰点   | 下跌趋势末尾，最后一中枢之后出现底背驰 |
| **二买** | 回调确认   | 一买后价格回调，低点不低于一买低点   |
| **三买** | 中枢突破回调 | 突破中枢后回调，回调低点 > ZG   |

| 卖点     | 定义     | 触发条件                |
| ------ | ------ | ------------------- |
| **一卖** | 顶背驰点   | 上涨趋势末尾，最后一中枢之后出现顶背驰 |
| **二卖** | 反弹确认   | 一卖后价格反弹，高点不超过一卖高点   |
| **三卖** | 中枢跌破反弹 | 跌破中枢后反弹，反弹高点 < ZD   |

### 4.3 增量处理模型

核心设计: `CChanAnalyzer.process_kline(kline)` 逐根处理。

- 已确认的元素（笔/线段/中枢）不可变
- 只有未确认的"pending"元素会被更新或替换
- 适合实时交易: 新K线到达时只做增量计算，不全量重算

### 4.4 多周期分析（区间套）

跨时间周期确认信号：xox

```
4h出现一买 → 切换到1h看结构 → 1h也出现一买 → 信号强确认
```

每个时间周期维护独立的 `CChanAnalyzer` 实例，通过时间戳关联。

***

## 5. 趋势读图分析框架 (strategy/trend\_judgment.py)

### 5.1 概述

趋势读图框架是缠论引擎之上的**交易决策层**。缠论负责技术结构识别（笔/线段/中枢/买卖点），本框架负责系统性评估是否值得入场、入场方向、入场时机。

采用**双周期架构**:

- **趋势周期 (1H)**: 判断大方向和趋势阶段
- **交易周期 (15m)**: 寻找具体入场点

### 5.2 四维判断模型

在开仓前必须依次回答四个问题：

#### ① 趋势方向 — "做多还是做空?"

| 判断 | 标记      |
| -- | ------- |
| 多头 | ✅ 可考虑做多 |
| 空头 | ✅ 可考虑做空 |

**判断方法**:

1. **均线法**: 价格在均线之上=多，之下=空 (EMA20/EMA60)
2. **肉眼观察**: K线结构的高低点排列

**代码实现**: 基于 chan\_engine 的中枢方向 + 均线辅助

#### ② 趋势阶段 — "现在入场还来得及吗?"

| 判断  | 含义       | 操作        |
| --- | -------- | --------- |
| 非末期 | 趋势还在发展   | 可顺势入场 ✅   |
| 末期  | 趋势可能即将反转 | 谨慎/等待反转 ⭕ |

**判断方法**:

1. **缠论 — 走势必完美**: 当前走势类型是否接近完成（是否出现背驰信号）
2. **价格行为**: 是否出现相对反转结构（如关键支撑/阻力被突破）

**代码实现**:

- `trend_stage = NON_FINAL` 当: 无背驰 + 走势未完成
- `trend_stage = FINAL` 当: 出现背驰 + 走势结构接近完成

#### ③ 趋势能量 — "这个趋势有多强?" (评分制)

| 评分   | 含义   | 操作建议    |
| ---- | ---- | ------- |
| 8分+  | 强趋势  | 可重仓顺势 ✅ |
| 6-8分 | 一般趋势 | 轻仓顺势    |
| <6分  | 弱趋势  | 不建议顺势 ⭕ |

**能量评分方法**:

| 特征             | 评分 |
| -------------- | -- |
| 趋势K线实体大、影线短    | +2 |
| K线重叠度低（连续阳/阴线） | +2 |
| 窄幅通道式上涨/下跌     | +2 |
| 成交量放大配合        | +1 |
| MACD柱状图持续放大    | +1 |
| 缠论笔的长度递增       | +1 |
| 交易区间震荡（通道式行情）  | -2 |
| K线重叠度高         | -2 |

**代码实现**: `CTrendEnergyScorer` 计算综合能量评分 (0-10分)

#### ④ 趋势级别 — "这个趋势是哪个级别的?"

| 级别   | 含义             | 操作     |
| ---- | -------------- | ------ |
| 较大周期 | 1H的趋势来自4H/日线级别 | 优先交易 ✅ |
| 当前周期 | 1H的趋势只在1H有效    | 可以交易   |
| 较小周期 | 趋势只在15m有效      | 不考虑 ⭕  |

**判断方法**:

1. **缠论 — 中枢大小**: 中枢跨越的K线数量和价格幅度越大，级别越大
2. **MACD回踩0轴**: MACD在0轴上方/下方回踩的深度反映级别

**代码实现**:

- `trend_level = MAJOR` 当: 中枢跨越 > N根K线 且 4H也有同向走势
- `trend_level = CURRENT` 当: 中枢在当前周期有效但大周期不配合

### 5.3 决策流程

```
趋势周期(1H) 读图:
  ├── ① 方向 = 多头?
  │     ├── 是 → 继续
  │     └── 否 → 考虑做空或等待
  ├── ② 阶段 = 非末期?
  │     ├── 是 → 继续顺势
  │     └── 否 → 等待反转信号
  ├── ③ 能量 ≥ 8分?
  │     ├── 是 → 强势，可做
  │     └── 否 → 弱势，谨慎
  └── ④ 级别 = 较大周期?
        ├── 是 → 高优先级交易机会
        └── 否 → 低优先级或跳过

决策结果:
  ├── 做多 or 做空?
  ├── 随哪段势? (顺哪个级别的趋势)
  └── 交易周期(15m)是否做反转?
        └── 在15m图上找缠论买卖点入场
```

### 5.4 代码模块设计

```
strategy/
├── trend_judgment.py           # CTrendJudgment: 四维判断模型
├── trend_energy_scorer.py      # CTrendEnergyScorer: 趋势能量评分
├── trend_stage_detector.py     # CTrendStageDetector: 趋势阶段判断
├── trend_level_detector.py     # CTrendLevelDetector: 趋势级别判断
├── decision_engine.py          # CDecisionEngine: 综合决策引擎
└── chan_strategy.py            # 整合缠论信号 + 趋势判断
```

**核心类**:

```python
@dataclass
class CTrendJudgment:
    """趋势四维判断结果"""
    direction: Direction          # ① 方向
    stage: TrendStage            # ② 阶段 (NON_FINAL / FINAL)
    energy_score: float          # ③ 能量 (0-10)
    level: TrendLevel            # ④ 级别 (MAJOR / CURRENT / MINOR)

    @property
    def is_tradeable(self) -> bool:
        """是否可交易: 方向明确 + 非末期 + 能量足够 + 级别够大"""
        return (
            self.stage == TrendStage.NON_FINAL
            and self.energy_score >= 6.0
            and self.level != TrendLevel.MINOR
        )

    @property
    def position_size_multiplier(self) -> float:
        """仓位倍数: 能量越强、级别越大，仓位越大"""
        multiplier = 1.0
        if self.energy_score >= 8.0:
            multiplier *= 1.5
        if self.level == TrendLevel.MAJOR:
            multiplier *= 1.3
        return multiplier


class CTrendJudger:
    """趋势判断器 — 在趋势周期(1H)上运行"""

    def __init__(self, trend_tf: str = "1h", trade_tf: str = "15m"):
        self.trend_tf = trend_tf
        self.trade_tf = trade_tf

    def judge(self, trend_analyzer: CChanAnalyzer,
              trade_analyzer: CChanAnalyzer) -> CTrendJudgment:
        """执行四维判断"""
        direction = self._judge_direction(trend_analyzer)
        stage = self._judge_stage(trend_analyzer)
        energy = CTrendEnergyScorer().score(trend_analyzer)
        level = self._judge_level(trend_analyzer)
        return CTrendJudgment(direction, stage, energy, level)
```

### 5.5 与缠论引擎的整合

趋势读图框架**消费**缠论引擎的输出，不修改缠论引擎本身：

| 趋势判断维度 | 使用的缠论输出        | 辅助指标        |
| ------ | -------------- | ----------- |
| ① 方向   | 中枢方向、走势类型      | EMA20/EMA60 |
| ② 阶段   | 背驰信号、走势完成度     | 价格行为(关键位突破) |
| ③ 能量   | 笔长度、重叠度        | 成交量、MACD柱状图 |
| ④ 级别   | 中枢大小(价格幅度+K线数) | MACD回踩0轴深度  |

交易信号生成流程：

```
1H缠论分析 → 四维趋势判断 → 确定方向和可交易性
                ↓
15m缠论分析 → 寻找具体买卖点入场
                ↓
综合信号 → 风控检查 → 下单
```

***

## 6. AI 辅助评分模块 (ai/)

### 6.1 设计理念 — AI 是顾问，不是老板

> ⚠️ **核心原则: 规则策略做主决策，AI只做辅助评分。先证明不用AI也能赚钱。**

**为什么不把AI当决策者**:

1. **LLM输出不稳定** — 同一输入可能不同输出，temperature=0.3 也不够
2. **不可回测** — 回测用规则逻辑，实盘用LLM，两套系统结果必然不一致
3. **不可解释** — 出错无法定位（缠论错？AI错？Prompt错？）
4. **延迟** — LLM调用200-2000ms，对交易信号时效性有影响

**正确用法**: AI 做信号增强评分，不参与核心决策。

```
❌ 错误: 缠论信号 → LLM决策 → 下单
❌ 次优: 缠论信号 → 规则策略 → AI评分 → 风控 → 下单  (AI被喂垃圾信号浪费钱)
✅ 最优: 缠论信号 → Market Regime过滤 → Risk预检 → AI评分 → 下单
```

**决策管线 (按顺序过滤，逐层收紧)**:

```python
# 第1层: 缠论信号产生
signal = chan_strategy.get_signal()
if not signal:
    return  # 无信号，直接返回

# 第2层: 市场状态过滤 (最便宜，先过滤垃圾)
regime = regime_detector.detect(klines, chan_result, atr)
if not regime_detector.should_trade(regime, signal.bsp_type):
    return  # 震荡市不做趋势信号，高波动不交易

# 第3层: 流动性检查 (便宜，过滤低流动性时段)
can_trade, reason = liquidity_filter.check(orderbook, volume_24h, price)
if not can_trade:
    return

# 第4层: 信号冷却/去重 (便宜，防止高频打脸)
if not signal_cooldown.can_trade(signal, current_bar):
    return

# 第5层: 风控预检 (中等成本，先算仓位和止损)
stop_price = stop_loss_mgr.calculate_stop(signal, chan_result, atr)
position_size = position_by_risk.calculate(balance, signal.price, stop_price)
if not risk_manager.allow_trade(position_size, signal):
    return

# 第6层: AI否决 (最慢200-2000ms，放最后 — 只对通过所有规则过滤的信号)
vetoed, reason = ai_veto.should_veto(signal, chan_result, market_data)
if vetoed:
    return  # AI否决 — 宁可错过，不可错做

# 第7层: 执行
size = position_size * trend_judgment.position_size_multiplier
execute_order(signal, size, stop_price)
```

> **为什么这个顺序**: Market Regime + 流动性 + 冷却都是O(1)操作，先过滤掉80%的垃圾信号。
> AI否决放在最后，只对通过所有规则过滤的高质量信号调用，减少不必要的延迟。
> AI的角色是"否决器"不是"评分器" — 只否决明显有问题的信号，默认允许交易。

### 6.2 大模型接入方案

**支持的模型** (通过 OpenAI 兼容接口统一接入):

| 模型       | API                                                 | 说明            |
| -------- | --------------------------------------------------- | ------------- |
| GLM-4    | <https://open.bigmodel.cn/api/paas/v4>              | 智谱AI，中文理解强    |
| GPT-4o   | <https://api.openai.com/v1>                         | OpenAI，综合能力最强 |
| Qwen-Max | <https://dashscope.aliyuncs.com/compatible-mode/v1> | 阿里通义，性价比高     |

**统一接口**: 所有模型通过 OpenAI SDK 接入，切换模型只需改 endpoint + api\_key。

### 6.3 AI 的应用场景

#### 场景一: 信号评分 (必做) — 辅助增强

**流程**:

```
缠论信号 + 趋势判断 + 技术指标
    → 组装 Prompt
    → 发送给大模型
    → 大模型返回: { score: 0.85, reason: "..." }
    → score > 阈值才允许执行（增强条件，非必要条件）
```

**规则策略仍然可以独立运行**: AI不可用时，纯规则策略照常交易。

**Prompt 模板**:

```
你是一个专业的加密货币交易分析师，精通缠论。
根据以下分析结果，对这个交易信号进行评分(0-1分)。

## 当前市场状态
- 品种: BTC/USDT，当前价格: {price}
- 1H趋势: {direction}，阶段: {stage}，能量: {energy}/10，级别: {level}

## 缠论分析结果 (15m)
- 走势类型: {trend_type}
- 最后中枢: ZD={zd} / ZG={zg}
- 信号: {bsp_type} @ {signal_price}
- 背驰强度: {divergence_ratio}
- MACD: {macd_status}
- 成交量变化: {volume_change}%
- RSI(14): {rsi}

请返回JSON:
{
  "score": 0.0-1.0,
  "reason": "一句话理由"
}
```

#### 场景二: 每日市场总结 (可选) — 盘后分析

每天收盘后，大模型对当天所有缠论信号做复盘总结，存储到数据库。

#### 场景三: 异常检测 (推荐) — 防御性AI

> 比信号评分更稳定、更有价值。评分容易受主观影响，异常检测是"排雷"。

```python
class CAnomalyDetector:
    """AI异常检测 — 识别"不应该交易"的信号"""

    def detect(self, signal: CBSPoint, chan_result: CChanResult,
               market_data: dict) -> CAnomalyResult:
        """检测信号是否存在异常

        检测内容:
        - 结构异常: 缠论结构与当前价格行为不一致
        - 波动率异常: ATR突然飙升 (可能重大新闻)
        - 成交量异常: 缩量/放量与信号方向矛盾
        - 时间异常: 不在常规有效交易时段

        比评分更稳定: 只需回答"是否异常"而不是"几分"
        """
        ...

    def should_skip(self, anomaly: CAnomalyResult) -> bool:
        """异常程度是否应跳过此信号

        高异常 → 跳过 (保守)
        低异常 → 正常执行
        """
        return anomaly.anomaly_score > 0.8
```

#### 场景四: 策略优化建议 (V2) — 结合统计模块

结合 `CStrategyOptimizer` 的统计结果，AI 自动生成可操作的优化建议:

```
统计发现: 能量<5时的二买(2b)胜率只有25%
AI建议: "建议将二买的能量阈值从6.0提高到7.0，或附加成交量放大条件"
```

### 6.4 AI 模块目录结构

```
ai/
├── __init__.py
├── client.py                  # CLLMClient: 统一大模型接口 (OpenAI SDK)
├── prompt_builder.py          # CPromptBuilder: 组装信号评分Prompt
├── signal_scorer.py           # CSignalScorer: 信号评分器 (辅助)
├── market_summary.py          # CMarketSummary: 每日总结
└── schemas.py                 # 返回JSON Schema定义
```

### 6.5 核心类设计

```python
class CSignalScorer:
    """信号评分器 — AI只做打分，不做决策"""

    def __init__(self, llm_client: CLLMClient, threshold: float = 0.7):
        self.llm = llm_client
        self.threshold = threshold

    def score(self, signal: CBSPoint, chan_result: CChanResult,
              trend_judgment: CTrendJudgment, tech_data: dict) -> float:
        """返回信号评分 0-1。出错返回 0.5 (中性分)"""
        try:
            prompt = self.prompt_builder.build_score_prompt(
                signal, chan_result, trend_judgment, tech_data
            )
            response = self.llm.chat(SYSTEM_PROMPT, prompt)
            result = json.loads(response)
            return result["score"]
        except Exception:
            # LLM调用失败不影响交易，返回中性分
            return 0.5

    def is_enhanced(self, score: float) -> bool:
        """评分是否达到增强阈值"""
        return score >= self.threshold
```

### 6.6 AI 与系统交互

```
┌──────────────┐     ┌───────────────┐
│  chan_engine  │     │  rule-based   │
│  (缠论分析)   │────▶│  strategy     │────▶ 主决策 ✅
└──────────────┘     └───────────────┘
                             │
┌──────────────┐             ▼
│  tech_       │     ┌───────────────┐
│  indicators  │────▶│  AI Scorer    │────▶ 辅助评分 (增强信心)
│  (技术指标)   │     │  (GLM/...)    │      AI挂了不影响交易
└──────────────┘     └───────┬───────┘
                             │ score > 0.7
                             ▼
                     ┌───────────────┐
                     │  Risk Manager │────▶ 风控过滤 → 下单
                     └───────────────┘
```

### 6.7 配置

```env
# 大模型配置 (选一个，可选 — AI不可用时系统照常运行)
LLM_MODEL=glm-4
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4
LLM_TEMPERATURE=0.3
LLM_SCORE_THRESHOLD=0.7
```

***

## 7. 交易基础设施 (trading infrastructure)

> ⚠️ 这是最重要的一章。信号系统决定"什么时候交易"，这些模块决定"能不能赚钱"。
> 回测能赚钱 ≠ 实盘能赚钱。关键在成本建模、仓位管理、市场过滤。

### 7.1 交易成本模型 (backtest/cost\_model.py)

> ⚠️ **回测赚钱 → 实盘稳定亏，90%是因为成本模型太乐观。**
> 固定滑点2bps在正常市场OK，但波动时滑点暴涨到50+bps，直接杀死策略。

**为什么致命**: 币圈一次完整交易(开+平)成本约 0.08%-0.1%。如果策略平均收益只有0.2%，真实收益直接腰斩50%。加真实滑点可能直接从盈利→亏损。

```python
@dataclass
class CDynamicSlippage:
    """动态滑点模型 — 基于波动率和订单规模"""

    base_bps: float = 2.0            # 基础滑点 (正常市场)
    volatility_multiplier: float = 1.5  # ATR%放大系数
    size_impact_coeff: float = 0.1    # 订单规模冲击系数

    def calculate_bps(self, atr_pct: float,
                      order_volume: float,
                      avg_volume: float) -> float:
        """动态计算滑点基点

        公式: slippage = base + k * ATR% + impact * (order_vol / avg_vol)

        场景示例:
          正常: ATR%=2%, 订单占比=0.1%  → 2 + 3 + 0.02 ≈ 5 bps
          波动: ATR%=8%, 订单占比=0.5%  → 2 + 12 + 0.05 ≈ 14 bps
          极端: ATR%=15%, 订单占比=1%   → 2 + 22.5 + 0.1 ≈ 25 bps
        """
        vol_component = self.volatility_multiplier * atr_pct * 100
        size_component = self.size_impact_coeff * (order_volume / max(avg_volume, 1))
        return self.base_bps + vol_component + size_component


@dataclass
class CTradeCost:
    """交易成本模型 — 手续费 + 动态滑点 + Funding Rate"""
    maker_fee: float = 0.0002    # 0.02% maker (挂单)
    taker_fee: float = 0.0004    # 0.04% taker (吃单)
    slippage: CDynamicSlippage = field(default_factory=CDynamicSlippage)

    def calculate(self, price: float, quantity: float,
                  order_type: str = "market",
                  atr_pct: float = 0.02,
                  order_volume: float = 0,
                  avg_volume: float = 1) -> float:
        """计算单边交易成本 (手续费 + 动态滑点)"""
        fee_rate = self.taker_fee if order_type == "market" else self.maker_fee
        fee = price * quantity * fee_rate
        slip_bps = self.slippage.calculate_bps(atr_pct, order_volume, avg_volume)
        slip = price * quantity * (slip_bps / 10000)
        return fee + slip

    def round_trip_cost(self, price: float, quantity: float,
                        atr_pct: float = 0.02) -> float:
        """完整交易(开+平)的总成本"""
        return (self.calculate(price, quantity, atr_pct=atr_pct) * 2)

    def funding_rate_cost(self, position_value: float,
                          funding_rate: float = 0.0001,
                          holding_hours: float = 8.0) -> float:
        """Funding Rate 成本 (永续合约)

        每8小时结算一次，默认 0.01%
        持仓24小时 = 3次funding ≈ 0.03%/天 ≈ 0.9%/月
        对低频缠论策略(持仓几十根K线)是重大成本
        """
        periods = holding_hours / 8.0
        return position_value * funding_rate * periods


class CSimulatedBroker:
    """回测模拟撮合 — 必须包含真实成本"""

    def __init__(self, cost_model: CTradeCost = None):
        self.cost_model = cost_model or CTradeCost()

    def execute(self, signal: CSignal, portfolio: CPortfolio) -> CTradeResult:
        # 滑点模拟: 市价单在下一根K线open价 + 随机滑点
        effective_price = signal.price * (1 + self.cost_model.slippage_bps / 10000)

        # 手续费
        fee = self.cost_model.calculate(effective_price, signal.quantity, signal.order_type)

        # 真实盈亏 = 价格差 - 成本
        gross_pnl = (signal.exit_price - effective_price) * signal.quantity
        net_pnl = gross_pnl - fee

        return CTradeResult(
            entry_price=effective_price,
            exit_price=signal.exit_price,
            quantity=signal.quantity,
            fee=fee,
            gross_pnl=gross_pnl,
            net_pnl=net_pnl,
        )
```

### 7.2 风险驱动仓位系统 (risk/position\_by\_risk.py)

> **核心原则: 先定风险，再反推仓位。不是"信号决定仓位"，是"止损距离决定仓位"。**

缠论是"低胜率 + 高盈亏比"系统，不用风险模型，连续3次止损账户直接爆一截。

```python
class CPositionByRisk:
    """风险驱动仓位计算器"""

    def __init__(self, risk_per_trade: float = 0.01,   # 每笔风险1%
                 max_position_pct: float = 0.10,         # 单笔最大10%仓位
                 max_total_exposure: float = 0.30):      # 总暴露最大30%
        self.risk_per_trade = risk_per_trade
        self.max_position_pct = max_position_pct
        self.max_total_exposure = max_total_exposure

    def calculate(self, account_balance: float,
                  entry_price: float,
                  stop_loss_price: float) -> float:
        """根据止损距离计算仓位大小

        公式: position_size = (account × risk%) / |entry - stop|
        """
        stop_distance = abs(entry_price - stop_loss_price)

        if stop_distance == 0:
            return 0.0

        # 风险金额
        risk_amount = account_balance * self.risk_per_trade

        # 仓位大小 = 风险金额 / 止损距离
        position_size = risk_amount / stop_distance

        # 上限: 不超过账户的 max_position_pct
        max_size = account_balance * self.max_position_pct / entry_price
        position_size = min(position_size, max_size)

        return position_size

    def volatility_adjusted_size(self, account_balance: float,
                                 entry_price: float,
                                 atr: float) -> float:
        """波动率调整仓位 — ATR越大，仓位越小"""
        # 用 1.5× ATR 作为止损距离
        stop_distance = 1.5 * atr
        return self.calculate(account_balance, entry_price,
                              entry_price - stop_distance)
```

### 7.3 市场状态过滤 (strategy/market\_regime.py)

> 缠论在震荡市容易"假信号爆炸"，必须先判断市场状态再决定是否交易。

```python
from enum import Enum

class MarketRegime(Enum):
    TRENDING = "trending"          # 趋势市 → 顺趋势交易
    RANGING = "ranging"            # 震荡市 → 减少交易/只用三买三卖
    HIGH_VOLATILITY = "high_vol"   # 高波动 → 减仓/观望
    QUIET = "quiet"                # 低波动 → 可以建仓


class CMarketRegimeDetector:
    """市场状态检测器"""

    def detect(self, klines: list, chan_result: CChanResult,
               atr: float) -> MarketRegime:
        """
        判断当前市场状态:
        - 趋势市: 缠论走势类型=趋势, ATR适中, 中枢方向明确
        - 震荡市: 缠论走势类型=盘整, K线重叠度高
        - 高波动: ATR > 历史75分位
        - 低波动: ATR < 历史25分位
        """
        ...

    def should_trade(self, regime: MarketRegime,
                     signal_type: BSPointType) -> bool:
        """当前市场状态是否适合交易此信号"""
        if regime == MarketRegime.TRENDING:
            return True                          # 趋势市所有信号都可以
        elif regime == MarketRegime.RANGING:
            return signal_type in ("3b", "3s")   # 震荡市只做三买三卖
        elif regime == MarketRegime.HIGH_VOLATILITY:
            return False                         # 高波动不交易
        else:
            return True                          # 低波动可以
```

### 7.4 信号冷却与去重 (strategy/signal\_filter.py)

> 防止连续进场同一趋势、高频打脸。

```python
class CSignalCooldown:
    """信号冷却器"""

    def __init__(self, min_interval_bars: int = 6,   # 最少间隔6根K线
                 max_same_dir_per_day: int = 3):      # 每天同方向最多3次
        self.min_interval_bars = min_interval_bars
        self.max_same_dir_per_day = max_same_dir_per_day
        self._last_signal_bar = 0
        self._daily_count = {"buy": 0, "sell": 0}
        self._current_date = None

    def can_trade(self, signal: CSignal, current_bar: int) -> bool:
        """检查是否在冷却期内"""
        # K线间隔检查
        if current_bar - self._last_signal_bar < self.min_interval_bars:
            return False
        # 日内次数检查
        if self._daily_count.get(signal.side, 0) >= self.max_same_dir_per_day:
            return False
        return True
```

### 7.5 Monte Carlo 风险模拟 (risk/monte\_carlo.py)

> 不算"最坏情况"，你永远不知道会不会爆仓。

```python
class CMonteCarloSimulator:
    """Monte Carlo 模拟 — 回测后必跑"""

    def simulate(self, trades: list[CTradeResult],
                 n_simulations: int = 10000,
                 account: float = 10000.0) -> CMonteCarloResult:
        """随机重排交易序列，模拟10000条路径

        输出:
        - 最大回撤分布 (5%/25%/50%/75%/95%分位)
        - 爆仓概率 (账户归零)
        - 连续亏损分布
        - 最终净值分布
        """
        ...

    def risk_of_ruin(self, win_rate: float,
                     avg_win: float, avg_loss: float) -> float:
        """破产概率公式"""
        w = win_rate
        r = avg_win / avg_loss  # 盈亏比
        if w * r > (1 - w):
            return ((1 - w * r) / (w * r)) ** account_units
        else:
            return 1.0  # 必然破产
```

### 7.6 止损绑定规则 (risk/stop\_loss.py)

> **每一笔交易必须有止损，入场时确定。没有止损的交易 = 自杀。**

```python
class CStopLossManager:
    """止损管理器 — 入场时绑定，不可撤销"""

    def calculate_stop(self, signal: CSignal,
                       chan_result: CChanResult,
                       atr: float) -> float:
        """计算止损位"""
        if signal.bsp_type == "1b":
            # 一买: 止损在一买低点下方 1×ATR
            return signal.price - atr
        elif signal.bsp_type == "2b":
            # 二买: 止损在二买低点 (就是一买低点)
            return signal.first_buy_low
        elif signal.bsp_type == "3b":
            # 三买: 止损在中枢上边界 ZG
            return chan_result.last_pivot.zg
        # 卖点镜像...

    def trailing_stop(self, entry: float, current: float,
                      stop: float, atr: float) -> float:
        """追踪止损 — 盈利后跟随上移"""
        new_stop = current - 2.0 * atr
        return max(stop, new_stop)  # 只上移不下移
```

### 7.7 品种相关性风控 (risk/correlation.py)

> BTC和ETH相关性极高(>0.8)，同方向持仓等于加倍风险，必须控制。

```python
class CCorrelationRisk:
    """品种相关性风控"""

    def __init__(self, max_same_dir_exposure: float = 0.50):
        # 同方向持仓不超过总暴露的50%
        self.max_same_dir_exposure = max_same_dir_exposure

    def check(self, positions: dict[str, CPosition],
              new_signal: CSignal) -> bool:
        """检查新信号是否会超出相关性限制"""
        same_dir_exposure = sum(
            p.notional for p in positions.values()
            if p.side == new_signal.side
        )
        total_exposure = sum(p.notional for p in positions.values())
        if total_exposure == 0:
            return True
        ratio = same_dir_exposure / total_exposure
        return ratio < self.max_same_dir_exposure
```

### 7.8 数据质量校验 (data/quality.py)

> 脏数据(缺失K线、异常价格)会导致缠论引擎输出完全错误的结果，必须在入引擎前拦截。

```python
class CDataQualityChecker:
    """数据质量校验 — 缠论引擎前置过滤器"""

    def validate_kline(self, kline: CKLineUnit,
                       prev_kline: CKLineUnit | None = None) -> bool:
        """校验单根K线:
        - high >= low >= 0
        - high >= open, close >= low
        - volume >= 0
        - 时间戳单调递增
        - 价格无异常跳变 (> 20% 单根K线)
        """
        if kline.high < kline.low or kline.low < 0:
            return False
        if kline.volume < 0:
            return False
        if prev_kline and kline.timestamp <= prev_kline.timestamp:
            return False
        # 异常跳变检测
        if prev_kline:
            max_move = prev_kline.close * 0.20  # 单根20%阈值
            if abs(kline.close - prev_kline.close) > max_move:
                return False
        return True

    def check_gap(self, klines: list[CKLineUnit],
                  timeframe: str) -> list[int]:
        """检测K线时间缺口，返回缺口位置的索引列表"""
        ...
```

### 7.9 信号执行延迟模型 (backtest/execution\_delay.py)

> ⚠️ **回测默认"信号出现→下一根K线开盘成交"是严重高估收益的。**
> 实际链路: K线收盘 → 缠论计算 → AI评分(LLM 200-2000ms) → 风控检查 → 下单 → 成交。
> 对15m周期，延迟足以改变入场价格结构。

```python
@dataclass
class CExecutionDelay:
    """执行延迟模型 — 回测必须模拟真实延迟"""

    # 延迟组件 (秒)
    compute_delay: float = 0.1      # 缠论计算
    ai_delay: float = 1.0           # LLM评分 (平均1秒, 不可用时0)
    network_delay: float = 0.1      # 网络传输
    exchange_delay: float = 0.05    # 交易所处理

    @property
    def total_delay_ms(self) -> float:
        """总延迟(毫秒)"""
        return (self.compute_delay + self.ai_delay +
                self.network_delay + self.exchange_delay) * 1000

    def simulate_entry(self, signal_bar_close: float,
                       next_bar_open: float,
                       next_bar_high: float,
                       next_bar_low: float,
                       timeframe_minutes: int = 15) -> float:
        """模拟延迟后的入场价

        回测入场逻辑:
        1. 信号在K线收盘时产生
        2. 计算延迟 + AI延迟 + 网络延迟
        3. 如果延迟 < K线周期: 在下一根K线内某价位成交
        4. 如果延迟 > K线周期: 再延迟一根K线
        5. 成交价 = next_bar_open + 动态滑点 (不利方向)
        """
        # 简化模型: 使用下一根K线open + 不利方向滑点
        # 更精确版本可用 VWAP 或 K线内时间比例估算
        if signal_bar_close <= next_bar_open:
            # 做多: 买在高处
            return next_bar_open  # + dynamic_slippage
        else:
            # 做空: 卖在低处
            return next_bar_open  # - dynamic_slippage
```

**回测 vs 实盘对比表**:

| 环节      | 回测(理想)  | 回测(真实)                   | 实盘                       |
| ------- | ------- | ------------------------ | ------------------------ |
| K线确认    | 即时      | 下一根open                  | 下一根open                  |
| 缠论计算    | 0ms     | 100ms                    | 100ms                    |
| AI评分    | 跳过      | 0ms                      | 1000ms                   |
| 下单成交    | 0ms     | 0ms                      | 200ms                    |
| **入场价** | **信号价** | **next open + slippage** | **next open + slippage** |

### 7.10 流动性过滤 (trading/liquidity\_filter.py)

> 某些时段(亚洲凌晨)深度差、滑点暴涨、信号变垃圾。必须在下单前检查流动性。

```python
class CLiquidityFilter:
    """流动性过滤器 — 交易前置检查"""

    def __init__(self,
                 min_volume_24h: float = 1_000_000,    # 24h最低成交额(USDT)
                 min_orderbook_depth: float = 500_000,  # 订单簿深度(USDT)
                 max_spread_bps: float = 5.0):          # 最大买卖价差(bps)
        self.min_volume_24h = min_volume_24h
        self.min_orderbook_depth = min_orderbook_depth
        self.max_spread_bps = max_spread_bps

    def check(self, orderbook: dict, volume_24h: float,
              current_price: float) -> tuple[bool, str]:
        """检查当前流动性是否足够交易

        Returns:
            (can_trade, reason)
        """
        # 24h成交量检查
        if volume_24h < self.min_volume_24h:
            return False, f"24h成交量不足: {volume_24h} < {self.min_volume_24h}"

        # 订单簿深度检查 (距当前价0.5%范围内的挂单量)
        bid_depth = sum(b[1] for b in orderbook['bids']
                        if b[0] >= current_price * 0.995)
        ask_depth = sum(a[1] for a in orderbook['asks']
                        if a[0] <= current_price * 1.005)
        min_depth = min(bid_depth * current_price, ask_depth * current_price)

        if min_depth < self.min_orderbook_depth:
            return False, f"订单簿深度不足: {min_depth} < {self.min_orderbook_depth}"

        # 买卖价差检查
        best_bid = orderbook['bids'][0][0]
        best_ask = orderbook['asks'][0][0]
        spread_bps = (best_ask - best_bid) / current_price * 10000

        if spread_bps > self.max_spread_bps:
            return False, f"价差过大: {spread_bps:.1f}bps > {self.max_spread_bps}bps"

        return True, "OK"

    def volume_at_time(self, symbol: str, hour_utc: int,
                       historical_volumes: dict) -> bool:
        """按时间段过滤 — 低流动性时段不交易

        BTC/USDT 典型时段特征:
        - 00-08 UTC (亚洲): 成交量中等
        - 08-14 UTC (欧洲开盘): 成交量上升
        - 14-22 UTC (欧美重叠): 成交量最大，流动性最好
        - 22-00 UTC (美盘尾): 成交量下降
        """
        avg_vol = historical_volumes.get(f"{symbol}:{hour_utc}", 0)
        return avg_vol >= self.min_volume_24h / 24 * 0.5  # 至少平均值的50%
```

### 7.11 未来函数验证机制 (backtest/lookahead\_guard.py)

> ⚠️ **缠论最大的回测陷阱: 笔/线段/分型是"后验确认"的，回测用batch模式会产生未来函数。**
> 回测看起来完美，实盘完全不同 — 因为实盘的"pending"笔可能随时被推翻。

```python
class CLookaheadGuard:
    """未来函数守卫 — 验证回测不使用未来信息"""

    def verify_incremental_consistency(self,
                                       klines: list[CKLineUnit],
                                       analyzer_class: type) -> dict:
        """验证增量模式 vs 批量模式结果一致

        方法:
        1. 用 process_batch() 跑完整序列 → 得到 batch_results
        2. 逐根 process_kline() 跑同一序列 → 得到 incremental_results
        3. 在每个时间点，比较 incremental 看到的状态 vs batch 截止到该时间点的状态
        4. 如果不一致 = 存在未来函数

        Returns:
            {
                'is_clean': bool,
                'mismatches': [
                    {'bar_index': int, 'element': str,
                     'batch_value': ..., 'incremental_value': ...}
                ],
                'match_rate': float  # 0-1, 必须 100%
            }
        """
        # 批量模式
        batch_analyzer = analyzer_class()
        batch_analyzer.process_batch(klines)

        # 增量模式 — 逐根处理，每步记录状态
        mismatches = []
        incremental_analyzer = analyzer_class()

        for i, kline in enumerate(klines):
            incremental_analyzer.process_new_kline(kline)

            # 比较当前步骤 incremental 能看到的状态
            # vs batch 分析中截止到第i根的状态
            self._compare_states(
                batch_analyzer.state_at(i),
                incremental_analyzer.current_state(),
                i, mismatches
            )

        return {
            'is_clean': len(mismatches) == 0,
            'mismatches': mismatches,
            'match_rate': 1.0 - len(mismatches) / max(len(klines), 1),
        }

    @staticmethod
    def _compare_states(batch_state, incr_state, bar_idx, mismatches):
        """比较两个状态是否一致"""
        # 比较: 已确认的笔/线段/中枢数量和值
        # 只比较 incremental 已确认的元素（pending 元素允许不同）
        ...
```

**强制规则**:

- 回测**必须**使用 `process_kline()` 逐根处理，禁止用 `process_batch()` 做策略回测
- `process_batch()` 只用于可视化验证（全量分析后叠加图表）
- 每次修改引擎代码后，必须跑 `CLookaheadGuard.verify()` 确认无未来函数
- CI 集成: 未来函数验证作为必须通过的测试

### 7.12 回测-实盘偏差模拟器 (backtest/bias\_simulator.py)

> ⚠️ **回答一个最值钱的问题: 这个策略上线后，大概率赚多少/亏多少?**
> 比任何策略优化都重要 — 如果偏差模拟说"大概率亏"，就不要上线。

```python
class CBiasSimulator:
    """回测-实盘偏差模拟器

    在回测结果基础上，叠加所有真实市场摩擦，
    模拟实盘最可能的收益范围。
    """

    def simulate(self, backtest_trades: list[CTradeResult],
                 config: dict) -> CBiasSimulationResult:
        """偏差模拟

        叠加的偏差源:
        1. 动态滑点 (替换回测中的固定滑点)
        2. Funding Rate (永续合约持仓成本)
        3. 执行延迟 (入场价偏移)
        4. 流动性过滤 (低流动性时段信号被跳过)
        5. 未来函数偏差 (batch vs incremental 的信号差异)

        输出:
        - 回测收益 vs 模拟实盘收益
        - 各偏差源的单独影响
        - 置信区间 (P25/P50/P75)
        - 是否建议上线 (P50 > 0 且 P25 > -5%)
        """
        adjusted_trades = []

        for trade in backtest_trades:
            pnl = trade.net_pnl

            # 1. 滑点修正
            real_slippage = CDynamicSlippage().calculate_bps(
                atr_pct=trade.atr_pct,
                order_volume=trade.volume,
                avg_volume=trade.avg_volume
            )
            slippage_delta = (real_slippage - trade.assumed_slippage_bps) / 10000
            pnl -= trade.entry_price * trade.quantity * slippage_delta

            # 2. Funding Rate
            funding = CTradeCost().funding_rate_cost(
                trade.entry_price * trade.quantity,
                funding_rate=config.get('avg_funding_rate', 0.0001),
                holding_hours=trade.holding_bars * trade.bar_minutes / 60
            )
            pnl -= funding

            # 3. 执行延迟 (入场价偏移)
            delay_impact = self._estimate_delay_impact(trade)
            pnl -= delay_impact

            # 4. 流动性跳过 (某些交易不会发生)
            if not self._would_execute(trade, config):
                continue  # 这笔交易在实盘不会发生

            adjusted_trades.append(CTradeResult(
                **trade.__dict__,
                net_pnl=pnl,
                bias_sources={
                    'slippage_delta': slippage_delta,
                    'funding': funding,
                    'delay_impact': delay_impact,
                }
            ))

        return CBiasSimulationResult(
            backtest_pnl=sum(t.net_pnl for t in backtest_trades),
            simulated_pnl=sum(t.net_pnl for t in adjusted_trades),
            trade_count_original=len(backtest_trades),
            trade_count_simulated=len(adjusted_trades),
            bias_by_source=self._aggregate_bias_sources(adjusted_trades),
            should_launch=self._evaluate_go_no_go(adjusted_trades),
        )

    def _evaluate_go_no_go(self, trades: list) -> dict:
        """Go/No-Go 决策"""
        if not trades:
            return {'decision': 'NO_GO', 'reason': '无有效交易'}

        total_pnl = sum(t.net_pnl for t in trades)
        win_rate = len([t for t in trades if t.net_pnl > 0]) / len(trades)

        return {
            'decision': 'GO' if total_pnl > 0 and win_rate > 0.4 else 'NO_GO',
            'simulated_return_pct': total_pnl / 10000 * 100,  # 假设1万本金
            'simulated_win_rate': win_rate,
            'pnl_after_all_friction': total_pnl,
        }
```

**偏差模拟输出示例**:

```
┌─────────────────────────────────────────────────┐
│         回测-实盘偏差模拟报告                       │
├─────────────────────────────────────────────────┤
│ 回测总收益:      +$2,340 (+23.4%)                │
│ 模拟实盘收益:    +$680  (+6.8%)                  │
│                                                  │
│ 偏差来源分解:                                     │
│   固定→动态滑点:  -$420 (最大杀手)                │
│   Funding Rate:  -$380 (持仓时间长)              │
│   执行延迟:      -$260 (15m入场偏移)             │
│   流动性跳过:    -$600 (3笔交易未执行)           │
│                                                  │
│ 决策: ⚠️ CONDITIONAL GO                          │
│   建议优化: 缩短持仓时间(降低funding)             │
│   建议优化: 调整信号时段(避开低流动性)            │
└─────────────────────────────────────────────────┘
```

### 7.13 信号真实性验证 — "防自嗨模块" (backtest/stats/reality\_check.py)

> ⚠️ **你现在最大的风险不是"策略不行"，而是"你以为策略行，但其实不行"。**
> 必须想办法证明策略是假的。如果证明不了是假的，那才可能是真的。

```python
class CSignalRealityCheck:
    """信号真实性验证器 — 防止回测幻觉

    核心逻辑: 你的信号真的比随机好吗？还是只是幸存者偏差？
    """

    def validate(self, signals: list[CBSPoint],
                 klines: list,
                 n_random_trials: int = 1000) -> CRealityCheckResult:
        """三重验证"""

        # 验证1: Forward Return 分布
        forward_returns = self._forward_return_distribution(signals, klines)
        # 信号出现后 1/3/5/10 根K线的收益分布
        # 如果信号有效: forward return 应该有显著的正(买)/负(卖)偏移

        # 验证2: 随机对照组
        random_baseline = self._random_baseline_test(
            signals, klines, n_random_trials
        )
        # 生成1000组随机信号(同频率、同方向分布)
        # 如果真实信号 ≈ 随机信号 → 策略无效，直接判死刑

        # 验证3: 特征打乱测试
        feature_shuffle = self._feature_shuffle_test(signals, klines)
        # 打乱缠论特征(笔长度/中枢位置等)，保留价格序列
        # 如果打乱后策略仍然"赚钱" → 策略靠的不是缠论结构

        return CRealityCheckResult(
            forward_returns=forward_returns,
            random_baseline=random_baseline,
            feature_shuffle=feature_shuffle,
            is_real=self._judge(
                forward_returns, random_baseline, feature_shuffle
            ),
        )

    def _forward_return_distribution(self, signals, klines) -> dict:
        """Forward Return 分布

        对每个信号，计算后续1/3/5/10根K线的收益:
        {
            '1b': { 1bar: {mean: 0.3%, median: 0.1%, win_rate: 52%},
                    3bar: {mean: 0.8%, median: 0.5%, win_rate: 56%},
                    5bar: {...},
                    10bar: {...} },
            '2b': {...},
            ...
        }

        判断标准:
        - 买点 forward return 均值 > 0 且 t-test p < 0.05
        - 卖点 forward return 均值 < 0 且 t-test p < 0.05
        """
        ...

    def _random_baseline_test(self, signals, klines,
                               n_trials) -> dict:
        """随机对照组

        方法:
        1. 统计真实信号的频率(每100根K线出现几次)和方向分布
        2. 生成 n_trials 组随机信号(同频率、同方向)
        3. 计算每组随机信号的"策略收益"
        4. 真实策略收益 vs 随机收益分布

        输出:
        {
            'strategy_return': 15.2%,
            'random_mean': 2.1%,
            'random_std': 4.5%,
            'p_value': 0.008,        # < 0.05 才算有效
            'percentile': 98.2%,     # 真实策略在随机分布中的分位
            'is_significant': True
        }

        如果 p_value > 0.05 → 你的策略 ≈ 随机，不赚钱
        """
        ...

    def _feature_shuffle_test(self, signals, klines) -> dict:
        """特征打乱测试

        保留价格序列不变，打乱缠论结构特征:
        - 打乱笔的起止位置
        - 打乱中枢的位置和大小
        - 保留信号的频率和方向

        如果打乱后策略仍然"赚钱":
        → 策略靠的不是缠论结构，是市场beta或其他因素
        """
        ...
```

**强制门槛 (通不过就不上线)**:

| 检查项                           | 门槛      | 不通过 =  |
| ----------------------------- | ------- | ------ |
| Forward return t-test p-value | < 0.05  | 策略无效   |
| 随机对照组 p-value                 | < 0.05  | 不比随机好  |
| 特征打乱对比                        | 真实 > 打乱 | 靠的不是结构 |
| 至少一类买点通过                      | 是       | 整体策略无效 |

### 7.14 严格实时模式 (chan\_engine/realtime\_mode.py)

> ⚠️ **回测是"上帝视角"，实盘是"盲人摸象"。**
> 缠论的笔/线段/分型是后验确认的，实盘看到的是"pending"状态，随时可能被推翻。

```python
class CRealtimeMode:
    """严格实时模式 — 回测模拟实盘视角

    回测时强制启用，确保不使用"未来才确认"的结构。
    """

    # 禁止使用的结构
    ALLOW_PENDING_STROKES: bool = False      # 禁止使用未确认的笔
    ALLOW_PENDING_SEGMENTS: bool = False     # 禁止使用未确认的线段
    ALLOW_UNCONFIRMED_PIVOTS: bool = False   # 禁止使用未确认的中枢
    REQUIRE_CONFIRMED_FRACTAL: bool = True   # 分型必须确认(右K线已收盘)

    def filter_for_realtime(self, chan_result: CChanResult) -> CChanResult:
        """过滤掉未确认的元素，只保留实盘可见的"""

        # 已确认 = 有后续K线验证的结构
        confirmed_strokes = [
            s for s in chan_result.strokes
            if s.is_confirmed
        ]

        confirmed_segments = [
            s for s in chan_result.segments
            if s.is_confirmed
        ]

        confirmed_pivots = [
            p for p in chan_result.pivots
            if p.is_confirmed  # 组成笔都已确认
        ]

        # 买卖点只能基于已确认结构
        confirmed_bsps = [
            b for b in chan_result.bsp_list
            if self._is_based_on_confirmed(b, confirmed_strokes,
                                            confirmed_segments,
                                            confirmed_pivots)
        ]

        return CChanResult(
            strokes=confirmed_strokes,
            segments=confirmed_segments,
            pivots=confirmed_pivots,
            bsp_list=confirmed_bsps,
        )
```

**强制规则**:

- 回测**默认**启用 `CRealtimeMode`，禁止使用"上帝视角"
- 可视化验证时可关闭(看完整结构)，但策略回测必须开启
- CI 测试: realtime mode on vs off 的收益差，如果差距 > 30% → 有未来函数嫌疑

### 7.15 AI 否决器 — Veto-First 模式 (ai/veto.py)

> AI 打分不稳定，但"这个信号有没有异常"的判断相对稳定。
> 把 AI 从"评分器"升级为"否决器" — 只否决明显有问题的信号。

```python
class CAIVeto:
    """AI否决器 — 只做"不交易"的决定，不做"交易"的决定

    设计理念:
    - 评分(0-1)容易波动 → 同一信号今天0.6明天0.8
    - 否决(异常/不异常)更稳定 → "这个信号有结构性矛盾"
    - 保守原则: 宁可错过，不可错做
    """

    def __init__(self, anomaly_detector: CAnomalyDetector,
                 scorer: CSignalScorer):
        self.anomaly_detector = anomaly_detector
        self.scorer = scorer

    def should_veto(self, signal: CBSPoint,
                    chan_result: CChanResult,
                    market_data: dict) -> tuple[bool, str]:
        """AI否决检查

        否决条件 (任一满足即否决):
        1. 异常检测: 结构异常 / 波动率异常 / 成交量异常
        2. 评分过低: AI评分 < 0.3 (强烈不建议)
        3. 矛盾信号: 1H趋势向上但15m出现卖点(周期冲突)

        Returns:
            (vetoed, reason)
            vetoed=True = 不交易
            vetoed=False = 允许交易
        """
        # 检查1: 异常检测
        anomaly = self.anomaly_detector.detect(signal, chan_result, market_data)
        if anomaly.anomaly_score > 0.8:
            return True, f"异常检测否决: {anomaly.reason}"

        # 检查2: 极低评分
        score = self.scorer.score(signal, chan_result,
                                   market_data.get('trend_judgment'),
                                   market_data.get('tech_data'))
        if score < 0.3:
            return True, f"AI低评分否决: {score:.2f}"

        # 检查3: 周期矛盾 (可选)
        if market_data.get('period_conflict'):
            return True, "多周期信号矛盾"

        return False, "通过"

    @property
    def veto_stats(self) -> dict:
        """否决统计 — 用于验证AI否决是否真的有用

        关键指标:
        - 总信号数 / 被否决数
        - 被否决信号的实际收益(如果没被否决会怎样)
        - 否决准确率(被否决的确实亏了的比例)

        如果否决准确率 < 60% → AI否决没用，应关闭
        """
        ...
```

**AI 否决 vs AI 评分 的区别**:

| <br /> | AI评分 (v0.4)  | AI否决 (v0.5)  |
| ------ | ------------ | ------------ |
| 决策     | "这个信号几分?"    | "这个信号有没有问题?" |
| 稳定性    | 不稳定(0.6→0.8) | 稳定(异常/不异常)   |
| 用途     | 增强条件         | 防御性否决        |
| 默认行为   | AI不可用=中性     | AI不可用=允许交易   |
| A/B验证  | 有评分 vs 无评分   | 有否决 vs 无否决   |

### 7.16 交易频率控制增强 (strategy/frequency\_controller.py)

> **币圈铁律: 交易越多 → 越接近亏损** (手续费+滑点+noise)。
> 只交易最稀缺的信号，少做=多赚。

```python
class CTradeFrequencyController:
    """交易频率控制器 — 少做=多赚"""

    def __init__(self,
                 max_daily: int = 3,       # 每天最多3笔
                 max_weekly: int = 10,     # 每周最多10笔
                 max_monthly: int = 30,    # 每月最多30笔
                 loss_slowdown_factor: float = 0.5):  # 连亏后降频50%
        self.max_daily = max_daily
        self.max_weekly = max_weekly
        self.max_monthly = max_monthly
        self.loss_slowdown_factor = loss_slowdown_factor

    def allow_trade(self, recent_trades: list[CTradeResult],
                    current_signal: CBSPoint) -> tuple[bool, str]:
        """检查是否允许交易"""

        # 日频控制
        today_trades = self._count_today(recent_trades)
        if today_trades >= self._current_daily_limit(recent_trades):
            return False, f"今日已达上限 ({today_trades})"

        # 周频控制
        week_trades = self._count_this_week(recent_trades)
        if week_trades >= self.max_weekly:
            return False, f"本周已达上限 ({week_trades})"

        # 连亏降频
        consecutive_losses = self._count_consecutive_losses(recent_trades)
        if consecutive_losses >= 3:
            # 连亏3次: 日上限降到1笔
            if today_trades >= 1:
                return False, f"连亏{consecutive_losses}次，降频中"

        return True, "OK"

    def _current_daily_limit(self, recent_trades: list) -> int:
        """动态日上限 — 连亏后降低"""
        losses = self._count_consecutive_losses(recent_trades)
        if losses >= 5:
            return 1   # 连亏5次: 每天最多1笔
        elif losses >= 3:
            return 2   # 连亏3次: 每天最多2笔
        return self.max_daily

    def signal_quality_gate(self, signal: CBSPoint,
                            trend_judgment: CTrendJudgment,
                            market_regime: MarketRegime) -> bool:
        """信号稀缺化 — 只交易 top 5% 信号

        信号必须同时满足:
        - 能量 >= 7 (高质量趋势)
        - 市场状态 = TRENDING (非震荡)
        - AI未否决
        - 信号类型在历史 top 3 (基于信号质量排名)

        结果: 交易次数↓ 胜率↑ Sharpe↑
        """
        quality_score = 0
        if trend_judgment.energy_score >= 7: quality_score += 1
        if market_regime == MarketRegime.TRENDING: quality_score += 1
        if signal.bsp_type in ('1b', '2b', '1s', '2s'): quality_score += 1

        return quality_score >= 2  # 至少满足2项才交易
```

### 8.1 数据源

| 数据源               | 用途     | 实现方式                       |
| ----------------- | ------ | -------------------------- |
| Binance REST      | 历史K线   | ccxt async `fetch_ohlcv()` |
| Binance WebSocket | 实时K线   | `websockets` 库直连           |
| OKX REST          | 备用历史数据 | ccxt async (同一接口)          |
| OKX WebSocket     | 备用实时数据 | `websockets` 库直连           |

### 8.2 PostgreSQL 数据库设计

**连接**: 使用 asyncpg 异步驱动

```sql
-- K线数据表
CREATE TABLE klines (
    id          BIGSERIAL PRIMARY KEY,
    symbol      VARCHAR(20) NOT NULL,      -- 'BTC/USDT', 'ETH/USDT'
    timeframe   VARCHAR(10) NOT NULL,       -- '1m', '5m', '1h', '4h', '1d'
    timestamp   BIGINT NOT NULL,            -- 开盘时间戳(毫秒)
    open        DOUBLE PRECISION NOT NULL,
    high        DOUBLE PRECISION NOT NULL,
    low         DOUBLE PRECISION NOT NULL,
    close       DOUBLE PRECISION NOT NULL,
    volume      DOUBLE PRECISION DEFAULT 0,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(symbol, timeframe, timestamp)
);

CREATE INDEX idx_klines_symbol_tf_ts ON klines(symbol, timeframe, timestamp);

-- 缠论分析结果表
CREATE TABLE chan_results (
    id          BIGSERIAL PRIMARY KEY,
    symbol      VARCHAR(20) NOT NULL,
    timeframe   VARCHAR(10) NOT NULL,
    timestamp   BIGINT NOT NULL,            -- 触发分析的K线时间戳
    element_type VARCHAR(20) NOT NULL,       -- 'fractal', 'stroke', 'segment', 'pivot', 'bsp'
    direction   VARCHAR(10),                 -- 'up', 'down'
    price       DOUBLE PRECISION,
    extra_data  JSONB,                       -- 中枢的ZD/ZG/GG/DD, BSP类型等
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_chan_symbol_tf_ts ON chan_results(symbol, timeframe, timestamp);

-- 交易记录表
CREATE TABLE trades (
    id              BIGSERIAL PRIMARY KEY,
    symbol          VARCHAR(20) NOT NULL,
    side            VARCHAR(10) NOT NULL,    -- 'buy', 'sell'
    order_type      VARCHAR(10) NOT NULL,    -- 'market', 'limit'
    price           DOUBLE PRECISION NOT NULL,
    quantity        DOUBLE PRECISION NOT NULL,
    quote_qty       DOUBLE PRECISION NOT NULL,
    fee             DOUBLE PRECISION DEFAULT 0,
    fee_currency    VARCHAR(10),
    exchange_order_id VARCHAR(50),
    exchange        VARCHAR(20) NOT NULL,    -- 'binance', 'okx'
    signal_type     VARCHAR(10),             -- '1b', '2b', '3b', '1s', '2s', '3s'
    strategy        VARCHAR(50),
    stop_loss_price DOUBLE PRECISION,        -- 止损价 (入场时绑定，不可为空)
    take_profit_price DOUBLE PRECISION,      -- 止盈价 (入场时绑定)
    funding_fee     DOUBLE PRECISION DEFAULT 0,  -- 持仓期间累计Funding Rate成本
    slippage_bps    DOUBLE PRECISION DEFAULT 0,  -- 实际滑点(基点，回测时记录)
    pnl             DOUBLE PRECISION,        -- 平仓时记录盈亏
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- 回测结果表
CREATE TABLE backtest_results (
    id              BIGSERIAL PRIMARY KEY,
    strategy_name   VARCHAR(50) NOT NULL,
    symbol          VARCHAR(20) NOT NULL,
    timeframe       VARCHAR(10) NOT NULL,
    start_date      DATE NOT NULL,
    end_date        DATE NOT NULL,
    initial_capital DOUBLE PRECISION NOT NULL,
    final_capital   DOUBLE PRECISION NOT NULL,
    total_return    DOUBLE PRECISION NOT NULL,
    sharpe_ratio    DOUBLE PRECISION,
    max_drawdown    DOUBLE PRECISION,
    win_rate        DOUBLE PRECISION,
    total_trades    INT,
    config          JSONB,                   -- 策略配置快照
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- AI决策记录表 (审计用)
CREATE TABLE ai_decisions (
    id              BIGSERIAL PRIMARY KEY,
    symbol          VARCHAR(20) NOT NULL,
    timeframe       VARCHAR(10) NOT NULL,
    timestamp       BIGINT NOT NULL,            -- K线时间戳
    decision_type   VARCHAR(20) NOT NULL,        -- 'signal' / 'trend' / 'summary'
    prompt          TEXT,                        -- 发送给大模型的Prompt
    response        JSONB NOT NULL,              -- 大模型返回的JSON
    action          VARCHAR(10),                 -- 'buy' / 'sell' / 'skip'
    confidence      DOUBLE PRECISION,
    llm_model       VARCHAR(30) NOT NULL,        -- 'glm-4' / 'gpt-4o' / 'qwen-max'
    latency_ms      INT,                         -- 响应时间(毫秒)
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_ai_decisions_sym_tf_ts ON ai_decisions(symbol, timeframe, timestamp);
```

### 8.3 数据流

```
[拉取历史数据]
Binance/OKX REST API → ccxt async → PostgreSQL (klines表)

[实时数据流]
Binance/OKX WebSocket → 解析K线 → PostgreSQL (klines表)
                                    ↓
                               CChanAnalyzer.process_kline()
                                    ↓
                               PostgreSQL (chan_results表)

[回测数据]
PostgreSQL (klines表) → CChanAnalyzer.process_batch() → 策略信号 → 模拟撮合
```

***

## 9. 项目目录结构

```
ai-trade/
├── docs/
│   └── design.md                  # 本设计文档
│
├── pyproject.toml                 # 依赖管理
├── .env.example                   # 环境变量模板
├── .gitignore
│
├── config/
│   ├── settings.py                # pydantic BaseSettings (DB/Exchange配置)
│   └── strategies/
│       └── default_chan.yaml      # 缠论策略默认参数 (见下方YAML示例)
│
├── chan_engine/                    # 缠论核心引擎 (纯同步, 无IO)
│   ├── enums.py                   # 枚举定义
│   ├── types.py                   # 数据类型
│   ├── kline/                     # K线包含处理
│   │   ├── raw_kline.py           # CKLineUnit
│   │   ├── merged_kline.py        # CMergedKLine
│   │   ├── inclusion.py           # 包含检测+合并纯函数
│   │   └── kline_manager.py       # CKLineManager
│   ├── fractal/                   # 分型识别
│   │   ├── fractal.py             # CFractal
│   │   └── fractal_detector.py    # CFractalDetector
│   ├── stroke/                    # 笔检测
│   │   ├── stroke.py              # CStroke
│   │   ├── stroke_config.py       # CStrokeConfig
│   │   └── stroke_list.py         # CStrokeList
│   ├── segment/                   # 线段划分
│   │   ├── segment.py             # CSegment
│   │   ├── characteristic_sequence.py
│   │   ├── segment_list.py        # CSegmentList
│   │   └── algorithms/
│   │       ├── chan_algorithm.py
│   │       └── break_algorithm.py
│   ├── pivot/                     # 中枢构建
│   │   ├── pivot.py               # CPivot (ZD/ZG/GG/DD)
│   │   ├── pivot_list.py          # CPivotList
│   │   └── pivot_config.py        # CPivotConfig
│   ├── trend/                     # 走势分类
│   │   ├── trend_type.py          # CTrend
│   │   └── trend_classifier.py    # CTrendClassifier
│   ├── divergence/                # 背驰检测
│   │   ├── macd.py                # MACD计算
│   │   ├── divergence.py          # CDivergence
│   │   └── divergence_detector.py
│   ├── bsp/                       # 买卖点
│   │   ├── bs_point.py            # CBSPoint
│   │   ├── bs_point_list.py       # CBSPointList
│   │   └── detectors/
│   │       ├── first_buy.py
│   │       ├── second_buy.py
│   │       ├── third_buy.py
│   │       ├── first_sell.py
│   │       ├── second_sell.py
│   │       └── third_sell.py
│   ├── analyzer.py                # CChanAnalyzer (流水线编排)
│   ├── realtime_mode.py           # CRealtimeMode: 严格实时模式(禁用未确认结构)
│   └── multi_level.py             # CMultiLevelAnalyzer (区间套)
│
├── data/                           # 数据层
│   ├── db.py                      # PostgreSQL连接池 (asyncpg)
│   ├── models.py                  # 数据模型
│   ├── fetcher.py                 # CHistoryFetcher (ccxt异步拉取)
│   ├── cache.py                   # CDataCache (PostgreSQL CRUD)
│   ├── streaming.py               # CWebSocketStreamer (实时数据)
│   ├── repository.py              # CDataRepository (统一访问)
│   ├── quality.py                 # CDataQualityChecker: 数据质量校验
│   └── migrations/
│       └── 001_init.sql           # 建表脚本
│
├── indicators/                     # 技术指标 (辅助)
│   ├── macd.py                    # MACD计算
│   ├── rsi.py                     # RSI计算
│   ├── bollinger.py               # 布林带
│   ├── ma.py                      # EMA/SMA
│   └── atr.py                     # ATR (波动率)
│
├── strategy/                       # 策略层
│   ├── base.py                    # CStrategy抽象基类
│   ├── signal.py                  # CSignal
│   ├── trend_judgment.py          # CTrendJudgment: 四维趋势判断模型
│   ├── trend_energy_scorer.py     # CTrendEnergyScorer: 趋势能量评分
│   ├── trend_stage_detector.py    # CTrendStageDetector: 趋势阶段判断
│   ├── trend_level_detector.py    # CTrendLevelDetector: 趋势级别判断
│   ├── decision_engine.py         # CDecisionEngine: 综合决策引擎
│   ├── chan_strategy.py           # 缠论BSP策略 (整合趋势判断)
│   ├── interval_nesting.py        # 区间套多周期策略 (1H+15m)
│   ├── market_regime.py           # CMarketRegimeDetector: 市场状态过滤
│   ├── signal_filter.py           # CSignalCooldown: 信号冷却/去重
│   └── frequency_controller.py   # CTradeFrequencyController: 交易频率控制+信号稀缺化
│
├── ai/                             # AI辅助模块 (否决器 + 异常检测 + 评分)
│   ├── __init__.py
│   ├── client.py                  # CLLMClient: 统一大模型接口
│   ├── prompt_builder.py          # CPromptBuilder: 信号评分Prompt
│   ├── signal_scorer.py           # CSignalScorer: 信号评分(0-1)
│   ├── veto.py                    # CAIVeto: AI否决器(veto-first模式)
│   ├── anomaly_detector.py        # CAnomalyDetector: 异常检测
│   ├── market_summary.py          # CMarketSummary: 每日总结
│   └── schemas.py                 # 返回JSON Schema
│
├── backtest/                       # 回测引擎
│   ├── engine.py                  # CBacktestEngine
│   ├── broker.py                  # CSimulatedBroker (含真实成本)
│   ├── cost_model.py              # CTradeCost: 手续费+动态滑点+Funding
│   ├── execution_delay.py         # CExecutionDelay: 信号执行延迟模型
│   ├── lookahead_guard.py         # CLookaheadGuard: 未来函数验证
│   ├── bias_simulator.py          # CBiasSimulator: 回测-实盘偏差模拟
│   ├── portfolio.py               # CPortfolio
│   ├── walk_forward.py            # CWalkForward: 滚动窗口验证
│   ├── stats/                     # 盈利统计模块
│   │   ├── performance.py         # CPerformanceCalculator: 总体绩效
│   │   ├── signal_analysis.py     # CSignalAnalyzer: 信号质量分析
│   │   ├── time_analysis.py       # CTimeAnalyzer: 时间维度分析
│   │   ├── reality_check.py       # CSignalRealityCheck: 信号真实性验证(随机对照组)
│   │   └── optimizer.py           # CStrategyOptimizer: 策略优化分析
│   └── report.py                  # 报告生成
│
├── trading/                        # 实盘/模拟交易 (可靠执行)
│   ├── exchange_client.py         # CExchangeClient (ccxt封装)
│   ├── paper_broker.py            # CPaperBroker
│   ├── order_manager.py           # COrderManager (幂等下单)
│   ├── execution_engine.py        # CExecutionEngine (重试/超时)
│   ├── reconciliation.py          # CReconciliation: 持仓对账
│   ├── liquidity_filter.py        # CLiquidityFilter: 流动性过滤
│   └── order.py                   # COrder数据模型
│
├── risk/                           # 风控 (生产级)
│   ├── manager.py                 # CRiskManager: 交易前检查
│   ├── position_by_risk.py        # CPositionByRisk: 风险驱动仓位
│   ├── position_sizer.py          # CPositionSizer: 仓位计算 (波动率调整)
│   ├── stop_loss.py               # CStopLossManager: 止损(固定/追踪/缠论)
│   ├── circuit_breaker.py         # CCircuitBreaker: 回撤熔断 + 连亏保护
│   ├── monte_carlo.py             # CMonteCarloSimulator: 破产概率模拟
│   ├── correlation.py             # CCorrelationRisk: BTC/ETH相关性风控
│   └── limits.py                  # CLimits: 组合级限制
│
├── visualization/                  # 可视化
│   ├── chan_chart.py               # K线+缠论叠加图 (plotly)
│   ├── chart_layers.py            # 图层系统
│   ├── dashboard.py               # Streamlit主入口
│   ├── pages/                     # Dashboard多页面
│   │   ├── overview.py            # 总览面板 (净值/指标卡片)
│   │   ├── trade_analysis.py      # 交易分析 (盈亏分布/信号对比)
│   │   ├── risk_analysis.py       # 风险分析 (回撤/Monte Carlo)
│   │   ├── time_analysis.py       # 时间分析 (小时/星期/月度)
│   │   ├── strategy_optimizer.py  # 策略优化 (热力图/敏感性/Walk-Forward)
│   │   └── live_monitor.py        # 实盘监控 [Phase 6]
│   └── charts/                    # 可复用图表组件
│       ├── equity_curve.py        # 净值曲线
│       ├── drawdown_chart.py      # 回撤图
│       ├── heatmap.py             # 热力图组件
│       └── distribution.py        # 分布图组件
│
├── notifications/                  # 通知
│   └── lark_bot.py                # 飞书(Lark)通知: webhook + 机器人消息
│
├── scripts/                        # CLI入口
│   ├── init_db.py                 # 初始化数据库
│   ├── fetch_data.py              # 拉取历史数据
│   ├── run_analysis.py            # 运行分析
│   ├── run_backtest.py            # 运行回测
│   └── run_trade.py               # 启动交易
│
└── tests/                          # 测试
    ├── conftest.py
    └── chan_engine/
        ├── test_inclusion.py
        ├── test_fractal.py
        ├── test_stroke.py
        ├── test_segment.py
        ├── test_pivot.py
        ├── test_divergence.py
        ├── test_bsp.py
        └── test_analyzer.py
```

***

## 10. 配置设计 (config/settings.py)

```python
# 通过 .env 文件或环境变量加载
EXCHANGE_ID=binance          # 默认交易所: binance / okx
BINANCE_API_KEY=xxx
BINANCE_API_SECRET=xxx
OKX_API_KEY=xxx
OKX_API_SECRET=xxx
OKX_PASSPHRASE=xxx

# PostgreSQL
DB_HOST=localhost
DB_PORT=5432
DB_NAME=chanlun
DB_USER=chanlun
DB_PASSWORD=xxx

# 交易品种
SYMBOLS=BTC/USDT,ETH/USDT

# 大模型配置 (选一个)
LLM_MODEL=glm-4                                    # glm-4 / gpt-4o / qwen-max
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4
LLM_TEMPERATURE=0.3
LLM_SIGNAL_CONFIDENCE_THRESHOLD=0.7

# 飞书/Lark 通知 (可选)
LARK_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxx
LARK_APP_ID=
LARK_APP_SECRET=
```

**策略参数配置** (`config/strategies/default_chan.yaml`):

> 策略参数必须外部化到YAML，禁止硬编码。方便回测调参和实盘热更新。

```yaml
# 缠论引擎参数
chan_engine:
  stroke:
    strict: true            # 严格笔模式
    min_klines: 5           # 新笔模式: 顶底间隔至少5根原始K线
    allow_sub_peak: false   # 不允许次高点/次低点成笔
  pivot:
    min_strokes: 3          # 中枢最少由3笔构成
  divergence:
    area_ratio_threshold: 0.9  # MACD面积比 < 0.9 判定为背驰

# 趋势判断参数
trend:
  energy_threshold: 6.0     # 能量评分 < 6 不交易
  ema_fast: 20
  ema_slow: 60

# 交易执行参数
trading:
  risk_per_trade: 0.01      # 每笔风险 1%
  max_position_pct: 0.10    # 单笔最大 10%
  max_total_exposure: 0.30  # 总暴露最大 30%
  maker_fee: 0.0002         # 0.02% maker
  taker_fee: 0.0004         # 0.04% taker
  # 动态滑点模型 (替代固定滑点)
  slippage:
    base_bps: 2.0              # 基础滑点
    volatility_multiplier: 1.5 # ATR%放大系数
    size_impact_coeff: 0.1     # 订单规模冲击
  # 永续合约 Funding Rate
  funding_rate:
    default_rate: 0.0001       # 默认 0.01%/8h
    include_in_backtest: true  # 回测必须包含funding
  # 执行延迟
  execution_delay:
    compute_ms: 100            # 缠论计算
    ai_ms: 1000                # AI评分
    network_ms: 100            # 网络传输

# 信号过滤
signal:
  min_interval_bars: 6      # 最少间隔6根K线
  max_same_dir_per_day: 3   # 每天同方向最多3次

# 交易频率控制 (少做=多赚)
frequency:
  max_daily: 3              # 每天最多3笔
  max_weekly: 10            # 每周最多10笔
  max_monthly: 30           # 每月最多30笔
  loss_slowdown_factor: 0.5 # 连亏后降频50%
  quality_gate_min_score: 2 # 信号稀缺化: 至少满足2/3质量条件才交易

# AI否决 (veto-first模式)
ai:
  mode: veto                # veto(否决) / score(评分) / both
  veto_anomaly_threshold: 0.8  # 异常分>0.8否决
  veto_low_score_threshold: 0.3 # AI评分<0.3否决
  fallback_on_error: allow  # AI不可用时: allow(允许交易) / block(禁止交易)

# 风控
risk:
  max_drawdown_pct: 0.15    # 回撤 > 15% 熔断
  max_consecutive_losses: 5  # 连亏5次减仓
  atr_stop_multiplier: 1.5  # ATR止损倍数
  correlation_max_same_dir: 0.50  # 同方向暴露上限

# 流动性过滤
liquidity:
  min_volume_24h: 1000000   # 24h最低成交额(USDT)
  min_orderbook_depth: 500000  # 订单簿深度(USDT)
  max_spread_bps: 5.0       # 最大买卖价差(bps)

# 回测验证 (防自嗨)
backtest:
  use_incremental_mode: true    # 回测强制使用增量模式(防未来函数)
  strict_realtime_mode: true    # 只用已确认结构，禁止"上帝视角"
  verify_lookahead: true        # 每次回测后验证无未来函数
  run_bias_simulation: true     # 跑偏差模拟器
  run_monte_carlo: true         # 跑Monte Carlo
  run_reality_check: true       # 跑信号真实性验证(随机对照组)
  # 强制门槛 (通不过就不上线)
  reality_check_p_value: 0.05   # 信号 vs 随机 p-value 门槛
  monte_carlo_max_dd_pct: 25   # 95%路径最大回撤 < 25%
  bias_sim_pnl_positive: true   # 偏差模拟后必须仍盈利
```

***

## 11. 分阶段实施计划

> 核心原则: **先证明纯规则可盈利，再加AI增强。V1只做1H+15m，稳定后再扩展。**

### Phase 1: 缠论核心引擎 + 可视化验证

**目标**: 缠论引擎跑通，肉眼确认分析结果正确

1. 项目初始化 (pyproject.toml, 枚举, 类型)
2. K线包含处理
3. 分型识别
4. 笔检测
5. 线段划分
6. 中枢构建
7. 走势分类
8. 背驰检测
9. 买卖点检测
10. 分析器编排 (CChanAnalyzer)
11. plotly K线图 + 缠论元素叠加 (**可视化验证至关重要**)
12. 单元测试

**交付**: 可独立运行 + 可视化验证的缠论分析引擎

### Phase 2: 数据层 + 真实数据验证

**目标**: 接真实数据，在真实图表上验证缠论分析

1. PostgreSQL建表 + asyncpg连接池
2. ccxt历史数据拉取 (BTC/ETH, 1H+15m)
3. 在真实K线上运行缠论分析，目视验证
4. CLI: init\_db, fetch\_data

**交付**: 真实数据上的缠论分析结果可视化

### Phase 3: 回测引擎 + 风控 — 证明规则策略可盈利 (最关键)

**目标**: 先不用AI，证明纯缠论+趋势判断策略能赚钱。风控必须与回测同步构建——没有风控的回测等于纸上谈兵。

1. 趋势四维判断策略 (规则化，不用AI)
2. 缠论BSP策略 + 1H趋势+15m入场
3. **交易成本模型** (maker/taker费 + 滑点)
4. **风险驱动仓位** (risk\_per\_trade / ATR调整)
5. **止损绑定规则** (入场时确定，不可撤销)
6. 模拟撮合 + 仓位跟踪
7. 绩效指标 (Sharpe, 回撤, 胜率)
8. **Walk-Forward验证**: 滚动窗口训练/测试，避免过拟合
9. **Monte Carlo模拟**: 10000次重排交易序列，检查最大回撤分布和破产概率
10. **如果回测不赚钱，调整策略直到赚钱，再进入下一阶段**

**交付**: 回测证明纯规则策略盈利，附Walk-Forward报告和Monte Carlo风险分析

### Phase 4: AI辅助评分

**目标**: AI增强信号质量，提升胜率

1. CLLMClient: 统一大模型接口
2. CPromptBuilder: 缠论结果 → 评分Prompt
3. CSignalScorer: 信号评分器
4. 对比回测: 纯规则 vs 规则+AI评分
5. **只有AI确实提升收益才保留**

**交付**: AI辅助模块，有回测数据证明其价值

### Phase 5: 可靠执行层

**目标**: 从回测走向实盘的执行保障

1. 回撤熔断 (drawdown > 15% 停止交易)
2. 连亏保护 (连续5次亏损减仓)
3. 幂等下单 + 重试机制
4. 持仓对账 (本地 vs 交易所)
5. BTC/ETH 相关性风控 (同方向持仓不超过总暴露50%)
6. 模拟盘运行验证

**交付**: 生产级执行层，模拟盘验证通过

### Phase 6: 实盘交易

1. 实盘小额运行 (BTC/ETH, 1H+15m)
2. 飞书(Lark)通知 + 监控面板
3. 逐步放大资金 (盈利后)

### 未来扩展 (V2)

- 增加 4H 周期
- 多品种扩展
- 策略参数优化 (grid search / bayesian)
- 更高级的AI用法 (异常检测等)

***

## 12. 验证方案

1. **单元测试**: 每层算法用已知K线序列验证
2. **可视化对比**: 将笔/线段/中枢叠加到真实K线图上目视验证
3. **回测验证**: BTC/ETH历史数据上运行，检查买卖点合理性
4. **Walk-Forward验证**: 滚动窗口 (如: 90天训练 + 30天测试)，避免过拟合。至少跑5个窗口，要求每个窗口都盈利才算通过
5. **Monte Carlo风险验证**: 10000次随机重排交易序列，要求: 95%路径最大回撤 < 25%，破产概率 < 1%
6. **模拟盘**: 纸上交易验证信号质量后再接入实盘

***

## 13. 结构化日志

> 生产系统必须有可追溯的日志。交易出错时，必须能在日志中找到完整的决策链。

```python
# 使用 Python 标准 logging + structlog 风格 JSON 输出
# 每条日志包含: timestamp, level, module, event, 以及上下文字段

import logging
import json

# 日志格式
{
    "ts": "2026-04-17T14:30:00.123Z",
    "level": "INFO",
    "module": "strategy.chan_strategy",
    "event": "signal_generated",
    "symbol": "BTC/USDT",
    "timeframe": "15m",
    "signal_type": "2b",
    "price": 84500.0,
    "ai_score": 0.82,
    "trend_direction": "up",
    "trend_energy": 7.5,
    "stop_loss": 83200.0,
    "position_size": 0.12
}

# 关键日志事件
# - signal_generated: 策略产生信号
# - signal_filtered: 信号被过滤(冷却/市场状态/风控)
# - order_submitted: 订单提交
# - order_filled: 订单成交
# - order_failed: 订单失败(含原因)
# - stop_triggered: 止损触发
# - circuit_breaker: 熔断触发
# - reconciliation_mismatch: 对账不一致
```

日志级别策略:

- **DEBUG**: 缠论引擎内部状态(分型/笔变化)
- **INFO**: 信号产生、订单执行、持仓变化
- **WARNING**: 信号被过滤、AI调用失败、数据质量告警
- **ERROR**: 订单失败、对账不一致、交易所连接异常
- **CRITICAL**: 熔断触发、风控违规

***

## 14. 盈利统计与策略优化 (backtest/stats/ + visualization/dashboard/)

> 不能只看"总赚了多少"。必须拆解到每个维度：哪个信号赚钱、哪个周期赚钱、什么市场状态下亏钱。
> 统计数据直接驱动策略优化 — 用数据说话，不是凭感觉调参。

### 14.1 统计维度总览

```
┌─────────────────────────────────────────────────────────┐
│                   盈利统计 Dashboard                       │
├──────────────┬──────────────┬───────────────────────────┤
│  总览面板     │  信号分析     │  风险分析                  │
│  净值曲线     │  按BSP类型    │  回撤曲线                  │
│  月度收益     │  按周期       │  VaR / CVaR               │
│  年化收益     │  按方向       │  连亏分布                  │
│  Sharpe/Sortino│ 按市场状态   │  Monte Carlo分布          │
├──────────────┼──────────────┼───────────────────────────┤
│  交易分析     │  时间分析     │  策略优化                  │
│  盈亏分布     │  按小时       │  参数敏感性热力图          │
│  持仓时长     │  按星期       │  Walk-Forward结果          │
│  胜率/盈亏比  │  按月/季      │  信号质量排名              │
│  平均盈/亏    │  季节性规律   │  AI评分 vs 实际收益         │
└──────────────┴──────────────┴───────────────────────────┘
```

### 14.2 核心统计模块

#### (1) 总体绩效统计 (backtest/stats/performance.py)

```python
@dataclass
class CPerformanceStats:
    """总体绩效统计 — 每次回测/实盘后自动计算"""

    # 收益指标
    total_return: float           # 总收益率 %
    annualized_return: float      # 年化收益率 %
    monthly_returns: list[float]  # 月度收益序列

    # 风险指标
    max_drawdown: float           # 最大回撤 %
    max_drawdown_duration: int    # 最大回撤持续天数
    sharpe_ratio: float           # Sharpe (无风险利率=0)
    sortino_ratio: float          # Sortino (只计下行波动)
    calmar_ratio: float           # Calmar = 年化收益 / 最大回撤

    # 交易指标
    total_trades: int             # 总交易次数
    win_rate: float               # 胜率 %
    profit_factor: float          # 盈亏比 = 总盈利 / 总亏损
    avg_win: float                # 平均盈利
    avg_loss: float               # 平均亏损
    avg_holding_bars: int         # 平均持仓K线数
    max_consecutive_wins: int     # 最大连胜
    max_consecutive_losses: int   # 最大连亏

    # 风险价值
    var_95: float                 # 95% VaR (日)
    cvar_95: float                # 95% CVaR (条件VaR)

    def to_dict(self) -> dict:
        """导出为字典，存入数据库"""
        ...


class CPerformanceCalculator:
    """绩效计算器"""

    def calculate(self, trades: list[CTradeResult],
                  equity_curve: list[float],
                  bars_per_year: int = 8760) -> CPerformanceStats:
        """从交易结果和净值曲线计算全部指标

        bars_per_year: 1H周期 = 24*365 = 8760
        """
        ...
```

#### (2) 信号质量分析 (backtest/stats/signal\_analysis.py)

> 核心价值: 告诉你"哪种信号赚钱，哪种在亏钱"，直接指导策略优化。

```python
@dataclass
class CSignalPerformance:
    """单类信号的绩效统计"""
    signal_type: str              # '1b', '2b', '3b', '1s', '2s', '3s'
    count: int                    # 信号总数
    win_rate: float               # 胜率
    avg_pnl: float                # 平均盈亏
    total_pnl: float              # 总盈亏
    profit_factor: float          # 盈亏比
    avg_holding_bars: int         # 平均持仓时长
    best_trade: float             # 最佳单笔
    worst_trade: float            # 最差单笔


class CSignalAnalyzer:
    """信号质量分析器 — 按维度拆解交易绩效"""

    def by_signal_type(self, trades: list[CTradeResult]) -> dict[str, CSignalPerformance]:
        """按买卖点类型(1b/2b/3b/1s/2s/3s)分组统计

        用途: 发现哪种信号最赚钱，哪种应该禁用
        示例发现: 三买(3b)胜率68%但盈亏比低，一买(1b)胜率42%但盈亏比3.2
        """
        ...

    def by_market_regime(self, trades: list[CTradeResult],
                         regimes: list[MarketRegime]) -> dict[MarketRegime, CSignalPerformance]:
        """按市场状态(趋势/震荡/高波/低波)分组统计

        用途: 发现策略在什么市场环境下表现好/差
        示例发现: 趋势市月均盈利5%，震荡市月均亏损2% → 应优化震荡市过滤
        """
        ...

    def by_trend_energy(self, trades: list[CTradeResult],
                        energies: list[float]) -> dict[str, CSignalPerformance]:
        """按趋势能量分组: high(>=8) / medium(6-8) / low(<6)

        用途: 验证能量阈值设置是否合理
        示例发现: 能量>=8的信号胜率65%，<6的只有38% → 提高阈值到7
        """
        ...

    def by_timeframe(self, trades: list[CTradeResult]) -> dict[str, CSignalPerformance]:
        """按触发周期(1H/15m)分组统计

        用途: 比较不同周期的信号质量
        """
        ...

    def by_direction(self, trades: list[CTradeResult]) -> dict[str, CSignalPerformance]:
        """按做多/做空分组

        用途: 发现是否有多空偏好问题
        示例发现: 做多胜率55%，做空胜率42% → 优先做多或优化做空逻辑
        """
        ...

    def ranking(self, trades: list[CTradeResult]) -> list[CSignalPerformance]:
        """信号质量排名 — 按综合评分排序

        综合评分 = profit_factor * win_rate * sqrt(count)
        用于决定哪些信号应该加大仓位，哪些应该禁用
        """
        ...
```

#### (3) 时间维度分析 (backtest/stats/time\_analysis.py)

```python
class CTimeAnalyzer:
    """时间维度分析 — 发现交易的时间规律"""

    def hourly_performance(self, trades: list[CTradeResult]) -> dict[int, CSignalPerformance]:
        """按小时分组 (0-23 UTC)

        用途: 发现最佳/最差交易时段
        示例发现: 亚洲时段(0-8 UTC)信号质量差，欧美时段(13-21 UTC)好
        """
        ...

    def weekday_performance(self, trades: list[CTradeResult]) -> dict[int, CSignalPerformance]:
        """按星期分组 (0=Monday)

        用途: 发现周内效应
        """
        ...

    def monthly_performance(self, trades: list[CTradeResult]) -> dict[str, CSignalPerformance]:
        """按月分组

        用途: 发现季节性规律，用于调整仓位
        """
        ...
```

#### (4) 策略优化分析 (backtest/stats/optimizer.py)

> 统计的最终目的是指导优化。不是盲目调参，而是数据驱动的迭代。

```python
class CStrategyOptimizer:
    """策略优化分析器 — 从统计结果推导优化建议"""

    def parameter_sensitivity(self, param_name: str,
                              param_range: list,
                              backtest_results: dict) -> dict:
        """参数敏感性分析

        对单个参数做网格扫描，计算每个参数值对应的绩效。
        输出: { param_value: { sharpe, win_rate, max_dd } }

        用途: 发现参数的稳定区间 — 如果微小变化导致绩效剧烈波动，说明过拟合
        """
        ...

    def generate_heatmap_data(self, param_x: str, param_y: str,
                              results: dict) -> list[list]:
        """双参数热力图数据

        用途: 可视化两个参数组合的效果，找到最优区域
        """
        ...

    def analyze_failures(self, trades: list[CTradeResult],
                         top_n: int = 20) -> list[dict]:
        """亏损交易深度分析

        对每笔亏损交易记录:
        - 触发时的市场状态 (趋势/震荡)
        - 趋势四维判断值 (方向/阶段/能量/级别)
        - AI评分
        - 持仓时长
        - 亏损幅度

        用途: 找出系统性亏损模式，针对性优化
        示例发现: 能量<5时的二买(2b)胜率只有25% → 加过滤条件
        """
        ...

    def compare_strategies(self, results: dict[str, CPerformanceStats]) -> dict:
        """策略对比: 纯规则 vs 规则+AI vs 不同参数组合

        输出对比表: Sharpe, 回撤, 胜率, 月均收益
        """
        ...

    def optimization_report(self, stats: CPerformanceStats,
                            signal_analysis: dict,
                            failures: list[dict]) -> list[str]:
        """生成优化建议报告

        基于统计数据自动推导可操作的优化建议:
        1. "建议禁用震荡市的三买信号(胜率28%)"
        2. "建议将能量阈值从6.0提高到7.0(提高后胜率+8%)"
        3. "建议缩短一买止损距离(平均持仓72bar才盈利，说明入场太早)"
        4. "AI评分确实提升收益(AI增强后Sharpe从1.2→1.6)"
        """
        ...
```

### 14.3 Dashboard 面板设计 (visualization/dashboard.py)

> Streamlit 多页面仪表板，实时展示所有统计维度。

```
Dashboard 页面结构:

📊 总览 (Overview)
├── 净值曲线 (权益随时间变化)
├── 关键指标卡片 (总收益/Sharpe/最大回撤/胜率)
├── 月度收益热力图 (年×月矩阵)
└── 当前持仓状态

📈 交易分析 (Trade Analysis)
├── 盈亏分布直方图
├── 按信号类型的绩效对比条形图
├── 按方向的绩效 (多/空)
├── 持仓时长 vs 盈亏散点图
└── 最近N笔交易详情表

📉 风险分析 (Risk Analysis)
├── 回撤曲线 (当前回撤 / 历史最大回撤)
├── Monte Carlo 模拟路径图 (100条路径 + 分位线)
├── 连续亏损分布
├── VaR/CVaR 指标
└── 波动率变化曲线

⏱ 时间分析 (Time Analysis)
├── 按小时的热力图 (收益/胜率)
├── 按星期的条形图
├── 月度收益趋势
└── 周期性规律发现

🔧 策略优化 (Strategy Optimization)
├── 信号质量排名表 (可排序)
├── 参数敏感性曲线
├── 双参数热力图 (交互式)
├── Walk-Forward 滚动结果
├── 亏损交易分析列表
├── AI增强效果对比 (纯规则 vs AI增强)
└── 自动优化建议报告

🎮 实盘监控 (Live Trading)  [Phase 6]
├── 实时持仓
├── 当日P&L
├── 信号历史
├── 风控状态 (熔断/连亏)
└── 交易所连接状态
```

### 14.4 统计数据库表

```sql
-- 交易统计快照表 (每次回测/每日实盘写入)
CREATE TABLE trade_stats (
    id              BIGSERIAL PRIMARY KEY,
    period_type     VARCHAR(10) NOT NULL,     -- 'daily', 'weekly', 'monthly', 'backtest'
    period_start    TIMESTAMPTZ NOT NULL,
    period_end      TIMESTAMPTZ NOT NULL,
    symbol          VARCHAR(20),
    strategy        VARCHAR(50),

    -- 收益指标
    total_return    DOUBLE PRECISION,
    sharpe_ratio    DOUBLE PRECISION,
    sortino_ratio   DOUBLE PRECISION,
    max_drawdown    DOUBLE PRECISION,
    calmar_ratio    DOUBLE PRECISION,

    -- 交易指标
    total_trades    INT,
    win_rate        DOUBLE PRECISION,
    profit_factor   DOUBLE PRECISION,
    avg_win         DOUBLE PRECISION,
    avg_loss        DOUBLE PRECISION,

    -- JSON明细 (按信号类型/方向/市场状态的细分统计)
    signal_breakdown JSONB,
    regime_breakdown JSONB,
    time_breakdown   JSONB,

    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_trade_stats_period ON trade_stats(period_type, period_start);

-- 策略参数对比表 (用于优化分析)
CREATE TABLE strategy_comparisons (
    id              BIGSERIAL PRIMARY KEY,
    strategy_name   VARCHAR(50) NOT NULL,
    params_hash     VARCHAR(64) NOT NULL,     -- 参数组合的MD5
    params          JSONB NOT NULL,           -- 完整参数快照
    performance     JSONB NOT NULL,           -- CPerformanceStats JSON
    walk_forward_results JSONB,              -- Walk-Forward 滚动结果
    monte_carlo_results  JSONB,              -- Monte Carlo 模拟结果
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(strategy_name, params_hash)
);
```

### 14.5 优化迭代闭环

统计 → 分析 → 优化 → 验证 的完整闭环:

```
             ┌──────────────────────────────────┐
             │                                  │
             ▼                                  │
  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
  │  回测/实盘    │───▶│  统计分析     │───▶│  优化建议     │
  │  产生交易     │    │  信号质量排名 │    │  数据驱动     │
  └──────────────┘    └──────────────┘    └──────┬───────┘
                                               │
                                               ▼
                                        ┌──────────────┐
                                        │  调整参数     │
                                        │  (YAML配置)   │
                                        └──────┬───────┘
                                               │
                                               ▼
                                        ┌──────────────┐
                                        │  Walk-Forward │
                                        │  验证改进     │─── 改进有效? ──┐
                                        └──────────────┘               │
                                           │ 是                        │
                                           ▼                           ▼
                                    ┌──────────────┐          ┌──────────────┐
                                    │  更新配置     │          │  回滚+重新分析│
                                    │  继续监控     │          └──────────────┘
                                    └──────────────┘
```

**关键原则**:

- 每次参数调整必须有 Walk-Forward 验证，不能只看全样本回测
- 优化建议由 `CStrategyOptimizer` 自动生成，人工审核后执行
- 所有参数变化记录到 `strategy_comparisons` 表，可追溯
- 禁止"盲目调参" — 每次调整必须有一个统计发现的依据

