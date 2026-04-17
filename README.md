# 缠论量化交易终端

基于缠论（缠中说禅趋势理论）的加密货币量化交易系统，支持 Binance / OKX 交易所实时数据接入。

## 架构

```
┌─────────────────────────────────────┐
│           Vue 3 前端 (web/)          │
│  Element Plus + ECharts 暗色交易终端  │
├─────────────────────────────────────┤
│         FastAPI 后端 (api/)          │
│   REST API + WebSocket 实时推送      │
├─────────────────────────────────────┤
│            缠论引擎 (chan_engine/)    │
│  K线合并 → 分型 → 笔 → 线段 → 中枢   │
│  → 趋势 → 背驰 → 买卖点              │
├─────────────────────────────────────┤
│   回测引擎 │ 风控模块 │ 策略引擎       │
└─────────────────────────────────────┘
```

## 功能

### 前端页面
- **总览** — 缠论结构图（K线蜡烛图 + 笔结构 + 中枢区间 + 买卖点标记），综合操作信号（做多/做空/观望 + 置信度 + 关键价位），技术指标（EMA/RSI/MACD）
- **交易分析** — 回测引擎，权益曲线，交易记录
- **风险分析** — 夏普/索提诺比率，最大回撤，Monte Carlo 模拟，风险评估
- **实盘监控** — WebSocket 实时推送，实时K线与分析

### 缠论分析引擎
- K线包含处理 → 分型识别 → 笔划分 → 线段划分 → 中枢检测 → 趋势判断 → 背驰检测 → 买卖点（一类/二类/三类）
- 支持多级别联立分析
- 买卖点精确到 K 线位置（`kline_idx`）

### 数据源
- Binance / OKX 公开 API（无需认证即可获取市场数据）
- 模拟数据生成器（开发测试用）

### 其他
- 中英文切换（vue-i18n）
- 响应式布局（移动端适配）
- 交易所数据源全局切换（所有页面共享）

## 技术栈

| 层 | 技术 |
|----|------|
| 前端 | Vue 3 + Vite + TypeScript + Element Plus + ECharts |
| 后端 | Python + FastAPI + uvicorn |
| 通信 | REST API + WebSocket |
| 状态管理 | Pinia |
| 国际化 | vue-i18n (zh-CN / en-US) |

## 快速开始

### 环境要求
- Python >= 3.11
- Node.js >= 18

### 启动后端

```bash
# 安装依赖
pip install fastapi uvicorn httpx pydantic

# 启动 API 服务
python run_api.py
```

后端运行在 `http://localhost:8000`，Swagger 文档：`http://localhost:8000/docs`

### 启动前端

```bash
cd web

# 安装依赖
npm install

# 开发模式（自动代理 /api → localhost:8000）
npm run dev

# 生产构建
npm run build
```

前端运行在 `http://localhost:5173`

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| GET | `/api/analysis/chan` | 缠论全量分析（模拟数据） |
| GET | `/api/exchange/list` | 支持的交易所/交易对/周期 |
| GET | `/api/exchange/klines` | 真实交易所数据 + 缠论分析 |
| POST | `/api/backtest/run` | 运行回测 |
| GET | `/api/risk/metrics` | 风险指标 |
| POST | `/api/indicators/ema` | EMA 计算 |
| POST | `/api/indicators/rsi` | RSI 计算 |
| POST | `/api/indicators/macd` | MACD 计算 |
| WS | `/api/ws/live` | 实时K线流 |

## 项目结构

```
ai-trade/
├── api/                    # FastAPI 后端
│   ├── app.py             # 应用入口
│   ├── routers/           # API 路由
│   ├── schemas/           # Pydantic 数据模型
│   ├── services/          # 业务逻辑
│   └── websocket/         # WebSocket 管理
├── chan_engine/            # 缠论分析引擎
│   ├── analyzer.py        # 分析管线编排
│   ├── bsp/               # 买卖点检测
│   ├── divergence/        # 背驰检测
│   ├── fractal/           # 分型识别
│   ├── kline/             # K线包含处理
│   ├── pivot/             # 中枢检测
│   ├── segment/           # 线段划分
│   ├── stroke/            # 笔划分
│   └── trend/             # 趋势判断
├── backtest/               # 回测引擎
├── risk/                   # 风控模块
├── strategy/               # 策略引擎
├── trading/                # 交易执行
├── indicators/             # 技术指标
├── ai/                     # LLM 辅助决策
├── notifications/          # 飞书通知
├── web/                    # Vue 3 前端
│   ├── src/
│   │   ├── api/           # API 调用
│   │   ├── components/    # 组件（图表、卡片）
│   │   ├── locales/       # 国际化翻译
│   │   ├── stores/        # Pinia 状态管理
│   │   ├── views/         # 页面视图
│   │   └── types/         # TypeScript 类型
│   └── vite.config.ts     # Vite 配置（API 代理）
├── tests/                  # 测试
├── run_api.py              # 后端启动脚本
└── pyproject.toml          # Python 项目配置
```

## 缠论买卖点说明

| 类型 | 说明 |
|------|------|
| 一买 (1b) | 下跌趋势末尾 + 底背驰 → 趋势反转买入 |
| 二买 (2b) | 一买后回调，低点 >= 一买低点 → 确认反转 |
| 三买 (3b) | 突破中枢后回调，回调低点 > ZG → 强势买入 |
| 一卖 (1s) | 上涨趋势末尾 + 顶背驰 → 趋势反转卖出 |
| 二卖 (2s) | 一卖后反弹，高点 <= 一卖高点 → 确认反转 |
| 三卖 (3s) | 跌破中枢后反弹，反弹高点 < ZD → 弱势卖出 |

## License

MIT
