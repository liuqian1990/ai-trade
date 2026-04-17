# 缠论加密货币自动化交易系统 — 开发计划

> 基于 `docs/design.md` v0.5 | 日期: 2026-04-17

## Context

开发一个面向加密货币市场 (Binance/OKX) 的全功能缠论自动化交易系统。
设计文档经过 v0.1→v0.5 共4轮专业 review，涵盖: 缠论引擎、市场微观结构、防自嗨验证、AI否决器。
本文档是实施阶段的任务规划和执行指南。

## 核心流水线

```
原始K线 → K线包含合并 → 分型识别(顶/底) → 笔 → 线段 → 中枢 → 走势类型 → 背驰 → 买卖点(三类)
```

## 技术栈

- Python 3.11+, asyncio (同步核心 + 异步IO)
- ccxt (交易所API), pandas, numpy
- PostgreSQL + asyncpg (数据存储)
- plotly (图表), Streamlit (仪表板)
- pydantic-settings + YAML (配置)
- openai SDK (LLM接入: GLM/GPT-4o/Qwen)
- 飞书/Lark (通知)
- pytest (测试)

## 已完成

| 任务 | 文件 | 状态 |
|------|------|------|
| 项目初始化 | pyproject.toml, .env.example, .gitignore | Done |
| 枚举定义 | chan_engine/enums.py (Direction/FractalType/TrendType/BSPointType/DivergenceType/TimeFrame) | Done |
| 数据类型 | chan_engine/types.py (PriceRange/ChanConfig) | Done |
| 原始K线 | chan_engine/kline/raw_kline.py (CKLineUnit frozen dataclass) | Done |
| 合并K线 | chan_engine/kline/merged_kline.py (CMergedKLine + from_raw) | Done |
| 包含处理 | chan_engine/kline/inclusion.py (check_inclusion/merge_up/merge_down 纯函数) | Done |
| K线管理器 | chan_engine/kline/kline_manager.py (CKLineManager 增量处理) | Done |
| 所有__init__.py | chan_engine/, data/, strategy/, backtest/, trading/, risk/, visualization/, notifications/, config/, tests/, scripts/ | Done |
| #26 配置系统 | config/settings.py, config/strategies/default_chan.yaml, .env.example | Done |
| #25 技术指标 | indicators/ (ma/macd/rsi/atr/bollinger) | Done |
| #11 K线测试 | tests/chan_engine/test_inclusion.py (22 tests) | Done |
| #12 分型识别 | chan_engine/fractal/ (fractal.py + fractal_detector.py, 15 tests) | Done |
| #13 笔检测 | chan_engine/stroke/ (stroke/stroke_config/stroke_list, 13 tests) | Done |
| #15 线段划分 | chan_engine/segment/ (segment/characteristic_sequence/segment_list, 10 tests) | Done |
| #14 中枢+走势+背驰 | chan_engine/pivot/ + chan_engine/trend/ + chan_engine/divergence/ (15 tests) | Done |
| #16 买卖点检测 | chan_engine/bsp/ (bs_point/bs_point_list, 3 tests) | Done |
| #18 分析器+实时+多周期 | chan_engine/analyzer.py + realtime_mode.py + multi_level.py (6 tests) | Done |
| #20 可视化 | visualization/chan_chart.py + chart_layers.py | Done |
| #19 数据层 | data/ (models/db/fetcher/cache/quality/repository/migrations) + scripts/ | Done |
| #17 策略层 | strategy/ (base/signal/chan_strategy/decision_engine/market_regime/frequency_controller等) | Done |
| #21 回测+风控+统计 | backtest/ (engine/broker/portfolio/cost_model/lookahead_guard/walk_forward/bias_simulator/stats) + risk/ (manager/stop_loss/monte_carlo/circuit_breaker/limits) | Done |
| #22 AI辅助 | ai/ (client/veto/signal_scorer/anomaly_detector) | Done |
| #23 可靠执行层 | trading/ (order/paper_broker/exchange_client/execution_engine) | Done |
| #24 飞书+Dashboard | notifications/lark_bot.py + visualization/dashboard.py + pages/ + charts/ + scripts/ | Done |

