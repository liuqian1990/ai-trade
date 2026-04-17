#!/usr/bin/env python3
"""运行回测"""
import argparse, asyncio, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chan_engine.analyzer import CChanAnalyzer
from chan_engine.kline.raw_kline import CKLineUnit
from backtest.engine import CBacktestEngine
from backtest.report import CBacktestReport

def main():
    parser = argparse.ArgumentParser(description="运行回测")
    parser.add_argument("--capital", type=float, default=100000)
    args = parser.parse_args()

    # Demo: 用随机K线
    import random
    random.seed(42)
    klines = []
    price = 50000
    for i in range(500):
        o = price
        h = price + random.uniform(100, 500)
        l = price - random.uniform(100, 500)
        c = price + random.uniform(-300, 300)
        klines.append(CKLineUnit(timestamp=i*3600000, open=o, high=h, low=l, close=c, volume=random.uniform(10, 100)))
        price = c

    engine = CBacktestEngine(initial_capital=args.capital)
    result = engine.run(klines)
    print(CBacktestReport.generate(result))

if __name__ == "__main__":
    main()
