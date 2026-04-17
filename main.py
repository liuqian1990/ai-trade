#!/usr/bin/env python3
"""缠论交易系统 — 启动入口 (无需API Key即可运行)"""

import sys
import os
import time
import random
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chan_engine.kline.raw_kline import CKLineUnit
from chan_engine.analyzer import CChanAnalyzer
from strategy.decision_engine import CDecisionEngine
from risk.circuit_breaker import CCircuitBreaker
from backtest.engine import CBacktestEngine
from backtest.report import CBacktestReport
from backtest.lookahead_guard import CLookaheadGuard
from indicators.ma import ema, sma
from indicators.rsi import rsi
from indicators.atr import atr


def generate_klines(n: int, initial_price: float = 50000.0, seed: int = 42) -> list:
    """生成模拟K线"""
    random.seed(seed)
    klines = []
    price = initial_price
    for i in range(n):
        vol = random.uniform(100, 600)
        d = random.choice([-1, 1, 1, 1])
        o = price
        h = price + abs(random.gauss(0, vol))
        l = price - abs(random.gauss(0, vol))
        c = price + d * random.uniform(30, vol)
        h, l = max(h, o, c), min(l, o, c)
        klines.append(CKLineUnit(
            timestamp=1700000000000 + i * 3600000,
            open=round(o, 2), high=round(h, 2),
            low=round(l, 2), close=round(c, 2),
            volume=round(random.uniform(10, 200), 2),
        ))
        price = c
    return klines


def cmd_demo(args):
    """实时K线分析演示"""
    print("=" * 72)
    print("  缠论加密货币交易系统 | 实时分析演示")
    print("=" * 72)

    analyzer = CChanAnalyzer()
    decision = CDecisionEngine()
    klines = generate_klines(args.bars, args.price, seed=args.seed)

    print(f"模拟 {args.bars} 根 BTC/USDT 1H K线 (初始价 {args.price:.0f})")
    print()
    print(f"{'#':>4}  {'价格':>10}  {'涨跌':>7}  {'合并':>4}  {'分型':>4}  "
          f"{'笔':>3}  {'线段':>3}  {'中枢':>3}  {'走势':>8}  {'BSP':>3}  "
          f"{'EMA20':>9}  {'RSI':>5}  {'信号'}")
    print("-" * 72)

    for i, k in enumerate(klines):
        result = analyzer.process_kline(k)
        mk = analyzer.merged_klines

        # 技术指标
        all_closes = [m.close for m in mk]
        e20 = ema(all_closes, 20)[-1] if len(all_closes) >= 20 else float("nan")
        r14 = rsi(all_closes, 14)[-1] if len(all_closes) >= 15 else float("nan")

        # 信号 (每10根检查)
        sig_str = ""
        if (i + 1) % 10 == 0:
            signals = decision.process("BTC/USDT", result, current_bar=i)
            for s in signals:
                arrow = "+" if s.is_buy else "-"
                sig_str += f" *{s.bsp_type.value}{arrow}@{s.price:.0f}"

        chg = (k.close - k.open) / k.open * 100 if k.open else 0
        trend = result.trend.trend_type.value if result.trend else "-"
        e_str = f"{e20:.2f}" if e20 == e20 else "N/A"
        r_str = f"{r14:.1f}" if r14 == r14 else "N/A"

        print(f"{i+1:>4}  {k.close:>10.2f}  {chg:>+6.2f}%  {len(mk):>4}  "
              f"{len(result.fractals):>4}  {len(result.strokes):>3}  "
              f"{len(result.segments):>3}  {len(result.pivots):>3}  "
              f"{trend:>8}  {len(result.bs_points):>3}  "
              f"{e_str:>9}  {r_str:>5}{sig_str}")

        if args.interval > 0:
            time.sleep(args.interval)

    print("-" * 72)
    print()
    print(f"分析完成: {len(analyzer.merged_klines)} 合并K线, "
          f"{len(analyzer.fractals)} 分型, {len(analyzer.strokes)} 笔, "
          f"{len(analyzer.pivots)} 中枢")
    if analyzer.trend:
        print(f"走势: {analyzer.trend.trend_type.value}")
    if analyzer.bs_points:
        print(f"买卖点: {len(analyzer.bs_points)}个")
        for bsp in analyzer.bs_points:
            print(f"  {bsp.bsp_type.value} @ {bsp.price:.0f}")


def cmd_backtest(args):
    """运行回测"""
    print("=" * 50)
    print("  回测引擎")
    print("=" * 50)

    klines = generate_klines(args.bars, args.price, seed=args.seed)
    print(f"模拟 {args.bars} 根K线...")

    engine = CBacktestEngine(initial_capital=args.capital)
    result = engine.run(klines)
    print()
    print(CBacktestReport.generate(result))


def cmd_verify(args):
    """验证无未来函数"""
    klines = generate_klines(min(args.bars, 100), args.price, seed=args.seed)
    guard = CLookaheadGuard()
    r = guard.verify(klines)
    print(f"未来函数验证: {'通过' if r['passed'] else '未通过!'}")
    print(f"  增量: {r['incremental_final']}")
    print(f"  批量: {r['batch_final']}")
    print(f"  {r['details']}")


def cmd_test(args):
    """运行单元测试"""
    os.system(f"{sys.executable} -m pytest tests/ -v --tb=short")


def main():
    parser = argparse.ArgumentParser(description="缠论加密货币自动化交易系统")
    sub = parser.add_subparsers(dest="command", help="可用命令")

    # demo
    p = sub.add_parser("demo", help="实时分析演示")
    p.add_argument("--bars", type=int, default=100)
    p.add_argument("--interval", type=float, default=0)
    p.add_argument("--price", type=float, default=50000)
    p.add_argument("--seed", type=int, default=42)

    # backtest
    p = sub.add_parser("backtest", help="运行回测")
    p.add_argument("--bars", type=int, default=500)
    p.add_argument("--capital", type=float, default=100000)
    p.add_argument("--price", type=float, default=50000)
    p.add_argument("--seed", type=int, default=42)

    # verify
    p = sub.add_parser("verify", help="验证无未来函数")
    p.add_argument("--bars", type=int, default=100)
    p.add_argument("--price", type=float, default=50000)
    p.add_argument("--seed", type=int, default=42)

    # test
    sub.add_parser("test", help="运行单元测试")

    args = parser.parse_args()
    if args.command == "demo":
        cmd_demo(args)
    elif args.command == "backtest":
        cmd_backtest(args)
    elif args.command == "verify":
        cmd_verify(args)
    elif args.command == "test":
        cmd_test(args)
    else:
        parser.print_help()
        print()
        print("示例:")
        print("  python main.py demo          # 实时分析演示")
        print("  python main.py backtest      # 运行回测")
        print("  python main.py verify        # 验证无未来函数")
        print("  python main.py test          # 运行单元测试")


if __name__ == "__main__":
    main()
