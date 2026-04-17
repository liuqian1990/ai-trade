#!/usr/bin/env python3
"""拉取历史K线数据"""

import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.settings import settings
from data.fetcher import CHistoryFetcher
from data.cache import CDataCache
from data.quality import CDataQualityChecker


async def fetch_and_save(symbol: str, timeframe: str, days: int = 90) -> None:
    """拉取并保存K线数据"""
    fetcher = CHistoryFetcher()
    checker = CDataQualityChecker()

    print(f"拉取 {symbol} {timeframe} (最近 {days} 天)...")
    rows = await fetcher.fetch_history(symbol, timeframe)
    print(f"获取 {len(rows)} 根K线")

    # 质量检查
    report = checker.check(rows)
    print(f"质量报告: 总{report.total_rows}行, 无效{report.invalid_rows}, "
          f"缺口{report.time_gaps}, 异常波动{report.price_spikes}")
    for issue in report.issues[:5]:
        print(f"  - {issue}")

    # 保存到数据库
    saved = await CDataCache.save_klines(rows)
    print(f"已保存 {saved} 根K线")

    await fetcher.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="拉取历史K线数据")
    parser.add_argument("--symbol", default="BTC/USDT", help="交易对")
    parser.add_argument("--timeframe", default="1h", help="时间周期")
    parser.add_argument("--days", type=int, default=90, help="天数")
    args = parser.parse_args()

    asyncio.run(fetch_and_save(args.symbol, args.timeframe, args.days))


if __name__ == "__main__":
    main()