## 开发任务规划

### 任务依赖链

```
#26 配置系统 ─────────────────────────────────────────┐
    │                                                  │
#11 K线包含处理测试 ←── #7 已完成                      │(可与Phase 1并行)
    ↓                                                  │
#12 分型识别                                           │
    ↓                                                  │
#13 笔检测                                             │
    ↓                                                  │
#15 线段划分                                           │
    ↓                                                  │
#14 中枢+走势+背驰                                     │
    ↓                                                  │
#16 买卖点检测                                         │
    ↓                                                  │
#18 分析器编排+实时模式                                 │
    ↓                                                  │
#20 可视化(plotly)                                     │
    ↓                                                  │
#19 数据层(PostgreSQL+ccxt)                            │
    │                         #25 技术指标 ─────────────┘
    ↓                              ↓
    └──────────────────→ #17 策略层(趋势四维+BSP+市场过滤)
                              ↓
                         #21 回测+风控+统计+验证
                              ↓
                         #22 AI辅助(否决器+异常检测)
                              ↓
                         #23 可靠执行层(交易+流动性+对账)
                              ↓
                         #24 飞书+Dashboard+实盘
```

---

### Phase 0: 配置系统 (#26)

**无依赖，可立即开始**

| 文件 | 内容 |
|------|------|
| `config/settings.py` | pydantic BaseSettings: DB/Exchange/LLM/Lark/YAML路径配置 |
| `config/strategies/default_chan.yaml` | 完整策略参数 (chan_engine/trend/trading/signal/frequency/ai/risk/liquidity/backtest) |
| `.env.example` | 更新: Lark配置替换Telegram，新增LLM配置 |

**验证**: `python -c "from config.settings import Settings; s = Settings(); print(s.db_host)"`

---

### Phase 1: 缠论核心引擎 (#11→#12→#13→#15→#14→#16→#18)

#### #11 K线包含处理 — 完善测试

| 文件 | 内容 |
|------|------|
| `tests/chan_engine/test_inclusion.py` | 覆盖: 无包含→不合并、包含→向上/向下合并、方向保持、增量处理、空序列、单K线、批量处理 |

**已有代码**: raw_kline.py, merged_kline.py, inclusion.py, kline_manager.py
**验证**: `pytest tests/chan_engine/test_inclusion.py -v`

---

#### #12 分型识别 — 顶底分型检测

| 文件 | 内容 |
|------|------|
| `chan_engine/fractal/fractal.py` | CFractal dataclass: fractal_type(FractalType), kline_idx, price, kline引用 |
| `chan_engine/fractal/fractal_detector.py` | CFractalDetector: detect_all(全量) + detect_incremental(滑动窗口3K线，检查倒数第2根为中间的窗口) |
| `tests/chan_engine/test_fractal.py` | 顶分型/底分型/无分型/连续同类型/增量检测一致性 |

**算法**: 三根合并K线 [left, mid, right]:
- 顶分型: `mid.high > left.high AND mid.high > right.high AND mid.low > left.low AND mid.low > right.low`
- 底分型: 镜像
**验证**: `pytest tests/chan_engine/test_fractal.py -v`

---

#### #13 笔检测 — 交替验证+同类型替换

| 文件 | 内容 |
|------|------|
| `chan_engine/stroke/stroke.py` | CStroke: direction, start/end fractal, index, price属性 |
| `chan_engine/stroke/stroke_config.py` | CStrokeConfig: strict(bool), min_klines(int), allow_sub_peak(bool) |
| `chan_engine/stroke/stroke_list.py` | CStrokeList: add_fractal→验证交替→距离约束→同类型替换→生成笔 |
| `tests/chan_engine/test_stroke.py` | 交替验证/严格笔/新笔模式/同类型替换(保留更高顶)/向上笔价格约束 |

