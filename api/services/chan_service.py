from __future__ import annotations

from chan_engine.analyzer import CChanAnalyzer
from chan_engine.kline.raw_kline import CKLineUnit

from api.schemas.chan import (
    BSPointSchema,
    ChanAnalysisResponse,
    DivergenceSchema,
    FractalSchema,
    PivotSchema,
    SegmentSchema,
    StrokeSchema,
    TrendSchema,
)
from api.schemas.kline import MergedKLineSchema


def run_chan_analysis(klines: list[CKLineUnit]) -> ChanAnalysisResponse:
    """Run full Chan Theory analysis on a batch of klines and return structured response."""
    analyzer = CChanAnalyzer()
    analyzer.process_batch(klines)

    merged_klines = [
        MergedKLineSchema(
            timestamp_start=mk.timestamp_start,
            timestamp_end=mk.timestamp_end,
            high=mk.high,
            low=mk.low,
            open=mk.open,
            close=mk.close,
            volume=mk.volume,
            merged_count=mk.merged_count,
        )
        for mk in analyzer.merged_klines
    ]

    fractals = [
        FractalSchema(
            fractal_type=f.fractal_type.value,
            kline_idx=f.kline_idx,
            price=f.price,
        )
        for f in analyzer.fractals
    ]

    strokes = [
        StrokeSchema(
            direction=s.direction.value,
            start_price=s.start_price,
            end_price=s.end_price,
            index=s.index,
        )
        for s in analyzer.strokes
    ]

    segments = [
        SegmentSchema(
            direction=seg.direction.value,
            start_price=seg.start_price,
            end_price=seg.end_price,
            index=seg.index,
        )
        for seg in analyzer.segments
    ]

    pivots = [
        PivotSchema(
            zg=p.zg,
            zd=p.zd,
            gg=p.gg,
            dd=p.dd,
            is_confirmed=p.is_confirmed,
            index=p.index,
        )
        for p in analyzer.pivots
    ]

    bs_points = [
        BSPointSchema(
            bsp_type=b.bsp_type.value,
            price=b.price,
            index=b.index,
            kline_idx=b.fractal.kline_idx if b.fractal else None,
        )
        for b in analyzer.bs_points
    ]

    trend_obj = analyzer.trend
    trend: TrendSchema | None = None
    if trend_obj is not None:
        trend = TrendSchema(
            trend_type=trend_obj.trend_type.value,
            pivot_count=len(trend_obj.pivots),
        )

    divergences = [
        DivergenceSchema(
            divergence_type=d.divergence_type.value,
            ratio=d.ratio,
            area1=d.area1,
            area2=d.area2,
        )
        for d in analyzer.divergences
    ]

    # Collect close prices from raw klines for frontend indicator computation
    close_prices = [k.close for k in klines]

    return ChanAnalysisResponse(
        merged_klines=merged_klines,
        fractals=fractals,
        strokes=strokes,
        segments=segments,
        pivots=pivots,
        bs_points=bs_points,
        trend=trend,
        divergences=divergences,
        close_prices=close_prices,
    )
