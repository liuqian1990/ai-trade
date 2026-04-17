-- 缠论交易系统 — 数据库初始化

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- K线数据
CREATE TABLE IF NOT EXISTS klines (
    symbol      TEXT NOT NULL,
    timeframe   TEXT NOT NULL,
    timestamp   BIGINT NOT NULL,
    open        DOUBLE PRECISION NOT NULL,
    high        DOUBLE PRECISION NOT NULL,
    low         DOUBLE PRECISION NOT NULL,
    close       DOUBLE PRECISION NOT NULL,
    volume      DOUBLE PRECISION DEFAULT 0,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (symbol, timeframe, timestamp)
);

CREATE INDEX IF NOT EXISTS idx_klines_symbol_tf ON klines(symbol, timeframe);

-- 缠论分析结果
CREATE TABLE IF NOT EXISTS chan_results (
    id          SERIAL PRIMARY KEY,
    symbol      TEXT NOT NULL,
    timeframe   TEXT NOT NULL,
    timestamp   BIGINT NOT NULL,
    result_type TEXT NOT NULL,
    result_data JSONB NOT NULL,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_chan_results_lookup
    ON chan_results(symbol, timeframe, result_type, timestamp);

-- 交易记录
CREATE TABLE IF NOT EXISTS trades (
    id              SERIAL PRIMARY KEY,
    symbol          TEXT NOT NULL,
    side            TEXT NOT NULL,
    price           DOUBLE PRECISION NOT NULL,
    amount          DOUBLE PRECISION NOT NULL,
    cost            DOUBLE PRECISION DEFAULT 0,
    fee             DOUBLE PRECISION DEFAULT 0,
    pnl             DOUBLE PRECISION DEFAULT 0,
    signal_type     TEXT DEFAULT '',
    strategy        TEXT DEFAULT '',
    timestamp       BIGINT NOT NULL,
    stop_loss       DOUBLE PRECISION DEFAULT 0,
    take_profit     DOUBLE PRECISION DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_trades_symbol ON trades(symbol);
CREATE INDEX IF NOT EXISTS idx_trades_timestamp ON trades(timestamp);

-- 回测结果
CREATE TABLE IF NOT EXISTS backtest_results (
    id              SERIAL PRIMARY KEY,
    strategy        TEXT NOT NULL,
    symbol          TEXT NOT NULL,
    timeframe       TEXT NOT NULL,
    start_date      TIMESTAMPTZ NOT NULL,
    end_date        TIMESTAMPTZ NOT NULL,
    total_return    DOUBLE PRECISION DEFAULT 0,
    sharpe_ratio    DOUBLE PRECISION DEFAULT 0,
    max_drawdown    DOUBLE PRECISION DEFAULT 0,
    win_rate        DOUBLE PRECISION DEFAULT 0,
    total_trades    INTEGER DEFAULT 0,
    params          JSONB DEFAULT '{}',
    equity_curve    JSONB DEFAULT '[]',
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- AI决策记录
CREATE TABLE IF NOT EXISTS ai_decisions (
    id              SERIAL PRIMARY KEY,
    symbol          TEXT NOT NULL,
    timeframe       TEXT NOT NULL,
    timestamp       BIGINT NOT NULL,
    decision_type   TEXT NOT NULL,    -- veto/score/anomaly
    model           TEXT NOT NULL,
    prompt_hash     TEXT DEFAULT '',
    input_data      JSONB DEFAULT '{}',
    output_data     JSONB DEFAULT '{}',
    latency_ms      INTEGER DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- 交易统计
CREATE TABLE IF NOT EXISTS trade_stats (
    id              SERIAL PRIMARY KEY,
    period_type     TEXT NOT NULL,     -- daily/weekly/monthly
    period_start    TIMESTAMPTZ NOT NULL,
    symbol          TEXT NOT NULL,
    total_pnl       DOUBLE PRECISION DEFAULT 0,
    total_trades    INTEGER DEFAULT 0,
    win_count       INTEGER DEFAULT 0,
    loss_count      INTEGER DEFAULT 0,
    avg_pnl         DOUBLE PRECISION DEFAULT 0,
    max_win         DOUBLE PRECISION DEFAULT 0,
    max_loss        DOUBLE PRECISION DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (period_type, period_start, symbol)
);