**约束**:
1. 顶底分型必须交替
2. 严格笔: 至少1根独立合并K线
3. 新笔模式: 至少间隔5根原始K线
4. 向上笔: 顶价格 > 底价格
**验证**: `pytest tests/chan_engine/test_stroke.py -v`

---

#### #15 线段划分 — 特征序列+包含处理+分型破坏

| 文件 | 内容 |
|------|------|
| `chan_engine/segment/segment.py` | CSegment: direction, start/end stroke, index |
| `chan_engine/segment/characteristic_sequence.py` | 笔→特征序列 + 特征序列包含处理 |
| `chan_engine/segment/segment_list.py` | CSegmentList: 检测特征序列中的分型破坏 |
| `chan_engine/segment/algorithms/chan_algorithm.py` | 特征序列分型破坏法(缠论标准) |
| `chan_engine/segment/algorithms/break_algorithm.py` | 线段破坏确认算法 |
| `tests/chan_engine/test_segment.py` | 至少3笔/特征序列包含/顶底分型破坏 |

**验证**: `pytest tests/chan_engine/test_segment.py -v`

---

#### #14 中枢构建+走势分类+背驰检测

| 文件 | 内容 |
|------|------|
| `chan_engine/pivot/pivot.py` | CPivot: ZD/ZG/GG/DD, start/end stroke, is_confirmed |
| `chan_engine/pivot/pivot_list.py` | CPivotList: 3笔重叠→构建, 延伸, 合并 |
| `chan_engine/pivot/pivot_config.py` | CPivotConfig: min_strokes(默认3) |
| `chan_engine/trend/trend_type.py` | CTrend: type(盘整/上涨/下跌), pivots, start/end |
| `chan_engine/trend/trend_classifier.py` | CTrendClassifier: 1个中枢=盘整, 2+中枢递增=上涨, 递减=下跌 |
| `chan_engine/divergence/macd.py` | MACD计算: ema12/ema26/dea9, histogram |
| `chan_engine/divergence/divergence.py` | CDivergence: type(TOP/BOTTOM), ratio, stroke refs |
| `chan_engine/divergence/divergence_detector.py` | CDivergenceDetector: MACD面积比较, area2/area1 < 0.9 = 背驰 |
| `tests/chan_engine/test_pivot.py` | 3笔重叠/有效中枢/延伸/脱离/ZD<ZG |
| `tests/chan_engine/test_divergence.py` | 顶背驰/底背驰/MACD面积计算/无背驰 |

**中枢公式**: `ZG = min(前3笔high), ZD = max(前3笔low), GG = max(所有high), DD = min(所有low)`
**验证**: `pytest tests/chan_engine/test_pivot.py tests/chan_engine/test_divergence.py -v`

---

#### #16 买卖点检测

| 文件 | 内容 |
|------|------|
| `chan_engine/bsp/bs_point.py` | CBSPoint: bsp_type(BSPointType), price, fractal/pivot/divergence refs |
| `chan_engine/bsp/bs_point_list.py` | CBSPointList: 编排所有6个detector |
| `chan_engine/bsp/detectors/first_buy.py` | 一买: 下跌趋势末尾+底背驰 |
| `chan_engine/bsp/detectors/second_buy.py` | 二买: 一买后回调，低点≥一买低点 |
| `chan_engine/bsp/detectors/third_buy.py` | 三买: 突破中枢后回调，回调低点>ZG |
| `chan_engine/bsp/detectors/first_sell.py` | 一卖: 上涨趋势末尾+顶背驰 |
| `chan_engine/bsp/detectors/second_sell.py` | 二卖: 一卖后反弹，高点≤一卖高点 |
| `chan_engine/bsp/detectors/third_sell.py` | 三卖: 跌破中枢后反弹，反弹高点<ZD |
| `tests/chan_engine/test_bsp.py` | 每类买卖点独立测试+集成测试 |

