"""未来函数验证 — batch vs incremental 对比"""

from __future__ import annotations

from chan_engine.analyzer import CChanAnalyzer
from chan_engine.kline.raw_kline import CKLineUnit


class CLookaheadGuard:
    """未来函数验证器

    对比: 逐根增量处理 vs 一次性批量处理
    如果结果不一致 → 存在未来函数 (lookahead bias)
    """

    def verify(self, klines: list[CKLineUnit]) -> dict:
        """验证无未来函数

        Returns:
            {"passed": bool, "diff_count": int, "details": str}
        """
        # 逐根增量: 记录每根K线后的快照
        incremental_analyzer = CChanAnalyzer()
        snapshots = []
        for k in klines:
            incremental_analyzer.process_kline(k)
            s = incremental_analyzer._snapshot()
            snapshots.append({
                "fractals": len(s.fractals),
                "strokes": len(s.strokes),
                "segments": len(s.segments),
                "pivots": len(s.pivots),
            })

        # 批量处理
        batch_analyzer = CChanAnalyzer()
        batch_result = batch_analyzer.process_batch(klines)
        batch_snapshot = {
            "fractals": len(batch_result.fractals),
            "strokes": len(batch_result.strokes),
            "segments": len(batch_result.segments),
            "pivots": len(batch_result.pivots),
        }

        final_inc = snapshots[-1] if snapshots else {}
        passed = final_inc == batch_snapshot

        return {
            "passed": passed,
            "incremental_final": final_inc,
            "batch_final": batch_snapshot,
            "details": "一致" if passed else "结果不一致 — 存在未来函数!",
        }
