#!/usr/bin/env python3
"""运行缠论分析"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chan_engine.analyzer import CChanAnalyzer
from chan_engine.kline.raw_kline import CKLineUnit

def main():
    parser = argparse.ArgumentParser(description="缠论分析")
    parser.add_argument("--symbol", default="BTC/USDT")
    args = parser.parse_args()
    print(f"分析 {args.symbol}... (需要数据库连接)")

if __name__ == "__main__":
    main()