**验证**: `pytest tests/chan_engine/test_bsp.py -v`

---

#### #18 分析器编排+实时模式+多周期

| 文件 | 内容 |
|------|------|
| `chan_engine/analyzer.py` | CChanAnalyzer: 连接完整流水线, process_kline()增量处理, state_at(i)快照 |
| `chan_engine/realtime_mode.py` | CRealtimeMode: 过滤未确认结构(笔/线段/中枢/买卖点) |
| `chan_engine/multi_level.py` | CMultiLevelAnalyzer: 多个独立CChanAnalyzer实例，时间戳关联 |
| `tests/chan_engine/test_analyzer.py` | 完整流水线集成测试: K线→买卖点全链路，realtime mode验证 |

**关键**: CChanAnalyzer.state_at(i) 用于 lookahead guard 验证
**验证**: `pytest tests/chan_engine/test_analyzer.py -v`

---

### Phase 1.8: 可视化验证 (#20)

**依赖: #18**

| 文件 | 内容 |
|------|------|
| `visualization/chan_chart.py` | plotly K线图 + 缠论元素叠加(笔线/线段/中枢/买卖点/分型) |
| `visualization/chart_layers.py` | 模块化图层系统: K线层/笔层/线段层/中枢层/BSP层 |

**目的**: 目视验证缠论分析正确性，叠加到真实K线图上
**验证**: 在手工构造的K线序列上运行，检查可视化输出

---

### Phase 2: 数据层 (#19)

**依赖: #20**

| 文件 | 内容 |
|------|------|
| `data/db.py` | asyncpg 连接池 + 基础 CRUD |
| `data/models.py` | 数据模型 (Kline/ChanResult/Trade) |
| `data/fetcher.py` | CHistoryFetcher: ccxt async fetch_ohlcv (BTC/ETH, 1H+15m) |
| `data/cache.py` | CDataCache: PostgreSQL 读写 klines/chan_results |
| `data/quality.py` | CDataQualityChecker: 校验K线质量(异常价格/时间缺口) |
| `data/repository.py` | CDataRepository: 统一数据访问接口 |
| `data/migrations/001_init.sql` | 建表: klines, chan_results, trades, backtest_results, ai_decisions, trade_stats, strategy_comparisons |
| `scripts/init_db.py` | CLI: 初始化数据库 |
| `scripts/fetch_data.py` | CLI: 拉取历史数据 |

**数据库**: PostgreSQL + asyncpg
**验证**: `python scripts/init_db.py && python scripts/fetch_data.py --symbol BTC/USDT --timeframe 1h`

---

### Phase 3: 策略+回测+风控+统计

#### #25 技术指标 (无依赖，可与Phase 1并行)

| 文件 | 内容 |
|------|------|
| `indicators/macd.py` | MACD(12,26,9) 计算 |
| `indicators/rsi.py` | RSI(14) 计算 |
| `indicators/bollinger.py` | 布林带(20,2) |
| `indicators/ma.py` | EMA/SMA |
| `indicators/atr.py` | ATR(14) 波动率 |

---

#### #17 策略层 (依赖: #19 + #25)

