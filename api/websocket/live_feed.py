from __future__ import annotations

import asyncio
import random

from chan_engine.analyzer import CChanAnalyzer
from chan_engine.kline.raw_kline import CKLineUnit
from fastapi import WebSocket, WebSocketDisconnect

from api.schemas.chan import (
    BSPointSchema,
    DivergenceSchema,
    FractalSchema,
    PivotSchema,
    SegmentSchema,
    StrokeSchema,
    TrendSchema,
)
from api.services.chan_service import run_chan_analysis
from api.services.simulator import generate_simulated_klines
from api.websocket.manager import ConnectionManager

manager = ConnectionManager()


def _build_tick(analyzer: CChanAnalyzer, close_prices: list[float]) -> dict:
    """Build a lightweight tick payload from the current analyzer state."""
    trend_obj = analyzer.trend
    trend_data: dict | None = None
    if trend_obj is not None:
        trend_data = {
            "trend_type": trend_obj.trend_type.value,
            "pivot_count": len(trend_obj.pivots),
        }

    return {
        "type": "tick",
        "merged_klines_count": len(analyzer.merged_klines),
        "fractals_count": len(analyzer.fractals),
        "strokes_count": len(analyzer.strokes),
        "segments_count": len(analyzer.segments),
        "pivots": [
            {
                "zg": p.zg,
                "zd": p.zd,
                "gg": p.gg,
                "dd": p.dd,
                "is_confirmed": p.is_confirmed,
                "index": p.index,
            }
            for p in analyzer.pivots
        ],
        "bs_points": [
            {
                "bsp_type": b.bsp_type.value,
                "price": b.price,
                "index": b.index,
            }
            for b in analyzer.bs_points
        ],
        "trend": trend_data,
        "divergences": [
            {
                "divergence_type": d.divergence_type.value,
                "ratio": d.ratio,
                "area1": d.area1,
                "area2": d.area2,
            }
            for d in analyzer.divergences
        ],
        "strokes": [
            {
                "direction": s.direction.value,
                "start_price": s.start_price,
                "end_price": s.end_price,
                "index": s.index,
            }
            for s in analyzer.strokes
        ],
        "latest_price": close_prices[-1] if close_prices else 0.0,
    }


async def live_feed_endpoint(ws: WebSocket) -> None:
    """WebSocket endpoint for real-time Chan Theory analysis streaming."""
    await manager.connect(ws)

    analyzer = CChanAnalyzer()
    close_prices: list[float] = []
    streaming = False
    task: asyncio.Task | None = None

    try:
        while True:
            data = await ws.receive_json()
            action = data.get("action", "")

            if action == "start":
                params = data.get("params", {})
                interval_ms = params.get("interval_ms", 1000)
                n_initial = params.get("n_initial", 100)
                interval_s = interval_ms / 1000.0

                # Send initial full analysis
                initial_klines = generate_simulated_klines(n=n_initial)
                response = run_chan_analysis(initial_klines)
                await manager.send_json(
                    {"type": "initial", "data": response.model_dump()},
                    ws,
                )

                # Set up analyzer state for incremental updates
                analyzer = CChanAnalyzer()
                for k in initial_klines:
                    analyzer.process_kline(k)
                    close_prices.append(k.close)

                streaming = True

                async def stream_loop() -> None:
                    price = close_prices[-1] if close_prices else 50000.0
                    while streaming:
                        await asyncio.sleep(interval_s)
                        # Generate 1 new kline
                        o = price
                        h = price + random.uniform(100, 500)
                        l = price - random.uniform(100, 500)
                        c = price + random.uniform(-300, 300)
                        new_kline = CKLineUnit(
                            timestamp=int(len(close_prices)) * 3600000,
                            open=o,
                            high=h,
                            low=l,
                            close=c,
                            volume=random.uniform(10, 100),
                        )
                        price = c

                        analyzer.process_kline(new_kline)
                        close_prices.append(new_kline.close)

                        tick = _build_tick(analyzer, close_prices)
                        tick["new_kline"] = {
                            "timestamp": new_kline.timestamp,
                            "open": new_kline.open,
                            "high": new_kline.high,
                            "low": new_kline.low,
                            "close": new_kline.close,
                            "volume": new_kline.volume,
                        }
                        await manager.send_json(tick, ws)

                task = asyncio.create_task(stream_loop())

            elif action == "stop":
                streaming = False
                if task is not None:
                    task.cancel()
                    try:
                        await task
                    except asyncio.CancelledError:
                        pass
                    task = None
                await manager.send_json({"type": "stopped"}, ws)

    except WebSocketDisconnect:
        streaming = False
        if task is not None:
            task.cancel()
        manager.disconnect(ws)
    except Exception:
        streaming = False
        if task is not None:
            task.cancel()
        manager.disconnect(ws)