| 文件 | 内容 |
|------|------|
| `strategy/base.py` | CStrategy 抽象基类 |
| `strategy/signal.py` | CSignal 数据类 |
| `strategy/trend_judgment.py` | CTrendJudgment: 四维判断结果 (direction/stage/energy/level) |
| `strategy/trend_energy_scorer.py` | CTrendEnergyScorer: 趋势能量评分 (0-10) |
| `strategy/trend_stage_detector.py` | CTrendStageDetector: 趋势阶段判断 (NON_FINAL/FINAL) |
| `strategy/trend_level_detector.py` | CTrendLevelDetector: 趋势级别 (MAJOR/CURRENT/MINOR) |
| `strategy/decision_engine.py` | CDecisionEngine: 综合决策引擎 (7层管线) |
| `strategy/chan_strategy.py` | 缠论BSP策略 (整合趋势判断) |
| `strategy/interval_nesting.py` | 区间套: 1H趋势+15m入场 |
| `strategy/market_regime.py` | CMarketRegimeDetector: TRENDING/RANGING/HIGH_VOL/QUIET |
| `strategy/signal_filter.py` | CSignalCooldown: 信号冷却/去重 |
| `strategy/frequency_controller.py` | CTradeFrequencyController: 日/周/月上限+连亏降频+信号稀缺化 |

---

#### #21 回测引擎+风控+统计+验证 (依赖: #17)

**回测核心**:

| 文件 | 内容 |
|------|------|
| `backtest/engine.py` | CBacktestEngine: 强制增量模式回测 |
| `backtest/broker.py` | CSimulatedBroker: 含动态滑点+手续费+funding |
| `backtest/cost_model.py` | CDynamicSlippage + CTradeCost (动态滑点+Funding Rate) |
| `backtest/execution_delay.py` | CExecutionDelay: 信号执行延迟模型 |
| `backtest/portfolio.py` | CPortfolio: 仓位+净值跟踪 |

**验证模块**:

| 文件 | 内容 |
|------|------|
| `backtest/walk_forward.py` | CWalkForward: 滚动窗口验证 |
| `backtest/lookahead_guard.py` | CLookaheadGuard: batch vs incremental对比验证 |
| `backtest/bias_simulator.py` | CBiasSimulator: 回测-实盘偏差模拟 (Go/No-Go决策) |

**统计模块**:

| 文件 | 内容 |
|------|------|
| `backtest/stats/performance.py` | CPerformanceCalculator: Sharpe/Sortino/Calmar/VaR/CVaR |
| `backtest/stats/signal_analysis.py` | CSignalAnalyzer: 按BSP类型/市场状态/能量/方向分组统计 |
| `backtest/stats/time_analysis.py` | CTimeAnalyzer: 按小时/星期/月度分析 |
| `backtest/stats/reality_check.py` | CSignalRealityCheck: 随机对照组+forward return分布+特征打乱 |
| `backtest/stats/optimizer.py` | CStrategyOptimizer: 参数敏感性+热力图+亏损分析+自动优化建议 |
| `backtest/report.py` | 报告生成 |

**风控**:

| 文件 | 内容 |
|------|------|
| `risk/manager.py` | CRiskManager: 交易前检查 |
| `risk/position_by_risk.py` | CPositionByRisk: 风险驱动仓位 (risk_per_trade/止损距离) |
| `risk/stop_loss.py` | CStopLossManager: 止损(固定/追踪/缠论结构) |
| `risk/monte_carlo.py` | CMonteCarloSimulator: 10000次破产概率模拟 |
| `risk/correlation.py` | CCorrelationRisk: BTC/ETH同方向暴露控制 |
| `risk/circuit_breaker.py` | CCircuitBreaker: 回撤熔断+连亏保护 |
| `risk/limits.py` | CLimits: 组合级限制 |

**强制上线门槛**:
- 信号 vs 随机 p-value < 0.05
- Monte Carlo 95%路径最大回撤 < 25%
- 偏差模拟后仍盈利
- Walk-Forward 所有窗口都盈利

---

### Phase 4: AI辅助 (#22)

**依赖: #21**

| 文件 | 内容 |
|------|------|
| `ai/client.py` | CLLMClient: OpenAI SDK统一接口 (GLM/GPT-4o/Qwen切换) |
| `ai/prompt_builder.py` | CPromptBuilder: 组装信号评分Prompt |
| `ai/signal_scorer.py` | CSignalScorer: 信号评分 (0-1) |
| `ai/veto.py` | CAIVeto: AI否决器 (veto-first模式，默认允许交易) |
| `ai/anomaly_detector.py` | CAnomalyDetector: 异常检测 (结构/波动率/成交量) |
| `ai/market_summary.py` | CMarketSummary: 每日盘后总结 |
| `ai/schemas.py` | 返回JSON Schema定义 |

**A/B对比**: 纯规则 vs AI否决 vs AI评分，只有确实提升收益才保留

---

### Phase 5: 可靠执行层 (#23)

**依赖: #22**

| 文件 | 内容 |
|------|------|
| `trading/exchange_client.py` | CExchangeClient: ccxt封装 (Binance+OKX) |
| `trading/paper_broker.py` | CPaperBroker: 模拟盘 |
| `trading/order_manager.py` | COrderManager: 幂等下单 (client_order_id去重) |
| `trading/execution_engine.py` | CExecutionEngine: 重试/超时/状态校验 |
| `trading/reconciliation.py` | CReconciliation: 持仓对账 (本地vs交易所) |
| `trading/liquidity_filter.py` | CLiquidityFilter: 24h成交量+订单簿深度+买卖价差 |
| `trading/order.py` | COrder 数据模型 |

---

### Phase 6: 通知+Dashboard+实盘 (#24)

**依赖: #23**

| 文件 | 内容 |
|------|------|
| `notifications/lark_bot.py` | 飞书webhook+机器人消息 |
| `visualization/dashboard.py` | Streamlit主入口 |
| `visualization/pages/overview.py` | 总览面板 |
| `visualization/pages/trade_analysis.py` | 交易分析 |
| `visualization/pages/risk_analysis.py` | 风险分析 |
| `visualization/pages/time_analysis.py` | 时间分析 |
| `visualization/pages/strategy_optimizer.py` | 策略优化 |
| `visualization/pages/live_monitor.py` | 实盘监控 |
| `visualization/charts/equity_curve.py` | 净值曲线 |
| `visualization/charts/drawdown_chart.py` | 回撤图 |
| `visualization/charts/heatmap.py` | 热力图 |
| `visualization/charts/distribution.py` | 分布图 |
| `scripts/run_backtest.py` | CLI: 运行回测 |
| `scripts/run_analysis.py` | CLI: 运行分析 |
| `scripts/run_trade.py` | CLI: 启动交易 |

---

## 实施范围

**本次优先完成**: Phase 0 + Phase 1 (核心引擎) + Phase 2 (数据层) + Phase 1.8 (可视化)
**目标**: 在真实加密货币数据上运行缠论分析并可视化验证

**后续阶段**: Phase 3-6 在验证引擎正确性后再开发

## 关键设计决策

1. **增量处理**: `process_kline()` 逐根处理，已确认元素不可变
2. **同步核心+异步IO**: 缠论引擎纯同步(易测试)，数据/交易层用asyncio
3. **配置驱动**: 所有参数从YAML读取，禁止硬编码
4. **纯函数优先**: 包含检测、合并、分型识别等核心算法为纯函数
5. **动态滑点**: `base + k*ATR% + impact*orderSize`，非固定值
6. **AI否决优先**: 默认允许交易，AI只否决异常信号
7. **防未来函数**: 回测强制增量模式 + realtime mode + lookahead guard验证

## 验证方式

1. 每个模块单元测试覆盖边界情况
2. 手工构造K线序列(已知期望输出)做集成测试
3. 可视化对比: 缠论元素叠加到K线图上目视验证
4. `CLookaheadGuard.verify()`: batch vs incremental 必须100%一致
5. `CSignalRealityCheck`: 信号 vs 随机对照组 p-value < 0.05
6. `CBiasSimulator`: 偏差模拟 P50 > 0 才允许上线
7. Walk-Forward: 至少5个窗口都盈利
8. Monte Carlo: 95%路径最大回撤 < 25%，破产概率 < 1%
